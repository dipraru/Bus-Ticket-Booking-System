"""
Booking Management Routes
Handles seat selection, atomic seat reservation, and booking cancellation.
"""

from datetime import datetime
from functools import wraps
import logging
import random

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from database.connection import call_procedure, execute_query, execute_single, get_db_cursor

logger = logging.getLogger(__name__)

booking_bp = Blueprint('booking', __name__, url_prefix='/booking')


def passenger_required_for_booking(f):
    """Restrict booking actions to authenticated passengers."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('is_admin'):
            flash('Admins cannot book tickets. This feature is for passengers only.', 'error')
            return redirect(url_for('admin.dashboard'))
        if not session.get('passenger_id'):
            flash('Please login as a passenger to book tickets.', 'error')
            return redirect(url_for('passenger.login'))
        return f(*args, **kwargs)
    return decorated_function


@booking_bp.route('/select-seats/<int:schedule_id>')
@passenger_required_for_booking
def select_seats(schedule_id):
    """Display interactive seat map for a schedule."""
    schedule = execute_single("""
        SELECT
            s.schedule_id,
            r.route_name,
            r.source_city,
            r.destination_city,
            r.distance_km,
            r.duration_hours,
            s.departure_date,
            s.departure_time,
            s.arrival_time,
            b.bus_number,
            b.bus_type,
            b.total_seats,
            s.available_seats,
            s.fare_amount,
            b.amenities,
            b.operator_name
        FROM schedules s
        INNER JOIN routes r ON s.route_id = r.route_id
        INNER JOIN buses b ON s.bus_id = b.bus_id
        WHERE s.schedule_id = %s AND s.status = 'Active'
    """, (schedule_id,))

    if not schedule:
        flash('Schedule not found or no longer active.', 'error')
        return redirect(url_for('index'))

    available_seats = execute_query("""
        SELECT seat_number
        FROM seat_availability
        WHERE schedule_id = %s AND is_available = TRUE
        ORDER BY seat_number
    """, (schedule_id,)) or []

    booked_seats = execute_query("""
        SELECT seat_number
        FROM seat_availability
        WHERE schedule_id = %s AND is_available = FALSE
        ORDER BY seat_number
    """, (schedule_id,)) or []

    return render_template(
        'booking/select_seats.html',
        schedule=schedule,
        available_seats=available_seats,
        booked_seats=booked_seats,
    )


@booking_bp.route('/confirm', methods=['POST'])
@passenger_required_for_booking
def confirm_booking():
    """Atomically reserve selected seats and create a pending booking."""
    passenger_id = session['passenger_id']

    try:
        schedule_id = int(request.form.get('schedule_id', ''))
    except ValueError:
        flash('Invalid schedule selected.', 'error')
        return redirect(url_for('index'))

    raw_seats = request.form.getlist('seats')
    try:
        selected_seats = sorted({int(seat.strip()) for seat in raw_seats if seat.strip()})
    except ValueError:
        flash('Invalid seat selection.', 'error')
        return redirect(url_for('booking.select_seats', schedule_id=schedule_id))

    if not selected_seats:
        flash('Please select at least one seat.', 'error')
        return redirect(url_for('booking.select_seats', schedule_id=schedule_id))

    num_seats = len(selected_seats)
    booking_id = f"BK{int(datetime.now().timestamp())}{random.randint(100, 999)}"
    seat_numbers_str = ','.join(str(seat) for seat in selected_seats)
    placeholders = ','.join(['%s'] * num_seats)

    try:
        with get_db_cursor(dictionary=True) as cursor:
            # Lock the schedule row to prevent concurrent overbooking
            cursor.execute("""
                SELECT s.schedule_id, s.available_seats, s.fare_amount, s.status
                FROM schedules s
                WHERE s.schedule_id = %s
                FOR UPDATE
            """, (schedule_id,))
            schedule = cursor.fetchone()

            if not schedule or schedule['status'] != 'Active':
                flash('Schedule not found or no longer active.', 'error')
                return redirect(url_for('index'))

            if schedule['available_seats'] < num_seats:
                flash('Not enough seats available for this schedule.', 'error')
                return redirect(url_for('booking.select_seats', schedule_id=schedule_id))

            # Lock the requested seat rows and verify availability
            cursor.execute(
                f"""
                SELECT seat_number, is_available
                FROM seat_availability
                WHERE schedule_id = %s AND seat_number IN ({placeholders})
                FOR UPDATE
                """,
                (schedule_id, *selected_seats),
            )
            seat_rows = cursor.fetchall()

            if len(seat_rows) != num_seats or any(not row['is_available'] for row in seat_rows):
                flash('One or more selected seats were just booked by another passenger. Please pick different seats.', 'error')
                return redirect(url_for('booking.select_seats', schedule_id=schedule_id))

            # Calculate total fare via MySQL stored function
            cursor.execute(
                'SELECT calculate_total_fare(%s, %s) AS total',
                (schedule['fare_amount'], num_seats),
            )
            total_amount = cursor.fetchone()['total']

            # Insert pending booking
            cursor.execute("""
                INSERT INTO bookings (
                    booking_id, passenger_id, schedule_id, seat_numbers,
                    num_seats, total_amount, booking_status, payment_status
                )
                VALUES (%s, %s, %s, %s, %s, %s, 'Pending', 'Pending')
            """, (booking_id, passenger_id, schedule_id, seat_numbers_str, num_seats, total_amount))

            # Reserve selected seats
            cursor.execute(
                f"""
                UPDATE seat_availability
                SET is_available = FALSE, booking_id = %s
                WHERE schedule_id = %s AND seat_number IN ({placeholders}) AND is_available = TRUE
                """,
                (booking_id, schedule_id, *selected_seats),
            )
            if cursor.rowcount != num_seats:
                raise RuntimeError('Concurrent seat lock conflict')

            # Decrement available seats atomically within the same transaction
            cursor.execute("""
                UPDATE schedules
                SET available_seats = available_seats - %s
                WHERE schedule_id = %s AND available_seats >= %s
            """, (num_seats, schedule_id, num_seats))

        flash('Booking created! Please submit your bKash transaction ID within 20 minutes to confirm.', 'success')
        return redirect(url_for('passenger.confirm_ticket', booking_id=booking_id))
    except Exception as exc:
        logger.error("Failed to create booking for schedule %s: %s", schedule_id, exc)
        flash('Could not complete your seat reservation. Please try again.', 'error')
        return redirect(url_for('booking.select_seats', schedule_id=schedule_id))


@booking_bp.route('/cancel/<booking_id>', methods=['POST'])
@passenger_required_for_booking
def cancel(booking_id):
    """Cancel a confirmed booking using the cancel_booking stored procedure."""
    passenger_id = session['passenger_id']

    booking = execute_single("""
        SELECT booking_id FROM bookings
        WHERE booking_id = %s AND passenger_id = %s AND booking_status = 'Confirmed'
    """, (booking_id, passenger_id))

    if not booking:
        flash('Booking not found or cannot be cancelled.', 'error')
        return redirect(url_for('passenger.bookings'))

    result = call_procedure('cancel_booking', (booking_id,))
    if result:
        flash('Booking cancelled successfully. Refund will be processed within 5-7 business days.', 'success')
    else:
        flash('Unable to cancel booking at this time. Please try again.', 'error')

    return redirect(url_for('passenger.bookings'))

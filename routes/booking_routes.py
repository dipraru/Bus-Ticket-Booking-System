"""
Booking Management Routes
Handles bus search, seat selection, booking creation, and cancellation
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.connection import execute_query, execute_single, execute_update, call_procedure
from datetime import datetime, timedelta
from functools import wraps
import random

booking_bp = Blueprint('booking', __name__, url_prefix='/booking')


def passenger_required_for_booking(f):
    """Decorator to ensure only passengers can book tickets"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Prevent admin from booking
        if session.get('is_admin'):
            flash('Admins cannot book tickets. This feature is for passengers only.', 'error')
            return redirect(url_for('admin.dashboard'))
        # Require passenger login
        if not session.get('passenger_id'):
            flash('Please login as a passenger to book tickets', 'error')
            return redirect(url_for('passenger.login'))
        return f(*args, **kwargs)
    return decorated_function


@booking_bp.route('/search', methods=['GET', 'POST'])
def search():
    """Search for available buses"""
    if request.method == 'POST':
        source = request.form.get('source')
        destination = request.form.get('destination')
        date = request.form.get('date')
        
        if not all([source, destination, date]):
            flash('Please fill all search fields', 'error')
            return redirect(url_for('index'))
        
        # Search schedules
        schedules = execute_query("""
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
            WHERE r.source_city = %s 
              AND r.destination_city = %s
              AND s.departure_date = %s
              AND s.status = 'Active'
              AND s.available_seats > 0
            ORDER BY s.departure_time
        """, (source, destination, date))
        
        return render_template('booking/search_results.html', 
                             schedules=schedules,
                             source=source,
                             destination=destination,
                             date=date)
    
    return redirect(url_for('index'))


@booking_bp.route('/select-seats/<int:schedule_id>')
@passenger_required_for_booking
def select_seats(schedule_id):
    """Select seats for booking"""
    # Get schedule details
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
        WHERE s.schedule_id = %s
    """, (schedule_id,))
    
    if not schedule:
        flash('Schedule not found', 'error')
        return redirect(url_for('index'))
    
    # Get available seats
    available_seats = execute_query("""
        SELECT seat_number 
        FROM seat_availability 
        WHERE schedule_id = %s AND is_available = TRUE
        ORDER BY seat_number
    """, (schedule_id,))
    
    # Get booked seats
    booked_seats = execute_query("""
        SELECT seat_number 
        FROM seat_availability 
        WHERE schedule_id = %s AND is_available = FALSE
        ORDER BY seat_number
    """, (schedule_id,))
    
    return render_template('booking/select_seats.html', 
                         schedule=schedule,
                         available_seats=available_seats,
                         booked_seats=booked_seats)


@booking_bp.route('/confirm', methods=['POST'])
@passenger_required_for_booking
def confirm_booking():
    """Confirm booking and create booking record"""
    passenger_id = session['passenger_id']
    schedule_id = request.form.get('schedule_id')
    raw_selected_seats = request.form.getlist('seats')
    selected_seats = [seat.strip() for seat in raw_selected_seats if seat.strip()]
    
    if not selected_seats:
        flash('Please select at least one seat', 'error')
        return redirect(url_for('booking.select_seats', schedule_id=schedule_id))
    
    # Get schedule details
    schedule = execute_single("""
        SELECT s.*, r.route_name 
        FROM schedules s
        JOIN routes r ON s.route_id = r.route_id
        WHERE s.schedule_id = %s
    """, (schedule_id,))
    
    if not schedule:
        flash('Schedule not found', 'error')
        return redirect(url_for('index'))
    
    # Check seat availability
    num_seats = len(selected_seats)
    if schedule['available_seats'] < num_seats:
        flash('Not enough seats available', 'error')
        return redirect(url_for('booking.select_seats', schedule_id=schedule_id))
    
    # Calculate total amount using the function
    base_fare = schedule['fare_amount']
    total_amount = execute_single("""
        SELECT calculate_total_fare(%s, %s) as total
    """, (base_fare, num_seats))['total']
    
    # Generate booking ID
    booking_id = f"BK{int(datetime.now().timestamp())}{random.randint(100, 999)}"
    
    # Create booking
    seat_numbers = ','.join(selected_seats)
    query = """
        INSERT INTO bookings 
        (booking_id, passenger_id, schedule_id, seat_numbers, num_seats, total_amount, booking_status, payment_status)
        VALUES (%s, %s, %s, %s, %s, %s, 'Pending', 'Pending')
    """
    result = execute_update(query, (booking_id, passenger_id, schedule_id, seat_numbers, num_seats, total_amount))
    
    if result:
        # Reserve selected seats immediately to reflect availability in UI
        locked_seats = []
        seat_lock_failed = False
        for seat in selected_seats:
            update_count = execute_update("""
                UPDATE seat_availability 
                SET is_available = FALSE, booking_id = %s
                WHERE schedule_id = %s
                  AND seat_number = %s
                  AND is_available = TRUE
            """, (booking_id, schedule_id, seat))
            if update_count:
                locked_seats.append(seat)
            else:
                seat_lock_failed = True
                break

        if seat_lock_failed:
            # Release any seats we locked before aborting
            for seat in locked_seats:
                execute_update("""
                    UPDATE seat_availability 
                    SET is_available = TRUE, booking_id = NULL
                    WHERE schedule_id = %s AND seat_number = %s AND booking_id = %s
                """, (schedule_id, seat, booking_id))
            # Remove the booking record so user can retry cleanly
            execute_update("DELETE FROM bookings WHERE booking_id = %s", (booking_id,))
            flash('Selected seats were just booked by another passenger. Please pick different seats.', 'error')
            return redirect(url_for('booking.select_seats', schedule_id=schedule_id))

        # Reduce available seats for the schedule to keep counts accurate
        execute_update("""
            UPDATE schedules 
            SET available_seats = GREATEST(0, available_seats - %s)
            WHERE schedule_id = %s
        """, (num_seats, schedule_id))

        flash('Booking created successfully! Please confirm your ticket with bKash payment.', 'success')
        return redirect(url_for('passenger.confirm_ticket', booking_id=booking_id))
    else:
        flash('Booking failed. Please try again.', 'error')
        return redirect(url_for('booking.select_seats', schedule_id=schedule_id))


@booking_bp.route('/payment/<booking_id>', methods=['GET', 'POST'])
@passenger_required_for_booking
def payment(booking_id):
    """Process payment for booking"""
    passenger_id = session['passenger_id']
    
    # Get booking details
    booking = execute_single("""
        SELECT * FROM booking_summary
        WHERE booking_id = %s AND passenger_id = %s
    """, (booking_id, passenger_id))
    
    if not booking:
        flash('Booking not found', 'error')
        return redirect(url_for('passenger.bookings'))
    
    if request.method == 'POST':
        payment_method = request.form.get('payment_method')
        
        if not payment_method:
            flash('Please select a payment method', 'error')
            return render_template('booking/payment.html', booking=booking)
        
        # Generate transaction ID
        transaction_id = f"TXN{int(datetime.now().timestamp())}{random.randint(1000, 9999)}"
        
        # Update booking status
        execute_update("""
            UPDATE bookings 
            SET booking_status = 'Confirmed', payment_status = 'Paid'
            WHERE booking_id = %s
        """, (booking_id,))
        
        # Insert payment record
        execute_update("""
            INSERT INTO payments 
            (booking_id, payment_method, payment_amount, transaction_id, payment_status)
            VALUES (%s, %s, %s, %s, 'Success')
        """, (booking_id, payment_method, booking['total_amount'], transaction_id))
        
        # Update seat availability
        seats = booking['seat_numbers'].split(',')
        for seat in seats:
            execute_update("""
                UPDATE seat_availability 
                SET is_available = FALSE, booking_id = %s
                WHERE schedule_id = %s AND seat_number = %s
            """, (booking_id, booking['schedule_id'], seat))
        
        flash('Payment successful! Your booking is confirmed.', 'success')
        return redirect(url_for('booking.success', booking_id=booking_id))
    
    return render_template('booking/payment.html', booking=booking)


@booking_bp.route('/success/<booking_id>')
@passenger_required_for_booking
def success(booking_id):
    """Booking success page"""
    passenger_id = session['passenger_id']
    
    # Get booking details
    booking = execute_single("""
        SELECT * FROM booking_summary
        WHERE booking_id = %s AND passenger_id = %s
    """, (booking_id, passenger_id))
    
    if not booking:
        flash('Booking not found', 'error')
        return redirect(url_for('passenger.bookings'))
    
    # Get payment details
    payment = execute_single("""
        SELECT * FROM payments
        WHERE booking_id = %s
    """, (booking_id,))
    
    return render_template('booking/success.html', booking=booking, payment=payment)


@booking_bp.route('/cancel/<booking_id>', methods=['POST'])
@passenger_required_for_booking
def cancel(booking_id):
    """Cancel a booking"""
    passenger_id = session['passenger_id']
    
    # Verify booking belongs to passenger
    booking = execute_single("""
        SELECT * FROM bookings
        WHERE booking_id = %s AND passenger_id = %s AND booking_status = 'Confirmed'
    """, (booking_id, passenger_id))
    
    if not booking:
        flash('Booking not found or already cancelled', 'error')
        return redirect(url_for('passenger.bookings'))
    
    # Call the stored procedure to cancel booking
    try:
        call_procedure('cancel_booking', (booking_id,))
        flash('Booking cancelled successfully. Refund will be processed within 5-7 business days.', 'success')
    except Exception as e:
        flash(f'Cancellation failed: {str(e)}', 'error')
    
    return redirect(url_for('passenger.bookings'))

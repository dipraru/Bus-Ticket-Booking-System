"""
Admin Panel Routes
Handles route, bus, and schedule management, payment verification, and analytics.
"""

from functools import wraps
import logging

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from database.connection import (
    call_procedure,
    execute_query,
    execute_single,
    execute_update,
    get_db_cursor,
)

logger = logging.getLogger(__name__)

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

VALID_SCHEDULE_STATUSES = {'Active', 'Cancelled', 'Completed'}


def admin_required(f):
    """Restrict routes to authenticated administrators."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_admin'):
            flash('Admin access required. Please login.', 'error')
            return redirect(url_for('admin.login'))
        session.pop('passenger_id', None)
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Admin authentication page."""
    if session.get('is_admin'):
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        password = request.form.get('password') or ''

        admin = execute_single(
            'SELECT admin_id, username, password_hash FROM admins WHERE username = %s',
            (username,),
        )

        if admin and check_password_hash(admin['password_hash'], password):
            session.clear()
            session['is_admin'] = True
            session['admin_id'] = admin['admin_id']
            session['admin_username'] = admin['username']
            flash('Successfully logged in as admin!', 'success')
            return redirect(url_for('admin.dashboard'))

        flash('Invalid username or password.', 'error')

    return render_template('admin/login.html')


@admin_bp.route('/logout')
def logout():
    """End the admin session."""
    session.clear()
    flash('Successfully logged out.', 'success')
    return redirect(url_for('admin.login'))


@admin_bp.route('/change-password', methods=['GET', 'POST'])
@admin_required
def change_password():
    """Update the authenticated admin's password."""
    admin_id = session.get('admin_id')

    if request.method == 'POST':
        current_password = request.form.get('current_password') or ''
        new_password = request.form.get('new_password') or ''
        confirm_password = request.form.get('confirm_password') or ''

        if not all([current_password, new_password, confirm_password]):
            flash('All fields are required.', 'error')
            return render_template('admin/change_password.html')

        admin = execute_single(
            'SELECT password_hash FROM admins WHERE admin_id = %s',
            (admin_id,),
        )
        if not admin:
            flash('Admin account not found.', 'error')
            return redirect(url_for('admin.logout'))

        if not check_password_hash(admin['password_hash'], current_password):
            flash('Current password is incorrect.', 'error')
            return render_template('admin/change_password.html')

        if new_password != confirm_password:
            flash('New passwords do not match.', 'error')
            return render_template('admin/change_password.html')

        if len(new_password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('admin/change_password.html')

        new_password_hash = generate_password_hash(new_password)
        result = execute_update(
            'UPDATE admins SET password_hash = %s WHERE admin_id = %s',
            (new_password_hash, admin_id),
        )

        if result is not None:
            flash('Password changed successfully!', 'success')
            return redirect(url_for('admin.dashboard'))

        flash('Password change failed. Please try again.', 'error')

    return render_template('admin/change_password.html')


@admin_bp.route('/')
@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    """Admin overview dashboard with operational KPIs."""
    totals = execute_single("""
        SELECT
            (SELECT COUNT(*) FROM passengers) AS total_passengers,
            (SELECT COUNT(*) FROM routes) AS total_routes,
            (SELECT COUNT(*) FROM buses) AS total_buses,
            (SELECT COUNT(*) FROM bookings) AS total_bookings,
            (SELECT COUNT(*) FROM bookings WHERE payment_status = 'Pending_Approval') AS pending_approvals
    """) or {
        'total_passengers': 0,
        'total_routes': 0,
        'total_buses': 0,
        'total_bookings': 0,
        'pending_approvals': 0,
    }

    revenue_stats = execute_single("""
        SELECT
            COALESCE(SUM(CASE WHEN booking_status = 'Confirmed' THEN total_amount ELSE 0 END), 0) AS total_revenue,
            COALESCE(SUM(CASE WHEN booking_status = 'Confirmed' AND DATE(booking_date) = CURDATE() THEN total_amount ELSE 0 END), 0) AS today_revenue,
            COUNT(CASE WHEN booking_status = 'Confirmed' THEN 1 END) AS confirmed_bookings,
            COUNT(CASE WHEN booking_status = 'Cancelled' THEN 1 END) AS cancelled_bookings
        FROM bookings
    """) or {
        'total_revenue': 0,
        'today_revenue': 0,
        'confirmed_bookings': 0,
        'cancelled_bookings': 0,
    }

    stats = {**totals, **revenue_stats}

    recent_bookings = execute_query("""
        SELECT * FROM booking_summary
        ORDER BY booking_date DESC
        LIMIT 10
    """) or []

    top_routes = execute_query("""
        SELECT * FROM route_performance
        ORDER BY total_revenue DESC
        LIMIT 5
    """) or []

    return render_template(
        'admin/dashboard.html',
        stats=stats,
        recent_bookings=recent_bookings,
        top_routes=top_routes,
    )


@admin_bp.route('/routes')
@admin_required
def routes():
    """List all routes."""
    all_routes = execute_query('SELECT * FROM routes ORDER BY route_id') or []
    return render_template('admin/routes.html', routes=all_routes)


@admin_bp.route('/routes/add', methods=['GET', 'POST'])
@admin_required
def add_route():
    """Create a new bus route."""
    if request.method == 'POST':
        route_name = (request.form.get('route_name') or '').strip()
        source_city = (request.form.get('source_city') or '').strip()
        destination_city = (request.form.get('destination_city') or '').strip()
        distance_km = request.form.get('distance_km')
        duration_hours = request.form.get('duration_hours')
        base_fare = request.form.get('base_fare')

        result = execute_update("""
            INSERT INTO routes
                (route_name, source_city, destination_city, distance_km, duration_hours, base_fare)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (route_name, source_city, destination_city, distance_km, duration_hours, base_fare))

        if result:
            flash('Route added successfully.', 'success')
            return redirect(url_for('admin.routes'))
        flash('Failed to add route.', 'error')

    return render_template('admin/add_route.html')


@admin_bp.route('/routes/edit/<int:route_id>', methods=['GET', 'POST'])
@admin_required
def edit_route(route_id):
    """Edit an existing route."""
    route = execute_single('SELECT * FROM routes WHERE route_id = %s', (route_id,))
    if not route:
        flash('Route not found.', 'error')
        return redirect(url_for('admin.routes'))

    if request.method == 'POST':
        route_name = (request.form.get('route_name') or '').strip()
        source_city = (request.form.get('source_city') or '').strip()
        destination_city = (request.form.get('destination_city') or '').strip()
        distance_km = request.form.get('distance_km')
        duration_hours = request.form.get('duration_hours')
        base_fare = request.form.get('base_fare')

        result = execute_update("""
            UPDATE routes
            SET route_name = %s, source_city = %s, destination_city = %s,
                distance_km = %s, duration_hours = %s, base_fare = %s
            WHERE route_id = %s
        """, (route_name, source_city, destination_city, distance_km, duration_hours, base_fare, route_id))

        if result is not None:
            flash('Route updated successfully.', 'success')
            return redirect(url_for('admin.routes'))
        flash('Failed to update route.', 'error')

    return render_template('admin/edit_route.html', route=route)


@admin_bp.route('/routes/delete/<int:route_id>', methods=['POST'])
@admin_required
def delete_route(route_id):
    """Delete a route if it has no associated schedules."""
    schedule_count = execute_single(
        'SELECT COUNT(*) AS count FROM schedules WHERE route_id = %s',
        (route_id,),
    )

    if schedule_count and schedule_count['count'] > 0:
        flash(
            f'Cannot delete route: it has {schedule_count["count"]} associated schedule(s). Delete the schedules first.',
            'error',
        )
        return redirect(url_for('admin.routes'))

    result = execute_update('DELETE FROM routes WHERE route_id = %s', (route_id,))
    if result:
        flash('Route deleted successfully.', 'success')
    else:
        flash('Failed to delete route.', 'error')
    return redirect(url_for('admin.routes'))


@admin_bp.route('/buses')
@admin_required
def buses():
    """List all buses in the fleet."""
    all_buses = execute_query('SELECT * FROM buses ORDER BY bus_id') or []
    return render_template('admin/buses.html', buses=all_buses)


@admin_bp.route('/buses/add', methods=['GET', 'POST'])
@admin_required
def add_bus():
    """Add a new bus to the fleet."""
    if request.method == 'POST':
        bus_number = (request.form.get('bus_number') or '').strip()
        bus_type = request.form.get('bus_type')
        total_seats = request.form.get('total_seats')
        operator_name = (request.form.get('operator_name') or '').strip()
        registration_number = (request.form.get('registration_number') or '').strip() or None
        amenities = (request.form.get('amenities') or '').strip() or None

        result = execute_update("""
            INSERT INTO buses
                (bus_number, bus_type, total_seats, operator_name, registration_number, amenities)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (bus_number, bus_type, total_seats, operator_name, registration_number, amenities))

        if result:
            flash('Bus added successfully.', 'success')
            return redirect(url_for('admin.buses'))
        flash('Failed to add bus. Bus number or registration number may already exist.', 'error')

    return render_template('admin/add_bus.html')


@admin_bp.route('/buses/edit/<int:bus_id>', methods=['GET', 'POST'])
@admin_required
def edit_bus(bus_id):
    """Edit an existing bus."""
    bus = execute_single('SELECT * FROM buses WHERE bus_id = %s', (bus_id,))
    if not bus:
        flash('Bus not found.', 'error')
        return redirect(url_for('admin.buses'))

    if request.method == 'POST':
        bus_number = (request.form.get('bus_number') or '').strip()
        bus_type = request.form.get('bus_type')
        total_seats = request.form.get('total_seats')
        operator_name = (request.form.get('operator_name') or '').strip()
        registration_number = (request.form.get('registration_number') or '').strip() or None
        amenities = (request.form.get('amenities') or '').strip() or None

        result = execute_update("""
            UPDATE buses
            SET bus_number = %s, bus_type = %s, total_seats = %s,
                operator_name = %s, registration_number = %s, amenities = %s
            WHERE bus_id = %s
        """, (bus_number, bus_type, total_seats, operator_name, registration_number, amenities, bus_id))

        if result is not None:
            flash('Bus updated successfully.', 'success')
            return redirect(url_for('admin.buses'))
        flash('Failed to update bus.', 'error')

    return render_template('admin/edit_bus.html', bus=bus)


@admin_bp.route('/buses/delete/<int:bus_id>', methods=['POST'])
@admin_required
def delete_bus(bus_id):
    """Delete a bus if it has no associated schedules."""
    schedule_count = execute_single(
        'SELECT COUNT(*) AS count FROM schedules WHERE bus_id = %s',
        (bus_id,),
    )

    if schedule_count and schedule_count['count'] > 0:
        flash(
            f'Cannot delete bus: it has {schedule_count["count"]} associated schedule(s). Delete the schedules first.',
            'error',
        )
        return redirect(url_for('admin.buses'))

    result = execute_update('DELETE FROM buses WHERE bus_id = %s', (bus_id,))
    if result:
        flash('Bus deleted successfully.', 'success')
    else:
        flash('Failed to delete bus.', 'error')
    return redirect(url_for('admin.buses'))


@admin_bp.route('/schedules')
@admin_required
def schedules():
    """List all bus schedules."""
    all_schedules = execute_query("""
        SELECT
            s.*,
            r.route_name,
            r.source_city,
            r.destination_city,
            b.bus_number,
            b.bus_type
        FROM schedules s
        INNER JOIN routes r ON s.route_id = r.route_id
        INNER JOIN buses b ON s.bus_id = b.bus_id
        ORDER BY s.departure_date DESC, s.departure_time ASC
    """) or []
    return render_template('admin/schedules.html', schedules=all_schedules)


@admin_bp.route('/schedules/add', methods=['GET', 'POST'])
@admin_required
def add_schedule():
    """Create a new bus schedule (trigger initializes seat availability)."""
    if request.method == 'POST':
        route_id = request.form.get('route_id')
        bus_id = request.form.get('bus_id')
        departure_time = request.form.get('departure_time')
        arrival_time = request.form.get('arrival_time')
        departure_date = request.form.get('departure_date')
        fare_amount = request.form.get('fare_amount')

        bus = execute_single('SELECT total_seats FROM buses WHERE bus_id = %s', (bus_id,))
        if not bus:
            flash('Selected bus does not exist.', 'error')
            return redirect(url_for('admin.add_schedule'))

        result = execute_update("""
            INSERT INTO schedules
                (route_id, bus_id, departure_time, arrival_time, departure_date, available_seats, fare_amount, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'Active')
        """, (route_id, bus_id, departure_time, arrival_time, departure_date, bus['total_seats'], fare_amount))

        if result:
            flash('Schedule added successfully.', 'success')
            return redirect(url_for('admin.schedules'))
        flash('Failed to add schedule.', 'error')

    all_routes = execute_query('SELECT * FROM routes ORDER BY route_name') or []
    all_buses = execute_query('SELECT * FROM buses ORDER BY bus_number') or []
    return render_template('admin/add_schedule.html', routes=all_routes, buses=all_buses)


@admin_bp.route('/schedules/edit/<int:schedule_id>', methods=['GET', 'POST'])
@admin_required
def edit_schedule(schedule_id):
    """Edit an existing schedule."""
    schedule = execute_single('SELECT * FROM schedules WHERE schedule_id = %s', (schedule_id,))
    if not schedule:
        flash('Schedule not found.', 'error')
        return redirect(url_for('admin.schedules'))

    if request.method == 'POST':
        route_id = request.form.get('route_id')
        bus_id = request.form.get('bus_id')
        departure_time = request.form.get('departure_time')
        arrival_time = request.form.get('arrival_time')
        departure_date = request.form.get('departure_date')
        fare_amount = request.form.get('fare_amount')
        available_seats = request.form.get('available_seats')
        status = request.form.get('status')

        if status not in VALID_SCHEDULE_STATUSES:
            flash('Invalid schedule status.', 'error')
            return redirect(url_for('admin.edit_schedule', schedule_id=schedule_id))

        result = execute_update("""
            UPDATE schedules
            SET route_id = %s, bus_id = %s, departure_time = %s, arrival_time = %s,
                departure_date = %s, available_seats = %s, fare_amount = %s, status = %s
            WHERE schedule_id = %s
        """, (route_id, bus_id, departure_time, arrival_time, departure_date, available_seats, fare_amount, status, schedule_id))

        if result is not None:
            flash('Schedule updated successfully.', 'success')
            return redirect(url_for('admin.schedules'))
        flash('Failed to update schedule.', 'error')

    all_routes = execute_query('SELECT * FROM routes ORDER BY route_name') or []
    all_buses = execute_query('SELECT * FROM buses ORDER BY bus_number') or []
    return render_template('admin/edit_schedule.html', schedule=schedule, routes=all_routes, buses=all_buses)


@admin_bp.route('/schedules/delete/<int:schedule_id>', methods=['POST'])
@admin_required
def delete_schedule(schedule_id):
    """Delete a schedule."""
    result = execute_update('DELETE FROM schedules WHERE schedule_id = %s', (schedule_id,))
    if result:
        flash('Schedule deleted successfully.', 'success')
    else:
        flash('Failed to delete schedule.', 'error')
    return redirect(url_for('admin.schedules'))


@admin_bp.route('/reports')
@admin_required
def reports():
    """Display revenue, route performance, and top passenger analytics."""
    today_report = execute_query("""
        SELECT * FROM daily_revenue_report
        WHERE booking_date = CURDATE()
    """) or []

    route_performance = execute_query("""
        SELECT * FROM route_performance
        ORDER BY total_revenue DESC
    """) or []

    top_passengers = call_procedure('get_top_passengers', (10,)) or []

    monthly_revenue = execute_query("""
        SELECT
            DATE_FORMAT(booking_date, '%Y-%m') AS month,
            COALESCE(SUM(CASE WHEN booking_status = 'Confirmed' THEN total_amount ELSE 0 END), 0) AS revenue,
            COUNT(CASE WHEN booking_status = 'Confirmed' THEN 1 END) AS bookings
        FROM bookings
        WHERE booking_date >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
        GROUP BY DATE_FORMAT(booking_date, '%Y-%m')
        ORDER BY month
    """) or []

    return render_template(
        'admin/reports.html',
        today_report=today_report,
        route_performance=route_performance,
        top_passengers=top_passengers,
        monthly_revenue=monthly_revenue,
    )


@admin_bp.route('/pending-payments')
@admin_required
def pending_payments():
    """List bookings awaiting manual bKash payment verification."""
    pending = execute_query("""
        SELECT
            b.booking_id,
            b.transaction_id,
            b.bkash_number,
            b.payment_submitted_time,
            b.total_amount,
            b.seat_numbers,
            CONCAT(p.first_name, ' ', p.last_name) AS passenger_name,
            p.email,
            p.phone,
            r.route_name,
            r.source_city,
            r.destination_city,
            s.departure_date,
            s.departure_time
        FROM bookings b
        JOIN passengers p ON b.passenger_id = p.passenger_id
        JOIN schedules s ON b.schedule_id = s.schedule_id
        JOIN routes r ON s.route_id = r.route_id
        WHERE b.payment_status = 'Pending_Approval'
        ORDER BY b.payment_submitted_time ASC
    """) or []

    return render_template('admin/pending_payments.html', pending_payments=pending)


@admin_bp.route('/approve-payment/<booking_id>', methods=['POST'])
@admin_required
def approve_payment(booking_id):
    """Atomically approve a pending bKash payment and record the payment transaction."""
    try:
        with get_db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT booking_id, total_amount, transaction_id, payment_method
                FROM bookings
                WHERE booking_id = %s AND payment_status = 'Pending_Approval'
                FOR UPDATE
            """, (booking_id,))
            booking = cursor.fetchone()

            if not booking:
                flash('Booking not found or already processed.', 'error')
                return redirect(url_for('admin.pending_payments'))

            cursor.execute("""
                UPDATE bookings
                SET booking_status = 'Confirmed',
                    payment_status = 'Paid'
                WHERE booking_id = %s
            """, (booking_id,))

            cursor.execute("""
                INSERT INTO payments
                    (booking_id, payment_method, payment_amount, transaction_id, payment_status)
                VALUES (%s, %s, %s, %s, 'Success')
            """, (
                booking_id,
                booking['payment_method'] or 'bKash',
                booking['total_amount'],
                booking['transaction_id'],
            ))

        flash(f'Payment approved! Booking {booking_id} is now confirmed.', 'success')
    except Exception as exc:
        logger.error("Failed to approve payment for booking %s: %s", booking_id, exc)
        flash('Failed to approve payment. Please try again.', 'error')

    return redirect(url_for('admin.pending_payments'))


@admin_bp.route('/reject-payment/<booking_id>', methods=['POST'])
@admin_required
def reject_payment(booking_id):
    """
    Reject a pending payment and cancel the booking.
    Seat availability and schedule seat count are restored atomically by
    the MySQL `restore_seats_after_cancellation` trigger.
    """
    result = execute_update("""
        UPDATE bookings
        SET booking_status = 'Cancelled',
            payment_status = 'Failed',
            cancellation_date = NOW()
        WHERE booking_id = %s
          AND payment_status = 'Pending_Approval'
    """, (booking_id,))

    if result:
        flash(f'Payment rejected. Booking {booking_id} was cancelled and seats released.', 'success')
    elif result == 0:
        flash('Booking not found or already processed.', 'error')
    else:
        flash('Failed to reject payment. Please try again.', 'error')

    return redirect(url_for('admin.pending_payments'))

"""
Admin Panel Routes
Handles route, bus, schedule management and reporting
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.connection import execute_query, execute_single, execute_update, call_procedure
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from functools import wraps

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    """Decorator to check if user is admin"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_admin'):
            flash('Admin access required. Please login.', 'error')
            return redirect(url_for('admin.login'))
        # Clear any passenger session if admin is logged in
        if session.get('passenger_id'):
            session.pop('passenger_id', None)
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Admin login page"""
    # Redirect if already logged in as admin
    if session.get('is_admin'):
        return redirect(url_for('admin.dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Get admin from database
        admin = execute_single(
            "SELECT * FROM admins WHERE username = %s",
            (username,)
        )
        
        if admin and check_password_hash(admin['password_hash'], password):
            # Clear any passenger session
            session.clear()
            session['is_admin'] = True
            session['admin_id'] = admin['admin_id']
            session['admin_username'] = admin['username']
            flash('Successfully logged in as admin!', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('admin/login.html')


@admin_bp.route('/logout')
def logout():
    """Admin logout"""
    session.clear()
    flash('Successfully logged out', 'success')
    return redirect(url_for('admin.login'))


@admin_bp.route('/change-password', methods=['GET', 'POST'])
@admin_required
def change_password():
    """Change admin password"""
    admin_id = session.get('admin_id')
    
    if request.method == 'POST':
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not all([current_password, new_password, confirm_password]):
            flash('All fields are required', 'error')
            return render_template('admin/change_password.html')
        
        # Get current admin
        admin = execute_single(
            "SELECT password_hash FROM admins WHERE admin_id = %s",
            (admin_id,)
        )
        
        if not admin:
            flash('Admin account not found', 'error')
            return redirect(url_for('admin.logout'))
        
        # Check if current password matches
        if not check_password_hash(admin['password_hash'], current_password):
            flash('Current password is incorrect', 'error')
            return render_template('admin/change_password.html')
        
        # Check if new passwords match
        if new_password != confirm_password:
            flash('New passwords do not match', 'error')
            return render_template('admin/change_password.html')
        
        # Check password length
        if len(new_password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return render_template('admin/change_password.html')
        
        # Hash and update the password
        new_password_hash = generate_password_hash(new_password)
        result = execute_update(
            "UPDATE admins SET password_hash = %s WHERE admin_id = %s",
            (new_password_hash, admin_id)
        )
        
        if result:
            flash('Password changed successfully!', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Password change failed. Please try again.', 'error')
    
    return render_template('admin/change_password.html')


@admin_bp.route('/')
@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    """Admin dashboard with statistics"""
    # Get key statistics
    stats = {}
    
    # Total counts
    stats['total_passengers'] = execute_single("SELECT COUNT(*) as count FROM passengers")['count']
    stats['total_routes'] = execute_single("SELECT COUNT(*) as count FROM routes")['count']
    stats['total_buses'] = execute_single("SELECT COUNT(*) as count FROM buses")['count']
    stats['total_bookings'] = execute_single("SELECT COUNT(*) as count FROM bookings")['count']
    
    # Pending payment approvals count
    stats['pending_approvals'] = execute_single("""
        SELECT COUNT(*) as count FROM bookings 
        WHERE payment_status = 'Pending_Approval'
    """)['count']
    
    # Revenue statistics
    revenue_stats = execute_single("""
        SELECT 
            SUM(CASE WHEN booking_status = 'Confirmed' THEN total_amount ELSE 0 END) as total_revenue,
            SUM(CASE WHEN booking_status = 'Confirmed' AND DATE(booking_date) = CURDATE() THEN total_amount ELSE 0 END) as today_revenue,
            COUNT(CASE WHEN booking_status = 'Confirmed' THEN 1 END) as confirmed_bookings,
            COUNT(CASE WHEN booking_status = 'Cancelled' THEN 1 END) as cancelled_bookings
        FROM bookings
    """)
    stats.update(revenue_stats)
    
    # Recent bookings
    recent_bookings = execute_query("""
        SELECT * FROM booking_summary
        ORDER BY booking_date DESC
        LIMIT 10
    """)
    
    # Top routes by revenue
    top_routes = execute_query("""
        SELECT * FROM route_performance
        ORDER BY total_revenue DESC
        LIMIT 5
    """)
    
    return render_template('admin/dashboard.html', 
                         stats=stats,
                         recent_bookings=recent_bookings,
                         top_routes=top_routes)


@admin_bp.route('/routes')
@admin_required
def routes():
    """Manage routes"""
    routes = execute_query("SELECT * FROM routes ORDER BY route_id")
    return render_template('admin/routes.html', routes=routes)


@admin_bp.route('/routes/add', methods=['GET', 'POST'])
@admin_required
def add_route():
    """Add new route"""
    if request.method == 'POST':
        route_name = request.form.get('route_name')
        source_city = request.form.get('source_city')
        destination_city = request.form.get('destination_city')
        distance_km = request.form.get('distance_km')
        duration_hours = request.form.get('duration_hours')
        base_fare = request.form.get('base_fare')
        
        query = """
            INSERT INTO routes 
            (route_name, source_city, destination_city, distance_km, duration_hours, base_fare)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        result = execute_update(query, (route_name, source_city, destination_city, 
                                       distance_km, duration_hours, base_fare))
        
        if result:
            flash('Route added successfully', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Failed to add route', 'error')
    
    return render_template('admin/add_route.html')


@admin_bp.route('/routes/edit/<int:route_id>', methods=['GET', 'POST'])
@admin_required
def edit_route(route_id):
    """Edit existing route"""
    if request.method == 'POST':
        route_name = request.form.get('route_name')
        source_city = request.form.get('source_city')
        destination_city = request.form.get('destination_city')
        distance_km = request.form.get('distance_km')
        duration_hours = request.form.get('duration_hours')
        base_fare = request.form.get('base_fare')
        
        query = """
            UPDATE routes 
            SET route_name = %s, source_city = %s, destination_city = %s,
                distance_km = %s, duration_hours = %s, base_fare = %s
            WHERE route_id = %s
        """
        result = execute_update(query, (route_name, source_city, destination_city,
                                       distance_km, duration_hours, base_fare, route_id))
        
        if result:
            flash('Route updated successfully', 'success')
            return redirect(url_for('admin.routes'))
        else:
            flash('Failed to update route', 'error')
    
    route = execute_single("SELECT * FROM routes WHERE route_id = %s", (route_id,))
    return render_template('admin/edit_route.html', route=route)


@admin_bp.route('/routes/delete/<int:route_id>', methods=['POST'])
@admin_required
def delete_route(route_id):
    """Delete route"""
    # Check if route has any schedules
    schedule_count = execute_single(
        "SELECT COUNT(*) as count FROM schedules WHERE route_id = %s", 
        (route_id,)
    )
    
    if schedule_count['count'] > 0:
        flash(f'Cannot delete route. It has {schedule_count["count"]} schedule(s) associated with it. Please delete the schedules first.', 'error')
        return redirect(url_for('admin.routes'))
    
    result = execute_update("DELETE FROM routes WHERE route_id = %s", (route_id,))
    if result:
        flash('Route deleted successfully', 'success')
    else:
        flash('Failed to delete route', 'error')
    return redirect(url_for('admin.routes'))


@admin_bp.route('/buses')
@admin_required
def buses():
    """Manage buses"""
    buses = execute_query("SELECT * FROM buses ORDER BY bus_id")
    return render_template('admin/buses.html', buses=buses)


@admin_bp.route('/buses/add', methods=['GET', 'POST'])
@admin_required
def add_bus():
    """Add new bus"""
    if request.method == 'POST':
        bus_number = request.form.get('bus_number')
        bus_type = request.form.get('bus_type')
        total_seats = request.form.get('total_seats')
        operator_name = request.form.get('operator_name')
        registration_number = request.form.get('registration_number')
        amenities = request.form.get('amenities')
        
        query = """
            INSERT INTO buses 
            (bus_number, bus_type, total_seats, operator_name, registration_number, amenities)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        result = execute_update(query, (bus_number, bus_type, total_seats,
                                       operator_name, registration_number, amenities))
        
        if result:
            flash('Bus added successfully', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Failed to add bus', 'error')
    
    return render_template('admin/add_bus.html')


@admin_bp.route('/buses/edit/<int:bus_id>', methods=['GET', 'POST'])
@admin_required
def edit_bus(bus_id):
    """Edit existing bus"""
    if request.method == 'POST':
        bus_number = request.form.get('bus_number')
        bus_type = request.form.get('bus_type')
        total_seats = request.form.get('total_seats')
        operator_name = request.form.get('operator_name')
        registration_number = request.form.get('registration_number')
        amenities = request.form.get('amenities')
        
        query = """
            UPDATE buses 
            SET bus_number = %s, bus_type = %s, total_seats = %s,
                operator_name = %s, registration_number = %s, amenities = %s
            WHERE bus_id = %s
        """
        result = execute_update(query, (bus_number, bus_type, total_seats,
                                       operator_name, registration_number, amenities, bus_id))
        
        if result:
            flash('Bus updated successfully', 'success')
            return redirect(url_for('admin.buses'))
        else:
            flash('Failed to update bus', 'error')
    
    bus = execute_single("SELECT * FROM buses WHERE bus_id = %s", (bus_id,))
    return render_template('admin/edit_bus.html', bus=bus)


@admin_bp.route('/buses/delete/<int:bus_id>', methods=['POST'])
@admin_required
def delete_bus(bus_id):
    """Delete bus"""
    # Check if bus has any schedules
    schedule_count = execute_single(
        "SELECT COUNT(*) as count FROM schedules WHERE bus_id = %s", 
        (bus_id,)
    )
    
    if schedule_count['count'] > 0:
        flash(f'Cannot delete bus. It has {schedule_count["count"]} schedule(s) associated with it. Please delete the schedules first.', 'error')
        return redirect(url_for('admin.buses'))
    
    result = execute_update("DELETE FROM buses WHERE bus_id = %s", (bus_id,))
    if result:
        flash('Bus deleted successfully', 'success')
    else:
        flash('Failed to delete bus', 'error')
    return redirect(url_for('admin.buses'))


@admin_bp.route('/schedules')
@admin_required
def schedules():
    """Manage schedules"""
    schedules = execute_query("""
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
        ORDER BY s.schedule_id ASC
    """)
    return render_template('admin/schedules.html', schedules=schedules)


@admin_bp.route('/schedules/add', methods=['GET', 'POST'])
@admin_required
def add_schedule():
    """Add new schedule"""
    if request.method == 'POST':
        route_id = request.form.get('route_id')
        bus_id = request.form.get('bus_id')
        departure_time = request.form.get('departure_time')
        arrival_time = request.form.get('arrival_time')
        departure_date = request.form.get('departure_date')
        fare_amount = request.form.get('fare_amount')
        
        # Get bus total seats
        bus = execute_single("SELECT total_seats FROM buses WHERE bus_id = %s", (bus_id,))
        available_seats = bus['total_seats']
        
        query = """
            INSERT INTO schedules 
            (route_id, bus_id, departure_time, arrival_time, departure_date, available_seats, fare_amount, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'Active')
        """
        result = execute_update(query, (route_id, bus_id, departure_time, arrival_time,
                                       departure_date, available_seats, fare_amount))
        
        if result:
            flash('Schedule added successfully', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Failed to add schedule', 'error')
    
    routes = execute_query("SELECT * FROM routes ORDER BY route_name")
    buses = execute_query("SELECT * FROM buses ORDER BY bus_number")
    return render_template('admin/add_schedule.html', routes=routes, buses=buses)


@admin_bp.route('/schedules/edit/<int:schedule_id>', methods=['GET', 'POST'])
@admin_required
def edit_schedule(schedule_id):
    """Edit existing schedule"""
    if request.method == 'POST':
        route_id = request.form.get('route_id')
        bus_id = request.form.get('bus_id')
        departure_time = request.form.get('departure_time')
        arrival_time = request.form.get('arrival_time')
        departure_date = request.form.get('departure_date')
        fare_amount = request.form.get('fare_amount')
        available_seats = request.form.get('available_seats')
        status = request.form.get('status')
        
        query = """
            UPDATE schedules 
            SET route_id = %s, bus_id = %s, departure_time = %s, arrival_time = %s,
                departure_date = %s, available_seats = %s, fare_amount = %s, status = %s
            WHERE schedule_id = %s
        """
        result = execute_update(query, (route_id, bus_id, departure_time, arrival_time,
                                       departure_date, available_seats, fare_amount, status, schedule_id))
        
        if result:
            flash('Schedule updated successfully', 'success')
            return redirect(url_for('admin.schedules'))
        else:
            flash('Failed to update schedule', 'error')
    
    schedule = execute_single("SELECT * FROM schedules WHERE schedule_id = %s", (schedule_id,))
    routes = execute_query("SELECT * FROM routes ORDER BY route_name")
    buses = execute_query("SELECT * FROM buses ORDER BY bus_number")
    return render_template('admin/edit_schedule.html', schedule=schedule, routes=routes, buses=buses)


@admin_bp.route('/schedules/delete/<int:schedule_id>', methods=['POST'])
@admin_required
def delete_schedule(schedule_id):
    """Delete schedule"""
    result = execute_update("DELETE FROM schedules WHERE schedule_id = %s", (schedule_id,))
    if result:
        flash('Schedule deleted successfully', 'success')
    else:
        flash('Failed to delete schedule', 'error')
    return redirect(url_for('admin.schedules'))


@admin_bp.route('/reports')
@admin_required
def reports():
    """View reports and analytics"""
    # Daily revenue report for today
    today_report = execute_query("""
        SELECT * FROM daily_revenue_report
        WHERE booking_date = CURDATE()
    """)
    
    # Route performance
    route_performance = execute_query("""
        SELECT 
            r.route_id,
            r.route_name,
            r.source_city,
            r.destination_city,
            COUNT(DISTINCT b.booking_id) as total_bookings,
            SUM(b.num_seats) as total_passengers,
            SUM(CASE WHEN b.booking_status = 'Confirmed' THEN b.total_amount ELSE 0 END) as total_revenue,
            CASE 
                WHEN COUNT(DISTINCT b.booking_id) > 0 
                THEN ROUND(SUM(CASE WHEN b.booking_status = 'Confirmed' THEN b.total_amount ELSE 0 END) / COUNT(DISTINCT b.booking_id), 2)
                ELSE 0 
            END as avg_booking_value
        FROM routes r
        LEFT JOIN schedules s ON r.route_id = s.route_id
        LEFT JOIN bookings b ON s.schedule_id = b.schedule_id
        GROUP BY r.route_id, r.route_name, r.source_city, r.destination_city
        ORDER BY total_revenue DESC
    """)
    
    # Top passengers
    top_passengers = call_procedure('get_top_passengers', (10,))
    
    # Monthly revenue trend
    monthly_revenue = execute_query("""
        SELECT 
            DATE_FORMAT(booking_date, '%Y-%m') as month,
            SUM(CASE WHEN booking_status = 'Confirmed' THEN total_amount ELSE 0 END) as revenue,
            COUNT(CASE WHEN booking_status = 'Confirmed' THEN 1 END) as bookings
        FROM bookings
        WHERE booking_date >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
        GROUP BY DATE_FORMAT(booking_date, '%Y-%m')
        ORDER BY month
    """)
    
    return render_template('admin/reports.html',
                         today_report=today_report,
                         route_performance=route_performance,
                         top_passengers=top_passengers,
                         monthly_revenue=monthly_revenue)


@admin_bp.route('/pending-payments')
@admin_required
def pending_payments():
    """View all pending payment approvals"""
    pending = execute_query("""
        SELECT 
            b.booking_id,
            b.transaction_id,
            b.bkash_number,
            b.payment_submitted_time,
            b.total_amount,
            b.seat_numbers,
            p.first_name,
            p.last_name,
            CONCAT(p.first_name, ' ', p.last_name) as passenger_name,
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
    """)
    
    return render_template('admin/pending_payments.html', pending_payments=pending)


@admin_bp.route('/approve-payment/<booking_id>', methods=['POST'])
@admin_required
def approve_payment(booking_id):
    """Approve a pending payment"""
    # Get booking details
    booking = execute_single("""
        SELECT * FROM bookings WHERE booking_id = %s AND payment_status = 'Pending_Approval'
    """, (booking_id,))
    
    if not booking:
        flash('Booking not found or already processed', 'error')
        return redirect(url_for('admin.pending_payments'))
    
    # Update booking status to confirmed and payment status to paid
    result = execute_update("""
        UPDATE bookings 
        SET booking_status = 'Confirmed', 
            payment_status = 'Paid'
        WHERE booking_id = %s
    """, (booking_id,))
    
    if result:
        # Create payment record
        execute_update("""
            INSERT INTO payments 
            (booking_id, payment_method, payment_amount, transaction_id, payment_status)
            VALUES (%s, 'bKash', %s, %s, 'Success')
        """, (booking_id, booking['total_amount'], booking['transaction_id']))
        
        flash(f'Payment approved successfully! Booking {booking_id} confirmed.', 'success')
    else:
        flash('Failed to approve payment. Please try again.', 'error')
    
    return redirect(url_for('admin.pending_payments'))


@admin_bp.route('/reject-payment/<booking_id>', methods=['POST'])
@admin_required
def reject_payment(booking_id):
    """Reject a pending payment and cancel the booking"""
    # Get booking details
    booking = execute_single("""
        SELECT * FROM bookings WHERE booking_id = %s AND payment_status = 'Pending_Approval'
    """, (booking_id,))
    
    if not booking:
        flash('Booking not found or already processed', 'error')
        return redirect(url_for('admin.pending_payments'))
    
    # Update booking status to cancelled and payment to failed
    from datetime import datetime
    result = execute_update("""
        UPDATE bookings 
        SET booking_status = 'Cancelled', 
            payment_status = 'Failed',
            cancellation_date = %s
        WHERE booking_id = %s
    """, (datetime.now(), booking_id))
    
    if result:
        # Release seats back to availability
        execute_update("""
            UPDATE seat_availability 
            SET is_available = TRUE, booking_id = NULL
            WHERE booking_id = %s
        """, (booking_id,))
        
        # Update schedule available seats
        execute_update("""
            UPDATE schedules 
            SET available_seats = available_seats + %s
            WHERE schedule_id = %s
        """, (booking['num_seats'], booking['schedule_id']))
        
        flash(f'Payment rejected. Booking {booking_id} cancelled and seats released.', 'success')
    else:
        flash('Failed to reject payment. Please try again.', 'error')
    
    return redirect(url_for('admin.pending_payments'))


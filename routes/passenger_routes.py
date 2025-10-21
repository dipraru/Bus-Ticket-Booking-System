"""
Passenger Management Routes
Handles passenger registration, login, profile, and booking history
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.connection import execute_query, execute_single, execute_update
from utils.scheduler import cancel_expired_bookings
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
import re

passenger_bp = Blueprint('passenger', __name__, url_prefix='/passenger')


def passenger_required(f):
    """Decorator to check if user is logged in as passenger"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('passenger_id'):
            flash('Please login to continue', 'error')
            return redirect(url_for('passenger.login'))
        # Prevent admin from accessing passenger routes
        if session.get('is_admin'):
            flash('Admins cannot access passenger features', 'error')
            return redirect(url_for('admin.dashboard'))
        return f(*args, **kwargs)
    return decorated_function


@passenger_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Passenger registration"""
    # Redirect if already logged in as passenger
    if session.get('passenger_id'):
        return redirect(url_for('index'))
    
    # Prevent admin from registering as passenger
    if session.get('is_admin'):
        flash('Admins cannot register as passengers. Please logout from admin panel first.', 'error')
        return redirect(url_for('admin.dashboard'))
    
    if request.method == 'POST':
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        age = request.form.get('age')
        gender = request.form.get('gender')
        address = request.form.get('address')
        city = request.form.get('city')
        
        # Validation
        if not all([first_name, last_name, email, phone, password, age]):
            flash('All required fields must be filled', 'error')
            return render_template('passenger/register.html')
        
        # Password validation
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('passenger/register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return render_template('passenger/register.html')
        
        # Email validation
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            flash('Invalid email address', 'error')
            return render_template('passenger/register.html')
        
        # Phone validation (10 digits)
        if not re.match(r"^\d{10}$", phone):
            flash('Phone number must be exactly 10 digits', 'error')
            return render_template('passenger/register.html')
        
        # Check if email already exists
        existing = execute_single(
            "SELECT passenger_id FROM passengers WHERE email = %s",
            (email,)
        )
        if existing:
            flash('Email already registered', 'error')
            return render_template('passenger/register.html')
        
        # Hash password
        password_hash = generate_password_hash(password)
        
        # Add +880 prefix to phone before storing
        full_phone = f"+880{phone}"
        
        # Insert passenger
        query = """
            INSERT INTO passengers 
            (first_name, last_name, email, phone, password_hash, age, gender, address, city)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        result = execute_update(query, (first_name, last_name, email, full_phone, password_hash, age, gender, address, city))
        
        if result:
            # Get the new passenger
            passenger = execute_single(
                "SELECT * FROM passengers WHERE email = %s",
                (email,)
            )
            # Clear any existing sessions and set passenger session
            session.clear()
            session['passenger_id'] = passenger['passenger_id']
            session['passenger_name'] = f"{passenger['first_name']} {passenger['last_name']}"
            flash('Registration successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Registration failed. Please try again.', 'error')
    
    return render_template('passenger/register.html')


@passenger_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Passenger login"""
    # Redirect if already logged in as passenger
    if session.get('passenger_id'):
        return redirect(url_for('index'))
    
    # Prevent admin from logging in as passenger
    if session.get('is_admin'):
        flash('You are logged in as admin. Please logout from admin panel first.', 'error')
        return redirect(url_for('admin.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Email and password are required', 'error')
            return render_template('passenger/login.html')
        
        # Verify passenger
        passenger = execute_single(
            "SELECT * FROM passengers WHERE email = %s",
            (email,)
        )
        
        if passenger and check_password_hash(passenger['password_hash'], password):
            # Clear any existing sessions and set passenger session
            session.clear()
            session['passenger_id'] = passenger['passenger_id']
            session['passenger_name'] = f"{passenger['first_name']} {passenger['last_name']}"
            flash(f"Welcome back, {passenger['first_name']}!", 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('passenger/login.html')


@passenger_bp.route('/logout')
def logout():
    """Passenger logout"""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('index'))


@passenger_bp.route('/profile')
@passenger_required
def profile():
    """View passenger profile"""
    passenger_id = session['passenger_id']
    
    # Get passenger details
    passenger = execute_single(
        "SELECT * FROM passengers WHERE passenger_id = %s",
        (passenger_id,)
    )
    
    # Get booking statistics
    stats = execute_single("""
        SELECT 
            COUNT(*) as total_bookings,
            SUM(CASE WHEN booking_status = 'Confirmed' THEN 1 ELSE 0 END) as confirmed_bookings,
            SUM(CASE WHEN booking_status = 'Cancelled' THEN 1 ELSE 0 END) as cancelled_bookings,
            SUM(CASE WHEN booking_status = 'Confirmed' THEN total_amount ELSE 0 END) as total_spent
        FROM bookings
        WHERE passenger_id = %s
    """, (passenger_id,))
    
    return render_template('passenger/profile.html', passenger=passenger, stats=stats)


@passenger_bp.route('/profile/edit', methods=['GET', 'POST'])
@passenger_required
def edit_profile():
    """Edit passenger profile"""
    passenger_id = session['passenger_id']
    
    if request.method == 'POST':
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        age = request.form.get('age')
        gender = request.form.get('gender')
        address = request.form.get('address')
        city = request.form.get('city')
        
        # Validation
        if not all([first_name, last_name, email, phone, age, gender]):
            flash('All required fields must be filled', 'error')
            return redirect(url_for('passenger.edit_profile'))
        
        # Email validation
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            flash('Invalid email address', 'error')
            return redirect(url_for('passenger.edit_profile'))
        
        # Phone validation (10 digits)
        if not re.match(r"^\d{10}$", phone):
            flash('Phone number must be exactly 10 digits', 'error')
            return redirect(url_for('passenger.edit_profile'))
        
        # Check if email is already used by another passenger
        existing = execute_single(
            "SELECT passenger_id FROM passengers WHERE email = %s AND passenger_id != %s",
            (email, passenger_id)
        )
        if existing:
            flash('Email already registered by another user', 'error')
            return redirect(url_for('passenger.edit_profile'))
        
        # Add +880 prefix to phone before storing
        full_phone = f"+880{phone}"
        
        query = """
            UPDATE passengers 
            SET first_name = %s, last_name = %s, email = %s, phone = %s, 
                age = %s, gender = %s, address = %s, city = %s
            WHERE passenger_id = %s
        """
        result = execute_update(query, (first_name, last_name, email, full_phone, age, gender, address, city, passenger_id))
        
        if result:
            session['passenger_name'] = f"{first_name} {last_name}"
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('passenger.profile'))
        else:
            flash('Update failed. Please try again.', 'error')
    
    passenger = execute_single(
        "SELECT * FROM passengers WHERE passenger_id = %s",
        (passenger_id,)
    )
    return render_template('passenger/edit_profile.html', passenger=passenger)


@passenger_bp.route('/profile/change-password', methods=['GET', 'POST'])
@passenger_required
def change_password():
    """Change passenger password"""
    passenger_id = session['passenger_id']
    
    if request.method == 'POST':
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not all([current_password, new_password, confirm_password]):
            flash('All fields are required', 'error')
            return render_template('passenger/change_password.html')
        
        # Check if new passwords match
        if new_password != confirm_password:
            flash('New passwords do not match', 'error')
            return render_template('passenger/change_password.html')
        
        # Check password length
        if len(new_password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return render_template('passenger/change_password.html')
        
        # Get current passenger
        passenger = execute_single(
            "SELECT password_hash FROM passengers WHERE passenger_id = %s",
            (passenger_id,)
        )
        
        # Verify current password
        if not check_password_hash(passenger['password_hash'], current_password):
            flash('Current password is incorrect', 'error')
            return render_template('passenger/change_password.html')
        
        # Hash new password
        new_password_hash = generate_password_hash(new_password)
        
        # Update password
        query = "UPDATE passengers SET password_hash = %s WHERE passenger_id = %s"
        result = execute_update(query, (new_password_hash, passenger_id))
        
        if result:
            flash('Password changed successfully!', 'success')
            return redirect(url_for('passenger.profile'))
        else:
            flash('Password change failed. Please try again.', 'error')
    
    return render_template('passenger/change_password.html')


@passenger_bp.route('/bookings', endpoint='bookings')
@passenger_required
def my_bookings():
    """View booking history"""
    passenger_id = session['passenger_id']
    
    # Auto-cancel any expired pending bookings before showing list
    try:
        cancel_expired_bookings()
    except Exception as exc:
        # Avoid breaking user flow if background cleanup fails
        print(f"Warning: auto-cancel check failed: {exc}")

    # Get all bookings with details using the view
    bookings = execute_query("""
        SELECT * FROM booking_summary
        WHERE passenger_id = %s
        ORDER BY booking_date DESC
    """, (passenger_id,))
    
    return render_template('passenger/my_bookings.html', bookings=bookings)


@passenger_bp.route('/booking/<booking_id>')
@passenger_required
def booking_details(booking_id):
    """View specific booking details"""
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
    
    return render_template('passenger/booking_details.html', booking=booking, payment=payment)


@passenger_bp.route('/confirm-ticket/<booking_id>', methods=['GET', 'POST'])
@passenger_required
def confirm_ticket(booking_id):
    """Confirm ticket with bKash payment"""
    passenger_id = session['passenger_id']
    
    # Get booking details
    booking = execute_single("""
        SELECT b.*, 
               r.route_name,
               r.source_city,
               r.destination_city,
               s.departure_date,
               s.departure_time
        FROM bookings b
        JOIN schedules s ON b.schedule_id = s.schedule_id
        JOIN routes r ON s.route_id = r.route_id
        WHERE b.booking_id = %s AND b.passenger_id = %s
    """, (booking_id, passenger_id))
    
    if not booking:
        flash('Booking not found', 'error')
        return redirect(url_for('passenger.bookings'))
    
    # Check if already confirmed or pending approval
    if booking['payment_status'] in ['Paid', 'Pending_Approval']:
        flash('This booking is already confirmed or awaiting payment approval', 'info')
        return redirect(url_for('passenger.booking_details', booking_id=booking_id))
    
    # Check if cancelled
    if booking['booking_status'] == 'Cancelled':
        flash('This booking has been cancelled', 'error')
        return redirect(url_for('passenger.bookings'))
    
    if request.method == 'POST':
        transaction_id = request.form.get('transaction_id', '').strip()
        
        if not transaction_id or len(transaction_id) < 10:
            flash('Please provide a valid transaction ID (minimum 10 characters)', 'error')
            return render_template('passenger/confirm_ticket.html', booking=booking)
        
        # Update booking with transaction ID and set status to pending approval
        result = execute_update("""
            UPDATE bookings 
            SET transaction_id = %s,
                payment_status = 'Pending_Approval',
                payment_submitted_time = NOW()
            WHERE booking_id = %s
              AND payment_status = 'Pending'
              AND booking_status = 'Pending'
        """, (transaction_id, booking_id))
        
        if result:
            # Update seat availability
            seats = booking['seat_numbers'].split(',')
            for seat in seats:
                seat = seat.strip()
                execute_update("""
                    UPDATE seat_availability 
                    SET is_available = FALSE, booking_id = %s
                    WHERE schedule_id = %s AND seat_number = %s
                """, (booking_id, booking['schedule_id'], seat))
            
            # Update schedule available seats
            execute_update("""
                UPDATE schedules 
                SET available_seats = GREATEST(0, available_seats - %s)
                WHERE schedule_id = %s
            """, (booking['num_seats'], booking['schedule_id']))
            
            flash('Payment submitted successfully! Your transaction is pending admin approval.', 'success')
            return redirect(url_for('passenger.booking_details', booking_id=booking_id))
        elif result == 0:
            flash('This booking is no longer pending or payment has already been submitted.', 'info')
            return redirect(url_for('passenger.booking_details', booking_id=booking_id))
        else:
            flash('Failed to submit payment. Please try again.', 'error')
    
    return render_template('passenger/confirm_ticket.html', booking=booking)


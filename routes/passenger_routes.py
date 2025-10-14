"""
Passenger Management Routes
Handles passenger registration, login, profile, and booking history
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.connection import execute_query, execute_single, execute_update
from functools import wraps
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
        age = request.form.get('age')
        gender = request.form.get('gender')
        address = request.form.get('address')
        city = request.form.get('city')
        
        # Validation
        if not all([first_name, last_name, email, phone, age]):
            flash('All required fields must be filled', 'error')
            return render_template('passenger/register.html')
        
        # Email validation
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            flash('Invalid email address', 'error')
            return render_template('passenger/register.html')
        
        # Check if email already exists
        existing = execute_single(
            "SELECT passenger_id FROM passengers WHERE email = %s",
            (email,)
        )
        if existing:
            flash('Email already registered', 'error')
            return render_template('passenger/register.html')
        
        # Insert passenger
        query = """
            INSERT INTO passengers 
            (first_name, last_name, email, phone, age, gender, address, city)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        result = execute_update(query, (first_name, last_name, email, phone, age, gender, address, city))
        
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
        phone = request.form.get('phone')
        
        if not email or not phone:
            flash('Email and phone are required', 'error')
            return render_template('passenger/login.html')
        
        # Verify passenger
        passenger = execute_single(
            "SELECT * FROM passengers WHERE email = %s AND phone = %s",
            (email, phone)
        )
        
        if passenger:
            # Clear any existing sessions and set passenger session
            session.clear()
            session['passenger_id'] = passenger['passenger_id']
            session['passenger_name'] = f"{passenger['first_name']} {passenger['last_name']}"
            flash(f"Welcome back, {passenger['first_name']}!", 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid credentials', 'error')
    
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
def edit_profile():
    """Edit passenger profile"""
    if 'passenger_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('passenger.login'))
    
    passenger_id = session['passenger_id']
    
    if request.method == 'POST':
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        phone = request.form.get('phone')
        age = request.form.get('age')
        gender = request.form.get('gender')
        address = request.form.get('address')
        city = request.form.get('city')
        
        query = """
            UPDATE passengers 
            SET first_name = %s, last_name = %s, phone = %s, 
                age = %s, gender = %s, address = %s, city = %s
            WHERE passenger_id = %s
        """
        result = execute_update(query, (first_name, last_name, phone, age, gender, address, city, passenger_id))
        
        if result:
            session['passenger_name'] = f"{first_name} {last_name}"
            flash('Profile updated successfully', 'success')
            return redirect(url_for('passenger.profile'))
        else:
            flash('Update failed', 'error')
    
    passenger = execute_single(
        "SELECT * FROM passengers WHERE passenger_id = %s",
        (passenger_id,)
    )
    return render_template('passenger/edit_profile.html', passenger=passenger)


@passenger_bp.route('/bookings')
def bookings():
    """View booking history"""
    if 'passenger_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('passenger.login'))
    
    passenger_id = session['passenger_id']
    
    # Get all bookings with details using the view
    bookings = execute_query("""
        SELECT * FROM booking_summary
        WHERE passenger_id = %s
        ORDER BY booking_date DESC
    """, (passenger_id,))
    
    return render_template('passenger/bookings.html', bookings=bookings)


@passenger_bp.route('/booking/<booking_id>')
def booking_details(booking_id):
    """View specific booking details"""
    if 'passenger_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('passenger.login'))
    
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

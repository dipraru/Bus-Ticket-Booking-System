"""
Passenger Management Routes
Handles passenger registration, authentication, profile updates, and bookings.
"""

from functools import wraps
import logging
import re

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from database.connection import execute_query, execute_single, execute_update
from utils.scheduler import cancel_expired_bookings

logger = logging.getLogger(__name__)

passenger_bp = Blueprint('passenger', __name__, url_prefix='/passenger')

VALID_GENDERS = {'Male', 'Female', 'Other'}


def passenger_required(f):
    """Restrict routes to authenticated passengers."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('passenger_id'):
            flash('Please login to continue.', 'error')
            return redirect(url_for('passenger.login'))
        if session.get('is_admin'):
            flash('Admins cannot access passenger features.', 'error')
            return redirect(url_for('admin.dashboard'))
        return f(*args, **kwargs)
    return decorated_function


@passenger_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Register a new passenger account."""
    if session.get('passenger_id'):
        return redirect(url_for('index'))

    if session.get('is_admin'):
        flash('Admins cannot register as passengers. Please logout from the admin panel first.', 'error')
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        first_name = (request.form.get('first_name') or '').strip()
        last_name = (request.form.get('last_name') or '').strip()
        email = (request.form.get('email') or '').strip().lower()
        phone = (request.form.get('phone') or '').strip()
        password = request.form.get('password') or ''
        confirm_password = request.form.get('confirm_password') or ''
        age_raw = (request.form.get('age') or '').strip()
        gender = (request.form.get('gender') or '').strip()
        address = (request.form.get('address') or '').strip()
        city = (request.form.get('city') or '').strip()

        if not all([first_name, last_name, email, phone, password, age_raw, gender]):
            flash('All required fields must be filled.', 'error')
            return render_template('passenger/register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('passenger/register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('passenger/register.html')

        if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
            flash('Invalid email address.', 'error')
            return render_template('passenger/register.html')

        if not re.match(r'^\d{10}$', phone):
            flash('Phone number must be exactly 10 digits.', 'error')
            return render_template('passenger/register.html')

        try:
            age = int(age_raw)
            if not (1 <= age <= 119):
                raise ValueError
        except ValueError:
            flash('Age must be between 1 and 119.', 'error')
            return render_template('passenger/register.html')

        if gender not in VALID_GENDERS:
            flash('Please select a valid gender.', 'error')
            return render_template('passenger/register.html')

        existing = execute_single(
            'SELECT passenger_id FROM passengers WHERE email = %s',
            (email,),
        )
        if existing:
            flash('Email is already registered.', 'error')
            return render_template('passenger/register.html')

        password_hash = generate_password_hash(password)
        full_phone = f"+880{phone}"

        result = execute_update("""
            INSERT INTO passengers
                (first_name, last_name, email, phone, password_hash, age, gender, address, city)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (first_name, last_name, email, full_phone, password_hash, age, gender, address, city))

        if result:
            passenger = execute_single(
                'SELECT passenger_id, first_name, last_name FROM passengers WHERE email = %s',
                (email,),
            )
            session.clear()
            session['passenger_id'] = passenger['passenger_id']
            session['passenger_name'] = f"{passenger['first_name']} {passenger['last_name']}"
            flash('Registration successful!', 'success')
            return redirect(url_for('index'))

        flash('Registration failed. Please try again.', 'error')

    return render_template('passenger/register.html')


@passenger_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Authenticate an existing passenger."""
    if session.get('passenger_id'):
        return redirect(url_for('index'))

    if session.get('is_admin'):
        flash('You are logged in as admin. Please logout from the admin panel first.', 'error')
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        email = (request.form.get('email') or '').strip().lower()
        password = request.form.get('password') or ''

        if not email or not password:
            flash('Email and password are required.', 'error')
            return render_template('passenger/login.html')

        passenger = execute_single(
            'SELECT passenger_id, first_name, last_name, password_hash FROM passengers WHERE email = %s',
            (email,),
        )

        if passenger and check_password_hash(passenger['password_hash'], password):
            session.clear()
            session['passenger_id'] = passenger['passenger_id']
            session['passenger_name'] = f"{passenger['first_name']} {passenger['last_name']}"
            flash(f"Welcome back, {passenger['first_name']}!", 'success')
            return redirect(url_for('index'))

        flash('Invalid email or password.', 'error')

    return render_template('passenger/login.html')


@passenger_bp.route('/logout')
def logout():
    """Clear the passenger session."""
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('index'))


@passenger_bp.route('/profile')
@passenger_required
def profile():
    """Display the authenticated passenger's profile and booking stats."""
    passenger_id = session['passenger_id']

    passenger = execute_single(
        'SELECT * FROM passengers WHERE passenger_id = %s',
        (passenger_id,),
    )
    if not passenger:
        session.clear()
        flash('Account not found. Please login again.', 'error')
        return redirect(url_for('passenger.login'))

    stats = execute_single("""
        SELECT
            COUNT(*) AS total_bookings,
            SUM(CASE WHEN booking_status = 'Confirmed' THEN 1 ELSE 0 END) AS confirmed_bookings,
            SUM(CASE WHEN booking_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_bookings,
            COALESCE(SUM(CASE WHEN booking_status = 'Confirmed' THEN total_amount ELSE 0 END), 0) AS total_spent
        FROM bookings
        WHERE passenger_id = %s
    """, (passenger_id,)) or {
        'total_bookings': 0,
        'confirmed_bookings': 0,
        'cancelled_bookings': 0,
        'total_spent': 0,
    }

    return render_template('passenger/profile.html', passenger=passenger, stats=stats)


@passenger_bp.route('/profile/edit', methods=['GET', 'POST'])
@passenger_required
def edit_profile():
    """Update passenger profile details."""
    passenger_id = session['passenger_id']

    if request.method == 'POST':
        first_name = (request.form.get('first_name') or '').strip()
        last_name = (request.form.get('last_name') or '').strip()
        email = (request.form.get('email') or '').strip().lower()
        phone = (request.form.get('phone') or '').strip()
        age_raw = (request.form.get('age') or '').strip()
        gender = (request.form.get('gender') or '').strip()
        address = (request.form.get('address') or '').strip()
        city = (request.form.get('city') or '').strip()

        if not all([first_name, last_name, email, phone, age_raw, gender]):
            flash('All required fields must be filled.', 'error')
            return redirect(url_for('passenger.edit_profile'))

        if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
            flash('Invalid email address.', 'error')
            return redirect(url_for('passenger.edit_profile'))

        if not re.match(r'^\d{10}$', phone):
            flash('Phone number must be exactly 10 digits.', 'error')
            return redirect(url_for('passenger.edit_profile'))

        try:
            age = int(age_raw)
            if not (1 <= age <= 119):
                raise ValueError
        except ValueError:
            flash('Age must be between 1 and 119.', 'error')
            return redirect(url_for('passenger.edit_profile'))

        if gender not in VALID_GENDERS:
            flash('Please select a valid gender.', 'error')
            return redirect(url_for('passenger.edit_profile'))

        existing = execute_single(
            'SELECT passenger_id FROM passengers WHERE email = %s AND passenger_id != %s',
            (email, passenger_id),
        )
        if existing:
            flash('Email is already registered by another user.', 'error')
            return redirect(url_for('passenger.edit_profile'))

        full_phone = f"+880{phone}"
        result = execute_update("""
            UPDATE passengers
            SET first_name = %s, last_name = %s, email = %s, phone = %s,
                age = %s, gender = %s, address = %s, city = %s
            WHERE passenger_id = %s
        """, (first_name, last_name, email, full_phone, age, gender, address, city, passenger_id))

        if result is not None:
            session['passenger_name'] = f"{first_name} {last_name}"
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('passenger.profile'))

        flash('Update failed. Please try again.', 'error')

    passenger = execute_single(
        'SELECT * FROM passengers WHERE passenger_id = %s',
        (passenger_id,),
    )
    return render_template('passenger/edit_profile.html', passenger=passenger)


@passenger_bp.route('/profile/change-password', methods=['GET', 'POST'])
@passenger_required
def change_password():
    """Change the authenticated passenger's password."""
    passenger_id = session['passenger_id']

    if request.method == 'POST':
        current_password = request.form.get('current_password') or ''
        new_password = request.form.get('new_password') or ''
        confirm_password = request.form.get('confirm_password') or ''

        if not all([current_password, new_password, confirm_password]):
            flash('All fields are required.', 'error')
            return render_template('passenger/change_password.html')

        if new_password != confirm_password:
            flash('New passwords do not match.', 'error')
            return render_template('passenger/change_password.html')

        if len(new_password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('passenger/change_password.html')

        passenger = execute_single(
            'SELECT password_hash FROM passengers WHERE passenger_id = %s',
            (passenger_id,),
        )
        if not passenger or not check_password_hash(passenger['password_hash'], current_password):
            flash('Current password is incorrect.', 'error')
            return render_template('passenger/change_password.html')

        new_password_hash = generate_password_hash(new_password)
        result = execute_update(
            'UPDATE passengers SET password_hash = %s WHERE passenger_id = %s',
            (new_password_hash, passenger_id),
        )

        if result is not None:
            flash('Password changed successfully!', 'success')
            return redirect(url_for('passenger.profile'))

        flash('Password change failed. Please try again.', 'error')

    return render_template('passenger/change_password.html')


@passenger_bp.route('/bookings', endpoint='bookings')
@passenger_required
def my_bookings():
    """View booking history for the authenticated passenger."""
    passenger_id = session['passenger_id']

    try:
        cancel_expired_bookings()
    except Exception as exc:
        logger.warning("On-demand booking expiry check failed: %s", exc)

    bookings = execute_query("""
        SELECT * FROM booking_summary
        WHERE passenger_id = %s
        ORDER BY booking_date DESC
    """, (passenger_id,)) or []

    return render_template('passenger/my_bookings.html', bookings=bookings)


@passenger_bp.route('/booking/<booking_id>')
@passenger_required
def booking_details(booking_id):
    """View detailed information for a specific booking."""
    passenger_id = session['passenger_id']

    booking = execute_single("""
        SELECT * FROM booking_summary
        WHERE booking_id = %s AND passenger_id = %s
    """, (booking_id, passenger_id))

    if not booking:
        flash('Booking not found.', 'error')
        return redirect(url_for('passenger.bookings'))

    payment = execute_single(
        'SELECT * FROM payments WHERE booking_id = %s',
        (booking_id,),
    )

    return render_template('passenger/booking_details.html', booking=booking, payment=payment)


@passenger_bp.route('/confirm-ticket/<booking_id>', methods=['GET', 'POST'])
@passenger_required
def confirm_ticket(booking_id):
    """Submit a bKash transaction ID to request admin verification."""
    passenger_id = session['passenger_id']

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
        flash('Booking not found.', 'error')
        return redirect(url_for('passenger.bookings'))

    if booking['payment_status'] in ('Paid', 'Pending_Approval'):
        flash('This booking is already confirmed or awaiting payment approval.', 'info')
        return redirect(url_for('passenger.booking_details', booking_id=booking_id))

    if booking['booking_status'] == 'Cancelled':
        flash('This booking has been cancelled.', 'error')
        return redirect(url_for('passenger.bookings'))

    if request.method == 'POST':
        transaction_id = (request.form.get('transaction_id') or '').strip()

        if not re.match(r'^[A-Za-z0-9]{10,100}$', transaction_id):
            flash('Transaction ID must be 10-100 alphanumeric characters.', 'error')
            return render_template('passenger/confirm_ticket.html', booking=booking)

        duplicate = execute_single(
            'SELECT booking_id FROM bookings WHERE transaction_id = %s',
            (transaction_id,),
        )
        if duplicate:
            flash('This transaction ID has already been submitted for another booking.', 'error')
            return render_template('passenger/confirm_ticket.html', booking=booking)

        result = execute_update("""
            UPDATE bookings
            SET transaction_id = %s,
                payment_status = 'Pending_Approval',
                payment_submitted_time = NOW()
            WHERE booking_id = %s
              AND passenger_id = %s
              AND payment_status = 'Pending'
              AND booking_status = 'Pending'
        """, (transaction_id, booking_id, passenger_id))

        if result:
            flash('Payment submitted successfully! Your transaction is pending admin approval.', 'success')
            return redirect(url_for('passenger.booking_details', booking_id=booking_id))
        if result == 0:
            flash('This booking is no longer pending or payment has already been submitted.', 'info')
            return redirect(url_for('passenger.booking_details', booking_id=booking_id))

        flash('Failed to submit payment. Please try again.', 'error')

    return render_template('passenger/confirm_ticket.html', booking=booking)

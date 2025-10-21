"""
Bus Ticket Booking System - Main Application
Flask web application demonstrating advanced database concepts
"""

from flask import Flask, render_template, request, session, redirect, url_for, flash
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import routes
from routes.passenger_routes import passenger_bp
from routes.booking_routes import booking_bp
from routes.admin_routes import admin_bp
from routes.api_routes import api_bp

# Import database utilities
from database.connection import test_connection, execute_query, execute_single

# Import scheduler
from utils.scheduler import start_scheduler, stop_scheduler
import atexit

# Create Flask application
app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')

# Start background scheduler for automatic booking cancellation
scheduler = start_scheduler()

# Register cleanup on app shutdown
atexit.register(lambda: stop_scheduler(scheduler))

# Register blueprints
app.register_blueprint(passenger_bp)
app.register_blueprint(booking_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(api_bp)

# Template filters
@app.template_filter('datetimeformat')
def datetimeformat(value, format='%Y-%m-%d %H:%M'):
    """Format datetime objects"""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return value.strftime(format)

@app.template_filter('timeformat')
def timeformat(value):
    """Format time or timedelta objects to HH:MM"""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, timedelta):
        # Convert timedelta to hours:minutes format
        total_seconds = int(value.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        return f"{hours:02d}:{minutes:02d}"
    # If it's a time or datetime object
    return value.strftime('%H:%M')

@app.template_filter('currency')
def currency_filter(value):
    """Format currency values in Bangladeshi Taka"""
    if value is None:
        return "৳0.00"
    return f"৳{float(value):,.2f}"

# Context processor for global template variables
@app.context_processor
def inject_globals():
    """Inject global variables into templates"""
    return {
        'current_year': datetime.now().year,
        'app_name': 'Bus Ticket Booking System',
        'datetime': datetime,
        'timedelta': timedelta
    }

# Routes
@app.route('/')
def index():
    """Home page with search form"""
    # Redirect admin to admin panel
    if session.get('is_admin'):
        flash('You are logged in as admin. Access admin features from the admin panel.', 'info')
        return redirect(url_for('admin.dashboard'))
    
    # Get unique cities for dropdown
    cities = execute_query("""
        SELECT DISTINCT source_city as city FROM routes
        UNION
        SELECT DISTINCT destination_city as city FROM routes
        ORDER BY city
    """)
    
    # Get featured routes
    featured_routes = execute_query("""
        SELECT 
            r.*,
            COUNT(DISTINCT s.schedule_id) as schedule_count
        FROM routes r
        LEFT JOIN schedules s ON r.route_id = s.route_id
        WHERE s.status = 'Active' AND s.departure_date >= CURDATE()
        GROUP BY r.route_id
        ORDER BY schedule_count DESC
        LIMIT 6
    """)
    
    # Get statistics for homepage
    stats = execute_single("""
        SELECT 
            (SELECT COUNT(*) FROM routes) as total_routes,
            (SELECT COUNT(*) FROM buses) as total_buses,
            (SELECT COUNT(*) FROM bookings WHERE booking_status = 'Confirmed') as total_bookings,
            (SELECT COUNT(*) FROM passengers) as total_passengers
    """)
    
    return render_template('index.html', 
                         cities=cities, 
                         featured_routes=featured_routes,
                         stats=stats)


@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')


@app.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html')


@app.route('/search-results')
def search_results():
    """Search results page (redirect from home search)"""
    # Redirect admin to admin panel
    if session.get('is_admin'):
        flash('Admins cannot search for tickets. Use the admin panel for management.', 'info')
        return redirect(url_for('admin.dashboard'))
    
    source = request.args.get('source')
    destination = request.args.get('destination')
    date = request.args.get('date')
    
    if not all([source, destination, date]):
        return render_template('search_results.html', schedules=[], error="Please fill all search fields")
    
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
    
    return render_template('search_results.html', 
                         schedules=schedules,
                         source=source,
                         destination=destination,
                         date=date)


@app.route('/routes')
def routes():
    """View all routes"""
    # Redirect admin to admin panel
    if session.get('is_admin'):
        flash('Access route management from the admin panel.', 'info')
        return redirect(url_for('admin.routes'))
    
    all_routes = execute_query("""
        SELECT 
            r.*,
            COUNT(DISTINCT s.schedule_id) as schedule_count,
            MIN(s.fare_amount) as min_fare
        FROM routes r
        LEFT JOIN schedules s ON r.route_id = s.route_id 
            AND s.status = 'Active' 
            AND s.departure_date >= CURDATE()
        GROUP BY r.route_id
        ORDER BY r.route_name
    """)
    
    return render_template('routes.html', routes=all_routes)


@app.route('/route/<int:route_id>')
def route_details(route_id):
    """View route details with schedules"""
    # Redirect admin to admin panel
    if session.get('is_admin'):
        flash('Access route details from the admin panel.', 'info')
        return redirect(url_for('admin.routes'))
    
    route = execute_single("""
        SELECT * FROM routes WHERE route_id = %s
    """, (route_id,))
    
    if not route:
        return render_template('404.html'), 404
    
    # Get schedules for this route
    schedules = execute_query("""
        SELECT 
            s.*,
            b.bus_number,
            b.bus_type,
            b.total_seats,
            b.amenities,
            b.operator_name
        FROM schedules s
        INNER JOIN buses b ON s.bus_id = b.bus_id
        WHERE s.route_id = %s 
          AND s.status = 'Active'
          AND s.departure_date >= CURDATE()
        ORDER BY s.departure_date, s.departure_time
    """, (route_id,))
    
    return render_template('route_details.html', route=route, schedules=schedules)


# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    """404 error handler"""
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_server_error(e):
    """500 error handler"""
    return render_template('500.html'), 500


# Application startup
if __name__ == '__main__':
    # Test database connection
    print("\n" + "="*50)
    print("Bus Ticket Booking System")
    print("="*50)
    test_connection()
    print("="*50 + "\n")
    
    # Run Flask application
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True') == 'True'
    
    print(f"Starting Flask application on http://localhost:{port}")
    print(f"Debug mode: {debug}\n")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug
    )

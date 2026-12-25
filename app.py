"""
Bus Ticket Booking System - Main Flask Application
"""

import atexit
from datetime import datetime, timedelta
import logging
import os

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, session, url_for

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
)
logger = logging.getLogger(__name__)

from database.connection import execute_query, execute_single, test_connection
from routes.admin_routes import admin_bp
from routes.api_routes import api_bp
from routes.booking_routes import booking_bp
from routes.passenger_routes import passenger_bp
from utils.scheduler import start_scheduler, stop_scheduler

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# Register blueprints
app.register_blueprint(passenger_bp)
app.register_blueprint(booking_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(api_bp)

# Start background scheduler once (avoid duplicate jobs under Flask's debug reloader)
_debug_enabled = os.getenv('FLASK_DEBUG', 'False').lower() in ('1', 'true', 'yes')
scheduler = None
if not _debug_enabled or os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
    scheduler = start_scheduler()
    atexit.register(lambda: stop_scheduler(scheduler))


# Template filters
@app.template_filter('datetimeformat')
def datetimeformat(value, fmt='%Y-%m-%d %H:%M'):
    """Format datetime objects for display."""
    if value is None:
        return ''
    if isinstance(value, str):
        return value
    return value.strftime(fmt)


@app.template_filter('timeformat')
def timeformat(value):
    """Format time or MySQL timedelta values as HH:MM."""
    if value is None:
        return ''
    if isinstance(value, str):
        return value
    if isinstance(value, timedelta):
        total_seconds = int(value.total_seconds())
        hours = (total_seconds // 3600) % 24
        minutes = (total_seconds % 3600) // 60
        return f"{hours:02d}:{minutes:02d}"
    return value.strftime('%H:%M')


@app.template_filter('currency')
def currency_filter(value):
    """Format numeric amounts in Bangladeshi Taka (BDT)."""
    if value is None:
        return '৳0.00'
    return f"৳{float(value):,.2f}"


@app.context_processor
def inject_globals():
    """Inject shared variables into all Jinja templates."""
    return {
        'current_year': datetime.now().year,
        'app_name': 'Bus Ticket Booking System',
        'datetime': datetime,
        'timedelta': timedelta,
    }


@app.route('/')
def index():
    """Home page with bus search form, popular routes, and live statistics."""
    if session.get('is_admin'):
        flash('You are logged in as admin. Access management tools from the admin panel.', 'info')
        return redirect(url_for('admin.dashboard'))

    cities = execute_query("""
        SELECT DISTINCT source_city AS city FROM routes
        UNION
        SELECT DISTINCT destination_city AS city FROM routes
        ORDER BY city
    """) or []

    featured_routes = execute_query("""
        SELECT
            r.*,
            COUNT(DISTINCT s.schedule_id) AS schedule_count
        FROM routes r
        LEFT JOIN schedules s
            ON r.route_id = s.route_id
            AND s.status = 'Active'
            AND s.departure_date >= CURDATE()
        GROUP BY r.route_id
        ORDER BY schedule_count DESC, r.route_id ASC
        LIMIT 6
    """) or []

    stats = execute_single("""
        SELECT
            (SELECT COUNT(*) FROM routes) AS total_routes,
            (SELECT COUNT(*) FROM buses) AS total_buses,
            (SELECT COUNT(*) FROM bookings WHERE booking_status = 'Confirmed') AS total_bookings,
            (SELECT COUNT(*) FROM passengers) AS total_passengers
    """) or {
        'total_routes': 0,
        'total_buses': 0,
        'total_bookings': 0,
        'total_passengers': 0,
    }

    return render_template(
        'index.html',
        cities=cities,
        featured_routes=featured_routes,
        stats=stats,
    )


@app.route('/search-results')
def search_results():
    """Display active schedules matching the passenger's search query."""
    if session.get('is_admin'):
        flash('Admins cannot search for tickets. Use the admin panel for management.', 'info')
        return redirect(url_for('admin.dashboard'))

    source = (request.args.get('source') or '').strip()
    destination = (request.args.get('destination') or '').strip()
    date = (request.args.get('date') or '').strip()

    if not all([source, destination, date]):
        return render_template(
            'search_results.html',
            schedules=[],
            source=source,
            destination=destination,
            date=date,
            error='Please fill in all search fields.',
        )

    if source == destination:
        flash('Source and destination cities must be different.', 'error')
        return redirect(url_for('index'))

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
    """, (source, destination, date)) or []

    return render_template(
        'search_results.html',
        schedules=schedules,
        source=source,
        destination=destination,
        date=date,
    )


@app.route('/routes')
def routes():
    """List all bus routes with upcoming schedule counts."""
    if session.get('is_admin'):
        flash('Access route management from the admin panel.', 'info')
        return redirect(url_for('admin.routes'))

    all_routes = execute_query("""
        SELECT
            r.*,
            COUNT(DISTINCT s.schedule_id) AS schedule_count,
            MIN(s.fare_amount) AS min_fare
        FROM routes r
        LEFT JOIN schedules s
            ON r.route_id = s.route_id
            AND s.status = 'Active'
            AND s.departure_date >= CURDATE()
        GROUP BY r.route_id
        ORDER BY r.route_name
    """) or []

    return render_template('routes.html', routes=all_routes)


@app.route('/route/<int:route_id>')
def route_details(route_id):
    """Display details and upcoming schedules for a specific route."""
    if session.get('is_admin'):
        flash('Access route details from the admin panel.', 'info')
        return redirect(url_for('admin.routes'))

    route = execute_single('SELECT * FROM routes WHERE route_id = %s', (route_id,))
    if not route:
        return render_template('404.html'), 404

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
    """, (route_id,)) or []

    return render_template('route_details.html', route=route, schedules=schedules)


@app.errorhandler(404)
def page_not_found(_error):
    """404 error handler."""
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_server_error(_error):
    """500 error handler."""
    return render_template('500.html'), 500


if __name__ == '__main__':
    test_connection()
    port = int(os.getenv('FLASK_PORT', '5000'))
    logger.info("Starting Bus Ticket Booking System on http://127.0.0.1:%s (debug=%s)", port, _debug_enabled)
    app.run(host='0.0.0.0', port=port, debug=_debug_enabled)

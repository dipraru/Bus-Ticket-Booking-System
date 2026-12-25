"""
REST API Routes
JSON endpoints for schedule search, seat availability, fare calculation,
and authenticated booking/analytics queries.
"""

from datetime import date, datetime, time, timedelta
from decimal import Decimal
from functools import wraps

from flask import Blueprint, jsonify, request, session

from database.connection import execute_query, execute_single

api_bp = Blueprint('api', __name__, url_prefix='/api')


def _serialize_value(value):
    """Convert MySQL Python driver types into JSON-safe primitives."""
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, timedelta):
        total_seconds = int(value.total_seconds())
        hours = (total_seconds // 3600) % 24
        minutes = (total_seconds % 3600) // 60
        return f"{hours:02d}:{minutes:02d}"
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    return value


def _serialize_row(row):
    """Serialize a single dictionary row for JSON responses."""
    if not row:
        return row
    return {key: _serialize_value(val) for key, val in row.items()}


def _serialize_rows(rows):
    """Serialize a list of dictionary rows for JSON responses."""
    if not rows:
        return []
    return [_serialize_row(row) for row in rows]


def api_admin_required(f):
    """Return 401 JSON if the caller is not an authenticated admin."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('is_admin'):
            return jsonify({'success': False, 'error': 'Admin authentication required'}), 401
        return f(*args, **kwargs)
    return decorated


@api_bp.route('/routes', methods=['GET'])
def get_routes():
    """List all bus routes."""
    routes = execute_query('SELECT * FROM routes ORDER BY route_name') or []
    return jsonify({'success': True, 'data': _serialize_rows(routes)})


@api_bp.route('/cities', methods=['GET'])
def get_cities():
    """Return distinct cities across all route origins and destinations."""
    cities = execute_query("""
        SELECT DISTINCT source_city AS city FROM routes
        UNION
        SELECT DISTINCT destination_city AS city FROM routes
        ORDER BY city
    """) or []
    return jsonify({'success': True, 'data': _serialize_rows(cities)})


@api_bp.route('/schedules', methods=['GET'])
def get_schedules():
    """Search active schedules with optional source, destination, and date filters."""
    source = request.args.get('source')
    destination = request.args.get('destination')
    departure_date = request.args.get('date')

    query = """
        SELECT
            s.schedule_id,
            r.route_name,
            r.source_city,
            r.destination_city,
            s.departure_date,
            s.departure_time,
            s.arrival_time,
            b.bus_number,
            b.bus_type,
            b.operator_name,
            s.available_seats,
            s.fare_amount
        FROM schedules s
        INNER JOIN routes r ON s.route_id = r.route_id
        INNER JOIN buses b ON s.bus_id = b.bus_id
        WHERE s.status = 'Active' AND s.available_seats > 0
    """
    params = []

    if source:
        query += ' AND r.source_city = %s'
        params.append(source)

    if destination:
        query += ' AND r.destination_city = %s'
        params.append(destination)

    if departure_date:
        query += ' AND s.departure_date = %s'
        params.append(departure_date)

    query += ' ORDER BY s.departure_date, s.departure_time'

    schedules = execute_query(query, tuple(params)) or []
    return jsonify({'success': True, 'data': _serialize_rows(schedules)})


@api_bp.route('/available-seats/<int:schedule_id>', methods=['GET'])
def get_available_seats(schedule_id):
    """Return available and booked seat numbers for a schedule."""
    available = execute_query("""
        SELECT seat_number
        FROM seat_availability
        WHERE schedule_id = %s AND is_available = TRUE
        ORDER BY seat_number
    """, (schedule_id,)) or []

    booked = execute_query("""
        SELECT seat_number
        FROM seat_availability
        WHERE schedule_id = %s AND is_available = FALSE
        ORDER BY seat_number
    """, (schedule_id,)) or []

    return jsonify({
        'success': True,
        'available': [seat['seat_number'] for seat in available],
        'booked': [seat['seat_number'] for seat in booked],
    })


@api_bp.route('/fare-calculator', methods=['POST'])
def calculate_fare():
    """Calculate total fare using the MySQL `calculate_total_fare` function."""
    data = request.get_json(silent=True) or {}
    try:
        base_fare = float(data.get('base_fare'))
        num_seats = int(data.get('num_seats'))
        if base_fare < 0 or num_seats <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({'success': False, 'error': 'Provide valid base_fare (>= 0) and num_seats (> 0)'}), 400

    result = execute_single(
        'SELECT calculate_total_fare(%s, %s) AS total_fare',
        (base_fare, num_seats),
    )
    if not result or result['total_fare'] is None:
        return jsonify({'success': False, 'error': 'Fare calculation failed'}), 500

    total_fare = float(result['total_fare'])
    return jsonify({
        'success': True,
        'base_fare': base_fare,
        'num_seats': num_seats,
        'total_fare': total_fare,
        'charges': round(total_fare - (base_fare * num_seats), 2),
    })


@api_bp.route('/booking-status/<booking_id>', methods=['GET'])
def get_booking_status(booking_id):
    """Return status details for a booking (owner passenger or admin only)."""
    if not session.get('is_admin') and not session.get('passenger_id'):
        return jsonify({'success': False, 'error': 'Authentication required'}), 401

    booking = execute_single("""
        SELECT
            booking_id,
            passenger_id,
            booking_status,
            payment_status,
            total_amount,
            booking_date
        FROM bookings
        WHERE booking_id = %s
    """, (booking_id,))

    if not booking:
        return jsonify({'success': False, 'error': 'Booking not found'}), 404

    if not session.get('is_admin') and booking['passenger_id'] != session.get('passenger_id'):
        return jsonify({'success': False, 'error': 'Forbidden'}), 403

    return jsonify({'success': True, 'data': _serialize_row(booking)})


@api_bp.route('/route-performance', methods=['GET'])
@api_admin_required
def get_route_performance():
    """Return route performance analytics (admin only)."""
    performance = execute_query("""
        SELECT * FROM route_performance
        ORDER BY total_revenue DESC
    """) or []
    return jsonify({'success': True, 'data': _serialize_rows(performance)})


@api_bp.route('/daily-revenue', methods=['GET'])
@api_admin_required
def get_daily_revenue():
    """Return daily revenue breakdown for a given date (admin only)."""
    report_date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    report = execute_query("""
        SELECT * FROM daily_revenue_report
        WHERE booking_date = %s
    """, (report_date,)) or []
    return jsonify({'success': True, 'date': report_date, 'data': _serialize_rows(report)})


@api_bp.route('/passenger-statistics/<int:passenger_id>', methods=['GET'])
def get_passenger_statistics(passenger_id):
    """Return booking statistics for a passenger (owner or admin only)."""
    if not session.get('is_admin') and not session.get('passenger_id'):
        return jsonify({'success': False, 'error': 'Authentication required'}), 401

    if not session.get('is_admin') and session.get('passenger_id') != passenger_id:
        return jsonify({'success': False, 'error': 'Forbidden'}), 403

    stats = execute_single("""
        SELECT * FROM passenger_statistics
        WHERE passenger_id = %s
    """, (passenger_id,))

    if not stats:
        return jsonify({'success': False, 'error': 'Passenger not found'}), 404

    return jsonify({'success': True, 'data': _serialize_row(stats)})


@api_bp.route('/dashboard-stats', methods=['GET'])
@api_admin_required
def get_dashboard_stats():
    """Return aggregated dashboard KPIs (admin only)."""
    totals = execute_single("""
        SELECT
            (SELECT COUNT(*) FROM passengers) AS total_passengers,
            (SELECT COUNT(*) FROM routes) AS total_routes,
            (SELECT COUNT(*) FROM buses) AS total_buses,
            (SELECT COUNT(*) FROM bookings) AS total_bookings,
            (SELECT COUNT(*) FROM schedules WHERE status = 'Active') AS active_schedules
    """) or {}

    revenue = execute_single("""
        SELECT
            COALESCE(SUM(CASE WHEN booking_status = 'Confirmed' THEN total_amount ELSE 0 END), 0) AS total_revenue,
            COALESCE(SUM(CASE WHEN booking_status = 'Confirmed' AND DATE(booking_date) = CURDATE() THEN total_amount ELSE 0 END), 0) AS today_revenue,
            COALESCE(ROUND(AVG(CASE WHEN booking_status = 'Confirmed' THEN total_amount END), 2), 0) AS avg_booking_value
        FROM bookings
    """) or {}

    bookings = execute_single("""
        SELECT
            COUNT(CASE WHEN booking_status = 'Confirmed' THEN 1 END) AS confirmed,
            COUNT(CASE WHEN booking_status = 'Cancelled' THEN 1 END) AS cancelled,
            COUNT(CASE WHEN booking_status = 'Pending' THEN 1 END) AS pending,
            COUNT(CASE WHEN DATE(booking_date) = CURDATE() THEN 1 END) AS today_bookings
        FROM bookings
    """) or {}

    return jsonify({
        'success': True,
        'data': {
            'totals': _serialize_row(totals),
            'revenue': _serialize_row(revenue),
            'bookings': _serialize_row(bookings),
        },
    })

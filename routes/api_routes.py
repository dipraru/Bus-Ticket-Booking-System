"""
API Routes
RESTful API endpoints for frontend AJAX calls
"""

from flask import Blueprint, jsonify, request
from database.connection import execute_query, execute_single
from datetime import datetime

api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/routes', methods=['GET'])
def get_routes():
    """Get all routes"""
    routes = execute_query("SELECT * FROM routes ORDER BY route_name")
    return jsonify({'success': True, 'data': routes})


@api_bp.route('/cities', methods=['GET'])
def get_cities():
    """Get unique cities for source and destination"""
    cities = execute_query("""
        SELECT DISTINCT source_city as city FROM routes
        UNION
        SELECT DISTINCT destination_city as city FROM routes
        ORDER BY city
    """)
    return jsonify({'success': True, 'data': cities})


@api_bp.route('/schedules', methods=['GET'])
def get_schedules():
    """Search schedules with filters"""
    source = request.args.get('source')
    destination = request.args.get('destination')
    date = request.args.get('date')
    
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
            s.available_seats,
            s.fare_amount
        FROM schedules s
        INNER JOIN routes r ON s.route_id = r.route_id
        INNER JOIN buses b ON s.bus_id = b.bus_id
        WHERE s.status = 'Active' AND s.available_seats > 0
    """
    params = []
    
    if source:
        query += " AND r.source_city = %s"
        params.append(source)
    
    if destination:
        query += " AND r.destination_city = %s"
        params.append(destination)
    
    if date:
        query += " AND s.departure_date = %s"
        params.append(date)
    
    query += " ORDER BY s.departure_time"
    
    schedules = execute_query(query, tuple(params))
    return jsonify({'success': True, 'data': schedules})


@api_bp.route('/available-seats/<int:schedule_id>', methods=['GET'])
def get_available_seats(schedule_id):
    """Get available seats for a schedule"""
    seats = execute_query("""
        SELECT seat_number 
        FROM seat_availability 
        WHERE schedule_id = %s AND is_available = TRUE
        ORDER BY seat_number
    """, (schedule_id,))
    
    booked_seats = execute_query("""
        SELECT seat_number 
        FROM seat_availability 
        WHERE schedule_id = %s AND is_available = FALSE
        ORDER BY seat_number
    """, (schedule_id,))
    
    return jsonify({
        'success': True,
        'available': [s['seat_number'] for s in seats],
        'booked': [s['seat_number'] for s in booked_seats]
    })


@api_bp.route('/fare-calculator', methods=['POST'])
def calculate_fare():
    """Calculate total fare for booking"""
    data = request.get_json()
    base_fare = data.get('base_fare')
    num_seats = data.get('num_seats')
    
    if not base_fare or not num_seats:
        return jsonify({'success': False, 'error': 'Missing parameters'}), 400
    
    # Use the database function to calculate fare
    result = execute_single("""
        SELECT calculate_total_fare(%s, %s) as total_fare
    """, (base_fare, num_seats))
    
    return jsonify({
        'success': True,
        'base_fare': float(base_fare),
        'num_seats': int(num_seats),
        'total_fare': float(result['total_fare']),
        'tax': float(result['total_fare']) - (float(base_fare) * int(num_seats))
    })


@api_bp.route('/booking-status/<booking_id>', methods=['GET'])
def get_booking_status(booking_id):
    """Get booking status and details"""
    booking = execute_single("""
        SELECT 
            booking_id,
            booking_status,
            payment_status,
            total_amount,
            booking_date
        FROM bookings
        WHERE booking_id = %s
    """, (booking_id,))
    
    if booking:
        return jsonify({'success': True, 'data': booking})
    else:
        return jsonify({'success': False, 'error': 'Booking not found'}), 404


@api_bp.route('/route-performance', methods=['GET'])
def get_route_performance():
    """Get route performance metrics"""
    performance = execute_query("""
        SELECT * FROM route_performance
        ORDER BY total_revenue DESC
    """)
    return jsonify({'success': True, 'data': performance})


@api_bp.route('/daily-revenue', methods=['GET'])
def get_daily_revenue():
    """Get daily revenue report"""
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    report = execute_query("""
        SELECT * FROM daily_revenue_report
        WHERE booking_date = %s
    """, (date,))
    
    return jsonify({'success': True, 'date': date, 'data': report})


@api_bp.route('/passenger-statistics/<int:passenger_id>', methods=['GET'])
def get_passenger_statistics(passenger_id):
    """Get passenger booking statistics"""
    stats = execute_single("""
        SELECT * FROM passenger_statistics
        WHERE passenger_id = %s
    """, (passenger_id,))
    
    if stats:
        return jsonify({'success': True, 'data': stats})
    else:
        return jsonify({'success': False, 'error': 'Passenger not found'}), 404


@api_bp.route('/dashboard-stats', methods=['GET'])
def get_dashboard_stats():
    """Get dashboard statistics for admin panel"""
    stats = {}
    
    # Overall statistics
    stats['totals'] = execute_single("""
        SELECT 
            (SELECT COUNT(*) FROM passengers) as total_passengers,
            (SELECT COUNT(*) FROM routes) as total_routes,
            (SELECT COUNT(*) FROM buses) as total_buses,
            (SELECT COUNT(*) FROM bookings) as total_bookings,
            (SELECT COUNT(*) FROM schedules WHERE status = 'Active') as active_schedules
    """)
    
    # Revenue statistics
    stats['revenue'] = execute_single("""
        SELECT 
            SUM(CASE WHEN booking_status = 'Confirmed' THEN total_amount ELSE 0 END) as total_revenue,
            SUM(CASE WHEN booking_status = 'Confirmed' AND DATE(booking_date) = CURDATE() THEN total_amount ELSE 0 END) as today_revenue,
            AVG(CASE WHEN booking_status = 'Confirmed' THEN total_amount END) as avg_booking_value
        FROM bookings
    """)
    
    # Booking statistics
    stats['bookings'] = execute_single("""
        SELECT 
            COUNT(CASE WHEN booking_status = 'Confirmed' THEN 1 END) as confirmed,
            COUNT(CASE WHEN booking_status = 'Cancelled' THEN 1 END) as cancelled,
            COUNT(CASE WHEN booking_status = 'Pending' THEN 1 END) as pending,
            COUNT(CASE WHEN DATE(booking_date) = CURDATE() THEN 1 END) as today_bookings
        FROM bookings
    """)
    
    return jsonify({'success': True, 'data': stats})

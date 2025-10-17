"""
Database Connection Module
Handles MySQL database connections and query execution
"""

import mysql.connector
from mysql.connector import pooling, Error
import os
from dotenv import load_dotenv
from contextlib import contextmanager

# Load environment variables
load_dotenv()

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'bus_booking_system'),
    'pool_name': 'bus_booking_pool',
    'pool_size': 5,
    'pool_reset_session': True,
    'autocommit': False
}

# Create connection pool
try:
    connection_pool = pooling.MySQLConnectionPool(**DB_CONFIG)
    print("✓ Database connection pool created successfully")
except Error as e:
    print(f"✗ Error creating connection pool: {e}")
    connection_pool = None


def get_connection():
    """
    Get a connection from the pool
    Returns: MySQL connection object
    """
    try:
        if connection_pool:
            connection = connection_pool.get_connection()
            return connection
        else:
            # Fallback to direct connection if pool not available
            return mysql.connector.connect(
                host=DB_CONFIG['host'],
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password'],
                database=DB_CONFIG['database']
            )
    except Error as e:
        print(f"Error getting connection: {e}")
        return None


@contextmanager
def get_db_cursor(dictionary=True):
    """
    Context manager for database operations
    Usage:
        with get_db_cursor() as cursor:
            cursor.execute("SELECT * FROM passengers")
            results = cursor.fetchall()
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=dictionary)
        yield cursor
        connection.commit()
    except Error as e:
        if connection:
            connection.rollback()
        print(f"Database error: {e}")
        raise
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


def execute_query(query, params=None, fetch=True):
    """
    Execute a SELECT query and return results
    
    Args:
        query: SQL query string
        params: Query parameters (tuple or dict)
        fetch: Whether to fetch results (default: True)
    
    Returns:
        List of dictionaries for SELECT queries, or None
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute(query, params or ())
            if fetch:
                return cursor.fetchall()
            return None
    except Error as e:
        print(f"Error executing query: {e}")
        return None


def execute_single(query, params=None):
    """
    Execute a SELECT query and return single result
    
    Args:
        query: SQL query string
        params: Query parameters (tuple or dict)
    
    Returns:
        Single dictionary or None
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute(query, params or ())
            return cursor.fetchone()
    except Error as e:
        print(f"Error executing query: {e}")
        return None


def execute_update(query, params=None):
    """
    Execute INSERT, UPDATE, or DELETE query
    
    Args:
        query: SQL query string
        params: Query parameters (tuple or dict)
    
    Returns:
        Number of affected rows, or None on error
    """
    try:
        with get_db_cursor(dictionary=False) as cursor:
            cursor.execute(query, params or ())
            return cursor.rowcount
    except Error as e:
        print(f"Error executing update: {e}")
        return None


def execute_many(query, data_list):
    """
    Execute INSERT/UPDATE for multiple rows
    
    Args:
        query: SQL query string
        data_list: List of tuples containing data
    
    Returns:
        Number of affected rows, or None on error
    """
    try:
        with get_db_cursor(dictionary=False) as cursor:
            cursor.executemany(query, data_list)
            return cursor.rowcount
    except Error as e:
        print(f"Error executing batch operation: {e}")
        return None


def call_procedure(procedure_name, args=()):
    """
    Call a stored procedure
    
    Args:
        procedure_name: Name of the stored procedure
        args: Tuple of arguments
    
    Returns:
        Results from the procedure as list of dictionaries
    """
    try:
        with get_db_cursor(dictionary=True) as cursor:
            cursor.callproc(procedure_name, args)
            results = []
            for result in cursor.stored_results():
                results.extend(result.fetchall())
            return results
    except Error as e:
        print(f"Error calling procedure: {e}")
        return []


def get_last_insert_id():
    """
    Get the last inserted AUTO_INCREMENT ID
    
    Returns:
        Last insert ID or None
    """
    try:
        with get_db_cursor(dictionary=False) as cursor:
            cursor.execute("SELECT LAST_INSERT_ID()")
            result = cursor.fetchone()
            return result[0] if result else None
    except Error as e:
        print(f"Error getting last insert ID: {e}")
        return None


def test_connection():
    """
    Test database connection
    
    Returns:
        True if connection successful, False otherwise
    """
    try:
        connection = get_connection()
        if connection and connection.is_connected():
            db_info = connection.get_server_info()
            print(f"✓ Successfully connected to MySQL Server version {db_info}")
            
            cursor = connection.cursor()
            cursor.execute("SELECT DATABASE();")
            database_name = cursor.fetchone()
            print(f"✓ Connected to database: {database_name[0]}")
            
            cursor.close()
            connection.close()
            return True
        else:
            print("✗ Failed to connect to database")
            return False
    except Error as e:
        print(f"✗ Connection test failed: {e}")
        return False


# Specific query functions for common operations

def get_all_routes():
    """Get all available routes"""
    query = "SELECT * FROM routes ORDER BY route_name"
    return execute_query(query)


def get_route_by_cities(source, destination):
    """Get routes between two cities"""
    query = """
        SELECT * FROM routes 
        WHERE source_city = %s AND destination_city = %s
    """
    return execute_query(query, (source, destination))


def search_schedules(source, destination, date):
    """Search available schedules"""
    query = """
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
            b.amenities
        FROM schedules s
        INNER JOIN routes r ON s.route_id = r.route_id
        INNER JOIN buses b ON s.bus_id = b.bus_id
        WHERE r.source_city = %s 
          AND r.destination_city = %s
          AND s.departure_date = %s
          AND s.status = 'Active'
          AND s.available_seats > 0
        ORDER BY s.departure_time
    """
    return execute_query(query, (source, destination, date))


def get_passenger_by_email(email):
    """Get passenger by email"""
    query = "SELECT * FROM passengers WHERE email = %s"
    return execute_single(query, (email,))


def get_booking_details(booking_id):
    """Get complete booking details"""
    query = """
        SELECT * FROM booking_summary
        WHERE booking_id = %s
    """
    return execute_single(query, (booking_id,))


def get_passenger_bookings(passenger_id):
    """Get all bookings for a passenger"""
    query = """
        SELECT * FROM booking_summary
        WHERE passenger_id = %s
        ORDER BY booking_date DESC
    """
    return execute_query(query, (passenger_id,))


def get_daily_revenue(date):
    """Get daily revenue report"""
    query = """
        SELECT * FROM daily_revenue_report
        WHERE booking_date = %s
    """
    return execute_query(query, (date,))


def get_route_performance():
    """Get route performance metrics"""
    query = "SELECT * FROM route_performance ORDER BY total_revenue DESC"
    return execute_query(query)


def get_available_seats_for_schedule(schedule_id):
    """Get available seat numbers for a schedule"""
    query = """
        SELECT seat_number 
        FROM seat_availability 
        WHERE schedule_id = %s AND is_available = TRUE
        ORDER BY seat_number
    """
    return execute_query(query, (schedule_id,))


# Initialize connection test on module import
if __name__ == "__main__":
    test_connection()

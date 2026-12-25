"""
Database Connection Module
Manages the MySQL connection pool and provides parameterized query helpers.
"""

from contextlib import contextmanager
import logging
import os

from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error, pooling

load_dotenv()

logger = logging.getLogger(__name__)


def _get_env(primary_key, fallback_key=None, default=''):
    """Read an environment variable with an optional legacy fallback key."""
    value = os.getenv(primary_key)
    if value is None and fallback_key:
        value = os.getenv(fallback_key)
    return default if value is None else value


DB_CONFIG = {
    'host': _get_env('DB_HOST', 'DATABASE_HOST', 'localhost'),
    'port': int(_get_env('DB_PORT', 'DATABASE_PORT', '3306')),
    'user': _get_env('DB_USER', 'DATABASE_USER', 'root'),
    'password': _get_env('DB_PASSWORD', 'DATABASE_PASSWORD', ''),
    'database': _get_env('DB_NAME', 'DATABASE_NAME', 'bus_booking_system'),
    'pool_name': 'bus_booking_pool',
    'pool_size': 5,
    'pool_reset_session': True,
    'autocommit': False,
}

try:
    connection_pool = pooling.MySQLConnectionPool(**DB_CONFIG)
    logger.info("MySQL connection pool initialized successfully")
except Error as exc:
    logger.warning("Could not initialize MySQL connection pool: %s", exc)
    connection_pool = None


def get_connection():
    """Return a pooled MySQL connection, or fall back to a direct connection."""
    try:
        if connection_pool:
            return connection_pool.get_connection()
        return mysql.connector.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database'],
            autocommit=False,
        )
    except Error as exc:
        logger.error("Failed to acquire database connection: %s", exc)
        return None


@contextmanager
def get_db_cursor(dictionary=True):
    """
    Transactional context manager for MySQL cursors.
    Commits on normal exit and rolls back automatically on error.
    """
    connection = get_connection()
    if connection is None:
        raise RuntimeError("Database connection is unavailable")

    cursor = None
    try:
        cursor = connection.cursor(dictionary=dictionary)
        yield cursor
        connection.commit()
    except Exception as exc:
        connection.rollback()
        logger.error("Database transaction rolled back: %s", exc)
        raise
    finally:
        if cursor:
            cursor.close()
        connection.close()


def execute_query(query, params=None, fetch=True):
    """Execute a SELECT query and return all matching rows as a list of dicts."""
    try:
        with get_db_cursor(dictionary=True) as cursor:
            cursor.execute(query, params or ())
            return cursor.fetchall() if fetch else None
    except (Error, RuntimeError) as exc:
        logger.error("Query execution failed: %s", exc)
        return None


def execute_single(query, params=None):
    """Execute a SELECT query and return a single row as a dict, or None."""
    try:
        with get_db_cursor(dictionary=True) as cursor:
            cursor.execute(query, params or ())
            return cursor.fetchone()
    except (Error, RuntimeError) as exc:
        logger.error("Single-row query failed: %s", exc)
        return None


def execute_update(query, params=None):
    """Execute an INSERT, UPDATE, or DELETE statement and return affected row count."""
    try:
        with get_db_cursor(dictionary=False) as cursor:
            cursor.execute(query, params or ())
            return cursor.rowcount
    except (Error, RuntimeError) as exc:
        logger.error("Update execution failed: %s", exc)
        return None


def execute_many(query, data_list):
    """Execute a batch INSERT or UPDATE statement and return affected row count."""
    try:
        with get_db_cursor(dictionary=False) as cursor:
            cursor.executemany(query, data_list)
            return cursor.rowcount
    except (Error, RuntimeError) as exc:
        logger.error("Batch execution failed: %s", exc)
        return None


def call_procedure(procedure_name, args=()):
    """Invoke a MySQL stored procedure and collect all returned result sets."""
    try:
        with get_db_cursor(dictionary=True) as cursor:
            cursor.callproc(procedure_name, args)
            results = []
            for result in cursor.stored_results():
                results.extend(result.fetchall())
            return results
    except (Error, RuntimeError) as exc:
        logger.error("Stored procedure '%s' failed: %s", procedure_name, exc)
        return []


def test_connection():
    """Verify connectivity to the configured MySQL server and database."""
    connection = None
    cursor = None
    try:
        connection = get_connection()
        if connection and connection.is_connected():
            server_version = connection.get_server_info()
            cursor = connection.cursor()
            cursor.execute("SELECT DATABASE();")
            db_name = cursor.fetchone()[0]
            logger.info("Connected to MySQL %s (database: %s)", server_version, db_name)
            return True
        logger.error("Unable to connect to MySQL database")
        return False
    except Error as exc:
        logger.error("Connection test failed: %s", exc)
        return False
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    test_connection()

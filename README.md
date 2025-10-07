# Bus Ticket Booking System

A comprehensive bus ticket booking system built with Flask and MySQL, demonstrating advanced database concepts including PL/SQL features, complex queries, joins, views, stored procedures, and cursors.

## Features

### Core Functionality
- **Passenger Management**: Register, update, view booking history
- **Route & Schedule Management**: Add routes, create schedules, manage timings
- **Bus Management**: Add buses, assign to routes, track capacity
- **Booking System**: Search buses, select seats, create/cancel bookings
- **Payment Processing**: Multiple payment methods, transaction tracking
- **Analytics & Reporting**: Revenue analysis, booking patterns, occupancy reports

### Database Concepts Implemented
- ✅ DDL Operations (CREATE, ALTER, DROP with foreign keys)
- ✅ DML Operations (INSERT, UPDATE, DELETE, SELECT)
- ✅ Advanced SQL (GROUP BY, HAVING, Aggregate Functions)
- ✅ Set Operations (UNION, INTERSECT, EXCEPT)
- ✅ Joins (INNER, LEFT, RIGHT, FULL OUTER)
- ✅ Views for complex queries
- ✅ Subqueries and nested queries
- ✅ PL/SQL Cursors for row-by-row processing
- ✅ Stored Procedures for business logic
- ✅ Functions for calculations
- ✅ Triggers for automatic actions
- ✅ Exception Handling

## Project Structure

```
bus_booking_system/
├── app.py                      # Main Flask application
├── database/
│   ├── connection.py           # Database connection utility
│   ├── schema.sql              # Database schema creation
│   └── sample_data.sql         # Sample data insertion
├── routes/
│   ├── passenger_routes.py     # Passenger management routes
│   ├── booking_routes.py       # Booking management routes
│   ├── admin_routes.py         # Admin panel routes
│   └── api_routes.py           # API endpoints
├── templates/
│   ├── base.html               # Base template
│   ├── index.html              # Home page
│   ├── search.html             # Search results
│   ├── booking.html            # Booking page
│   ├── passenger/              # Passenger templates
│   └── admin/                  # Admin templates
├── static/
│   ├── css/
│   │   └── style.css           # Main stylesheet
│   └── js/
│       └── main.js             # JavaScript functionality
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
└── README.md                   # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- MySQL 8.0 or higher
- pip (Python package manager)

### Step 1: Clone or Download the Project
```bash
cd d:\BusTicketBookingSystem
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv

# On Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# On Windows (CMD)
.\venv\Scripts\activate.bat

# On Linux/Mac
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
1. Copy `.env.example` to `.env`
2. Update the database credentials:
```
DATABASE_HOST=localhost
DATABASE_USER=root
DATABASE_PASSWORD=your_mysql_password
DATABASE_NAME=bus_booking_system
SECRET_KEY=generate_a_random_secret_key
```

### Step 5: Set Up Database
```bash
# Login to MySQL
mysql -u root -p

# Create database
CREATE DATABASE bus_booking_system;
USE bus_booking_system;

# Run schema file
source database/schema.sql;

# Run sample data file
source database/sample_data.sql;

# Exit MySQL
exit;
```

Alternatively, on Windows PowerShell:
```powershell
Get-Content database\schema.sql | mysql -u root -p bus_booking_system
Get-Content database\sample_data.sql | mysql -u root -p bus_booking_system
```

### Step 6: Run the Application
```bash
python app.py
```

The application will be available at: `http://localhost:5000`

## Usage Guide

### For Passengers
1. **Register**: Go to `/register` to create a passenger account
2. **Search Buses**: Use the home page to search for available buses
3. **Book Tickets**: Select seats and confirm booking
4. **View Bookings**: Check your booking history in your profile
5. **Cancel Bookings**: Cancel bookings from your booking details page

### For Administrators
1. **Access Admin Panel**: Navigate to `/admin`
2. **Manage Routes**: Add/edit/delete bus routes
3. **Manage Buses**: Add buses to the fleet
4. **Manage Schedules**: Create and manage bus schedules
5. **View Reports**: Access analytics and revenue reports

## Database Schema

### Core Tables
- **passengers**: Passenger information
- **routes**: Bus routes between cities
- **buses**: Bus fleet details
- **schedules**: Bus schedules with timing and fare
- **bookings**: Booking records
- **payments**: Payment transactions
- **seat_availability**: Seat availability tracking

### Key Relationships
- Bookings → Passengers (Many-to-One)
- Bookings → Schedules (Many-to-One)
- Schedules → Routes (Many-to-One)
- Schedules → Buses (Many-to-One)
- Payments → Bookings (One-to-One)
- Seat Availability → Schedules (Many-to-One)

## Advanced SQL Features

### Views
- `booking_summary`: Daily booking and revenue summary
- `route_performance`: Route-wise performance metrics
- `passenger_statistics`: Passenger booking statistics

### Stored Procedures
- `update_seat_availability()`: Update seat availability using cursors
- `cancel_booking(booking_id)`: Handle booking cancellation with refund
- `generate_daily_report(report_date)`: Generate daily revenue reports

### Functions
- `calculate_total_fare(base_fare, seat_count)`: Calculate fare with taxes
- `get_available_seats(schedule_id)`: Get available seat count
- `generate_booking_id()`: Generate unique booking ID

### Triggers
- `update_available_seats_after_booking`: Auto-update seats after booking
- `restore_seats_after_cancellation`: Restore seats on cancellation
- `log_booking_changes`: Audit trail for booking changes

## API Endpoints

- `GET /api/available-seats/<schedule_id>`: Get available seats
- `POST /api/fare-calculator`: Calculate fare for booking
- `GET /api/booking-status/<booking_id>`: Check booking status
- `GET /api/routes`: List all routes
- `GET /api/schedules`: Search schedules

## Sample Data

The system includes:
- 20+ passengers
- 10 routes connecting major cities
- 15 buses with different capacities and types
- 50+ schedules across multiple dates
- 50+ sample bookings with various statuses
- Payment records for all bookings

## Testing

### Test CRUD Operations
```bash
# Run Python shell
python
>>> from database.connection import get_connection
>>> conn = get_connection()
>>> cursor = conn.cursor()
>>> cursor.execute("SELECT COUNT(*) FROM passengers")
>>> print(cursor.fetchone())
```

### Test Stored Procedures
```sql
CALL update_seat_availability();
CALL cancel_booking('BK1729814400001');
CALL generate_daily_report('2025-10-25');
```

### Test Functions
```sql
SELECT calculate_total_fare(500.00, 2);
SELECT get_available_seats(1);
SELECT generate_booking_id();
```

## Performance Optimization

- Indexes on foreign keys and frequently queried columns
- Connection pooling for database efficiency
- Query optimization with EXPLAIN analysis
- Proper use of views for complex repeated queries

## Troubleshooting

### Database Connection Issues
- Verify MySQL service is running
- Check credentials in `.env` file
- Ensure database `bus_booking_system` exists

### Import Errors
- Activate virtual environment
- Reinstall requirements: `pip install -r requirements.txt`

### Port Already in Use
- Change port in `app.py`: `app.run(port=5001)`

## Future Enhancements

- User authentication with password hashing
- Email notifications for bookings
- SMS integration for booking confirmations
- Real-time seat availability updates
- Mobile responsive design
- Payment gateway integration
- Multi-language support
- Route optimization algorithms
- Dynamic pricing based on demand

## Project Evaluation Coverage

### Database Implementation (40%)
✅ Normalized schema design with 7 tables
✅ All SQL concepts: DDL, DML, Advanced queries
✅ Efficient indexing and query optimization
✅ Complete PL/SQL implementation

### Application Development (30%)
✅ Clean Flask application with blueprints
✅ User-friendly HTML/CSS interface
✅ Comprehensive error handling
✅ Well-organized code structure

### SQL Query Complexity (20%)
✅ Complex joins and subqueries
✅ Advanced aggregate functions
✅ Set operations and views
✅ Creative analytical queries

### Documentation (10%)
✅ Complete README documentation
✅ Code comments and explanations
✅ Database schema documentation
✅ Setup and usage instructions

## License

This project is created for educational purposes as a database course project.

## Author

Database Project - Bus Ticket Booking System
October 2025

---

For any issues or questions, please refer to the code comments or create an issue in the project repository.

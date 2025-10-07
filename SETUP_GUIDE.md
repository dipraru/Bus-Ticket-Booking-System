# Bus Ticket Booking System - Complete Setup Guide

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Project Overview](#project-overview)
3. [Installation Steps](#installation-steps)
4. [Database Concepts Implemented](#database-concepts-implemented)
5. [Running the Application](#running-the-application)
6. [Testing Features](#testing-features)
7. [Troubleshooting](#troubleshooting)

---

## 🎯 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.8+** - [Download](https://www.python.org/downloads/)
- **MySQL 8.0+** - [Download](https://dev.mysql.com/downloads/mysql/)
- **Git** (optional) - [Download](https://git-scm.com/downloads/)

---

## 📁 Project Overview

This is a **comprehensive bus ticket booking system** demonstrating ALL major database concepts:

### Features Implemented:
✅ Complete CRUD operations  
✅ Advanced SQL queries (JOIN, GROUP BY, HAVING, Subqueries)  
✅ Database Views  
✅ Stored Procedures  
✅ Stored Functions  
✅ Triggers  
✅ Cursors  
✅ Foreign Key Constraints  
✅ Transactions  
✅ Exception Handling  
✅ Full Flask Web Application  
✅ RESTful API Endpoints  
✅ Responsive UI with HTML/CSS/JavaScript  

---

## 🚀 Installation Steps

### Step 1: Navigate to Project Directory

```powershell
cd d:\BusTicketBookingSystem
```

### Step 2: Create Python Virtual Environment

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# If you get an execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 3: Install Python Dependencies

```powershell
pip install -r requirements.txt
```

Expected output:
```
Successfully installed Flask-3.0.0 mysql-connector-python-8.2.0 python-dotenv-1.0.0 Werkzeug-3.0.1
```

### Step 4: Configure Environment Variables

1. Copy the example environment file:
```powershell
Copy-Item .env.example .env
```

2. Edit `.env` file with your MySQL credentials:
```
DATABASE_HOST=localhost
DATABASE_USER=root
DATABASE_PASSWORD=your_mysql_password_here
DATABASE_NAME=bus_booking_system
SECRET_KEY=change_this_to_a_random_string
FLASK_ENV=development
FLASK_DEBUG=True
```

### Step 5: Set Up MySQL Database

#### Method 1: Using MySQL Command Line

```powershell
# Login to MySQL
mysql -u root -p

# Then run these commands in MySQL:
CREATE DATABASE bus_booking_system;
USE bus_booking_system;
source database/schema.sql;
source database/sample_data.sql;
exit;
```

#### Method 2: Using PowerShell

```powershell
# Create database
mysql -u root -p -e "CREATE DATABASE bus_booking_system;"

# Run schema
Get-Content database\schema.sql | mysql -u root -p bus_booking_system

# Run sample data
Get-Content database\sample_data.sql | mysql -u root -p bus_booking_system
```

### Step 6: Verify Database Setup

```powershell
mysql -u root -p bus_booking_system -e "SHOW TABLES;"
```

You should see 8 tables:
- booking_audit_log
- bookings
- buses
- passengers
- payments
- routes
- schedules
- seat_availability

---

## 📊 Database Concepts Implemented

### 1. DDL Operations ✅

**Tables Created:**
- `passengers` - Customer information
- `routes` - Bus routes between cities
- `buses` - Bus fleet details
- `schedules` - Bus schedules with timing
- `bookings` - Booking records
- `payments` - Payment transactions
- `seat_availability` - Seat tracking
- `booking_audit_log` - Audit trail

**Key Features:**
- Primary Keys (AUTO_INCREMENT)
- Foreign Keys with CASCADE
- UNIQUE constraints
- CHECK constraints
- ENUM data types
- Indexes for performance

### 2. DML Operations ✅

**Implemented in Routes:**
- `INSERT` - Create passengers, bookings, payments
- `UPDATE` - Modify bookings, schedules
- `DELETE` - Cancel bookings (with CASCADE)
- `SELECT` - Complex queries with joins

### 3. Advanced SQL Queries ✅

**GROUP BY & HAVING:**
```sql
-- In route_performance view
GROUP BY r.route_id
HAVING COUNT(b.booking_id) > 0
```

**Aggregate Functions:**
- COUNT() - Total bookings
- SUM() - Total revenue
- AVG() - Average fare
- MAX() - Maximum occupancy
- MIN() - Minimum fare

**Set Operations:**
```sql
-- Get unique cities
SELECT DISTINCT source_city FROM routes
UNION
SELECT DISTINCT destination_city FROM routes
```

**Complex Joins:**
- INNER JOIN - Booking with route details
- LEFT JOIN - Routes with optional schedules
- Multiple table joins (4-5 tables)

### 4. Database Views ✅

**Created Views:**
1. `booking_summary` - Complete booking details with joins
2. `daily_revenue_report` - Revenue by date and route
3. `route_performance` - Route statistics
4. `passenger_statistics` - Customer insights
5. `available_schedules` - Active schedules with seats

**Usage:**
```sql
SELECT * FROM booking_summary WHERE passenger_id = 1;
```

### 5. Stored Functions ✅

**Functions Created:**

1. **calculate_total_fare(base_fare, seat_count)**
   - Calculates total with 18% GST + ₹50 service charge
   ```sql
   SELECT calculate_total_fare(500, 2); -- Returns 1230.00
   ```

2. **generate_booking_id()**
   - Generates unique booking IDs
   ```sql
   SELECT generate_booking_id(); -- Returns 'BK1729814400001'
   ```

3. **get_available_seats(schedule_id)**
   - Returns available seat count
   ```sql
   SELECT get_available_seats(1); -- Returns 35
   ```

4. **calculate_refund_amount(booking_amount)**
   - Calculates 80% refund
   ```sql
   SELECT calculate_refund_amount(1000); -- Returns 800.00
   ```

### 6. Stored Procedures ✅

**Procedures Created:**

1. **update_seat_availability()**
   - Uses cursor to process bookings
   ```sql
   CALL update_seat_availability();
   ```

2. **cancel_booking(booking_id)**
   - Handles cancellation with refund
   ```sql
   CALL cancel_booking('BK1729814400001');
   ```

3. **generate_daily_report(report_date)**
   - Daily revenue report
   ```sql
   CALL generate_daily_report('2025-10-25');
   ```

4. **get_top_passengers(limit_count)**
   - Top customers by spending
   ```sql
   CALL get_top_passengers(10);
   ```

### 7. Cursors ✅

**Implemented in:**
- `update_seat_availability()` procedure
- Processes bookings row-by-row
- Updates seat availability table

**Features:**
- DECLARE cursor
- OPEN/FETCH/CLOSE cursor
- Loop through results
- Exception handling

### 8. Triggers ✅

**Triggers Created:**

1. **update_available_seats_after_booking**
   - AFTER INSERT on bookings
   - Decreases available seats

2. **restore_seats_after_cancellation**
   - AFTER UPDATE on bookings
   - Restores seats on cancellation

3. **log_booking_changes**
   - AFTER UPDATE on bookings
   - Maintains audit trail

4. **initialize_seat_availability**
   - AFTER INSERT on schedules
   - Creates seat records automatically

---

## 🏃 Running the Application

### Start the Flask Server

```powershell
python app.py
```

Expected output:
```
==================================================
Bus Ticket Booking System
==================================================
✓ Successfully connected to MySQL Server version 8.x
✓ Connected to database: bus_booking_system
==================================================

Starting Flask application on http://localhost:5000
Debug mode: True

 * Serving Flask app 'app'
 * Running on http://localhost:5000
```

### Access the Application

Open your browser and visit:
- **Homepage:** http://localhost:5000
- **Admin Panel:** http://localhost:5000/admin
- **API Documentation:** http://localhost:5000/api/routes

---

## 🧪 Testing Features

### 1. Test Passenger Registration

1. Go to http://localhost:5000/passenger/register
2. Fill in the form:
   - First Name: John
   - Last Name: Doe
   - Email: john.doe@email.com
   - Phone: 9876543210
   - Age: 30
   - Gender: Male
3. Click "Create Account"

### 2. Test Bus Search & Booking

1. **Search Buses:**
   - From: Mumbai
   - To: Pune
   - Date: Tomorrow's date
   - Click "Search Buses"

2. **Select Seats:**
   - Choose a bus from results
   - Click "Select Seats"
   - Pick 2 seats
   - Click "Proceed to Payment"

3. **Make Payment:**
   - Select payment method (UPI/Credit Card)
   - Click "Pay Now"
   - Booking confirmed!

### 3. Test Database Functions

Open MySQL and run:

```sql
-- Test calculate_total_fare function
SELECT calculate_total_fare(500.00, 2) AS total;

-- Test get_available_seats function
SELECT get_available_seats(1) AS available;

-- Test generate_booking_id function
SELECT generate_booking_id() AS booking_id;
```

### 4. Test Stored Procedures

```sql
-- Generate daily report
CALL generate_daily_report(CURDATE());

-- Get top passengers
CALL get_top_passengers(5);

-- Cancel a booking
CALL cancel_booking('BK1729814400001');
```

### 5. Test Views

```sql
-- View booking summary
SELECT * FROM booking_summary LIMIT 10;

-- Check daily revenue
SELECT * FROM daily_revenue_report 
WHERE booking_date = CURDATE();

-- View route performance
SELECT * FROM route_performance 
ORDER BY total_revenue DESC;
```

### 6. Test Admin Panel

1. Go to http://localhost:5000/admin/login
2. Login credentials:
   - Username: **admin**
   - Password: **admin123**
3. Explore:
   - Dashboard statistics
   - Add/Edit Routes
   - Manage Buses
   - View Reports

---

## 🔧 Troubleshooting

### Issue 1: Module Not Found Error

**Error:**
```
ModuleNotFoundError: No module named 'flask'
```

**Solution:**
```powershell
# Make sure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue 2: Database Connection Error

**Error:**
```
mysql.connector.errors.ProgrammingError: Access denied
```

**Solution:**
1. Check `.env` file has correct MySQL password
2. Verify MySQL service is running:
   ```powershell
   Get-Service MySQL80  # Or your MySQL service name
   ```
3. Test connection:
   ```powershell
   mysql -u root -p
   ```

### Issue 3: Port Already in Use

**Error:**
```
OSError: [Errno 48] Address already in use
```

**Solution:**
```powershell
# Find process using port 5000
netstat -ano | findstr :5000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F

# Or run on different port
# Edit app.py: app.run(port=5001)
```

### Issue 4: SQL File Import Error

**Error:**
```
ERROR 1064: Syntax error near...
```

**Solution:**
```powershell
# Use proper delimiter
mysql -u root -p bus_booking_system < database/schema.sql

# Or in MySQL:
DELIMITER //
source database/schema.sql //
DELIMITER ;
```

### Issue 5: Triggers Not Working

**Solution:**
```sql
-- Check trigger status
SHOW TRIGGERS FROM bus_booking_system;

-- Re-create trigger if needed
DROP TRIGGER IF EXISTS update_available_seats_after_booking;
-- Then run schema.sql again
```

---

## 📝 Database Query Examples

### Complex JOIN Query
```sql
SELECT 
    b.booking_id,
    CONCAT(p.first_name, ' ', p.last_name) as passenger_name,
    r.source_city,
    r.destination_city,
    s.departure_date,
    bus.bus_number,
    b.total_amount
FROM bookings b
INNER JOIN passengers p ON b.passenger_id = p.passenger_id
INNER JOIN schedules s ON b.schedule_id = s.schedule_id
INNER JOIN routes r ON s.route_id = r.route_id
INNER JOIN buses bus ON s.bus_id = bus.bus_id
WHERE b.booking_status = 'Confirmed'
ORDER BY b.booking_date DESC;
```

### Subquery Example
```sql
-- Passengers with above-average spending
SELECT 
    passenger_id,
    first_name,
    last_name
FROM passengers
WHERE passenger_id IN (
    SELECT passenger_id
    FROM bookings
    WHERE total_amount > (
        SELECT AVG(total_amount)
        FROM bookings
        WHERE booking_status = 'Confirmed'
    )
);
```

### GROUP BY with HAVING
```sql
-- Routes with more than 5 bookings
SELECT 
    r.route_name,
    COUNT(b.booking_id) as total_bookings,
    SUM(b.total_amount) as total_revenue
FROM routes r
INNER JOIN schedules s ON r.route_id = s.route_id
INNER JOIN bookings b ON s.schedule_id = b.schedule_id
WHERE b.booking_status = 'Confirmed'
GROUP BY r.route_id
HAVING COUNT(b.booking_id) > 5
ORDER BY total_revenue DESC;
```

---

## 🎓 Project Evaluation Checklist

### Database Implementation (40%) ✅
- [x] Normalized schema (3NF)
- [x] 7+ tables with proper relationships
- [x] Foreign keys with CASCADE
- [x] All SQL concepts (DDL, DML, DCL)
- [x] 5+ Views
- [x] 4+ Stored Procedures
- [x] 4+ Functions
- [x] 4+ Triggers
- [x] Cursor implementation
- [x] Exception handling

### Application Development (30%) ✅
- [x] Complete Flask application
- [x] Blueprint architecture
- [x] User authentication
- [x] CRUD operations
- [x] Error handling
- [x] Session management
- [x] RESTful API

### SQL Query Complexity (20%) ✅
- [x] Complex joins (4+ tables)
- [x] Subqueries
- [x] Aggregate functions
- [x] GROUP BY & HAVING
- [x] Set operations (UNION)
- [x] Analytical queries

### Documentation (10%) ✅
- [x] README.md
- [x] Setup guide
- [x] Code comments
- [x] SQL documentation
- [x] API documentation

---

## 📞 Support

For issues or questions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review code comments in source files
3. Check MySQL error logs
4. Verify `.env` configuration

---

## 🎉 Congratulations!

You now have a fully functional bus ticket booking system demonstrating all major database concepts. This project showcases:

- **7 normalized database tables**
- **5 complex views**
- **4 stored procedures with cursors**
- **4 custom functions**
- **4 automatic triggers**
- **Complete Flask web application**
- **RESTful API**
- **Responsive UI**
- **50+ sample records**

Perfect for your database course project! 🚀

---

**Last Updated:** October 25, 2025  
**Version:** 1.0  
**Author:** Database Project Team

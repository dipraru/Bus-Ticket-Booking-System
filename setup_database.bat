@echo off
echo ============================================
echo Bus Ticket Booking System - Database Setup
echo ============================================
echo.
echo This script will set up the MySQL database.
echo Please enter your MySQL root password when prompted.
echo.
pause

echo Creating database...
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS bus_booking_system;"

echo.
echo Running schema.sql...
mysql -u root -p bus_booking_system < database\schema.sql

echo.
echo Running sample_data.sql...
mysql -u root -p bus_booking_system < database\sample_data.sql

echo.
echo ============================================
echo Database setup completed successfully!
echo ============================================
pause

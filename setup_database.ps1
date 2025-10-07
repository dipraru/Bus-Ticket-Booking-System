# Bus Ticket Booking System - Database Setup Script
# This script will set up the MySQL database

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "Bus Ticket Booking System - Database Setup" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "This script will set up the MySQL database." -ForegroundColor Yellow
Write-Host ""

# Prompt for MySQL password
$password = Read-Host "Enter your MySQL root password (press Enter if no password)" -AsSecureString
$BSTR = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($password)
$plainPassword = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($BSTR)

if ($plainPassword -eq "") {
    Write-Host "Using MySQL without password..." -ForegroundColor Yellow
    
    Write-Host "Creating database..." -ForegroundColor Green
    mysql -u root -e "CREATE DATABASE IF NOT EXISTS bus_booking_system;"
    
    Write-Host "Running schema.sql..." -ForegroundColor Green
    Get-Content database\schema.sql | mysql -u root bus_booking_system
    
    Write-Host "Running sample_data.sql..." -ForegroundColor Green
    Get-Content database\sample_data.sql | mysql -u root bus_booking_system
} else {
    Write-Host "Using MySQL with password..." -ForegroundColor Yellow
    
    Write-Host "Creating database..." -ForegroundColor Green
    mysql -u root -p"$plainPassword" -e "CREATE DATABASE IF NOT EXISTS bus_booking_system;"
    
    Write-Host "Running schema.sql..." -ForegroundColor Green
    Get-Content database\schema.sql | mysql -u root -p"$plainPassword" bus_booking_system
    
    Write-Host "Running sample_data.sql..." -ForegroundColor Green
    Get-Content database\sample_data.sql | mysql -u root -p"$plainPassword" bus_booking_system
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "Database setup completed successfully!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "You can now update the .env file with your database credentials." -ForegroundColor Yellow
Write-Host "Then run: python app.py" -ForegroundColor Yellow

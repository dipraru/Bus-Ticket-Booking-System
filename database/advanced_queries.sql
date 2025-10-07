-- ================================================================
-- Bus Ticket Booking System - Advanced SQL Queries Collection
-- ================================================================
-- This file contains complex SQL queries demonstrating all concepts
-- required for the database project
-- ================================================================

USE bus_booking_system;

-- ================================================================
-- SECTION 1: COMPLEX SELECT QUERIES WITH JOINS
-- ================================================================

-- Query 1: Complete booking details with all related information
SELECT 
    b.booking_id,
    CONCAT(p.first_name, ' ', p.last_name) as passenger_name,
    p.email,
    p.phone,
    r.route_name,
    r.source_city,
    r.destination_city,
    r.distance_km,
    s.departure_date,
    s.departure_time,
    s.arrival_time,
    bus.bus_number,
    bus.bus_type,
    bus.operator_name,
    b.seat_numbers,
    b.num_seats,
    b.total_amount,
    b.booking_status,
    b.payment_status,
    pay.payment_method,
    pay.transaction_id
FROM bookings b
INNER JOIN passengers p ON b.passenger_id = p.passenger_id
INNER JOIN schedules s ON b.schedule_id = s.schedule_id
INNER JOIN routes r ON s.route_id = r.route_id
INNER JOIN buses bus ON s.bus_id = bus.bus_id
LEFT JOIN payments pay ON b.booking_id = pay.booking_id
WHERE b.booking_status = 'Confirmed'
ORDER BY b.booking_date DESC;


-- Query 2: Routes with schedule information (LEFT JOIN example)
SELECT 
    r.route_id,
    r.route_name,
    r.source_city,
    r.destination_city,
    r.base_fare,
    COUNT(DISTINCT s.schedule_id) as total_schedules,
    COUNT(DISTINCT CASE WHEN s.status = 'Active' THEN s.schedule_id END) as active_schedules,
    MIN(s.fare_amount) as min_fare,
    MAX(s.fare_amount) as max_fare
FROM routes r
LEFT JOIN schedules s ON r.route_id = s.route_id
GROUP BY r.route_id
ORDER BY total_schedules DESC;


-- ================================================================
-- SECTION 2: AGGREGATE FUNCTIONS & GROUP BY
-- ================================================================

-- Query 3: Revenue analysis by route
SELECT 
    r.route_name,
    r.source_city,
    r.destination_city,
    COUNT(b.booking_id) as total_bookings,
    SUM(b.num_seats) as total_seats_sold,
    SUM(b.total_amount) as total_revenue,
    AVG(b.total_amount) as avg_booking_value,
    MIN(b.total_amount) as min_booking,
    MAX(b.total_amount) as max_booking
FROM routes r
INNER JOIN schedules s ON r.route_id = s.route_id
INNER JOIN bookings b ON s.schedule_id = b.schedule_id
WHERE b.booking_status = 'Confirmed'
GROUP BY r.route_id, r.route_name, r.source_city, r.destination_city
ORDER BY total_revenue DESC;


-- Query 4: Monthly revenue trend
SELECT 
    YEAR(booking_date) as year,
    MONTH(booking_date) as month,
    DATE_FORMAT(booking_date, '%Y-%m') as month_year,
    COUNT(booking_id) as total_bookings,
    SUM(CASE WHEN booking_status = 'Confirmed' THEN total_amount ELSE 0 END) as revenue,
    SUM(CASE WHEN booking_status = 'Cancelled' THEN total_amount ELSE 0 END) as cancelled_amount,
    AVG(total_amount) as avg_booking_value
FROM bookings
GROUP BY YEAR(booking_date), MONTH(booking_date)
ORDER BY year DESC, month DESC;


-- Query 5: Bus utilization statistics
SELECT 
    bus.bus_number,
    bus.bus_type,
    bus.operator_name,
    bus.total_seats,
    COUNT(DISTINCT s.schedule_id) as total_trips,
    SUM(b.num_seats) as total_seats_sold,
    ROUND((SUM(b.num_seats) / (COUNT(DISTINCT s.schedule_id) * bus.total_seats)) * 100, 2) as occupancy_rate,
    SUM(b.total_amount) as total_revenue
FROM buses bus
LEFT JOIN schedules s ON bus.bus_id = s.bus_id
LEFT JOIN bookings b ON s.schedule_id = b.schedule_id AND b.booking_status = 'Confirmed'
GROUP BY bus.bus_id
ORDER BY occupancy_rate DESC;


-- ================================================================
-- SECTION 3: HAVING CLAUSE
-- ================================================================

-- Query 6: Routes with high revenue (using HAVING)
SELECT 
    r.route_name,
    COUNT(b.booking_id) as total_bookings,
    SUM(b.total_amount) as total_revenue,
    AVG(b.total_amount) as avg_revenue
FROM routes r
INNER JOIN schedules s ON r.route_id = s.route_id
INNER JOIN bookings b ON s.schedule_id = b.schedule_id
WHERE b.booking_status = 'Confirmed'
GROUP BY r.route_id, r.route_name
HAVING SUM(b.total_amount) > 5000 AND COUNT(b.booking_id) > 3
ORDER BY total_revenue DESC;


-- Query 7: Active passengers (multiple bookings)
SELECT 
    p.passenger_id,
    CONCAT(p.first_name, ' ', p.last_name) as passenger_name,
    p.email,
    COUNT(b.booking_id) as total_bookings,
    SUM(b.total_amount) as total_spent
FROM passengers p
INNER JOIN bookings b ON p.passenger_id = b.passenger_id
WHERE b.booking_status = 'Confirmed'
GROUP BY p.passenger_id, p.first_name, p.last_name, p.email
HAVING COUNT(b.booking_id) >= 3
ORDER BY total_spent DESC;


-- ================================================================
-- SECTION 4: SUBQUERIES
-- ================================================================

-- Query 8: Passengers with above-average spending
SELECT 
    passenger_id,
    first_name,
    last_name,
    email,
    (SELECT COUNT(*) FROM bookings WHERE passenger_id = p.passenger_id AND booking_status = 'Confirmed') as total_bookings,
    (SELECT SUM(total_amount) FROM bookings WHERE passenger_id = p.passenger_id AND booking_status = 'Confirmed') as total_spent
FROM passengers p
WHERE passenger_id IN (
    SELECT passenger_id
    FROM bookings
    WHERE total_amount > (
        SELECT AVG(total_amount)
        FROM bookings
        WHERE booking_status = 'Confirmed'
    )
)
ORDER BY total_spent DESC;


-- Query 9: Routes with maximum bookings
SELECT 
    r.route_name,
    r.source_city,
    r.destination_city,
    (SELECT COUNT(*) 
     FROM bookings b 
     JOIN schedules s ON b.schedule_id = s.schedule_id 
     WHERE s.route_id = r.route_id AND b.booking_status = 'Confirmed') as booking_count
FROM routes r
WHERE route_id = (
    SELECT s.route_id
    FROM schedules s
    JOIN bookings b ON s.schedule_id = b.schedule_id
    WHERE b.booking_status = 'Confirmed'
    GROUP BY s.route_id
    ORDER BY COUNT(*) DESC
    LIMIT 1
);


-- Query 10: Find schedules with low occupancy
SELECT 
    s.schedule_id,
    r.route_name,
    s.departure_date,
    bus.total_seats,
    s.available_seats,
    (bus.total_seats - s.available_seats) as seats_sold,
    ROUND(((bus.total_seats - s.available_seats) / bus.total_seats) * 100, 2) as occupancy_rate
FROM schedules s
JOIN routes r ON s.route_id = r.route_id
JOIN buses bus ON s.bus_id = bus.bus_id
WHERE s.status = 'Active'
AND ((bus.total_seats - s.available_seats) / bus.total_seats) * 100 < (
    SELECT AVG((b2.total_seats - s2.available_seats) / b2.total_seats) * 100
    FROM schedules s2
    JOIN buses b2 ON s2.bus_id = b2.bus_id
    WHERE s2.status = 'Active'
)
ORDER BY occupancy_rate ASC;


-- ================================================================
-- SECTION 5: SET OPERATIONS
-- ================================================================

-- Query 11: UNION - All cities (source and destination)
SELECT DISTINCT source_city as city, 'Source' as city_type FROM routes
UNION
SELECT DISTINCT destination_city as city, 'Destination' as city_type FROM routes
ORDER BY city;


-- Query 12: UNION - Combined booking status overview
SELECT 
    'Confirmed' as status,
    COUNT(*) as count,
    SUM(total_amount) as total_amount
FROM bookings
WHERE booking_status = 'Confirmed'
UNION ALL
SELECT 
    'Cancelled' as status,
    COUNT(*) as count,
    SUM(total_amount) as total_amount
FROM bookings
WHERE booking_status = 'Cancelled'
UNION ALL
SELECT 
    'Pending' as status,
    COUNT(*) as count,
    SUM(total_amount) as total_amount
FROM bookings
WHERE booking_status = 'Pending';


-- ================================================================
-- SECTION 6: CORRELATED SUBQUERIES
-- ================================================================

-- Query 13: Passengers with more bookings than average
SELECT 
    p.passenger_id,
    CONCAT(p.first_name, ' ', p.last_name) as name,
    (SELECT COUNT(*) FROM bookings b WHERE b.passenger_id = p.passenger_id) as booking_count
FROM passengers p
WHERE (
    SELECT COUNT(*)
    FROM bookings b
    WHERE b.passenger_id = p.passenger_id
) > (
    SELECT AVG(booking_count)
    FROM (
        SELECT COUNT(*) as booking_count
        FROM bookings
        GROUP BY passenger_id
    ) as avg_bookings
)
ORDER BY booking_count DESC;


-- ================================================================
-- SECTION 7: CASE STATEMENTS
-- ================================================================

-- Query 14: Categorize bookings by amount
SELECT 
    booking_id,
    total_amount,
    CASE 
        WHEN total_amount < 500 THEN 'Budget'
        WHEN total_amount BETWEEN 500 AND 1000 THEN 'Standard'
        WHEN total_amount BETWEEN 1000 AND 2000 THEN 'Premium'
        ELSE 'Luxury'
    END as booking_category,
    booking_status
FROM bookings
ORDER BY total_amount DESC;


-- Query 15: Customer loyalty classification
SELECT 
    p.passenger_id,
    CONCAT(p.first_name, ' ', p.last_name) as passenger_name,
    COUNT(b.booking_id) as total_bookings,
    SUM(b.total_amount) as total_spent,
    CASE 
        WHEN COUNT(b.booking_id) >= 10 THEN 'Platinum'
        WHEN COUNT(b.booking_id) >= 5 THEN 'Gold'
        WHEN COUNT(b.booking_id) >= 3 THEN 'Silver'
        ELSE 'Bronze'
    END as loyalty_tier
FROM passengers p
LEFT JOIN bookings b ON p.passenger_id = b.passenger_id AND b.booking_status = 'Confirmed'
GROUP BY p.passenger_id, p.first_name, p.last_name
ORDER BY total_bookings DESC;


-- ================================================================
-- SECTION 8: DATE & TIME FUNCTIONS
-- ================================================================

-- Query 16: Bookings by day of week
SELECT 
    DAYNAME(booking_date) as day_name,
    COUNT(*) as total_bookings,
    SUM(total_amount) as revenue
FROM bookings
WHERE booking_status = 'Confirmed'
GROUP BY DAYNAME(booking_date), DAYOFWEEK(booking_date)
ORDER BY DAYOFWEEK(booking_date);


-- Query 17: Peak booking hours analysis
SELECT 
    HOUR(booking_date) as booking_hour,
    COUNT(*) as booking_count,
    SUM(total_amount) as revenue
FROM bookings
WHERE booking_status = 'Confirmed'
GROUP BY HOUR(booking_date)
ORDER BY booking_count DESC;


-- ================================================================
-- SECTION 9: WINDOW FUNCTIONS (MySQL 8.0+)
-- ================================================================

-- Query 18: Ranking routes by revenue
SELECT 
    route_name,
    total_revenue,
    RANK() OVER (ORDER BY total_revenue DESC) as revenue_rank,
    DENSE_RANK() OVER (ORDER BY total_revenue DESC) as dense_rank
FROM (
    SELECT 
        r.route_name,
        SUM(b.total_amount) as total_revenue
    FROM routes r
    JOIN schedules s ON r.route_id = s.route_id
    JOIN bookings b ON s.schedule_id = b.schedule_id
    WHERE b.booking_status = 'Confirmed'
    GROUP BY r.route_id, r.route_name
) as route_revenue;


-- Query 19: Running total of revenue
SELECT 
    DATE(booking_date) as date,
    SUM(total_amount) as daily_revenue,
    SUM(SUM(total_amount)) OVER (ORDER BY DATE(booking_date)) as running_total
FROM bookings
WHERE booking_status = 'Confirmed'
GROUP BY DATE(booking_date)
ORDER BY date;


-- ================================================================
-- SECTION 10: COMPLEX ANALYTICAL QUERIES
-- ================================================================

-- Query 20: Route profitability analysis
SELECT 
    r.route_name,
    r.source_city,
    r.destination_city,
    r.distance_km,
    COUNT(DISTINCT s.schedule_id) as total_schedules,
    COUNT(b.booking_id) as total_bookings,
    SUM(b.num_seats) as seats_sold,
    SUM(bus.total_seats) as total_capacity,
    ROUND((SUM(b.num_seats) / SUM(bus.total_seats)) * 100, 2) as utilization_rate,
    SUM(b.total_amount) as revenue,
    ROUND(SUM(b.total_amount) / COUNT(DISTINCT s.schedule_id), 2) as revenue_per_schedule,
    ROUND(SUM(b.total_amount) / r.distance_km, 2) as revenue_per_km
FROM routes r
LEFT JOIN schedules s ON r.route_id = s.route_id
LEFT JOIN buses bus ON s.bus_id = bus.bus_id
LEFT JOIN bookings b ON s.schedule_id = b.schedule_id AND b.booking_status = 'Confirmed'
GROUP BY r.route_id
HAVING COUNT(DISTINCT s.schedule_id) > 0
ORDER BY revenue DESC;


-- Query 21: Customer retention analysis
SELECT 
    p.passenger_id,
    CONCAT(p.first_name, ' ', p.last_name) as passenger_name,
    MIN(b.booking_date) as first_booking,
    MAX(b.booking_date) as last_booking,
    COUNT(b.booking_id) as total_bookings,
    DATEDIFF(MAX(b.booking_date), MIN(b.booking_date)) as customer_lifetime_days,
    SUM(b.total_amount) as lifetime_value,
    ROUND(SUM(b.total_amount) / COUNT(b.booking_id), 2) as avg_booking_value
FROM passengers p
JOIN bookings b ON p.passenger_id = b.passenger_id
WHERE b.booking_status = 'Confirmed'
GROUP BY p.passenger_id, p.first_name, p.last_name
HAVING COUNT(b.booking_id) > 1
ORDER BY lifetime_value DESC;


-- Query 22: Payment method analysis
SELECT 
    pay.payment_method,
    COUNT(*) as transaction_count,
    SUM(pay.payment_amount) as total_amount,
    AVG(pay.payment_amount) as avg_transaction,
    MIN(pay.payment_amount) as min_transaction,
    MAX(pay.payment_amount) as max_transaction,
    COUNT(CASE WHEN pay.payment_status = 'Success' THEN 1 END) as successful,
    COUNT(CASE WHEN pay.payment_status = 'Failed' THEN 1 END) as failed,
    ROUND((COUNT(CASE WHEN pay.payment_status = 'Success' THEN 1 END) / COUNT(*)) * 100, 2) as success_rate
FROM payments pay
GROUP BY pay.payment_method
ORDER BY total_amount DESC;


-- ================================================================
-- SECTION 11: TESTING FUNCTIONS AND PROCEDURES
-- ================================================================

-- Test Function 1: Calculate fare
SELECT calculate_total_fare(500.00, 2) as 'Total Fare for 2 seats @ ₹500';

-- Test Function 2: Get available seats
SELECT get_available_seats(1) as 'Available Seats for Schedule 1';

-- Test Function 3: Generate booking ID
SELECT generate_booking_id() as 'New Booking ID';

-- Test Procedure 1: Daily report
CALL generate_daily_report(CURDATE());

-- Test Procedure 2: Top passengers
CALL get_top_passengers(10);


-- ================================================================
-- SECTION 12: VIEW QUERIES
-- ================================================================

-- Query all views
SELECT * FROM booking_summary LIMIT 10;
SELECT * FROM daily_revenue_report WHERE booking_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY);
SELECT * FROM route_performance ORDER BY total_revenue DESC;
SELECT * FROM passenger_statistics WHERE total_bookings >= 2;
SELECT * FROM available_schedules WHERE departure_date = CURDATE();


-- ================================================================
-- END OF ADVANCED SQL QUERIES
-- ================================================================

-- Summary Statistics
SELECT 
    'Database Summary' as report_type,
    (SELECT COUNT(*) FROM passengers) as total_passengers,
    (SELECT COUNT(*) FROM routes) as total_routes,
    (SELECT COUNT(*) FROM buses) as total_buses,
    (SELECT COUNT(*) FROM schedules) as total_schedules,
    (SELECT COUNT(*) FROM bookings) as total_bookings,
    (SELECT SUM(total_amount) FROM bookings WHERE booking_status = 'Confirmed') as total_revenue;

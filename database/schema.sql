-- ============================================================
-- Bus Ticket Booking System - MySQL Database Schema
-- ============================================================
-- Defines normalized tables (3NF), indexes, views, stored
-- functions, stored procedures, and triggers.
-- ============================================================

DROP DATABASE IF EXISTS bus_booking_system;
CREATE DATABASE bus_booking_system
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
USE bus_booking_system;

-- ============================================================
-- TABLES
-- ============================================================

-- 1. Admins
CREATE TABLE admins (
    admin_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username)
);

-- Default local development admin account (username: admin, password: admin123).
-- Change this password immediately via /admin/change-password in non-local environments.
INSERT INTO admins (username, password_hash, email)
VALUES (
    'admin',
    'scrypt:32768:8:1$vqjldpsL49RI4nX5$db1d22d860596ed6c15649f2f8aa9eaea728ec3e47109d179be74489a08b55c2495a200d9cbf0225ebc879dbe035eae26d8d81dc3ff93e68e90584f9bcb27760',
    'admin@busbooking.com'
);

-- 2. Passengers
CREATE TABLE passengers (
    passenger_id INT PRIMARY KEY AUTO_INCREMENT,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    age INT CHECK (age > 0 AND age < 120),
    gender ENUM('Male', 'Female', 'Other'),
    address TEXT,
    city VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_phone (phone)
);

-- 3. Routes
CREATE TABLE routes (
    route_id INT PRIMARY KEY AUTO_INCREMENT,
    route_name VARCHAR(100) NOT NULL,
    source_city VARCHAR(50) NOT NULL,
    destination_city VARCHAR(50) NOT NULL,
    distance_km DECIMAL(6,2) CHECK (distance_km > 0),
    duration_hours DECIMAL(4,2) CHECK (duration_hours > 0),
    base_fare DECIMAL(8,2) NOT NULL CHECK (base_fare >= 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_cities (source_city, destination_city)
);

-- 4. Buses
CREATE TABLE buses (
    bus_id INT PRIMARY KEY AUTO_INCREMENT,
    bus_number VARCHAR(20) UNIQUE NOT NULL,
    bus_type ENUM('AC', 'Non-AC', 'Sleeper', 'Semi-Sleeper') DEFAULT 'Non-AC',
    total_seats INT NOT NULL CHECK (total_seats > 0),
    operator_name VARCHAR(100),
    registration_number VARCHAR(30) UNIQUE,
    amenities TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_bus_number (bus_number)
);

-- 5. Schedules
CREATE TABLE schedules (
    schedule_id INT PRIMARY KEY AUTO_INCREMENT,
    route_id INT NOT NULL,
    bus_id INT NOT NULL,
    departure_time TIME NOT NULL,
    arrival_time TIME NOT NULL,
    departure_date DATE NOT NULL,
    available_seats INT NOT NULL CHECK (available_seats >= 0),
    fare_amount DECIMAL(8,2) NOT NULL CHECK (fare_amount >= 0),
    status ENUM('Active', 'Cancelled', 'Completed') DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (route_id) REFERENCES routes(route_id) ON DELETE CASCADE,
    FOREIGN KEY (bus_id) REFERENCES buses(bus_id) ON DELETE CASCADE,
    INDEX idx_departure_date (departure_date),
    INDEX idx_route_date (route_id, departure_date),
    INDEX idx_status (status),
    INDEX idx_schedule_status_date (status, departure_date)
);

-- 6. Bookings
CREATE TABLE bookings (
    booking_id VARCHAR(20) PRIMARY KEY,
    passenger_id INT NOT NULL,
    schedule_id INT NOT NULL,
    seat_numbers VARCHAR(50) NOT NULL,
    num_seats INT NOT NULL DEFAULT 1 CHECK (num_seats > 0),
    total_amount DECIMAL(8,2) NOT NULL CHECK (total_amount >= 0),
    booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    booking_status ENUM('Confirmed', 'Cancelled', 'Pending', 'Completed') DEFAULT 'Pending',
    payment_status ENUM('Paid', 'Pending', 'Failed', 'Refunded', 'Pending_Approval') DEFAULT 'Pending',
    payment_method ENUM('bKash', 'Nagad', 'Rocket', 'Cash') DEFAULT 'bKash',
    transaction_id VARCHAR(100) UNIQUE NULL,
    bkash_number VARCHAR(20) DEFAULT '01712345678',
    payment_submitted_time TIMESTAMP NULL,
    cancellation_date TIMESTAMP NULL,
    FOREIGN KEY (passenger_id) REFERENCES passengers(passenger_id) ON DELETE CASCADE,
    FOREIGN KEY (schedule_id) REFERENCES schedules(schedule_id) ON DELETE CASCADE,
    INDEX idx_passenger (passenger_id),
    INDEX idx_schedule (schedule_id),
    INDEX idx_booking_status (booking_status),
    INDEX idx_payment_status (payment_status),
    INDEX idx_booking_date (booking_date),
    INDEX idx_booking_passenger_status (passenger_id, booking_status)
);

-- 7. Payments
CREATE TABLE payments (
    payment_id INT PRIMARY KEY AUTO_INCREMENT,
    booking_id VARCHAR(20) NOT NULL,
    payment_method ENUM('bKash', 'Nagad', 'Rocket', 'Credit Card', 'Debit Card', 'Cash', 'Bank Transfer') DEFAULT 'bKash',
    payment_amount DECIMAL(8,2) NOT NULL CHECK (payment_amount >= 0),
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    transaction_id VARCHAR(100) UNIQUE,
    payment_status ENUM('Success', 'Failed', 'Pending') DEFAULT 'Pending',
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE CASCADE,
    INDEX idx_booking (booking_id),
    INDEX idx_transaction (transaction_id),
    INDEX idx_payment_status (payment_status)
);

-- 8. Seat Availability
CREATE TABLE seat_availability (
    availability_id INT PRIMARY KEY AUTO_INCREMENT,
    schedule_id INT NOT NULL,
    seat_number INT NOT NULL,
    is_available BOOLEAN DEFAULT TRUE,
    booking_id VARCHAR(20) NULL,
    FOREIGN KEY (schedule_id) REFERENCES schedules(schedule_id) ON DELETE CASCADE,
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE SET NULL,
    UNIQUE KEY unique_schedule_seat (schedule_id, seat_number),
    INDEX idx_schedule_availability (schedule_id, is_available)
);

-- 9. Booking Audit Log
CREATE TABLE booking_audit_log (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    booking_id VARCHAR(20),
    action VARCHAR(50),
    old_status VARCHAR(20),
    new_status VARCHAR(20),
    changed_by VARCHAR(50),
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_booking (booking_id)
);

-- ============================================================
-- VIEWS
-- ============================================================

-- View 1: Denormalized booking summary for passenger and admin views
CREATE VIEW booking_summary AS
SELECT
    b.booking_id,
    b.passenger_id,
    b.schedule_id,
    CONCAT(p.first_name, ' ', p.last_name) AS passenger_name,
    p.email,
    p.phone,
    r.route_name,
    r.source_city,
    r.destination_city,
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
    b.payment_method,
    b.transaction_id,
    b.bkash_number,
    b.payment_submitted_time,
    b.booking_date,
    b.cancellation_date
FROM bookings b
INNER JOIN passengers p ON b.passenger_id = p.passenger_id
INNER JOIN schedules s ON b.schedule_id = s.schedule_id
INNER JOIN routes r ON s.route_id = r.route_id
INNER JOIN buses bus ON s.bus_id = bus.bus_id;

-- View 2: Daily revenue breakdown by route
CREATE VIEW daily_revenue_report AS
SELECT
    DATE(b.booking_date) AS booking_date,
    r.source_city,
    r.destination_city,
    COUNT(b.booking_id) AS total_bookings,
    COALESCE(SUM(b.num_seats), 0) AS total_seats_sold,
    COALESCE(SUM(b.total_amount), 0) AS daily_revenue,
    COALESCE(ROUND(AVG(b.total_amount), 2), 0) AS avg_booking_value,
    COALESCE(SUM(CASE WHEN b.booking_status = 'Confirmed' THEN b.total_amount ELSE 0 END), 0) AS confirmed_revenue,
    COALESCE(SUM(CASE WHEN b.booking_status = 'Cancelled' THEN b.total_amount ELSE 0 END), 0) AS cancelled_revenue
FROM bookings b
INNER JOIN schedules s ON b.schedule_id = s.schedule_id
INNER JOIN routes r ON s.route_id = r.route_id
GROUP BY DATE(b.booking_date), r.route_id, r.source_city, r.destination_city;

-- View 3: Route performance metrics
CREATE VIEW route_performance AS
SELECT
    r.route_id,
    r.route_name,
    r.source_city,
    r.destination_city,
    r.distance_km,
    COUNT(DISTINCT s.schedule_id) AS total_schedules,
    COUNT(DISTINCT b.booking_id) AS total_bookings,
    COALESCE(SUM(CASE WHEN b.booking_status = 'Confirmed' THEN b.num_seats ELSE 0 END), 0) AS total_seats_sold,
    COALESCE(SUM(CASE WHEN b.booking_status = 'Confirmed' THEN b.total_amount ELSE 0 END), 0) AS total_revenue,
    COALESCE(ROUND(AVG(CASE WHEN b.booking_status = 'Confirmed' THEN b.total_amount END), 2), 0) AS avg_booking_amount,
    COALESCE(
        ROUND(
            (SUM(CASE WHEN b.booking_status = 'Confirmed' THEN b.num_seats ELSE 0 END)
             / NULLIF(COUNT(DISTINCT s.schedule_id) * AVG(bus.total_seats), 0)) * 100,
            2
        ),
        0
    ) AS avg_occupancy_rate
FROM routes r
LEFT JOIN schedules s ON r.route_id = s.route_id
LEFT JOIN bookings b ON s.schedule_id = b.schedule_id
LEFT JOIN buses bus ON s.bus_id = bus.bus_id
GROUP BY r.route_id, r.route_name, r.source_city, r.destination_city, r.distance_km;

-- View 4: Passenger booking statistics
CREATE VIEW passenger_statistics AS
SELECT
    p.passenger_id,
    CONCAT(p.first_name, ' ', p.last_name) AS passenger_name,
    p.email,
    p.city,
    COUNT(b.booking_id) AS total_bookings,
    COALESCE(SUM(CASE WHEN b.booking_status = 'Confirmed' THEN b.num_seats ELSE 0 END), 0) AS total_tickets,
    COALESCE(SUM(CASE WHEN b.booking_status = 'Confirmed' THEN b.total_amount ELSE 0 END), 0) AS total_spent,
    COALESCE(ROUND(AVG(CASE WHEN b.booking_status = 'Confirmed' THEN b.total_amount END), 2), 0) AS avg_booking_value,
    MAX(b.booking_date) AS last_booking_date,
    MIN(b.booking_date) AS first_booking_date
FROM passengers p
LEFT JOIN bookings b ON p.passenger_id = b.passenger_id
GROUP BY p.passenger_id, p.first_name, p.last_name, p.email, p.city;

-- View 5: Active upcoming schedules with available seats
CREATE VIEW available_schedules AS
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
    bus.bus_number,
    bus.bus_type,
    bus.operator_name,
    bus.total_seats,
    s.available_seats,
    s.fare_amount,
    bus.amenities
FROM schedules s
INNER JOIN routes r ON s.route_id = r.route_id
INNER JOIN buses bus ON s.bus_id = bus.bus_id
WHERE s.status = 'Active'
  AND s.available_seats > 0
  AND s.departure_date >= CURDATE();

-- ============================================================
-- STORED FUNCTIONS
-- ============================================================

-- Function 1: Calculate total fare with 18% tax and BDT 50 service charge
DELIMITER //
CREATE FUNCTION calculate_total_fare(
    base_fare DECIMAL(8,2),
    seat_count INT
)
RETURNS DECIMAL(8,2)
NO SQL
DETERMINISTIC
BEGIN
    DECLARE tax_rate DECIMAL(4,2) DEFAULT 0.18;
    DECLARE service_charge DECIMAL(6,2) DEFAULT 50.00;
    DECLARE total DECIMAL(8,2);

    SET total = (base_fare * seat_count * (1 + tax_rate)) + service_charge;
    RETURN ROUND(total, 2);
END//
DELIMITER ;

-- Function 2: Generate unique booking ID
DELIMITER //
CREATE FUNCTION generate_booking_id()
RETURNS VARCHAR(20)
NOT DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE new_id VARCHAR(20);
    DECLARE timestamp_part BIGINT;
    DECLARE counter INT;

    SET timestamp_part = UNIX_TIMESTAMP();
    SET counter = (SELECT COUNT(*) FROM bookings WHERE booking_date >= CURDATE()) + 1;
    SET new_id = CONCAT('BK', timestamp_part, LPAD(counter, 3, '0'));

    RETURN new_id;
END//
DELIMITER ;

-- Function 3: Get available seat count for a schedule
DELIMITER //
CREATE FUNCTION get_available_seats(sched_id INT)
RETURNS INT
READS SQL DATA
BEGIN
    DECLARE avail_seats INT;

    SELECT available_seats INTO avail_seats
    FROM schedules
    WHERE schedule_id = sched_id;

    RETURN IFNULL(avail_seats, 0);
END//
DELIMITER ;

-- Function 4: Calculate refund amount (80% refund policy)
DELIMITER //
CREATE FUNCTION calculate_refund_amount(booking_amount DECIMAL(8,2))
RETURNS DECIMAL(8,2)
NO SQL
DETERMINISTIC
BEGIN
    DECLARE refund_rate DECIMAL(3,2) DEFAULT 0.80;
    RETURN ROUND(booking_amount * refund_rate, 2);
END//
DELIMITER ;

-- ============================================================
-- STORED PROCEDURES
-- ============================================================

-- Procedure 1: Sync seat_availability for confirmed & paid bookings using a cursor
DELIMITER //
CREATE PROCEDURE update_seat_availability()
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE v_schedule_id INT;
    DECLARE v_seat_numbers VARCHAR(50);
    DECLARE v_booking_id VARCHAR(20);

    DECLARE booking_cursor CURSOR FOR
        SELECT schedule_id, seat_numbers, booking_id
        FROM bookings
        WHERE booking_status = 'Confirmed' AND payment_status = 'Paid';

    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;

    OPEN booking_cursor;

    booking_loop: LOOP
        FETCH booking_cursor INTO v_schedule_id, v_seat_numbers, v_booking_id;

        IF done THEN
            LEAVE booking_loop;
        END IF;

        UPDATE seat_availability
        SET is_available = FALSE,
            booking_id = v_booking_id
        WHERE schedule_id = v_schedule_id
          AND FIND_IN_SET(seat_number, v_seat_numbers) > 0;
    END LOOP;

    CLOSE booking_cursor;
END//
DELIMITER ;

-- Procedure 2: Transactionally cancel a confirmed booking with refund calculation
-- Seat restoration is handled atomically by the restore_seats_after_cancellation trigger.
DELIMITER //
CREATE PROCEDURE cancel_booking(IN booking_id_param VARCHAR(20))
BEGIN
    DECLARE v_amount DECIMAL(8,2) DEFAULT NULL;
    DECLARE v_refund_amount DECIMAL(8,2);

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SELECT 'Error: Booking cancellation failed' AS message;
    END;

    START TRANSACTION;

    SELECT total_amount
    INTO v_amount
    FROM bookings
    WHERE booking_id = booking_id_param AND booking_status = 'Confirmed'
    FOR UPDATE;

    IF v_amount IS NULL THEN
        ROLLBACK;
        SELECT 'Error: Confirmed booking not found' AS message;
    ELSE
        SET v_refund_amount = calculate_refund_amount(v_amount);

        UPDATE bookings
        SET booking_status = 'Cancelled',
            payment_status = 'Refunded',
            cancellation_date = NOW()
        WHERE booking_id = booking_id_param;

        COMMIT;
        SELECT CONCAT('Booking cancelled. Refund amount: ', v_refund_amount) AS message;
    END IF;
END//
DELIMITER ;

-- Procedure 3: Generate daily revenue report by route
DELIMITER //
CREATE PROCEDURE generate_daily_report(IN report_date DATE)
BEGIN
    SELECT
        r.route_name,
        COUNT(b.booking_id) AS total_bookings,
        COALESCE(SUM(b.num_seats), 0) AS seats_sold,
        COALESCE(SUM(CASE WHEN b.booking_status = 'Confirmed' THEN b.total_amount ELSE 0 END), 0) AS revenue,
        COALESCE(ROUND(AVG(b.total_amount), 2), 0) AS avg_booking_value
    FROM bookings b
    INNER JOIN schedules s ON b.schedule_id = s.schedule_id
    INNER JOIN routes r ON s.route_id = r.route_id
    WHERE DATE(b.booking_date) = report_date
    GROUP BY r.route_id, r.route_name
    ORDER BY revenue DESC;
END//
DELIMITER ;

-- Procedure 4: Retrieve top passengers by confirmed spend
DELIMITER //
CREATE PROCEDURE get_top_passengers(IN limit_count INT)
BEGIN
    SELECT
        p.passenger_id,
        CONCAT(p.first_name, ' ', p.last_name) AS passenger_name,
        p.email,
        COUNT(b.booking_id) AS total_bookings,
        COALESCE(SUM(b.total_amount), 0) AS total_spent,
        MAX(b.booking_date) AS last_booking
    FROM passengers p
    INNER JOIN bookings b ON p.passenger_id = b.passenger_id
    WHERE b.booking_status = 'Confirmed'
    GROUP BY p.passenger_id, p.first_name, p.last_name, p.email
    ORDER BY total_spent DESC
    LIMIT limit_count;
END//
DELIMITER ;

-- ============================================================
-- TRIGGERS
-- ============================================================

-- Trigger 1: Decrement available seats when a booking is inserted as Confirmed
DELIMITER //
CREATE TRIGGER update_available_seats_after_booking
AFTER INSERT ON bookings
FOR EACH ROW
BEGIN
    IF NEW.booking_status = 'Confirmed' THEN
        UPDATE schedules
        SET available_seats = GREATEST(0, available_seats - NEW.num_seats)
        WHERE schedule_id = NEW.schedule_id;
    END IF;
END//
DELIMITER ;

-- Trigger 2: Atomically restore seats when a Pending or Confirmed booking is cancelled
DELIMITER //
CREATE TRIGGER restore_seats_after_cancellation
AFTER UPDATE ON bookings
FOR EACH ROW
BEGIN
    IF OLD.booking_status IN ('Confirmed', 'Pending') AND NEW.booking_status = 'Cancelled' THEN
        UPDATE schedules
        SET available_seats = available_seats + NEW.num_seats
        WHERE schedule_id = NEW.schedule_id;

        UPDATE seat_availability
        SET is_available = TRUE,
            booking_id = NULL
        WHERE schedule_id = NEW.schedule_id
          AND booking_id = NEW.booking_id;
    END IF;
END//
DELIMITER ;

-- Trigger 3: Record booking status transitions in the audit log
DELIMITER //
CREATE TRIGGER log_booking_changes
AFTER UPDATE ON bookings
FOR EACH ROW
BEGIN
    IF OLD.booking_status <> NEW.booking_status THEN
        INSERT INTO booking_audit_log (booking_id, action, old_status, new_status, changed_by)
        VALUES (NEW.booking_id, 'STATUS_CHANGE', OLD.booking_status, NEW.booking_status, USER());
    END IF;
END//
DELIMITER ;

-- Trigger 4: Populate per-seat inventory rows when a new schedule is created
DELIMITER //
CREATE TRIGGER initialize_seat_availability
AFTER INSERT ON schedules
FOR EACH ROW
BEGIN
    DECLARE seat_num INT DEFAULT 1;
    DECLARE v_total_seats INT;

    SELECT bus.total_seats INTO v_total_seats
    FROM buses bus
    WHERE bus.bus_id = NEW.bus_id;

    WHILE seat_num <= v_total_seats DO
        INSERT INTO seat_availability (schedule_id, seat_number, is_available)
        VALUES (NEW.schedule_id, seat_num, TRUE);
        SET seat_num = seat_num + 1;
    END WHILE;
END//
DELIMITER ;

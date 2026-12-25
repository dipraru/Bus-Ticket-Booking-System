-- ============================================================
-- Bus Ticket Booking System - Sample Seed Data
-- ============================================================
-- Optional development dataset with Bangladesh intercity routes,
-- buses, upcoming schedules (relative to CURDATE()), and sample
-- bookings for local testing.
--
-- Demo passenger login (all seeded accounts):
--   Email: rahim.ahmed@example.com
--   Password: password123
-- ============================================================

USE bus_booking_system;

-- 1. Sample Passengers (password for all demo accounts: password123)
INSERT INTO passengers (first_name, last_name, email, phone, password_hash, age, gender, address, city) VALUES
('Rahim', 'Ahmed', 'rahim.ahmed@example.com', '+8801712345678', 'scrypt:32768:8:1$DemoPassengerSlt$b0494d23340bab4d67b9bf16a18735ecf83240170acaaf67f71a2f745c084ab0a22a14a6ec6acb447dc8571f917027af584ca5779aac96f7441a3d2cd11e636d', 29, 'Male', 'Dhanmondi 27', 'Dhaka'),
('Nadia', 'Islam', 'nadia.islam@example.com', '+8801812345679', 'scrypt:32768:8:1$DemoPassengerSlt$b0494d23340bab4d67b9bf16a18735ecf83240170acaaf67f71a2f745c084ab0a22a14a6ec6acb447dc8571f917027af584ca5779aac96f7441a3d2cd11e636d', 26, 'Female', 'Sonadanga', 'Khulna'),
('Karim', 'Rahman', 'karim.rahman@example.com', '+8801912345680', 'scrypt:32768:8:1$DemoPassengerSlt$b0494d23340bab4d67b9bf16a18735ecf83240170acaaf67f71a2f745c084ab0a22a14a6ec6acb447dc8571f917027af584ca5779aac96f7441a3d2cd11e636d', 34, 'Male', 'Agrabad', 'Chittagong'),
('Ayesha', 'Siddique', 'ayesha.siddique@example.com', '+8801612345681', 'scrypt:32768:8:1$DemoPassengerSlt$b0494d23340bab4d67b9bf16a18735ecf83240170acaaf67f71a2f745c084ab0a22a14a6ec6acb447dc8571f917027af584ca5779aac96f7441a3d2cd11e636d', 28, 'Female', 'Zindabazar', 'Sylhet'),
('Tariq', 'Hassan', 'tariq.hassan@example.com', '+8801712345682', 'scrypt:32768:8:1$DemoPassengerSlt$b0494d23340bab4d67b9bf16a18735ecf83240170acaaf67f71a2f745c084ab0a22a14a6ec6acb447dc8571f917027af584ca5779aac96f7441a3d2cd11e636d', 31, 'Male', 'Shaheb Bazar', 'Rajshahi');

-- 2. Sample Intercity Routes
INSERT INTO routes (route_name, source_city, destination_city, distance_km, duration_hours, base_fare) VALUES
('Dhaka to Chittagong Express', 'Dhaka', 'Chittagong', 264.00, 6.00, 650.00),
('Dhaka to Sylhet Highway', 'Dhaka', 'Sylhet', 242.00, 5.50, 600.00),
('Dhaka to Khulna Express', 'Dhaka', 'Khulna', 270.00, 5.50, 700.00),
('Dhaka to Rajshahi Route', 'Dhaka', 'Rajshahi', 256.00, 6.00, 620.00),
('Dhaka to Cox''s Bazar Overnight', 'Dhaka', 'Cox''s Bazar', 400.00, 9.50, 1100.00),
('Chittagong to Cox''s Bazar', 'Chittagong', 'Cox''s Bazar', 152.00, 3.50, 420.00),
('Dhaka to Barisal Express', 'Dhaka', 'Barisal', 195.00, 4.50, 550.00),
('Dhaka to Rangpur Highway', 'Dhaka', 'Rangpur', 306.00, 7.00, 750.00);

-- 3. Sample Fleet
INSERT INTO buses (bus_number, bus_type, total_seats, operator_name, registration_number, amenities) VALUES
('GL-101', 'AC', 36, 'Green Line Paribahan', 'DHAKA-METRO-BA-11-1001', 'AC, WiFi, Reclining Seats, Water Bottle, USB Charging'),
('HN-204', 'Non-AC', 40, 'Hanif Enterprise', 'DHAKA-METRO-BA-11-2004', 'Reclining Seats, Luggage Compartment, Reading Light'),
('SH-305', 'AC', 36, 'Shohagh Paribahan', 'DHAKA-METRO-BA-11-3005', 'AC, WiFi, Blanket, Water Bottle, Charging Port'),
('EN-412', 'AC', 40, 'Ena Transport', 'DHAKA-METRO-BA-14-4012', 'AC, Pushback Seats, GPS Tracking, Water Bottle'),
('DS-508', 'Sleeper', 28, 'Desh Travels', 'DHAKA-METRO-BA-15-5008', 'AC, Sleeper Berth, Blanket, Pillow, USB Charging'),
('SD-610', 'Semi-Sleeper', 36, 'Soudia Coach Service', 'CHATTO-METRO-BA-11-6010', 'AC, Semi-Sleeper Seats, Snacks, Charging Port'),
('SM-715', 'Non-AC', 40, 'Shyamoli Paribahan', 'DHAKA-METRO-BA-12-7015', 'Pushback Seats, Overhead Storage, Reading Light'),
('ST-820', 'Sleeper', 28, 'Saintmartin Hyundai', 'DHAKA-METRO-BA-15-8020', 'AC, Business Class Sleeper, WiFi, Blanket, Refreshments');

-- 4. Dynamic Upcoming Schedules (trigger automatically populates seat_availability)
INSERT INTO schedules (route_id, bus_id, departure_time, arrival_time, departure_date, available_seats, fare_amount, status) VALUES
(1, 1, '07:30:00', '13:30:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 36, 950.00, 'Active'),
(1, 2, '22:30:00', '04:30:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 40, 650.00, 'Active'),
(2, 4, '08:00:00', '13:30:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 40, 780.00, 'Active'),
(3, 3, '09:00:00', '14:30:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 36, 850.00, 'Active'),
(4, 5, '23:00:00', '05:00:00', DATE_ADD(CURDATE(), INTERVAL 2 DAY), 28, 1200.00, 'Active'),
(5, 8, '21:30:00', '07:00:00', DATE_ADD(CURDATE(), INTERVAL 2 DAY), 28, 1800.00, 'Active'),
(6, 6, '10:00:00', '13:30:00', DATE_ADD(CURDATE(), INTERVAL 2 DAY), 36, 520.00, 'Active'),
(7, 7, '08:30:00', '13:00:00', DATE_ADD(CURDATE(), INTERVAL 3 DAY), 40, 550.00, 'Active'),
(8, 2, '21:00:00', '04:00:00', DATE_ADD(CURDATE(), INTERVAL 3 DAY), 40, 750.00, 'Active'),
(1, 3, '15:00:00', '21:00:00', DATE_ADD(CURDATE(), INTERVAL 4 DAY), 36, 980.00, 'Active'),
(3, 1, '08:00:00', '13:30:00', DATE_ADD(CURDATE(), INTERVAL 5 DAY), 36, 900.00, 'Active'),
(5, 5, '22:00:00', '07:30:00', DATE_ADD(CURDATE(), INTERVAL 6 DAY), 28, 1650.00, 'Active');

-- 5. Sample Bookings (confirmed bookings fire update_available_seats_after_booking trigger)
INSERT INTO bookings (
    booking_id, passenger_id, schedule_id, seat_numbers, num_seats, total_amount,
    booking_status, payment_status, payment_method, transaction_id, payment_submitted_time
) VALUES
('BK20251001001', 1, 1, '1,2', 2, calculate_total_fare(950.00, 2), 'Confirmed', 'Paid', 'bKash', '9BK100000001', NOW()),
('BK20251001002', 2, 4, '5,6', 2, calculate_total_fare(850.00, 2), 'Confirmed', 'Paid', 'bKash', '9BK100000002', NOW()),
('BK20251001003', 3, 6, '3', 1, calculate_total_fare(1800.00, 1), 'Confirmed', 'Paid', 'bKash', '9BK100000003', NOW()),
('BK20251001004', 4, 3, '10,11', 2, calculate_total_fare(780.00, 2), 'Pending', 'Pending_Approval', 'bKash', '9BK100000004', NOW());

-- Matching payment records for confirmed bookings
INSERT INTO payments (booking_id, payment_method, payment_amount, transaction_id, payment_status) VALUES
('BK20251001001', 'bKash', calculate_total_fare(950.00, 2), '9BK100000001', 'Success'),
('BK20251001002', 'bKash', calculate_total_fare(850.00, 2), '9BK100000002', 'Success'),
('BK20251001003', 'bKash', calculate_total_fare(1800.00, 1), '9BK100000003', 'Success');

-- Sync confirmed bookings into seat_availability using the cursor-based procedure
CALL update_seat_availability();

-- Reserve seats for the pending-approval booking so inventory stays consistent
UPDATE seat_availability
SET is_available = FALSE, booking_id = 'BK20251001004'
WHERE schedule_id = 3 AND seat_number IN (10, 11);

UPDATE schedules
SET available_seats = GREATEST(0, available_seats - 2)
WHERE schedule_id = 3;


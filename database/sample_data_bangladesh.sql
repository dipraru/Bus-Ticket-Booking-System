-- ================================================================
-- Bus Ticket Booking System - Bangladesh Sample Data
-- ================================================================

USE bus_booking_system;

-- Clear existing data
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE payments;
TRUNCATE TABLE bookings;
TRUNCATE TABLE seat_availability;
TRUNCATE TABLE schedules;
TRUNCATE TABLE buses;
TRUNCATE TABLE routes;
TRUNCATE TABLE passengers;
TRUNCATE TABLE booking_audit_log;
SET FOREIGN_KEY_CHECKS = 1;

-- ================================================================
-- PASSENGERS DATA (20 records)
-- ================================================================
INSERT INTO passengers (first_name, last_name, email, phone, age, gender, address, city) VALUES
('Rahim', 'Ahmed', 'rahim.ahmed@email.com', '01712345678', 35, 'Male', 'Dhanmondi', 'Dhaka'),
('Fatima', 'Begum', 'fatima.begum@email.com', '01812345679', 33, 'Female', 'Gulshan', 'Dhaka'),
('Karim', 'Rahman', 'karim.rahman@email.com', '01912345680', 37, 'Male', 'Chittagong City', 'Chittagong'),
('Ayesha', 'Siddique', 'ayesha.siddique@email.com', '01612345681', 29, 'Female', 'Sylhet City', 'Sylhet'),
('Hasan', 'Ali', 'hasan.ali@email.com', '01712345682', 34, 'Male', 'Rajshahi City', 'Rajshahi'),
('Nadia', 'Islam', 'nadia.islam@email.com', '01812345683', 32, 'Female', 'Khulna City', 'Khulna'),
('Tariq', 'Hassan', 'tariq.hassan@email.com', '01912345684', 35, 'Male', 'Barisal City', 'Barisal'),
('Sadia', 'Khan', 'sadia.khan@email.com', '01612345685', 31, 'Female', 'Rangpur City', 'Rangpur'),
('Shakib', 'Mahmud', 'shakib.mahmud@email.com', '01712345686', 38, 'Male', 'Comilla City', 'Comilla'),
('Tasnim', 'Akter', 'tasnim.akter@email.com', '01812345687', 29, 'Female', 'Mymensingh City', 'Mymensingh'),
('Jamal', 'Uddin', 'jamal.uddin@email.com', '01912345688', 35, 'Male', 'Jessore City', 'Jessore'),
('Rupa', 'Chowdhury', 'rupa.chowdhury@email.com', '01612345689', 33, 'Female', 'Narayanganj City', 'Narayanganj'),
('Imran', 'Hossain', 'imran.hossain@email.com', '01712345690', 34, 'Male', 'Gazipur City', 'Gazipur'),
('Mehjabin', 'Sultana', 'mehjabin.sultana@email.com', '01812345691', 32, 'Female', 'Bogra City', 'Bogra'),
('Nasir', 'Ahmed', 'nasir.ahmed@email.com', '01912345692', 37, 'Male', 'Dinajpur City', 'Dinajpur'),
('Sabrina', 'Rahman', 'sabrina.rahman@email.com', '01612345693', 30, 'Female', 'Pabna City', 'Pabna'),
('Faisal', 'Islam', 'faisal.islam@email.com', '01712345694', 36, 'Male', 'Tangail City', 'Tangail'),
('Nabila', 'Haque', 'nabila.haque@email.com', '01812345695', 31, 'Female', 'Kushtia City', 'Kushtia'),
('Rashid', 'Khan', 'rashid.khan@email.com', '01912345696', 35, 'Male', 'Sirajganj City', 'Sirajganj'),
('Zara', 'Karim', 'zara.karim@email.com', '01612345697', 33, 'Female', 'Faridpur City', 'Faridpur');

-- ================================================================
-- ROUTES DATA (15 Bangladesh Routes)
-- ================================================================
INSERT INTO routes (route_name, source_city, destination_city, distance_km, duration_hours, base_fare) VALUES
('Dhaka to Chittagong Express', 'Dhaka', 'Chittagong', 264, 6, 600.00),
('Dhaka to Sylhet Highway', 'Dhaka', 'Sylhet', 242, 5, 550.00),
('Dhaka to Rajshahi Route', 'Dhaka', 'Rajshahi', 256, 6, 580.00),
('Dhaka to Khulna Express', 'Dhaka', 'Khulna', 334, 7, 650.00),
('Dhaka to Rangpur Highway', 'Dhaka', 'Rangpur', 306, 7, 620.00),
('Chittagong to Sylhet Route', 'Chittagong', 'Sylhet', 328, 7, 640.00),
('Dhaka to Barisal Express', 'Dhaka', 'Barisal', 220, 5, 520.00),
('Dhaka to Cox\'s Bazar Route', 'Dhaka', 'Cox\'s Bazar', 400, 9, 800.00),
('Chittagong to Cox\'s Bazar', 'Chittagong', 'Cox\'s Bazar', 152, 3, 350.00),
('Dhaka to Comilla Route', 'Dhaka', 'Comilla', 97, 2, 250.00),
('Dhaka to Mymensingh Highway', 'Dhaka', 'Mymensingh', 120, 3, 300.00),
('Dhaka to Jessore Route', 'Dhaka', 'Jessore', 165, 4, 400.00),
('Sylhet to Chittagong Route', 'Sylhet', 'Chittagong', 328, 7, 640.00),
('Rajshahi to Khulna Route', 'Rajshahi', 'Khulna', 234, 5, 500.00),
('Dhaka to Bogra Highway', 'Dhaka', 'Bogra', 215, 5, 480.00);

-- ================================================================
-- BUSES DATA (15 records)
-- ================================================================
INSERT INTO buses (bus_number, bus_type, operator_name, total_seats, amenities) VALUES
('DHA-1234', 'AC', 'Green Line Paribahan', 40, 'AC, WiFi, Reclining Seats'),
('DHA-5678', 'Non-AC', 'Shyamoli Paribahan', 45, 'Standard Seats, Water'),
('CTG-2345', 'Sleeper', 'Hanif Enterprise', 32, 'AC, Sleeper Berths, Charging Points'),
('DHA-8901', 'AC', 'Ena Transport', 40, 'AC, Entertainment System'),
('SYL-3456', 'Non-AC', 'Shohag Paribahan', 50, 'Standard Seats'),
('DHA-4567', 'AC', 'Greenline Paribahan', 36, 'AC, WiFi, USB Charging'),
('RAJ-6789', 'Non-AC', 'SR Travels', 48, 'Standard Seats, Water'),
('DHA-7890', 'Sleeper', 'Saudia Paribahan', 30, 'AC, Sleeper Berths, Blankets'),
('KHL-1235', 'AC', 'Sohag Paribahan', 40, 'AC, Reclining Seats, WiFi'),
('DHA-2346', 'Non-AC', 'Eagle Paribahan', 52, 'Standard Seats'),
('DHA-3457', 'AC', 'National Travels', 38, 'AC, Entertainment, Charging'),
('CTG-4568', 'Sleeper', 'TR Travels', 28, 'AC, Full Sleeper, Premium'),
('DHA-5679', 'Non-AC', 'Desh Travels', 48, 'Standard Seats, Water'),
('RNG-6780', 'AC', 'Ena Paribahan', 36, 'AC, WiFi, Reclining'),
('DHA-7891', 'AC', 'Silk Line', 40, 'AC, Entertainment, USB');

-- ================================================================
-- SCHEDULES DATA (30+ records)
-- ================================================================
INSERT INTO schedules (route_id, bus_id, departure_date, departure_time, arrival_time, fare_amount, available_seats, status) VALUES
-- Dhaka to Chittagong
(1, 1, '2025-10-26', '06:00:00', '12:00:00', 650.00, 35, 'Active'),
(1, 3, '2025-10-26', '08:30:00', '14:30:00', 750.00, 28, 'Active'),
(1, 5, '2025-10-27', '07:00:00', '13:00:00', 600.00, 42, 'Active'),
(1, 11, '2025-10-27', '09:00:00', '15:00:00', 680.00, 34, 'Active'),

-- Dhaka to Sylhet
(2, 4, '2025-10-26', '06:30:00', '11:30:00', 600.00, 36, 'Active'),
(2, 6, '2025-10-26', '08:00:00', '13:00:00', 620.00, 32, 'Active'),
(2, 14, '2025-10-27', '07:30:00', '12:30:00', 580.00, 38, 'Active'),

-- Dhaka to Rajshahi
(3, 7, '2025-10-26', '06:00:00', '12:00:00', 600.00, 40, 'Active'),
(3, 11, '2025-10-26', '08:30:00', '14:30:00', 650.00, 35, 'Active'),
(3, 7, '2025-10-27', '07:00:00', '13:00:00', 580.00, 44, 'Active'),

-- Dhaka to Khulna
(4, 9, '2025-10-26', '05:30:00', '12:30:00', 700.00, 38, 'Active'),
(4, 15, '2025-10-26', '08:00:00', '15:00:00', 720.00, 36, 'Active'),
(4, 9, '2025-10-27', '06:00:00', '13:00:00', 680.00, 40, 'Active'),

-- Dhaka to Rangpur
(5, 2, '2025-10-26', '06:00:00', '13:00:00', 640.00, 40, 'Active'),
(5, 14, '2025-10-26', '07:30:00', '14:30:00', 680.00, 34, 'Active'),

-- Chittagong to Sylhet
(6, 3, '2025-10-26', '07:00:00', '14:00:00', 680.00, 30, 'Active'),
(6, 12, '2025-10-27', '06:30:00', '13:30:00', 720.00, 26, 'Active'),

-- Dhaka to Barisal
(7, 2, '2025-10-26', '07:00:00', '12:00:00', 550.00, 38, 'Active'),
(7, 13, '2025-10-26', '08:30:00', '13:30:00', 560.00, 42, 'Active'),
(7, 2, '2025-10-27', '06:30:00', '11:30:00', 540.00, 45, 'Active'),

-- Dhaka to Cox's Bazar
(8, 8, '2025-10-26', '05:00:00', '14:00:00', 850.00, 28, 'Active'),
(8, 12, '2025-10-26', '06:30:00', '15:30:00', 900.00, 24, 'Active'),
(8, 8, '2025-10-27', '05:30:00', '14:30:00', 820.00, 30, 'Active'),

-- Chittagong to Cox's Bazar
(9, 1, '2025-10-26', '08:00:00', '11:00:00', 380.00, 36, 'Active'),
(9, 4, '2025-10-27', '07:30:00', '10:30:00', 370.00, 38, 'Active'),

-- Dhaka to Comilla
(10, 5, '2025-10-26', '07:00:00', '09:00:00', 280.00, 44, 'Active'),
(10, 10, '2025-10-26', '09:30:00', '11:30:00', 270.00, 48, 'Active'),
(10, 13, '2025-10-27', '06:30:00', '08:30:00', 260.00, 46, 'Active'),

-- Dhaka to Mymensingh
(11, 6, '2025-10-26', '06:00:00', '09:00:00', 330.00, 32, 'Active'),
(11, 11, '2025-10-26', '08:00:00', '11:00:00', 350.00, 34, 'Active'),

-- Dhaka to Jessore
(12, 7, '2025-10-26', '07:00:00', '11:00:00', 430.00, 44, 'Active'),
(12, 13, '2025-10-27', '06:30:00', '10:30:00', 420.00, 46, 'Active');

-- ================================================================
-- BOOKINGS DATA (50 records)
-- ================================================================
INSERT INTO bookings (passenger_id, schedule_id, booking_date, seat_numbers, num_seats, total_amount, booking_status, payment_status) VALUES
(1, 1, '2025-10-20 10:30:00', 'A1,A2', 2, 1300.00, 'Confirmed', 'Paid'),
(2, 1, '2025-10-20 11:15:00', 'B1', 1, 650.00, 'Confirmed', 'Paid'),
(3, 2, '2025-10-20 14:20:00', 'A1,A2,A3', 3, 2250.00, 'Confirmed', 'Paid'),
(4, 3, '2025-10-21 09:00:00', 'C1,C2', 2, 1200.00, 'Confirmed', 'Paid'),
(5, 4, '2025-10-21 10:45:00', 'A4', 1, 680.00, 'Confirmed', 'Paid'),
(6, 5, '2025-10-21 11:30:00', 'B2,B3', 2, 1200.00, 'Confirmed', 'Paid'),
(7, 6, '2025-10-21 13:00:00', 'A1', 1, 620.00, 'Confirmed', 'Paid'),
(8, 7, '2025-10-21 14:30:00', 'D1,D2', 2, 1160.00, 'Confirmed', 'Paid'),
(9, 8, '2025-10-22 08:00:00', 'A5', 1, 600.00, 'Confirmed', 'Paid'),
(10, 9, '2025-10-22 09:15:00', 'B4,B5', 2, 1300.00, 'Confirmed', 'Paid'),
(11, 10, '2025-10-22 10:30:00', 'C3', 1, 650.00, 'Confirmed', 'Paid'),
(12, 11, '2025-10-22 11:45:00', 'A2,A3', 2, 1400.00, 'Confirmed', 'Paid'),
(13, 12, '2025-10-22 13:00:00', 'B1', 1, 720.00, 'Confirmed', 'Paid'),
(14, 13, '2025-10-22 14:15:00', 'D3,D4', 2, 1280.00, 'Confirmed', 'Paid'),
(15, 14, '2025-10-23 08:30:00', 'A6', 1, 640.00, 'Confirmed', 'Paid'),
(16, 15, '2025-10-23 09:45:00', 'C4,C5', 2, 1360.00, 'Confirmed', 'Paid'),
(17, 16, '2025-10-23 10:00:00', 'B2', 1, 680.00, 'Confirmed', 'Paid'),
(18, 17, '2025-10-23 11:15:00', 'A4,A5', 2, 1100.00, 'Confirmed', 'Paid'),
(19, 18, '2025-10-23 12:30:00', 'D5', 1, 560.00, 'Confirmed', 'Paid'),
(20, 19, '2025-10-23 13:45:00', 'B3,B4', 2, 1120.00, 'Confirmed', 'Paid'),
(1, 20, '2025-10-24 08:00:00', 'A1,A2', 2, 1700.00, 'Confirmed', 'Paid'),
(2, 21, '2025-10-24 09:15:00', 'C1', 1, 900.00, 'Confirmed', 'Paid'),
(3, 22, '2025-10-24 10:30:00', 'B5,B6', 2, 1640.00, 'Confirmed', 'Paid'),
(4, 23, '2025-10-24 11:45:00', 'A3', 1, 380.00, 'Confirmed', 'Paid'),
(5, 24, '2025-10-24 13:00:00', 'D1,D2', 2, 740.00, 'Cancelled', 'Refunded'),
(6, 25, '2025-10-24 14:15:00', 'A4,A5,A6', 3, 990.00, 'Confirmed', 'Paid'),
(7, 26, '2025-10-24 15:30:00', 'B1', 1, 280.00, 'Confirmed', 'Paid'),
(8, 27, '2025-10-24 16:45:00', 'C2,C3', 2, 540.00, 'Confirmed', 'Paid'),
(9, 28, '2025-10-25 08:00:00', 'A7', 1, 330.00, 'Confirmed', 'Paid'),
(10, 29, '2025-10-25 09:15:00', 'B7,B8', 2, 700.00, 'Confirmed', 'Paid'),
(11, 30, '2025-10-25 10:30:00', 'D3', 1, 430.00, 'Confirmed', 'Paid'),
(12, 1, '2025-10-25 11:00:00', 'C1', 1, 650.00, 'Confirmed', 'Paid'),
(13, 2, '2025-10-25 12:15:00', 'D1', 1, 750.00, 'Confirmed', 'Paid'),
(14, 3, '2025-10-25 13:30:00', 'A8', 1, 600.00, 'Confirmed', 'Paid'),
(15, 4, '2025-10-25 14:45:00', 'B9', 1, 680.00, 'Cancelled', 'Refunded'),
(16, 5, '2025-10-25 15:00:00', 'C4', 1, 600.00, 'Confirmed', 'Paid'),
(17, 6, '2025-10-25 16:15:00', 'A9', 1, 620.00, 'Confirmed', 'Paid'),
(18, 7, '2025-10-25 17:30:00', 'D4', 1, 580.00, 'Confirmed', 'Paid'),
(19, 8, '2025-10-25 18:00:00', 'B10', 1, 600.00, 'Confirmed', 'Paid'),
(20, 9, '2025-10-25 18:30:00', 'C5', 1, 650.00, 'Confirmed', 'Paid'),
(1, 10, '2025-10-25 19:00:00', 'A10,A11', 2, 1400.00, 'Confirmed', 'Paid'),
(2, 11, '2025-10-25 19:15:00', 'B11', 1, 700.00, 'Pending', 'Pending'),
(3, 12, '2025-10-25 19:30:00', 'D5,D6', 2, 1360.00, 'Confirmed', 'Paid'),
(4, 13, '2025-10-25 19:45:00', 'C6', 1, 640.00, 'Pending', 'Pending'),
(5, 14, '2025-10-25 20:00:00', 'A12', 1, 680.00, 'Confirmed', 'Paid'),
(6, 15, '2025-10-25 20:15:00', 'B12,B13', 2, 1360.00, 'Confirmed', 'Paid'),
(7, 16, '2025-10-25 20:30:00', 'D7', 1, 680.00, 'Confirmed', 'Paid'),
(8, 17, '2025-10-25 20:45:00', 'C7', 1, 550.00, 'Confirmed', 'Paid'),
(9, 18, '2025-10-25 21:00:00', 'A13', 1, 560.00, 'Confirmed', 'Paid'),
(10, 19, '2025-10-25 21:15:00', 'B14', 1, 550.00, 'Confirmed', 'Paid');

-- ================================================================
-- PAYMENTS DATA
-- ================================================================
INSERT INTO payments (booking_id, payment_date, payment_method, payment_amount, transaction_id, payment_status) VALUES
(1, '2025-10-20 10:35:00', 'bKash', 1300.00, 'TXN1020103000001', 'Success'),
(2, '2025-10-20 11:20:00', 'Nagad', 650.00, 'TXN1020112000002', 'Success'),
(3, '2025-10-20 14:25:00', 'Credit Card', 2250.00, 'TXN1020142500003', 'Success'),
(4, '2025-10-21 09:05:00', 'bKash', 1200.00, 'TXN1021090500004', 'Success'),
(5, '2025-10-21 10:50:00', 'Rocket', 680.00, 'TXN1021105000005', 'Success'),
(6, '2025-10-21 11:35:00', 'bKash', 1200.00, 'TXN1021113500006', 'Success'),
(7, '2025-10-21 13:05:00', 'Nagad', 620.00, 'TXN1021130500007', 'Success'),
(8, '2025-10-21 14:35:00', 'bKash', 1160.00, 'TXN1021143500008', 'Success'),
(9, '2025-10-22 08:05:00', 'Credit Card', 600.00, 'TXN1022080500009', 'Success'),
(10, '2025-10-22 09:20:00', 'bKash', 1300.00, 'TXN1022092000010', 'Success'),
(11, '2025-10-22 10:35:00', 'Nagad', 650.00, 'TXN1022103500011', 'Success'),
(12, '2025-10-22 11:50:00', 'Rocket', 1400.00, 'TXN1022115000012', 'Success'),
(13, '2025-10-22 13:05:00', 'bKash', 720.00, 'TXN1022130500013', 'Success'),
(14, '2025-10-22 14:20:00', 'bKash', 1280.00, 'TXN1022142000014', 'Success'),
(15, '2025-10-23 08:35:00', 'Credit Card', 640.00, 'TXN1023083500015', 'Success'),
(16, '2025-10-23 09:50:00', 'Nagad', 1360.00, 'TXN1023095000016', 'Success'),
(17, '2025-10-23 10:05:00', 'bKash', 680.00, 'TXN1023100500017', 'Success'),
(18, '2025-10-23 11:20:00', 'Rocket', 1100.00, 'TXN1023112000018', 'Success'),
(19, '2025-10-23 12:35:00', 'bKash', 560.00, 'TXN1023123500019', 'Success'),
(20, '2025-10-23 13:50:00', 'Nagad', 1120.00, 'TXN1023135000020', 'Success'),
(21, '2025-10-24 08:05:00', 'bKash', 1700.00, 'TXN1024080500021', 'Success'),
(22, '2025-10-24 09:20:00', 'Credit Card', 900.00, 'TXN1024092000022', 'Success'),
(23, '2025-10-24 10:35:00', 'bKash', 1640.00, 'TXN1024103500023', 'Success'),
(24, '2025-10-24 11:50:00', 'Nagad', 380.00, 'TXN1024115000024', 'Success'),
(25, '2025-10-24 13:05:00', 'bKash', 740.00, 'TXN1024130500025', 'Refunded'),
(26, '2025-10-24 14:20:00', 'Rocket', 990.00, 'TXN1024142000026', 'Success'),
(27, '2025-10-24 15:35:00', 'bKash', 280.00, 'TXN1024153500027', 'Success'),
(28, '2025-10-24 16:50:00', 'Nagad', 540.00, 'TXN1024165000028', 'Success'),
(29, '2025-10-25 08:05:00', 'bKash', 330.00, 'TXN1025080500029', 'Success'),
(30, '2025-10-25 09:20:00', 'Credit Card', 700.00, 'TXN1025092000030', 'Success'),
(31, '2025-10-25 10:35:00', 'bKash', 430.00, 'TXN1025103500031', 'Success'),
(32, '2025-10-25 11:05:00', 'Nagad', 650.00, 'TXN1025110500032', 'Success'),
(33, '2025-10-25 12:20:00', 'bKash', 750.00, 'TXN1025122000033', 'Success'),
(34, '2025-10-25 13:35:00', 'Rocket', 600.00, 'TXN1025133500034', 'Success'),
(35, '2025-10-25 14:50:00', 'bKash', 680.00, 'TXN1025145000035', 'Refunded'),
(36, '2025-10-25 15:05:00', 'Nagad', 600.00, 'TXN1025150500036', 'Success'),
(37, '2025-10-25 16:20:00', 'bKash', 620.00, 'TXN1025162000037', 'Success'),
(38, '2025-10-25 17:35:00', 'Credit Card', 580.00, 'TXN1025173500038', 'Success'),
(39, '2025-10-25 18:05:00', 'bKash', 600.00, 'TXN1025180500039', 'Success'),
(40, '2025-10-25 18:35:00', 'Nagad', 650.00, 'TXN1025183500040', 'Success'),
(41, '2025-10-25 19:05:00', 'bKash', 1400.00, 'TXN1025190500041', 'Success'),
(42, '2025-10-25 19:20:00', 'Rocket', 700.00, 'TXN1025192000042', 'Pending'),
(43, '2025-10-25 19:35:00', 'bKash', 1360.00, 'TXN1025193500043', 'Success'),
(44, '2025-10-25 19:50:00', 'Nagad', 640.00, 'TXN1025195000044', 'Pending'),
(45, '2025-10-25 20:05:00', 'bKash', 680.00, 'TXN1025200500045', 'Success'),
(46, '2025-10-25 20:20:00', 'Credit Card', 1360.00, 'TXN1025202000046', 'Success'),
(47, '2025-10-25 20:35:00', 'bKash', 680.00, 'TXN1025203500047', 'Success'),
(48, '2025-10-25 20:50:00', 'Nagad', 550.00, 'TXN1025205000048', 'Success'),
(49, '2025-10-25 21:05:00', 'bKash', 560.00, 'TXN1025210500049', 'Success'),
(50, '2025-10-25 21:20:00', 'Rocket', 550.00, 'TXN1025212000050', 'Success');

-- Update seat availability for all schedules
UPDATE schedules s
SET available_seats = s.available_seats - COALESCE((
    SELECT SUM(b.num_seats)
    FROM bookings b
    WHERE b.schedule_id = s.schedule_id
    AND b.booking_status = 'Confirmed'
), 0);

SELECT 'Sample data inserted successfully!' as message;
SELECT COUNT(*) as 'Total Passengers: ' FROM passengers;
SELECT COUNT(*) as 'Total Routes: ' FROM routes;
SELECT COUNT(*) as 'Total Buses: ' FROM buses;
SELECT COUNT(*) as 'Total Schedules: ' FROM schedules;
SELECT COUNT(*) as 'Total Bookings: ' FROM bookings;
SELECT COUNT(*) as 'Total Payments: ' FROM payments;

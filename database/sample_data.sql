-- ============================================
-- Bus Ticket Booking System - Sample Data
-- ============================================
-- Description: Comprehensive sample data for testing
-- ============================================

USE bus_booking_system;

-- ============================================
-- INSERT SAMPLE DATA
-- ============================================

-- 1. Insert Passengers
INSERT INTO passengers (first_name, last_name, email, phone, age, gender, address, city) VALUES
('Rahul', 'Sharma', 'rahul.sharma@email.com', '9876543210', 28, 'Male', '123 MG Road', 'Mumbai'),
('Priya', 'Singh', 'priya.singh@email.com', '9876543211', 25, 'Female', '456 Park Street', 'Delhi'),
('Amit', 'Kumar', 'amit.kumar@email.com', '9876543212', 32, 'Male', '789 Brigade Road', 'Bangalore'),
('Sneha', 'Patel', 'sneha.patel@email.com', '9876543213', 27, 'Female', '321 Residency Road', 'Pune'),
('Vikram', 'Reddy', 'vikram.reddy@email.com', '9876543214', 35, 'Male', '654 Anna Salai', 'Chennai'),
('Anjali', 'Desai', 'anjali.desai@email.com', '9876543215', 29, 'Female', '987 SG Highway', 'Ahmedabad'),
('Rajesh', 'Gupta', 'rajesh.gupta@email.com', '9876543216', 41, 'Male', '147 Hazratganj', 'Lucknow'),
('Kavita', 'Nair', 'kavita.nair@email.com', '9876543217', 23, 'Female', '258 MG Road', 'Kochi'),
('Suresh', 'Yadav', 'suresh.yadav@email.com', '9876543218', 38, 'Male', '369 Station Road', 'Jaipur'),
('Meera', 'Iyer', 'meera.iyer@email.com', '9876543219', 31, 'Female', '741 Indiranagar', 'Bangalore'),
('Arjun', 'Mehta', 'arjun.mehta@email.com', '9876543220', 26, 'Male', '852 Linking Road', 'Mumbai'),
('Deepa', 'Krishnan', 'deepa.krishnan@email.com', '9876543221', 33, 'Female', '963 Beach Road', 'Chennai'),
('Sanjay', 'Pandey', 'sanjay.pandey@email.com', '9876543222', 44, 'Male', '159 Civil Lines', 'Kanpur'),
('Pooja', 'Joshi', 'pooja.joshi@email.com', '9876543223', 24, 'Female', '357 FC Road', 'Pune'),
('Manoj', 'Shah', 'manoj.shah@email.com', '9876543224', 37, 'Male', '486 CG Road', 'Ahmedabad'),
('Rina', 'Banerjee', 'rina.banerjee@email.com', '9876543225', 30, 'Female', '753 Park Street', 'Kolkata'),
('Kiran', 'Verma', 'kiran.verma@email.com', '9876543226', 28, 'Male', '951 Connaught Place', 'Delhi'),
('Swati', 'Chopra', 'swati.chopra@email.com', '9876543227', 26, 'Female', '147 Model Town', 'Chandigarh'),
('Arun', 'Pillai', 'arun.pillai@email.com', '9876543228', 39, 'Male', '258 Marine Drive', 'Kochi'),
('Nisha', 'Agarwal', 'nisha.agarwal@email.com', '9876543229', 27, 'Female', '369 MI Road', 'Jaipur');

-- 2. Insert Routes
INSERT INTO routes (route_name, source_city, destination_city, distance_km, duration_hours, base_fare) VALUES
('Mumbai-Pune Express', 'Mumbai', 'Pune', 150.00, 3.00, 450.00),
('Delhi-Jaipur Highway', 'Delhi', 'Jaipur', 280.00, 5.00, 650.00),
('Bangalore-Chennai Connector', 'Bangalore', 'Chennai', 350.00, 6.00, 800.00),
('Mumbai-Goa Coastal', 'Mumbai', 'Goa', 580.00, 10.00, 1200.00),
('Delhi-Agra Express', 'Delhi', 'Agra', 230.00, 4.00, 500.00),
('Pune-Bangalore Route', 'Pune', 'Bangalore', 850.00, 14.00, 1500.00),
('Chennai-Bangalore Express', 'Chennai', 'Bangalore', 350.00, 6.00, 750.00),
('Kolkata-Bhubaneswar Route', 'Kolkata', 'Bhubaneswar', 450.00, 7.00, 900.00),
('Hyderabad-Bangalore Link', 'Hyderabad', 'Bangalore', 570.00, 9.00, 1000.00),
('Ahmedabad-Mumbai Route', 'Ahmedabad', 'Mumbai', 530.00, 8.00, 950.00),
('Jaipur-Delhi Return', 'Jaipur', 'Delhi', 280.00, 5.00, 650.00),
('Pune-Mumbai Return', 'Pune', 'Mumbai', 150.00, 3.00, 450.00),
('Chennai-Hyderabad Route', 'Chennai', 'Hyderabad', 630.00, 10.00, 1100.00),
('Kochi-Bangalore Express', 'Kochi', 'Bangalore', 560.00, 9.00, 950.00),
('Delhi-Chandigarh Highway', 'Delhi', 'Chandigarh', 250.00, 4.50, 550.00);

-- 3. Insert Buses
INSERT INTO buses (bus_number, bus_type, total_seats, operator_name, registration_number, amenities) VALUES
('MH02AB1234', 'AC', 40, 'Royal Travels', 'MH02AB1234', 'WiFi, Charging Points, Water Bottle'),
('DL01CD5678', 'Sleeper', 35, 'Comfort Express', 'DL01CD5678', 'Blankets, Reading Light, AC'),
('KA03EF9012', 'Semi-Sleeper', 45, 'Star Lines', 'KA03EF9012', 'Snacks, Music System'),
('MH12GH3456', 'AC', 40, 'Luxury Travels', 'MH12GH3456', 'WiFi, Entertainment, Meals'),
('DL05IJ7890', 'Non-AC', 50, 'Budget Bus', 'DL05IJ7890', 'Basic Seating'),
('KA05KL2345', 'AC', 42, 'Premium Roadways', 'KA05KL2345', 'WiFi, USB Charging, Snacks'),
('TN09MN6789', 'Sleeper', 36, 'Night Riders', 'TN09MN6789', 'Pillows, Blankets, AC'),
('GJ01OP1234', 'Semi-Sleeper', 44, 'Gujarat Express', 'GJ01OP1234', 'Water, First Aid'),
('WB06QR5678', 'AC', 40, 'Bengal Transport', 'WB06QR5678', 'WiFi, Charging, AC'),
('RJ14ST9012', 'Non-AC', 48, 'Rajasthan Roadways', 'RJ14ST9012', 'Basic Amenities'),
('MH04UV3456', 'Sleeper', 38, 'Dream Travels', 'MH04UV3456', 'Full Sleeper, AC, Entertainment'),
('KA09WX7890', 'AC', 40, 'Airavat Deluxe', 'KA09WX7890', 'Luxury Seating, WiFi, Meals'),
('TN03YZ2345', 'Semi-Sleeper', 45, 'South Express', 'TN03YZ2345', 'Reclining Seats, AC'),
('DL08AB6789', 'AC', 42, 'Capital Travels', 'DL08AB6789', 'WiFi, Charging Points, Snacks'),
('MH14CD1234', 'Sleeper', 35, 'Night Express', 'MH14CD1234', 'Full AC Sleeper, Entertainment');

-- 4. Insert Schedules (Multiple dates and times)
-- Adding schedules for next 7 days
INSERT INTO schedules (route_id, bus_id, departure_time, arrival_time, departure_date, available_seats, fare_amount, status) VALUES
-- Route 1: Mumbai-Pune
(1, 1, '06:00:00', '09:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 40, 500.00, 'Active'),
(1, 1, '14:00:00', '17:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 40, 550.00, 'Active'),
(1, 4, '22:00:00', '01:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 40, 600.00, 'Active'),
(1, 1, '06:00:00', '09:00:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 40, 500.00, 'Active'),
(1, 4, '14:00:00', '17:00:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 40, 550.00, 'Active'),

-- Route 2: Delhi-Jaipur
(2, 2, '07:00:00', '12:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 35, 700.00, 'Active'),
(2, 14, '15:00:00', '20:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 42, 750.00, 'Active'),
(2, 2, '07:00:00', '12:00:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 35, 700.00, 'Active'),
(2, 14, '23:00:00', '04:00:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 42, 800.00, 'Active'),

-- Route 3: Bangalore-Chennai
(3, 3, '08:00:00', '14:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 45, 850.00, 'Active'),
(3, 12, '20:00:00', '02:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 40, 900.00, 'Active'),
(3, 3, '08:00:00', '14:00:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 45, 850.00, 'Active'),
(3, 12, '20:00:00', '02:00:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 40, 900.00, 'Active'),

-- Route 4: Mumbai-Goa
(4, 11, '18:00:00', '04:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 38, 1300.00, 'Active'),
(4, 11, '18:00:00', '04:00:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 38, 1300.00, 'Active'),
(4, 11, '18:00:00', '04:00:00', DATE_ADD(CURDATE(), INTERVAL 2 DAY), 38, 1300.00, 'Active'),

-- Route 5: Delhi-Agra
(5, 5, '05:00:00', '09:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 50, 550.00, 'Active'),
(5, 14, '10:00:00', '14:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 42, 600.00, 'Active'),
(5, 5, '16:00:00', '20:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 50, 550.00, 'Active'),
(5, 5, '05:00:00', '09:00:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 50, 550.00, 'Active'),

-- Route 6: Pune-Bangalore
(6, 7, '17:00:00', '07:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 36, 1600.00, 'Active'),
(6, 7, '17:00:00', '07:00:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 36, 1600.00, 'Active'),

-- Route 7: Chennai-Bangalore
(7, 13, '09:00:00', '15:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 45, 800.00, 'Active'),
(7, 13, '21:00:00', '03:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 45, 850.00, 'Active'),
(7, 13, '09:00:00', '15:00:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 45, 800.00, 'Active'),

-- Route 8: Kolkata-Bhubaneswar
(8, 9, '19:00:00', '02:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 40, 950.00, 'Active'),
(8, 9, '19:00:00', '02:00:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 40, 950.00, 'Active'),

-- Route 9: Hyderabad-Bangalore
(9, 6, '20:00:00', '05:00:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 42, 1050.00, 'Active'),
(9, 6, '20:00:00', '05:00:00', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 42, 1050.00, 'Active'),

-- Route 10: Ahmedabad-Mumbai
(10, 8, '06:30:00', '14:30:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 44, 1000.00, 'Active'),
(10, 8, '18:30:00', '02:30:00', DATE_ADD(CURDATE(), INTERVAL 0 DAY), 44, 1050.00, 'Active');

-- 5. Insert Bookings (Sample bookings with various statuses)
INSERT INTO bookings (booking_id, passenger_id, schedule_id, seat_numbers, num_seats, total_amount, booking_status, payment_status, booking_date) VALUES
('BK1729814400001', 1, 1, '1,2', 2, 1180.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 5 DAY)),
('BK1729814400002', 2, 2, '5,6,7', 3, 1947.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 5 DAY)),
('BK1729814400003', 3, 10, '10', 1, 1062.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 4 DAY)),
('BK1729814400004', 4, 3, '3,4', 2, 1416.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 4 DAY)),
('BK1729814400005', 5, 23, '12,13', 2, 1888.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 3 DAY)),
('BK1729814400006', 6, 6, '8', 1, 876.00, 'Cancelled', 'Refunded', DATE_SUB(NOW(), INTERVAL 3 DAY)),
('BK1729814400007', 7, 17, '15,16,17', 3, 1947.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 3 DAY)),
('BK1729814400008', 8, 14, '20', 1, 1584.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 2 DAY)),
('BK1729814400009', 9, 7, '9,10', 2, 1652.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 2 DAY)),
('BK1729814400010', 10, 1, '25,26', 2, 1180.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 2 DAY)),
('BK1729814400011', 11, 4, '11,12', 2, 1180.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 1 DAY)),
('BK1729814400012', 12, 11, '14,15', 2, 2006.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 1 DAY)),
('BK1729814400013', 13, 5, '18,19', 2, 1298.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 1 DAY)),
('BK1729814400014', 14, 24, '22', 1, 1003.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 1 DAY)),
('BK1729814400015', 15, 28, '30', 1, 1121.00, 'Cancelled', 'Refunded', DATE_SUB(NOW(), INTERVAL 1 DAY)),
('BK1729814400016', 16, 26, '5,6', 2, 2242.00, 'Confirmed', 'Paid', NOW()),
('BK1729814400017', 17, 18, '7,8', 2, 1298.00, 'Confirmed', 'Paid', NOW()),
('BK1729814400018', 18, 29, '9', 1, 1121.00, 'Confirmed', 'Paid', NOW()),
('BK1729814400019', 19, 12, '10,11,12', 3, 3009.00, 'Confirmed', 'Paid', NOW()),
('BK1729814400020', 20, 8, '13,14', 2, 1652.00, 'Pending', 'Pending', NOW()),
-- Additional bookings for better statistics
('BK1729814400021', 1, 10, '15', 1, 1062.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 10 DAY)),
('BK1729814400022', 2, 1, '16,17', 2, 1180.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 9 DAY)),
('BK1729814400023', 3, 3, '18', 1, 708.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 8 DAY)),
('BK1729814400024', 4, 6, '19,20', 2, 1652.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 7 DAY)),
('BK1729814400025', 5, 11, '21', 1, 1003.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 6 DAY)),
('BK1729814400026', 1, 14, '24,25', 2, 3068.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 5 DAY)),
('BK1729814400027', 2, 17, '26', 1, 649.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 4 DAY)),
('BK1729814400028', 3, 23, '27,28', 2, 1888.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 3 DAY)),
('BK1729814400029', 6, 10, '29', 1, 1062.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 2 DAY)),
('BK1729814400030', 7, 1, '30,31', 2, 1180.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 1 DAY)),
('BK1729814400031', 8, 2, '32,33', 2, 1298.00, 'Confirmed', 'Paid', NOW()),
('BK1729814400032', 9, 7, '34', 1, 826.00, 'Confirmed', 'Paid', NOW()),
('BK1729814400033', 10, 11, '35,36', 2, 2006.00, 'Confirmed', 'Paid', NOW()),
('BK1729814400034', 11, 14, '37', 1, 1534.00, 'Pending', 'Pending', NOW()),
('BK1729814400035', 12, 23, '38,39', 2, 1888.00, 'Confirmed', 'Paid', NOW()),
('BK1729814400036', 13, 1, '40', 1, 590.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 15 DAY)),
('BK1729814400037', 14, 6, '1,2,3', 3, 2478.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 14 DAY)),
('BK1729814400038', 15, 10, '4,5', 2, 2124.00, 'Cancelled', 'Refunded', DATE_SUB(NOW(), INTERVAL 13 DAY)),
('BK1729814400039', 16, 11, '6', 1, 1003.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 12 DAY)),
('BK1729814400040', 17, 17, '7,8,9', 3, 1947.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 11 DAY)),
('BK1729814400041', 18, 23, '10,11', 2, 1888.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 10 DAY)),
('BK1729814400042', 19, 1, '12,13', 2, 1180.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 9 DAY)),
('BK1729814400043', 20, 3, '14', 1, 708.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 8 DAY)),
('BK1729814400044', 1, 6, '15,16', 2, 1652.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 7 DAY)),
('BK1729814400045', 2, 10, '17', 1, 1062.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 6 DAY)),
('BK1729814400046', 3, 14, '18,19,20', 3, 4602.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 5 DAY)),
('BK1729814400047', 4, 1, '21', 1, 590.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 4 DAY)),
('BK1729814400048', 5, 2, '22,23', 2, 1298.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 3 DAY)),
('BK1729814400049', 6, 7, '24', 1, 826.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 2 DAY)),
('BK1729814400050', 7, 11, '25,26,27', 3, 3009.00, 'Confirmed', 'Paid', DATE_SUB(NOW(), INTERVAL 1 DAY));

-- 6. Insert Payments
INSERT INTO payments (booking_id, payment_method, payment_amount, transaction_id, payment_status, payment_date) VALUES
('BK1729814400001', 'UPI', 1180.00, 'TXN1001', 'Success', DATE_SUB(NOW(), INTERVAL 5 DAY)),
('BK1729814400002', 'Credit Card', 1947.00, 'TXN1002', 'Success', DATE_SUB(NOW(), INTERVAL 5 DAY)),
('BK1729814400003', 'Debit Card', 1062.00, 'TXN1003', 'Success', DATE_SUB(NOW(), INTERVAL 4 DAY)),
('BK1729814400004', 'Net Banking', 1416.00, 'TXN1004', 'Success', DATE_SUB(NOW(), INTERVAL 4 DAY)),
('BK1729814400005', 'UPI', 1888.00, 'TXN1005', 'Success', DATE_SUB(NOW(), INTERVAL 3 DAY)),
('BK1729814400006', 'Credit Card', 876.00, 'TXN1006', 'Success', DATE_SUB(NOW(), INTERVAL 3 DAY)),
('BK1729814400007', 'UPI', 1947.00, 'TXN1007', 'Success', DATE_SUB(NOW(), INTERVAL 3 DAY)),
('BK1729814400008', 'Debit Card', 1584.00, 'TXN1008', 'Success', DATE_SUB(NOW(), INTERVAL 2 DAY)),
('BK1729814400009', 'Net Banking', 1652.00, 'TXN1009', 'Success', DATE_SUB(NOW(), INTERVAL 2 DAY)),
('BK1729814400010', 'UPI', 1180.00, 'TXN1010', 'Success', DATE_SUB(NOW(), INTERVAL 2 DAY)),
('BK1729814400011', 'Credit Card', 1180.00, 'TXN1011', 'Success', DATE_SUB(NOW(), INTERVAL 1 DAY)),
('BK1729814400012', 'UPI', 2006.00, 'TXN1012', 'Success', DATE_SUB(NOW(), INTERVAL 1 DAY)),
('BK1729814400013', 'Debit Card', 1298.00, 'TXN1013', 'Success', DATE_SUB(NOW(), INTERVAL 1 DAY)),
('BK1729814400014', 'Net Banking', 1003.00, 'TXN1014', 'Success', DATE_SUB(NOW(), INTERVAL 1 DAY)),
('BK1729814400015', 'UPI', 1121.00, 'TXN1015', 'Success', DATE_SUB(NOW(), INTERVAL 1 DAY)),
('BK1729814400016', 'Credit Card', 2242.00, 'TXN1016', 'Success', NOW()),
('BK1729814400017', 'UPI', 1298.00, 'TXN1017', 'Success', NOW()),
('BK1729814400018', 'Debit Card', 1121.00, 'TXN1018', 'Success', NOW()),
('BK1729814400019', 'Net Banking', 3009.00, 'TXN1019', 'Success', NOW()),
('BK1729814400020', 'UPI', 1652.00, 'TXN1020', 'Pending', NOW()),
('BK1729814400021', 'UPI', 1062.00, 'TXN1021', 'Success', DATE_SUB(NOW(), INTERVAL 10 DAY)),
('BK1729814400022', 'Credit Card', 1180.00, 'TXN1022', 'Success', DATE_SUB(NOW(), INTERVAL 9 DAY)),
('BK1729814400023', 'Debit Card', 708.00, 'TXN1023', 'Success', DATE_SUB(NOW(), INTERVAL 8 DAY)),
('BK1729814400024', 'Net Banking', 1652.00, 'TXN1024', 'Success', DATE_SUB(NOW(), INTERVAL 7 DAY)),
('BK1729814400025', 'UPI', 1003.00, 'TXN1025', 'Success', DATE_SUB(NOW(), INTERVAL 6 DAY)),
('BK1729814400026', 'Credit Card', 3068.00, 'TXN1026', 'Success', DATE_SUB(NOW(), INTERVAL 5 DAY)),
('BK1729814400027', 'UPI', 649.00, 'TXN1027', 'Success', DATE_SUB(NOW(), INTERVAL 4 DAY)),
('BK1729814400028', 'Debit Card', 1888.00, 'TXN1028', 'Success', DATE_SUB(NOW(), INTERVAL 3 DAY)),
('BK1729814400029', 'Net Banking', 1062.00, 'TXN1029', 'Success', DATE_SUB(NOW(), INTERVAL 2 DAY)),
('BK1729814400030', 'UPI', 1180.00, 'TXN1030', 'Success', DATE_SUB(NOW(), INTERVAL 1 DAY)),
('BK1729814400031', 'Credit Card', 1298.00, 'TXN1031', 'Success', NOW()),
('BK1729814400032', 'UPI', 826.00, 'TXN1032', 'Success', NOW()),
('BK1729814400033', 'Debit Card', 2006.00, 'TXN1033', 'Success', NOW()),
('BK1729814400034', 'Net Banking', 1534.00, 'TXN1034', 'Pending', NOW()),
('BK1729814400035', 'UPI', 1888.00, 'TXN1035', 'Success', NOW()),
('BK1729814400036', 'Credit Card', 590.00, 'TXN1036', 'Success', DATE_SUB(NOW(), INTERVAL 15 DAY)),
('BK1729814400037', 'UPI', 2478.00, 'TXN1037', 'Success', DATE_SUB(NOW(), INTERVAL 14 DAY)),
('BK1729814400038', 'Debit Card', 2124.00, 'TXN1038', 'Success', DATE_SUB(NOW(), INTERVAL 13 DAY)),
('BK1729814400039', 'Net Banking', 1003.00, 'TXN1039', 'Success', DATE_SUB(NOW(), INTERVAL 12 DAY)),
('BK1729814400040', 'UPI', 1947.00, 'TXN1040', 'Success', DATE_SUB(NOW(), INTERVAL 11 DAY)),
('BK1729814400041', 'Credit Card', 1888.00, 'TXN1041', 'Success', DATE_SUB(NOW(), INTERVAL 10 DAY)),
('BK1729814400042', 'UPI', 1180.00, 'TXN1042', 'Success', DATE_SUB(NOW(), INTERVAL 9 DAY)),
('BK1729814400043', 'Debit Card', 708.00, 'TXN1043', 'Success', DATE_SUB(NOW(), INTERVAL 8 DAY)),
('BK1729814400044', 'Net Banking', 1652.00, 'TXN1044', 'Success', DATE_SUB(NOW(), INTERVAL 7 DAY)),
('BK1729814400045', 'UPI', 1062.00, 'TXN1045', 'Success', DATE_SUB(NOW(), INTERVAL 6 DAY)),
('BK1729814400046', 'Credit Card', 4602.00, 'TXN1046', 'Success', DATE_SUB(NOW(), INTERVAL 5 DAY)),
('BK1729814400047', 'UPI', 590.00, 'TXN1047', 'Success', DATE_SUB(NOW(), INTERVAL 4 DAY)),
('BK1729814400048', 'Debit Card', 1298.00, 'TXN1048', 'Success', DATE_SUB(NOW(), INTERVAL 3 DAY)),
('BK1729814400049', 'Net Banking', 826.00, 'TXN1049', 'Success', DATE_SUB(NOW(), INTERVAL 2 DAY)),
('BK1729814400050', 'UPI', 3009.00, 'TXN1050', 'Success', DATE_SUB(NOW(), INTERVAL 1 DAY));

-- ============================================
-- VERIFY DATA INSERTION
-- ============================================

SELECT 'Sample data inserted successfully!' AS message;
SELECT CONCAT('Total Passengers: ', COUNT(*)) AS count FROM passengers;
SELECT CONCAT('Total Routes: ', COUNT(*)) AS count FROM routes;
SELECT CONCAT('Total Buses: ', COUNT(*)) AS count FROM buses;
SELECT CONCAT('Total Schedules: ', COUNT(*)) AS count FROM schedules;
SELECT CONCAT('Total Bookings: ', COUNT(*)) AS count FROM bookings;
SELECT CONCAT('Total Payments: ', COUNT(*)) AS count FROM payments;
SELECT CONCAT('Total Seat Records: ', COUNT(*)) AS count FROM seat_availability;

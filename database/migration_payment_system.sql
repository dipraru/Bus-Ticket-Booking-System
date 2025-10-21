-- ============================================
-- Payment System Migration
-- ============================================
-- Adds bKash payment confirmation system
-- Date: October 2025
-- ============================================

USE bus_booking_system;

-- Add new columns to bookings table
ALTER TABLE bookings 
    MODIFY COLUMN payment_status ENUM('Paid', 'Pending', 'Failed', 'Refunded', 'Pending_Approval') DEFAULT 'Pending',
    ADD COLUMN payment_method ENUM('bKash') DEFAULT 'bKash' AFTER payment_status,
    ADD COLUMN transaction_id VARCHAR(100) NULL AFTER payment_method,
    ADD COLUMN bkash_number VARCHAR(20) DEFAULT '01712345678' AFTER transaction_id,
    ADD COLUMN payment_submitted_time TIMESTAMP NULL AFTER bkash_number,
    ADD INDEX idx_payment_status (payment_status);

-- Update existing bookings to have payment_method
UPDATE bookings SET payment_method = 'bKash' WHERE payment_method IS NULL;

SELECT 'Migration completed successfully!' as message;

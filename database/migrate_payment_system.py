"""
Migration script to add payment system columns
"""
import sys
sys.path.append('.')
from database.connection import get_connection

def run_migration():
    """Add payment system columns to bookings table"""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        print("Starting payment system migration...")
        
        # Modify payment_status enum
        cursor.execute("""
            ALTER TABLE bookings 
            MODIFY COLUMN payment_status ENUM('Paid', 'Pending', 'Failed', 'Refunded', 'Pending_Approval') DEFAULT 'Pending'
        """)
        print("✓ Updated payment_status enum")
        
        # Add payment_method column
        cursor.execute("""
            ALTER TABLE bookings 
            ADD COLUMN payment_method ENUM('bKash') DEFAULT 'bKash' AFTER payment_status
        """)
        print("✓ Added payment_method column")
        
        # Add transaction_id column
        cursor.execute("""
            ALTER TABLE bookings 
            ADD COLUMN transaction_id VARCHAR(100) NULL AFTER payment_method
        """)
        print("✓ Added transaction_id column")
        
        # Add bkash_number column
        cursor.execute("""
            ALTER TABLE bookings 
            ADD COLUMN bkash_number VARCHAR(20) DEFAULT '01712345678' AFTER transaction_id
        """)
        print("✓ Added bkash_number column")
        
        # Add payment_submitted_time column
        cursor.execute("""
            ALTER TABLE bookings 
            ADD COLUMN payment_submitted_time TIMESTAMP NULL AFTER bkash_number
        """)
        print("✓ Added payment_submitted_time column")
        
        # Add index
        cursor.execute("""
            ALTER TABLE bookings 
            ADD INDEX idx_payment_status (payment_status)
        """)
        print("✓ Added payment_status index")
        
        # Update existing bookings
        cursor.execute("UPDATE bookings SET payment_method = 'bKash' WHERE payment_method IS NULL")
        print("✓ Updated existing bookings")
        
        conn.commit()
        print("\n✅ Migration completed successfully!")
        
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"\n❌ Migration failed: {e}")
        raise
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

if __name__ == '__main__':
    run_migration()

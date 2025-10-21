"""Automatic booking cancellation utilities."""

from apscheduler.schedulers.background import BackgroundScheduler
from database.connection import execute_query, execute_update
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def cancel_expired_bookings():
    """
    Cancel bookings that are still 'Pending' payment after 20 minutes
    Does NOT cancel bookings with 'Pending_Approval' status
    """
    try:
        # Find expired bookings that are still pending (older than 20 minutes)
        expired_bookings = execute_query("""
            SELECT booking_id, schedule_id, num_seats, seat_numbers
            FROM bookings
            WHERE booking_status = 'Pending'
              AND payment_status = 'Pending'
              AND booking_date <= DATE_SUB(NOW(), INTERVAL 20 MINUTE)
        """)
        
        if not expired_bookings:
            logger.debug("No expired bookings to cancel")
            return
        
        logger.info(f"Found {len(expired_bookings)} expired bookings to cancel")
        
        for booking in expired_bookings:
            booking_id = booking['booking_id']
            schedule_id = booking['schedule_id']
            num_seats = booking['num_seats']
            
            # Update booking status to cancelled
            result = execute_update("""
                UPDATE bookings 
                SET booking_status = 'Cancelled',
                    payment_status = 'Failed',
                    cancellation_date = NOW()
                WHERE booking_id = %s
                  AND booking_status = 'Pending'
                  AND payment_status = 'Pending'
            """, (booking_id,))
            
            if result:
                # Release seats back to availability
                execute_update("""
                    UPDATE seat_availability 
                    SET is_available = TRUE, booking_id = NULL
                    WHERE booking_id = %s
                """, (booking_id,))
                
                # Update schedule available seats
                execute_update("""
                    UPDATE schedules 
                    SET available_seats = available_seats + %s
                    WHERE schedule_id = %s
                """, (num_seats, schedule_id))
                
                logger.info(f"Cancelled expired booking: {booking_id}")
            else:
                logger.error(f"Failed to cancel booking: {booking_id}")
                
    except Exception as e:
        logger.error(f"Error in cancel_expired_bookings: {e}")


def start_scheduler():
    """Start the background scheduler"""
    scheduler = BackgroundScheduler()
    
    # Run every 5 minutes
    scheduler.add_job(
        func=cancel_expired_bookings,
        trigger="interval",
        minutes=5,
        id='cancel_expired_bookings',
        name='Cancel expired bookings every 5 minutes',
        replace_existing=True
    )
    
    scheduler.start()
    logger.info("Booking cancellation scheduler started")
    
    return scheduler


def stop_scheduler(scheduler):
    """Stop the scheduler gracefully"""
    if scheduler:
        scheduler.shutdown()
        logger.info("Booking cancellation scheduler stopped")

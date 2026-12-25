"""Background scheduler for expiring unpaid bookings."""

import logging

from apscheduler.schedulers.background import BackgroundScheduler

from database.connection import execute_update

logger = logging.getLogger(__name__)


def cancel_expired_bookings():
    """
    Cancel bookings that remain unpaid ('Pending') after 20 minutes.
    Bookings awaiting admin review ('Pending_Approval') are preserved.
    Seat inventory and schedule availability are restored atomically by
    the MySQL `restore_seats_after_cancellation` trigger.
    """
    try:
        cancelled_count = execute_update("""
            UPDATE bookings
            SET booking_status = 'Cancelled',
                payment_status = 'Failed',
                cancellation_date = NOW()
            WHERE booking_status = 'Pending'
              AND payment_status = 'Pending'
              AND booking_date <= DATE_SUB(NOW(), INTERVAL 20 MINUTE)
        """)

        if cancelled_count:
            logger.info("Auto-cancelled %d expired unpaid booking(s)", cancelled_count)
    except Exception as exc:
        logger.error("Error running cancel_expired_bookings: %s", exc)


def start_scheduler():
    """Start the background job scheduler."""
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        func=cancel_expired_bookings,
        trigger='interval',
        minutes=5,
        id='cancel_expired_bookings',
        name='Cancel expired unpaid bookings every 5 minutes',
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Booking expiration scheduler started")
    return scheduler


def stop_scheduler(scheduler):
    """Shut down the background scheduler gracefully."""
    if scheduler and scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Booking expiration scheduler stopped")

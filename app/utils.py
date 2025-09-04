from datetime import datetime, time, timedelta


def is_valid_session_time(session_time: datetime) -> bool:
    """Check if the session is on the hour between 06:00-21:00 and not Monday."""
    if session_time.weekday() == 0:  # Monday
        return False
    hour = session_time.time().hour
    return 6 <= hour <= 21 and session_time.minute == 0


def can_book(session_time: datetime, now: datetime | None = None) -> bool:
    """Reservations open 12 hours in advance. Same-day bookings until 12:00."""
    now = now or datetime.utcnow()
    if session_time.date() == now.date():
        return now.time() <= time(12, 0) and session_time > now
    return session_time - now >= timedelta(hours=12)


def can_cancel(reservation_time: datetime, now: datetime | None = None) -> bool:
    now = now or datetime.utcnow()
    return reservation_time - now >= timedelta(hours=9)

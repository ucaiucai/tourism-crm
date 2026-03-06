from datetime import datetime


def generate_booking_no(prefix: str = "BK") -> str:
    return f"{prefix}{datetime.now().strftime('%Y%m%d%H%M%S%f')[:20]}"

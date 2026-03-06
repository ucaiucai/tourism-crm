from app.models.service_booking import ServiceBooking


def export_bookings_rows(bookings: list[ServiceBooking]) -> list[dict[str, str | int]]:
    rows: list[dict[str, str | int]] = []
    for booking in bookings:
        rows.append(
            {
                "booking_no": booking.booking_no,
                "scenic_spot": booking.scenic_spot.name if booking.scenic_spot else "",
                "travel_date": booking.travel_date.isoformat(),
                "ticket_status": booking.ticket_status,
                "processing_status": booking.processing_status,
                "owner": booking.owner.real_name if booking.owner else "",
                "tourist_count": len(booking.tourists),
            }
        )
    return rows

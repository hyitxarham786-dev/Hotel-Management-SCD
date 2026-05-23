"""
Room Availability Service
Returns available rooms for a given date range.
"""

from datetime import date


MOCK_ROOMS = [
    {"room_id": 1, "room_number": "101", "type": "Single",  "price": 2500.0, "status": "Available"},
    {"room_id": 2, "room_number": "102", "type": "Single",  "price": 2500.0, "status": "Available"},
    {"room_id": 3, "room_number": "201", "type": "Double",  "price": 4500.0, "status": "Available"},
    {"room_id": 4, "room_number": "202", "type": "Double",  "price": 4500.0, "status": "Available"},
    {"room_id": 5, "room_number": "301", "type": "Suite",   "price": 9000.0, "status": "Available"},
]


class RoomAvailabilityService:
    """Checks which rooms are free for a date range."""

    def get_available_rooms(self, check_in: str, check_out: str) -> list[dict]:
        """
        Return rooms not already booked for the requested period.
        In production this queries MySQL bookings table for conflicts.
        """
        try:
            ci = date.fromisoformat(check_in)
            co = date.fromisoformat(check_out)
        except ValueError:
            return []

        if co <= ci:
            return []

        nights = (co - ci).days
        available = []
        for room in MOCK_ROOMS:
            r = dict(room)
            r["nights"]       = nights
            r["total_cost"]   = room["price"] * nights
            available.append(r)

        return available

"""
Booking Confirmation Service
Business logic for confirming, cancelling, and fetching bookings.
Uses in-memory store (replace with MySQL calls to mirror main app).
"""

from datetime import date, datetime
from typing import Optional


class BookingConfirmationService:
    """
    Core microservice logic — Single Responsibility Principle.
    All booking state lives here; the Flask routes are thin wrappers.
    """

    def __init__(self):
        # In-memory store — swap for MySQL in production
        self._bookings: dict[int, dict] = {}
        self._next_id: int = 1
        # Track which rooms are booked on which dates
        self._room_bookings: dict[int, list] = {}

    # ── Confirm ──────────────────────────────────────────────────────────────

    def confirm_booking(self, customer_id: int, room_id: int,
                        check_in: str, check_out: str) -> dict:
        """
        Confirm a booking if the room is available for the requested dates.
        Returns success dict with booking details or failure message.
        """
        # Check for conflicts
        if self._has_conflict(room_id, check_in, check_out):
            return {
                "success": False,
                "message": f"Room {room_id} is not available for {check_in} to {check_out}",
            }

        ci = date.fromisoformat(check_in)
        co = date.fromisoformat(check_out)
        nights = (co - ci).days
        price_per_night = self._room_price(room_id)
        total = nights * price_per_night

        booking = {
            "booking_id":   self._next_id,
            "customer_id":  customer_id,
            "room_id":      room_id,
            "check_in":     check_in,
            "check_out":    check_out,
            "nights":       nights,
            "price_per_night": price_per_night,
            "total_amount": total,
            "status":       "Confirmed",
            "confirmed_at": datetime.now().isoformat(),
        }

        self._bookings[self._next_id] = booking
        self._register_room_booking(room_id, check_in, check_out, self._next_id)
        self._next_id += 1

        return {"success": True, "message": "Booking confirmed!", "booking": booking}

    # ── Get single booking ────────────────────────────────────────────────────

    def get_booking(self, booking_id: int) -> Optional[dict]:
        return self._bookings.get(booking_id)

    # ── Get all bookings ──────────────────────────────────────────────────────

    def get_all_bookings(self) -> list[dict]:
        return list(self._bookings.values())

    # ── Cancel ────────────────────────────────────────────────────────────────

    def cancel_booking(self, booking_id: int) -> dict:
        booking = self._bookings.get(booking_id)
        if not booking:
            return {"success": False, "message": f"Booking {booking_id} not found"}

        if booking["status"] == "Cancelled":
            return {"success": False, "message": "Booking is already cancelled"}

        booking["status"] = "Cancelled"
        booking["cancelled_at"] = datetime.now().isoformat()

        # Free the room slot
        self._free_room_booking(booking["room_id"], booking_id)

        return {
            "success": True,
            "message": f"Booking {booking_id} cancelled successfully",
            "booking": booking,
        }

    # ── Private helpers ───────────────────────────────────────────────────────

    def _has_conflict(self, room_id: int, check_in: str, check_out: str) -> bool:
        """Return True if room is already booked for overlapping dates."""
        slots = self._room_bookings.get(room_id, [])
        ci = date.fromisoformat(check_in)
        co = date.fromisoformat(check_out)
        for slot in slots:
            if slot["status"] == "Cancelled":
                continue
            s = date.fromisoformat(slot["check_in"])
            e = date.fromisoformat(slot["check_out"])
            # Overlap condition
            if ci < e and co > s:
                return True
        return False

    def _register_room_booking(self, room_id: int, check_in: str,
                                check_out: str, booking_id: int):
        if room_id not in self._room_bookings:
            self._room_bookings[room_id] = []
        self._room_bookings[room_id].append({
            "booking_id": booking_id,
            "check_in":   check_in,
            "check_out":  check_out,
            "status":     "Confirmed",
        })

    def _free_room_booking(self, room_id: int, booking_id: int):
        for slot in self._room_bookings.get(room_id, []):
            if slot["booking_id"] == booking_id:
                slot["status"] = "Cancelled"

    def _room_price(self, room_id: int) -> float:
        """Mock price lookup — in production, query MySQL rooms table."""
        prices = {1: 2500.0, 2: 2500.0, 3: 4500.0, 4: 4500.0, 5: 9000.0}
        return prices.get(room_id, 3000.0)

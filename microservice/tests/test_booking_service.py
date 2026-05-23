"""
Unit tests for Booking Confirmation Microservice.
Run: python -m pytest tests/ -v
"""

import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.booking_service import BookingConfirmationService
from services.room_service     import RoomAvailabilityService
from utils.validator           import validate_booking_payload


class TestBookingConfirmationService(unittest.TestCase):

    def setUp(self):
        self.svc = BookingConfirmationService()

    def test_confirm_booking_success(self):
        result = self.svc.confirm_booking(1, 1, "2027-06-01", "2027-06-05")
        self.assertTrue(result["success"])
        self.assertEqual(result["booking"]["nights"], 4)
        self.assertEqual(result["booking"]["status"], "Confirmed")

    def test_confirm_booking_calculates_total(self):
        result = self.svc.confirm_booking(1, 1, "2027-07-01", "2027-07-03")
        self.assertEqual(result["booking"]["total_amount"], 5000.0)  # 2 nights x 2500

    def test_confirm_booking_conflict_returns_false(self):
        self.svc.confirm_booking(1, 2, "2027-08-01", "2027-08-05")
        result = self.svc.confirm_booking(2, 2, "2027-08-03", "2027-08-07")
        self.assertFalse(result["success"])
        self.assertIn("not available", result["message"])

    def test_confirm_booking_no_conflict_different_rooms(self):
        self.svc.confirm_booking(1, 1, "2027-09-01", "2027-09-05")
        result = self.svc.confirm_booking(2, 2, "2027-09-01", "2027-09-05")
        self.assertTrue(result["success"])

    def test_confirm_booking_adjacent_dates_no_conflict(self):
        self.svc.confirm_booking(1, 3, "2027-10-01", "2027-10-05")
        result = self.svc.confirm_booking(2, 3, "2027-10-05", "2027-10-08")
        self.assertTrue(result["success"])

    def test_get_booking_returns_correct(self):
        self.svc.confirm_booking(1, 1, "2027-11-01", "2027-11-03")
        booking = self.svc.get_booking(1)
        self.assertIsNotNone(booking)
        self.assertEqual(booking["customer_id"], 1)

    def test_get_booking_not_found_returns_none(self):
        result = self.svc.get_booking(999)
        self.assertIsNone(result)

    def test_cancel_booking_success(self):
        self.svc.confirm_booking(1, 1, "2027-12-01", "2027-12-03")
        result = self.svc.cancel_booking(1)
        self.assertTrue(result["success"])
        self.assertEqual(result["booking"]["status"], "Cancelled")

    def test_cancel_booking_not_found(self):
        result = self.svc.cancel_booking(999)
        self.assertFalse(result["success"])

    def test_cancel_allows_rebooking(self):
        self.svc.confirm_booking(1, 4, "2028-01-01", "2028-01-05")
        self.svc.cancel_booking(1)
        result = self.svc.confirm_booking(2, 4, "2028-01-01", "2028-01-05")
        self.assertTrue(result["success"])

    def test_get_all_bookings_returns_list(self):
        self.svc.confirm_booking(1, 1, "2028-02-01", "2028-02-03")
        self.svc.confirm_booking(2, 2, "2028-02-01", "2028-02-03")
        all_b = self.svc.get_all_bookings()
        self.assertEqual(len(all_b), 2)


class TestRoomAvailabilityService(unittest.TestCase):

    def setUp(self):
        self.svc = RoomAvailabilityService()

    def test_returns_all_rooms_for_valid_dates(self):
        rooms = self.svc.get_available_rooms("2027-06-01", "2027-06-05")
        self.assertEqual(len(rooms), 5)

    def test_calculates_total_cost(self):
        rooms = self.svc.get_available_rooms("2027-06-01", "2027-06-03")
        single = next(r for r in rooms if r["type"] == "Single")
        self.assertEqual(single["total_cost"], 5000.0)  # 2 nights x 2500

    def test_invalid_dates_returns_empty(self):
        result = self.svc.get_available_rooms("bad-date", "2027-06-05")
        self.assertEqual(result, [])

    def test_checkout_before_checkin_returns_empty(self):
        result = self.svc.get_available_rooms("2027-06-10", "2027-06-05")
        self.assertEqual(result, [])


class TestValidator(unittest.TestCase):

    def _valid(self):
        return {"customer_id": 1, "room_id": 2,
                "check_in": "2028-06-01", "check_out": "2028-06-05"}

    def test_valid_payload_returns_none(self):
        self.assertIsNone(validate_booking_payload(self._valid()))

    def test_none_payload_returns_error(self):
        self.assertIsNotNone(validate_booking_payload(None))

    def test_missing_customer_id(self):
        d = self._valid(); del d["customer_id"]
        self.assertIsNotNone(validate_booking_payload(d))

    def test_missing_room_id(self):
        d = self._valid(); del d["room_id"]
        self.assertIsNotNone(validate_booking_payload(d))

    def test_invalid_check_in_format(self):
        d = self._valid(); d["check_in"] = "01-06-2028"
        self.assertIsNotNone(validate_booking_payload(d))

    def test_checkout_before_checkin(self):
        d = self._valid()
        d["check_in"] = "2028-06-10"; d["check_out"] = "2028-06-05"
        self.assertIsNotNone(validate_booking_payload(d))

    def test_negative_customer_id(self):
        d = self._valid(); d["customer_id"] = -1
        self.assertIsNotNone(validate_booking_payload(d))

    def test_same_checkin_checkout(self):
        d = self._valid()
        d["check_in"] = "2028-06-05"; d["check_out"] = "2028-06-05"
        self.assertIsNotNone(validate_booking_payload(d))


if __name__ == "__main__":
    unittest.main(verbosity=2)

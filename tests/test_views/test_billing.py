"""
Unit tests for BookingModel.
Run with:  python -m pytest tests/ -v
"""

import unittest
from unittest.mock import patch, MagicMock
from app.models.booking import BookingModel


class TestBookingModel(unittest.TestCase):

    def setUp(self):
        self.model = BookingModel()

    @patch("app.models.booking.get_connection")
    def test_create_booking_returns_last_row_id(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.lastrowid = 42
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.create(1, 2, "2025-06-01", "2025-06-05", 18000.0)
        self.assertEqual(result, 42)
        mock_conn.commit.assert_called_once()

    @patch("app.models.booking.get_connection")
    def test_create_booking_db_error_returns_none(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = Exception("FK constraint violated")
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.create(999, 999, "2025-06-01", "2025-06-05", 0)
        self.assertIsNone(result)
        mock_conn.rollback.assert_called_once()

    @patch("app.models.booking.get_connection")
    def test_update_status_confirmed_to_checkedin(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.update_status(1, "CheckedIn")
        self.assertTrue(result)
        args = mock_cursor.execute.call_args[0][1]
        self.assertEqual(args[0], "CheckedIn")
        self.assertEqual(args[1], 1)

    @patch("app.models.booking.get_connection")
    def test_update_status_db_error_returns_false(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = Exception("DB error")
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.update_status(1, "CheckedOut")
        self.assertFalse(result)

    @patch("app.models.booking.get_connection")
    def test_get_all_returns_list(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = [
            {"id": 1, "full_name": "Ali Ahmed", "room_number": "101",
             "check_in": "2025-06-01", "check_out": "2025-06-05",
             "total_amount": 10000, "status": "Confirmed"}
        ]
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.get_all()
        self.assertIsInstance(result, list)
        self.assertEqual(result[0]["full_name"], "Ali Ahmed")

    @patch("app.models.booking.get_connection")
    def test_delete_booking_success(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.delete(1)
        self.assertTrue(result)

    @patch("app.models.booking.get_connection")
    def test_get_active_returns_only_active(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = [
            {"id": 1, "status": "Confirmed"},
            {"id": 2, "status": "CheckedIn"},
        ]
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.get_active()
        query = mock_cursor.execute.call_args[0][0]
        self.assertIn("Confirmed", query)
        self.assertIn("CheckedIn", query)
        self.assertEqual(len(result), 2)


if __name__ == "__main__":
    unittest.main()

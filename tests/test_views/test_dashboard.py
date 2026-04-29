"""
Unit tests for RoomModel.
Run with:  python -m pytest tests/ -v
"""

import unittest
from unittest.mock import patch, MagicMock
from app.models.room import RoomModel


class TestRoomModel(unittest.TestCase):

    def setUp(self):
        self.model = RoomModel()

    # ── get_all() ─────────────────────────────────────────────────────────────

    @patch("app.models.room.get_connection")
    def test_get_all_returns_list(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = [
            {"id": 1, "room_number": "101", "room_type": "Single",
             "price": 2500, "status": "Available", "description": "Nice room"}
        ]
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.get_all()
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["room_number"], "101")

    @patch("app.models.room.get_connection")
    def test_get_all_empty_db_returns_empty_list(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = []
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.get_all()
        self.assertEqual(result, [])

    # ── get_available() ───────────────────────────────────────────────────────

    @patch("app.models.room.get_connection")
    def test_get_available_filters_correctly(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = [
            {"id": 2, "room_number": "102", "status": "Available"}
        ]
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.get_available()
        # Verify the query filters for Available status
        query = mock_cursor.execute.call_args[0][0]
        self.assertIn("Available", query)
        self.assertEqual(len(result), 1)

    # ── create() ─────────────────────────────────────────────────────────────

    @patch("app.models.room.get_connection")
    def test_create_room_success_returns_true(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.create("201", "Double", 4500.0, "Available", "Big room")
        self.assertTrue(result)
        mock_conn.commit.assert_called_once()

    @patch("app.models.room.get_connection")
    def test_create_duplicate_room_returns_false(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = Exception("Duplicate room_number")
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.create("101", "Single", 2500.0, "Available", "")
        self.assertFalse(result)
        mock_conn.rollback.assert_called_once()

    # ── update() ─────────────────────────────────────────────────────────────

    @patch("app.models.room.get_connection")
    def test_update_room_success_returns_true(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.update(1, "101", "Single", 3000.0, "Available", "Updated desc")
        self.assertTrue(result)
        mock_conn.commit.assert_called_once()

    @patch("app.models.room.get_connection")
    def test_update_room_db_error_returns_false(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = Exception("DB error")
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.update(1, "101", "Single", 3000.0, "Available", "")
        self.assertFalse(result)
        mock_conn.rollback.assert_called_once()

    # ── update_status() ──────────────────────────────────────────────────────

    @patch("app.models.room.get_connection")
    def test_update_status_success(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.update_status(1, "Booked")
        self.assertTrue(result)

    # ── delete() ─────────────────────────────────────────────────────────────

    @patch("app.models.room.get_connection")
    def test_delete_room_success_returns_true(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.delete(1)
        self.assertTrue(result)

    @patch("app.models.room.get_connection")
    def test_delete_room_db_error_returns_false(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = Exception("FK constraint")
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        result = self.model.delete(999)
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()

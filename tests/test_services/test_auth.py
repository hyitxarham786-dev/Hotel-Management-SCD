"""
Unit tests for AuthService.
Run with:  python -m pytest tests/ -v
"""

import unittest
from unittest.mock import patch, MagicMock
from app.services.auth import AuthService


class TestAuthService(unittest.TestCase):

    def setUp(self):
        self.auth = AuthService()

    # ── login() ──────────────────────────────────────────────────────────────

    @patch("app.services.auth.get_connection")
    def test_login_valid_credentials_returns_user_dict(self, mock_get_conn):
        """Valid credentials should return user dictionary."""
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = {"id": 1, "username": "admin", "role": "admin"}
        mock_conn.cursor.return_value = mock_cursor
        mock_get_conn.return_value    = mock_conn

        result = self.auth.login("admin", "admin123")

        self.assertIsNotNone(result)
        self.assertEqual(result["username"], "admin")
        self.assertEqual(result["role"], "admin")

    @patch("app.services.auth.get_connection")
    def test_login_invalid_credentials_returns_none(self, mock_get_conn):
        """Wrong password should return None."""
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = None
        mock_conn.cursor.return_value = mock_cursor
        mock_get_conn.return_value    = mock_conn

        result = self.auth.login("admin", "wrongpass")
        self.assertIsNone(result)

    def test_login_empty_username_returns_none(self):
        """Empty username should be rejected immediately (no DB call)."""
        result = self.auth.login("", "admin123")
        self.assertIsNone(result)

    def test_login_empty_password_returns_none(self):
        """Empty password should be rejected immediately."""
        result = self.auth.login("admin", "")
        self.assertIsNone(result)

    def test_login_both_empty_returns_none(self):
        """Both fields empty should return None."""
        result = self.auth.login("", "")
        self.assertIsNone(result)

    @patch("app.services.auth.get_connection")
    def test_login_whitespace_stripped(self, mock_get_conn):
        """Leading/trailing whitespace should be stripped before querying."""
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = {"id": 1, "username": "admin", "role": "admin"}
        mock_conn.cursor.return_value = mock_cursor
        mock_get_conn.return_value    = mock_conn

        result = self.auth.login("  admin  ", "  admin123  ")
        self.assertIsNotNone(result)
        # Check stripped values were passed to execute
        call_args = mock_cursor.execute.call_args[0][1]
        self.assertEqual(call_args[0], "admin")
        self.assertEqual(call_args[1], "admin123")

    # ── add_user() ────────────────────────────────────────────────────────────

    @patch("app.services.auth.get_connection")
    def test_add_user_success_returns_true(self, mock_get_conn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_get_conn.return_value    = mock_conn

        result = self.auth.add_user("newuser", "pass123", "receptionist")
        self.assertTrue(result)
        mock_conn.commit.assert_called_once()

    @patch("app.services.auth.get_connection")
    def test_add_user_duplicate_returns_false(self, mock_get_conn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = Exception("Duplicate entry")
        mock_conn.cursor.return_value = mock_cursor
        mock_get_conn.return_value    = mock_conn

        result = self.auth.add_user("admin", "pass", "admin")
        self.assertFalse(result)
        mock_conn.rollback.assert_called_once()

    # ── delete_user() ─────────────────────────────────────────────────────────

    @patch("app.services.auth.get_connection")
    def test_delete_user_success_returns_true(self, mock_get_conn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_get_conn.return_value    = mock_conn

        result = self.auth.delete_user(5)
        self.assertTrue(result)

    @patch("app.services.auth.get_connection")
    def test_delete_user_db_error_returns_false(self, mock_get_conn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = Exception("DB error")
        mock_conn.cursor.return_value = mock_cursor
        mock_get_conn.return_value    = mock_conn

        result = self.auth.delete_user(999)
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()

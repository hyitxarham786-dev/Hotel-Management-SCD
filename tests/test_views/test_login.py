"""
Unit tests for login-related validation (no GUI required).
Run with:  python -m pytest tests/ -v
"""

import unittest
from unittest.mock import patch, MagicMock
from app.services.auth import AuthService


class TestLoginValidation(unittest.TestCase):
    """
    Tests the login service validation rules:
    - Empty fields rejected before hitting DB
    - Whitespace stripped
    - Correct SQL query executed
    """

    def setUp(self):
        self.service = AuthService()

    def test_empty_username_short_circuits(self):
        result = self.service.login("", "somepass")
        self.assertIsNone(result)

    def test_empty_password_short_circuits(self):
        result = self.service.login("someuser", "")
        self.assertIsNone(result)

    def test_spaces_only_username_short_circuits(self):
        # strip() should make "   " become "", then return None
        result = self.service.login("   ", "pass")
        self.assertIsNone(result)

    @patch("app.services.auth.get_connection")
    def test_correct_sql_called(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = None
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        self.service.login("user1", "pass1")
        query = mock_cursor.execute.call_args[0][0]
        self.assertIn("SELECT", query.upper())
        self.assertIn("users", query)
        self.assertIn("username", query)
        self.assertIn("password", query)

    @patch("app.services.auth.get_connection")
    def test_connection_closed_after_success(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = {"id":1,"username":"a","role":"admin"}
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        self.service.login("admin","admin123")
        mock_conn.close.assert_called_once()

    @patch("app.services.auth.get_connection")
    def test_connection_closed_after_failure(self, mock_conn_fn):
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = None
        mock_conn.cursor.return_value = mock_cursor
        mock_conn_fn.return_value     = mock_conn

        self.service.login("x","y")
        mock_conn.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()

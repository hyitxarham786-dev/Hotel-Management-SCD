"""
Authentication service – responsible ONLY for login/logout logic.
Single Responsibility Principle: no GUI or DB schema here.
"""

from app.utils.db import get_connection


class AuthService:
    """Handles user authentication against the MySQL users table."""

    def login(self, username: str, password: str) -> dict | None:
        """
        Validate credentials.

        Returns:
            dict with user info on success, None on failure.
        """
        username = username.strip()
        password = password.strip()
        if not username or not password:
            return None

        conn = get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id, username, role FROM users "
                "WHERE username = %s AND password = %s",
                (username, password),
            )
            return cursor.fetchone()
        finally:
            cursor.close()
            conn.close()

    def get_all_users(self) -> list[dict]:
        conn = get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT id, username, role, created_at FROM users ORDER BY id")
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    def add_user(self, username: str, password: str, role: str) -> bool:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                (username, password, role),
            )
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    def delete_user(self, user_id: int) -> bool:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

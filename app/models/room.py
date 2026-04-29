"""
Room model – CRUD operations for the rooms table.
"""

from app.utils.db import get_connection


class RoomModel:

    def get_all(self) -> list[dict]:
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM rooms ORDER BY room_number")
            return cur.fetchall()
        finally:
            cur.close(); conn.close()

    def get_available(self) -> list[dict]:
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM rooms WHERE status='Available' ORDER BY room_type, price")
            return cur.fetchall()
        finally:
            cur.close(); conn.close()

    def get_by_id(self, room_id: int) -> dict | None:
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM rooms WHERE id=%s", (room_id,))
            return cur.fetchone()
        finally:
            cur.close(); conn.close()

    def create(self, number: str, rtype: str, price: float,
               status: str, desc: str) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO rooms (room_number,room_type,price,status,description) "
                "VALUES (%s,%s,%s,%s,%s)",
                (number, rtype, price, status, desc),
            )
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

    def update(self, room_id: int, number: str, rtype: str,
               price: float, status: str, desc: str) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "UPDATE rooms SET room_number=%s, room_type=%s, price=%s, "
                "status=%s, description=%s WHERE id=%s",
                (number, rtype, price, status, desc, room_id),
            )
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

    def update_status(self, room_id: int, status: str) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("UPDATE rooms SET status=%s WHERE id=%s", (status, room_id))
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

    def delete(self, room_id: int) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM rooms WHERE id=%s", (room_id,))
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

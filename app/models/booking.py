"""
Booking model – CRUD for the bookings table.
"""

from app.utils.db import get_connection


class BookingModel:

    def get_all(self) -> list[dict]:
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT b.*, c.full_name, c.phone, r.room_number, r.room_type
                FROM bookings b
                JOIN customers c ON b.customer_id = c.id
                JOIN rooms     r ON b.room_id     = r.id
                ORDER BY b.created_at DESC
            """)
            return cur.fetchall()
        finally:
            cur.close(); conn.close()

    def get_by_id(self, bid: int) -> dict | None:
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT b.*, c.full_name, c.email, c.phone,
                       r.room_number, r.room_type, r.price
                FROM bookings b
                JOIN customers c ON b.customer_id = c.id
                JOIN rooms     r ON b.room_id     = r.id
                WHERE b.id=%s
            """, (bid,))
            return cur.fetchone()
        finally:
            cur.close(); conn.close()

    def create(self, customer_id: int, room_id: int,
               check_in: str, check_out: str, total: float) -> int | None:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO bookings (customer_id,room_id,check_in,check_out,total_amount,status) "
                "VALUES (%s,%s,%s,%s,%s,'Confirmed')",
                (customer_id, room_id, check_in, check_out, total),
            )
            conn.commit()
            return cur.lastrowid
        except Exception:
            conn.rollback(); return None
        finally:
            cur.close(); conn.close()

    def update_status(self, bid: int, status: str) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("UPDATE bookings SET status=%s WHERE id=%s", (status, bid))
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

    def update(self, bid: int, check_in: str, check_out: str, total: float) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "UPDATE bookings SET check_in=%s, check_out=%s, total_amount=%s WHERE id=%s",
                (check_in, check_out, total, bid),
            )
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

    def delete(self, bid: int) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM bookings WHERE id=%s", (bid,))
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

    def get_active(self) -> list[dict]:
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT b.*, c.full_name, r.room_number
                FROM bookings b
                JOIN customers c ON b.customer_id = c.id
                JOIN rooms     r ON b.room_id     = r.id
                WHERE b.status IN ('Confirmed','CheckedIn')
                ORDER BY b.check_in
            """)
            return cur.fetchall()
        finally:
            cur.close(); conn.close()

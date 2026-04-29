"""
Feedback model – CRUD for the feedback table.
"""

from app.utils.db import get_connection


class FeedbackModel:

    def get_all(self) -> list[dict]:
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT f.*, c.full_name, r.room_number
                FROM feedback f
                JOIN customers c ON f.customer_id = c.id
                JOIN bookings  b ON f.booking_id  = b.id
                JOIN rooms     r ON b.room_id      = r.id
                ORDER BY f.created_at DESC
            """)
            return cur.fetchall()
        finally:
            cur.close(); conn.close()

    def create(self, customer_id: int, booking_id: int,
               rating: int, comments: str) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO feedback (customer_id,booking_id,rating,comments) "
                "VALUES (%s,%s,%s,%s)",
                (customer_id, booking_id, rating, comments),
            )
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

    def delete(self, fid: int) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM feedback WHERE id=%s", (fid,))
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

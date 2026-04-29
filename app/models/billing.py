"""
Billing model – CRUD for the billing table.
"""

from app.utils.db import get_connection


class BillingModel:

    def get_by_booking(self, booking_id: int) -> dict | None:
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM billing WHERE booking_id=%s", (booking_id,))
            return cur.fetchone()
        finally:
            cur.close(); conn.close()

    def get_all(self) -> list[dict]:
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT bi.*, b.check_in, b.check_out, b.total_amount as room_charge,
                       c.full_name, r.room_number
                FROM billing bi
                JOIN bookings  b ON bi.booking_id  = b.id
                JOIN customers c ON b.customer_id  = c.id
                JOIN rooms     r ON b.room_id       = r.id
                ORDER BY bi.paid_at DESC
            """)
            return cur.fetchall()
        finally:
            cur.close(); conn.close()

    def create(self, booking_id: int, extra: float,
               discount: float, total: float, method: str) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO billing (booking_id,extra_charges,discount,total_paid,payment_method) "
                "VALUES (%s,%s,%s,%s,%s)",
                (booking_id, extra, discount, total, method),
            )
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

    def update(self, bill_id: int, extra: float, discount: float,
               total: float, method: str) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "UPDATE billing SET extra_charges=%s, discount=%s, "
                "total_paid=%s, payment_method=%s WHERE id=%s",
                (extra, discount, total, method, bill_id),
            )
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

    def delete(self, bill_id: int) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM billing WHERE id=%s", (bill_id,))
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

    def revenue_summary(self) -> dict:
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT
                    COUNT(*)            AS total_bills,
                    SUM(total_paid)     AS total_revenue,
                    AVG(total_paid)     AS avg_bill,
                    MAX(total_paid)     AS max_bill
                FROM billing
            """)
            return cur.fetchone()
        finally:
            cur.close(); conn.close()

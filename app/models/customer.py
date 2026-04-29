"""
Customer model – CRUD for the customers table.
"""

from app.utils.db import get_connection


class CustomerModel:

    def get_all(self) -> list[dict]:
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM customers ORDER BY full_name")
            return cur.fetchall()
        finally:
            cur.close(); conn.close()

    def get_by_id(self, cid: int) -> dict | None:
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM customers WHERE id=%s", (cid,))
            return cur.fetchone()
        finally:
            cur.close(); conn.close()

    def search(self, keyword: str) -> list[dict]:
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            like = f"%{keyword}%"
            cur.execute(
                "SELECT * FROM customers WHERE full_name LIKE %s OR email LIKE %s OR phone LIKE %s",
                (like, like, like),
            )
            return cur.fetchall()
        finally:
            cur.close(); conn.close()

    def create(self, name: str, email: str, phone: str,
               cnic: str, address: str) -> int | None:
        """Returns new customer id or None on failure."""
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO customers (full_name,email,phone,cnic,address) "
                "VALUES (%s,%s,%s,%s,%s)",
                (name, email, phone, cnic, address),
            )
            conn.commit()
            return cur.lastrowid
        except Exception:
            conn.rollback(); return None
        finally:
            cur.close(); conn.close()

    def update(self, cid: int, name: str, email: str,
               phone: str, cnic: str, address: str) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "UPDATE customers SET full_name=%s,email=%s,phone=%s,cnic=%s,address=%s "
                "WHERE id=%s",
                (name, email, phone, cnic, address, cid),
            )
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

    def delete(self, cid: int) -> bool:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM customers WHERE id=%s", (cid,))
            conn.commit()
            return True
        except Exception:
            conn.rollback(); return False
        finally:
            cur.close(); conn.close()

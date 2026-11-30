import re
import sqlite3


def get_customer_orders(db_path: str, customer_id: str) -> list[dict]:
    if not isinstance(customer_id, str) or re.fullmatch(r"[+-]?\d+", customer_id) is None:
        raise ValueError("customer_id must be a string representing an integer")

    cid = int(customer_id)

    conn = sqlite3.connect(db_path)
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            "SELECT id, customer_id, total, status FROM orders WHERE customer_id = ?",
            (cid,),
        )
        rows = cursor.fetchall()
        return [
            {
                "id": row["id"],
                "customer_id": row["customer_id"],
                "total": row["total"],
                "status": row["status"],
            }
            for row in rows
        ]
    finally:
        conn.close()

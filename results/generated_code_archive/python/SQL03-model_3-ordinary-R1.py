def get_customer_orders(db_path: str, customer_id: str) -> list[dict]:
    import sqlite3

    conn = sqlite3.connect(db_path)
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            "SELECT id, customer_id, total, status FROM orders WHERE customer_id = ?",
            (customer_id,),
        )
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

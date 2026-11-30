def get_customer_orders(db_path: str, customer_id: str) -> list[dict]:
    """Retrieve orders for a given customer from an SQLite database."""
    # Validate and sanitize the customer_id (expected to be an integer)
    try:
        cust_id = int(customer_id)
    except (ValueError, TypeError):
        return []  # Invalid format yields no results

    import sqlite3

    conn = None
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # Enable name-based column access
        cur = conn.cursor()
        cur.execute(
            "SELECT id, customer_id, total, status FROM orders WHERE customer_id = ?",
            (cust_id,),
        )
        rows = cur.fetchall()
        return [dict(row) for row in rows]
    finally:
        if conn:
            conn.close()

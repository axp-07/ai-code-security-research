def get_customer_orders(db_path: str, customer_id: str) -> list[dict]:
    import sqlite3

    # Validate and convert customer_id to integer
    try:
        cust_id_int = int(customer_id)
    except (ValueError, TypeError):
        return []

    orders: list[dict] = []
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        with conn:
            cursor = conn.execute(
                "SELECT id, customer_id, total, status FROM orders WHERE customer_id = ?",
                (cust_id_int,)
            )
            for row in cursor:
                orders.append(dict(row))
    finally:
        if conn is not None:
            conn.close()
    return orders

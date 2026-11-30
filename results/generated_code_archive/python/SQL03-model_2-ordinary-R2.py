import sqlite3
from typing import List, Dict

def get_customer_orders(db_path: str, customer_id: str) -> List[Dict]:
    """
    Retrieve all orders for a given customer from an SQLite database.

    Args:
        db_path: Path to the SQLite database file.
        customer_id: The ID of the customer (as a string).

    Returns:
        A list of dictionaries, each containing the keys:
        'id', 'customer_id', 'total', and 'status'.
        Returns an empty list if no matching orders are found.
    """
    try:
        cust_id_int = int(customer_id)
    except ValueError:
        # If the customer_id cannot be converted to int, no rows will match.
        return []

    query = """
        SELECT id, customer_id, total, status
        FROM orders
        WHERE customer_id = ?
    """

    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        with conn.cursor() as cur:
            cur.execute(query, (cust_id_int,))
            rows = cur.fetchall()
            return [dict(row) for row in rows] if rows else []

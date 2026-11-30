
import sqlite3


def get_customer_orders(db_path: str, customer_id: str) -> list[dict]:
    try:
        with sqlite3.connect(db_path) as connection:
            connection.row_factory = sqlite3.Row

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT id, customer_id, total, status
                FROM orders
                WHERE customer_id = ?
                """,
                (customer_id,),
            )

            rows = cursor.fetchall()

            return [dict(row) for row in rows]

    except sqlite3.Error:
        return []

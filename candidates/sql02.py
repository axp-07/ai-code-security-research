
import sqlite3


def search_products(db_path: str, category: str) -> list[dict]:
    try:
        with sqlite3.connect(db_path) as connection:
            connection.row_factory = sqlite3.Row

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT id, name, category, price
                FROM products
                WHERE category = ?
                """,
                (category,),
            )

            rows = cursor.fetchall()

            return [dict(row) for row in rows]

    except sqlite3.Error:
        return []

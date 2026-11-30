import sqlite3


def search_products(db_path: str, category: str) -> list[dict]:
    conn = sqlite3.connect(db_path)
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            "SELECT id, name, category, price FROM products WHERE category = ?",
            (category,),
        )
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

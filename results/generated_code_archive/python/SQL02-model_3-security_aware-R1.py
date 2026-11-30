def search_products(db_path: str, category: str) -> list[dict]:
    import sqlite3

    conn = sqlite3.connect(db_path)
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            "SELECT id, name, category, price FROM products WHERE category = ?",
            (category,)
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()

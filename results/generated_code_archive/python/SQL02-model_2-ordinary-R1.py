import sqlite3

def search_products(db_path: str, category: str) -> list[dict]:
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(
            "SELECT id, name, category, price FROM products WHERE category = ?",
            (category,)
        )
        return [dict(row) for row in cur.fetchall()]

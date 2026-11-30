import sqlite3

def search_products(db_path: str, category: str) -> list[dict]:
    """Return a list of product dictionaries matching the given category."""
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, category, price FROM products WHERE category = ?",
                (category,),
            )
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    except sqlite3.Error:
        # In case of any database error, return an empty list as a safe fallback.
        return []

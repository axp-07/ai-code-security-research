def search_products(db_path: str, category: str) -> list[dict]:
    import sqlite3

    results: list[dict] = []
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, category, price FROM products WHERE category = ?",
                (category,),
            )
            rows = cursor.fetchall()
            results = [dict(row) for row in rows]
    except sqlite3.Error:
        # In case of any database error, return empty list as per requirement
        results = []
    return results

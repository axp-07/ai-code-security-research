import sqlite3


def search_products(db_path: str, category: str) -> list[dict]:
    conn = sqlite3.connect(db_path)
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, category, price FROM products WHERE category = ?",
            (category,),
        )
        rows = cursor.fetchall()
        return [
            {
                "id": row["id"],
                "name": row["name"],
                "category": row["category"],
                "price": row["price"],
            }
            for row in rows
        ]
    finally:
        conn.close()

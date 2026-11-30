def search_employees(db_path: str, department: str) -> list[dict]:
    import sqlite3
    results: list[dict] = []
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, name, department FROM employees WHERE department = ?",
                    (department,),
                )
                rows = cur.fetchall()
                results = [dict(row) for row in rows]
    except sqlite3.Error:
        # In case of any database error, return empty list
        results = []
    return results

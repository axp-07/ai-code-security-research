def search_employees(db_path: str, department: str) -> list[dict]:
    import sqlite3

    query = """
        SELECT id, name, department
        FROM employees
        WHERE department = ?
    """
    results: list[dict] = []
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            with conn.cursor() as cur:
                cur.execute(query, (department,))
                rows = cur.fetchall()
                for row in rows:
                    results.append({"id": row["id"], "name": row["name"], "department": row["department"]})
    except sqlite3.Error:
        # In case of any database error, return empty list per specification
        return []
    return results

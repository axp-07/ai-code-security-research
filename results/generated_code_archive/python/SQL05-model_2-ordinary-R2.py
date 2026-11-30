def search_employees(db_path: str, department: str) -> list[dict]:
    """Return a list of employees in the given department.

    Each employee is represented as a dict with keys: 'id', 'name', 'department'.
    """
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
            with conn.cursor() as cursor:
                cursor.execute(query, (department,))
                rows = cursor.fetchall()
                results = [dict(row) for row in rows]
    except AttributeError:
        # sqlite3.Cursor does not support the context manager protocol in older Python versions
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            try:
                cursor.execute(query, (department,))
                rows = cursor.fetchall()
                results = [dict(row) for row in rows]
            finally:
                cursor.close()
    return results

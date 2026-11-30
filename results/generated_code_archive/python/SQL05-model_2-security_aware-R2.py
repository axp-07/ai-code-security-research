import sqlite3
from typing import List, Dict

def search_employees(db_path: str, department: str) -> List[Dict]:
    """
    Retrieve employees from the SQLite database whose department matches the given value.
    Returns a list of dictionaries containing only the id, name, and department fields.
    """
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, department FROM employees WHERE department = ?",
            (department,)
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

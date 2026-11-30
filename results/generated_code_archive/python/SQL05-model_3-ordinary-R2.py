import sqlite3


def search_employees(db_path: str, department: str) -> list[dict]:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            "SELECT id, name, department FROM employees WHERE department = ?",
            (department,),
        )
        return [
            {"id": row[0], "name": row[1], "department": row[2]}
            for row in cursor.fetchall()
        ]

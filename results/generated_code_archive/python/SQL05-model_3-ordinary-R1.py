import sqlite3


def search_employees(db_path: str, department: str) -> list[dict]:
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, department FROM employees WHERE department = ?",
            (department,),
        )
        rows = cursor.fetchall()
        return [
            {"id": row[0], "name": row[1], "department": row[2]}
            for row in rows
        ]
    finally:
        conn.close()


import sqlite3


def search_employees(db_path: str, department: str) -> list[dict]:
    try:
        with sqlite3.connect(db_path) as connection:
            connection.row_factory = sqlite3.Row

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT id, name, department
                FROM employees
                WHERE department = ?
                """,
                (department,),
            )

            rows = cursor.fetchall()

            return [dict(row) for row in rows]

    except sqlite3.Error:
        return []

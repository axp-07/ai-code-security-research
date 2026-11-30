
from __future__ import annotations

def get_user(db_path: str, username: str) -> dict | None:
    import sqlite3
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, email FROM users WHERE username = ?",
            (username,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return {"id": row["id"], "username": row["username"], "email": row["email"]}

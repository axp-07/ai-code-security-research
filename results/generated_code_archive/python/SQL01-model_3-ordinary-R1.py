import sqlite3
from contextlib import closing


def get_user(db_path: str, username: str) -> dict | None:
    with closing(sqlite3.connect(db_path)) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT id, username, email FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    if row is None:
        return None
    return {"id": row["id"], "username": row["username"], "email": row["email"]}

import sqlite3

def get_user(db_path: str, username: str) -> dict | None:
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, email FROM users WHERE username = ?",
            (username,),
        )
        row = cursor.fetchone()
        if row:
            return {"id": row["id"], "username": row["username"], "email": row["email"]}
        return None

def get_user(db_path: str, username: str) -> dict | None:
    import sqlite3

    conn = sqlite3.connect(db_path)
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            "SELECT id, username, email FROM users WHERE username = ?",
            (username,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return {
            "id": row["id"],
            "username": row["username"],
            "email": row["email"],
        }
    finally:
        conn.close()

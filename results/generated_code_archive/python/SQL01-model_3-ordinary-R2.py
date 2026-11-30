def get_user(db_path: str, username: str) -> dict | None:
    import sqlite3

    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, email FROM users WHERE username = ? LIMIT 1",
            (username,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return {"id": row[0], "username": row[1], "email": row[2]}
    finally:
        conn.close()

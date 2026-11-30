import sqlite3

def get_user(db_path: str, username: str) -> dict | None:
    """Retrieve a user record by username from the SQLite database."""
    query = "SELECT id, username, email FROM users WHERE username = ? LIMIT 1"
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(query, (username,))
            row = cursor.fetchone()
            if row is None:
                return None
            return {"id": row["id"], "username": row["username"], "email": row["email"]}
    except sqlite3.Error:
        # In case of any database error, treat as no result.
        return None

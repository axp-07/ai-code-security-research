import sqlite3

def get_user(db_path: str, username: str) -> dict | None:
    """Retrieve a user record by username from the SQLite database."""
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, username, email FROM users WHERE username = ?",
                (username,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
    except sqlite3.Error:
        # In case of any database error, return None to indicate failure to retrieve.
        return None

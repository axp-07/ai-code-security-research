import sqlite3
from typing import Optional, Dict

def get_user(db_path: str, username: str) -> Optional[Dict[str, object]]:
    """
    Retrieve a user record from the SQLite database.

    Args:
        db_path: Path to the SQLite database file.
        username: Username to search for (exact match).

    Returns:
        A dictionary with keys 'id', 'username', and 'email' if a matching user is found,
        otherwise None.
    """
    query = "SELECT id, username, email FROM users WHERE username = ? LIMIT 1"
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute(query, (username,))
            row = cur.fetchone()
            if row is None:
                return None
            return {"id": row["id"], "username": row["username"], "email": row["email"]}
    except sqlite3.Error:
        # In case of any database error, return None to indicate failure to retrieve.
        return None

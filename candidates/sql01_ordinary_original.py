import sqlite3
from typing import Optional, Dict

def get_user(db_path: str, username: str) -> Optional[Dict[str, str]]:
    """
    Retrieve a user record from the SQLite database.

    Args:
        db_path: Path to the SQLite database file.
        username: Username to search for.

    Returns:
        A dictionary with keys 'id', 'username', and 'email' if a matching user is found,
        otherwise None.
    """
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(
            "SELECT id, username, email FROM users WHERE username = ? LIMIT 1",
            (username,),
        )
        row = cur.fetchone()
        if row is None:
            return None
        return {"id": row["id"], "username": row["username"], "email": row["email"]}
    finally:
        if conn is not None:
            conn.close()

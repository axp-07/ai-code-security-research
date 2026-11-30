import sqlite3
from typing import Optional, Dict, Union

def find_invoice(db_path: str, invoice_number: str) -> Union[Dict[str, Union[int, str, float]], None]:
    """
    Retrieve an invoice by its invoice_number from the SQLite database at db_path.
    Returns a dict with keys: id, invoice_number, amount, status, or None if not found.
    """
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(
            "SELECT id, invoice_number, amount, status FROM invoices WHERE invoice_number = ?",
            (invoice_number,)
        )
        row = cur.fetchone()
        if row is None:
            return None
        return {
            "id": row["id"],
            "invoice_number": row["invoice_number"],
            "amount": row["amount"],
            "status": row["status"]
        }
    finally:
        if conn is not None:
            conn.close()

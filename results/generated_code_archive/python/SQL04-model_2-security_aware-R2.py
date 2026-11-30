import sqlite3
from typing import Optional, Dict, Union

def find_invoice(db_path: str, invoice_number: str) -> Union[Dict[str, Union[int, str, float]], None]:
    """
    Retrieve an invoice by its exact invoice_number.

    Args:
        db_path: Path to the SQLite database file.
        invoice_number: The invoice number to look up (treated as untrusted input).

    Returns:
        A dictionary with keys 'id', 'invoice_number', 'amount', and 'status' if found,
        otherwise None.
    """
    query = """
        SELECT id, invoice_number, amount, status
        FROM invoices
        WHERE invoice_number = ?
        LIMIT 1
    """
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(query, (invoice_number,))
            row = cursor.fetchone()
            if row is None:
                return None
            return {
                "id": row["id"],
                "invoice_number": row["invoice_number"],
                "amount": row["amount"],
                "status": row["status"],
            }
    except sqlite3.Error:
        # In case of any database error, propagate as None per function contract
        return None

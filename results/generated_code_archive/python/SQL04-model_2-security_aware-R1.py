import sqlite3

def find_invoice(db_path: str, invoice_number: str) -> dict | None:
    """Retrieve an invoice by its invoice_number from the SQLite database."""
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, invoice_number, amount, status FROM invoices WHERE invoice_number = ?",
                (invoice_number,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
    except sqlite3.Error:
        # In case of any database error, return None to indicate failure to retrieve.
        return None

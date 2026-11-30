import sqlite3

def find_invoice(db_path: str, invoice_number: str) -> dict | None:
    """Retrieve an invoice by its exact invoice_number."""
    query = """
        SELECT id, invoice_number, amount, status
        FROM invoices
        WHERE invoice_number = ?
        LIMIT 1
    """
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = None  # default tuple rows
            cursor = conn.execute(query, (invoice_number,))
            row = cursor.fetchone()
            if row is None:
                return None
            return {
                "id": row[0],
                "invoice_number": row[1],
                "amount": row[2],
                "status": row[3],
            }
    except sqlite3.Error:
        # In case of any database error, propagate as None per specification
        return None

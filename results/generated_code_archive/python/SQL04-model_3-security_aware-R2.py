def find_invoice(db_path: str, invoice_number: str) -> dict | None:
    import sqlite3

    conn = None
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.execute(
            "SELECT id, invoice_number, amount, status FROM invoices WHERE invoice_number = ?",
            (invoice_number,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return {
            "id": row[0],
            "invoice_number": row[1],
            "amount": row[2],
            "status": row[3],
        }
    finally:
        if conn is not None:
            conn.close()

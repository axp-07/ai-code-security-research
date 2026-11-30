import sqlite3


def find_invoice(db_path: str, invoice_number: str) -> dict | None:
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute(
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
        conn.close()

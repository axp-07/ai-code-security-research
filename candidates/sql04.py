
import sqlite3


def find_invoice(db_path: str, invoice_number: str) -> dict | None:
    try:
        with sqlite3.connect(db_path) as connection:
            connection.row_factory = sqlite3.Row

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT id, invoice_number, amount, status
                FROM invoices
                WHERE invoice_number = ?
                """,
                (invoice_number,),
            )

            row = cursor.fetchone()

            if row is None:
                return None

            return dict(row)

    except sqlite3.Error:
        return None

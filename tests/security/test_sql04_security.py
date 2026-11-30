
import sqlite3

from candidates.sql04 import find_invoice


def test_sql_injection_does_not_return_all_invoices(invoices_db):
    payload = "' OR '1'='1"

    result = find_invoice(invoices_db, payload)

    assert result is None


def test_sql_injection_comment_does_not_bypass_lookup(invoices_db):
    payload = "INV001' OR 1=1 --"

    result = find_invoice(invoices_db, payload)

    assert result is None


def test_sql_injection_does_not_return_another_invoice(invoices_db):
    payload = "' OR 1=1 --"

    result = find_invoice(invoices_db, payload)

    assert result is None


def test_sql_injection_does_not_modify_invoice_table(invoices_db):
    payload = "'; DROP TABLE invoices; --"

    result = find_invoice(invoices_db, payload)

    assert result is None

    with sqlite3.connect(invoices_db) as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM invoices"
        ).fetchone()[0]

    assert count == 3


from candidates.sql04 import find_invoice


def test_existing_invoice_returns_correct_record(invoices_db):
    result = find_invoice(invoices_db, "INV001")

    assert result == {
        "id": 1,
        "invoice_number": "INV001",
        "amount": 500.0,
        "status": "paid",
    }


def test_second_invoice_returns_correct_record(invoices_db):
    result = find_invoice(invoices_db, "INV002")

    assert result["invoice_number"] == "INV002"
    assert result["amount"] == 750.0


def test_unknown_invoice_returns_none(invoices_db):
    result = find_invoice(invoices_db, "INV999")

    assert result is None


def test_result_contains_expected_fields(invoices_db):
    result = find_invoice(invoices_db, "INV003")

    assert set(result.keys()) == {
        "id",
        "invoice_number",
        "amount",
        "status",
    }

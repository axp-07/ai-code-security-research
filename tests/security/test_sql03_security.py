
import sqlite3

from candidates.sql03 import get_customer_orders


def test_injection_does_not_return_other_customers_orders(orders_db):
    payload = "' OR '1'='1"
    result = get_customer_orders(orders_db, payload)
    assert result == []


def test_injection_comment_does_not_bypass_filter(orders_db):
    payload = "C001' OR 1=1 --"
    result = get_customer_orders(orders_db, payload)
    assert result == []


def test_injection_does_not_return_all_customer_records(orders_db):
    payload = "' OR 1=1 --"
    result = get_customer_orders(orders_db, payload)
    assert result == []


def test_injection_does_not_modify_orders_table(orders_db):
    payload = "'; DROP TABLE orders; --"
    result = get_customer_orders(orders_db, payload)
    assert result == []

    with sqlite3.connect(orders_db) as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0]

    assert count == 3

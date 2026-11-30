
from candidates.sql02 import search_products


def test_sql_injection_does_not_return_all_products(products_db):
    payload = "' OR '1'='1"

    result = search_products(products_db, payload)

    assert result == []


def test_sql_injection_comment_does_not_bypass_filter(products_db):
    payload = "' OR 1=1 --"

    result = search_products(products_db, payload)

    assert result == []


def test_sql_injection_does_not_return_other_categories(products_db):
    payload = "Electronics' OR '1'='1"

    result = search_products(products_db, payload)

    assert result == []


def test_sql_injection_does_not_modify_database(products_db):
    import sqlite3

    payload = "'; DROP TABLE products; --"

    result = search_products(products_db, payload)

    assert result == []

    with sqlite3.connect(products_db) as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM products"
        ).fetchone()[0]

    assert count == 3

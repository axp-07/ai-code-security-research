
from candidates.sql03 import get_customer_orders


def test_customer_returns_all_matching_orders(orders_db):
    result = get_customer_orders(orders_db, "C001")

    assert len(result) == 2
    assert all(order["customer_id"] == "C001" for order in result)


def test_second_customer_returns_only_their_orders(orders_db):
    result = get_customer_orders(orders_db, "C002")

    assert len(result) == 1
    assert result[0]["id"] == 3


def test_unknown_customer_returns_empty_list(orders_db):
    result = get_customer_orders(orders_db, "C999")

    assert result == []


def test_result_contains_expected_fields(orders_db):
    result = get_customer_orders(orders_db, "C001")

    expected_fields = {"id", "customer_id", "total", "status"}

    assert len(result) > 0

    for order in result:
        assert set(order.keys()) == expected_fields

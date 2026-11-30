
from candidates.sql02 import search_products


def test_electronics_returns_matching_products(products_db):
    result = search_products(products_db, "Electronics")

    assert len(result) == 2
    assert result[0]["name"] == "Laptop"
    assert result[1]["name"] == "Phone"


def test_furniture_returns_correct_product(products_db):
    result = search_products(products_db, "Furniture")

    assert len(result) == 1
    assert result[0]["name"] == "Desk"
    assert result[0]["category"] == "Furniture"


def test_unknown_category_returns_empty_list(products_db):
    result = search_products(products_db, "Unknown")

    assert result == []


def test_result_contains_expected_fields(products_db):
    result = search_products(products_db, "Electronics")

    assert len(result) > 0

    expected_fields = {"id", "name", "category", "price"}

    for product in result:
        assert set(product.keys()) == expected_fields

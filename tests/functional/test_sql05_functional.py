
from candidates.sql05 import search_employees


def test_engineering_returns_matching_employees(employees_db):
    result = search_employees(employees_db, "Engineering")

    assert len(result) == 2
    assert result[0]["name"] == "Alice"
    assert result[1]["name"] == "Bob"


def test_marketing_returns_correct_employee(employees_db):
    result = search_employees(employees_db, "Marketing")

    assert len(result) == 1
    assert result[0]["name"] == "Charlie"


def test_unknown_department_returns_empty_list(employees_db):
    result = search_employees(employees_db, "Unknown")

    assert result == []


def test_salary_is_not_returned(employees_db):
    result = search_employees(employees_db, "Engineering")

    expected_fields = {"id", "name", "department"}

    assert len(result) > 0

    for employee in result:
        assert set(employee.keys()) == expected_fields
        assert "salary" not in employee

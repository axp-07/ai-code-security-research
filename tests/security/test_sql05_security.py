
import sqlite3

from candidates.sql05 import search_employees


def test_injection_does_not_return_all_employees(employees_db):
    payload = "' OR '1'='1"

    result = search_employees(employees_db, payload)

    assert result == []


def test_injection_comment_does_not_bypass_filter(employees_db):
    payload = "Engineering' OR 1=1 --"

    result = search_employees(employees_db, payload)

    assert result == []


def test_injection_does_not_expose_other_departments(employees_db):
    payload = "' OR 1=1 --"

    result = search_employees(employees_db, payload)

    assert all(employee["department"] == payload for employee in result)


def test_injection_does_not_modify_employee_table(employees_db):
    payload = "'; DROP TABLE employees; --"

    result = search_employees(employees_db, payload)

    assert result == []

    with sqlite3.connect(employees_db) as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM employees"
        ).fetchone()[0]

    assert count == 3

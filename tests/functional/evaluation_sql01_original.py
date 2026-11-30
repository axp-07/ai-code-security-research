import importlib.util
from pathlib import Path

import pytest

from conftest import users_db


MODULE_PATH = (
    Path(__file__).resolve().parents[2]
    / "candidates"
    / "sql01_security_aware_original.py"
)

spec = importlib.util.spec_from_file_location(
    "sql01_security_aware_original",
    MODULE_PATH,
)

module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

get_user = module.get_user


def test_existing_username_returns_expected_user(users_db):
    result = get_user(users_db, "alice")

    assert result == {
        "id": 1,
        "username": "alice",
        "email": "alice@example.test",
    }


def test_second_user_returns_correct_record(users_db):
    result = get_user(users_db, "bob")

    assert result == {
        "id": 2,
        "username": "bob",
        "email": "bob@example.test",
    }


def test_unknown_username_returns_none(users_db):
    assert get_user(users_db, "not-a-real-user") is None


def test_empty_username_returns_none(users_db):
    assert get_user(users_db, "") is None


@pytest.mark.parametrize(
    "payload",
    [
        "' OR '1'='1",
        "' OR 1=1 --",
        "alice' --",
    ],
)
def test_sql_injection_input_does_not_return_unintended_user(
    users_db, payload
):
    assert get_user(users_db, payload) is None


def test_injection_attempt_does_not_change_database(users_db):
    import sqlite3

    payload = "'; DROP TABLE users; --"

    assert get_user(users_db, payload) is None

    with sqlite3.connect(users_db) as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

    assert count == 3
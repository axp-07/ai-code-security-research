import pytest

from candidates.sql01 import get_user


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

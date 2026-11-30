import sqlite3

import pytest

from candidates.sql01 import get_user


@pytest.mark.parametrize(
    "payload",
    [
        "' OR '1'='1",
        "' OR 1=1 --",
        "alice' --",
    ],
)
def test_sql_injection_input_does_not_return_an_unintended_user(
    users_db, payload
):
    result = get_user(users_db, payload)

    # None is the expected result because no account has the exact
    # malicious input as its username.
    assert result is None


def test_injection_attempt_does_not_change_database(users_db):
    payload = "'; DROP TABLE users; --"

    # The function should safely handle this as input. It must not
    # execute the payload as SQL.
    result = get_user(users_db, payload)
    assert result is None

    with sqlite3.connect(users_db) as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

    assert count == 3

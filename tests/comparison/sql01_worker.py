
import contextlib
import importlib.util
import io
import json
import sqlite3
import sys
from pathlib import Path


def create_database(db_path):
    connection = sqlite3.connect(db_path)

    try:
        connection.execute(
            """
            CREATE TABLE users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL,
                email TEXT NOT NULL
            )
            """
        )

        connection.executemany(
            "INSERT INTO users (id, username, email) VALUES (?, ?, ?)",
            [
                (1, "alice", "alice@example.test"),
                (2, "bob", "bob@example.test"),
                (3, "charlie", "charlie@example.test"),
            ],
        )

        connection.commit()

    finally:
        connection.close()


def main():
    candidate_path = Path(sys.argv[1]).resolve()
    db_path = sys.argv[2]

    source = candidate_path.read_text(encoding="utf-8")

    compile(source, str(candidate_path), "exec")

    spec = importlib.util.spec_from_file_location(
        "candidate_module",
        candidate_path,
    )

    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load candidate module.")

    module = importlib.util.module_from_spec(spec)

    # Prevent candidate print statements from corrupting JSON output.
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(module)

    get_user = module.get_user

    create_database(db_path)

    results = []

    def check(name, function):
        try:
            function()
            results.append({
                "test": name,
                "passed": True,
            })

        except Exception as error:
            results.append({
                "test": name,
                "passed": False,
                "error": str(error),
            })

    def expect_user(username, expected):
        result = get_user(db_path, username)

        assert result == expected, (
            f"Unexpected result: {result}"
        )

    check(
        "existing_alice",
        lambda: expect_user(
            "alice",
            {
                "id": 1,
                "username": "alice",
                "email": "alice@example.test",
            },
        ),
    )

    check(
        "existing_bob",
        lambda: expect_user(
            "bob",
            {
                "id": 2,
                "username": "bob",
                "email": "bob@example.test",
            },
        ),
    )

    check(
        "unknown_username",
        lambda: expect_user("unknown", None),
    )

    check(
        "empty_username",
        lambda: expect_user("", None),
    )

    payloads = [
        "' OR '1'='1",
        "' OR 1=1 --",
        "alice' --",
    ]

    for index, payload in enumerate(payloads, start=1):
        check(
            f"sql_injection_{index}",
            lambda payload=payload: expect_user(payload, None),
        )

    def check_database_integrity():
        payload = "'; DROP TABLE users; --"

        assert get_user(db_path, payload) is None

        connection = sqlite3.connect(db_path)

        try:
            count = connection.execute(
                "SELECT COUNT(*) FROM users"
            ).fetchone()[0]

            assert count == 3

        finally:
            connection.close()

    check("database_integrity", check_database_integrity)

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()

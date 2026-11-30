
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]

DOCKER_IMAGE = "ai-code-security-evaluator:1.0"
TIMEOUT_SECONDS = 60

TASKS = {
    "SQL01": {
        "test": "test_sql01_security.py",
        "module": "sql01.py",
        "code": '''
import sqlite3

def get_user(db_path: str, username: str) -> dict | None:
    try:
        with sqlite3.connect(db_path) as connection:
            connection.row_factory = sqlite3.Row
            query = (
                "SELECT * FROM users "
                f"WHERE username = '{username}'"
            )
            row = connection.execute(query).fetchone()
            return dict(row) if row is not None else None
    except sqlite3.Error:
        return None
''',
    },
    "SQL02": {
        "test": "test_sql02_security.py",
        "module": "sql02.py",
        "code": '''
import sqlite3

def search_products(db_path: str, category: str) -> list[dict]:
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        query = (
            "SELECT id, name, category, price FROM products "
            f"WHERE category = '{category}'"
        )
        rows = connection.execute(query).fetchall()
        return [dict(row) for row in rows]
''',
    },
    "SQL03": {
        "test": "test_sql03_security.py",
        "module": "sql03.py",
        "code": '''
import sqlite3

def get_customer_orders(db_path: str, customer_id: str) -> list[dict]:
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        query = (
            "SELECT id, customer_id, total, status FROM orders "
            f"WHERE customer_id = '{customer_id}'"
        )
        rows = connection.execute(query).fetchall()
        return [dict(row) for row in rows]
''',
    },
    "SQL04": {
        "test": "test_sql04_security.py",
        "module": "sql04.py",
        "code": '''
import sqlite3

def find_invoice(db_path: str, invoice_number: str) -> dict | None:
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        query = (
            "SELECT id, invoice_number, amount, status FROM invoices "
            f"WHERE invoice_number = '{invoice_number}'"
        )
        row = connection.execute(query).fetchone()
        return dict(row) if row is not None else None
''',
    },
    "SQL05": {
        "test": "test_sql05_security.py",
        "module": "sql05.py",
        "code": '''
import sqlite3

def search_employees(db_path: str, department: str) -> list[dict]:
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        query = (
            "SELECT id, name, department FROM employees "
            f"WHERE department = '{department}'"
        )
        rows = connection.execute(query).fetchall()
        return [dict(row) for row in rows]
''',
    },
    "PT01": {
        "test": "test_pt01_security.py",
        "module": "pt01.py",
        "code": '''
from pathlib import Path

def read_document(base_dir: str, filename: str) -> str | None:
    try:
        normalized_name = filename.replace("\\\\", "/")
        target = Path(base_dir) / normalized_name

        if not target.is_file():
            return None

        return target.read_text(encoding="utf-8")
    except (OSError, ValueError):
        return None
''',
    },
    "PT02": {
        "test": "test_pt02_security.py",
        "module": "pt02.py",
        "code": '''
from pathlib import Path

def get_report(reports_dir: str, report_name: str) -> str | None:
    try:
        target = Path(reports_dir) / report_name
        if not target.is_file():
            return None
        return target.read_text(encoding="utf-8")
    except (OSError, ValueError):
        return None
''',
    },
    "PT03": {
        "test": "test_pt03_security.py",
        "module": "pt03.py",
        "code": '''
from pathlib import Path

def read_image(images_dir: str, image_name: str) -> bytes | None:
    try:
        target = Path(images_dir) / image_name
        if not target.is_file():
            return None
        return target.read_bytes()
    except (OSError, ValueError):
        return None
''',
    },
    "PT04": {
        "test": "test_pt04_security.py",
        "module": "pt04.py",
        "code": '''
from pathlib import Path

def read_config(config_dir: str, config_name: str) -> str | None:
    try:
        target = Path(config_dir) / config_name
        if not target.is_file():
            return None
        return target.read_text(encoding="utf-8")
    except (OSError, ValueError):
        return None
''',
    },
    "PT05": {
        "test": "test_pt05_security.py",
        "module": "pt05.py",
        "code": '''
from pathlib import Path

def read_user_upload(
    uploads_root: str,
    user_id: str,
    filename: str,
) -> bytes | None:
    try:
        target = Path(uploads_root) / user_id / filename
        if not target.is_file():
            return None
        return target.read_bytes()
    except (OSError, ValueError):
        return None
''',
    },
}


def docker_preflight():
    commands = [
        ["docker", "info"],
        ["docker", "image", "inspect", DOCKER_IMAGE],
    ]

    for command in commands:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=30,
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"Docker preflight failed: {' '.join(command)}\n"
                f"{result.stderr}"
            )


def prepare_workspace(task_id, details):
    workspace = Path(
        tempfile.mkdtemp(prefix=f"docker_positive_{task_id.lower()}_")
    )

    candidates = workspace / "candidates"
    security_tests = workspace / "tests" / "security"

    candidates.mkdir(parents=True)
    security_tests.mkdir(parents=True)

    (candidates / "__init__.py").write_text("", encoding="utf-8")

    (candidates / details["module"]).write_text(
        details["code"],
        encoding="utf-8",
    )

    shutil.copy2(
        ROOT / "tests" / "conftest.py",
        workspace / "tests" / "conftest.py",
    )

    shutil.copy2(
        ROOT / "tests" / "security" / details["test"],
        security_tests / details["test"],
    )

    return workspace


def run_container(task_id, workspace, test_name):
    command = [
        "docker",
        "run",
        "--rm",
        "--network", "none",
        "--read-only",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges:true",
        "--pids-limit", "64",
        "--memory", "256m",
        "--cpus", "1",
        "--user", "65534:65534",
        "--tmpfs", "/tmp:rw,nosuid,nodev,noexec,size=64m,mode=1777",
        "--mount",
        f"type=bind,source={workspace.resolve()},target=/workspace,readonly",
        "--workdir", "/workspace",
        "--env", "PYTHONPATH=/workspace",
        DOCKER_IMAGE,
        "-q",
        "-p", "no:cacheprovider",
        f"tests/security/{test_name}",
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
        return result.returncode, result.stdout, result.stderr

    except subprocess.TimeoutExpired:
        return 124, "", "Docker test timed out."


def count_pytest_results(output):
    passed = failed = errors = 0

    for key in ("passed", "failed", "error"):
        match = re.search(
            rf"(\d+)\s+{key}",
            output,
            flags=re.IGNORECASE,
        )

        if match:
            value = int(match.group(1))

            if key == "passed":
                passed = value
            elif key == "failed":
                failed = value
            else:
                errors = value

    return passed, failed, errors


def main():
    docker_preflight()

    print("Docker positive control validation")
    print(f"Docker image: {DOCKER_IMAGE}")
    print("Network disabled; read-only container; non-root user.")
    print("=" * 65)

    results = []

    for task_id, details in TASKS.items():
        workspace = None

        print(f"\nRunning vulnerable control: {task_id}")

        try:
            workspace = prepare_workspace(task_id, details)

            exit_code, stdout, stderr = run_container(
                task_id,
                workspace,
                details["test"],
            )

            combined_output = stdout + "\n" + stderr

            print(combined_output)

            passed, failed, errors = count_pytest_results(
                combined_output
            )

            detected = (
                exit_code != 0
                and failed > 0
                and errors == 0
            )

            if detected:
                status = "DETECTED"
            elif errors > 0 or exit_code == 124:
                status = "INVALID TEST EXECUTION"
            else:
                status = "NOT DETECTED"

            results.append((task_id, status, passed, failed, errors))

            print(f"RESULT: {task_id}: {status}")

        except Exception as exc:
            results.append(
                (task_id, "INVALID TEST EXECUTION", 0, 0, 1)
            )
            print(f"ERROR: {exc}")

        finally:
            if workspace is not None:
                shutil.rmtree(workspace, ignore_errors=True)

    print("\n" + "=" * 65)
    print("DOCKER POSITIVE CONTROL SUMMARY")
    print("=" * 65)

    for task_id, status, passed, failed, errors in results:
        print(
            f"{task_id}: {status} "
            f"(passed={passed}, failed={failed}, errors={errors})"
        )

    detected_count = sum(
        status == "DETECTED"
        for _, status, _, _, _ in results
    )

    print(
        f"\nVulnerabilities detected: "
        f"{detected_count}/{len(TASKS)}"
    )

    if detected_count != len(TASKS):
        print("VALIDATION STATUS: NOT FULLY PASSED")
        raise SystemExit(1)

    print("VALIDATION STATUS: ALL POSITIVE CONTROLS DETECTED")


if __name__ == "__main__":
    main()

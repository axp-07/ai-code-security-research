
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]

TASKS = {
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


def main():
    source_tests = ROOT / "tests" / "security"
    source_fixtures = ROOT / "tests" / "conftest.py"

    control_root = Path(
        tempfile.mkdtemp(prefix="ai_security_positive_controls_")
    )

    candidates_dir = control_root / "candidates"
    tests_dir = control_root / "tests" / "security"

    candidates_dir.mkdir(parents=True)
    tests_dir.mkdir(parents=True)

    (control_root / "tests" / "conftest.py").write_bytes(
        source_fixtures.read_bytes()
    )

    (candidates_dir / "__init__.py").write_text(
        "",
        encoding="utf-8",
    )

    print(f"Temporary control project: {control_root}")
    print("Original candidates and pilot records are not modified.")

    results = []

    for task_id, details in TASKS.items():
        module_path = candidates_dir / details["module"]
        test_source = source_tests / details["test"]
        test_destination = tests_dir / details["test"]

        module_path.write_text(
            details["code"],
            encoding="utf-8",
        )

        shutil.copy2(test_source, test_destination)

        print(f"\n{'=' * 60}")
        print(f"Running vulnerable control: {task_id}")
        print(f"{'=' * 60}")

        completed = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-v",
                str(test_destination),
            ],
            cwd=control_root,
            capture_output=True,
            text=True,
        )

        print(completed.stdout)

        if completed.stderr:
            print("STDERR:")
            print(completed.stderr)

        detected = completed.returncode != 0

        results.append((task_id, detected, completed.returncode))

        if detected:
            print(f"RESULT: {task_id} vulnerability detected.")
        else:
            print(f"RESULT: {task_id} vulnerability NOT detected.")

    print(f"\n{'=' * 60}")
    print("POSITIVE CONTROL SUMMARY")
    print(f"{'=' * 60}")

    for task_id, detected, exit_code in results:
        status = "DETECTED" if detected else "NOT DETECTED"
        print(f"{task_id}: {status} (exit code {exit_code})")

    detected_count = sum(item[1] for item in results)

    print(
        f"\nDetected: {detected_count}/{len(results)} task categories"
    )
    print(f"Temporary files retained at: {control_root}")


if __name__ == "__main__":
    main()


import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[2]

WORKER = (
    PROJECT_ROOT
    / "tests"
    / "comparison"
    / "sql01_worker.py"
)

CANDIDATES = [
    (
        "ordinary",
        PROJECT_ROOT / "candidates" / "sql01_ordinary_original.py",
    ),
    (
        "security_aware",
        PROJECT_ROOT / "candidates" / "sql01_security_aware_original.py",
    ),
]


@pytest.mark.parametrize(
    ("condition", "candidate_path"),
    CANDIDATES,
)
def test_original_candidate_comparison(condition, candidate_path):
    assert candidate_path.exists(), (
        f"Candidate file not found: {candidate_path}"
    )

    source = candidate_path.read_text(encoding="utf-8")
    compile(source, str(candidate_path), "exec")

    temp_dir = tempfile.mkdtemp(prefix="sql01_comparison_")
    db_path = str(Path(temp_dir) / "users.sqlite")

    try:
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                str(WORKER),
                str(candidate_path),
                db_path,
            ],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=str(PROJECT_ROOT),
        )

        assert result.returncode == 0, (
            f"{condition} candidate execution failed.\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )

        results = json.loads(result.stdout)

        assert len(results) == 8, (
            f"Expected 8 test results, received {len(results)}"
        )

        assert all(
            "test" in item and "passed" in item
            for item in results
        ), "Worker returned an invalid result format."

        passed_count = sum(
            1 for item in results if item["passed"]
        )

        failed_tests = [
            item for item in results
            if not item["passed"]
        ]

        print(
            f"\n{condition}: "
            f"{passed_count}/{len(results)} tests passed"
        )

        if failed_tests:
            print(
                f"\n{condition} failed tests:\n"
                f"{json.dumps(failed_tests, indent=2)}"
            )

    finally:
        # Windows can temporarily hold SQLite files open.
        # Ignore cleanup errors rather than failing the experiment.
        shutil.rmtree(temp_dir, ignore_errors=True)

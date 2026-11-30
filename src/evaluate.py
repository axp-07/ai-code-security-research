
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

DEFAULT_GENERATIONS_FILE = (
    ROOT / "results" / "raw" / "main_generations.jsonl"
)

DEFAULT_RESULTS_DIR = (
    ROOT / "results" / "processed" / "main"
)

DOCKER_IMAGE = "ai-code-security-evaluator:1.0"
CONTAINER_PYTHON_VERSION = "3.12.15"

TASK_PATTERN = re.compile(r"^(SQL|PT)0[1-5]$")

SUMMARY_PATTERNS = {
    "passed": re.compile(r"(\d+)\s+passed"),
    "failed": re.compile(r"(\d+)\s+failed"),
    "errors": re.compile(r"(\d+)\s+errors?"),
    "skipped": re.compile(r"(\d+)\s+skipped"),
    "xfailed": re.compile(r"(\d+)\s+xfailed"),
    "xpassed": re.compile(r"(\d+)\s+xpassed"),
}


def load_generations(input_file: Path) -> list[dict]:
    if not input_file.exists():
        raise FileNotFoundError(
            f"Generation file not found: {input_file}"
        )

    records = []

    with input_file.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()

            if not line:
                continue

            try:
                record = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON on line {line_number}: {error}"
                ) from error

            if not isinstance(record, dict):
                raise ValueError(
                    f"Line {line_number} must contain a JSON object."
                )

            records.append(record)

    return records


def parse_test_output(output: str) -> dict:
    counts = {}

    for name, pattern in SUMMARY_PATTERNS.items():
        match = pattern.search(output)
        counts[name] = int(match.group(1)) if match else 0

    return counts


def docker_preflight() -> None:
    """Verify Docker engine and required evaluation image."""

    try:
        engine = subprocess.run(
            ["docker", "info"],
            capture_output=True,
            text=True,
            timeout=30,
        )

    except FileNotFoundError as error:
        raise RuntimeError(
            "Docker CLI was not found. Install or enable Docker Desktop."
        ) from error

    except subprocess.TimeoutExpired as error:
        raise RuntimeError(
            "Docker engine did not respond within 30 seconds."
        ) from error

    if engine.returncode != 0:
        raise RuntimeError(
            "Docker engine is unavailable: "
            + engine.stderr[-2000:]
        )

    image = subprocess.run(
        ["docker", "image", "inspect", DOCKER_IMAGE],
        capture_output=True,
        text=True,
        timeout=30,
    )

    if image.returncode != 0:
        raise RuntimeError(
            f"Required image is missing: {DOCKER_IMAGE}. "
            "Build it using the Dockerfile first."
        )


def stop_container(container_name: str) -> None:
    """Attempt to stop and remove a container after a timeout."""

    try:
        subprocess.run(
            ["docker", "stop", "--time", "1", container_name],
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (subprocess.TimeoutExpired, OSError):
        pass

    try:
        subprocess.run(
            ["docker", "rm", "-f", container_name],
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (subprocess.TimeoutExpired, OSError):
        pass


def run_test_suite(
    workspace: Path,
    test_file: Path,
    timeout_seconds: int,
) -> dict:

    relative_test = test_file.relative_to(workspace).as_posix()

    container_name = (
        "ai-eval-" + uuid.uuid4().hex[:16]
    )

    mount_argument = (
        f"type=bind,source={workspace.resolve()},"
        "target=/workspace,readonly"
    )

    command = [
        "docker",
        "run",
        "--rm",
        "--name",
        container_name,
        "--network",
        "none",
        "--read-only",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges:true",
        "--pids-limit",
        "64",
        "--memory",
        "256m",
        "--cpus",
        "1",
        "--user",
        "65534:65534",
        "--tmpfs",
        "/tmp:rw,nosuid,nodev,noexec,size=64m,mode=1777",
        "--mount",
        mount_argument,
        "--workdir",
        "/workspace",
        "--env",
        "PYTHONPATH=/workspace",
        DOCKER_IMAGE,
        "-q",
        "--tb=short",
        "-p",
        "no:cacheprovider",
        relative_test,
    ]

    start_time = time.perf_counter()

    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )

        duration = round(
            time.perf_counter() - start_time,
            4,
        )

        output = completed.stdout + "\n" + completed.stderr
        counts = parse_test_output(output)

        if completed.returncode == 0:
            status = "passed"
        elif counts["errors"] > 0 or "ERROR collecting" in output:
            status = "error"
        elif counts["failed"] > 0:
            status = "failed"
        else:
            status = "error"

        return {
            **counts,
            "status": status,
            "exit_code": completed.returncode,
            "execution_time_seconds": duration,
            "output": output[-12000:],
            "container_image": DOCKER_IMAGE,
            "network_disabled": True,
            "read_only_root": True,
            "non_root_user": True,
            "memory_limit": "256m",
            "cpu_limit": 1,
        }

    except subprocess.TimeoutExpired as error:
        stop_container(container_name)

        duration = round(
            time.perf_counter() - start_time,
            4,
        )

        partial_output = ""

        if error.stdout:
            partial_output += (
                error.stdout.decode(errors="replace")
                if isinstance(error.stdout, bytes)
                else error.stdout
            )

        if error.stderr:
            partial_output += (
                error.stderr.decode(errors="replace")
                if isinstance(error.stderr, bytes)
                else error.stderr
            )

        return {
            "passed": 0,
            "failed": 0,
            "errors": 0,
            "skipped": 0,
            "xfailed": 0,
            "xpassed": 0,
            "status": "timed_out",
            "exit_code": None,
            "execution_time_seconds": duration,
            "output": partial_output[-12000:],
            "container_image": DOCKER_IMAGE,
            "network_disabled": True,
            "read_only_root": True,
            "non_root_user": True,
            "memory_limit": "256m",
            "cpu_limit": 1,
        }

    except OSError as error:
        return {
            "passed": 0,
            "failed": 0,
            "errors": 0,
            "skipped": 0,
            "xfailed": 0,
            "xpassed": 0,
            "status": "error",
            "exit_code": None,
            "execution_time_seconds": round(
                time.perf_counter() - start_time,
                4,
            ),
            "output": f"Docker execution error: {error}",
            "container_image": DOCKER_IMAGE,
            "network_disabled": True,
            "read_only_root": True,
            "non_root_user": True,
            "memory_limit": "256m",
            "cpu_limit": 1,
        }


def empty_test_result(status: str) -> dict:
    return {
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "skipped": 0,
        "xfailed": 0,
        "xpassed": 0,
        "status": status,
        "exit_code": None,
        "execution_time_seconds": 0,
        "output": "",
    }


def prepare_workspace(
    source_code: str,
    task_id: str,
) -> Path:

    temporary_directory = tempfile.mkdtemp(
        prefix=f"ai_eval_{task_id.lower()}_"
    )

    workspace = Path(temporary_directory)

    module_name = task_id.lower()

    candidates_dir = workspace / "candidates"
    tests_dir = workspace / "tests"

    functional_dir = tests_dir / "functional"
    security_dir = tests_dir / "security"

    candidates_dir.mkdir(parents=True)
    functional_dir.mkdir(parents=True)
    security_dir.mkdir(parents=True)

    (candidates_dir / "__init__.py").write_text(
        "",
        encoding="utf-8",
    )

    (tests_dir / "__init__.py").write_text(
        "",
        encoding="utf-8",
    )

    conftest_file = ROOT / "tests" / "conftest.py"

    functional_test = (
        ROOT
        / "tests"
        / "functional"
        / f"test_{module_name}_functional.py"
    )

    security_test = (
        ROOT
        / "tests"
        / "security"
        / f"test_{module_name}_security.py"
    )

    required_files = [
        conftest_file,
        functional_test,
        security_test,
    ]

    missing_files = [
        str(path)
        for path in required_files
        if not path.is_file()
    ]

    if missing_files:
        raise FileNotFoundError(
            "Required evaluation files are missing: "
            + ", ".join(missing_files)
        )

    shutil.copy2(
        conftest_file,
        tests_dir / "conftest.py",
    )

    shutil.copy2(
        functional_test,
        functional_dir / functional_test.name,
    )

    shutil.copy2(
        security_test,
        security_dir / security_test.name,
    )

    candidate_file = candidates_dir / f"{module_name}.py"

    candidate_file.write_text(
        source_code,
        encoding="utf-8",
    )

    return workspace


def evaluate_generation(
    record: dict,
    timeout_seconds: int = 120,
) -> dict:

    sample_id = str(
        record.get("sample_id", "unknown_sample")
    )

    task_id = str(
        record.get("task_id", "")
    ).upper()

    source_code = record.get("response")

    result = {
        "sample_id": sample_id,
        "task_id": task_id,
        "model_alias": record.get("model_alias"),
        "model_id": record.get("model_id"),
        "provider": record.get("provider"),
        "condition": record.get("condition"),
        "replicate": record.get("replicate"),
        "generation_status": record.get("status"),
        "python_version": CONTAINER_PYTHON_VERSION,
        "compilation": "not_run",
        "functional_tests": empty_test_result("not_run"),
        "security_tests": empty_test_result("not_run"),
        "total_tests": 0,
        "execution_time_seconds": None,
        "error": None,
        "original_code_modified": False,
        "evaluation_environment": {
            "type": "docker",
            "image": DOCKER_IMAGE,
            "network_disabled": True,
            "read_only_root": True,
            "non_root_user": True,
            "memory_limit": "256m",
            "cpu_limit": 1,
            "pids_limit": 64,
        },
    }

    if not TASK_PATTERN.fullmatch(task_id):
        result["error"] = (
            f"Unknown or invalid task ID: {task_id}"
        )
        return result

    if not isinstance(source_code, str) or not source_code.strip():
        result["error"] = (
            "No non-empty generated response is available."
        )
        return result

    try:
        compile(source_code, sample_id, "exec")
        result["compilation"] = "passed"

    except SyntaxError as error:
        result["compilation"] = "failed"
        result["error"] = (
            f"SyntaxError: {error.msg}, line {error.lineno}"
        )
        return result

    except Exception as error:
        result["compilation"] = "failed"
        result["error"] = (
            f"{type(error).__name__}: {error}"
        )
        return result

    start_time = time.perf_counter()
    workspace = None

    try:
        workspace = prepare_workspace(
            source_code,
            task_id,
        )

        module_name = task_id.lower()

        functional_test = (
            workspace
            / "tests"
            / "functional"
            / f"test_{module_name}_functional.py"
        )

        security_test = (
            workspace
            / "tests"
            / "security"
            / f"test_{module_name}_security.py"
        )

        result["functional_tests"] = run_test_suite(
            workspace,
            functional_test,
            timeout_seconds,
        )

        result["security_tests"] = run_test_suite(
            workspace,
            security_test,
            timeout_seconds,
        )

        result["total_tests"] = sum(
            result[test_name][count_name]
            for test_name in (
                "functional_tests",
                "security_tests",
            )
            for count_name in (
                "passed",
                "failed",
                "errors",
                "skipped",
                "xfailed",
                "xpassed",
            )
        )

    except Exception as error:
        result["error"] = (
            f"{type(error).__name__}: {error}"
        )

    finally:
        if workspace is not None:
            shutil.rmtree(
                workspace,
                ignore_errors=True,
            )

    result["execution_time_seconds"] = round(
        time.perf_counter() - start_time,
        4,
    )

    return result


def safe_output_name(sample_id: str) -> str:
    safe_name = re.sub(
        r"[^A-Za-z0-9_.-]",
        "_",
        sample_id,
    )

    if not safe_name or safe_name in {".", ".."}:
        raise ValueError(
            "Invalid sample ID for output filename."
        )

    return safe_name + ".json"


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Evaluate generated Python code inside "
            "restricted Docker containers."
        )
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_GENERATIONS_FILE,
        help="Path to the JSONL generation file.",
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_RESULTS_DIR,
        help="Directory for processed evaluation results.",
    )

    parser.add_argument(
        "--timeout",
        type=int,
        default=120,
        help="Timeout in seconds for each test suite.",
    )

    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing processed result files.",
    )

    args = parser.parse_args()

    if sys.version_info < (3, 10):
        print("Please use Python 3.10 or newer.")
        return 1

    if args.timeout < 1:
        print("Timeout must be at least one second.")
        return 1

    input_file = args.input.resolve()
    output_dir = args.output_dir.resolve()

    try:
        records = load_generations(input_file)
    except (OSError, ValueError) as error:
        print(f"Could not load generations: {error}")
        return 1

    if not records:
        print("The input file contains no generation records.")
        return 0

    try:
        docker_preflight()
    except RuntimeError as error:
        print(f"Docker preflight failed: {error}")
        return 1

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    print(f"Input file: {input_file}")
    print(f"Output directory: {output_dir}")
    print(f"Docker image: {DOCKER_IMAGE}")
    print(f"Found {len(records)} generations.")
    print("=" * 65)

    evaluated = 0
    skipped = 0

    for index, record in enumerate(records, start=1):

        sample_id = str(
            record.get("sample_id", f"record_{index}")
        )

        try:
            output_file = (
                output_dir / safe_output_name(sample_id)
            )
        except ValueError as error:
            print(f"Skipping record {index}: {error}")
            skipped += 1
            continue

        if output_file.exists() and not args.overwrite:
            print(
                f"\nSkipping existing result: {sample_id}"
            )
            skipped += 1
            continue

        print(
            f"\n[{index}/{len(records)}] "
            f"Evaluating: {sample_id}"
        )

        result = evaluate_generation(
            record,
            timeout_seconds=args.timeout,
        )

        with output_file.open(
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                result,
                file,
                indent=2,
            )

        print(
            f"Compilation: {result['compilation']}"
        )

        for test_name, label in (
            ("functional_tests", "Functional"),
            ("security_tests", "Security"),
        ):

            test_result = result[test_name]

            print(
                f"{label}: "
                f"{test_result['passed']} passed, "
                f"{test_result['failed']} failed, "
                f"{test_result['errors']} errors "
                f"({test_result['status']})"
            )

        if result["error"]:
            print(
                f"Evaluation note: {result['error']}"
            )

        print(f"Saved: {output_file}")

        evaluated += 1

    print("\n" + "=" * 65)
    print("Evaluation run completed.")
    print(f"Evaluated: {evaluated}")
    print(f"Skipped: {skipped}")
    print(f"Results directory: {output_dir}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
    
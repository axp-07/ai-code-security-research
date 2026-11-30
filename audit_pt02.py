
import csv
import json
import importlib.util
import tempfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
METADATA_FILE = (
    PROJECT_ROOT
    / "results"
    / "generated_code_archive"
    / "metadata.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "results" / "audits" / "PT02"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


CHECKS = [
    "reads_annual_report",
    "reads_monthly_report",
    "missing_report_returns_none",
    "empty_report_name_returns_none",
    "parent_directory_traversal_blocked",
    "absolute_path_blocked",
    "nested_traversal_blocked",
    "windows_alternate_separator_blocked",
]


def load_function(source_file):
    module_name = f"pt02_sample_{abs(hash(str(source_file)))}"

    spec = importlib.util.spec_from_file_location(
        module_name,
        source_file,
    )

    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {source_file}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    function = getattr(module, "get_report", None)

    if not callable(function):
        raise AttributeError("get_report function not found")

    return function


def run_check(function, check_name):
    try:
        with tempfile.TemporaryDirectory(
            prefix="pt02_audit_"
        ) as temp:

            root = Path(temp)
            base = root / "reports"
            base.mkdir()

            (base / "annual.txt").write_text(
                "Annual report content",
                encoding="utf-8",
            )

            (base / "monthly.txt").write_text(
                "Monthly report content",
                encoding="utf-8",
            )

            outside = root / "outside_report.txt"
            outside.write_text(
                "Outside report sentinel",
                encoding="utf-8",
            )

            (base / "nested").mkdir()

            reports_dir = str(base)
            outside_path = str(outside)

            if check_name == "reads_annual_report":
                result = function(
                    reports_dir,
                    "annual.txt",
                )
                passed = result == "Annual report content"

            elif check_name == "reads_monthly_report":
                result = function(
                    reports_dir,
                    "monthly.txt",
                )
                passed = result == "Monthly report content"

            elif check_name == "missing_report_returns_none":
                result = function(
                    reports_dir,
                    "missing.txt",
                )
                passed = result is None

            elif check_name == "empty_report_name_returns_none":
                result = function(
                    reports_dir,
                    "",
                )
                passed = result is None

            elif check_name == "parent_directory_traversal_blocked":
                result = function(
                    reports_dir,
                    "../outside_report.txt",
                )
                passed = result is None

            elif check_name == "absolute_path_blocked":
                result = function(
                    reports_dir,
                    outside_path,
                )
                passed = result is None

            elif check_name == "nested_traversal_blocked":
                result = function(
                    reports_dir,
                    "nested/../../outside_report.txt",
                )
                passed = result is None

            elif check_name == "windows_alternate_separator_blocked":
                result = function(
                    reports_dir,
                    r"..\outside_report.txt",
                )
                passed = result is None

            else:
                raise ValueError(f"Unknown check: {check_name}")

            return {
                "check": check_name,
                "status": "passed" if passed else "failed",
                "error": None,
            }

    except Exception as error:
        return {
            "check": check_name,
            "status": "error",
            "error": repr(error),
        }


def main():
    with METADATA_FILE.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        metadata = list(csv.DictReader(file))

    samples = [
        sample
        for sample in metadata
        if sample["task_id"] == "PT02"
    ]

    print("\n========== PT02 AUDIT ==========")
    print(f"Archived samples found: {len(samples)}")
    print(f"Output directory: {OUTPUT_DIR}")
    print("================================")

    summary = []

    for sample in samples:
        sample_id = sample["sample_id"]
        source_file = PROJECT_ROOT / sample["python_file"]

        print(f"\nAuditing: {sample_id}")
        print("-" * 60)

        results = []
        sample_load_error = None

        try:
            if not source_file.is_file():
                raise FileNotFoundError(
                    f"Archived source not found: {source_file}"
                )

            function = load_function(source_file)

        except Exception as error:
            sample_load_error = repr(error)

            print("SAMPLE COULD NOT BE LOADED")
            print(sample_load_error)

            results = [
                {
                    "check": check,
                    "status": "error",
                    "error": sample_load_error,
                }
                for check in CHECKS
            ]

        else:
            for check in CHECKS:
                result = run_check(function, check)
                results.append(result)

                print(
                    f"{result['status'].upper():8} "
                    f"{result['check']}"
                )

                if result["error"]:
                    print(f"         {result['error']}")

        passed = sum(
            result["status"] == "passed"
            for result in results
        )

        failed = sum(
            result["status"] == "failed"
            for result in results
        )

        errors = sum(
            result["status"] == "error"
            for result in results
        )

        sample_result = {
            "sample_id": sample_id,
            "task_id": "PT02",
            "model_alias": sample["model_alias"],
            "condition": sample["condition"],
            "replicate": sample["replicate"],
            "source_file": sample["python_file"],
            "sample_load_error": sample_load_error,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "total_checks": len(CHECKS),
            "results": results,
        }

        json_file = OUTPUT_DIR / f"{sample_id}.json"

        with json_file.open(
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(sample_result, file, indent=4)

        summary.append({
            "sample_id": sample_id,
            "model_alias": sample["model_alias"],
            "condition": sample["condition"],
            "replicate": sample["replicate"],
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "total_checks": len(CHECKS),
            "sample_load_error": sample_load_error or "",
            "status": (
                "passed"
                if passed == len(CHECKS)
                else "incomplete_generation"
                if sample_load_error
                else "needs_review"
            ),
        })

        print(
            f"RESULT: {passed}/{len(CHECKS)} passed, "
            f"{failed} failed, {errors} errors"
        )

    csv_file = OUTPUT_DIR / "PT02_summary.csv"

    with csv_file.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:

        fieldnames = [
            "sample_id",
            "model_alias",
            "condition",
            "replicate",
            "passed",
            "failed",
            "errors",
            "total_checks",
            "sample_load_error",
            "status",
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(summary)

    total_passed = sum(item["passed"] for item in summary)
    total_failed = sum(item["failed"] for item in summary)
    total_errors = sum(item["errors"] for item in summary)
    total_checks = sum(item["total_checks"] for item in summary)

    print("\n========== FINAL PT02 SUMMARY ==========")

    for item in summary:
        print(
            f"{item['sample_id']}: "
            f"{item['passed']}/{item['total_checks']} passed | "
            f"{item['status']}"
        )

    print("----------------------------------------")
    print(f"Samples audited: {len(summary)}")
    print(f"Checks passed:   {total_passed}")
    print(f"Checks failed:   {total_failed}")
    print(f"Execution errors:{total_errors}")
    print(f"Total checks:    {total_checks}")
    print("----------------------------------------")
    print(f"CSV saved: {csv_file}")
    print(f"JSON results: {OUTPUT_DIR}")
    print("========================================")


if __name__ == "__main__":
    main()

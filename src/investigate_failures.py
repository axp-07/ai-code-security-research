
import csv
import json
from pathlib import Path


REPORT_DIR = Path(
    "results/processed/main_successful_current"
)

CODE_DIR = Path(
    "results/generated_code_archive/python"
)

OUTPUT_DIR = Path(
    "results/analysis/failure_investigation"
)


def read_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_status(report, field):
    result = report.get(field) or {}
    return result.get("status", "unknown")


def get_diagnosis(report):
    compilation = report.get("compilation")
    functional = get_status(report, "functional_tests")
    security = get_status(report, "security_tests")

    if compilation != "passed":
        return "compilation_failure"

    if functional == "passed" and security == "passed":
        return "both_suites_passed"

    if functional != "passed" and security != "passed":
        return "both_suites_require_investigation"

    if functional != "passed":
        return "functional_failure_requires_investigation"

    if security != "passed":
        return "security_failure_requires_investigation"

    return "other_or_unknown"


def format_test_details(report, field):
    result = report.get(field) or {}

    details = {
        "status": result.get("status"),
        "passed": result.get("passed"),
        "failed": result.get("failed"),
        "errors": result.get("errors"),
        "skipped": result.get("skipped"),
        "exit_code": result.get("exit_code"),
        "output": result.get("output"),
    }

    return json.dumps(details, indent=2, ensure_ascii=False)


def main():
    if not REPORT_DIR.exists():
        raise FileNotFoundError(REPORT_DIR)

    if not CODE_DIR.exists():
        raise FileNotFoundError(CODE_DIR)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    reports = [
        read_json(path)
        for path in sorted(REPORT_DIR.glob("*.json"))
    ]

    rows = []
    detailed_sections = []

    for report in reports:
        sample_id = report.get("sample_id")

        if not sample_id:
            continue

        compilation = report.get("compilation")
        functional = get_status(report, "functional_tests")
        security = get_status(report, "security_tests")

        diagnosis = get_diagnosis(report)

        code_path = CODE_DIR / f"{sample_id}.py"

        row = {
            "sample_id": sample_id,
            "task_id": report.get("task_id"),
            "model_alias": report.get("model_alias"),
            "condition": report.get("condition"),
            "replicate": report.get("replicate"),
            "compilation": compilation,
            "functional_status": functional,
            "security_status": security,
            "diagnosis": diagnosis,
            "code_file_exists": code_path.exists(),
            "code_file": str(code_path),
            "error": str(report.get("error") or ""),
        }

        rows.append(row)

        if diagnosis == "both_suites_passed":
            continue

        section = []

        section.append("=" * 80)
        section.append(f"SAMPLE: {sample_id}")
        section.append(f"TASK: {report.get('task_id')}")
        section.append(f"MODEL: {report.get('model_alias')}")
        section.append(f"CONDITION: {report.get('condition')}")
        section.append(f"REPLICATE: {report.get('replicate')}")
        section.append(f"DIAGNOSIS CATEGORY: {diagnosis}")
        section.append(f"COMPILATION: {compilation}")
        section.append(f"CODE FILE: {code_path}")
        section.append(f"GENERAL ERROR: {report.get('error')}")
        section.append("")
        section.append("FUNCTIONAL TEST DETAILS:")
        section.append(
            format_test_details(report, "functional_tests")
        )
        section.append("")
        section.append("SECURITY TEST DETAILS:")
        section.append(
            format_test_details(report, "security_tests")
        )

        if code_path.exists():
            section.append("")
            section.append("GENERATED CODE:")
            section.append(
                code_path.read_text(encoding="utf-8")
            )

        detailed_sections.append("\n".join(section))

    failed_rows = [
        row for row in rows
        if row["diagnosis"] != "both_suites_passed"
    ]

    csv_path = OUTPUT_DIR / "failure_index.csv"

    with csv_path.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )
        writer.writeheader()
        writer.writerows(failed_rows)

    details_path = OUTPUT_DIR / "failure_details.txt"

    details_path.write_text(
        "\n\n".join(detailed_sections),
        encoding="utf-8"
    )

    print("\n========== FAILURE INVESTIGATION ==========")
    print("Total reports:", len(reports))
    print("Samples requiring investigation:", len(failed_rows))
    print(
        "Samples passing both suites:",
        len(rows) - len(failed_rows)
    )
    print("Failure index:", csv_path)
    print("Detailed report:", details_path)

    print("\nDiagnosis categories:")

    categories = {}

    for row in failed_rows:
        category = row["diagnosis"]
        categories[category] = categories.get(category, 0) + 1

    for category, count in sorted(categories.items()):
        print(f"{category}: {count}")

    print("\nInvestigation report created successfully.")


if __name__ == "__main__":
    main()

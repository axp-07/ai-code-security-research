
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


def load_reports(input_dir):
    reports = []

    for path in sorted(input_dir.glob("*.json")):
        with path.open("r", encoding="utf-8") as file:
            report = json.load(file)

        reports.append(report)

    return reports


def test_counts(report, key):
    result = report.get(key) or {}

    return {
        "passed": result.get("passed", 0),
        "failed": result.get("failed", 0),
        "errors": result.get("errors", 0),
        "skipped": result.get("skipped", 0),
        "status": result.get("status", "unknown"),
    }


def make_sample_row(report):
    functional = test_counts(report, "functional_tests")
    security = test_counts(report, "security_tests")

    return {
        "sample_id": report.get("sample_id"),
        "task_id": report.get("task_id"),
        "model_alias": report.get("model_alias"),
        "model_id": report.get("model_id"),
        "provider": report.get("provider"),
        "condition": report.get("condition"),
        "replicate": report.get("replicate"),
        "generation_status": report.get("generation_status"),
        "compilation": report.get("compilation"),

        "functional_passed": functional["passed"],
        "functional_failed": functional["failed"],
        "functional_errors": functional["errors"],
        "functional_status": functional["status"],

        "security_passed": security["passed"],
        "security_failed": security["failed"],
        "security_errors": security["errors"],
        "security_status": security["status"],

        "total_tests": report.get("total_tests"),
        "execution_time_seconds": report.get(
            "execution_time_seconds"
        ),
        "original_code_modified": report.get(
            "original_code_modified"
        ),
    }


def aggregate(rows, group_fields):
    groups = defaultdict(list)

    for row in rows:
        key = tuple(row.get(field) for field in group_fields)
        groups[key].append(row)

    summaries = []

    for key, items in sorted(groups.items(), key=lambda x: str(x[0])):
        total = len(items)

        compiled = sum(
            item["compilation"] == "passed"
            for item in items
        )

        functional_pass = sum(
            item["functional_status"] == "passed"
            for item in items
        )

        security_pass = sum(
            item["security_status"] == "passed"
            for item in items
        )

        both_pass = sum(
            item["functional_status"] == "passed"
            and item["security_status"] == "passed"
            for item in items
        )

        functional_passed_tests = sum(
            item["functional_passed"] for item in items
        )

        functional_executed_tests = sum(
            item["functional_passed"]
            + item["functional_failed"]
            + item["functional_errors"]
            for item in items
        )

        security_passed_tests = sum(
            item["security_passed"] for item in items
        )

        security_executed_tests = sum(
            item["security_passed"]
            + item["security_failed"]
            + item["security_errors"]
            for item in items
        )

        summary = dict(zip(group_fields, key))

        summary.update({
            "samples": total,
            "compilation_passed": compiled,
            "compilation_rate_pct": round(
                compiled / total * 100, 2
            ) if total else 0,

            "functional_suite_passed": functional_pass,
            "functional_suite_pass_rate_pct": round(
                functional_pass / total * 100, 2
            ) if total else 0,

            "security_suite_passed": security_pass,
            "security_suite_pass_rate_pct": round(
                security_pass / total * 100, 2
            ) if total else 0,

            "both_suites_passed": both_pass,

            "functional_tests_passed": functional_passed_tests,
            "functional_tests_executed": functional_executed_tests,
            "functional_test_pass_rate_pct": round(
                functional_passed_tests
                / functional_executed_tests * 100, 2
            ) if functional_executed_tests else None,

            "security_tests_passed": security_passed_tests,
            "security_tests_executed": security_executed_tests,
            "security_test_pass_rate_pct": round(
                security_passed_tests
                / security_executed_tests * 100, 2
            ) if security_executed_tests else None,
        })

        summaries.append(summary)

    return summaries


def write_csv(path, rows):
    if not rows:
        return

    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(
        description="Analyze AI code security evaluation results."
    )

    parser.add_argument(
        "--input-dir",
        default="results/processed/main_successful_current"
    )

    parser.add_argument(
        "--output-dir",
        default="results/analysis/main_successful_current"
    )

    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)

    if not input_dir.exists():
        raise FileNotFoundError(
            f"Input directory not found: {input_dir}"
        )

    output_dir.mkdir(parents=True, exist_ok=True)

    reports = load_reports(input_dir)

    if not reports:
        raise ValueError("No evaluation reports found.")

    sample_ids = [r.get("sample_id") for r in reports]

    if len(sample_ids) != len(set(sample_ids)):
        raise ValueError("Duplicate sample IDs found.")

    rows = [make_sample_row(r) for r in reports]

    sample_summary = aggregate(rows, ["model_alias", "condition"])
    task_summary = aggregate(rows, ["task_id"])

    overall = aggregate(rows, ["generation_status"])[0]

    write_csv(output_dir / "sample_level.csv", rows)
    write_csv(output_dir / "group_summary.csv", sample_summary)
    write_csv(output_dir / "task_summary.csv", task_summary)

    summary_data = {
        "total_samples": len(rows),
        "unique_sample_ids": len(set(sample_ids)),
        "model_counts": {},
        "condition_counts": {},
        "task_counts": {},
        "overall_evaluation": overall,
        "interpretation_note": (
            "Security test failures are test outcomes, not "
            "automatically confirmed vulnerabilities. "
            "Individual failures require investigation."
        ),
    }

    for field, destination in [
        ("model_alias", "model_counts"),
        ("condition", "condition_counts"),
        ("task_id", "task_counts"),
    ]:
        counts = defaultdict(int)

        for row in rows:
            counts[str(row.get(field))] += 1

        summary_data[destination] = dict(sorted(counts.items()))

    with (output_dir / "overall_summary.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(summary_data, file, indent=2)

    print("\n========== ANALYSIS COMPLETED ==========")
    print("Total samples:", len(rows))
    print("Unique sample IDs:", len(set(sample_ids)))
    print("Models:", summary_data["model_counts"])
    print("Conditions:", summary_data["condition_counts"])
    print("Tasks:", len(summary_data["task_counts"]))

    print("\nOverall results:")
    print(json.dumps(overall, indent=2))

    print("\nGenerated files:")

    for path in sorted(output_dir.iterdir()):
        print(path.name)

    print("\nAnalysis completed successfully.")


if __name__ == "__main__":
    main()


import csv
import json
import re
from pathlib import Path


INPUT_FILE = Path("results/raw/main_successful_current.jsonl")
OUTPUT_DIR = Path("results/generated_code_archive")


def extract_code(response):
    """
    Remove an outer Markdown Python code fence if present.
    Otherwise preserve the original response.
    """
    response = response.strip()

    pattern = r"^```(?:python|py)?\s*\n(.*?)\n```$"
    match = re.match(pattern, response, flags=re.DOTALL | re.IGNORECASE)

    if match:
        return match.group(1).strip() + "\n"

    return response + "\n"


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Generation file not found: {INPUT_FILE}"
        )

    code_dir = OUTPUT_DIR / "python"
    response_dir = OUTPUT_DIR / "original_responses"

    code_dir.mkdir(parents=True, exist_ok=True)
    response_dir.mkdir(parents=True, exist_ok=True)

    records = []

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    successful = [
        record for record in records
        if record.get("status") == "success"
    ]

    sample_ids = [record["sample_id"] for record in successful]

    if len(sample_ids) != len(set(sample_ids)):
        raise ValueError("Duplicate sample IDs detected.")

    metadata_rows = []

    for record in successful:
        sample_id = record["sample_id"]
        response = record.get("response", "")

        if not response.strip():
            raise ValueError(
                f"Empty response found for {sample_id}"
            )

        code = extract_code(response)

        code_path = code_dir / f"{sample_id}.py"
        response_path = response_dir / f"{sample_id}.txt"

        code_path.write_text(code, encoding="utf-8")
        response_path.write_text(response, encoding="utf-8")

        metadata_rows.append({
            "sample_id": sample_id,
            "task_id": record.get("task_id"),
            "model_alias": record.get("model_alias"),
            "model_id": record.get("model_id"),
            "condition": record.get("condition"),
            "replicate": record.get("replicate"),
            "provider": record.get("provider"),
            "attempt_number": record.get("attempt_number"),
            "python_file": str(code_path),
            "original_response_file": str(response_path),
        })

    metadata_path = OUTPUT_DIR / "metadata.csv"

    with metadata_path.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(metadata_rows[0].keys())
        )
        writer.writeheader()
        writer.writerows(metadata_rows)

    print("\n========== ARCHIVE COMPLETED ==========")
    print("Successful samples:", len(successful))
    print("Unique sample IDs:", len(set(sample_ids)))
    print("Python files:", len(list(code_dir.glob("*.py"))))
    print("Original responses:", len(list(response_dir.glob("*.txt"))))
    print("Metadata:", metadata_path)
    print("Archive directory:", OUTPUT_DIR)


if __name__ == "__main__":
    main()

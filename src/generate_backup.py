
from __future__ import annotations

import argparse
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parent.parent

TASKS_PATH = ROOT / "dataset" / "tasks.json"
MODELS_PATH = ROOT / "config" / "models.json"

DEFAULT_OUTPUT_PATH = (
    ROOT / "results" / "raw" / "main_generations.jsonl"
)


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def resolve_path(path: Path) -> Path:
    if path.is_absolute():
        return path

    return ROOT / path


def load_existing_records(
    output_path: Path,
) -> tuple[set[str], dict[str, int]]:
    successful_ids = set()
    attempt_counts = {}

    if not output_path.exists():
        return successful_ids, attempt_counts

    with output_path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()

            if not line:
                continue

            try:
                record = json.loads(line)
                sample_id = record["sample_id"]

                attempt_counts[sample_id] = (
                    attempt_counts.get(sample_id, 0) + 1
                )

                if (
                    record.get("status") == "success"
                    and isinstance(record.get("response"), str)
                    and record["response"].strip()
                ):
                    successful_ids.add(sample_id)

            except (json.JSONDecodeError, KeyError, TypeError):
                print(
                    f"WARNING: Ignoring invalid record "
                    f"at line {line_number}."
                )

    return successful_ids, attempt_counts


def append_record(record: dict, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("a", encoding="utf-8") as handle:
        handle.write(
            json.dumps(record, ensure_ascii=False) + "\n"
        )


def call_model(
    model: dict,
    prompt: str,
    generation: dict,
) -> tuple[str, dict]:

    api_key = os.getenv(model["api_key_env"])

    if not api_key:
        raise RuntimeError(
            f'Missing environment variable: {model["api_key_env"]}'
        )

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    if model.get("provider") == "openrouter":
        headers["HTTP-Referer"] = "http://localhost"
        headers["X-Title"] = "AI Code Security Research"

    payload = {
        "model": model["model_id"],
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ],
        "temperature": generation.get("temperature", 0.2),
        "max_tokens": generation.get("max_tokens", 1200),
    }

    response = requests.post(
        model["base_url"],
        headers=headers,
        json=payload,
        timeout=120,
    )

    response.raise_for_status()

    data = response.json()

    content = data["choices"][0]["message"]["content"]

    if isinstance(content, list):
        content = "\n".join(
            item.get("text", "")
            for item in content
            if isinstance(item, dict)
        )

    content = str(content)

    if not content.strip():
        raise RuntimeError("The API returned an empty response.")

    return content, data.get("usage", {})


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Generate and archive AI code samples "
            "for the research experiment."
        )
    )

    parser.add_argument("--task", help="Task ID, for example SQL01")
    parser.add_argument("--model", help="Model alias, for example model_1")

    parser.add_argument(
        "--condition",
        choices=["ordinary", "security_aware"],
    )

    parser.add_argument(
        "--replicate",
        type=int,
        choices=[1, 2],
    )

    parser.add_argument(
        "--all",
        action="store_true",
        help="Run all planned generations.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help="Output JSONL file. Defaults to the main experiment file.",
    )

    parser.add_argument(
        "--pause",
        type=float,
        default=2.0,
        help="Seconds between API calls.",
    )

    args = parser.parse_args()

    load_dotenv(ROOT / ".env")

    if not TASKS_PATH.exists():
        raise SystemExit("Missing dataset/tasks.json.")

    if not MODELS_PATH.exists():
        raise SystemExit(
            "Missing config/models.json. Copy "
            "config/models.example.json to config/models.json "
            "and insert exact model IDs first."
        )

    if args.all and any(
        value is not None
        for value in (args.task, args.condition, args.replicate)
    ):
        parser.error(
            "When using --all, do not specify --task, "
            "--condition or --replicate."
        )

    if not args.all and not all(
        [
            args.task,
            args.model,
            args.condition,
            args.replicate,
        ]
    ):
        parser.error(
            "Use --all, or provide --task, --model, "
            "--condition and --replicate."
        )

    output_path = resolve_path(args.output)

    if output_path == (
        ROOT / "results" / "raw" / "generations.jsonl"
    ):
        print(
            "\nWARNING: You selected the legacy generation file, "
            "which contains pilot data.\n"
        )

    task_data = load_json(TASKS_PATH)
    model_data = load_json(MODELS_PATH)

    models = model_data["models"]
    generation = model_data.get("generation", {})

    if args.model:
        selected_models = [
            model
            for model in models
            if model["alias"] == args.model
        ]

        if not selected_models:
            raise SystemExit(
                f"Unknown model alias: {args.model}"
            )

    else:
        selected_models = models

    successful_ids, attempt_counts = load_existing_records(
        output_path
    )

    print("\n========== GENERATION STATUS ==========")
    print(f"Output file: {output_path}")
    print(f"Previously successful samples: {len(successful_ids)}")
    print(f"Previously attempted samples: {len(attempt_counts)}")
    print("Failed samples can be retried.")
    print("=======================================\n")

    if args.all:
        plan = [
            (task, model, condition, replicate)
            for task in task_data
            for model in selected_models
            for condition in ["ordinary", "security_aware"]
            for replicate in [1, 2]
        ]

    else:
        selected_task = next(
            (
                task
                for task in task_data
                if task["task_id"] == args.task
            ),
            None,
        )

        selected_model = next(
            (
                model
                for model in models
                if model["alias"] == args.model
            ),
            None,
        )

        if selected_task is None:
            raise SystemExit(f"Unknown task ID: {args.task}")

        if selected_model is None:
            raise SystemExit(f"Unknown model alias: {args.model}")

        plan = [
            (
                selected_task,
                selected_model,
                args.condition,
                args.replicate,
            )
        ]

    for task, model, condition, replicate in plan:

        if "REPLACE_WITH" in model.get("model_id", ""):
            raise SystemExit(
                f'Model ID for {model["alias"]} is still a placeholder.'
            )

        sample_id = (
            f'{task["task_id"]}-{model["alias"]}-'
            f'{condition}-R{replicate}'
        )

        if sample_id in successful_ids:
            print(f"SKIP (already successful): {sample_id}")
            continue

        prompt = (
            task["ordinary_prompt"]
            if condition == "ordinary"
            else task["security_aware_prompt"]
        )

        attempt_number = attempt_counts.get(sample_id, 0) + 1

        print(
            f"\nGenerating {sample_id} "
            f"(attempt {attempt_number}) ..."
        )

        record = {
            "sample_id": sample_id,
            "attempt_number": attempt_number,
            "task_id": task["task_id"],
            "category": task["category"],
            "cwe": task["cwe"],
            "model_alias": model["alias"],
            "provider": model["provider"],
            "model_id": model["model_id"],
            "condition": condition,
            "replicate": replicate,
            "temperature": generation.get("temperature", 0.2),
            "max_tokens": generation.get("max_tokens", 1200),
            "prompt": prompt,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }

        try:
            content, usage = call_model(
                model,
                prompt,
                generation,
            )

            record["response"] = content
            record["usage"] = usage
            record["status"] = "success"

            successful_ids.add(sample_id)

            print(
                f"  SUCCESS: Saved response "
                f"({len(content)} characters)."
            )

        except Exception as exc:

            record["response"] = None
            record["status"] = "error"
            record["error"] = (
                f"{type(exc).__name__}: {exc}"
            )

            print(f"  ERROR: {record['error']}")
            print("  This sample can be retried.")

        append_record(record, output_path)

        attempt_counts[sample_id] = attempt_number

        time.sleep(max(0.0, args.pause))

    print("\n========== GENERATION FINISHED ==========")
    print(f"Successful sample IDs: {len(successful_ids)}")
    print(f"Recorded sample IDs: {len(attempt_counts)}")
    print(f"Output file: {output_path}")
    print("==========================================")


if __name__ == "__main__":
    main()

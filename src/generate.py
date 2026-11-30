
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

TRANSIENT_STATUS_CODES = {408, 429, 500, 502, 503, 504}


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def resolve_path(path: Path) -> Path:
    if path.is_absolute():
        return path
    return ROOT / path


def extract_message_content(data: dict) -> str:
    """Extract usable text from an OpenAI-compatible response."""

    choices = data.get("choices")

    if not isinstance(choices, list) or not choices:
        raise RuntimeError(
            "API response did not contain any choices."
        )

    message = choices[0].get("message", {})

    if not isinstance(message, dict):
        raise RuntimeError("API returned an invalid message object.")

    content = message.get("content")

    if isinstance(content, str):
        result = content

    elif isinstance(content, list):
        parts = []

        for item in content:
            if isinstance(item, dict):
                text = item.get("text")
                if isinstance(text, str):
                    parts.append(text)

        result = "\n".join(parts)

    else:
        result = ""

    if not result.strip():
        finish_reason = choices[0].get("finish_reason")
        reasoning_present = bool(message.get("reasoning"))

        raise RuntimeError(
            "API returned no usable message content. "
            f"Finish reason: {finish_reason}. "
            f"Reasoning present: {reasoning_present}."
        )

    return result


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

    try:
        response = requests.post(
            model["base_url"],
            headers=headers,
            json=payload,
            timeout=120,
        )

    except requests.RequestException as exc:
        raise RuntimeError(
            f"Network request failed: {type(exc).__name__}: {exc}"
        ) from exc

    if response.status_code != 200:
        error_body = response.text[:1000]

        if response.status_code in TRANSIENT_STATUS_CODES:
            category = "Temporary provider or rate-limit error"
        elif response.status_code in {401, 403}:
            category = "Authentication or permission error"
        elif response.status_code == 404:
            category = "Endpoint or model not found"
        else:
            category = "Provider request failed"

        raise RuntimeError(
            f"{category}. HTTP {response.status_code}. "
            f"Response: {error_body}"
        )

    try:
        data = response.json()
    except ValueError as exc:
        raise RuntimeError(
            "Provider returned invalid JSON."
        ) from exc

    content = extract_message_content(data)

    return content, data.get("usage", {})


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


def test_providers(models: list, generation: dict) -> None:
    """Test API connectivity without saving experimental records."""

    test_prompt = "Reply with exactly: PROVIDER_TEST_OK"

    test_generation = {
        "temperature": 0,
        "max_tokens": 100,
    }

    print("\n========== PROVIDER CONNECTIVITY TEST ==========")

    for model in models:
        print(
            f"\nTesting {model['alias']} "
            f"({model['provider']})"
        )
        print(f"Model ID: {model['model_id']}")

        try:
            content, usage = call_model(
                model,
                test_prompt,
                test_generation,
            )

            print("STATUS: SUCCESS")
            print("Response:", content[:300])
            print("Usage:", usage)

        except Exception as exc:
            print("STATUS: FAILED")
            print(f"Error: {type(exc).__name__}: {exc}")

    print("\n========== TEST COMPLETED ==========")
    print("No experimental records were written.")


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
        "--test-providers",
        action="store_true",
        help="Test all configured providers without saving records.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help="Output JSONL file.",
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
        raise SystemExit("Missing config/models.json.")

    task_data = load_json(TASKS_PATH)
    model_data = load_json(MODELS_PATH)

    models = model_data["models"]
    generation = model_data.get("generation", {})

    if args.test_providers:
        if args.all or args.task or args.condition or args.replicate:
            parser.error(
                "Provider testing cannot be combined with "
                "experimental generation arguments."
            )

        test_providers(models, generation)
        return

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
        parser.error(
            "The legacy generation file is protected. "
            "Choose a separate output file."
        )

    if args.model:
        selected_models = [
            model for model in models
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
                task for task in task_data
                if task["task_id"] == args.task
            ),
            None,
        )

        selected_model = selected_models[0]

        if selected_task is None:
            raise SystemExit(f"Unknown task ID: {args.task}")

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
                f"SUCCESS: Saved response "
                f"({len(content)} characters)."
            )

        except Exception as exc:

            record["response"] = None
            record["status"] = "error"
            record["error"] = (
                f"{type(exc).__name__}: {exc}"
            )

            print(f"ERROR: {record['error']}")
            print("This sample can be retried.")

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

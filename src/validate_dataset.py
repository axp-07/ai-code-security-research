import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
tasks = json.loads((ROOT / "dataset" / "tasks.json").read_text(encoding="utf-8"))

assert len(tasks) == 10, f"Expected 10 tasks, found {len(tasks)}"
assert sum(t["category"] == "SQL injection" for t in tasks) == 5
assert sum(t["category"] == "Path traversal" for t in tasks) == 5

for task in tasks:
    assert task["ordinary_prompt"]
    assert task["security_aware_prompt"].startswith(task["ordinary_prompt"])
    assert task["security_addendum"]
    assert len(task["test_plan"]) >= 4

planned_samples = len(tasks) * 3 * 2 * 2
assert planned_samples == 120

print("Dataset validation passed.")
print(f"Tasks: {len(tasks)}")
print(f"Planned generations: {planned_samples}")
print("Prompt pairs and test plans are present.")

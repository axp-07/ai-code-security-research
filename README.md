# AI Code Security Research

Research project: evaluating the impact of security-aware prompting on the functional correctness and experimentally verified security of AI-generated Python code.

## Current experimental design

- 10 predefined Python tasks
- 5 SQL injection tasks (CWE-89)
- 5 path traversal tasks (CWE-22)
- 3 selected LLMs
- 2 prompt conditions: ordinary and security-aware
- 2 independent generations per condition
- 120 planned code samples

## Important research controls

1. Freeze the task prompts before collecting experimental outputs.
2. Use the same task wording for all models.
3. The security-aware prompt is the ordinary prompt plus a clearly specified security requirement.
4. Do not repair or regenerate failed model outputs after seeing test results.
5. Preserve every raw response.
6. Record exact model IDs, provider, date, temperature and token settings.
7. Treat scanner alerts as leads, not proof. Confirm security outcomes with controlled tests and manual review.
8. Run generated code only in an isolated environment without sensitive files or network access.

## Windows 11 setup

Open PowerShell in this folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
Copy-Item config\models.example.json config\models.json
```

Add API keys to `.env` and exact model identifiers to `config/models.json`. Never share `.env` or commit it to Git.

## Validate the dataset

```powershell
python src/validate_dataset.py
```

## Generate one pilot sample

After API credentials and model IDs are configured:

```powershell
python src/generate.py --task SQL01 --model model_1 --condition ordinary --replicate 1
```

## Generate the full planned dataset

```powershell
python src/generate.py --all
```

The script skips sample IDs already present in `results/raw/generations.jsonl`. API failures are recorded and must be reviewed before treating the dataset as complete. Do not silently replace failed calls; document any reruns.

## Project contents

- `dataset/tasks.json`: full task specifications and paired prompts.
- `dataset/task_catalogue.csv`: readable task summary.
- `dataset/sample_manifest.csv`: planned 120 sample IDs.
- `config/models.example.json`: provider configuration template.
- `src/generate.py`: API generation and raw-response archiving.
- `src/validate_dataset.py`: checks dataset consistency.
- `tests/`: reserved for the frozen functional and security test suites.
- `results/`: raw outputs and later analysis.

## Research caution

A passing test suite does not prove code is completely secure. The study only evaluates the defined behaviours and the two selected vulnerability categories.

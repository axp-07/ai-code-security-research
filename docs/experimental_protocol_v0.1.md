# Experimental Protocol — Version 0.1

## Research question
How does adding explicit security requirements to programming prompts affect the functional correctness and experimentally verified security of AI-generated Python code?

## Factors
- Model: three fixed model IDs, recorded before data collection.
- Prompt condition: ordinary versus security-aware.
- Task: ten frozen task specifications.
- Replicate: two independent generations.

## Unit of analysis
One generated code response for one task, model, prompt condition and replicate.

## Planned sample count
10 tasks × 3 models × 2 conditions × 2 replicates = 120 responses.

## Primary outcomes
- Functional pass/fail based on frozen Pytest tests.
- Confirmed vulnerability present/absent based on controlled security tests and manual review.

## Secondary outcomes
- Static-analysis alerts by tool and rule.
- Agreement between static alerts and confirmed vulnerabilities.
- Output validity and API failure rate.

## Security validation principles
- Use temporary test databases and temporary directory trees.
- Use harmless sentinel files as traversal targets.
- Never use real credentials or production databases.
- Do not run generated code on the host with access to personal files.
- Static analysis findings are not counted as confirmed vulnerabilities without verification.

## Reproducibility controls
- Record exact provider and model identifier.
- Record generation date, temperature, maximum output tokens and prompt text.
- Preserve original responses unchanged.
- Use identical prompts and test fixtures across models.
- Do not manually repair outputs before evaluation.
- Freeze tests before inspecting model outputs where practical.

## Important design note
The two generations per cell are repeated stochastic samples, not 120 independent tasks. Statistical analysis must account for pairing by task and model and the small number of task scenarios. Report descriptive results and uncertainty; avoid overstating generalisability.

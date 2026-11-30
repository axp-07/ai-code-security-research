# Experimental Protocol: Version 0.2

## Research question

How does adding explicit security requirements to programming prompts affect the functional correctness and experimentally verified security of AI generated Python code?

## 1. Experimental design

The experiment uses a controlled comparison of two prompt conditions across ten Python programming tasks and three selected language models.

The experimental factors are:

1. Model: three fixed model identifiers.
2. Prompt condition: ordinary and security aware.
3. Task: ten predefined Python programming tasks.
4. Replicate: two independent generations per experimental cell.

The security aware prompt condition consists of the original task prompt supplemented with explicit security requirements. The ordinary condition uses the original task prompt without the security addendum.

## 2. Unit of analysis

One generated code response for one task, one model, one prompt condition and one replicate.

## 3. Planned sample count

The planned main dataset consists of:

10 tasks x 3 models x 2 conditions x 2 replicates = 120 responses.

The main dataset will be collected separately from pilot data.

## 4. Primary outcomes

### Functional correctness

Each generated response will be assessed using the frozen functional test suite. Functional correctness will be recorded as a pass or fail.

### Experimentally verified security

Each generated response will be assessed using the frozen security test suite and manual review where necessary. Vulnerability presence or absence will be determined using the defined controlled test scenarios.

Automated security test outcomes alone will not be treated as definitive evidence without appropriate interpretation.

## 5. Secondary outcomes

The following outcomes will also be recorded:

1. Static analysis alerts by tool and rule.
2. Agreement between static analysis alerts and experimentally confirmed vulnerabilities.
3. Compilation and output validity.
4. API failure rate.
5. Execution and evaluation results.

## 6. Security validation principles

1. Use temporary test databases and temporary directory structures.
2. Use harmless sentinel files as traversal targets.
3. Never use real credentials or production databases.
4. Execute generated code inside an appropriately restricted environment.
5. Do not expose the execution environment to personal files or unnecessary network access.
6. Static analysis findings are not considered confirmed vulnerabilities without verification.

## 7. Reproducibility controls

1. Record the exact provider and model identifier.
2. Record generation date and time.
3. Record temperature and maximum output tokens.
4. Preserve the complete prompt used for each generation.
5. Preserve original model responses unchanged.
6. Use identical task specifications and test fixtures across models.
7. Do not manually repair generated code before evaluation.
8. Preserve raw generation records and processed evaluation records.
9. Freeze the task specifications, prompts and test suites before main data collection.

## 8. Pilot data policy

Pilot responses were collected during the development and validation of the experimental infrastructure.

The pilot responses are preserved separately and excluded from the primary experimental dataset and primary statistical analysis.

Pilot data may be used to document the development and validation of the experimental pipeline, but will not be combined with main experimental responses.

The main dataset will use a separate raw output file and a separate processed results directory.

## 9. Data organization

Main raw generation records:

results/raw/main_generations.jsonl

Main processed evaluation records:

results/processed/main/

Pilot records remain in their existing pilot directories and are not merged into the main dataset.

Reference validation records are also excluded from the main experimental dataset.

## 10. Statistical considerations

The experiment contains repeated generations across tasks, models and prompt conditions.

The 120 responses will not be treated as 120 independent programming tasks.

Results will be analyzed with consideration of task and model pairing, repeated samples and the limited number of programming scenarios.

Descriptive statistics and appropriate uncertainty estimates will be reported. Conclusions will not be generalized beyond the scope supported by the experimental design.

## 11. Changes from Protocol v0.1

Version 0.2 clarifies the separation of pilot data from the main dataset, specifies the main data output locations, strengthens the execution isolation requirements and formalizes the data organization policy.

The original ten tasks, three model design, two prompt conditions, two replicates, planned sample count, generation settings and primary outcome definitions remain unchanged.

Version 0.1 is preserved as the original protocol document.
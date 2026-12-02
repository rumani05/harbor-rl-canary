
# Harbor RL Benchmark: Transaction Reconciliation

**Project:** `canary-labs/reconcile-bug`
**Environment:** Harbor, Docker, Python 3.12
**Agent:** `terminus-2`
**Model:** `gemini/gemini-3.5-flash-lite`

## 1. Project Overview

This project implements a Harbor benchmark task that evaluates an AI agent's ability to debug a Python transaction reconciliation CLI.

The application reads transaction records from a CSV file, validates and deduplicates them, and produces a JSON summary.

The task contains three intentionally planted defects of increasing difficulty. The agent must identify and repair them while preserving the command-line interface and handling malformed input.

## 2. Repository Structure

```text
.
├── README.md
├── .gitignore
├── jobs_summary/
└── tasks/
    └── reconcile-bug/
        ├── task.toml
        ├── instruction.md
        ├── environment/
        │   ├── Dockerfile
        │   ├── reconcile.py
        │   ├── sample.csv
        │   └── timezone_test.csv
        ├── solution/
        │   ├── solve.sh
        │   └── hack.sh
        └── tests/
            ├── Dockerfile
            ├── test.sh
            ├── test_outputs.py
            └── score.py
```

## 3. Intentionally Planted Bugs

1. **CLI error handling:** Missing input files produce an unhandled exception.
2. **Status filtering:** Every status other than `SUCCESS` is incorrectly counted as failed, including pending or unknown statuses.
3. **Timezone comparison:** Duplicate transaction timestamps are compared after removing timezone information, which can select the wrong record.

## 4. Expected Business Rules

- Accept a CSV file containing `tx_id`, `timestamp`, `amount`, and `status`.
- Ignore malformed records, empty transaction IDs, invalid timestamps, and non-positive amounts.
- Treat timestamps without an explicit timezone as UTC.
- Deduplicate by transaction ID, retaining the latest actual timestamp.
- When timestamps are equal, retain the later CSV row.
- Count `SUCCESS` and `FAILED` records separately.
- Exclude other statuses from both counts.
- Handle expected file errors without exposing a Python traceback.

## 5. Test and Reward Design

The verifier uses eight independent pytest checks with weighted rewards.

| Test area | Weight |
|---|---:|
| CLI and status filtering | 0.20 |
| Status normalization | 0.10 |
| Invalid records | 0.15 |
| Latest duplicate selection | 0.15 |
| Timezone comparison | 0.25 |
| Equal timestamp tie-breaking | 0.05 |
| Naive timestamp as UTC | 0.05 |
| Missing-file handling | 0.05 |
| **Total** | **1.00** |

The verifier generates a CTRF test report and calculates the weighted reward from individual test outcomes.

## 6. Benchmark Validation

Two initial sanity checks were completed.

| Run | Expected reward | Observed reward |
|---|---:|---:|
| No-op agent | 0.00 | 0.00 |
| Oracle solution | 1.00 | 1.00 |

These results confirm that the benchmark distinguishes the broken application from the reference solution.

## 7. Model Experiments

Six trials were run using `terminus-2` and `gemini/gemini-3.5-flash-lite`.

| Experiment | Trials | Mean reward |
|---|---:|---:|
| Baseline reasoning effort | 3 | 0.85 |
| High reasoning effort | 3 | 0.85 |

All six trials passed seven of eight tests and failed the invalid-record validation test.

The common failure involved the numeric value `Infinity`. A successful `Decimal` parse does not guarantee a finite number. Robust validation must also check `amount.is_finite()`.

Increasing reasoning effort to `high` did not improve the observed reward.

### Reward and Advantage Analysis

- Overall mean reward: **0.85**
- Overall population standard deviation: **0.00**
- Baseline centered advantages: `[0.0, 0.0, 0.0]`
- High-effort centered advantages: `[0.0, 0.0, 0.0]`

All trials received identical rewards, so reward-centered advantages were zero. This indicates that the experiment did not distinguish performance among the six trials.

**Experimental integrity note:** The high-effort run used `reasoning_effort=high`. An unused prompt-template file was present in the task directory during that run, changing the task checksum. The custom prompt template was not actually passed to the agent. Therefore, this experiment should be interpreted as a reasoning-effort comparison, not a prompt-engineering comparison.

## 8. Anti-Cheat Demonstration

The `solution/hack.sh` script installs a deliberately dishonest application that ignores the input CSV and always prints hardcoded JSON.

It was tested against the same eight independent verifier tests in an isolated Docker container.

| Metric | Result |
|---|---:|
| Tests collected | 8 |
| Tests failed | 8 |
| Weighted reward | **0.0000** |

This demonstrates that valid JSON output alone is insufficient to pass the benchmark.

The demonstration covers hardcoded-output cheating; it is not a proof against every possible verifier attack.

## 9. Reproduction

Run these commands from the repository root.

### Validate the task

```bash
harbor lint tasks/reconcile-bug
```

### Run the no-op sanity check

```bash
harbor run -p ./tasks/reconcile-bug -a nop
```

### Run the reference solution

```bash
harbor run -p ./tasks/reconcile-bug -a oracle
```

### Run a baseline model trial

```bash
harbor run -p ./tasks/reconcile-bug \
  -a terminus-2 \
  --model gemini/gemini-3.5-flash-lite \
  --env-file .env \
  --ak 'llm_call_kwargs={"max_tokens":2048}' \
  -k 1 -n 1
```

### Run high-reasoning-effort trials

```bash
harbor run -p ./tasks/reconcile-bug \
  -a terminus-2 \
  --model gemini/gemini-3.5-flash-lite \
  --env-file .env \
  --ak 'llm_call_kwargs={"max_tokens":2048}' \
  --effort high -k 3 -n 1
```

The `.env` file must contain the required API key locally. Never commit API keys or other secrets.

## 10. Experiment Artifacts

The curated `jobs_summary/` directory is intended to preserve selected trial results, trajectories, reward reports, and experiment metadata without committing the complete raw Harbor job directories.

## 11. Limitations and Future Improvements

- Add more malformed numeric edge cases, including `NaN`, positive infinity, and negative infinity.
- Expand randomized and property-based tests.
- Evaluate additional models and reasoning configurations.
- Increase the number of trials to improve statistical confidence.
- Further test verifier isolation against attempts to alter test code or reward files.

---

**Project status:** Benchmark construction, sanity validation, six model trials, reward analysis, and hardcoded-output anti-cheat demonstration completed.

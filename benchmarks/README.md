# Benchmarks

Accuracy, performance and test snapshots used to review changes to
`licence-normaliser` against a frozen baseline (commit `c400d99`).
This folder is not inside `src/`, so it does not ship in the wheel.
Standard library only.

## Layout

```text
benchmarks/
  README.md              this file
  build_corpus.py        builds corpus/generated.json (ran ONCE, at c400d99)
  corpus/
    generated.json       frozen inputs (16,287), never regenerated
    curated.txt          hand-written real-world inputs (append only)
  run.py                 accuracy + performance + tests -> results folder
  compare.py             compares two results folders, applies the rules
  baseline/              IMMUTABLE: three runs of c400d99 + merged files
  results/<NN>-<label>/  one folder per step
  REVIEW_LOG.md          every flag, expected/unexpected change, failing test
```

## Running

From the repository root:

```sh
# Once, at c400d99 (already done; do not rerun):
uv run python benchmarks/build_corpus.py
uv run python benchmarks/run.py --label baseline --runs 3

# After every change:
uv run python benchmarks/run.py --label 01-cc-international-aliases
uv run python benchmarks/compare.py baseline results/01-cc-international-aliases --step 1
uv run python benchmarks/compare.py results/00-prev results/01-cc-international-aliases --step 1 --incremental
```

Each `run.py` call adds a `run-<k>` sub-folder and rewrites the merged
top-level files (`env.json`, `accuracy.json.gz`, `perf.json`, `tests.json`).
Running the same label twice records a confirmation run; the merged value
is the median of the run medians.

## What is measured

Accuracy: for every corpus input, the 6-tuple
`[key, licence.key, family.key, jurisdiction, scope, strict_ok]`, plus the
aggregates `family_unknown`, `strict_fail` and `distinct_keys`.

Performance: `time.perf_counter`, warm-up first, 7 repeats, median (min/max
kept). `import_ms` is measured inside 5 fresh subprocesses (interpreter
start-up excluded). The `ITERATIONS` table in `run.py` sets the loop size
per metric; it is sized so that the spread of the medians across the three
baseline runs stays below 10%.

Tests: the full suite (configured `testpaths`, including the doc tests in
`*.md` / `*.rst`) with `--junitxml`; per-test outcome and totals.

## Comparison rules

- Performance: a metric more than ±30% away from the baseline is
  **FLAGGED** (faster too). Rerun once to rule out noise; record both runs.
- Accuracy: every input whose 6-tuple changed is listed and classified as
  `EXPECTED (step N)` or `UNEXPECTED` using the per-step rules in
  `compare.py`. Any `UNEXPECTED` change flags the step. An aggregate moving
  by more than 30% is **FLAGGED** even if every change is expected.
- Tests: every old test whose outcome changed is `EXPECTED (step N)` or
  `UNEXPECTED`. An `UNEXPECTED` old-test change means STOP (exit status 2).
  New tests must all pass.
- Compare cumulatively against `baseline/` and incrementally against the
  previous step. Append both outputs to `REVIEW_LOG.md`.
- Flagged steps are committed with `[REVIEW]` at the start of the subject.

Never overwrite `baseline/`. On a different machine, record a new baseline
of `c400d99` in `baseline-<host>/` and compare against that.

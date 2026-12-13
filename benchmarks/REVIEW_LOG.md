# Review log: licence-normaliser review fixes (round 1)

Base commit: `c400d99`. Work branch: `fix/review-round-1`.
Machine: Apple M3 Max, macOS, CPython 3.12.11 (see `baseline/env.json`).

## Step 00 — Benchmark harness and baseline   STATUS: OK

- Corpus: `corpus/generated.json` built once at `c400d99`: **16,287**
  inputs (matches the expected count). `corpus/curated.txt`: 34 inputs.
  Combined, de-duplicated: 16,299 inputs.
- Baseline: three runs of `run.py --label baseline` (`baseline/run-1..3`);
  merged value = median of the three medians.
- First attempt: `cached_hit_us` cross-run spread 9.8% (under 10% but with
  no margin). Raised iterations (`cached_hit_us` 10,000 → 50,000;
  `alias_hit_us` and `registry_hit_us` 2,000 → 5,000) and rebuilt the
  baseline. Largest spread now 4.5%.
- Accuracy snapshots are stored gzip-compressed (`accuracy.json.gz`):
  uncompressed they are ~1.6 MB, above the repository's 1 MB
  `check-added-large-files` pre-commit limit.
- `import_ms` is timed inside each subprocess (interpreter start-up
  excluded), 5 runs after one warm-up.
- Tests: 794 passed (matches the expected baseline).

### Baseline aggregates

| aggregate | value |
| --- | ---: |
| inputs | 16,299 |
| family_unknown | 12,129 |
| strict_fail | 12,129 |
| distinct_keys | 3,665 |

### Baseline performance (median of three medians)

| metric | median | cross-run spread |
| --- | ---: | ---: |
| import_ms | 23.377 | 1.7% |
| construct_ms | 12.478 | 2.1% |
| memory_construct_kib | 3583.898 | 0.0% |
| cached_hit_us | 0.791 | 4.5% |
| alias_hit_us | 3.237 | 3.6% |
| registry_hit_us | 3.068 | 2.7% |
| url_hit_us | 4.487 | 0.9% |
| cc_jurisdiction_url_us | 4.938 | 1.7% |
| prose_hit_us | 46.933 | 0.4% |
| prose_miss_long_us | 2443.407 | 1.2% |
| unknown_short_us | 16.332 | 1.9% |
| trace_call_us | 48.629 | 1.0% |
| batch_corpus_ms | 0.300 | 0.9% |

### Notes

- `env.json` records the commit as `git describe --tags --always --long`
  (e.g. `0.6.1-6-gc400d99782a8`). A bare hex hash trips the repository's
  `detect-secrets` pre-commit hook (Hex High Entropy String). The baseline
  `env.json` files were rewritten to this format once, before commit #0;
  no measured value was touched.
- New Markdown files (`README.md`, this log) contain no `name=test_*`
  blocks; the collected test count is unchanged (794).

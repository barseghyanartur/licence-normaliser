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

Convention: a step's commit sha is filled into its heading by the next
step's commit (a commit cannot contain its own sha).

## Step 01 — Remove wrong "International" aliases from IGO entries   (commit pending)   STATUS: OK

Change: deleted lines 332, 333, 665 and 666 of `data/aliases/aliases.json`
(the four "International" alias strings inside the `cc by 4.0-igo` and
`cc by-nc-nd 3.0 igo` entries). Nothing else.

New tests (`test_review_aliases.py`), run before the fix: the 4 title tests
and the duplicate-alias guard FAILED (the guard reported exactly the 4
strings); the 3 IGO tests passed. After the fix: 8/8 pass.

### Performance (vs baseline / vs previous)

No flags. Previous step = baseline, so both comparisons are the same.

### Accuracy changes  (13 expected, 0 unexpected)

The 12 predicted changes (4 aliases × lower/UPPER/Title from the generated
corpus) plus one curated input, `Creative Commons
Attribution-NonCommercial-NoDerivatives 3.0 International` (mixed case,
not one of the three generated casings; same alias, same move). All other
IGO aliases and IGO URLs are unchanged.

### Old tests changed  (expected 0 / unexpected 0)

### Notes / decisions needing the maintainer

- `scripts/sort_aliases.py --check` fails, but it **already fails at
  `c400d99`** with the same message (`First out-of-order key at position
  20: 'cc by igo'`). Pre-existing; not re-sorted here (Step 1 says
  "nothing else"; re-sorting would rewrite most of the file).
- The `cc-by-4.0-igo` key remains (CC never published a 4.0 IGO licence).
  Removing it would remove coverage (forbidden by `AGENTS.md`) and
  `test_integration.py:214` pins it. Decision for the maintainer.
- Harness: `compare.py` now prints changes as Markdown tables (long list
  lines broke the repository's markdownlint line-length rule). Output
  content is unchanged.

### compare.py output

**`baseline` → `01-cc-international-aliases`** (cumulative, rules of steps [1])

**Performance** (median; ±30% flags)

| metric | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| import_ms | 23.377 | 23.398 | +0.1 | ok |
| construct_ms | 12.478 | 12.233 | -2.0 | ok |
| memory_construct_kib | 3583.898 | 3584.117 | +0.0 | ok |
| cached_hit_us | 0.791 | 0.767 | -3.1 | ok |
| alias_hit_us | 3.237 | 3.103 | -4.2 | ok |
| registry_hit_us | 3.068 | 2.967 | -3.3 | ok |
| url_hit_us | 4.487 | 4.341 | -3.2 | ok |
| cc_jurisdiction_url_us | 4.938 | 4.769 | -3.4 | ok |
| prose_hit_us | 46.933 | 46.162 | -1.6 | ok |
| prose_miss_long_us | 2443.407 | 2381.873 | -2.5 | ok |
| unknown_short_us | 16.332 | 16.296 | -0.2 | ok |
| trace_call_us | 48.629 | 47.414 | -2.5 | ok |
| batch_corpus_ms | 0.300 | 0.294 | -1.9 | ok |

**Accuracy aggregates** (±30% flags)

| aggregate | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| inputs | 16299 | 16299 | +0.0 | ok |
| family_unknown | 12129 | 12129 | +0.0 | ok |
| strict_fail | 12129 | 12129 | +0.0 | ok |
| distinct_keys | 3665 | 3665 | +0.0 | ok |

**Accuracy changes** (13 expected or new, 0 unexpected; expected by step: {'1': 13})

| status | input | before | after |
| --- | --- | --- | --- |
| EXPECTED (step 1) | `CREATIVE COMMONS ATTRIBUTION 4.0 INTERNATIONAL` | ["cc-by-4.0-igo", "cc-by", "cc", null, "igo", true] | ["cc-by-4.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 1) | `CREATIVE COMMONS ATTRIBUTION 4.0 INTERNATIONAL LICENSE` | ["cc-by-4.0-igo", "cc-by", "cc", null, "igo", true] | ["cc-by-4.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 1) | `CREATIVE COMMONS ATTRIBUTION-NONCOMMERCIAL-NODERIVATIVES 3.0 INTERNATIONAL` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 1) | `CREATIVE COMMONS ATTRIBUTION-NONCOMMERCIAL-NODERIVATIVES 3.0 INTERNATIONAL LICENSE` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 1) | `Creative Commons Attribution 4.0 International` | ["cc-by-4.0-igo", "cc-by", "cc", null, "igo", true] | ["cc-by-4.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 1) | `Creative Commons Attribution 4.0 International License` | ["cc-by-4.0-igo", "cc-by", "cc", null, "igo", true] | ["cc-by-4.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 1) | `Creative Commons Attribution-Noncommercial-Noderivatives 3.0 International` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 1) | `Creative Commons Attribution-Noncommercial-Noderivatives 3.0 International License` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 1) | `creative commons attribution 4.0 international` | ["cc-by-4.0-igo", "cc-by", "cc", null, "igo", true] | ["cc-by-4.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 1) | `creative commons attribution 4.0 international license` | ["cc-by-4.0-igo", "cc-by", "cc", null, "igo", true] | ["cc-by-4.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 1) | `creative commons attribution-noncommercial-noderivatives 3.0 international` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 1) | `creative commons attribution-noncommercial-noderivatives 3.0 international license` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 1) | `Creative Commons Attribution-NonCommercial-NoDerivatives 3.0 International` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |

**Tests** base {'passed': 794, 'total': 794} → current {'passed': 802, 'total': 802}

Old tests: 794 passed, 0 not passing; new tests: 8/8 passed

No old test changed outcome.

STATUS: OK

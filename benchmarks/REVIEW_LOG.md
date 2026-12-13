# Review log: licence-normaliser review fixes (round 1)

<!-- markdownlint-configure-file { "MD024": { "siblings_only": true } } -->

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

## Step 01 — Remove wrong "International" aliases from IGO entries   (commit 61a9223)   STATUS: OK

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

## Step 02 — Keep "or later" (`+` / `-or-later`) distinct   (commit 62ce7e9)   STATUS: FLAGGED

Change (`data/aliases/aliases.json` only):

- New entries `agpl-3.0+`, `gpl-2.0+`, `gpl-3.0+` with version keys
  `agpl-3.0-or-later`, `gpl-2.0-or-later`, `gpl-3.0-or-later`
  (names `agpl-3`, `gpl-2`, `gpl-3`, family `copyleft`). The `+` strings were
  removed from the `agpl-3`, `gpl-2` and `gpl-3` entries; the `gpl-3`
  `justification` text was updated to match.
- Existing `lgpl-2.1+` / `lgpl-3.0+` entries now point at
  `lgpl-2.1-or-later` / `lgpl-3.0-or-later`. Their `aliases` (`lgpl 2.1`,
  `lgpl 3.0`) were plain-version forms already present in other entries,
  so they were dropped (keeping them would map them to "or later" and trip
  the Step 1 guard). Their `urls` are the plain GNU licence pages, so they
  were moved to the `lgpl-2` / `lgpl-3` entries: URL resolution is
  unchanged (`lgpl-2.1`, `lgpl-3.0`), covered by new tests.
- `lgpl-2.1-or-later` removed from the `lgpl-2` entry; it now resolves via
  the SPDX registry to `lgpl-2.1-or-later`.
- No third-party file changed. `find_alias_duplicates.py` was not needed.
- Optional sub-commit (`gplv2+`, `gplv3+`, …) **not done**, to keep the
  step minimal; left for the maintainer.

New tests (`test_review_aliases.py`), run before the fix: all 11
"or later" tests FAILED; the 8 plain/`-only` guards passed. After: 27/27
new tests pass, Step 1 guard still passes.

### Performance (vs baseline / vs previous)

No flags (all within ±6%).

### Accuracy changes  (31 expected, 24 unexpected)

- Expected (31): every `+` / `-or-later` GPL, LGPL, AGPL 2.x/3.x input in
  three casings changes key, or (already `*-or-later` via the registry)
  keeps its key and changes `licence.key` to the plain name.
- **UNEXPECTED (24), reason for the flag:** GNU / SPDX `seeAlso` URLs that
  resolve through the **URL stage** to an existing `*-or-later` key, e.g.
  `https://www.gnu.org/licenses/gpl-3.0-standalone.html`,
  `https://www.gnu.org/licenses/agpl.txt`,
  `https://www.gnu.org/licenses/lgpl+gpl-3.0.txt`, the OpenJDK licence URL.
  Their key is unchanged; only `licence.key` moves from `X-or-later` to
  the plain name (`gpl-3`, …). Checked programmatically: all 24 match
  exactly that pattern. It is the same intended hierarchy change as the
  registry case (names are mapped per `version_key`), but the task only
  predicted it for the registry path, so it is reported as UNEXPECTED.
- **Intended hierarchy change needing maintainer review:** every input
  resolving to `*-or-later` now has `licence.key` `gpl-2` / `gpl-3` /
  `lgpl-2.1` / `lgpl-3` / `agpl-3` instead of the version key itself.

### Old tests changed  (expected 7 / unexpected 0)

All 7 are the predicted ones; they encode the old behaviour and were not
edited: `test_aliases.py` cases `gpl-3.0+`, `gpl-2.0+`, `agpl-3.0+`,
`lgpl-2.1+`, `lgpl-3.0+` (lines 29–35) and `test_integration.py` case
`gpl-3.0+` (line 59; parametrized twice, trace False/True).

### Notes / decisions needing the maintainer

- Plain deprecated IDs (`GPL-2.0` → `gpl-2.0`, `LGPL-2.1` → `lgpl-2.1`)
  and `lgpl-2.1-only` → `lgpl-2.1` are untouched (pinned by
  `test_alias_expansion.py:277-278`, `test_integration.py:68,72`). Should
  they map to `-only` keys?
- Is the `licence.key` change for `*-or-later` inputs acceptable (both the
  registry and the URL paths)?
- Harness: Step 2's input rule in `compare.py` was tightened to the exact
  `+` / `-or-later` licence-ID forms; a first version also accepted any
  input containing `+` (the `lgpl+gpl-3.0.txt` URL), which would have
  hidden 3 of the URL-path changes.

### compare.py output: cumulative (vs baseline)

**`baseline` → `02-or-later`** (cumulative, rules of steps [1, 2])

**Performance** (median; ±30% flags)

| metric | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| import_ms | 23.377 | 23.162 | -0.9 | ok |
| construct_ms | 12.478 | 12.201 | -2.2 | ok |
| memory_construct_kib | 3583.898 | 3584.315 | +0.0 | ok |
| cached_hit_us | 0.791 | 0.758 | -4.1 | ok |
| alias_hit_us | 3.237 | 3.075 | -5.0 | ok |
| registry_hit_us | 3.068 | 2.938 | -4.2 | ok |
| url_hit_us | 4.487 | 4.262 | -5.0 | ok |
| cc_jurisdiction_url_us | 4.938 | 4.793 | -2.9 | ok |
| prose_hit_us | 46.933 | 45.113 | -3.9 | ok |
| prose_miss_long_us | 2443.407 | 2316.004 | -5.2 | ok |
| unknown_short_us | 16.332 | 15.911 | -2.6 | ok |
| trace_call_us | 48.629 | 47.249 | -2.8 | ok |
| batch_corpus_ms | 0.300 | 0.292 | -2.7 | ok |

**Accuracy aggregates** (±30% flags)

| aggregate | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| inputs | 16299 | 16299 | +0.0 | ok |
| family_unknown | 12129 | 12129 | +0.0 | ok |
| strict_fail | 12129 | 12129 | +0.0 | ok |
| distinct_keys | 3665 | 3665 | +0.0 | ok |

**Accuracy changes** (44 expected or new, 24 unexpected; expected by step: {'2': 31, '1': 13})

| status | input | before | after |
| --- | --- | --- | --- |
| UNEXPECTED | `HTTPS://GITHUB.COM/OPENJDK/JDK/BLOB/6162E2C5213C5DD7C1127FD9616B543EFA898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/AGPL.TXT` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/GPL-3.0-STANDALONE.HTML` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL+GPL-3.0.TXT` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL-3.0-STANDALONE.HTML` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/GPL-2.0-STANDALONE.HTML` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1-STANDALONE.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Github.Com/Openjdk/Jdk/Blob/6162E2C5213C5Dd7C1127Fd9616B543Efa898962/License` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Agpl.Txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Gpl-3.0-Standalone.Html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl+Gpl-3.0.Txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl-3.0-Standalone.Html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Gpl-2.0-Standalone.Html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1-Standalone.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://github.com/openjdk/jdk/blob/6162e2c5213c5dd7c1127fd9616b543efa898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/agpl.txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/gpl-3.0-standalone.html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl+gpl-3.0.txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl-3.0-standalone.html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/gpl-2.0-standalone.html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1-standalone.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `AGPL-3.0+` | ["agpl-3.0", "agpl-3", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `AGPL-3.0-OR-LATER` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `AGPL-3.0-or-later` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Agpl-3.0+` | ["agpl-3.0", "agpl-3", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Agpl-3.0-Or-Later` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| EXPECTED (step 1) | `CREATIVE COMMONS ATTRIBUTION 4.0 INTERNATIONAL` | ["cc-by-4.0-igo", "cc-by", "cc", null, "igo", true] | ["cc-by-4.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 1) | `CREATIVE COMMONS ATTRIBUTION 4.0 INTERNATIONAL LICENSE` | ["cc-by-4.0-igo", "cc-by", "cc", null, "igo", true] | ["cc-by-4.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 1) | `CREATIVE COMMONS ATTRIBUTION-NONCOMMERCIAL-NODERIVATIVES 3.0 INTERNATIONAL` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 1) | `CREATIVE COMMONS ATTRIBUTION-NONCOMMERCIAL-NODERIVATIVES 3.0 INTERNATIONAL LICENSE` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 1) | `Creative Commons Attribution 4.0 International` | ["cc-by-4.0-igo", "cc-by", "cc", null, "igo", true] | ["cc-by-4.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 1) | `Creative Commons Attribution 4.0 International License` | ["cc-by-4.0-igo", "cc-by", "cc", null, "igo", true] | ["cc-by-4.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 1) | `Creative Commons Attribution-Noncommercial-Noderivatives 3.0 International` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 1) | `Creative Commons Attribution-Noncommercial-Noderivatives 3.0 International License` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 2) | `GPL-2.0+` | ["gpl-2.0", "gpl-2", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| EXPECTED (step 2) | `GPL-2.0-OR-LATER` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| EXPECTED (step 2) | `GPL-2.0-or-later` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| EXPECTED (step 2) | `GPL-3.0+` | ["gpl-3.0", "gpl-3", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `GPL-3.0-OR-LATER` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `GPL-3.0-or-later` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Gpl-2.0+` | ["gpl-2.0", "gpl-2", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Gpl-2.0-Or-Later` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Gpl-3.0+` | ["gpl-3.0", "gpl-3", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Gpl-3.0-Or-Later` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `LGPL-2.1+` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `LGPL-2.1-OR-LATER` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `LGPL-2.1-or-later` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `LGPL-3.0+` | ["lgpl-3.0", "lgpl-3", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `LGPL-3.0-OR-LATER` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `LGPL-3.0-or-later` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Lgpl-2.1+` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Lgpl-2.1-Or-Later` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Lgpl-3.0+` | ["lgpl-3.0", "lgpl-3", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Lgpl-3.0-Or-Later` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `agpl-3.0+` | ["agpl-3.0", "agpl-3", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| EXPECTED (step 1) | `creative commons attribution 4.0 international` | ["cc-by-4.0-igo", "cc-by", "cc", null, "igo", true] | ["cc-by-4.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 1) | `creative commons attribution 4.0 international license` | ["cc-by-4.0-igo", "cc-by", "cc", null, "igo", true] | ["cc-by-4.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 1) | `creative commons attribution-noncommercial-noderivatives 3.0 international` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 1) | `creative commons attribution-noncommercial-noderivatives 3.0 international license` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 2) | `gpl-2.0+` | ["gpl-2.0", "gpl-2", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| EXPECTED (step 2) | `gpl-3.0+` | ["gpl-3.0", "gpl-3", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `lgpl-2.1+` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `lgpl-2.1-or-later` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `lgpl-3.0+` | ["lgpl-3.0", "lgpl-3", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| EXPECTED (step 1) | `Creative Commons Attribution-NonCommercial-NoDerivatives 3.0 International` | ["cc-by-nc-nd-3.0-igo", "cc-by-nc-nd", "cc", null, "igo", true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |

**Tests** base {'passed': 794, 'total': 794} → current {'passed': 814, 'failed': 7, 'total': 821}

Old tests: 787 passed, 7 not passing; new tests: 27/27 passed

| status | test | before | after |
| --- | --- | --- | --- |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[agpl-3.0+-agpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-2.0+-gpl-2.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-3.0+-gpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-2.1+-lgpl-2.1-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-3.0+-lgpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-False]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-True]` | passed | failed |

STATUS: FLAGGED

### compare.py output: incremental (vs Step 01)

**`01-cc-international-aliases` → `02-or-later`** (incremental, rules of steps [2])

**Performance** (median; ±30% flags)

| metric | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| import_ms | 23.398 | 23.162 | -1.0 | ok |
| construct_ms | 12.233 | 12.201 | -0.3 | ok |
| memory_construct_kib | 3584.117 | 3584.315 | +0.0 | ok |
| cached_hit_us | 0.767 | 0.758 | -1.1 | ok |
| alias_hit_us | 3.103 | 3.075 | -0.9 | ok |
| registry_hit_us | 2.967 | 2.938 | -1.0 | ok |
| url_hit_us | 4.341 | 4.262 | -1.8 | ok |
| cc_jurisdiction_url_us | 4.769 | 4.793 | +0.5 | ok |
| prose_hit_us | 46.162 | 45.113 | -2.3 | ok |
| prose_miss_long_us | 2381.873 | 2316.004 | -2.8 | ok |
| unknown_short_us | 16.296 | 15.911 | -2.4 | ok |
| trace_call_us | 47.414 | 47.249 | -0.3 | ok |
| batch_corpus_ms | 0.294 | 0.292 | -0.8 | ok |

**Accuracy aggregates** (±30% flags)

| aggregate | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| inputs | 16299 | 16299 | +0.0 | ok |
| family_unknown | 12129 | 12129 | +0.0 | ok |
| strict_fail | 12129 | 12129 | +0.0 | ok |
| distinct_keys | 3665 | 3665 | +0.0 | ok |

**Accuracy changes** (31 expected or new, 24 unexpected; expected by step: {'2': 31})

| status | input | before | after |
| --- | --- | --- | --- |
| UNEXPECTED | `HTTPS://GITHUB.COM/OPENJDK/JDK/BLOB/6162E2C5213C5DD7C1127FD9616B543EFA898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/AGPL.TXT` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/GPL-3.0-STANDALONE.HTML` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL+GPL-3.0.TXT` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL-3.0-STANDALONE.HTML` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/GPL-2.0-STANDALONE.HTML` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1-STANDALONE.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Github.Com/Openjdk/Jdk/Blob/6162E2C5213C5Dd7C1127Fd9616B543Efa898962/License` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Agpl.Txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Gpl-3.0-Standalone.Html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl+Gpl-3.0.Txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl-3.0-Standalone.Html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Gpl-2.0-Standalone.Html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1-Standalone.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://github.com/openjdk/jdk/blob/6162e2c5213c5dd7c1127fd9616b543efa898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/agpl.txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/gpl-3.0-standalone.html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl+gpl-3.0.txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl-3.0-standalone.html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/gpl-2.0-standalone.html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1-standalone.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `AGPL-3.0+` | ["agpl-3.0", "agpl-3", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `AGPL-3.0-OR-LATER` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `AGPL-3.0-or-later` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Agpl-3.0+` | ["agpl-3.0", "agpl-3", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Agpl-3.0-Or-Later` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `GPL-2.0+` | ["gpl-2.0", "gpl-2", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| EXPECTED (step 2) | `GPL-2.0-OR-LATER` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| EXPECTED (step 2) | `GPL-2.0-or-later` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| EXPECTED (step 2) | `GPL-3.0+` | ["gpl-3.0", "gpl-3", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `GPL-3.0-OR-LATER` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `GPL-3.0-or-later` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Gpl-2.0+` | ["gpl-2.0", "gpl-2", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Gpl-2.0-Or-Later` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Gpl-3.0+` | ["gpl-3.0", "gpl-3", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Gpl-3.0-Or-Later` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `LGPL-2.1+` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `LGPL-2.1-OR-LATER` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `LGPL-2.1-or-later` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `LGPL-3.0+` | ["lgpl-3.0", "lgpl-3", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `LGPL-3.0-OR-LATER` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `LGPL-3.0-or-later` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Lgpl-2.1+` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Lgpl-2.1-Or-Later` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Lgpl-3.0+` | ["lgpl-3.0", "lgpl-3", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `Lgpl-3.0-Or-Later` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `agpl-3.0+` | ["agpl-3.0", "agpl-3", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `gpl-2.0+` | ["gpl-2.0", "gpl-2", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| EXPECTED (step 2) | `gpl-3.0+` | ["gpl-3.0", "gpl-3", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| EXPECTED (step 2) | `lgpl-2.1+` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `lgpl-2.1-or-later` | ["lgpl-2.1", "lgpl-2.1", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 2) | `lgpl-3.0+` | ["lgpl-3.0", "lgpl-3", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |

**Tests** base {'passed': 802, 'total': 802} → current {'passed': 814, 'failed': 7, 'total': 821}

Old tests: 795 passed, 7 not passing; new tests: 19/19 passed

| status | test | before | after |
| --- | --- | --- | --- |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[agpl-3.0+-agpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-2.0+-gpl-2.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-3.0+-gpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-2.1+-lgpl-2.1-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-3.0+-lgpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-False]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-True]` | passed | failed |

STATUS: FLAGGED

## Step 03 — Strict mode accepts every resolved licence   (commit c64d3ab)   STATUS: FLAGGED

Change (`_normaliser.py`): module-level sentinel
`_UNKNOWN_FAMILY = LicenceFamily(key="unknown")`, used only by
`_make_unknown()` (the single fallback factory). Both strict checks
(`normalise_licence`, `normalise_licences`) now test
`v.family is _UNKNOWN_FAMILY` instead of `v.family.key == "unknown"`.
`_make_with_trace` reuses the same `LicenceName`, so identity survives
tracing; the empty-input path also goes through `_make_unknown`.
Equality and hashing are unchanged; non-strict output is byte-for-byte
identical (no non-strict field changed in the corpus). No per-call cost:
`is` replaces a string compare.

New tests (`test_review_strict.py`), run before the fix: the 6 licences,
the every-SPDX-ID loop and the batch acceptance test FAILED; the rejection
tests (`"false"`, `""`, `"   "`, `"totally-unknown-xyz-9999"`, single,
traced and batch) passed. After: all pass.

### Performance (vs baseline / vs previous)

No flags.

### Accuracy changes  (10,336 expected, 0 unexpected vs Step 02)

Every change is `strict_ok` False → True with the other five fields
unchanged (inputs resolving via alias, registry, URL or prose with family
`unknown`). Cumulatively, the only UNEXPECTED rows are the 24 Step 02 URL
rows carried forward.

**Flag reason:** aggregate `strict_fail` 12,129 → 1,793 (−85.2%). This is
the intended effect of the fix (predicted by the task) but exceeds the 30%
aggregate rule. `family_unknown` is unchanged (12,129): 10,336 resolved
licences still have no real family (see decisions).

### Old tests changed  (expected 0 / unexpected 0)

Same 7 Step 02 failures; nothing new.

### Notes / decisions needing the maintainer

- Filling real families for registry-only licences (for example from
  ScanCode `category`) is out of scope here; proposal for the maintainer.

### compare.py output: cumulative (vs baseline, first 60 expected rows)

Two runs recorded (`run-1`, `run-2`; the SPDX-wide test was rewritten
as one strict batch call between them to satisfy ruff PERF203, same
nodeid). Merged medians shown. The complete list is reproducible with
`compare.py baseline results/03-strict-mode --step 3 --full`.

**`baseline` → `03-strict-mode`** (cumulative, rules of steps [1, 2, 3])

**Performance** (median; ±30% flags)

| metric | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| import_ms | 23.377 | 23.280 | -0.4 | ok |
| construct_ms | 12.478 | 12.202 | -2.2 | ok |
| memory_construct_kib | 3583.898 | 3584.339 | +0.0 | ok |
| cached_hit_us | 0.791 | 0.761 | -3.8 | ok |
| alias_hit_us | 3.237 | 3.054 | -5.7 | ok |
| registry_hit_us | 3.068 | 2.949 | -3.9 | ok |
| url_hit_us | 4.487 | 4.273 | -4.8 | ok |
| cc_jurisdiction_url_us | 4.938 | 4.736 | -4.1 | ok |
| prose_hit_us | 46.933 | 45.348 | -3.4 | ok |
| prose_miss_long_us | 2443.407 | 2336.683 | -4.4 | ok |
| unknown_short_us | 16.332 | 15.893 | -2.7 | ok |
| trace_call_us | 48.629 | 47.330 | -2.7 | ok |
| batch_corpus_ms | 0.300 | 0.290 | -3.2 | ok |

**Accuracy aggregates** (±30% flags)

| aggregate | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| inputs | 16299 | 16299 | +0.0 | ok |
| family_unknown | 12129 | 12129 | +0.0 | ok |
| strict_fail | 12129 | 1793 | -85.2 | FLAGGED |
| distinct_keys | 3665 | 3665 | +0.0 | ok |

**Accuracy changes** (10380 expected or new, 24 unexpected; expected by step: {'3': 10336, '2': 31, '1': 13})

| status | input | before | after |
| --- | --- | --- | --- |
| UNEXPECTED | `HTTPS://GITHUB.COM/OPENJDK/JDK/BLOB/6162E2C5213C5DD7C1127FD9616B543EFA898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/AGPL.TXT` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/GPL-3.0-STANDALONE.HTML` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL+GPL-3.0.TXT` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL-3.0-STANDALONE.HTML` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/GPL-2.0-STANDALONE.HTML` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1-STANDALONE.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Github.Com/Openjdk/Jdk/Blob/6162E2C5213C5Dd7C1127Fd9616B543Efa898962/License` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Agpl.Txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Gpl-3.0-Standalone.Html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl+Gpl-3.0.Txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl-3.0-Standalone.Html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Gpl-2.0-Standalone.Html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1-Standalone.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://github.com/openjdk/jdk/blob/6162e2c5213c5dd7c1127fd9616b543efa898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/agpl.txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/gpl-3.0-standalone.html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl+gpl-3.0.txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl-3.0-standalone.html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/gpl-2.0-standalone.html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1-standalone.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 3) | `0BSD` | ["0bsd", "0bsd", "unknown", null, null, false] | ["0bsd", "0bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `0Bsd` | ["0bsd", "0bsd", "unknown", null, null, false] | ["0bsd", "0bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-EXCEPTION` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-Exception` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-exception` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `3COM-MICROCODE` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3Com-Microcode` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3D-SLICER-1.0` | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, false] | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3D-Slicer-1.0` | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, false] | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3DSLICER-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3Dslicer-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3com-microcode` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3dslicer-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `4SUITE-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `4Suite-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `4suite-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-ICU-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-Icu-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-icu-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `A-STAR-LOGIC-MEMOIRE-TEMP` | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, false] | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, true] |
| EXPECTED (step 3) | `A-Star-Logic-Memoire-Temp` | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, false] | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, true] |
| EXPECTED (step 3) | `AAL` | ["aal", "aal", "unknown", null, null, false] | ["aal", "aal", "unknown", null, null, true] |
| EXPECTED (step 3) | `AARDVARK-PY-2014` | ["aardvark-py-2014", "aardvark-py-2014", "unknown", null, null, false] | ["aardvark-py-2014", "aardvark-py-2014", "unknown", null, null, true] |
| EXPECTED (step 3) | `ABRMS` | ["abrms", "abrms", "unknown", null, null, false] | ["abrms", "abrms", "unknown", null, null, true] |
| EXPECTED (step 3) | `ABSTYLES` | ["abstyles", "abstyles", "unknown", null, null, false] | ["abstyles", "abstyles", "unknown", null, null, true] |
| EXPECTED (step 3) | `AC3FILTER` | ["ac3filter", "ac3filter", "unknown", null, null, false] | ["ac3filter", "ac3filter", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACCELLERA-SYSTEMC` | ["accellera-systemc", "accellera-systemc", "unknown", null, null, false] | ["accellera-systemc", "accellera-systemc", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACDL-1.0` | ["acdl-1.0", "acdl-1.0", "unknown", null, null, false] | ["acdl-1.0", "acdl-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACE-TAO` | ["ace-tao", "ace-tao", "unknown", null, null, false] | ["ace-tao", "ace-tao", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACKI-NACKI-NODE-2024-10-04` | ["acki-nacki-node-2024-10-04", "acki-nacki-node-2024-10-04", "unknown", null, null, false] | ["acki-nacki-node-2024-10-04", "acki-nacki-node-2024-10-04", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACM-SLA` | ["acm-sla", "acm-sla", "unknown", null, null, false] | ["acm-sla", "acm-sla", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACRONAME-BDK` | ["acroname-bdk", "acroname-bdk", "unknown", null, null, false] | ["acroname-bdk", "acroname-bdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTER-PSL-1.0` | ["acter-psl-1.0", "acter-psl-1.0", "unknown", null, null, false] | ["acter-psl-1.0", "acter-psl-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVEPIECES-ENTERPRISE-2023` | ["activepieces-enterprise-2023", "activepieces-enterprise-2023", "unknown", null, null, false] | ["activepieces-enterprise-2023", "activepieces-enterprise-2023", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-COMMUNITY` | ["activestate-community", "activestate-community", "unknown", null, null, false] | ["activestate-community", "activestate-community", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-COMMUNITY-2012` | ["activestate-community-2012", "activestate-community-2012", "unknown", null, null, false] | ["activestate-community-2012", "activestate-community-2012", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-KOMODO-EDIT` | ["activestate-komodo-edit", "activestate-komodo-edit", "unknown", null, null, false] | ["activestate-komodo-edit", "activestate-komodo-edit", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVISION-EULA` | ["activision-eula", "activision-eula", "unknown", null, null, false] | ["activision-eula", "activision-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTUATE-BIRT-IHUB-FTYPE-SLA` | ["actuate-birt-ihub-ftype-sla", "actuate-birt-ihub-ftype-sla", "unknown", null, null, false] | ["actuate-birt-ihub-ftype-sla", "actuate-birt-ihub-ftype-sla", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADA-LINKING-EXCEPTION` | ["ada-linking-exception", "ada-linking-exception", "unknown", null, null, false] | ["ada-linking-exception", "ada-linking-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADACORE-DOC` | ["adacore-doc", "adacore-doc", "unknown", null, null, false] | ["adacore-doc", "adacore-doc", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPT-1.0` | ["adapt-1.0", "adapt-1.0", "unknown", null, null, false] | ["adapt-1.0", "adapt-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPTEC-DOWNLOADABLE` | ["adaptec-downloadable", "adaptec-downloadable", "unknown", null, null, false] | ["adaptec-downloadable", "adaptec-downloadable", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPTEC-EULA` | ["adaptec-eula", "adaptec-eula", "unknown", null, null, false] | ["adaptec-eula", "adaptec-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADCOLONY-TOS-2022` | ["adcolony-tos-2022", "adcolony-tos-2022", "unknown", null, null, false] | ["adcolony-tos-2022", "adcolony-tos-2022", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADDTHIS-MOBILE-SDK-1.0` | ["addthis-mobile-sdk-1.0", "addthis-mobile-sdk-1.0", "unknown", null, null, false] | ["addthis-mobile-sdk-1.0", "addthis-mobile-sdk-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD` | ["adi-bsd", "adi-bsd", "unknown", null, null, false] | ["adi-bsd", "adi-bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD-2011` | ["adi-bsd-2011", "adi-bsd-2011", "unknown", null, null, false] | ["adi-bsd-2011", "adi-bsd-2011", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD-2017` | ["adi-bsd-2017", "adi-bsd-2017", "unknown", null, null, false] | ["adi-bsd-2017", "adi-bsd-2017", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-2006` | ["adobe-2006", "adobe-2006", "unknown", null, null, false] | ["adobe-2006", "adobe-2006", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-ACROBAT-READER-EULA` | ["adobe-acrobat-reader-eula", "adobe-acrobat-reader-eula", "unknown", null, null, false] | ["adobe-acrobat-reader-eula", "adobe-acrobat-reader-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-AIR-SDK` | ["adobe-air-sdk", "adobe-air-sdk", "unknown", null, null, false] | ["adobe-air-sdk", "adobe-air-sdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-AIR-SDK-2014` | ["adobe-air-sdk-2014", "adobe-air-sdk-2014", "unknown", null, null, false] | ["adobe-air-sdk-2014", "adobe-air-sdk-2014", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-COLOR-PROFILE-BUNDLING` | ["adobe-color-profile-bundling", "adobe-color-profile-bundling", "unknown", null, null, false] | ["adobe-color-profile-bundling", "adobe-color-profile-bundling", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-COLOR-PROFILE-LICENSE` | ["adobe-color-profile-license", "adobe-color-profile-license", "unknown", null, null, false] | ["adobe-color-profile-license", "adobe-color-profile-license", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DISPLAY-POSTSCRIPT` | ["adobe-display-postscript", "adobe-display-postscript", "unknown", null, null, false] | ["adobe-display-postscript", "adobe-display-postscript", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DNG-SDK` | ["adobe-dng-sdk", "adobe-dng-sdk", "unknown", null, null, false] | ["adobe-dng-sdk", "adobe-dng-sdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DNG-SPEC-PATENT` | ["adobe-dng-spec-patent", "adobe-dng-spec-patent", "unknown", null, null, false] | ["adobe-dng-spec-patent", "adobe-dng-spec-patent", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-EULA` | ["adobe-eula", "adobe-eula", "unknown", null, null, false] | ["adobe-eula", "adobe-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-FLASH-PLAYER-EULA-21.0` | ["adobe-flash-player-eula-21.0", "adobe-flash-player-eula-21.0", "unknown", null, null, false] | ["adobe-flash-player-eula-21.0", "adobe-flash-player-eula-21.0", "unknown", null, null, true] |

… 10320 more expected changes (`--full`)

**Tests** base {'passed': 794, 'total': 794} → current {'passed': 835, 'failed': 7, 'total': 842}

Old tests: 787 passed, 7 not passing; new tests: 48/48 passed

| status | test | before | after |
| --- | --- | --- | --- |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[agpl-3.0+-agpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-2.0+-gpl-2.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-3.0+-gpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-2.1+-lgpl-2.1-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-3.0+-lgpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-False]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-True]` | passed | failed |

STATUS: FLAGGED

### compare.py output: incremental (vs Step 02, first 60 expected rows)

**`02-or-later` → `03-strict-mode`** (incremental, rules of steps [3])

**Performance** (median; ±30% flags)

| metric | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| import_ms | 23.162 | 23.280 | +0.5 | ok |
| construct_ms | 12.201 | 12.202 | +0.0 | ok |
| memory_construct_kib | 3584.315 | 3584.339 | +0.0 | ok |
| cached_hit_us | 0.758 | 0.761 | +0.4 | ok |
| alias_hit_us | 3.075 | 3.054 | -0.7 | ok |
| registry_hit_us | 2.938 | 2.949 | +0.4 | ok |
| url_hit_us | 4.262 | 4.273 | +0.3 | ok |
| cc_jurisdiction_url_us | 4.793 | 4.736 | -1.2 | ok |
| prose_hit_us | 45.113 | 45.348 | +0.5 | ok |
| prose_miss_long_us | 2316.004 | 2336.683 | +0.9 | ok |
| unknown_short_us | 15.911 | 15.893 | -0.1 | ok |
| trace_call_us | 47.249 | 47.330 | +0.2 | ok |
| batch_corpus_ms | 0.292 | 0.290 | -0.5 | ok |

**Accuracy aggregates** (±30% flags)

| aggregate | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| inputs | 16299 | 16299 | +0.0 | ok |
| family_unknown | 12129 | 12129 | +0.0 | ok |
| strict_fail | 12129 | 1793 | -85.2 | FLAGGED |
| distinct_keys | 3665 | 3665 | +0.0 | ok |

**Accuracy changes** (10336 expected or new, 0 unexpected; expected by step: {'3': 10336})

| status | input | before | after |
| --- | --- | --- | --- |
| EXPECTED (step 3) | `0BSD` | ["0bsd", "0bsd", "unknown", null, null, false] | ["0bsd", "0bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `0Bsd` | ["0bsd", "0bsd", "unknown", null, null, false] | ["0bsd", "0bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-EXCEPTION` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-Exception` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-exception` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `3COM-MICROCODE` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3Com-Microcode` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3D-SLICER-1.0` | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, false] | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3D-Slicer-1.0` | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, false] | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3DSLICER-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3Dslicer-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3com-microcode` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3dslicer-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `4SUITE-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `4Suite-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `4suite-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-ICU-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-Icu-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-icu-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `A-STAR-LOGIC-MEMOIRE-TEMP` | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, false] | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, true] |
| EXPECTED (step 3) | `A-Star-Logic-Memoire-Temp` | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, false] | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, true] |
| EXPECTED (step 3) | `AAL` | ["aal", "aal", "unknown", null, null, false] | ["aal", "aal", "unknown", null, null, true] |
| EXPECTED (step 3) | `AARDVARK-PY-2014` | ["aardvark-py-2014", "aardvark-py-2014", "unknown", null, null, false] | ["aardvark-py-2014", "aardvark-py-2014", "unknown", null, null, true] |
| EXPECTED (step 3) | `ABRMS` | ["abrms", "abrms", "unknown", null, null, false] | ["abrms", "abrms", "unknown", null, null, true] |
| EXPECTED (step 3) | `ABSTYLES` | ["abstyles", "abstyles", "unknown", null, null, false] | ["abstyles", "abstyles", "unknown", null, null, true] |
| EXPECTED (step 3) | `AC3FILTER` | ["ac3filter", "ac3filter", "unknown", null, null, false] | ["ac3filter", "ac3filter", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACCELLERA-SYSTEMC` | ["accellera-systemc", "accellera-systemc", "unknown", null, null, false] | ["accellera-systemc", "accellera-systemc", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACDL-1.0` | ["acdl-1.0", "acdl-1.0", "unknown", null, null, false] | ["acdl-1.0", "acdl-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACE-TAO` | ["ace-tao", "ace-tao", "unknown", null, null, false] | ["ace-tao", "ace-tao", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACKI-NACKI-NODE-2024-10-04` | ["acki-nacki-node-2024-10-04", "acki-nacki-node-2024-10-04", "unknown", null, null, false] | ["acki-nacki-node-2024-10-04", "acki-nacki-node-2024-10-04", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACM-SLA` | ["acm-sla", "acm-sla", "unknown", null, null, false] | ["acm-sla", "acm-sla", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACRONAME-BDK` | ["acroname-bdk", "acroname-bdk", "unknown", null, null, false] | ["acroname-bdk", "acroname-bdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTER-PSL-1.0` | ["acter-psl-1.0", "acter-psl-1.0", "unknown", null, null, false] | ["acter-psl-1.0", "acter-psl-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVEPIECES-ENTERPRISE-2023` | ["activepieces-enterprise-2023", "activepieces-enterprise-2023", "unknown", null, null, false] | ["activepieces-enterprise-2023", "activepieces-enterprise-2023", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-COMMUNITY` | ["activestate-community", "activestate-community", "unknown", null, null, false] | ["activestate-community", "activestate-community", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-COMMUNITY-2012` | ["activestate-community-2012", "activestate-community-2012", "unknown", null, null, false] | ["activestate-community-2012", "activestate-community-2012", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-KOMODO-EDIT` | ["activestate-komodo-edit", "activestate-komodo-edit", "unknown", null, null, false] | ["activestate-komodo-edit", "activestate-komodo-edit", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVISION-EULA` | ["activision-eula", "activision-eula", "unknown", null, null, false] | ["activision-eula", "activision-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTUATE-BIRT-IHUB-FTYPE-SLA` | ["actuate-birt-ihub-ftype-sla", "actuate-birt-ihub-ftype-sla", "unknown", null, null, false] | ["actuate-birt-ihub-ftype-sla", "actuate-birt-ihub-ftype-sla", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADA-LINKING-EXCEPTION` | ["ada-linking-exception", "ada-linking-exception", "unknown", null, null, false] | ["ada-linking-exception", "ada-linking-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADACORE-DOC` | ["adacore-doc", "adacore-doc", "unknown", null, null, false] | ["adacore-doc", "adacore-doc", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPT-1.0` | ["adapt-1.0", "adapt-1.0", "unknown", null, null, false] | ["adapt-1.0", "adapt-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPTEC-DOWNLOADABLE` | ["adaptec-downloadable", "adaptec-downloadable", "unknown", null, null, false] | ["adaptec-downloadable", "adaptec-downloadable", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPTEC-EULA` | ["adaptec-eula", "adaptec-eula", "unknown", null, null, false] | ["adaptec-eula", "adaptec-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADCOLONY-TOS-2022` | ["adcolony-tos-2022", "adcolony-tos-2022", "unknown", null, null, false] | ["adcolony-tos-2022", "adcolony-tos-2022", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADDTHIS-MOBILE-SDK-1.0` | ["addthis-mobile-sdk-1.0", "addthis-mobile-sdk-1.0", "unknown", null, null, false] | ["addthis-mobile-sdk-1.0", "addthis-mobile-sdk-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD` | ["adi-bsd", "adi-bsd", "unknown", null, null, false] | ["adi-bsd", "adi-bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD-2011` | ["adi-bsd-2011", "adi-bsd-2011", "unknown", null, null, false] | ["adi-bsd-2011", "adi-bsd-2011", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD-2017` | ["adi-bsd-2017", "adi-bsd-2017", "unknown", null, null, false] | ["adi-bsd-2017", "adi-bsd-2017", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-2006` | ["adobe-2006", "adobe-2006", "unknown", null, null, false] | ["adobe-2006", "adobe-2006", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-ACROBAT-READER-EULA` | ["adobe-acrobat-reader-eula", "adobe-acrobat-reader-eula", "unknown", null, null, false] | ["adobe-acrobat-reader-eula", "adobe-acrobat-reader-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-AIR-SDK` | ["adobe-air-sdk", "adobe-air-sdk", "unknown", null, null, false] | ["adobe-air-sdk", "adobe-air-sdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-AIR-SDK-2014` | ["adobe-air-sdk-2014", "adobe-air-sdk-2014", "unknown", null, null, false] | ["adobe-air-sdk-2014", "adobe-air-sdk-2014", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-COLOR-PROFILE-BUNDLING` | ["adobe-color-profile-bundling", "adobe-color-profile-bundling", "unknown", null, null, false] | ["adobe-color-profile-bundling", "adobe-color-profile-bundling", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-COLOR-PROFILE-LICENSE` | ["adobe-color-profile-license", "adobe-color-profile-license", "unknown", null, null, false] | ["adobe-color-profile-license", "adobe-color-profile-license", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DISPLAY-POSTSCRIPT` | ["adobe-display-postscript", "adobe-display-postscript", "unknown", null, null, false] | ["adobe-display-postscript", "adobe-display-postscript", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DNG-SDK` | ["adobe-dng-sdk", "adobe-dng-sdk", "unknown", null, null, false] | ["adobe-dng-sdk", "adobe-dng-sdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DNG-SPEC-PATENT` | ["adobe-dng-spec-patent", "adobe-dng-spec-patent", "unknown", null, null, false] | ["adobe-dng-spec-patent", "adobe-dng-spec-patent", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-EULA` | ["adobe-eula", "adobe-eula", "unknown", null, null, false] | ["adobe-eula", "adobe-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-FLASH-PLAYER-EULA-21.0` | ["adobe-flash-player-eula-21.0", "adobe-flash-player-eula-21.0", "unknown", null, null, false] | ["adobe-flash-player-eula-21.0", "adobe-flash-player-eula-21.0", "unknown", null, null, true] |

… 10276 more expected changes (`--full`)

**Tests** base {'passed': 814, 'failed': 7, 'total': 821} → current {'passed': 835, 'failed': 7, 'total': 842}

Old tests: 814 passed, 7 not passing; new tests: 21/21 passed

No old test changed outcome.

STATUS: FLAGGED

## Step 04 — Jurisdiction and scope only for Creative Commons   (commit 36e8807)   STATUS: OK

Change (`_normaliser.py`): one guard at the top of
`_make_with_jurisdiction_scope()`: `if not v.key.startswith("cc-"):
return v`.

- **Test chosen: key prefix `cc-`** (not `family.key == "cc"`). It does
  not depend on which family plugins are configured (e.g. the
  `AGENTS.md` custom-plugin example), and it matches
  `_extract_jurisdiction_and_scope()`, which already parses only `cc-`
  keys. On the corpus the two tests are equivalent: all 1,038 inputs that
  had a jurisdiction or scope with a `cc-` key also had family `cc`; the
  only others were the 11 non-CC rows below.
- Both paths reach the guard: every non-fallback return in
  `_resolve_impl()` and `_resolve_with_trace()` goes through
  `_make_with_jurisdiction_scope()` (alias, registry, the three URL
  branches, prose). The fallback never had a jurisdiction. No other check
  was added; the traced tests confirm it.

New tests (`test_review_jurisdiction.py`), run before the fix: the 6
non-CC tests (3 URLs × traced/untraced) FAILED; the 6 CC-port tests passed.
After: 12/12 pass.

### Performance (vs baseline / vs previous)

No flags. The guard is one `startswith` on paths that already build a new
`LicenceVersion`; non-CC hits now skip that allocation.

### Accuracy changes  (11 expected, 0 unexpected vs Step 03)

Only the three URLs, as casing / `http` / trailing-slash variants
(SPDX `seeAlso` spellings), lose the bogus suffix and jurisdiction:
`liliq-p-1.1`, `d-fsl-1.0`, `aspell-ru`. No CC input changed. The
cumulative report stays FLAGGED only because of the Step 02 / 03 items
carried forward.

### Old tests changed  (expected 0 / unexpected 0)

### Notes / decisions needing the maintainer

- Harness: the Step 4 rule in `compare.py` normalises scheme and trailing
  slash so that the SPDX `http://…` and `…/` spellings of the same three
  URLs count as their variants.

### compare.py output: cumulative (vs baseline, first 60 expected rows)

**`baseline` → `04-cc-only-jurisdiction`** (cumulative, rules of steps [1, 2, 3, 4])

**Performance** (median; ±30% flags)

| metric | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| import_ms | 23.377 | 23.341 | -0.2 | ok |
| construct_ms | 12.478 | 12.110 | -3.0 | ok |
| memory_construct_kib | 3583.898 | 3584.281 | +0.0 | ok |
| cached_hit_us | 0.791 | 0.764 | -3.4 | ok |
| alias_hit_us | 3.237 | 3.117 | -3.7 | ok |
| registry_hit_us | 3.068 | 2.454 | -20.0 | ok |
| url_hit_us | 4.487 | 4.317 | -3.8 | ok |
| cc_jurisdiction_url_us | 4.938 | 4.737 | -4.1 | ok |
| prose_hit_us | 46.933 | 45.638 | -2.8 | ok |
| prose_miss_long_us | 2443.407 | 2347.068 | -3.9 | ok |
| unknown_short_us | 16.332 | 16.012 | -2.0 | ok |
| trace_call_us | 48.629 | 47.432 | -2.5 | ok |
| batch_corpus_ms | 0.300 | 0.281 | -6.2 | ok |

**Accuracy aggregates** (±30% flags)

| aggregate | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| inputs | 16299 | 16299 | +0.0 | ok |
| family_unknown | 12129 | 12129 | +0.0 | ok |
| strict_fail | 12129 | 1793 | -85.2 | FLAGGED |
| distinct_keys | 3665 | 3664 | -0.0 | ok |

**Accuracy changes** (10380 expected or new, 24 unexpected; expected by step: {'3': 10325, '2': 31, '1': 13, '3+4': 11})

| status | input | before | after |
| --- | --- | --- | --- |
| UNEXPECTED | `HTTPS://GITHUB.COM/OPENJDK/JDK/BLOB/6162E2C5213C5DD7C1127FD9616B543EFA898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/AGPL.TXT` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/GPL-3.0-STANDALONE.HTML` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL+GPL-3.0.TXT` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL-3.0-STANDALONE.HTML` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/GPL-2.0-STANDALONE.HTML` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1-STANDALONE.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Github.Com/Openjdk/Jdk/Blob/6162E2C5213C5Dd7C1127Fd9616B543Efa898962/License` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Agpl.Txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Gpl-3.0-Standalone.Html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl+Gpl-3.0.Txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl-3.0-Standalone.Html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Gpl-2.0-Standalone.Html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1-Standalone.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://github.com/openjdk/jdk/blob/6162e2c5213c5dd7c1127fd9616b543efa898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/agpl.txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/gpl-3.0-standalone.html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl+gpl-3.0.txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl-3.0-standalone.html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/gpl-2.0-standalone.html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1-standalone.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 3) | `0BSD` | ["0bsd", "0bsd", "unknown", null, null, false] | ["0bsd", "0bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `0Bsd` | ["0bsd", "0bsd", "unknown", null, null, false] | ["0bsd", "0bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-EXCEPTION` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-Exception` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-exception` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `3COM-MICROCODE` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3Com-Microcode` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3D-SLICER-1.0` | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, false] | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3D-Slicer-1.0` | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, false] | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3DSLICER-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3Dslicer-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3com-microcode` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3dslicer-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `4SUITE-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `4Suite-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `4suite-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-ICU-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-Icu-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-icu-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `A-STAR-LOGIC-MEMOIRE-TEMP` | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, false] | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, true] |
| EXPECTED (step 3) | `A-Star-Logic-Memoire-Temp` | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, false] | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, true] |
| EXPECTED (step 3) | `AAL` | ["aal", "aal", "unknown", null, null, false] | ["aal", "aal", "unknown", null, null, true] |
| EXPECTED (step 3) | `AARDVARK-PY-2014` | ["aardvark-py-2014", "aardvark-py-2014", "unknown", null, null, false] | ["aardvark-py-2014", "aardvark-py-2014", "unknown", null, null, true] |
| EXPECTED (step 3) | `ABRMS` | ["abrms", "abrms", "unknown", null, null, false] | ["abrms", "abrms", "unknown", null, null, true] |
| EXPECTED (step 3) | `ABSTYLES` | ["abstyles", "abstyles", "unknown", null, null, false] | ["abstyles", "abstyles", "unknown", null, null, true] |
| EXPECTED (step 3) | `AC3FILTER` | ["ac3filter", "ac3filter", "unknown", null, null, false] | ["ac3filter", "ac3filter", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACCELLERA-SYSTEMC` | ["accellera-systemc", "accellera-systemc", "unknown", null, null, false] | ["accellera-systemc", "accellera-systemc", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACDL-1.0` | ["acdl-1.0", "acdl-1.0", "unknown", null, null, false] | ["acdl-1.0", "acdl-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACE-TAO` | ["ace-tao", "ace-tao", "unknown", null, null, false] | ["ace-tao", "ace-tao", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACKI-NACKI-NODE-2024-10-04` | ["acki-nacki-node-2024-10-04", "acki-nacki-node-2024-10-04", "unknown", null, null, false] | ["acki-nacki-node-2024-10-04", "acki-nacki-node-2024-10-04", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACM-SLA` | ["acm-sla", "acm-sla", "unknown", null, null, false] | ["acm-sla", "acm-sla", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACRONAME-BDK` | ["acroname-bdk", "acroname-bdk", "unknown", null, null, false] | ["acroname-bdk", "acroname-bdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTER-PSL-1.0` | ["acter-psl-1.0", "acter-psl-1.0", "unknown", null, null, false] | ["acter-psl-1.0", "acter-psl-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVEPIECES-ENTERPRISE-2023` | ["activepieces-enterprise-2023", "activepieces-enterprise-2023", "unknown", null, null, false] | ["activepieces-enterprise-2023", "activepieces-enterprise-2023", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-COMMUNITY` | ["activestate-community", "activestate-community", "unknown", null, null, false] | ["activestate-community", "activestate-community", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-COMMUNITY-2012` | ["activestate-community-2012", "activestate-community-2012", "unknown", null, null, false] | ["activestate-community-2012", "activestate-community-2012", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-KOMODO-EDIT` | ["activestate-komodo-edit", "activestate-komodo-edit", "unknown", null, null, false] | ["activestate-komodo-edit", "activestate-komodo-edit", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVISION-EULA` | ["activision-eula", "activision-eula", "unknown", null, null, false] | ["activision-eula", "activision-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTUATE-BIRT-IHUB-FTYPE-SLA` | ["actuate-birt-ihub-ftype-sla", "actuate-birt-ihub-ftype-sla", "unknown", null, null, false] | ["actuate-birt-ihub-ftype-sla", "actuate-birt-ihub-ftype-sla", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADA-LINKING-EXCEPTION` | ["ada-linking-exception", "ada-linking-exception", "unknown", null, null, false] | ["ada-linking-exception", "ada-linking-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADACORE-DOC` | ["adacore-doc", "adacore-doc", "unknown", null, null, false] | ["adacore-doc", "adacore-doc", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPT-1.0` | ["adapt-1.0", "adapt-1.0", "unknown", null, null, false] | ["adapt-1.0", "adapt-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPTEC-DOWNLOADABLE` | ["adaptec-downloadable", "adaptec-downloadable", "unknown", null, null, false] | ["adaptec-downloadable", "adaptec-downloadable", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPTEC-EULA` | ["adaptec-eula", "adaptec-eula", "unknown", null, null, false] | ["adaptec-eula", "adaptec-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADCOLONY-TOS-2022` | ["adcolony-tos-2022", "adcolony-tos-2022", "unknown", null, null, false] | ["adcolony-tos-2022", "adcolony-tos-2022", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADDTHIS-MOBILE-SDK-1.0` | ["addthis-mobile-sdk-1.0", "addthis-mobile-sdk-1.0", "unknown", null, null, false] | ["addthis-mobile-sdk-1.0", "addthis-mobile-sdk-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD` | ["adi-bsd", "adi-bsd", "unknown", null, null, false] | ["adi-bsd", "adi-bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD-2011` | ["adi-bsd-2011", "adi-bsd-2011", "unknown", null, null, false] | ["adi-bsd-2011", "adi-bsd-2011", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD-2017` | ["adi-bsd-2017", "adi-bsd-2017", "unknown", null, null, false] | ["adi-bsd-2017", "adi-bsd-2017", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-2006` | ["adobe-2006", "adobe-2006", "unknown", null, null, false] | ["adobe-2006", "adobe-2006", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-ACROBAT-READER-EULA` | ["adobe-acrobat-reader-eula", "adobe-acrobat-reader-eula", "unknown", null, null, false] | ["adobe-acrobat-reader-eula", "adobe-acrobat-reader-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-AIR-SDK` | ["adobe-air-sdk", "adobe-air-sdk", "unknown", null, null, false] | ["adobe-air-sdk", "adobe-air-sdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-AIR-SDK-2014` | ["adobe-air-sdk-2014", "adobe-air-sdk-2014", "unknown", null, null, false] | ["adobe-air-sdk-2014", "adobe-air-sdk-2014", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-COLOR-PROFILE-BUNDLING` | ["adobe-color-profile-bundling", "adobe-color-profile-bundling", "unknown", null, null, false] | ["adobe-color-profile-bundling", "adobe-color-profile-bundling", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-COLOR-PROFILE-LICENSE` | ["adobe-color-profile-license", "adobe-color-profile-license", "unknown", null, null, false] | ["adobe-color-profile-license", "adobe-color-profile-license", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DISPLAY-POSTSCRIPT` | ["adobe-display-postscript", "adobe-display-postscript", "unknown", null, null, false] | ["adobe-display-postscript", "adobe-display-postscript", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DNG-SDK` | ["adobe-dng-sdk", "adobe-dng-sdk", "unknown", null, null, false] | ["adobe-dng-sdk", "adobe-dng-sdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DNG-SPEC-PATENT` | ["adobe-dng-spec-patent", "adobe-dng-spec-patent", "unknown", null, null, false] | ["adobe-dng-spec-patent", "adobe-dng-spec-patent", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-EULA` | ["adobe-eula", "adobe-eula", "unknown", null, null, false] | ["adobe-eula", "adobe-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-FLASH-PLAYER-EULA-21.0` | ["adobe-flash-player-eula-21.0", "adobe-flash-player-eula-21.0", "unknown", null, null, false] | ["adobe-flash-player-eula-21.0", "adobe-flash-player-eula-21.0", "unknown", null, null, true] |

… 10320 more expected changes (`--full`)

**Tests** base {'passed': 794, 'total': 794} → current {'passed': 847, 'failed': 7, 'total': 854}

Old tests: 787 passed, 7 not passing; new tests: 60/60 passed

| status | test | before | after |
| --- | --- | --- | --- |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[agpl-3.0+-agpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-2.0+-gpl-2.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-3.0+-gpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-2.1+-lgpl-2.1-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-3.0+-lgpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-False]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-True]` | passed | failed |

STATUS: FLAGGED

### compare.py output: incremental (vs Step 03)

**`03-strict-mode` → `04-cc-only-jurisdiction`** (incremental, rules of steps [4])

**Performance** (median; ±30% flags)

| metric | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| import_ms | 23.280 | 23.341 | +0.3 | ok |
| construct_ms | 12.202 | 12.110 | -0.8 | ok |
| memory_construct_kib | 3584.339 | 3584.281 | -0.0 | ok |
| cached_hit_us | 0.761 | 0.764 | +0.4 | ok |
| alias_hit_us | 3.054 | 3.117 | +2.1 | ok |
| registry_hit_us | 2.949 | 2.454 | -16.8 | ok |
| url_hit_us | 4.273 | 4.317 | +1.0 | ok |
| cc_jurisdiction_url_us | 4.736 | 4.737 | +0.0 | ok |
| prose_hit_us | 45.348 | 45.638 | +0.6 | ok |
| prose_miss_long_us | 2336.683 | 2347.068 | +0.4 | ok |
| unknown_short_us | 15.893 | 16.012 | +0.7 | ok |
| trace_call_us | 47.330 | 47.432 | +0.2 | ok |
| batch_corpus_ms | 0.290 | 0.281 | -3.1 | ok |

**Accuracy aggregates** (±30% flags)

| aggregate | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| inputs | 16299 | 16299 | +0.0 | ok |
| family_unknown | 12129 | 12129 | +0.0 | ok |
| strict_fail | 1793 | 1793 | +0.0 | ok |
| distinct_keys | 3665 | 3664 | -0.0 | ok |

**Accuracy changes** (11 expected or new, 0 unexpected; expected by step: {'4': 11})

| status | input | before | after |
| --- | --- | --- | --- |
| EXPECTED (step 4) | `HTTP://WWW.DIPP.NRW.DE/D-FSL/INDEX_HTML/LIZENZEN/DE/D-FSL-1_0_DE.TXT` | ["d-fsl-1.0-de", "d-fsl-1.0", "unknown", "de", null, true] | ["d-fsl-1.0", "d-fsl-1.0", "unknown", null, null, true] |
| EXPECTED (step 4) | `HTTPS://FORGE.GOUV.QC.CA/LICENCE/FR/LILIQ-V1-1/` | ["liliq-p-1.1-fr", "liliq-p-1.1", "unknown", "fr", null, true] | ["liliq-p-1.1", "liliq-p-1.1", "unknown", null, null, true] |
| EXPECTED (step 4) | `HTTPS://FTP.GNU.ORG/GNU/ASPELL/DICT/RU/ASPELL6-RU-0.99F7-1.TAR.BZ2` | ["aspell-ru", "aspell-ru", "unknown", "ru", null, true] | ["aspell-ru", "aspell-ru", "unknown", null, null, true] |
| EXPECTED (step 4) | `Http://Www.Dipp.Nrw.De/D-Fsl/Index_Html/Lizenzen/De/D-Fsl-1_0_De.Txt` | ["d-fsl-1.0-de", "d-fsl-1.0", "unknown", "de", null, true] | ["d-fsl-1.0", "d-fsl-1.0", "unknown", null, null, true] |
| EXPECTED (step 4) | `Https://Forge.Gouv.Qc.Ca/Licence/Fr/Liliq-V1-1/` | ["liliq-p-1.1-fr", "liliq-p-1.1", "unknown", "fr", null, true] | ["liliq-p-1.1", "liliq-p-1.1", "unknown", null, null, true] |
| EXPECTED (step 4) | `Https://Ftp.Gnu.Org/Gnu/Aspell/Dict/Ru/Aspell6-Ru-0.99F7-1.Tar.Bz2` | ["aspell-ru", "aspell-ru", "unknown", "ru", null, true] | ["aspell-ru", "aspell-ru", "unknown", null, null, true] |
| EXPECTED (step 4) | `http://www.dipp.nrw.de/d-fsl/index_html/lizenzen/de/D-FSL-1_0_de.txt` | ["d-fsl-1.0-de", "d-fsl-1.0", "unknown", "de", null, true] | ["d-fsl-1.0", "d-fsl-1.0", "unknown", null, null, true] |
| EXPECTED (step 4) | `https://forge.gouv.qc.ca/licence/fr/liliq-v1-1/` | ["liliq-p-1.1-fr", "liliq-p-1.1", "unknown", "fr", null, true] | ["liliq-p-1.1", "liliq-p-1.1", "unknown", null, null, true] |
| EXPECTED (step 4) | `https://ftp.gnu.org/gnu/aspell/dict/ru/aspell6-ru-0.99f7-1.tar.bz2` | ["aspell-ru", "aspell-ru", "unknown", "ru", null, true] | ["aspell-ru", "aspell-ru", "unknown", null, null, true] |
| EXPECTED (step 4) | `https://forge.gouv.qc.ca/licence/fr/liliq-v1-1` | ["liliq-p-1.1-fr", "liliq-p-1.1", "unknown", "fr", null, true] | ["liliq-p-1.1", "liliq-p-1.1", "unknown", null, null, true] |
| EXPECTED (step 4) | `https://www.dipp.nrw.de/d-fsl/index_html/lizenzen/de/d-fsl-1_0_de.txt` | ["d-fsl-1.0-de", "d-fsl-1.0", "unknown", "de", null, true] | ["d-fsl-1.0", "d-fsl-1.0", "unknown", null, null, true] |

**Tests** base {'passed': 835, 'failed': 7, 'total': 842} → current {'passed': 847, 'failed': 7, 'total': 854}

Old tests: 835 passed, 7 not passing; new tests: 12/12 passed

No old test changed outcome.

STATUS: OK

## Step 05 — Keep the version in long-form prose   (commit 359335d)   STATUS: OK

Change (Option A, data ordering only): 30 versioned long-form patterns in
`data/prose/prose_patterns.json`, inserted directly before the versionless
attribution block (old index 130; now 130–159, versionless at 160–164).
Pattern count 148 → 178. No code change.

- Generated, not guessed: all 30 CC type × version combinations
  (`by-nc-nd`, `by-nc-sa`, `by-nc`, `by-nd`, `by-sa`, `by` ×
  1.0/2.0/2.5/3.0/4.0) exist as keys in the registry or aliases.
- Order: by type, most specific first (`by-nc-nd`, `by-nc-sa`, `by-nc`,
  `by-nd`, `by-sa`, then plain `by`); within a type by version, descending
  (4.0 first, matching the rest of the file).
- Shape: `<versionless pattern>.{0,20}\bN\.N\b` (bounded gaps, no nested
  quantifiers, no anchors); plain `by` uses adjacency:
  `creative\s+commons\s+attribution\s+N\.N\b`.
- `AGENTS.md`: new prose-only subsection "Prose pattern ordering" under
  section 2 (no code blocks; collected test count unchanged at 869).
- Guard tests: (1) a general rule over the whole file: if one pattern
  (without a trailing `\b`) is a prefix of another, the longer pattern
  comes first. This already held for all 148 old patterns (0 violations),
  so it encodes the existing design. (2) For each of the five long-form
  types, versioned patterns for all five versions exist and come before
  the versionless pattern.

New tests (`test_review_prose.py`), run before the fix: 11 FAILED (6
versioned sentences, 5 coverage/ordering), 4 passed (2 versionless
sentences, plain-without-version, prefix rule). After: 15/15 pass.

### Performance (vs baseline / vs previous)

No flags. `prose_miss_long_us` +12.0% vs baseline (2,443 → 2,737 µs; two
runs: 2,735 and 2,739), `prose_hit_us` +8.5%, `trace_call_us` +9%. Every
other metric within noise.

Scope decision: a prototype that also added versioned
`creative\s+commons\s+by-xx\s*N\.N` forms (before old index 92) measured
+47% on `prose_miss_long_us` (the benchmark input is "creative commons "
repeated, which those patterns scan at every repetition). That would trip
the 30% rule, so it was **not** done; see decisions.

### Accuracy changes  (102 expected, 0 unexpected vs Step 04)

- 81 inputs move from a versionless CC prose key to the versioned key
  (mostly SPDX full names such as
  `Creative Commons Attribution Share Alike 4.0 International`, plus the
  curated sentences).
- 21 inputs move from the unknown fallback to `cc-by-N.N`: SPDX names such
  as `Creative Commons Attribution 3.0 Unported` and the curated sentence
  `…Attribution 4.0 International`. There was no plain long-form
  "attribution" pattern before; the task's own test list predicts this
  (`…Attribution 4.0 International` → `cc-by-4.0`). Leaving the fallback
  also flips `strict_ok` to True.

### Old tests changed  (expected 0 / unexpected 0)

No old prose test asserted a versionless key for an input containing a
version, so nothing is recorded as `EXPECTED (step 5)`.

### Notes / decisions needing the maintainer

- **Gap left open:** `…Creative Commons BY-SA 4.0 licence…` inside a
  sentence still gives `cc-by-sa` (the `creative\s+commons\s+by…` forms,
  old indices 92–97). Covering them with Option A costs about +47% on the
  long-miss path. **Option B** would cover both kinds at no miss-path cost:
  after a versionless CC prose hit, look for one `\b[1-4]\.[05]\b` in the
  input and use `f"{vkey}-{ver}"` if that key exists. Not implemented
  (only to be done if the maintainer chooses it).
- SPDX full names of **ported** CC licences (e.g.
  `Creative Commons Attribution 3.0 Australia`,
  `… Share Alike 3.0 Austria`) now resolve to the unported versioned key
  (`cc-by-3.0`, `cc-by-sa-3.0`); before, they were unknown or versionless.
  Curated aliases could map them to the exact ported keys.
- Harness: (1) Step 5's rule in `compare.py` also accepts the fallback →
  `cc-by-N.N` move. (2) A `strict_ok` flip is now treated as part of the
  step that moved the row out of the `unknown` fallback; before, only
  Step 3 could explain a flip, which wrongly marked these 21 rows
  UNEXPECTED in the incremental report. Re-checked: classifications of
  Steps 1–4 are unchanged.

### compare.py output: cumulative (vs baseline, first 60 expected rows)

**`baseline` → `05-versioned-prose`** (cumulative, rules of steps [1, 2, 3, 4, 5])

**Performance** (median; ±30% flags)

| metric | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| import_ms | 23.377 | 23.540 | +0.7 | ok |
| construct_ms | 12.478 | 12.103 | -3.0 | ok |
| memory_construct_kib | 3583.898 | 3585.910 | +0.1 | ok |
| cached_hit_us | 0.791 | 0.749 | -5.4 | ok |
| alias_hit_us | 3.237 | 3.144 | -2.9 | ok |
| registry_hit_us | 3.068 | 2.511 | -18.2 | ok |
| url_hit_us | 4.487 | 4.338 | -3.3 | ok |
| cc_jurisdiction_url_us | 4.938 | 4.892 | -0.9 | ok |
| prose_hit_us | 46.933 | 51.094 | +8.9 | ok |
| prose_miss_long_us | 2443.407 | 2737.007 | +12.0 | ok |
| unknown_short_us | 16.332 | 17.281 | +5.8 | ok |
| trace_call_us | 48.629 | 53.210 | +9.4 | ok |
| batch_corpus_ms | 0.300 | 0.298 | -0.7 | ok |

**Accuracy aggregates** (±30% flags)

| aggregate | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| inputs | 16299 | 16299 | +0.0 | ok |
| family_unknown | 12129 | 12108 | -0.2 | ok |
| strict_fail | 12129 | 1772 | -85.4 | FLAGGED |
| distinct_keys | 3665 | 3653 | -0.3 | ok |

**Accuracy changes** (10482 expected or new, 24 unexpected; by step: 1:13, 2:31, 3:10325, 3+4:11, 5:102)

| status | input | before | after |
| --- | --- | --- | --- |
| UNEXPECTED | `HTTPS://GITHUB.COM/OPENJDK/JDK/BLOB/6162E2C5213C5DD7C1127FD9616B543EFA898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/AGPL.TXT` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/GPL-3.0-STANDALONE.HTML` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL+GPL-3.0.TXT` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL-3.0-STANDALONE.HTML` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/GPL-2.0-STANDALONE.HTML` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1-STANDALONE.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Github.Com/Openjdk/Jdk/Blob/6162E2C5213C5Dd7C1127Fd9616B543Efa898962/License` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Agpl.Txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Gpl-3.0-Standalone.Html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl+Gpl-3.0.Txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl-3.0-Standalone.Html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Gpl-2.0-Standalone.Html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1-Standalone.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://github.com/openjdk/jdk/blob/6162e2c5213c5dd7c1127fd9616b543efa898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/agpl.txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/gpl-3.0-standalone.html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl+gpl-3.0.txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl-3.0-standalone.html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/gpl-2.0-standalone.html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1-standalone.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 3) | `0BSD` | ["0bsd", "0bsd", "unknown", null, null, false] | ["0bsd", "0bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `0Bsd` | ["0bsd", "0bsd", "unknown", null, null, false] | ["0bsd", "0bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-EXCEPTION` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-Exception` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-exception` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `3COM-MICROCODE` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3Com-Microcode` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3D-SLICER-1.0` | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, false] | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3D-Slicer-1.0` | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, false] | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3DSLICER-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3Dslicer-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3com-microcode` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3dslicer-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `4SUITE-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `4Suite-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `4suite-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-ICU-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-Icu-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-icu-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `A-STAR-LOGIC-MEMOIRE-TEMP` | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, false] | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, true] |
| EXPECTED (step 3) | `A-Star-Logic-Memoire-Temp` | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, false] | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, true] |
| EXPECTED (step 3) | `AAL` | ["aal", "aal", "unknown", null, null, false] | ["aal", "aal", "unknown", null, null, true] |
| EXPECTED (step 3) | `AARDVARK-PY-2014` | ["aardvark-py-2014", "aardvark-py-2014", "unknown", null, null, false] | ["aardvark-py-2014", "aardvark-py-2014", "unknown", null, null, true] |
| EXPECTED (step 3) | `ABRMS` | ["abrms", "abrms", "unknown", null, null, false] | ["abrms", "abrms", "unknown", null, null, true] |
| EXPECTED (step 3) | `ABSTYLES` | ["abstyles", "abstyles", "unknown", null, null, false] | ["abstyles", "abstyles", "unknown", null, null, true] |
| EXPECTED (step 3) | `AC3FILTER` | ["ac3filter", "ac3filter", "unknown", null, null, false] | ["ac3filter", "ac3filter", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACCELLERA-SYSTEMC` | ["accellera-systemc", "accellera-systemc", "unknown", null, null, false] | ["accellera-systemc", "accellera-systemc", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACDL-1.0` | ["acdl-1.0", "acdl-1.0", "unknown", null, null, false] | ["acdl-1.0", "acdl-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACE-TAO` | ["ace-tao", "ace-tao", "unknown", null, null, false] | ["ace-tao", "ace-tao", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACKI-NACKI-NODE-2024-10-04` | ["acki-nacki-node-2024-10-04", "acki-nacki-node-2024-10-04", "unknown", null, null, false] | ["acki-nacki-node-2024-10-04", "acki-nacki-node-2024-10-04", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACM-SLA` | ["acm-sla", "acm-sla", "unknown", null, null, false] | ["acm-sla", "acm-sla", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACRONAME-BDK` | ["acroname-bdk", "acroname-bdk", "unknown", null, null, false] | ["acroname-bdk", "acroname-bdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTER-PSL-1.0` | ["acter-psl-1.0", "acter-psl-1.0", "unknown", null, null, false] | ["acter-psl-1.0", "acter-psl-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVEPIECES-ENTERPRISE-2023` | ["activepieces-enterprise-2023", "activepieces-enterprise-2023", "unknown", null, null, false] | ["activepieces-enterprise-2023", "activepieces-enterprise-2023", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-COMMUNITY` | ["activestate-community", "activestate-community", "unknown", null, null, false] | ["activestate-community", "activestate-community", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-COMMUNITY-2012` | ["activestate-community-2012", "activestate-community-2012", "unknown", null, null, false] | ["activestate-community-2012", "activestate-community-2012", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-KOMODO-EDIT` | ["activestate-komodo-edit", "activestate-komodo-edit", "unknown", null, null, false] | ["activestate-komodo-edit", "activestate-komodo-edit", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVISION-EULA` | ["activision-eula", "activision-eula", "unknown", null, null, false] | ["activision-eula", "activision-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTUATE-BIRT-IHUB-FTYPE-SLA` | ["actuate-birt-ihub-ftype-sla", "actuate-birt-ihub-ftype-sla", "unknown", null, null, false] | ["actuate-birt-ihub-ftype-sla", "actuate-birt-ihub-ftype-sla", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADA-LINKING-EXCEPTION` | ["ada-linking-exception", "ada-linking-exception", "unknown", null, null, false] | ["ada-linking-exception", "ada-linking-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADACORE-DOC` | ["adacore-doc", "adacore-doc", "unknown", null, null, false] | ["adacore-doc", "adacore-doc", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPT-1.0` | ["adapt-1.0", "adapt-1.0", "unknown", null, null, false] | ["adapt-1.0", "adapt-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPTEC-DOWNLOADABLE` | ["adaptec-downloadable", "adaptec-downloadable", "unknown", null, null, false] | ["adaptec-downloadable", "adaptec-downloadable", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPTEC-EULA` | ["adaptec-eula", "adaptec-eula", "unknown", null, null, false] | ["adaptec-eula", "adaptec-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADCOLONY-TOS-2022` | ["adcolony-tos-2022", "adcolony-tos-2022", "unknown", null, null, false] | ["adcolony-tos-2022", "adcolony-tos-2022", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADDTHIS-MOBILE-SDK-1.0` | ["addthis-mobile-sdk-1.0", "addthis-mobile-sdk-1.0", "unknown", null, null, false] | ["addthis-mobile-sdk-1.0", "addthis-mobile-sdk-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD` | ["adi-bsd", "adi-bsd", "unknown", null, null, false] | ["adi-bsd", "adi-bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD-2011` | ["adi-bsd-2011", "adi-bsd-2011", "unknown", null, null, false] | ["adi-bsd-2011", "adi-bsd-2011", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD-2017` | ["adi-bsd-2017", "adi-bsd-2017", "unknown", null, null, false] | ["adi-bsd-2017", "adi-bsd-2017", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-2006` | ["adobe-2006", "adobe-2006", "unknown", null, null, false] | ["adobe-2006", "adobe-2006", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-ACROBAT-READER-EULA` | ["adobe-acrobat-reader-eula", "adobe-acrobat-reader-eula", "unknown", null, null, false] | ["adobe-acrobat-reader-eula", "adobe-acrobat-reader-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-AIR-SDK` | ["adobe-air-sdk", "adobe-air-sdk", "unknown", null, null, false] | ["adobe-air-sdk", "adobe-air-sdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-AIR-SDK-2014` | ["adobe-air-sdk-2014", "adobe-air-sdk-2014", "unknown", null, null, false] | ["adobe-air-sdk-2014", "adobe-air-sdk-2014", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-COLOR-PROFILE-BUNDLING` | ["adobe-color-profile-bundling", "adobe-color-profile-bundling", "unknown", null, null, false] | ["adobe-color-profile-bundling", "adobe-color-profile-bundling", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-COLOR-PROFILE-LICENSE` | ["adobe-color-profile-license", "adobe-color-profile-license", "unknown", null, null, false] | ["adobe-color-profile-license", "adobe-color-profile-license", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DISPLAY-POSTSCRIPT` | ["adobe-display-postscript", "adobe-display-postscript", "unknown", null, null, false] | ["adobe-display-postscript", "adobe-display-postscript", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DNG-SDK` | ["adobe-dng-sdk", "adobe-dng-sdk", "unknown", null, null, false] | ["adobe-dng-sdk", "adobe-dng-sdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DNG-SPEC-PATENT` | ["adobe-dng-spec-patent", "adobe-dng-spec-patent", "unknown", null, null, false] | ["adobe-dng-spec-patent", "adobe-dng-spec-patent", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-EULA` | ["adobe-eula", "adobe-eula", "unknown", null, null, false] | ["adobe-eula", "adobe-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-FLASH-PLAYER-EULA-21.0` | ["adobe-flash-player-eula-21.0", "adobe-flash-player-eula-21.0", "unknown", null, null, false] | ["adobe-flash-player-eula-21.0", "adobe-flash-player-eula-21.0", "unknown", null, null, true] |

… 10422 more expected changes (`--full`)

**Tests** base {'passed': 794, 'total': 794} → current {'passed': 862, 'failed': 7, 'total': 869}

Old tests: 787 passed, 7 not passing; new tests: 75/75 passed

| status | test | before | after |
| --- | --- | --- | --- |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[agpl-3.0+-agpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-2.0+-gpl-2.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-3.0+-gpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-2.1+-lgpl-2.1-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-3.0+-lgpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-False]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-True]` | passed | failed |

STATUS: FLAGGED

### compare.py output: incremental (vs Step 04, first 60 expected rows)

**`04-cc-only-jurisdiction` → `05-versioned-prose`** (incremental, rules of steps [5])

**Performance** (median; ±30% flags)

| metric | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| import_ms | 23.341 | 23.540 | +0.9 | ok |
| construct_ms | 12.110 | 12.103 | -0.1 | ok |
| memory_construct_kib | 3584.281 | 3585.910 | +0.0 | ok |
| cached_hit_us | 0.764 | 0.749 | -2.0 | ok |
| alias_hit_us | 3.117 | 3.144 | +0.9 | ok |
| registry_hit_us | 2.454 | 2.511 | +2.3 | ok |
| url_hit_us | 4.317 | 4.338 | +0.5 | ok |
| cc_jurisdiction_url_us | 4.737 | 4.892 | +3.3 | ok |
| prose_hit_us | 45.638 | 51.094 | +12.0 | ok |
| prose_miss_long_us | 2347.068 | 2737.007 | +16.6 | ok |
| unknown_short_us | 16.012 | 17.281 | +7.9 | ok |
| trace_call_us | 47.432 | 53.210 | +12.2 | ok |
| batch_corpus_ms | 0.281 | 0.298 | +5.9 | ok |

**Accuracy aggregates** (±30% flags)

| aggregate | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| inputs | 16299 | 16299 | +0.0 | ok |
| family_unknown | 12129 | 12108 | -0.2 | ok |
| strict_fail | 1793 | 1772 | -1.2 | ok |
| distinct_keys | 3664 | 3653 | -0.3 | ok |

**Accuracy changes** (102 expected or new, 0 unexpected; by step: 5:102)

| status | input | before | after |
| --- | --- | --- | --- |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION 1.0 GENERIC` | ["creative commons attribution 1.0 generic", "creative commons attribution 1.0 generic", "unknown", null, null, false] | ["cc-by-1.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION 2.0 GENERIC` | ["creative commons attribution 2.0 generic", "creative commons attribution 2.0 generic", "unknown", null, null, false] | ["cc-by-2.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION 2.5 AUSTRALIA` | ["creative commons attribution 2.5 australia", "creative commons attribution 2.5 australia", "unknown", null, null, false] | ["cc-by-2.5", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION 2.5 GENERIC` | ["creative commons attribution 2.5 generic", "creative commons attribution 2.5 generic", "unknown", null, null, false] | ["cc-by-2.5", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION 3.0 AUSTRALIA` | ["creative commons attribution 3.0 australia", "creative commons attribution 3.0 australia", "unknown", null, null, false] | ["cc-by-3.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION 3.0 AUSTRIA` | ["creative commons attribution 3.0 austria", "creative commons attribution 3.0 austria", "unknown", null, null, false] | ["cc-by-3.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION 3.0 GERMANY` | ["creative commons attribution 3.0 germany", "creative commons attribution 3.0 germany", "unknown", null, null, false] | ["cc-by-3.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION 3.0 NETHERLANDS` | ["creative commons attribution 3.0 netherlands", "creative commons attribution 3.0 netherlands", "unknown", null, null, false] | ["cc-by-3.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION 3.0 UNITED STATES` | ["creative commons attribution 3.0 united states", "creative commons attribution 3.0 united states", "unknown", null, null, false] | ["cc-by-3.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION 3.0 UNPORTED` | ["creative commons attribution 3.0 unported", "creative commons attribution 3.0 unported", "unknown", null, null, false] | ["cc-by-3.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NO DERIVATIVES 1.0 GENERIC` | ["cc-by-nd", "cc-by-nd", "cc", null, null, true] | ["cc-by-nd-1.0", "cc-by-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NO DERIVATIVES 2.0 GENERIC` | ["cc-by-nd", "cc-by-nd", "cc", null, null, true] | ["cc-by-nd-2.0", "cc-by-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NO DERIVATIVES 2.5 GENERIC` | ["cc-by-nd", "cc-by-nd", "cc", null, null, true] | ["cc-by-nd-2.5", "cc-by-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NO DERIVATIVES 3.0 GERMANY` | ["cc-by-nd", "cc-by-nd", "cc", null, null, true] | ["cc-by-nd-3.0", "cc-by-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NO DERIVATIVES 3.0 UNPORTED` | ["cc-by-nd", "cc-by-nd", "cc", null, null, true] | ["cc-by-nd-3.0", "cc-by-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NO DERIVATIVES 4.0 INTERNATIONAL` | ["cc-by-nd", "cc-by-nd", "cc", null, null, true] | ["cc-by-nd-4.0", "cc-by-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL 1.0 GENERIC` | ["cc-by-nc", "cc-by-nc", "cc", null, null, true] | ["cc-by-nc-1.0", "cc-by-nc", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL 2.0 GENERIC` | ["cc-by-nc", "cc-by-nc", "cc", null, null, true] | ["cc-by-nc-2.0", "cc-by-nc", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL 2.5 GENERIC` | ["cc-by-nc", "cc-by-nc", "cc", null, null, true] | ["cc-by-nc-2.5", "cc-by-nc", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL 3.0 GERMANY` | ["cc-by-nc", "cc-by-nc", "cc", null, null, true] | ["cc-by-nc-3.0", "cc-by-nc", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL 3.0 UNPORTED` | ["cc-by-nc", "cc-by-nc", "cc", null, null, true] | ["cc-by-nc-3.0", "cc-by-nc", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL 4.0 INTERNATIONAL` | ["cc-by-nc", "cc-by-nc", "cc", null, null, true] | ["cc-by-nc-4.0", "cc-by-nc", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL NO DERIVATIVES 1.0 GENERIC` | ["cc-by-nc-nd", "cc-by-nc-nd", "cc", null, null, true] | ["cc-by-nc-nd-1.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL NO DERIVATIVES 2.0 GENERIC` | ["cc-by-nc-nd", "cc-by-nc-nd", "cc", null, null, true] | ["cc-by-nc-nd-2.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL NO DERIVATIVES 2.5 GENERIC` | ["cc-by-nc-nd", "cc-by-nc-nd", "cc", null, null, true] | ["cc-by-nc-nd-2.5", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL NO DERIVATIVES 3.0 GERMANY` | ["cc-by-nc-nd", "cc-by-nc-nd", "cc", null, null, true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL NO DERIVATIVES 3.0 IGO` | ["cc-by-nc-nd", "cc-by-nc-nd", "cc", null, null, true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL NO DERIVATIVES 3.0 UNPORTED` | ["cc-by-nc-nd", "cc-by-nc-nd", "cc", null, null, true] | ["cc-by-nc-nd-3.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL NO DERIVATIVES 4.0 INTERNATIONAL` | ["cc-by-nc-nd", "cc-by-nc-nd", "cc", null, null, true] | ["cc-by-nc-nd-4.0", "cc-by-nc-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL SHARE ALIKE 1.0 GENERIC` | ["cc-by-nc-sa", "cc-by-nc-sa", "cc", null, null, true] | ["cc-by-nc-sa-1.0", "cc-by-nc-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL SHARE ALIKE 2.0 ENGLAND AND WALES` | ["cc-by-nc-sa", "cc-by-nc-sa", "cc", null, null, true] | ["cc-by-nc-sa-2.0", "cc-by-nc-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL SHARE ALIKE 2.0 GENERIC` | ["cc-by-nc-sa", "cc-by-nc-sa", "cc", null, null, true] | ["cc-by-nc-sa-2.0", "cc-by-nc-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL SHARE ALIKE 2.0 GERMANY` | ["cc-by-nc-sa", "cc-by-nc-sa", "cc", null, null, true] | ["cc-by-nc-sa-2.0", "cc-by-nc-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL SHARE ALIKE 2.5 GENERIC` | ["cc-by-nc-sa", "cc-by-nc-sa", "cc", null, null, true] | ["cc-by-nc-sa-2.5", "cc-by-nc-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL SHARE ALIKE 3.0 GERMANY` | ["cc-by-nc-sa", "cc-by-nc-sa", "cc", null, null, true] | ["cc-by-nc-sa-3.0", "cc-by-nc-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL SHARE ALIKE 3.0 IGO` | ["cc-by-nc-sa", "cc-by-nc-sa", "cc", null, null, true] | ["cc-by-nc-sa-3.0", "cc-by-nc-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL SHARE ALIKE 3.0 UNPORTED` | ["cc-by-nc-sa", "cc-by-nc-sa", "cc", null, null, true] | ["cc-by-nc-sa-3.0", "cc-by-nc-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION NON COMMERCIAL SHARE ALIKE 4.0 INTERNATIONAL` | ["cc-by-nc-sa", "cc-by-nc-sa", "cc", null, null, true] | ["cc-by-nc-sa-4.0", "cc-by-nc-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION SHARE ALIKE 1.0 GENERIC` | ["cc-by-sa", "cc-by-sa", "cc", null, null, true] | ["cc-by-sa-1.0", "cc-by-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION SHARE ALIKE 2.0 ENGLAND AND WALES` | ["cc-by-sa", "cc-by-sa", "cc", null, null, true] | ["cc-by-sa-2.0", "cc-by-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION SHARE ALIKE 2.0 GENERIC` | ["cc-by-sa", "cc-by-sa", "cc", null, null, true] | ["cc-by-sa-2.0", "cc-by-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION SHARE ALIKE 2.5 GENERIC` | ["cc-by-sa", "cc-by-sa", "cc", null, null, true] | ["cc-by-sa-2.5", "cc-by-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION SHARE ALIKE 3.0 AUSTRIA` | ["cc-by-sa", "cc-by-sa", "cc", null, null, true] | ["cc-by-sa-3.0", "cc-by-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION SHARE ALIKE 3.0 GERMANY` | ["cc-by-sa", "cc-by-sa", "cc", null, null, true] | ["cc-by-sa-3.0", "cc-by-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION SHARE ALIKE 3.0 UNPORTED` | ["cc-by-sa", "cc-by-sa", "cc", null, null, true] | ["cc-by-sa-3.0", "cc-by-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION SHARE ALIKE 4.0 INTERNATIONAL` | ["cc-by-sa", "cc-by-sa", "cc", null, null, true] | ["cc-by-sa-4.0", "cc-by-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `CREATIVE COMMONS ATTRIBUTION-NONCOMMERCIAL-SHAREALIKE 2.0 FRANCE` | ["cc-by-nc-sa", "cc-by-nc-sa", "cc", null, null, true] | ["cc-by-nc-sa-2.0", "cc-by-nc-sa", "cc", null, null, true] |
| EXPECTED (step 5) | `Creative Commons Attribution 1.0 Generic` | ["creative commons attribution 1.0 generic", "creative commons attribution 1.0 generic", "unknown", null, null, false] | ["cc-by-1.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `Creative Commons Attribution 2.0 Generic` | ["creative commons attribution 2.0 generic", "creative commons attribution 2.0 generic", "unknown", null, null, false] | ["cc-by-2.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `Creative Commons Attribution 2.5 Australia` | ["creative commons attribution 2.5 australia", "creative commons attribution 2.5 australia", "unknown", null, null, false] | ["cc-by-2.5", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `Creative Commons Attribution 2.5 Generic` | ["creative commons attribution 2.5 generic", "creative commons attribution 2.5 generic", "unknown", null, null, false] | ["cc-by-2.5", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `Creative Commons Attribution 3.0 Australia` | ["creative commons attribution 3.0 australia", "creative commons attribution 3.0 australia", "unknown", null, null, false] | ["cc-by-3.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `Creative Commons Attribution 3.0 Austria` | ["creative commons attribution 3.0 austria", "creative commons attribution 3.0 austria", "unknown", null, null, false] | ["cc-by-3.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `Creative Commons Attribution 3.0 Germany` | ["creative commons attribution 3.0 germany", "creative commons attribution 3.0 germany", "unknown", null, null, false] | ["cc-by-3.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `Creative Commons Attribution 3.0 Netherlands` | ["creative commons attribution 3.0 netherlands", "creative commons attribution 3.0 netherlands", "unknown", null, null, false] | ["cc-by-3.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `Creative Commons Attribution 3.0 United States` | ["creative commons attribution 3.0 united states", "creative commons attribution 3.0 united states", "unknown", null, null, false] | ["cc-by-3.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `Creative Commons Attribution 3.0 Unported` | ["creative commons attribution 3.0 unported", "creative commons attribution 3.0 unported", "unknown", null, null, false] | ["cc-by-3.0", "cc-by", "cc", null, null, true] |
| EXPECTED (step 5) | `Creative Commons Attribution No Derivatives 1.0 Generic` | ["cc-by-nd", "cc-by-nd", "cc", null, null, true] | ["cc-by-nd-1.0", "cc-by-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `Creative Commons Attribution No Derivatives 2.0 Generic` | ["cc-by-nd", "cc-by-nd", "cc", null, null, true] | ["cc-by-nd-2.0", "cc-by-nd", "cc", null, null, true] |
| EXPECTED (step 5) | `Creative Commons Attribution No Derivatives 2.5 Generic` | ["cc-by-nd", "cc-by-nd", "cc", null, null, true] | ["cc-by-nd-2.5", "cc-by-nd", "cc", null, null, true] |

… 42 more expected changes (`--full`)

**Tests** base {'passed': 847, 'failed': 7, 'total': 854} → current {'passed': 862, 'failed': 7, 'total': 869}

Old tests: 847 passed, 7 not passing; new tests: 15/15 passed

No old test changed outcome.

STATUS: OK

## Step 06 — Trace line numbers with custom prose plugins   (commit 28518e9)   STATUS: OK

Change (trace-only; the untraced hot path is untouched):

- `LicenceNormaliser.__init__` records how many patterns each prose plugin
  contributed (`_prose_counts`, one `append` per plugin).
- `_load_alias_lines()` (lazy, first traced call only): a prose plugin
  **without** `load_prose_with_lines` now contributes its own patterns
  with line `None`, so later plugins keep their indices. Trace shows no
  line for such a plugin instead of a wrong one. About 8 lines of code, so
  the patch route was taken rather than the documentation fallback.
- **Second, related defect fixed in the same place:**
  `ProseParser.load_prose_with_lines()` found each pattern's line by the
  first 30 characters of its JSON string, so patterns sharing a prefix all
  reported the first sibling's line. This was **pre-existing** (41 of 148
  patterns reported a wrong line at `c400d99`) and Step 05's versioned
  patterns raised it to 69 of 178. It also **masked** the Step 6 bug: with
  a 2-pattern custom plugin first, the ShareAlike 4.0 sentence was shifted
  onto `cc-by-sa-2.5`, whose prefix lookup returned the 4.0 line anyway.
  The lookup now matches the full serialized pattern, scanning forward in
  file order (duplicate patterns get their own lines), with the old prefix
  lookup kept as a fallback for unusual formatting. Result: 0 of 178 wrong,
  178 distinct lines.

New tests (`test_review_trace.py`), run before the fix: 4 FAILED
(ShareAlike 3.0 with and without the custom plugin: prefix lookup;
`cc by-nc 4.0` with the custom plugin: index shift; the custom plugin's own
match reported line 2 instead of `None`), 4 passed (including the
ShareAlike 4.0 case, masked as described). After: 8/8 pass. Expected lines
are read from `prose_patterns.json`, not hard-coded.

### Performance (vs baseline / vs previous)

No flags. Two runs recorded. `trace_call_us` +2% vs Step 05 (lines are
loaded once, before the timed loop). `construct_ms` read +9.3% vs Step 05
in both runs; a back-to-back A/B of the Step 05 and Step 06 trees on the
same machine gave 13.04 vs 13.44 ms, 12.87 vs 13.08 ms and 13.23 vs
13.57 ms, i.e. most of the change is machine drift during the session
(Step 05's own code now also measures ~13 ms, not 12.1). The remaining
2–3% is within noise. `import_ms` run-1 +9% was noise (run-2: 23.45 ms).

### Accuracy changes  (0 expected, 0 unexpected vs Step 05)

### Old tests changed  (expected 0 / unexpected 0)

### Notes / decisions needing the maintainer

- A custom plugin that implements `load_prose_with_lines` is still
  labelled `prose_patterns.json` as its source file by trace (pre-existing;
  the file name is hard-coded in `_resolve_with_trace`). Not changed.
- After the benchmark runs, `zip(..., strict=True)` was added in
  `_load_alias_lines` for ruff B905 (both lists are built in the same
  loop). Trace-only, lazily loaded; full suite re-run: 870 passed, the same
  7 expected failures.

### compare.py output: cumulative (vs baseline, first 60 expected rows)

**`baseline` → `06-trace-prose-lines`** (cumulative, rules of steps [1, 2, 3, 4, 5, 6])

**Performance** (median; ±30% flags)

| metric | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| import_ms | 23.377 | 24.512 | +4.9 | ok |
| construct_ms | 12.478 | 13.230 | +6.0 | ok |
| memory_construct_kib | 3583.898 | 3585.987 | +0.1 | ok |
| cached_hit_us | 0.791 | 0.773 | -2.3 | ok |
| alias_hit_us | 3.237 | 3.238 | +0.0 | ok |
| registry_hit_us | 3.068 | 2.558 | -16.6 | ok |
| url_hit_us | 4.487 | 4.520 | +0.7 | ok |
| cc_jurisdiction_url_us | 4.938 | 4.953 | +0.3 | ok |
| prose_hit_us | 46.933 | 52.751 | +12.4 | ok |
| prose_miss_long_us | 2443.407 | 2835.734 | +16.1 | ok |
| unknown_short_us | 16.332 | 17.864 | +9.4 | ok |
| trace_call_us | 48.629 | 54.656 | +12.4 | ok |
| batch_corpus_ms | 0.300 | 0.310 | +3.4 | ok |

**Accuracy aggregates** (±30% flags)

| aggregate | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| inputs | 16299 | 16299 | +0.0 | ok |
| family_unknown | 12129 | 12108 | -0.2 | ok |
| strict_fail | 12129 | 1772 | -85.4 | FLAGGED |
| distinct_keys | 3665 | 3653 | -0.3 | ok |

**Accuracy changes** (10482 expected or new, 24 unexpected; by step: 1:13, 2:31, 3:10325, 3+4:11, 5:102)

| status | input | before | after |
| --- | --- | --- | --- |
| UNEXPECTED | `HTTPS://GITHUB.COM/OPENJDK/JDK/BLOB/6162E2C5213C5DD7C1127FD9616B543EFA898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/AGPL.TXT` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/GPL-3.0-STANDALONE.HTML` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL+GPL-3.0.TXT` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL-3.0-STANDALONE.HTML` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/GPL-2.0-STANDALONE.HTML` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1-STANDALONE.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Github.Com/Openjdk/Jdk/Blob/6162E2C5213C5Dd7C1127Fd9616B543Efa898962/License` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Agpl.Txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Gpl-3.0-Standalone.Html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl+Gpl-3.0.Txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl-3.0-Standalone.Html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Gpl-2.0-Standalone.Html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1-Standalone.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://github.com/openjdk/jdk/blob/6162e2c5213c5dd7c1127fd9616b543efa898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/agpl.txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/gpl-3.0-standalone.html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl+gpl-3.0.txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl-3.0-standalone.html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/gpl-2.0-standalone.html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1-standalone.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 3) | `0BSD` | ["0bsd", "0bsd", "unknown", null, null, false] | ["0bsd", "0bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `0Bsd` | ["0bsd", "0bsd", "unknown", null, null, false] | ["0bsd", "0bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-EXCEPTION` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-Exception` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-exception` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `3COM-MICROCODE` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3Com-Microcode` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3D-SLICER-1.0` | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, false] | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3D-Slicer-1.0` | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, false] | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3DSLICER-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3Dslicer-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3com-microcode` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3dslicer-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `4SUITE-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `4Suite-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `4suite-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-ICU-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-Icu-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-icu-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `A-STAR-LOGIC-MEMOIRE-TEMP` | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, false] | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, true] |
| EXPECTED (step 3) | `A-Star-Logic-Memoire-Temp` | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, false] | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, true] |
| EXPECTED (step 3) | `AAL` | ["aal", "aal", "unknown", null, null, false] | ["aal", "aal", "unknown", null, null, true] |
| EXPECTED (step 3) | `AARDVARK-PY-2014` | ["aardvark-py-2014", "aardvark-py-2014", "unknown", null, null, false] | ["aardvark-py-2014", "aardvark-py-2014", "unknown", null, null, true] |
| EXPECTED (step 3) | `ABRMS` | ["abrms", "abrms", "unknown", null, null, false] | ["abrms", "abrms", "unknown", null, null, true] |
| EXPECTED (step 3) | `ABSTYLES` | ["abstyles", "abstyles", "unknown", null, null, false] | ["abstyles", "abstyles", "unknown", null, null, true] |
| EXPECTED (step 3) | `AC3FILTER` | ["ac3filter", "ac3filter", "unknown", null, null, false] | ["ac3filter", "ac3filter", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACCELLERA-SYSTEMC` | ["accellera-systemc", "accellera-systemc", "unknown", null, null, false] | ["accellera-systemc", "accellera-systemc", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACDL-1.0` | ["acdl-1.0", "acdl-1.0", "unknown", null, null, false] | ["acdl-1.0", "acdl-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACE-TAO` | ["ace-tao", "ace-tao", "unknown", null, null, false] | ["ace-tao", "ace-tao", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACKI-NACKI-NODE-2024-10-04` | ["acki-nacki-node-2024-10-04", "acki-nacki-node-2024-10-04", "unknown", null, null, false] | ["acki-nacki-node-2024-10-04", "acki-nacki-node-2024-10-04", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACM-SLA` | ["acm-sla", "acm-sla", "unknown", null, null, false] | ["acm-sla", "acm-sla", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACRONAME-BDK` | ["acroname-bdk", "acroname-bdk", "unknown", null, null, false] | ["acroname-bdk", "acroname-bdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTER-PSL-1.0` | ["acter-psl-1.0", "acter-psl-1.0", "unknown", null, null, false] | ["acter-psl-1.0", "acter-psl-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVEPIECES-ENTERPRISE-2023` | ["activepieces-enterprise-2023", "activepieces-enterprise-2023", "unknown", null, null, false] | ["activepieces-enterprise-2023", "activepieces-enterprise-2023", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-COMMUNITY` | ["activestate-community", "activestate-community", "unknown", null, null, false] | ["activestate-community", "activestate-community", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-COMMUNITY-2012` | ["activestate-community-2012", "activestate-community-2012", "unknown", null, null, false] | ["activestate-community-2012", "activestate-community-2012", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-KOMODO-EDIT` | ["activestate-komodo-edit", "activestate-komodo-edit", "unknown", null, null, false] | ["activestate-komodo-edit", "activestate-komodo-edit", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVISION-EULA` | ["activision-eula", "activision-eula", "unknown", null, null, false] | ["activision-eula", "activision-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTUATE-BIRT-IHUB-FTYPE-SLA` | ["actuate-birt-ihub-ftype-sla", "actuate-birt-ihub-ftype-sla", "unknown", null, null, false] | ["actuate-birt-ihub-ftype-sla", "actuate-birt-ihub-ftype-sla", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADA-LINKING-EXCEPTION` | ["ada-linking-exception", "ada-linking-exception", "unknown", null, null, false] | ["ada-linking-exception", "ada-linking-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADACORE-DOC` | ["adacore-doc", "adacore-doc", "unknown", null, null, false] | ["adacore-doc", "adacore-doc", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPT-1.0` | ["adapt-1.0", "adapt-1.0", "unknown", null, null, false] | ["adapt-1.0", "adapt-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPTEC-DOWNLOADABLE` | ["adaptec-downloadable", "adaptec-downloadable", "unknown", null, null, false] | ["adaptec-downloadable", "adaptec-downloadable", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPTEC-EULA` | ["adaptec-eula", "adaptec-eula", "unknown", null, null, false] | ["adaptec-eula", "adaptec-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADCOLONY-TOS-2022` | ["adcolony-tos-2022", "adcolony-tos-2022", "unknown", null, null, false] | ["adcolony-tos-2022", "adcolony-tos-2022", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADDTHIS-MOBILE-SDK-1.0` | ["addthis-mobile-sdk-1.0", "addthis-mobile-sdk-1.0", "unknown", null, null, false] | ["addthis-mobile-sdk-1.0", "addthis-mobile-sdk-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD` | ["adi-bsd", "adi-bsd", "unknown", null, null, false] | ["adi-bsd", "adi-bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD-2011` | ["adi-bsd-2011", "adi-bsd-2011", "unknown", null, null, false] | ["adi-bsd-2011", "adi-bsd-2011", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD-2017` | ["adi-bsd-2017", "adi-bsd-2017", "unknown", null, null, false] | ["adi-bsd-2017", "adi-bsd-2017", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-2006` | ["adobe-2006", "adobe-2006", "unknown", null, null, false] | ["adobe-2006", "adobe-2006", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-ACROBAT-READER-EULA` | ["adobe-acrobat-reader-eula", "adobe-acrobat-reader-eula", "unknown", null, null, false] | ["adobe-acrobat-reader-eula", "adobe-acrobat-reader-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-AIR-SDK` | ["adobe-air-sdk", "adobe-air-sdk", "unknown", null, null, false] | ["adobe-air-sdk", "adobe-air-sdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-AIR-SDK-2014` | ["adobe-air-sdk-2014", "adobe-air-sdk-2014", "unknown", null, null, false] | ["adobe-air-sdk-2014", "adobe-air-sdk-2014", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-COLOR-PROFILE-BUNDLING` | ["adobe-color-profile-bundling", "adobe-color-profile-bundling", "unknown", null, null, false] | ["adobe-color-profile-bundling", "adobe-color-profile-bundling", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-COLOR-PROFILE-LICENSE` | ["adobe-color-profile-license", "adobe-color-profile-license", "unknown", null, null, false] | ["adobe-color-profile-license", "adobe-color-profile-license", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DISPLAY-POSTSCRIPT` | ["adobe-display-postscript", "adobe-display-postscript", "unknown", null, null, false] | ["adobe-display-postscript", "adobe-display-postscript", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DNG-SDK` | ["adobe-dng-sdk", "adobe-dng-sdk", "unknown", null, null, false] | ["adobe-dng-sdk", "adobe-dng-sdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DNG-SPEC-PATENT` | ["adobe-dng-spec-patent", "adobe-dng-spec-patent", "unknown", null, null, false] | ["adobe-dng-spec-patent", "adobe-dng-spec-patent", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-EULA` | ["adobe-eula", "adobe-eula", "unknown", null, null, false] | ["adobe-eula", "adobe-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-FLASH-PLAYER-EULA-21.0` | ["adobe-flash-player-eula-21.0", "adobe-flash-player-eula-21.0", "unknown", null, null, false] | ["adobe-flash-player-eula-21.0", "adobe-flash-player-eula-21.0", "unknown", null, null, true] |

… 10422 more expected changes (`--full`)

**Tests** base {'passed': 794, 'total': 794} → current {'passed': 870, 'failed': 7, 'total': 877}

Old tests: 787 passed, 7 not passing; new tests: 83/83 passed

| status | test | before | after |
| --- | --- | --- | --- |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[agpl-3.0+-agpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-2.0+-gpl-2.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-3.0+-gpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-2.1+-lgpl-2.1-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-3.0+-lgpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-False]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-True]` | passed | failed |

STATUS: FLAGGED

### compare.py output: incremental (vs Step 05)

**`05-versioned-prose` → `06-trace-prose-lines`** (incremental, rules of steps [6])

**Performance** (median; ±30% flags)

| metric | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| import_ms | 23.540 | 24.512 | +4.1 | ok |
| construct_ms | 12.103 | 13.230 | +9.3 | ok |
| memory_construct_kib | 3585.910 | 3585.987 | +0.0 | ok |
| cached_hit_us | 0.749 | 0.773 | +3.2 | ok |
| alias_hit_us | 3.144 | 3.238 | +3.0 | ok |
| registry_hit_us | 2.511 | 2.558 | +1.8 | ok |
| url_hit_us | 4.338 | 4.520 | +4.2 | ok |
| cc_jurisdiction_url_us | 4.892 | 4.953 | +1.2 | ok |
| prose_hit_us | 51.094 | 52.751 | +3.2 | ok |
| prose_miss_long_us | 2737.007 | 2835.734 | +3.6 | ok |
| unknown_short_us | 17.281 | 17.864 | +3.4 | ok |
| trace_call_us | 53.210 | 54.656 | +2.7 | ok |
| batch_corpus_ms | 0.298 | 0.310 | +4.1 | ok |

**Accuracy aggregates** (±30% flags)

| aggregate | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| inputs | 16299 | 16299 | +0.0 | ok |
| family_unknown | 12108 | 12108 | +0.0 | ok |
| strict_fail | 1772 | 1772 | +0.0 | ok |
| distinct_keys | 3653 | 3653 | +0.0 | ok |

**Accuracy changes** (0 expected or new, 0 unexpected; by step: none)

**Tests** base {'passed': 862, 'failed': 7, 'total': 869} → current {'passed': 870, 'failed': 7, 'total': 877}

Old tests: 862 passed, 7 not passing; new tests: 8/8 passed

No old test changed outcome.

STATUS: OK

## Final report

### 1. Cumulative comparison (baseline `c400d99` → Step 06)

Below is the `compare.py baseline results/06-trace-prose-lines --step 6`
output. It lists every performance metric, aggregate, UNEXPECTED row and
test change; expected rows are cut after 60. The complete `--full` output
(10,513 changed or new rows) is stored as
`results/06-trace-prose-lines/compare-vs-baseline-full.md.gz` (inline, it
would exceed the repository's 1 MB file limit).

**`baseline` → `06-trace-prose-lines`** (cumulative, rules of steps [1, 2, 3, 4, 5, 6])

**Performance** (median; ±30% flags)

| metric | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| import_ms | 23.377 | 24.512 | +4.9 | ok |
| construct_ms | 12.478 | 13.230 | +6.0 | ok |
| memory_construct_kib | 3583.898 | 3585.987 | +0.1 | ok |
| cached_hit_us | 0.791 | 0.773 | -2.3 | ok |
| alias_hit_us | 3.237 | 3.238 | +0.0 | ok |
| registry_hit_us | 3.068 | 2.558 | -16.6 | ok |
| url_hit_us | 4.487 | 4.520 | +0.7 | ok |
| cc_jurisdiction_url_us | 4.938 | 4.953 | +0.3 | ok |
| prose_hit_us | 46.933 | 52.751 | +12.4 | ok |
| prose_miss_long_us | 2443.407 | 2835.734 | +16.1 | ok |
| unknown_short_us | 16.332 | 17.864 | +9.4 | ok |
| trace_call_us | 48.629 | 54.656 | +12.4 | ok |
| batch_corpus_ms | 0.300 | 0.310 | +3.4 | ok |

**Accuracy aggregates** (±30% flags)

| aggregate | base | current | Δ% | status |
| --- | ---: | ---: | ---: | --- |
| inputs | 16299 | 16299 | +0.0 | ok |
| family_unknown | 12129 | 12108 | -0.2 | ok |
| strict_fail | 12129 | 1772 | -85.4 | FLAGGED |
| distinct_keys | 3665 | 3653 | -0.3 | ok |

**Accuracy changes** (10482 expected or new, 24 unexpected; by step: 1:13, 2:31, 3:10325, 3+4:11, 5:102)

| status | input | before | after |
| --- | --- | --- | --- |
| UNEXPECTED | `HTTPS://GITHUB.COM/OPENJDK/JDK/BLOB/6162E2C5213C5DD7C1127FD9616B543EFA898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/AGPL.TXT` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/GPL-3.0-STANDALONE.HTML` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL+GPL-3.0.TXT` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/LGPL-3.0-STANDALONE.HTML` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/GPL-2.0-STANDALONE.HTML` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1-STANDALONE.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `HTTPS://WWW.GNU.ORG/LICENSES/OLD-LICENSES/LGPL-2.1.HTML` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Github.Com/Openjdk/Jdk/Blob/6162E2C5213C5Dd7C1127Fd9616B543Efa898962/License` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Agpl.Txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Gpl-3.0-Standalone.Html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl+Gpl-3.0.Txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Lgpl-3.0-Standalone.Html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Gpl-2.0-Standalone.Html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1-Standalone.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `Https://Www.Gnu.Org/Licenses/Old-Licenses/Lgpl-2.1.Html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://github.com/openjdk/jdk/blob/6162e2c5213c5dd7c1127fd9616b543efa898962/LICENSE` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/agpl.txt` | ["agpl-3.0-or-later", "agpl-3.0-or-later", "copyleft", null, null, true] | ["agpl-3.0-or-later", "agpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/gpl-3.0-standalone.html` | ["gpl-3.0-or-later", "gpl-3.0-or-later", "copyleft", null, null, true] | ["gpl-3.0-or-later", "gpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl+gpl-3.0.txt` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/lgpl-3.0-standalone.html` | ["lgpl-3.0-or-later", "lgpl-3.0-or-later", "copyleft", null, null, true] | ["lgpl-3.0-or-later", "lgpl-3", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/gpl-2.0-standalone.html` | ["gpl-2.0-or-later", "gpl-2.0-or-later", "copyleft", null, null, true] | ["gpl-2.0-or-later", "gpl-2", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1-standalone.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| UNEXPECTED | `https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html` | ["lgpl-2.1-or-later", "lgpl-2.1-or-later", "copyleft", null, null, true] | ["lgpl-2.1-or-later", "lgpl-2.1", "copyleft", null, null, true] |
| EXPECTED (step 3) | `0BSD` | ["0bsd", "0bsd", "unknown", null, null, false] | ["0bsd", "0bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `0Bsd` | ["0bsd", "0bsd", "unknown", null, null, false] | ["0bsd", "0bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-EXCEPTION` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-Exception` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `389-exception` | ["389-exception", "389-exception", "unknown", null, null, false] | ["389-exception", "389-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `3COM-MICROCODE` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3Com-Microcode` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3D-SLICER-1.0` | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, false] | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3D-Slicer-1.0` | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, false] | ["3d-slicer-1.0", "3d-slicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3DSLICER-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3Dslicer-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `3com-microcode` | ["3com-microcode", "3com-microcode", "unknown", null, null, false] | ["3com-microcode", "3com-microcode", "unknown", null, null, true] |
| EXPECTED (step 3) | `3dslicer-1.0` | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, false] | ["3dslicer-1.0", "3dslicer-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `4SUITE-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `4Suite-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `4suite-1.1` | ["4suite-1.1", "4suite-1.1", "unknown", null, null, false] | ["4suite-1.1", "4suite-1.1", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-ICU-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-Icu-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `996-icu-1.0` | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, false] | ["996-icu-1.0", "996-icu-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `A-STAR-LOGIC-MEMOIRE-TEMP` | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, false] | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, true] |
| EXPECTED (step 3) | `A-Star-Logic-Memoire-Temp` | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, false] | ["a-star-logic-memoire-temp", "a-star-logic-memoire-temp", "unknown", null, null, true] |
| EXPECTED (step 3) | `AAL` | ["aal", "aal", "unknown", null, null, false] | ["aal", "aal", "unknown", null, null, true] |
| EXPECTED (step 3) | `AARDVARK-PY-2014` | ["aardvark-py-2014", "aardvark-py-2014", "unknown", null, null, false] | ["aardvark-py-2014", "aardvark-py-2014", "unknown", null, null, true] |
| EXPECTED (step 3) | `ABRMS` | ["abrms", "abrms", "unknown", null, null, false] | ["abrms", "abrms", "unknown", null, null, true] |
| EXPECTED (step 3) | `ABSTYLES` | ["abstyles", "abstyles", "unknown", null, null, false] | ["abstyles", "abstyles", "unknown", null, null, true] |
| EXPECTED (step 3) | `AC3FILTER` | ["ac3filter", "ac3filter", "unknown", null, null, false] | ["ac3filter", "ac3filter", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACCELLERA-SYSTEMC` | ["accellera-systemc", "accellera-systemc", "unknown", null, null, false] | ["accellera-systemc", "accellera-systemc", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACDL-1.0` | ["acdl-1.0", "acdl-1.0", "unknown", null, null, false] | ["acdl-1.0", "acdl-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACE-TAO` | ["ace-tao", "ace-tao", "unknown", null, null, false] | ["ace-tao", "ace-tao", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACKI-NACKI-NODE-2024-10-04` | ["acki-nacki-node-2024-10-04", "acki-nacki-node-2024-10-04", "unknown", null, null, false] | ["acki-nacki-node-2024-10-04", "acki-nacki-node-2024-10-04", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACM-SLA` | ["acm-sla", "acm-sla", "unknown", null, null, false] | ["acm-sla", "acm-sla", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACRONAME-BDK` | ["acroname-bdk", "acroname-bdk", "unknown", null, null, false] | ["acroname-bdk", "acroname-bdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTER-PSL-1.0` | ["acter-psl-1.0", "acter-psl-1.0", "unknown", null, null, false] | ["acter-psl-1.0", "acter-psl-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVEPIECES-ENTERPRISE-2023` | ["activepieces-enterprise-2023", "activepieces-enterprise-2023", "unknown", null, null, false] | ["activepieces-enterprise-2023", "activepieces-enterprise-2023", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-COMMUNITY` | ["activestate-community", "activestate-community", "unknown", null, null, false] | ["activestate-community", "activestate-community", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-COMMUNITY-2012` | ["activestate-community-2012", "activestate-community-2012", "unknown", null, null, false] | ["activestate-community-2012", "activestate-community-2012", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVESTATE-KOMODO-EDIT` | ["activestate-komodo-edit", "activestate-komodo-edit", "unknown", null, null, false] | ["activestate-komodo-edit", "activestate-komodo-edit", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTIVISION-EULA` | ["activision-eula", "activision-eula", "unknown", null, null, false] | ["activision-eula", "activision-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ACTUATE-BIRT-IHUB-FTYPE-SLA` | ["actuate-birt-ihub-ftype-sla", "actuate-birt-ihub-ftype-sla", "unknown", null, null, false] | ["actuate-birt-ihub-ftype-sla", "actuate-birt-ihub-ftype-sla", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADA-LINKING-EXCEPTION` | ["ada-linking-exception", "ada-linking-exception", "unknown", null, null, false] | ["ada-linking-exception", "ada-linking-exception", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADACORE-DOC` | ["adacore-doc", "adacore-doc", "unknown", null, null, false] | ["adacore-doc", "adacore-doc", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPT-1.0` | ["adapt-1.0", "adapt-1.0", "unknown", null, null, false] | ["adapt-1.0", "adapt-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPTEC-DOWNLOADABLE` | ["adaptec-downloadable", "adaptec-downloadable", "unknown", null, null, false] | ["adaptec-downloadable", "adaptec-downloadable", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADAPTEC-EULA` | ["adaptec-eula", "adaptec-eula", "unknown", null, null, false] | ["adaptec-eula", "adaptec-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADCOLONY-TOS-2022` | ["adcolony-tos-2022", "adcolony-tos-2022", "unknown", null, null, false] | ["adcolony-tos-2022", "adcolony-tos-2022", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADDTHIS-MOBILE-SDK-1.0` | ["addthis-mobile-sdk-1.0", "addthis-mobile-sdk-1.0", "unknown", null, null, false] | ["addthis-mobile-sdk-1.0", "addthis-mobile-sdk-1.0", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD` | ["adi-bsd", "adi-bsd", "unknown", null, null, false] | ["adi-bsd", "adi-bsd", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD-2011` | ["adi-bsd-2011", "adi-bsd-2011", "unknown", null, null, false] | ["adi-bsd-2011", "adi-bsd-2011", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADI-BSD-2017` | ["adi-bsd-2017", "adi-bsd-2017", "unknown", null, null, false] | ["adi-bsd-2017", "adi-bsd-2017", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-2006` | ["adobe-2006", "adobe-2006", "unknown", null, null, false] | ["adobe-2006", "adobe-2006", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-ACROBAT-READER-EULA` | ["adobe-acrobat-reader-eula", "adobe-acrobat-reader-eula", "unknown", null, null, false] | ["adobe-acrobat-reader-eula", "adobe-acrobat-reader-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-AIR-SDK` | ["adobe-air-sdk", "adobe-air-sdk", "unknown", null, null, false] | ["adobe-air-sdk", "adobe-air-sdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-AIR-SDK-2014` | ["adobe-air-sdk-2014", "adobe-air-sdk-2014", "unknown", null, null, false] | ["adobe-air-sdk-2014", "adobe-air-sdk-2014", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-COLOR-PROFILE-BUNDLING` | ["adobe-color-profile-bundling", "adobe-color-profile-bundling", "unknown", null, null, false] | ["adobe-color-profile-bundling", "adobe-color-profile-bundling", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-COLOR-PROFILE-LICENSE` | ["adobe-color-profile-license", "adobe-color-profile-license", "unknown", null, null, false] | ["adobe-color-profile-license", "adobe-color-profile-license", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DISPLAY-POSTSCRIPT` | ["adobe-display-postscript", "adobe-display-postscript", "unknown", null, null, false] | ["adobe-display-postscript", "adobe-display-postscript", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DNG-SDK` | ["adobe-dng-sdk", "adobe-dng-sdk", "unknown", null, null, false] | ["adobe-dng-sdk", "adobe-dng-sdk", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-DNG-SPEC-PATENT` | ["adobe-dng-spec-patent", "adobe-dng-spec-patent", "unknown", null, null, false] | ["adobe-dng-spec-patent", "adobe-dng-spec-patent", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-EULA` | ["adobe-eula", "adobe-eula", "unknown", null, null, false] | ["adobe-eula", "adobe-eula", "unknown", null, null, true] |
| EXPECTED (step 3) | `ADOBE-FLASH-PLAYER-EULA-21.0` | ["adobe-flash-player-eula-21.0", "adobe-flash-player-eula-21.0", "unknown", null, null, false] | ["adobe-flash-player-eula-21.0", "adobe-flash-player-eula-21.0", "unknown", null, null, true] |

… 10422 more expected changes (`--full`)

**Tests** base {'passed': 794, 'total': 794} → current {'passed': 870, 'failed': 7, 'total': 877}

Old tests: 787 passed, 7 not passing; new tests: 83/83 passed

| status | test | before | after |
| --- | --- | --- | --- |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[agpl-3.0+-agpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-2.0+-gpl-2.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-3.0+-gpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-2.1+-lgpl-2.1-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-3.0+-lgpl-3.0-copyleft]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-False]` | passed | failed |
| EXPECTED (step 2) | `src.licence_normaliser.tests.test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-True]` | passed | failed |

STATUS: FLAGGED

### 2. Steps

| step | commit | status | accuracy changes vs previous (expected / unexpected) | performance flags |
| --- | --- | --- | --- | --- |
| 00 harness + baseline | `4cc1792` | OK | n/a | none |
| 01 CC "International" aliases | `61a9223` | OK | 13 / 0 | none |
| 02 "or later" distinct | `62ce7e9` | FLAGGED `[REVIEW]` | 31 / 24 | none |
| 03 strict mode | `c64d3ab` | FLAGGED `[REVIEW]` | 10,336 / 0 (aggregate `strict_fail` −85%) | none |
| 04 CC-only jurisdiction | `36e8807` | OK | 11 / 0 | none |
| 05 versioned long-form prose | `359335d` | OK | 102 / 0 | none (`prose_miss_long_us` +12%) |
| 06 trace prose lines | `28518e9` | OK | 0 / 0 | none |

Cumulative aggregates: `family_unknown` 12,129 → 12,108, `strict_fail`
12,129 → 1,772 (FLAGGED, intended), `distinct_keys` 3,665 → 3,653.
Largest performance moves vs baseline: `prose_miss_long_us` +16.1%,
`prose_hit_us` and `trace_call_us` +12.4% (Step 05's 30 extra patterns plus
machine drift during the session; see Step 06 notes), `unknown_short_us`
+9.4%, `registry_hit_us` −16.6% (since Step 04: non-CC hits now skip
rebuilding the `LicenceVersion` in `_make_with_jurisdiction_scope`). All
within ±30%.

### 3. Failing old tests (not edited; for the maintainer)

All seven are caused by Step 02 and pin the old behaviour, where "or later"
collapsed into the plain version:

| node id | step | reason |
| --- | --- | --- |
| `test_aliases.py::TestNonCCAliases::test_non_cc_aliases[gpl-3.0+-gpl-3.0-copyleft]` | 02 | expects `gpl-3.0+` → `gpl-3.0`; now `gpl-3.0-or-later` |
| `test_aliases.py::TestNonCCAliases::test_non_cc_aliases[gpl-2.0+-gpl-2.0-copyleft]` | 02 | expects `gpl-2.0+` → `gpl-2.0`; now `gpl-2.0-or-later` |
| `test_aliases.py::TestNonCCAliases::test_non_cc_aliases[agpl-3.0+-agpl-3.0-copyleft]` | 02 | expects `agpl-3.0+` → `agpl-3.0`; now `agpl-3.0-or-later` |
| `test_aliases.py::TestNonCCAliases::test_non_cc_aliases[lgpl-2.1+-lgpl-2.1-copyleft]` | 02 | expects `lgpl-2.1+` → `lgpl-2.1`; now `lgpl-2.1-or-later` |
| `test_aliases.py::TestNonCCAliases::test_non_cc_aliases[lgpl-3.0+-lgpl-3.0-copyleft]` | 02 | expects `lgpl-3.0+` → `lgpl-3.0`; now `lgpl-3.0-or-later` |
| `test_integration.py::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-False]` | 02 | expects `gpl-3.0+` → `gpl-3.0` (untraced) |
| `test_integration.py::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-copyleft-None-None-True]` | 02 | expects `gpl-3.0+` → `gpl-3.0` (traced) |

### 4. Decisions needing the maintainer

1. **`cc-by-4.0-igo`**: keep or retire? CC published IGO licences only for
   3.0. Step 01 stopped the plain 4.0 title resolving to it, but the key and
   its `… 4.0 igo` aliases/URLs remain (removing coverage is forbidden;
   `test_integration.py:214` pins it).
2. **Plain deprecated IDs and `-only`**: should `GPL-2.0` / `LGPL-2.1`
   (deprecated SPDX IDs meaning "only") and `lgpl-2.1-only` map to
   `gpl-2.0-only` / `lgpl-2.1-only` instead of `gpl-2.0` / `lgpl-2.1`?
   Untouched (pinned by `test_alias_expansion.py:277-278`,
   `test_integration.py:68,72`).
3. **`licence.key` for `*-or-later`** (Step 02): every input resolving to
   `gpl-2.0-or-later`, `gpl-3.0-or-later`, `lgpl-2.1-or-later`,
   `lgpl-3.0-or-later` or `agpl-3.0-or-later` now has name `gpl-2`,
   `gpl-3`, `lgpl-2.1`, `lgpl-3` or `agpl-3` (was the version key itself).
   This applies to registry inputs (predicted) and to 24 URL inputs such as
   `https://www.gnu.org/licenses/gpl-3.0-standalone.html` (not predicted;
   the reason Step 02 is flagged). Acceptable?
4. **Step 05, Option A vs Option B**: Step 05 was **not** flagged
   (Option A, +12% on the long-miss path). One gap remains:
   `…Creative Commons BY-SA 4.0…` inside a sentence still gives `cc-by-sa`.
   Covering it with Option A measured +47% on the long-miss path. Option B
   (after a versionless CC prose hit, look for one `\b[1-4]\.[05]\b` and
   use `f"{vkey}-{ver}"` if that key exists) would cover all versionless
   prose forms at no miss-path cost. Not implemented.
5. **Real families for registry-only licences**: 10,336 corpus inputs (619
   of 727 SPDX IDs) resolve but have family `unknown`. Strict mode accepts
   them now (Step 03), but their family is still `unknown`. Proposal:
   derive families from ScanCode `category`.
6. Optional Step 02 variants (`gplv2+`, `gplv3+`, `gpl-2+`,
   `gnu gpl v2 or later`) were not added.
7. SPDX full names of ported CC licences (e.g.
   `Creative Commons Attribution 3.0 Australia`) now resolve to the
   unported versioned key; curated aliases could map them exactly.
8. `scripts/sort_aliases.py --check` already fails at `c400d99`
   (pre-existing; not re-sorted).

### 5. Final full-suite totals

Full suite (`testpaths`, including the `*.md` / `*.rst` doc tests), CPython
3.12.11: **877 tests**.

- Old tests (the 794 at baseline): **787 passed, 7 failed** (all listed in
  section 3, all expected for Step 02).
- New tests (83, in `test_review_aliases.py`, `test_review_strict.py`,
  `test_review_jurisdiction.py`, `test_review_prose.py`,
  `test_review_trace.py`): **83 passed**.

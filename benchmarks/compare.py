"""Compare a benchmark results folder against the baseline (or another run).

Usage::

    python benchmarks/compare.py baseline results/03-strict-mode --step 3
    python benchmarks/compare.py results/02-or-later results/03-strict-mode \\
        --step 3 --incremental

Folders are resolved relative to ``benchmarks/`` when not found as given.

``--step N`` selects the expectation rules:

- cumulative (default): changes are classified against steps 1..N, because
  the base is the original baseline;
- ``--incremental``: changes are classified against step N only, because
  the base is the previous step.

The report (Markdown) goes to stdout; ``--out FILE`` also writes it, and
``--flags FILE`` writes a machine-readable list of flags. Exit status is 2
when an UNEXPECTED old-test change exists (that means STOP), otherwise 0.

Standard library only.
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
from pathlib import Path
from typing import Any, Callable, Optional

__author__ = "Artur Barseghyan <artur.barseghyan@gmail.com>"
__copyright__ = "2026 Artur Barseghyan"
__license__ = "MIT"
__all__ = ("main",)

HERE = Path(__file__).resolve().parent
THRESHOLD_PCT = 30.0

Row = list[Any]  # [key, licence.key, family.key, jurisdiction, scope, strict_ok]
Explainer = Callable[[str, Row, Row], bool]

# --------------------------------------------------------------------------
# Per-step expectations
#
# Each explainer receives (input, before, after) and says whether the change
# of the first five fields (everything except ``strict_ok``) is one that the
# step is meant to make. ``strict_ok`` is judged separately: only Step 3 may
# change it, and only from False to True.
# --------------------------------------------------------------------------

_S1_ALIASES = {
    "creative commons attribution 4.0 international": "cc-by-4.0",
    "creative commons attribution 4.0 international license": "cc-by-4.0",
    "creative commons attribution-noncommercial-noderivatives 3.0 international": (
        "cc-by-nc-nd-3.0"
    ),
    "creative commons attribution-noncommercial-noderivatives 3.0 international "
    "license": "cc-by-nc-nd-3.0",
}


def _step1(inp: str, b: Row, a: Row) -> bool:
    target = _S1_ALIASES.get(inp.lower())
    return (
        target is not None
        and b[0] == f"{target}-igo"
        and b[4] == "igo"
        and a[0] == target
        and a[4] is None
        and a[3] is None
        and a[1:3] == b[1:3]
    )


_S2_NAMES = {
    "gpl-2.0-or-later": "gpl-2",
    "gpl-3.0-or-later": "gpl-3",
    "lgpl-2.1-or-later": "lgpl-2.1",
    "lgpl-3.0-or-later": "lgpl-3",
    "agpl-3.0-or-later": "agpl-3",
}
# Only the licence-ID forms the step targets, e.g. "GPL-2.0+" or
# "lgpl-2.1-or-later"; URLs that happen to contain "+" do not count.
_S2_INPUT_RE = re.compile(r"(?:a|l)?gpl-[23]\.[01](?:\+|-or-later)", re.IGNORECASE)


def _step2(inp: str, b: Row, a: Row) -> bool:
    name = _S2_NAMES.get(a[0])
    if name is None or not _S2_INPUT_RE.fullmatch(inp):
        return False
    if a[1] != name or a[2] != "copyleft" or a[3:5] != [None, None]:
        return False
    plain = a[0][: -len("-or-later")]
    # Either the key moves from the plain version to -or-later, or the key
    # was already -or-later (registry) and only licence.key changes.
    return b[0] == plain or (b[0] == a[0] and b[1] == a[0])


_S4_URLS = {
    "https://forge.gouv.qc.ca/licence/fr/liliq-v1-1": "liliq-p-1.1",
    "https://www.dipp.nrw.de/d-fsl/index_html/lizenzen/de/d-fsl-1_0_de.txt": (
        "d-fsl-1.0"
    ),
    "https://ftp.gnu.org/gnu/aspell/dict/ru/aspell6-ru-0.99f7-1.tar.bz2": ("aspell-ru"),
}


def _step4(inp: str, b: Row, a: Row) -> bool:
    # Casing, http/https and trailing-slash variants of the three URLs.
    url = inp.lower().rstrip("/").replace("http://", "https://", 1)
    target = _S4_URLS.get(url)
    return (
        target is not None
        and a[0] == target
        and a[3] is None
        and a[4] is None
        and b[3] is not None
        and a[1:3] == b[1:3]
    )


_S5_PLAIN_BY_RE = re.compile(r"creative\s+commons\s+attribution\s+(\d\.\d)\b", re.I)


def _step5(inp: str, b: Row, a: Row) -> bool:
    if len(inp) < 20 or a[2] != "cc" or a[3:5] != [None, None]:
        return False
    # Versionless CC prose key -> the same key with the input's version.
    if b[0].startswith("cc-") and a[0].startswith(b[0] + "-"):
        version = a[0][len(b[0]) + 1 :]
        return (
            re.fullmatch(r"\d\.\d", version) is not None
            and version in inp
            and a[2] == b[2]
            and a[3:5] == b[3:5]
        )
    # Plain "Creative Commons Attribution N.N" had no long-form pattern at
    # all, so it moves from the unknown fallback to cc-by-N.N.
    m = _S5_PLAIN_BY_RE.search(inp)
    return b[2] == "unknown" and m is not None and a[0] == f"cc-by-{m.group(1)}"


EXPLAINERS: dict[int, Explainer] = {1: _step1, 2: _step2, 4: _step4, 5: _step5}
STRICT_STEP = 3

# Old tests each step is expected to break: (step, nodeid substring).
EXPECTED_TEST_CHANGES: list[tuple[int, str]] = [
    (2, "test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-3.0+-gpl-3.0-"),
    (2, "test_aliases.TestNonCCAliases::test_non_cc_aliases[gpl-2.0+-gpl-2.0-"),
    (2, "test_aliases.TestNonCCAliases::test_non_cc_aliases[agpl-3.0+-agpl-3.0-"),
    (2, "test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-2.1+-lgpl-2.1-"),
    (2, "test_aliases.TestNonCCAliases::test_non_cc_aliases[lgpl-3.0+-lgpl-3.0-"),
    (2, "test_integration::test_licence_matrix[gpl-3.0+-gpl-3.0-gpl-3-"),
]


# --------------------------------------------------------------------------
# Comparison
# --------------------------------------------------------------------------


def _resolve(folder: str) -> Path:
    p = Path(folder)
    if p.is_dir():
        return p
    p = HERE / folder
    if p.is_dir():
        return p
    raise SystemExit(f"No such results folder: {folder}")


def _load(folder: Path, name: str) -> Any:
    gz = folder / f"{name}.gz"
    if gz.exists():
        with gzip.open(gz, "rt", encoding="utf-8") as fh:
            return json.load(fh)
    return json.loads((folder / name).read_text(encoding="utf-8"))


def _pct(base: float, cur: float) -> float:
    return (cur - base) / base * 100 if base else 0.0


def classify_row(inp: str, b: Row, a: Row, steps: list[int]) -> tuple[bool, list[int]]:
    """Return (expected, explaining steps) for one changed input."""
    used: list[int] = []
    if b[:5] != a[:5]:
        hit = [s for s in steps if s in EXPLAINERS and EXPLAINERS[s](inp, b, a)]
        if not hit:
            return False, []
        used.append(hit[0])
    if b[5] != a[5]:
        if not (b[5] is False and a[5] is True):
            return False, used
        # A step that moves the row out of the "unknown" fallback makes it
        # pass strict mode as a direct consequence; otherwise only Step 3
        # may flip strict_ok.
        left_fallback = used and b[2] == "unknown" and a[2] != "unknown"
        if not left_fallback:
            if STRICT_STEP not in steps:
                return False, used
            used.append(STRICT_STEP)
    return True, sorted(used)


def _expected_test(nodeid: str, steps: list[int]) -> Optional[int]:
    for step, frag in EXPECTED_TEST_CHANGES:
        if step in steps and frag in nodeid:
            return step
    return None


def _by_step(counts: dict[str, int]) -> str:
    return ", ".join(f"{k}:{v}" for k, v in sorted(counts.items())) or "none"


def _esc(text: str) -> str:
    return text.replace("|", "\\|")


def _fmt(row: Optional[Row]) -> str:
    return "∅" if row is None else _esc(json.dumps(row, ensure_ascii=False))


def _row(status: str, inp: str, b: Optional[Row], a: Optional[Row]) -> str:
    return f"| {status} | `{_esc(inp)}` | {_fmt(b)} | {_fmt(a)} |"


def compare(
    base_dir: Path,
    cur_dir: Path,
    step: int,
    incremental: bool,
    full: bool = False,
) -> tuple[str, list[dict[str, Any]], bool]:
    steps = [step] if incremental else list(range(1, step + 1))
    flags: list[dict[str, Any]] = []
    stop = False
    out: list[str] = []
    mode = "incremental" if incremental else "cumulative"
    out.append(
        f"**`{base_dir.name}` → `{cur_dir.name}`** ({mode}, rules of steps {steps})\n"
    )

    # ---------------- performance
    bp, cp = _load(base_dir, "perf.json"), _load(cur_dir, "perf.json")
    out.append("**Performance** (median; ±30% flags)\n")
    out.append("| metric | base | current | Δ% | status |")
    out.append("| --- | ---: | ---: | ---: | --- |")
    for metric, bs in bp.items():
        cs = cp.get(metric)
        if cs is None:
            out.append(f"| {metric} | {bs['median']:.3f} | missing | | FLAGGED |")
            flags.append({"kind": "perf", "metric": metric, "reason": "missing"})
            continue
        d = _pct(bs["median"], cs["median"])
        status = "FLAGGED" if abs(d) > THRESHOLD_PCT else "ok"
        if status == "FLAGGED":
            flags.append({"kind": "perf", "metric": metric, "delta_pct": d})
        out.append(
            f"| {metric} | {bs['median']:.3f} | {cs['median']:.3f} | "
            f"{d:+.1f} | {status} |"
        )
    out.append("")

    # ---------------- accuracy
    ba, ca = _load(base_dir, "accuracy.json"), _load(cur_dir, "accuracy.json")
    out.append("**Accuracy aggregates** (±30% flags)\n")
    out.append("| aggregate | base | current | Δ% | status |")
    out.append("| --- | ---: | ---: | ---: | --- |")
    for agg, bv in ba["aggregates"].items():
        cv = ca["aggregates"].get(agg, 0)
        d = _pct(bv, cv)
        status = "FLAGGED" if abs(d) > THRESHOLD_PCT else "ok"
        if status == "FLAGGED":
            flags.append({"kind": "aggregate", "name": agg, "delta_pct": d})
        out.append(f"| {agg} | {bv} | {cv} | {d:+.1f} | {status} |")
    out.append("")

    br, cr = ba["results"], ca["results"]
    expected: list[str] = []
    unexpected: list[str] = []
    by_step: dict[str, int] = {}
    for inp, a in cr.items():
        b = br.get(inp)
        if b is None:
            expected.append(_row("new input", inp, None, a))
            continue
        if b == a:
            continue
        ok, used = classify_row(inp, b, a, steps)
        if ok:
            tag = "+".join(str(s) for s in used)
            by_step[tag] = by_step.get(tag, 0) + 1
            expected.append(_row(f"EXPECTED (step {tag})", inp, b, a))
        else:
            unexpected.append(_row("UNEXPECTED", inp, b, a))
    unexpected.extend(
        _row("UNEXPECTED (missing)", inp, br[inp], None)
        for inp in sorted(br.keys() - cr.keys())
    )
    if unexpected:
        flags.append({"kind": "accuracy", "unexpected": len(unexpected)})
    out.append(
        f"**Accuracy changes** ({len(expected)} expected or new, "
        f"{len(unexpected)} unexpected; by step: {_by_step(by_step)})\n"
    )
    shown = unexpected + (expected if full else expected[:60])
    if shown:
        out.append("| status | input | before | after |")
        out.append("| --- | --- | --- | --- |")
        out.extend(shown)
    if len(expected) > 60 and not full:
        out.append(f"\n… {len(expected) - 60} more expected changes (`--full`)")
    out.append("")

    # ---------------- tests
    bt, ct = _load(base_dir, "tests.json"), _load(cur_dir, "tests.json")
    bo, co = bt["outcomes"], ct["outcomes"]
    out.append(f"**Tests** base {bt['totals']} → current {ct['totals']}\n")
    changed: list[str] = []
    for nodeid, bres in bo.items():
        cres = co.get(nodeid, "missing")
        if cres == bres:
            continue
        s = _expected_test(nodeid, steps)
        if s is not None and cres == "failed":
            changed.append(
                f"| EXPECTED (step {s}) | `{_esc(nodeid)}` | {bres} | {cres} |"
            )
        else:
            changed.append(f"| UNEXPECTED | `{_esc(nodeid)}` | {bres} | {cres} |")
            stop = True
    new_tests = {k: v for k, v in co.items() if k not in bo}
    new_bad = {k: v for k, v in new_tests.items() if v != "passed"}
    for k, v in new_bad.items():
        changed.append(f"| NEW TEST NOT PASSING | `{_esc(k)}` | | {v} |")
        stop = True
    old_fail = sum(1 for k in bo if co.get(k) not in ("passed", None))
    out.append(
        f"Old tests: {len(bo) - old_fail} passed, {old_fail} not passing; "
        f"new tests: {len(new_tests) - len(new_bad)}/{len(new_tests)} passed\n"
    )
    if changed:
        out.append("| status | test | before | after |")
        out.append("| --- | --- | --- | --- |")
        out.extend(changed)
    else:
        out.append("No old test changed outcome.")
    if stop:
        flags.append({"kind": "tests", "reason": "unexpected old-test change"})
    out.append("")
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)), flags, stop


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("current")
    parser.add_argument("--step", type=int, required=True)
    parser.add_argument("--incremental", action="store_true")
    parser.add_argument("--out")
    parser.add_argument("--flags")
    parser.add_argument(
        "--full", action="store_true", help="list every expected change"
    )
    args = parser.parse_args(argv)
    report, flags, stop = compare(
        _resolve(args.base),
        _resolve(args.current),
        args.step,
        args.incremental,
        args.full,
    )
    status = "FLAGGED" if flags else "OK"
    report += f"\nSTATUS: {status}\n"
    print(report)
    if args.out:
        Path(args.out).write_text(report, encoding="utf-8")
    if args.flags:
        Path(args.flags).write_text(json.dumps(flags, indent=1) + "\n")
    return 2 if stop else 0


if __name__ == "__main__":
    sys.exit(main())

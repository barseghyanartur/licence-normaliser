"""Run the accuracy, performance and test snapshots for one benchmark label.

Usage::

    python benchmarks/run.py --label baseline --runs 3   # once, at c400d99
    python benchmarks/run.py --label 01-cc-international-aliases

Every invocation adds ``run-<k>`` sub-folders (k = next free number) to the
label folder, then rewrites the merged files at the top of that folder:

- ``env.json``       Python version, OS, CPU, commit hash (of the last run)
- ``accuracy.json.gz`` gzip of ``{"aggregates", "results": {input: 6-tuple}}``
- ``perf.json``      per metric: median of the run medians, min, max, spread
- ``tests.json``     ``{"totals": {...}, "outcomes": {nodeid: outcome}}``

``baseline`` writes to ``benchmarks/baseline/`` and is immutable once
created (pass ``--force`` only while the baseline is still uncommitted).
Everything else writes to ``benchmarks/results/<label>/``.

Standard library only.
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import tracemalloc
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Callable

__author__ = "Artur Barseghyan <artur.barseghyan@gmail.com>"
__copyright__ = "2026 Artur Barseghyan"
__license__ = "MIT"
__all__ = ("main",)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from licence_normaliser import (  # noqa: E402
    LicenceNormaliser,
    LicenceNotFoundError,
    normalise_licence,
    normalise_licences,
)

REPEATS = 7

PROSE_HIT = (
    "This article is licensed under Creative Commons "
    "Attribution-ShareAlike 4.0 International"
)
PROSE_MISS_LONG = "creative commons " * 240

# Iterations per repeat. Raised where needed to keep the cross-run spread of
# the medians below 10% (see README.md).
ITERATIONS: dict[str, int] = {
    "construct_ms": 20,
    "cached_hit_us": 50_000,
    "alias_hit_us": 5_000,
    "registry_hit_us": 5_000,
    "url_hit_us": 2_000,
    "cc_jurisdiction_url_us": 2_000,
    "prose_hit_us": 2_000,
    "prose_miss_long_us": 200,
    "unknown_short_us": 2_000,
    "trace_call_us": 500,
    "batch_corpus_ms": 50,
}


# --------------------------------------------------------------------------
# Corpus
# --------------------------------------------------------------------------


def load_curated() -> list[str]:
    text = (HERE / "corpus" / "curated.txt").read_text(encoding="utf-8")
    return [line for line in text.splitlines() if line.strip()]


def load_corpus() -> list[str]:
    generated = json.loads(
        (HERE / "corpus" / "generated.json").read_text(encoding="utf-8")
    )
    seen: dict[str, None] = dict.fromkeys(generated)
    seen.update(dict.fromkeys(load_curated()))
    return list(seen)


# --------------------------------------------------------------------------
# Accuracy
# --------------------------------------------------------------------------


def accuracy_snapshot() -> dict[str, Any]:
    results: dict[str, list[Any]] = {}
    for inp in load_corpus():
        v = normalise_licence(inp)
        try:
            normalise_licence(inp, strict=True)
            strict_ok = True
        except LicenceNotFoundError:
            strict_ok = False
        results[inp] = [
            v.key,
            v.licence.key,
            v.family.key,
            v.jurisdiction,
            v.scope,
            strict_ok,
        ]
    aggregates = {
        "inputs": len(results),
        "family_unknown": sum(1 for r in results.values() if r[2] == "unknown"),
        "strict_fail": sum(1 for r in results.values() if not r[5]),
        "distinct_keys": len({r[0] for r in results.values()}),
    }
    return {"aggregates": aggregates, "results": results}


# --------------------------------------------------------------------------
# Performance
# --------------------------------------------------------------------------


def _timed(fn: Callable[[], None], n: int, scale: float) -> list[float]:
    """Warm up, then return REPEATS per-call timings (in ``scale`` units)."""
    for _ in range(max(1, n // 10)):
        fn()
    out = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        for _ in range(n):
            fn()
        out.append((time.perf_counter() - t0) / n * scale)
    return out


def _import_ms() -> list[float]:
    code = (
        "import time; t = time.perf_counter(); import licence_normaliser; "
        "print((time.perf_counter() - t) * 1000)"
    )
    env = dict(os.environ, PYTHONPATH=str(SRC))
    env.pop("ENABLE_LICENCE_NORMALISER_TRACE", None)

    def once() -> float:
        out = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            check=True,
            env=env,
        )
        return float(out.stdout.strip())

    once()  # warm-up (filesystem / bytecode cache)
    return [once() for _ in range(5)]


def _memory_construct_kib() -> list[float]:
    LicenceNormaliser()  # warm-up: import-time allocations excluded
    out = []
    for _ in range(REPEATS):
        tracemalloc.start()
        LicenceNormaliser()
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        out.append(peak / 1024)
    return out


def perf_snapshot() -> dict[str, list[float]]:
    it = ITERATIONS
    curated = load_curated()
    nc = LicenceNormaliser(cache=False)

    def hit(inp: str) -> Callable[[], None]:
        return lambda: nc.normalise_licence(inp)

    raw: dict[str, list[float]] = {}
    raw["import_ms"] = _import_ms()
    raw["construct_ms"] = _timed(LicenceNormaliser, it["construct_ms"], 1e3)
    raw["memory_construct_kib"] = _memory_construct_kib()
    raw["cached_hit_us"] = _timed(
        lambda: normalise_licence("MIT"), it["cached_hit_us"], 1e6
    )
    raw["alias_hit_us"] = _timed(hit("CC BY 4.0"), it["alias_hit_us"], 1e6)
    raw["registry_hit_us"] = _timed(hit("EPL-2.0"), it["registry_hit_us"], 1e6)
    raw["url_hit_us"] = _timed(
        hit("https://creativecommons.org/licenses/by/4.0/"), it["url_hit_us"], 1e6
    )
    raw["cc_jurisdiction_url_us"] = _timed(
        hit("http://creativecommons.org/licenses/by-nc/2.0/uk"),
        it["cc_jurisdiction_url_us"],
        1e6,
    )
    raw["prose_hit_us"] = _timed(hit(PROSE_HIT), it["prose_hit_us"], 1e6)
    raw["prose_miss_long_us"] = _timed(
        hit(PROSE_MISS_LONG), it["prose_miss_long_us"], 1e6
    )
    raw["unknown_short_us"] = _timed(
        hit("totally-unknown-xyz-9999"), it["unknown_short_us"], 1e6
    )
    raw["trace_call_us"] = _timed(
        lambda: normalise_licence(PROSE_HIT, trace=True), it["trace_call_us"], 1e6
    )
    batch_ln = LicenceNormaliser(cache=False)
    raw["batch_corpus_ms"] = _timed(
        lambda: batch_ln.normalise_licences(curated), it["batch_corpus_ms"], 1e3
    )
    # Module-level batch API is exercised once to make sure it still works.
    normalise_licences(curated)
    return raw


def summarise(values: list[float]) -> dict[str, float]:
    return {
        "median": statistics.median(values),
        "min": min(values),
        "max": max(values),
    }


# --------------------------------------------------------------------------
# Tests
# --------------------------------------------------------------------------


def tests_snapshot(run_dir: Path) -> dict[str, Any]:
    xml_path = Path(tempfile.mkdtemp()) / "junit.xml"
    env = dict(os.environ)
    env.pop("ENABLE_LICENCE_NORMALISER_TRACE", None)
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "no:cacheprovider",
            "--no-cov",
            f"--junitxml={xml_path}",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=env,
    )
    log = proc.stdout[-20000:] + proc.stderr[-5000:]
    (run_dir / "pytest.log").write_text(
        "\n".join(line.rstrip() for line in log.splitlines()) + "\n"
    )
    outcomes: dict[str, str] = {}
    for case in ET.parse(xml_path).getroot().iter("testcase"):
        nodeid = f"{case.get('classname')}::{case.get('name')}"
        outcome = "passed"
        for child in case:
            if child.tag in ("failure", "error"):
                outcome = "failed" if child.tag == "failure" else "error"
            elif child.tag == "skipped":
                outcome = "skipped"
        outcomes[nodeid] = outcome
    shutil.rmtree(xml_path.parent, ignore_errors=True)
    totals: dict[str, int] = {}
    for o in outcomes.values():
        totals[o] = totals.get(o, 0) + 1
    totals["total"] = len(outcomes)
    return {"totals": totals, "outcomes": dict(sorted(outcomes.items()))}


# --------------------------------------------------------------------------
# Environment
# --------------------------------------------------------------------------


def _cpu() -> str:
    try:
        if sys.platform == "darwin":
            return subprocess.run(
                ["sysctl", "-n", "machdep.cpu.brand_string"],
                capture_output=True,
                text=True,
            ).stdout.strip()
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def env_snapshot() -> dict[str, Any]:
    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True
        ).stdout.strip()

    return {
        "python": sys.version,
        "implementation": platform.python_implementation(),
        "os": platform.platform(),
        "cpu": _cpu(),
        "commit": git("describe", "--tags", "--always", "--long", "--abbrev=12"),
        "dirty": bool(git("status", "--porcelain", "--", "src")),
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------


def _dump(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def _dump_accuracy(path: Path, data: dict[str, Any]) -> None:
    """Write accuracy gzip-compressed, one input per line.

    Uncompressed it is ~1.6 MB, above the repository's 1 MB
    ``check-added-large-files`` limit.
    """
    rows = ",\n".join(
        f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}"
        for k, v in data["results"].items()
    )
    agg = json.dumps(data["aggregates"])
    text = f'{{"aggregates": {agg},\n "results": {{\n{rows}\n}}}}\n'
    # mtime=0 keeps the bytes reproducible for identical content.
    path.write_bytes(gzip.compress(text.encode("utf-8"), mtime=0))


def load_accuracy(folder: Path) -> dict[str, Any]:
    with gzip.open(folder / "accuracy.json.gz", "rt", encoding="utf-8") as fh:
        return json.load(fh)


def merge(label_dir: Path) -> None:
    """Rewrite the merged top-level files from every run-* sub-folder."""
    runs = sorted(
        (p for p in label_dir.glob("run-*") if p.is_dir()),
        key=lambda p: int(p.name.split("-")[1]),
    )
    perf_runs = [json.loads((r / "perf.json").read_text()) for r in runs]
    merged: dict[str, Any] = {}
    for metric in perf_runs[-1]:
        medians = [pr[metric]["median"] for pr in perf_runs]
        med = statistics.median(medians)
        merged[metric] = {
            "median": med,
            "min": min(pr[metric]["min"] for pr in perf_runs),
            "max": max(pr[metric]["max"] for pr in perf_runs),
            "run_medians": medians,
            "cross_run_spread_pct": (
                (max(medians) - min(medians)) / med * 100 if med else 0.0
            ),
        }
    _dump(label_dir / "perf.json", merged)

    accs = [load_accuracy(r) for r in runs]
    if any(a["results"] != accs[-1]["results"] for a in accs):
        print("WARNING: accuracy differs between runs of this label!")
    _dump_accuracy(label_dir / "accuracy.json.gz", accs[-1])
    for name in ("tests.json", "env.json"):
        shutil.copy(runs[-1] / name, label_dir / name)
    tests = [json.loads((r / "tests.json").read_text()) for r in runs]
    if any(t["outcomes"] != tests[-1]["outcomes"] for t in tests):
        print("WARNING: test outcomes differ between runs of this label!")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label", required=True)
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument(
        "--force",
        action="store_true",
        help="allow adding runs to an existing baseline (uncommitted only)",
    )
    args = parser.parse_args(argv)
    os.environ.pop("ENABLE_LICENCE_NORMALISER_TRACE", None)

    if args.label == "baseline":
        label_dir = HERE / "baseline"
        if label_dir.exists() and not args.force:
            print("baseline/ exists and is immutable. Refusing.")
            return 1
    else:
        label_dir = HERE / "results" / args.label
    label_dir.mkdir(parents=True, exist_ok=True)

    existing = [int(p.name.split("-")[1]) for p in label_dir.glob("run-*")]
    start = max(existing, default=0) + 1
    for k in range(start, start + args.runs):
        run_dir = label_dir / f"run-{k}"
        run_dir.mkdir()
        print(f"[{args.label}] run-{k}: environment")
        _dump(run_dir / "env.json", env_snapshot())
        print(f"[{args.label}] run-{k}: performance")
        perf = {m: summarise(v) | {"samples": v} for m, v in perf_snapshot().items()}
        _dump(run_dir / "perf.json", perf)
        print(f"[{args.label}] run-{k}: accuracy")
        _dump_accuracy(run_dir / "accuracy.json.gz", accuracy_snapshot())
        print(f"[{args.label}] run-{k}: tests")
        tests = tests_snapshot(run_dir)
        _dump(run_dir / "tests.json", tests)
        print(f"[{args.label}] run-{k}: tests {tests['totals']}")

    merge(label_dir)
    perf = json.loads((label_dir / "perf.json").read_text())
    for metric, s in perf.items():
        print(
            f"  {metric:24s} median={s['median']:10.3f} "
            f"spread={s['cross_run_spread_pct']:5.1f}%"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Build the frozen benchmark corpus from the package data files.

Run ONCE, at the baseline commit (c400d99). Never rerun it afterwards: later
steps edit ``aliases.json``, and rebuilding would silently drop inputs from
the comparison. The script refuses to overwrite an existing corpus unless
``--force`` is given.

Usage::

    python benchmarks/build_corpus.py
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

__author__ = "Artur Barseghyan <artur.barseghyan@gmail.com>"
__copyright__ = "2026 Artur Barseghyan"
__license__ = "MIT"
__all__ = ("build_corpus",)

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "src" / "licence_normaliser" / "data"
OUT = HERE / "corpus" / "generated.json"


def _load(rel: str):
    return json.loads((DATA / rel).read_text(encoding="utf-8"))


def build_corpus() -> list[str]:
    """Collect every input string from the data files, plus case variants."""
    base: set[str] = set()

    # aliases.json: top-level keys, their ``aliases`` entries and ``urls``
    for key, meta in _load("aliases/aliases.json").items():
        if key.startswith("_") or not isinstance(meta, dict):
            continue
        base.add(key)
        base.update(a for a in meta.get("aliases", []) if isinstance(a, str))
        base.update(u for u in meta.get("urls", []) if isinstance(u, str))

    # SPDX: licenseId, name, seeAlso
    for lic in _load("spdx/spdx.json")["licenses"]:
        base.add(lic.get("licenseId", ""))
        base.add(lic.get("name", ""))
        base.update(lic.get("seeAlso", []) or [])

    # ScanCode: license_key
    for lic in _load("scancode_licensedb/scancode_licensedb.json"):
        base.add(lic.get("license_key", ""))

    # Creative Commons: url, license_key
    for lic in _load("creativecommons/creativecommons.json"):
        base.add(lic.get("url", ""))
        base.add(lic.get("license_key", ""))

    # Prose patterns: version_key
    for entry in _load("prose/prose_patterns.json"):
        base.add(entry.get("version_key", ""))

    out: set[str] = set()
    for s in base:
        out.update((s, s.upper(), s.title()))
    return sorted(s for s in out if s)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    if OUT.exists() and not args.force:
        print(f"{OUT} exists; the corpus is frozen. Refusing to rebuild.")
        return 1
    corpus = build_corpus()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(corpus, indent=0, ensure_ascii=False) + "\n")
    print(f"Wrote {len(corpus)} inputs to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

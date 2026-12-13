"""Review round 1, Steps 1-2: alias data correctness.

Step 1: the plain CC titles "... 4.0 International" and the non-official
"... 3.0 International" must not resolve to IGO variants.

Step 2: "or later" (``+`` / ``-or-later``) is kept distinct from the plain
version for GPL, LGPL and AGPL.
"""

import json
from collections import defaultdict
from pathlib import Path

import pytest

from licence_normaliser import normalise_licence

__author__ = "Artur Barseghyan <artur.barseghyan@gmail.com>"
__copyright__ = "2026 Artur Barseghyan"
__license__ = "MIT"

ALIASES_JSON = Path(__file__).parent.parent / "data" / "aliases" / "aliases.json"


# --------------------------------------------------------------------------
# Step 1: "International" titles are not IGO
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "raw,expected_key,expected_name",
    [
        ("Creative Commons Attribution 4.0 International", "cc-by-4.0", "cc-by"),
        (
            "Creative Commons Attribution 4.0 International License",
            "cc-by-4.0",
            "cc-by",
        ),
        (
            "Creative Commons Attribution-NonCommercial-NoDerivatives "
            "3.0 International",
            "cc-by-nc-nd-3.0",
            "cc-by-nc-nd",
        ),
        (
            "Creative Commons Attribution-NonCommercial-NoDerivatives "
            "3.0 International License",
            "cc-by-nc-nd-3.0",
            "cc-by-nc-nd",
        ),
    ],
)
def test_international_titles_are_not_igo(
    raw: str, expected_key: str, expected_name: str
) -> None:
    v = normalise_licence(raw)
    assert v.key == expected_key
    assert v.licence.key == expected_name
    assert v.family.key == "cc"
    assert v.scope is None
    assert v.jurisdiction is None


@pytest.mark.parametrize(
    "raw,expected_key",
    [
        ("CC BY 3.0 IGO", "cc-by-3.0-igo"),
        ("cc by 4.0 igo", "cc-by-4.0-igo"),
        ("https://creativecommons.org/licenses/by/3.0/igo/", "cc-by-3.0-igo"),
    ],
)
def test_igo_aliases_still_resolve_to_igo(raw: str, expected_key: str) -> None:
    v = normalise_licence(raw)
    assert v.key == expected_key
    assert v.scope == "igo"


def test_no_alias_maps_to_more_than_one_version_key() -> None:
    """Guard: an alias string listed in two entries silently lets the later
    entry win in ``load_aliases``. Every alias must have one target."""
    data = json.loads(ALIASES_JSON.read_text(encoding="utf-8"))
    targets: dict[str, set[str]] = defaultdict(set)
    for key, meta in data.items():
        if key.startswith("_") or not isinstance(meta, dict):
            continue
        vkey = meta.get("version_key")
        if not vkey:
            continue
        targets[key].add(vkey)
        for alias in meta.get("aliases", []):
            if isinstance(alias, str) and alias:
                targets[alias].add(vkey)
    conflicts = {a: sorted(v) for a, v in targets.items() if len(v) > 1}
    assert conflicts == {}


# --------------------------------------------------------------------------
# Step 2: "or later" stays distinct
# --------------------------------------------------------------------------

OR_LATER_NAMES = {
    "gpl-2.0-or-later": "gpl-2",
    "gpl-3.0-or-later": "gpl-3",
    "lgpl-2.1-or-later": "lgpl-2.1",
    "lgpl-3.0-or-later": "lgpl-3",
    "agpl-3.0-or-later": "agpl-3",
}


@pytest.mark.parametrize(
    "raw,expected_key",
    [
        ("gpl-2.0+", "gpl-2.0-or-later"),
        ("gpl-3.0+", "gpl-3.0-or-later"),
        ("agpl-3.0+", "agpl-3.0-or-later"),
        ("lgpl-2.1+", "lgpl-2.1-or-later"),
        ("lgpl-3.0+", "lgpl-3.0-or-later"),
        ("lgpl-2.1-or-later", "lgpl-2.1-or-later"),
        ("GPL-2.0+", "gpl-2.0-or-later"),
        ("GPL-3.0-or-later", "gpl-3.0-or-later"),
        ("LGPL-2.1+", "lgpl-2.1-or-later"),
        ("AGPL-3.0+", "agpl-3.0-or-later"),
    ],
)
def test_or_later_is_distinct(raw: str, expected_key: str) -> None:
    v = normalise_licence(raw)
    assert v.key == expected_key
    assert v.licence.key == OR_LATER_NAMES[expected_key]
    assert v.family.key == "copyleft"


@pytest.mark.parametrize(
    "raw,expected_key",
    [
        ("GPL-2.0-only", "gpl-2.0-only"),
        ("GPL-2.0", "gpl-2.0"),
        ("LGPL-2.1", "lgpl-2.1"),
        ("lgpl-2.1-only", "lgpl-2.1"),
        ("lgpl 2.1", "lgpl-2.1"),
        ("lgpl 3.0", "lgpl-3.0"),
        ("https://www.gnu.org/licenses/lgpl-2.1.html", "lgpl-2.1"),
        ("https://www.gnu.org/licenses/lgpl-3.0.html", "lgpl-3.0"),
    ],
)
def test_plain_and_only_forms_unchanged(raw: str, expected_key: str) -> None:
    assert normalise_licence(raw).key == expected_key


def test_or_later_differs_from_plain() -> None:
    assert normalise_licence("GPL-2.0+") != normalise_licence("GPL-2.0")

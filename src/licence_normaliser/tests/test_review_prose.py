"""Review round 1, Step 5: keep the version in long-form prose.

"... Creative Commons Attribution-ShareAlike 4.0 International" inside a
sentence must give ``cc-by-sa-4.0``, not the versionless ``cc-by-sa``.
"""

import json
from pathlib import Path

import pytest

from licence_normaliser import normalise_licence

__author__ = "Artur Barseghyan <artur.barseghyan@gmail.com>"
__copyright__ = "2026 Artur Barseghyan"
__license__ = "MIT"

PROSE_JSON = Path(__file__).parent.parent / "data" / "prose" / "prose_patterns.json"
CC_VERSIONS = ("1.0", "2.0", "2.5", "3.0", "4.0")
LONG_FORM_TYPES = ("by-nc-nd", "by-nc-sa", "by-nc", "by-nd", "by-sa")


@pytest.mark.parametrize(
    "raw,expected_key",
    [
        (
            "This article is licensed under Creative Commons "
            "Attribution-ShareAlike 4.0 International",
            "cc-by-sa-4.0",
        ),
        (
            "This article is licensed under Creative Commons "
            "Attribution 4.0 International",
            "cc-by-4.0",
        ),
        (
            "Distributed under the Creative Commons "
            "Attribution-NonCommercial 3.0 licence",
            "cc-by-nc-3.0",
        ),
        (
            "Released under Creative Commons "
            "Attribution-NonCommercial-NoDerivatives 4.0 International",
            "cc-by-nc-nd-4.0",
        ),
        (
            "Released under Creative Commons "
            "Attribution-NonCommercial-ShareAlike 3.0 Unported",
            "cc-by-nc-sa-3.0",
        ),
        (
            "Released under Creative Commons Attribution-NoDerivs 2.5 Generic",
            "cc-by-nd-2.5",
        ),
    ],
)
def test_versioned_long_form_prose(raw: str, expected_key: str) -> None:
    v = normalise_licence(raw)
    assert v.key == expected_key
    assert v.family.key == "cc"


@pytest.mark.parametrize(
    "raw,expected_key",
    [
        (
            "This article is licensed under Creative Commons "
            "Attribution-ShareAlike International",
            "cc-by-sa",
        ),
        (
            "Distributed under the Creative Commons Attribution-NonCommercial licence",
            "cc-by-nc",
        ),
    ],
)
def test_versionless_long_form_prose_unchanged(raw: str, expected_key: str) -> None:
    assert normalise_licence(raw).key == expected_key


def test_plain_attribution_without_version_gets_no_version() -> None:
    v = normalise_licence(
        "This article is licensed under Creative Commons Attribution International"
    )
    assert not v.key.startswith("cc-by-")


def _stem(pattern: str) -> str:
    return pattern[:-2] if pattern.endswith(r"\b") else pattern


def test_prose_specific_patterns_come_before_general_ones() -> None:
    """Guard for the documented ordering rule: when one pattern (minus a
    trailing ``\\b``) is a strict prefix of another, the longer, more
    specific pattern must come first. This puts versioned patterns before
    the versionless pattern of the same type, and ``by-nc-nd`` /
    ``by-nc-sa`` before ``by-nc``."""
    data = json.loads(PROSE_JSON.read_text(encoding="utf-8"))
    patterns = [e["pattern"] for e in data]
    violations = [
        (i, general, j, specific)
        for i, general in enumerate(patterns)
        for j, specific in enumerate(patterns)
        if specific != general and specific.startswith(_stem(general)) and j > i
    ]
    assert violations == []


@pytest.mark.parametrize("cc_type", LONG_FORM_TYPES)
def test_long_form_versionless_has_versioned_patterns_before_it(
    cc_type: str,
) -> None:
    data = json.loads(PROSE_JSON.read_text(encoding="utf-8"))
    versionless = [
        i
        for i, e in enumerate(data)
        if e["version_key"] == f"cc-{cc_type}"
        and e["pattern"].startswith("attribution")
    ]
    assert len(versionless) == 1
    base = data[versionless[0]]["pattern"]
    wanted = {f"cc-{cc_type}-{v}" for v in CC_VERSIONS}
    versioned = {
        e["version_key"]: i
        for i, e in enumerate(data)
        if e["pattern"].startswith(base) and e["version_key"] in wanted
    }
    assert set(versioned) == wanted
    assert all(i < versionless[0] for i in versioned.values())

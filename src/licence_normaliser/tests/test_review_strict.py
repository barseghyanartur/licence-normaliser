"""Review round 1, Step 3: strict mode accepts every resolved licence.

Strict mode must raise only for input that fell through to the "unknown"
fallback, not for registry keys that simply have no family mapping.
"""

import json
from pathlib import Path

import pytest

from licence_normaliser import (
    LicenceNotFoundError,
    normalise_licence,
    normalise_licences,
)

__author__ = "Artur Barseghyan <artur.barseghyan@gmail.com>"
__copyright__ = "2026 Artur Barseghyan"
__license__ = "MIT"

SPDX_JSON = Path(__file__).parent.parent / "data" / "spdx" / "spdx.json"

RESOLVED_WITHOUT_FAMILY = [
    "EPL-2.0",
    "0BSD",
    "Artistic-2.0",
    "EUPL-1.2",
    "BSL-1.0",
    "PostgreSQL",
]
UNRESOLVED = ["false", "", "   ", "totally-unknown-xyz-9999"]


@pytest.mark.parametrize("raw", RESOLVED_WITHOUT_FAMILY)
def test_strict_accepts_registry_licence(raw: str) -> None:
    v = normalise_licence(raw, strict=True)
    assert v.key == raw.lower()


def test_strict_accepts_every_spdx_licence_id() -> None:
    licences = json.loads(SPDX_JSON.read_text(encoding="utf-8"))["licenses"]
    ids = [lic["licenseId"] for lic in licences]
    # Raises LicenceNotFoundError naming the first ID that strict mode rejects.
    results = normalise_licences(ids, strict=True)
    assert len(results) == len(ids)


@pytest.mark.parametrize("raw", UNRESOLVED)
def test_strict_still_rejects_unresolved(raw: str) -> None:
    with pytest.raises(LicenceNotFoundError):
        normalise_licence(raw, strict=True)


@pytest.mark.parametrize("raw", UNRESOLVED)
def test_strict_still_rejects_unresolved_with_trace(raw: str) -> None:
    with pytest.raises(LicenceNotFoundError):
        normalise_licence(raw, strict=True, trace=True)


def test_batch_strict_accepts_registry_licences() -> None:
    results = normalise_licences(RESOLVED_WITHOUT_FAMILY, strict=True)
    assert [v.key for v in results] == [r.lower() for r in RESOLVED_WITHOUT_FAMILY]


@pytest.mark.parametrize("raw", UNRESOLVED)
def test_batch_strict_still_rejects_unresolved(raw: str) -> None:
    with pytest.raises(LicenceNotFoundError):
        normalise_licences(["MIT", raw], strict=True)


def test_non_strict_output_unchanged_for_unknown_family() -> None:
    v = normalise_licence("EPL-2.0")
    assert v.family.key == "unknown"
    assert v.licence.key == "epl-2.0"

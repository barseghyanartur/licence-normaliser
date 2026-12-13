"""Review round 1, Step 6: trace line numbers with custom prose plugins.

Trace looks up a prose pattern's source line by its position in the
combined pattern list. A custom prose plugin without line information,
placed before ``ProseParser``, must not shift the lines reported for
``ProseParser`` patterns, and its own matches report no line.
"""

import json
import re
from pathlib import Path

import pytest

from licence_normaliser import LicenceNormaliser
from licence_normaliser.parsers.prose import ProseParser
from licence_normaliser.plugins import BasePlugin, ProsePlugin

__author__ = "Artur Barseghyan <artur.barseghyan@gmail.com>"
__copyright__ = "2026 Artur Barseghyan"
__license__ = "MIT"

PROSE_JSON = Path(__file__).parent.parent / "data" / "prose" / "prose_patterns.json"

SHARE_ALIKE_4 = (
    "This article is licensed under Creative Commons "
    "Attribution-ShareAlike 4.0 International"
)
SHARE_ALIKE_3 = (
    "This article is licensed under Creative Commons "
    "Attribution-ShareAlike 3.0 Unported"
)
SHORT_TOKEN = "This paper is published as cc by-nc 4.0 for reuse"
CUSTOM_HIT = "This dataset is released under the acme licence today"


class CustomProse(BasePlugin, ProsePlugin):
    """A prose plugin without ``load_prose_with_lines`` (no line info)."""

    url = None
    local_path = None

    def load_prose(self) -> list[tuple[re.Pattern[str], str]]:
        return [
            (re.compile(r"acme\s+licence", re.IGNORECASE), "acme-1.0"),
            (re.compile(r"widget\s+licence", re.IGNORECASE), "widget-1.0"),
        ]


def _line_in_file(text: str) -> int:
    """Line of the first pattern in prose_patterns.json matching ``text``."""
    content = PROSE_JSON.read_text(encoding="utf-8")
    for entry in json.loads(content):
        if re.search(entry["pattern"], text.lower(), re.IGNORECASE):
            serialized = json.dumps(entry["pattern"])
            for number, line in enumerate(content.splitlines(), start=1):
                if serialized in line:
                    return number
    raise AssertionError(f"no prose pattern matches {text!r}")


def _prose_stage(ln: LicenceNormaliser, text: str):
    v = ln.normalise_licence(text, trace=True)
    return next(s for s in v._trace.stages if s.stage == "prose" and s.matched)


@pytest.mark.parametrize("text", [SHARE_ALIKE_4, SHARE_ALIKE_3, SHORT_TOKEN])
def test_default_prose_reports_its_own_line(text: str) -> None:
    ln = LicenceNormaliser(prose=[ProseParser], cache=False)
    assert _prose_stage(ln, text).source_line == _line_in_file(text)


@pytest.mark.parametrize("text", [SHARE_ALIKE_4, SHARE_ALIKE_3, SHORT_TOKEN])
def test_custom_plugin_first_does_not_shift_lines(text: str) -> None:
    default = LicenceNormaliser(prose=[ProseParser], cache=False)
    custom = LicenceNormaliser(prose=[CustomProse, ProseParser], cache=False)
    expected = _prose_stage(default, text)
    got = _prose_stage(custom, text)
    assert got.output == expected.output
    assert got.source_line == expected.source_line == _line_in_file(text)


def test_custom_plugin_match_reports_no_line() -> None:
    ln = LicenceNormaliser(prose=[CustomProse, ProseParser], cache=False)
    stage = _prose_stage(ln, CUSTOM_HIT)
    assert stage.output == "acme-1.0"
    assert stage.source_line is None


def test_custom_plugin_does_not_change_untraced_result() -> None:
    ln = LicenceNormaliser(prose=[CustomProse, ProseParser], cache=False)
    assert ln.normalise_licence(SHARE_ALIKE_4).key == "cc-by-sa-4.0"
    assert ln.normalise_licence(CUSTOM_HIT).key == "acme-1.0"

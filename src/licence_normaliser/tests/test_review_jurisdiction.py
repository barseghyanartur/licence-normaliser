"""Review round 1, Step 4: jurisdiction and scope only for Creative Commons.

A two-letter path segment in a non-CC URL (``/fr/``, ``/de/``, ``/ru/``) is
not a CC jurisdiction port and must not be appended to the key.
"""

import pytest

from licence_normaliser import normalise_licence

__author__ = "Artur Barseghyan <artur.barseghyan@gmail.com>"
__copyright__ = "2026 Artur Barseghyan"
__license__ = "MIT"


@pytest.mark.parametrize("trace", [False, True])
@pytest.mark.parametrize(
    "raw,expected_key",
    [
        ("https://forge.gouv.qc.ca/licence/fr/liliq-v1-1", "liliq-p-1.1"),
        (
            "https://www.dipp.nrw.de/d-fsl/index_html/lizenzen/de/d-fsl-1_0_de.txt",
            "d-fsl-1.0",
        ),
        (
            "https://ftp.gnu.org/gnu/aspell/dict/ru/aspell6-ru-0.99f7-1.tar.bz2",
            "aspell-ru",
        ),
    ],
)
def test_non_cc_url_gets_no_jurisdiction(
    raw: str, expected_key: str, trace: bool
) -> None:
    v = normalise_licence(raw, trace=trace)
    assert v.key == expected_key
    assert v.jurisdiction is None
    assert v.scope is None


@pytest.mark.parametrize("trace", [False, True])
@pytest.mark.parametrize(
    "raw,expected_key,jurisdiction,scope",
    [
        (
            "http://creativecommons.org/licenses/by-nc/2.0/uk",
            "cc-by-nc-2.0-uk",
            "uk",
            None,
        ),
        (
            "http://creativecommons.org/licenses/by/3.0/igo",
            "cc-by-3.0-igo",
            None,
            "igo",
        ),
        ("Paper licensed cc-by 3.0 igo.", "cc-by-3.0-igo", None, "igo"),
    ],
)
def test_cc_ports_still_work(
    raw: str,
    expected_key: str,
    jurisdiction: str | None,
    scope: str | None,
    trace: bool,
) -> None:
    v = normalise_licence(raw, trace=trace)
    assert v.key == expected_key
    assert v.jurisdiction == jurisdiction
    assert v.scope == scope

"""Tests of the ``<version>`` placeholder of the QA scenarios (design D11).

``match_lines`` owns the replacement: before it compares, it turns ``<version>`` in an
expected line into ``project.version`` of ``src/tq/config.toml``. The expected values here
are read from that file, never written as literals.
"""

import stat
import sys
import tomllib
from pathlib import Path

from qa_lib.matching import match_lines
from qa_lib.runner import run_scenarios
from qa_lib.transcript import parse_scenarios

CONFIGURATION = Path(__file__).resolve().parents[4] / "src" / "tq" / "config.toml"
VERSION = tomllib.loads(CONFIGURATION.read_text())["project"]["version"]
ECHO = "#!{python}\nimport sys\nprint(' '.join(sys.argv[1:]))\n"


def test_the_placeholder_matches_the_configured_version() -> None:
    assert match_lines(["tq <version>"], [f"tq {VERSION}"]) is None


def test_the_placeholder_does_not_match_another_version() -> None:
    assert match_lines(["tq <version>"], [f"tq {VERSION}.1"]) is not None
    assert match_lines(["tq <version>"], [f"tq 9{VERSION}"]) is not None
    assert match_lines(["tq <version>"], ["tq <version>"]) is not None


def test_the_dots_of_the_version_are_literal() -> None:
    lookalike = VERSION.replace(".", "x")
    assert match_lines(["tq <version>"], [f"tq {lookalike}"]) is not None


def test_the_placeholder_works_inside_a_longer_line_and_with_other_placeholders() -> None:
    assert match_lines(["<ANY> v<version> done"], [f"tq v{VERSION} done"]) is None
    assert match_lines(["<version> <version>"], [f"{VERSION} {VERSION}"]) is None


def test_a_line_without_the_placeholder_is_unchanged() -> None:
    assert match_lines(["tq 1.2.3"], ["tq 1.2.3"]) is None
    assert match_lines([f"tq {VERSION}"], [f"tq {VERSION}"]) is None
    assert match_lines(["tq 1.2.3"], ["tq 1.2.4"]) is not None


def test_a_scenario_that_expects_the_placeholder_passes_with_the_configured_version(
    tmp_path: Path,
) -> None:
    fake = tmp_path / "fake-tq"
    fake.write_text(ECHO.format(python=sys.executable))
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    text = f"## QA-001 T [x]\n$ tq tq {VERSION}\ntq <version>\n$ tq tq 9.9.9\ntq 9.9.9\n"
    (scenario,) = parse_scenarios(text, "t.md")
    (result,) = run_scenarios([scenario], fake, tmp_path / "work", 20)
    assert result.status == "PASS", result.message
    other = text.replace(f"$ tq tq {VERSION}", f"$ tq tq {VERSION}.1")
    (scenario,) = parse_scenarios(other, "t.md")
    (result,) = run_scenarios([scenario], fake, tmp_path / "work", 20)
    assert result.status == "FAIL"

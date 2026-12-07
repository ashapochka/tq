"""The notebook runner's help text, which names this repository's real record homes."""

import pytest

import run_notebooks


def test_the_records_help_shows_the_metavar_and_the_two_default_homes(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("COLUMNS", "200")
    with pytest.raises(SystemExit):
        run_notebooks.main(["--help"])
    out = " ".join(capsys.readouterr().out.split())
    assert "--records DIR" in out
    expected = (
        "one folder holding every record, such as a test snapshot "
        "(default: records/team and docs/team)"
    )
    assert expected in out

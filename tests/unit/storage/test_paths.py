"""Tests of where the data directory is and which places are refused."""

from pathlib import Path

import pytest

from tq.domain.errors import TqError
from tq.storage.paths import DataDirectoryError, data_directory, database_path


def test_follows_xdg_data_home_when_set(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "share"))
    assert data_directory() == tmp_path / "share" / "tq"


def test_defaults_to_local_share_in_the_home_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    assert data_directory() == tmp_path / ".local" / "share" / "tq"


@pytest.mark.parametrize("value", ["", "relative/path"])
def test_empty_or_relative_xdg_data_home_is_ignored(
    value: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", value)
    monkeypatch.setenv("HOME", str(tmp_path))
    assert data_directory() == tmp_path / ".local" / "share" / "tq"


def test_directory_is_created_on_first_use(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    target = tmp_path / "does" / "not" / "exist"
    monkeypatch.setenv("XDG_DATA_HOME", str(target))
    assert not target.exists()
    assert data_directory().is_dir()


def test_database_file_lives_inside_the_data_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    assert database_path() == tmp_path / "tq" / "tq.db"


# Made-up names under /mnt: if the refusal ever broke, no real Windows drive is touched.
@pytest.mark.parametrize(
    "location", ["/mnt", "/mnt/tq-test-nonexistent", "/mnt/tq-test-nonexistent/deeper/path"]
)
def test_a_directory_under_mnt_is_refused_and_not_created(
    location: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", location)
    with pytest.raises(DataDirectoryError) as caught:
        data_directory()
    message = str(caught.value)
    assert "/mnt" in message
    assert "XDG_DATA_HOME" in message
    assert "Linux" in message
    assert not Path(location, "tq").exists()


def test_a_symlink_that_leads_under_mnt_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    if not Path("/mnt").is_dir():
        pytest.skip("/mnt does not exist here")
    link = tmp_path / "link"
    link.symlink_to("/mnt")
    monkeypatch.setenv("XDG_DATA_HOME", str(link))
    with pytest.raises(DataDirectoryError):
        data_directory()


def test_a_path_that_only_starts_with_the_letters_mnt_is_allowed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "mnt2"))
    assert data_directory() == tmp_path / "mnt2" / "tq"


def test_the_refusal_is_a_tq_error() -> None:
    assert issubclass(DataDirectoryError, TqError)

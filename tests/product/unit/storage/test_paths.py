"""Tests of where the data directory is and which places are refused."""

import os
import stat
from collections.abc import Callable, Iterator
from dataclasses import replace
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq.domain.errors import TqError
from tq.domain.settings import Settings
from tq.storage.environment import Environment
from tq.storage.failures import DataFolderNotOpenedError
from tq.storage.paths import (
    DataDirectoryError,
    data_directory,
    database_location,
    database_path,
)
from tq.storage.paths import data_folder as folder_named

SETTINGS = configured_settings()
FOLDER = SETTINGS.data_directory


def environment_with(data_home: str | Path) -> Environment:
    """An environment whose ``XDG_DATA_HOME`` is ``data_home``."""
    return Environment({"XDG_DATA_HOME": str(data_home)})


def test_follows_xdg_data_home_when_set(tmp_path: Path) -> None:
    result = data_directory(environment_with(tmp_path / "share"), FOLDER)
    assert result == tmp_path / "share" / FOLDER


def test_defaults_to_local_share_in_the_home_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    result = data_directory(Environment({}), FOLDER)
    assert result == tmp_path / ".local" / "share" / FOLDER


@pytest.mark.parametrize("value", ["", "relative/path"])
def test_empty_or_relative_xdg_data_home_is_ignored(
    value: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    result = data_directory(environment_with(value), FOLDER)
    assert result == tmp_path / ".local" / "share" / FOLDER


def test_the_data_folder_is_the_data_home_and_the_folder_name_and_creates_nothing(
    tmp_path: Path,
) -> None:
    """Rules out: a folder made, or a refusal checked, by a plain naming function."""
    share = tmp_path / "share"
    assert folder_named(environment_with(share), "zz") == share / "zz"
    assert not share.exists()


def test_the_data_folder_under_mnt_is_not_refused() -> None:
    """Rules out: the weak-locking check of ``data_directory`` applied to a name only."""
    assert folder_named(environment_with("/mnt/x"), "zz") == Path("/mnt/x/zz")


def test_directory_is_created_on_first_use(tmp_path: Path) -> None:
    target = tmp_path / "does" / "not" / "exist"
    assert not target.exists()
    assert data_directory(environment_with(target), FOLDER).is_dir()


def test_the_folder_name_is_the_one_given(tmp_path: Path) -> None:
    result = data_directory(environment_with(tmp_path), "elsewhere")
    assert result == tmp_path / "elsewhere"
    assert result.is_dir()


def test_database_file_lives_inside_the_data_directory(tmp_path: Path) -> None:
    result = database_path(environment_with(tmp_path), SETTINGS)
    assert result == tmp_path / SETTINGS.data_directory / SETTINGS.database_file


def test_the_database_location_is_the_file_inside_the_data_directory(tmp_path: Path) -> None:
    result = database_location(environment_with(tmp_path), SETTINGS)
    assert result == tmp_path / SETTINGS.data_directory / SETTINGS.database_file


def test_the_database_location_creates_nothing(tmp_path: Path) -> None:
    home = tmp_path / "share"
    database_location(environment_with(home), SETTINGS)
    assert not home.exists()


def test_the_database_location_names_the_files_from_the_settings(tmp_path: Path) -> None:
    named = replace(SETTINGS, data_directory="elsewhere", database_file="other.db")
    assert database_location(environment_with(tmp_path), named) == (
        tmp_path / "elsewhere" / "other.db"
    )


def test_a_database_location_under_mnt_is_refused_as_the_directory_is() -> None:
    location = "/mnt/tq-test-nonexistent"
    with pytest.raises(DataDirectoryError) as caught:
        database_location(environment_with(location), SETTINGS)
    assert "/mnt" in str(caught.value)
    assert "XDG_DATA_HOME" in str(caught.value)
    assert not Path(location).exists()


def test_the_database_path_still_creates_the_folder(tmp_path: Path) -> None:
    database_path(environment_with(tmp_path / "share"), SETTINGS)
    assert (tmp_path / "share" / SETTINGS.data_directory).is_dir()


def test_the_database_file_name_comes_from_the_settings(tmp_path: Path) -> None:
    named = replace(SETTINGS, data_directory="elsewhere", database_file="other.db")
    assert database_path(environment_with(tmp_path), named) == tmp_path / "elsewhere" / "other.db"


# Made-up names under /mnt: if the refusal ever broke, no real Windows drive is touched.
@pytest.mark.parametrize(
    "location", ["/mnt", "/mnt/tq-test-nonexistent", "/mnt/tq-test-nonexistent/deeper/path"]
)
def test_a_directory_under_mnt_is_refused_and_not_created(location: str) -> None:
    with pytest.raises(DataDirectoryError) as caught:
        data_directory(environment_with(location), FOLDER)
    message = str(caught.value)
    assert "/mnt" in message
    assert "XDG_DATA_HOME" in message
    assert "Linux" in message
    assert not Path(location, FOLDER).exists()


MOUNT_ADVICE = (
    "where Windows drives are mounted and SQLite file locking is unreliable. "
    "Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share."
)


def test_the_mnt_refusal_names_the_data_location() -> None:
    location = "/mnt/tq-test-nonexistent"
    with pytest.raises(DataDirectoryError) as caught:
        data_directory(environment_with(location), FOLDER)
    assert str(caught.value) == (
        f"The data location {location}/{FOLDER} is under /mnt, {MOUNT_ADVICE}"
    )


def test_the_mnt_refusal_for_a_link_names_both_paths(tmp_path: Path) -> None:
    target = Path("/mnt/tq-test-nonexistent")
    assert not target.exists()
    link = tmp_path / "link"
    link.symlink_to(target)
    with pytest.raises(DataDirectoryError) as caught:
        data_directory(environment_with(link), FOLDER)
    assert str(caught.value) == (
        f"The data location {link / FOLDER} leads to {target / FOLDER}, "
        f"which is under /mnt, {MOUNT_ADVICE}"
    )


def test_a_symlink_that_leads_under_mnt_is_refused(tmp_path: Path) -> None:
    if not Path("/mnt").is_dir():
        pytest.skip("/mnt does not exist here")
    link = tmp_path / "link"
    link.symlink_to("/mnt")
    with pytest.raises(DataDirectoryError):
        data_directory(environment_with(link), FOLDER)


def test_a_path_that_only_starts_with_the_letters_mnt_is_allowed(tmp_path: Path) -> None:
    result = data_directory(environment_with(tmp_path / "mnt2"), FOLDER)
    assert result == tmp_path / "mnt2" / FOLDER


needs_permissions = pytest.mark.skipif(
    os.geteuid() == 0, reason="root ignores folder permissions, so the failure cannot be produced"
)


@pytest.fixture
def data_folder(tmp_path: Path) -> Iterator[Path]:
    """The data folder of a data home, made fully accessible again after the test."""
    folder = tmp_path / "share" / FOLDER
    folder.mkdir(parents=True)
    yield folder
    folder.parent.chmod(stat.S_IRWXU)  # the parent first: it may be the closed one
    folder.chmod(stat.S_IRWXU)


@needs_permissions
@pytest.mark.parametrize("find", [database_location, database_path])
@pytest.mark.parametrize(
    ("closed", "mode"), [("folder", 0o000), ("folder", 0o600), ("home", 0o000), ("home", 0o600)]
)
def test_a_data_folder_that_cannot_be_opened_is_refused_and_nothing_is_created(
    data_folder: Path, find: Callable[[Environment, Settings], Path], closed: str, mode: int
) -> None:
    shut = data_folder if closed == "folder" else data_folder.parent
    shut.chmod(mode)
    with pytest.raises(DataFolderNotOpenedError) as caught:
        find(environment_with(data_folder.parent), SETTINGS)
    assert str(data_folder) in str(caught.value)
    data_folder.parent.chmod(stat.S_IRWXU)
    data_folder.chmod(stat.S_IRWXU)
    assert list(data_folder.iterdir()) == []


@needs_permissions
@pytest.mark.parametrize("find", [database_location, database_path])
def test_a_data_folder_that_may_be_opened_but_not_written_is_accepted(
    data_folder: Path, find: Callable[[Environment, Settings], Path]
) -> None:
    data_folder.chmod(stat.S_IRUSR | stat.S_IXUSR)
    result = find(environment_with(data_folder.parent), SETTINGS)
    assert result == data_folder / SETTINGS.database_file


def test_the_refusal_is_a_tq_error() -> None:
    assert issubclass(DataDirectoryError, TqError)

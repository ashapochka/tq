"""Tests of ``calendar_credentials``: the owner-only file that holds tq's Google sign-in."""

import errno
import os
import re
import stat
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq.domain.calendar_client import OAuthClient
from tq.domain.calendar_errors import CalendarError
from tq.domain.errors import TqError
from tq.storage.calendar_credentials import (
    Credentials,
    CredentialsFileError,
    CredentialsStore,
    credentials_store,
)

SETTINGS = configured_settings()
# Fake values built at run time: no real-looking secret is committed.
CLIENT = OAuthClient(
    "123456789012-" + "a" * 32 + ".apps.googleusercontent.com", "GOCSPX-" + "x" * 28
)
FULL = Credentials(client=CLIENT, refresh_token="1//refresh-" + "r" * 20, calendar_id="cal-id-1")
CLIENT_ONLY = Credentials(client=CLIENT, refresh_token=None, calendar_id=None)
NAME = SETTINGS.calendar_credentials_file


@pytest.fixture
def open_umask() -> Iterator[None]:
    """Run with umask 0, so a mode on disk is the mode the code asked for."""
    old = os.umask(0)
    yield
    os.umask(old)


@pytest.fixture
def path(tmp_path: Path) -> Path:
    """The credentials file's path, in a folder of its own."""
    folder = tmp_path / "folder"
    folder.mkdir()
    return folder / NAME


@pytest.fixture
def store(path: Path) -> CredentialsStore:
    """A store of ``path`` that expects the running user as the owner."""
    return CredentialsStore(path, os.getuid())


def mode_of(file: Path) -> int:
    """The permission bits of ``file``."""
    return stat.S_IMODE(file.stat().st_mode)


def refusal_error(store: CredentialsStore) -> CredentialsFileError:
    """Read the store, expect a ``CredentialsFileError`` and return it."""
    with pytest.raises(CredentialsFileError) as caught:
        store.read()
    return caught.value


def refusal_of(store: CredentialsStore) -> str:
    """Read the store, expect a ``CredentialsFileError`` and return its text."""
    return str(refusal_error(store))


# read and write


def test_a_missing_file_reads_as_none(store: CredentialsStore) -> None:
    assert store.read() is None


class FailingStat:
    """The ``os`` module, but ``fstat`` of an open file fails with EIO."""

    def __getattr__(self, name: str) -> object:
        return getattr(os, name)

    def fstat(self, fd: int) -> os.stat_result:
        raise OSError(errno.EIO, "unused text")


def test_a_failure_after_the_open_gives_the_system_reason(
    store: CredentialsStore, open_umask: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Covers calendar_credentials.py:91; rules out a bare OSError reaching the user."""
    store.write(FULL)
    monkeypatch.setattr("tq.storage.calendar_credentials.os", FailingStat())
    error = refusal_error(store)
    assert str(error).endswith(f"cannot be read: {os.strerror(errno.EIO)}.")
    assert error.hint is None


class FailingStatWithoutErrno:
    """The ``os`` module, but ``fstat`` fails with an ``OSError`` that has no errno."""

    def __getattr__(self, name: str) -> object:
        return getattr(os, name)

    def fstat(self, fd: int) -> os.stat_result:
        raise OSError("the error's own text")


def test_an_error_without_an_errno_gives_its_own_text_not_success(
    store: CredentialsStore, open_umask: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """C9: rules out ``os.strerror(0)`` ("Success") as the reason."""
    store.write(FULL)
    monkeypatch.setattr("tq.storage.calendar_credentials.os", FailingStatWithoutErrno())
    assert str(refusal_error(store)).endswith("cannot be read: the error's own text.")


@pytest.mark.parametrize(
    "credentials",
    [pytest.param(FULL, id="connected"), pytest.param(CLIENT_ONLY, id="after a disconnect")],
)
def test_what_is_written_is_read_back(
    store: CredentialsStore, credentials: Credentials, open_umask: None
) -> None:
    store.write(credentials)
    assert store.read() == credentials


def test_the_file_is_created_with_mode_600(
    store: CredentialsStore, path: Path, open_umask: None
) -> None:
    store.write(FULL)
    assert mode_of(path) == 0o600


def test_a_written_file_replaces_the_old_one_whole(
    store: CredentialsStore, open_umask: None
) -> None:
    store.write(FULL)
    store.write(CLIENT_ONLY)
    assert store.read() == CLIENT_ONLY


def test_replacing_a_file_that_others_could_read_leaves_mode_600(
    store: CredentialsStore, path: Path, open_umask: None
) -> None:
    store.write(FULL)
    path.chmod(0o644)
    store.write(FULL)
    assert mode_of(path) == 0o600


def test_a_finished_write_leaves_only_the_credentials_file_in_the_folder(
    store: CredentialsStore, path: Path
) -> None:
    store.write(FULL)
    assert [entry.name for entry in path.parent.iterdir()] == [NAME]


def test_the_write_goes_through_a_synced_temporary_file_of_the_documented_name(
    store: CredentialsStore, path: Path, monkeypatch: pytest.MonkeyPatch, open_umask: None
) -> None:
    events: list[str] = []
    temporary: list[Path] = []
    real_fsync, real_replace = os.fsync, os.replace

    def fsync(fd: int) -> None:
        events.append("fsync")
        real_fsync(fd)

    def replace(source: str | Path, target: str | Path) -> None:
        events.append("replace")
        temporary.append(Path(source))
        assert mode_of(Path(source)) == 0o600
        real_replace(source, target)

    monkeypatch.setattr(os, "fsync", fsync)
    monkeypatch.setattr(os, "replace", replace)
    store.write(FULL)
    assert events.index("fsync") < events.index("replace")
    assert temporary[0].parent == path.parent
    assert re.fullmatch(re.escape(NAME) + r"\.[0-9a-f]{16}\.tmp", temporary[0].name)


def test_a_write_that_fails_at_the_replace_leaves_no_temporary_file_and_the_old_file(
    store: CredentialsStore, path: Path, monkeypatch: pytest.MonkeyPatch, open_umask: None
) -> None:
    store.write(CLIENT_ONLY)

    def refuse(source: str | Path, target: str | Path) -> None:
        raise OSError(5, "disk trouble")

    monkeypatch.setattr(os, "replace", refuse)
    with pytest.raises(CredentialsFileError) as caught:
        store.write(FULL)
    assert str(caught.value).endswith(f"cannot be written: {os.strerror(errno.EIO)}.")
    assert [entry.name for entry in path.parent.iterdir()] == [NAME]
    monkeypatch.undo()
    assert store.read() == CLIENT_ONLY


# the refusals of a file that cannot be trusted


@pytest.mark.parametrize("mode", [0o640, 0o604, 0o660, 0o644, 0o666, 0o610, 0o601])
def test_a_file_that_group_or_others_can_reach_is_refused(
    store: CredentialsStore, path: Path, mode: int, open_umask: None
) -> None:
    store.write(FULL)
    path.chmod(mode)
    assert refusal_of(store) == (
        f"The Google Calendar credentials file {path} is refused: "
        f"group or others have access to it (run: chmod 600 {path})."
    )


@pytest.mark.parametrize("mode", [0o600, 0o400, 0o700])
def test_a_file_that_only_its_owner_can_reach_is_read(
    store: CredentialsStore, path: Path, mode: int, open_umask: None
) -> None:
    store.write(FULL)
    path.chmod(mode)
    assert store.read() == FULL


def test_a_file_of_another_owner_is_refused(path: Path, open_umask: None) -> None:
    CredentialsStore(path, os.getuid()).write(FULL)
    stranger = CredentialsStore(path, os.getuid() + 1)
    assert refusal_of(stranger) == (
        f"The Google Calendar credentials file {path} is refused: it belongs to another user."
    )


def test_a_symbolic_link_is_refused_even_when_its_target_is_fine(
    store: CredentialsStore, path: Path, tmp_path: Path, open_umask: None
) -> None:
    real = tmp_path / "elsewhere.json"
    CredentialsStore(real, os.getuid()).write(FULL)
    path.symlink_to(real)
    assert refusal_of(store) == (
        f"The Google Calendar credentials file {path} is refused: it is a symbolic link."
    )


def test_a_dangling_symbolic_link_is_refused_as_a_symbolic_link(
    store: CredentialsStore, path: Path, tmp_path: Path
) -> None:
    path.symlink_to(tmp_path / "nowhere.json")
    assert refusal_of(store).endswith("is refused: it is a symbolic link.")


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("not json at all", id="not json"),
        pytest.param("", id="empty"),
        pytest.param("[]", id="a list"),
        pytest.param("{}", id="an empty object"),
        pytest.param('{"client": 5}', id="a client that is not an object"),
        pytest.param('{"refresh_token": "1//tok' + "x" * 10, id="cut short"),
    ],
)
def test_a_file_that_is_not_what_tq_wrote_is_damaged(
    store: CredentialsStore, path: Path, text: str
) -> None:
    path.write_text(text, encoding="utf-8")
    path.chmod(0o600)
    error = refusal_error(store)
    assert str(error) == f"The Google Calendar credentials file {path} is damaged."
    assert error.hint == "set_up_again"


def test_a_damaged_file_message_never_holds_the_file_text(
    store: CredentialsStore, path: Path
) -> None:
    path.write_text('{"refresh_token": "1//secret-token', encoding="utf-8")
    path.chmod(0o600)
    assert "secret-token" not in refusal_of(store)


def test_the_refusal_is_a_calendar_error_that_names_its_path(path: Path) -> None:
    error = CredentialsFileError(path, "a reason")
    assert isinstance(error, CalendarError)
    assert isinstance(error, TqError)
    assert str(path) in str(error)


def test_a_group_or_others_refusal_has_no_hint(
    store: CredentialsStore, path: Path, open_umask: None
) -> None:
    store.write(FULL)
    path.chmod(0o644)
    assert refusal_error(store).hint is None


def test_an_other_owner_refusal_has_no_hint(path: Path, open_umask: None) -> None:
    CredentialsStore(path, os.getuid()).write(FULL)
    assert refusal_error(CredentialsStore(path, os.getuid() + 1)).hint is None


def test_a_symbolic_link_refusal_has_no_hint(
    store: CredentialsStore, path: Path, tmp_path: Path
) -> None:
    path.symlink_to(tmp_path / "nowhere.json")
    assert refusal_error(store).hint is None


def test_a_temporary_name_that_is_taken_is_never_overwritten_or_removed(
    store: CredentialsStore, path: Path, monkeypatch: pytest.MonkeyPatch, open_umask: None
) -> None:
    monkeypatch.setattr("tq.storage.calendar_credentials.random_text", lambda: "fixed-suffix")
    names: list[Path] = []
    real_replace = os.replace

    def spy(source: str | Path, target: str | Path) -> None:
        names.append(Path(source))
        real_replace(source, target)

    monkeypatch.setattr(os, "replace", spy)
    store.write(CLIENT_ONLY)
    monkeypatch.setattr(os, "replace", real_replace)
    taken = names[0]
    taken.write_text("someone else's file", encoding="utf-8")
    with pytest.raises(CredentialsFileError):
        store.write(FULL)
    assert taken.read_text(encoding="utf-8") == "someone else's file"
    assert store.read() == CLIENT_ONLY


# credentials_store


def test_the_store_of_the_settings_keeps_its_file_in_the_data_folder(
    data_home: Path, open_umask: None
) -> None:
    folder = data_home / SETTINGS.data_directory
    folder.mkdir(parents=True)
    store = credentials_store(SETTINGS)
    assert store.read() is None
    store.write(FULL)
    assert (folder / NAME).is_file()
    assert credentials_store(SETTINGS).read() == FULL


def test_the_store_of_the_settings_expects_the_running_user_as_owner(
    data_home: Path, open_umask: None
) -> None:
    (data_home / SETTINGS.data_directory).mkdir(parents=True)
    credentials_store(SETTINGS).write(FULL)
    assert credentials_store(SETTINGS).read() == FULL


def test_the_store_refuses_a_data_folder_under_the_windows_mounts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", "/mnt/c/somebody/data")
    refuse: Callable[[], object] = lambda: credentials_store(SETTINGS).read()  # noqa: E731
    with pytest.raises(TqError, match="/mnt"):
        refuse()

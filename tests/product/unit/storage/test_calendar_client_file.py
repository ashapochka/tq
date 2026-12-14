"""Tests of ``calendar_client_file``: reading the client file downloaded from Google."""

import errno
import json
import os
import threading
from pathlib import Path

import pytest

from tq.domain.calendar_client import OAuthClient
from tq.domain.calendar_errors import ClientFileError
from tq.storage.calendar_client_file import read_client_file

# Fake values built at run time: no real-looking secret is committed.
CLIENT_ID = "123456789012-" + "a" * 32 + ".apps.googleusercontent.com"
CLIENT_SECRET = "GOCSPX-" + "x" * 28
LIMIT = 65536

NOT_GOOGLE = (
    "The client file is not a Google OAuth client file. "
    "Download the client's JSON from the Google Cloud console."
)
NOT_REGULAR = "The client file is not a regular file; give the downloaded file itself."
SYMLINK = "The client file is a symbolic link; give the downloaded file itself."


def client_text() -> str:
    """The text of a Desktop app's client file."""
    return json.dumps({"installed": {"client_id": CLIENT_ID, "client_secret": CLIENT_SECRET}})


@pytest.fixture
def client_path(tmp_path: Path) -> Path:
    """A client file of a Desktop app, under a neutral name."""
    path = tmp_path / "desktop-client.json"
    path.write_text(client_text(), encoding="utf-8")
    return path


def refusal_of(path: Path | str, max_bytes: int = LIMIT) -> str:
    """Read the client file, expect a ``ClientFileError`` and return its text."""
    with pytest.raises(ClientFileError) as caught:
        read_client_file(str(path), max_bytes)
    return str(caught.value)


def test_a_desktop_client_file_gives_its_id_and_secret(client_path: Path) -> None:
    assert read_client_file(str(client_path), LIMIT) == OAuthClient(CLIENT_ID, CLIENT_SECRET)


def test_the_mode_and_owner_of_the_download_are_not_checked(client_path: Path) -> None:
    client_path.chmod(0o644)
    assert read_client_file(str(client_path), LIMIT).client_id == CLIENT_ID


def test_a_file_of_exactly_the_limit_is_read(tmp_path: Path) -> None:
    padded = tmp_path / "desktop-client.json"
    data = client_text().encode()
    padded.write_bytes(data)
    assert read_client_file(str(padded), len(data)).client_secret == CLIENT_SECRET


def test_a_file_one_byte_over_the_limit_is_too_large(tmp_path: Path) -> None:
    path = tmp_path / "desktop-client.json"
    data = client_text().encode()
    path.write_bytes(data)
    assert refusal_of(path, len(data) - 1) == NOT_GOOGLE


def test_a_file_far_over_the_limit_is_refused_as_not_a_client_file(tmp_path: Path) -> None:
    path = tmp_path / "desktop-client.json"
    path.write_bytes(client_text().encode() + b" " * (LIMIT + 1))
    assert refusal_of(path) == NOT_GOOGLE


def test_a_missing_file_gives_the_system_reason_and_never_the_path(tmp_path: Path) -> None:
    path = tmp_path / "typed-by-the-user-no-such.json"
    text = refusal_of(path)
    assert text == f"The client file cannot be read: {os.strerror(2)}."
    assert str(path) not in text


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores file permissions")
def test_a_file_that_may_not_be_read_gives_the_system_reason(client_path: Path) -> None:
    client_path.chmod(0)
    try:
        assert refusal_of(client_path) == f"The client file cannot be read: {os.strerror(13)}."
    finally:
        client_path.chmod(0o600)


class FailingRead:
    """The ``os`` module, but a read of an open file fails with EIO."""

    def __getattr__(self, name: str) -> object:
        return getattr(os, name)

    def read(self, fd: int, count: int) -> bytes:
        raise OSError(errno.EIO, "unused text")


def test_a_read_that_fails_after_the_open_gives_the_system_reason(
    client_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Covers calendar_client_file.py:47; rules out a bare OSError reaching the user."""
    monkeypatch.setattr("tq.storage.calendar_client_file.os", FailingRead())
    assert refusal_of(client_path) == f"The client file cannot be read: {os.strerror(errno.EIO)}."


class FailingReadWithoutErrno:
    """The ``os`` module, but a read of an open file fails with an ``OSError`` that has no errno."""

    def __getattr__(self, name: str) -> object:
        return getattr(os, name)

    def read(self, fd: int, count: int) -> bytes:
        raise OSError("the error's own text")


def test_an_error_without_an_errno_gives_its_own_text_not_success(
    client_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """C9: rules out ``os.strerror(0)`` ("Success") as the reason."""
    monkeypatch.setattr("tq.storage.calendar_client_file.os", FailingReadWithoutErrno())
    assert refusal_of(client_path) == "The client file cannot be read: the error's own text."


def test_a_folder_is_not_a_regular_file(tmp_path: Path) -> None:
    folder = tmp_path / "downloads"
    folder.mkdir()
    assert refusal_of(folder) == NOT_REGULAR


def test_a_symbolic_link_is_refused_even_when_its_target_is_fine(
    client_path: Path, tmp_path: Path
) -> None:
    link = tmp_path / "link.json"
    link.symlink_to(client_path)
    assert refusal_of(link) == SYMLINK


def test_a_fifo_is_refused_without_blocking(tmp_path: Path) -> None:
    fifo = tmp_path / "pipe.json"
    os.mkfifo(fifo)
    outcome: list[str] = []
    worker = threading.Thread(target=lambda: outcome.append(refusal_of(fifo)), daemon=True)
    worker.start()
    worker.join(5)
    if worker.is_alive():
        # Let a blocked open end, so the stray thread does not outlive the test.
        os.close(os.open(fifo, os.O_RDWR | os.O_NONBLOCK))
        worker.join(5)
        pytest.fail("reading a FIFO as the client file blocked")
    assert outcome == [NOT_REGULAR]


@pytest.mark.parametrize(
    "data",
    [
        pytest.param(b"", id="empty"),
        pytest.param(b"not json", id="not json"),
        pytest.param(b"\xff\xfe\x00bytes", id="not utf-8"),
        pytest.param(b"[]", id="a list"),
        pytest.param(b'{"other": {}}', id="no installed key"),
    ],
)
def test_a_file_that_is_not_a_google_client_file_is_refused(tmp_path: Path, data: bytes) -> None:
    path = tmp_path / "desktop-client.json"
    path.write_bytes(data)
    assert refusal_of(path) == NOT_GOOGLE


def test_a_web_client_file_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "desktop-client.json"
    path.write_text(json.dumps({"web": {"client_id": CLIENT_ID}}), encoding="utf-8")
    assert refusal_of(path).startswith("The client file is for a web application;")


def test_a_refusal_never_holds_the_secret(tmp_path: Path) -> None:
    path = tmp_path / "desktop-client.json"
    path.write_text(
        json.dumps({"installed": {"client_id": "bad", "client_secret": CLIENT_SECRET}}),
        encoding="utf-8",
    )
    text = refusal_of(path)
    assert text.startswith("The client file's client ID or secret does not look like Google's")
    assert CLIENT_SECRET not in text

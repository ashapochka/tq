"""Tests of ``check_data_location``: the refusal ``add`` makes before it asks for a title."""

import os
import stat
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq.service.opening import check_data_location
from tq.storage.failures import DataFolderNotOpenedError
from tq.storage.paths import DataDirectoryError

SETTINGS = configured_settings()


def test_a_data_location_under_mnt_is_refused_and_nothing_is_created(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A made-up name under /mnt: if the refusal ever broke, no real Windows drive is touched.
    location = "/mnt/tq-test-nonexistent"
    monkeypatch.setenv("XDG_DATA_HOME", location)
    with pytest.raises(DataDirectoryError) as caught:
        check_data_location(SETTINGS)
    assert "/mnt" in str(caught.value)
    assert not Path(location).exists()


@pytest.mark.skipif(os.geteuid() == 0, reason="root may enter any folder")
def test_a_data_location_that_cannot_be_entered_is_refused_and_nothing_is_created(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = tmp_path / SETTINGS.data_directory
    folder.mkdir()
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    folder.chmod(0)
    try:
        with pytest.raises(DataFolderNotOpenedError):
            check_data_location(SETTINGS)
    finally:
        folder.chmod(stat.S_IRWXU)
    assert list(folder.iterdir()) == []


def test_a_usable_data_location_gives_none_and_creates_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    assert check_data_location(SETTINGS) is None
    assert list(tmp_path.iterdir()) == []

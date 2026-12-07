"""The notifier's settings file: its paths, its checks and its template (D1)."""

import errno
import os
import stat
from pathlib import Path

import pytest

from notify_lib.settings import (
    NotifierError,
    config_path,
    load_settings,
    state_folder,
    write_template,
)
from team_support.notifier_files import fake_token, write_config

HOME = Path("/home/someone")


def test_config_path_defaults_under_home_when_unset() -> None:
    assert config_path({}, HOME) == HOME / ".config" / "agent-team" / "notifier.toml"


@pytest.mark.parametrize("value", ["", "relative/dir"])
def test_config_path_ignores_an_empty_or_relative_variable(value: str) -> None:
    assert config_path({"XDG_CONFIG_HOME": value}, HOME) == (
        HOME / ".config" / "agent-team" / "notifier.toml"
    )


def test_config_path_uses_an_absolute_variable() -> None:
    assert config_path({"XDG_CONFIG_HOME": "/etc/x"}, HOME) == Path(
        "/etc/x/agent-team/notifier.toml"
    )


def test_state_folder_defaults_under_home_when_unset() -> None:
    assert state_folder({}, HOME) == HOME / ".local" / "state" / "agent-team"


@pytest.mark.parametrize("value", ["", "relative/dir"])
def test_state_folder_ignores_an_empty_or_relative_variable(value: str) -> None:
    assert state_folder({"XDG_STATE_HOME": value}, HOME) == HOME / ".local/state/agent-team"


def test_state_folder_uses_an_absolute_variable() -> None:
    assert state_folder({"XDG_STATE_HOME": "/var/s"}, HOME) == Path("/var/s/agent-team")


def test_load_settings_reads_values_and_defaults(tmp_path: Path) -> None:
    path = write_config(tmp_path)
    settings = load_settings(path)
    assert settings.path == path
    assert settings.bot_token == fake_token()
    assert settings.chat_id == "42"
    assert settings.telegram_api == "https://api.telegram.org"
    assert settings.checks_api == "https://healthchecks.io"
    assert settings.ping_url is None
    assert settings.api_key is None
    assert settings.toast is True
    assert settings.timeout_seconds == 10
    assert settings.period_seconds == 300
    assert settings.idle_minutes == 30


def test_load_settings_reads_the_optional_keys(tmp_path: Path) -> None:
    path = write_config(
        tmp_path,
        telegram_api="http://127.0.0.1:1",
        ping_url="http://127.0.0.1:2/ping/abc",
        api_key="key",
        checks_api="http://127.0.0.1:3",
        extra_top="timeout_seconds = 2.5",
        extra_tables="[desktop]\ntoast = false\n[watch]\nperiod_seconds = 0.5\nidle_minutes = 7",
    )
    settings = load_settings(path)
    assert (settings.telegram_api, settings.checks_api) == (
        "http://127.0.0.1:1",
        "http://127.0.0.1:3",
    )
    assert (settings.ping_url, settings.api_key) == ("http://127.0.0.1:2/ping/abc", "key")
    assert settings.toast is False
    assert (settings.timeout_seconds, settings.period_seconds, settings.idle_minutes) == (
        2.5,
        0.5,
        7,
    )


def test_refusal_1_a_missing_file(tmp_path: Path) -> None:
    path = tmp_path / "notifier.toml"
    with pytest.raises(NotifierError) as error:
        load_settings(path)
    assert str(error.value) == (
        f"the notifier is not set up: {path} does not exist (run: notify.py init)"
    )


def test_refusal_2_another_owner(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = write_config(tmp_path)
    mine = os.getuid()
    monkeypatch.setattr(os, "getuid", lambda: mine + 1)
    with pytest.raises(NotifierError) as error:
        load_settings(path)
    assert str(error.value) == f"{path} is refused: it belongs to another user"


@pytest.mark.parametrize("mode", [0o640, 0o604, 0o660, 0o644])
def test_refusal_3_group_or_others_access(tmp_path: Path, mode: int) -> None:
    path = write_config(tmp_path, mode=mode)
    with pytest.raises(NotifierError) as error:
        load_settings(path)
    assert str(error.value) == (
        f"{path} is refused: group or others have access to it (run: chmod 600 {path})"
    )


def test_refusal_4_not_toml(tmp_path: Path) -> None:
    path = tmp_path / "notifier.toml"
    path.write_text("this is = = not toml\n", encoding="utf-8")
    path.chmod(0o600)
    with pytest.raises(NotifierError) as error:
        load_settings(path)
    assert str(error.value).startswith(f"{path} cannot be read: ")
    assert len(str(error.value)) > len(f"{path} cannot be read: ")


def test_a_file_that_cannot_be_read_is_refused_with_the_system_reason(tmp_path: Path) -> None:
    path = tmp_path / "notifier.toml"
    path.mkdir()
    path.chmod(0o700)
    with pytest.raises(NotifierError) as error:
        load_settings(path)
    assert str(error.value) == f"{path} cannot be read: {os.strerror(errno.EISDIR)}"


@pytest.mark.parametrize("key", ["timeout_seconds", "watch.period_seconds", "watch.idle_minutes"])
@pytest.mark.parametrize("value", ['"soon"', "true", "[1, 2]"])
def test_a_non_number_in_a_numeric_key_is_refused(tmp_path: Path, key: str, value: str) -> None:
    if "." in key:
        table, name = key.split(".")
        path = write_config(tmp_path, extra_tables=f"[{table}]\n{name} = {value}")
    else:
        path = write_config(tmp_path, extra_top=f"{key} = {value}")
    with pytest.raises(NotifierError) as error:
        load_settings(path)
    assert str(error.value) == f"{path} holds a non-number in {key}"


def test_a_settings_folder_that_is_a_file_is_refused_with_the_system_reason(tmp_path: Path) -> None:
    folder = tmp_path / "agent-team"
    folder.write_text("in the way", encoding="utf-8")
    path = folder / "notifier.toml"
    with pytest.raises(NotifierError) as error:
        load_settings(path)
    assert str(error.value) == f"{path} cannot be read: {os.strerror(errno.ENOTDIR)}"


@pytest.mark.parametrize("key", ["timeout_seconds", "watch.period_seconds", "watch.idle_minutes"])
@pytest.mark.parametrize("value", ["0", "-1", "inf", "nan", "-inf", "0.0"])
def test_a_number_that_is_not_above_zero_is_refused(tmp_path: Path, key: str, value: str) -> None:
    if "." in key:
        table, name = key.split(".")
        path = write_config(tmp_path, extra_tables=f"[{table}]\n{name} = {value}")
    else:
        path = write_config(tmp_path, extra_top=f"{key} = {value}")
    with pytest.raises(NotifierError) as error:
        load_settings(path)
    assert str(error.value) == f"{path} needs a number above zero in {key}"


def test_a_non_number_is_refused_before_a_missing_telegram_key(tmp_path: Path) -> None:
    path = write_config(tmp_path, token="", extra_top='timeout_seconds = "x"')
    with pytest.raises(NotifierError) as error:
        load_settings(path)
    assert str(error.value) == f"{path} holds a non-number in timeout_seconds"


@pytest.mark.parametrize(
    ("token", "chat_id", "missing"),
    [("", "42", "bot_token"), ("x", "", "chat_id"), ("", "", "bot_token")],
)
def test_refusal_5_a_missing_telegram_key(
    tmp_path: Path, token: str, chat_id: str, missing: str
) -> None:
    path = write_config(tmp_path, token=token, chat_id=chat_id)
    with pytest.raises(NotifierError) as error:
        load_settings(path)
    assert str(error.value) == f"{path} lacks telegram.{missing}"


def test_the_refusals_come_in_their_order(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "notifier.toml"
    path.write_text("= not toml\n", encoding="utf-8")
    path.chmod(0o644)
    with pytest.raises(NotifierError, match="group or others"):
        load_settings(path)
    mine = os.getuid()
    monkeypatch.setattr(os, "getuid", lambda: mine + 1)
    with pytest.raises(NotifierError, match="another user"):
        load_settings(path)


def test_write_template_writes_a_private_file_in_a_private_folder(tmp_path: Path) -> None:
    path = tmp_path / "new" / "agent-team" / "notifier.toml"
    write_template(path)
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert stat.S_IMODE(path.parent.stat().st_mode) == 0o700
    text = path.read_text(encoding="utf-8")
    assert text.startswith("# The team notifier's settings and secrets (ADR-27). Keep this file")
    for line in ('bot_token = ""', 'chat_id = ""', 'ping_url = ""', 'api_key = ""', "toast = true"):
        assert line in text
    for table in ("[telegram]", "[healthchecks]", "[desktop]"):
        assert table in text


def test_the_template_is_refused_until_it_is_filled_in(tmp_path: Path) -> None:
    path = tmp_path / "notifier.toml"
    write_template(path)
    with pytest.raises(NotifierError) as error:
        load_settings(path)
    assert str(error.value) == f"{path} lacks telegram.bot_token"


def test_write_template_never_overwrites(tmp_path: Path) -> None:
    path = tmp_path / "notifier.toml"
    path.write_text("mine\n", encoding="utf-8")
    with pytest.raises(NotifierError) as error:
        write_template(path)
    assert str(error.value) == f"{path} already exists"
    assert path.read_text(encoding="utf-8") == "mine\n"

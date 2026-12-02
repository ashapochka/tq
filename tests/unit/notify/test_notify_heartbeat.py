"""The heartbeat's ping and pause (D5, D6), and the notifier's independence of ``tq`` (D10)."""

import ast
from collections.abc import Iterator
from pathlib import Path

import pytest

from notify_lib.heartbeat import check_id, pause, ping
from notify_lib.settings import NotifierError, Settings, load_settings
from support.fake_http import FakeServer, fake_server
from support.notifier_files import write_config
from support.team_files import ROOT

UUID = "6f1c2b3a-0000-4000-8000-123456789abc"


@pytest.fixture
def server() -> Iterator[FakeServer]:
    with fake_server() as fake:
        yield fake


def settings_for(
    tmp_path: Path, server: FakeServer, *, key: str | None = "secret-key", extra_top: str = ""
) -> Settings:
    path = write_config(
        tmp_path,
        ping_url=f"{server.url}/ping/{UUID}",
        api_key=key,
        checks_api=server.url,
        extra_top=extra_top,
    )
    return load_settings(path)


def test_check_id_is_the_last_part_of_the_ping_url() -> None:
    assert check_id(f"https://hc-ping.com/{UUID}") == UUID


def test_ping_gets_the_ping_url(server: FakeServer, tmp_path: Path) -> None:
    ping(settings_for(tmp_path, server))
    (request,) = server.requests
    assert (request.method, request.path) == ("GET", f"/ping/{UUID}")


def test_ping_reports_an_http_error(server: FakeServer, tmp_path: Path) -> None:
    server.queue(500, b"oops")
    with pytest.raises(NotifierError) as error:
        ping(settings_for(tmp_path, server))
    assert str(error.value) == "healthchecks.io answered HTTP 500"


def test_ping_times_out_on_a_server_that_never_answers(server: FakeServer, tmp_path: Path) -> None:
    server.never_answer()
    with pytest.raises(NotifierError) as error:
        ping(settings_for(tmp_path, server, extra_top="timeout_seconds = 0.3"))
    assert str(error.value) == "healthchecks.io did not answer within 0.3 seconds"


def test_pause_posts_to_the_check_with_the_api_key(server: FakeServer, tmp_path: Path) -> None:
    pause(settings_for(tmp_path, server))
    (request,) = server.requests
    assert (request.method, request.path) == ("POST", f"/api/v3/checks/{UUID}/pause")
    assert request.headers["x-api-key"] == "secret-key"


def test_pause_needs_an_api_key(server: FakeServer, tmp_path: Path) -> None:
    settings = settings_for(tmp_path, server, key=None)
    with pytest.raises(NotifierError) as error:
        pause(settings)
    assert str(error.value) == f"{settings.path} lacks healthchecks.api_key"
    assert server.requests == []


def test_pause_reports_an_http_error_without_the_key(server: FakeServer, tmp_path: Path) -> None:
    server.queue(401, b"{}")
    with pytest.raises(NotifierError) as error:
        pause(settings_for(tmp_path, server))
    assert str(error.value) == "healthchecks.io answered HTTP 401"
    assert "secret-key" not in str(error.value)


def imports_tq(source: str) -> bool:
    """Whether the module's syntax tree imports ``tq`` or a submodule of it."""
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import) and any(
            alias.name.split(".")[0] == "tq" for alias in node.names
        ):
            return True
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "tq":
            return True
    return False


def test_the_import_check_finds_tq_in_a_sample() -> None:
    assert imports_tq("import tq.cli")
    assert imports_tq("from tq.storage import db")
    assert not imports_tq("import json\nfrom notify_lib import web")


def test_no_notifier_module_imports_tq() -> None:
    modules = sorted((ROOT / "scripts" / "notify_lib").glob("*.py"))
    command = ROOT / "scripts" / "notify.py"
    modules += [command] if command.exists() else []
    names = {path.name for path in modules}
    assert {"settings.py", "web.py", "telegram.py", "toast.py", "heartbeat.py"} <= names
    assert [p.name for p in modules if imports_tq(p.read_text(encoding="utf-8"))] == []

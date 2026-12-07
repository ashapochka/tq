"""The heartbeat's ping and pause (D5, D6); the core's independence of the product is FT-A in
``tests/shared/unit/test_test_areas.py``."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from notify_lib.heartbeat import check_id, pause, ping
from notify_lib.settings import NotifierError, Settings, load_settings
from team_support.fake_http import FakeServer, fake_server
from team_support.notifier_files import write_config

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

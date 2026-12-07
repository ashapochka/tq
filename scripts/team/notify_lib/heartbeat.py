"""The outside heartbeat (healthchecks.io): the ping and the pause (D5, D6)."""

from urllib.parse import urlsplit

from notify_lib.settings import NotifierError, Settings
from notify_lib.web import request

_SERVICE = "healthchecks.io"


def check_id(ping_url: str) -> str:
    """Return the check's ID, the last part of its ping URL's path."""
    return urlsplit(ping_url).path.rstrip("/").rsplit("/", 1)[-1]


def _required(settings: Settings, value: str | None, key: str) -> str:
    """Return a healthchecks value, or refuse by naming the missing key (not its value)."""
    if value is None:
        raise NotifierError(f"{settings.path} lacks healthchecks.{key}")
    return value


def _call(settings: Settings, url: str, *, data: bytes | None, headers: dict[str, str]) -> None:
    """Send one request to healthchecks.io; any answer but 2xx is an error."""
    status, _ = request(
        url, data=data, headers=headers, timeout=settings.timeout_seconds, service=_SERVICE
    )
    if not 200 <= status < 300:
        raise NotifierError(f"{_SERVICE} answered HTTP {status}")


def ping(settings: Settings) -> None:
    """Ping the check once: ``GET`` of the ping URL.

    Args:
        settings: The notifier's settings; ``healthchecks.ping_url`` must be set.

    Raises:
        NotifierError: If the URL is not set, the service does not answer or answers
            with a status other than 2xx.
    """
    url = _required(settings, settings.ping_url, "ping_url")
    _call(settings, url, data=None, headers={})


def pause(settings: Settings) -> None:
    """Pause the check through the healthchecks.io API, with the API key.

    Args:
        settings: The notifier's settings; ``ping_url`` and ``api_key`` must be set.

    Raises:
        NotifierError: If a key is not set, the service does not answer or answers
            with a status other than 2xx. The message never holds the key.
    """
    ping_url = _required(settings, settings.ping_url, "ping_url")
    api_key = _required(settings, settings.api_key, "api_key")
    url = f"{settings.checks_api}/api/v3/checks/{check_id(ping_url)}/pause"
    _call(settings, url, data=b"", headers={"X-Api-Key": api_key})

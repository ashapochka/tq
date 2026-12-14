"""Storage layer: the one module that talks to Google over HTTP.

It uses ``http.client`` directly, so no redirect is ever followed (a token would go to the new
address) and an HTTPS connection always verifies the certificate with the default context.
"""

import http.client
import json
import ssl
import urllib.parse
from collections.abc import Mapping
from dataclasses import dataclass

from tq.storage.calendar_failures import GoogleUnreachableError, InsecureUrlError

_LOOPBACK = "127.0.0.1"


@dataclass(frozen=True)
class HttpReply:
    """What Google answered: the status and the body as a JSON object (empty when it was not)."""

    status: int
    body: Mapping[str, object]


class GoogleHttp:
    """Sends the requests of the sign-in and the calendar calls."""

    def __init__(self, timeout_seconds: int, max_bytes: int, program: str) -> None:
        """Keep the limits.

        Args:
            timeout_seconds: How long one request may wait.
            max_bytes: The most of an answer's body that is read.
            program: The program's name, for the errors built here and by the callers.
        """
        self.timeout_seconds = timeout_seconds
        self.max_bytes = max_bytes
        self.program = program

    def post_form(self, url: str, fields: Mapping[str, str]) -> HttpReply:
        """Post form-encoded fields, with no token header.

        Args:
            url: An ``https://`` address, or an ``http://127.0.0.1`` one.
            fields: The form fields.

        Returns:
            The status and the JSON object body.

        Raises:
            InsecureUrlError: The URL is not HTTPS and not on loopback.
            GoogleUnreachableError: The network failed or the wait ran out.
        """
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        return self._send("POST", url, headers, urllib.parse.urlencode(fields).encode())

    def request_json(
        self, method: str, url: str, token: str, body: Mapping[str, object] | None
    ) -> HttpReply:
        """Send a request with a Bearer token and an optional JSON body.

        Args:
            method: The HTTP method.
            url: An ``https://`` address, or an ``http://127.0.0.1`` one.
            token: The access token.
            body: The JSON body, or ``None`` for none.

        Returns:
            The status and the JSON object body.

        Raises:
            InsecureUrlError: The URL is not HTTPS and not on loopback.
            GoogleUnreachableError: The network failed or the wait ran out.
        """
        headers = {"Authorization": f"Bearer {token}"}
        data = None if body is None else json.dumps(body).encode()
        if data is not None:
            headers["Content-Type"] = "application/json; charset=utf-8"
        return self._send(method, url, headers, data)

    def _send(
        self, method: str, url: str, headers: dict[str, str], data: bytes | None
    ) -> HttpReply:
        """Send one request and read the bounded answer; every network failure is ``from None``."""
        parts = urllib.parse.urlsplit(url)
        if parts.scheme != "https" and not (parts.scheme == "http" and parts.hostname == _LOOPBACK):
            raise InsecureUrlError(self.program) from None
        target = parts.path + ("?" + parts.query if parts.query else "")
        try:
            connection = (
                http.client.HTTPSConnection(
                    parts.netloc, timeout=self.timeout_seconds, context=ssl.create_default_context()
                )
                if parts.scheme == "https"
                else http.client.HTTPConnection(parts.netloc, timeout=self.timeout_seconds)
            )
            try:
                connection.request(method, target, body=data, headers=headers)
                answer = connection.getresponse()
                raw = answer.read(self.max_bytes)
            finally:
                connection.close()
        except (OSError, http.client.HTTPException):
            raise GoogleUnreachableError(self.timeout_seconds, self.program) from None
        return HttpReply(answer.status, _json_object(raw))


def _json_object(raw: bytes) -> Mapping[str, object]:
    """Parse ``raw`` as a JSON object; anything else gives an empty mapping."""
    try:
        parsed = json.loads(raw)
    except ValueError:
        return {}
    return parsed if isinstance(parsed, dict) else {}

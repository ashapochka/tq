"""One HTTP request with a timeout, whose errors never carry the URL (D2, D5, D6).

Telegram's URL holds the bot token, so every failure is reworded here, from None.
"""

import http.client
import urllib.error
import urllib.request
from collections.abc import Mapping

from notify_lib.settings import NotifierError


def request(
    url: str,
    *,
    data: bytes | None,
    headers: Mapping[str, str],
    timeout: float,
    service: str,
) -> tuple[int, bytes]:
    """Send one request and return the answer, whatever its status.

    Args:
        url: The address. It may hold a secret and is never put in an error.
        data: The body of a POST, or None for a GET.
        headers: The request headers.
        timeout: Seconds to wait for the connection and for each read.
        service: The name used in error messages, such as ``Telegram``.

    Returns:
        The HTTP status and the body, an HTTP error status included.

    Raises:
        NotifierError: On a timeout, no connection, a malformed address or a protocol error.
    """
    method = "GET" if data is None else "POST"
    try:
        try:
            built = urllib.request.Request(url, data=data, headers=dict(headers), method=method)
            with urllib.request.urlopen(built, timeout=timeout) as answer:
                return answer.status, answer.read()
        except urllib.error.HTTPError as error:
            with error:
                return error.code, error.read()
    except (ValueError, http.client.InvalidURL):
        raise NotifierError(f"{service} could not be reached: the address is malformed") from None
    except http.client.HTTPException as error:
        name = type(error).__name__
        raise NotifierError(f"{service} could not be reached: {name}") from None
    except OSError as error:
        reason = error.reason if isinstance(error, urllib.error.URLError) else error
        if isinstance(reason, TimeoutError):
            raise NotifierError(f"{service} did not answer within {timeout:g} seconds") from None
        raise NotifierError(f"{service} could not be reached: {reason}") from None

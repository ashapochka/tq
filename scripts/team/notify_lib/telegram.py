"""Telegram: the notice text and its send through ``sendMessage`` (D2)."""

import html
import json
import time
from collections.abc import Callable
from typing import Any

from notify_lib.settings import NotifierError, Settings
from notify_lib.web import request

MAX_LENGTH = 4096
_MARKER = "\n[cut]"
_MAX_RETRY_WAIT = 30
_MAX_TITLE = 256


def notice_text(title: str, body: str) -> str:
    """Build the HTML text of a notice: a bold title, a blank line, the body.

    Args:
        title: The first line.
        body: The text under it. It is cut, never refused, when the whole is too long.

    Returns:
        The text, at most ``MAX_LENGTH`` characters, markup in the brief escaped.
    """
    head = f"<b>{html.escape(title[:_MAX_TITLE])}</b>"
    if not body:
        return head
    prefix = head + "\n\n"
    text = prefix + html.escape(body)
    if len(text) <= MAX_LENGTH:
        return text
    room = MAX_LENGTH - len(prefix) - len(_MARKER)
    # Escaping is per character, so cutting the raw body never splits an entity.
    # The whole is too long, so the loop stops before the end of the body.
    kept = 0
    used = len(html.escape(body[0]))
    while used <= room:
        kept += 1
        used += len(html.escape(body[kept]))
    return prefix + html.escape(body[:kept]) + _MARKER


def _post(settings: Settings, text: str) -> tuple[int, dict[str, Any]]:
    """Post the message once; return the HTTP status and the JSON answer (``{}`` if none)."""
    payload = {
        "chat_id": settings.chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    url = f"{settings.telegram_api}/bot{settings.bot_token}/sendMessage"
    status, body = request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        timeout=settings.timeout_seconds,
        service="Telegram",
    )
    try:
        answer = json.loads(body)
    except ValueError:
        answer = {}
    return status, answer if isinstance(answer, dict) else {}


def _reason(status: int, answer: dict[str, Any]) -> str:
    """Word a failed answer: Telegram's own error when it gave one, else the HTTP status."""
    if answer.get("ok") is False:
        return f"Telegram answered {answer.get('error_code')}: {answer.get('description')}"
    return f"Telegram answered HTTP {status}"


def send_message(
    settings: Settings, text: str, sleep: Callable[[float], None] = time.sleep
) -> None:
    """Send one message to the configured chat; a 429 is retried once.

    Args:
        settings: The notifier's settings.
        text: The HTML text, from ``notice_text``.
        sleep: Waits for the retry; injected so tests need no real time.

    Raises:
        NotifierError: If Telegram refuses, does not answer or cannot be reached.
            The message never holds the token or the URL.
    """
    status, answer = _post(settings, text)
    if status == 429:
        parameters = answer.get("parameters") or {}
        sleep(min(parameters.get("retry_after", 1), _MAX_RETRY_WAIT))
        status, answer = _post(settings, text)
    if status != 200 or answer.get("ok") is not True:
        raise NotifierError(_reason(status, answer))

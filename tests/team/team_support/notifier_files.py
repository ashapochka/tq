"""Builders of the notifier's settings file and of a token-shaped fake token."""

from pathlib import Path


def fake_token() -> str:
    """A token-shaped string, built at run time so no file holds one."""
    return "".join(["123456789", ":", "Ab_-" * 8 + "xyz"])


def write_config(
    folder: Path,
    *,
    token: str | None = None,
    chat_id: str = "42",
    telegram_api: str | None = None,
    ping_url: str | None = None,
    api_key: str | None = None,
    checks_api: str | None = None,
    extra_top: str = "",
    extra_tables: str = "",
    mode: int = 0o600,
) -> Path:
    """Write ``notifier.toml`` into ``folder`` with the given mode and return its path."""
    folder.mkdir(parents=True, exist_ok=True)
    token = fake_token() if token is None else token
    lines = [extra_top, "[telegram]", f'bot_token = "{token}"', f'chat_id = "{chat_id}"']
    if telegram_api:
        lines.append(f'api_base = "{telegram_api}"')
    lines.append("[healthchecks]")
    if ping_url:
        lines.append(f'ping_url = "{ping_url}"')
    if api_key:
        lines.append(f'api_key = "{api_key}"')
    if checks_api:
        lines.append(f'api_base = "{checks_api}"')
    lines.append(extra_tables)
    path = folder / "notifier.toml"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    path.chmod(mode)
    return path

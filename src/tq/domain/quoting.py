"""Domain: quoting a typed value inside a message."""

import unicodedata


def escaped(text: str) -> str:
    r"""Return ``text`` with each control character written as an escape, and no quotes.

    Each control character (Unicode category Cc: U+0000-U+001F and U+007F-U+009F) is
    written as Python writes it in a string literal (``\n``, ``\t``, ``\x1b``), so a message
    cannot move the terminal's cursor or change its colours. Every other character, a
    backslash included, is kept.

    Args:
        text: The text to make safe for the terminal.

    Returns:
        The text with control characters written as escapes.
    """
    return "".join(
        repr(char)[1:-1] if unicodedata.category(char) == "Cc" else char for char in text
    )


def quoted(text: str) -> str:
    """Return ``text`` between single quotes, as typed, for a message that repeats it.

    Quotes inside the text are kept as they are; control characters are escaped (see
    ``escaped``).

    Args:
        text: The value the user typed.

    Returns:
        The text in single quotes, with control characters written as escapes.
    """
    return f"'{escaped(text)}'"

"""Domain layer: telling a plain word, one that may belong to a title, from broken-time leftovers.

When a due text is only partly read, the words left over may be a title that
``--due`` swallowed, or just the rest of a broken time such as ``9:5pm``.
"""

from collections.abc import Sequence

TIME_LETTER_WORDS = frozenset({"am", "pm", "a", "p", "z", "utc"})
"""Words made of time letters only, in any letter case and with or without dots
(``a.m.``, ``u.t.c.``); they are never plain words."""


def has_plain_word(words: Sequence[str]) -> bool:
    """Tell whether some word is a plain word, one that could belong to a title.

    A plain word holds a letter of any alphabet and no digit, and is not one of
    ``TIME_LETTER_WORDS`` once its dots are removed. So ``call`` and ``copies``
    are plain words, while ``9:5``, ``9:5pm``, ``T9:5Z``, ``+01:00``, ``2027``,
    ``PM`` and ``P.M.`` are not.

    Args:
        words: The words left after the longest readable part of a due text.

    Returns:
        True when at least one word is a plain word.
    """
    return any(_is_plain(word) for word in words)


def _is_plain(word: str) -> bool:
    """Tell whether one word is a plain word."""
    return (
        any(char.isalpha() for char in word)
        and not any(char.isdigit() for char in word)
        and word.casefold().replace(".", "") not in TIME_LETTER_WORDS
    )

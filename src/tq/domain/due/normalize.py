"""Domain layer: cleaning up the text of a due time before it is read."""

import re

# A "T" between a year-first date and a time, as in 2027-03-05T14:00 or 2027.03.05T14:00
# (after lowercasing).
_DATE_TIME_JOINER = re.compile(r"(\d{4}[-/.]\d{1,2}[-/.]\d{1,2})t(?=\d)")


# A clock word and the separate am/pm after it, as in "5 pm" or "5:30 pm". The lookarounds
# keep it to whole words, so "100 pm", "5 pmx" and "5.30 pm" are left alone.
_SPACED_AM_PM = re.compile(r"(?<!\S)(\d{1,2}(?::\d{2})?) (am|pm)(?!\S)")


def normalize(text: str) -> str:
    """Return the text in the one shape the parser reads.

    Lowercase, with single spaces; ``@`` and the ``T`` in ``2027-03-05T14:00``
    become spaces; and the filler word ``at`` is dropped (``tomorrow at 9am``).
    Only the whole word ``at`` is dropped, so ``saturday`` is untouched. A clock
    word and a separate ``am`` or ``pm`` become one word: ``5 pm`` reads as ``5pm``.

    Args:
        text: What the user typed after ``--due``.

    Returns:
        The cleaned text; empty if nothing is left.
    """
    lowered = text.lower().replace("@", " ")
    lowered = _DATE_TIME_JOINER.sub(r"\1 ", lowered)
    cleaned = " ".join(word for word in lowered.split() if word != "at")
    return _SPACED_AM_PM.sub(r"\1\2", cleaned)

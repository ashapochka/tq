"""Domain layer: cleaning up the text of a due time before it is read."""

import re

# A "T" between a year-first date and a time, as in 2027-03-05T14:00 (after lowercasing).
_DATE_TIME_JOINER = re.compile(r"(\d{4}[-/]\d{2}[-/]\d{2})t(?=\d)")


def normalize(text: str) -> str:
    """Return the text in the one shape the parser reads.

    Lowercase, with single spaces; ``@`` and the ``T`` in ``2027-03-05T14:00``
    become spaces; and the filler word ``at`` is dropped (``tomorrow at 9am``).
    Only the whole word ``at`` is dropped, so ``saturday`` is untouched.

    Args:
        text: What the user typed after ``--due``.

    Returns:
        The cleaned text; empty if nothing is left.
    """
    lowered = text.lower().replace("@", " ")
    lowered = _DATE_TIME_JOINER.sub(r"\1 ", lowered)
    return " ".join(word for word in lowered.split() if word != "at")

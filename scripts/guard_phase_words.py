"""The phase guard's reading of the user's words (ADR-42 rule 4): whether a prompt says
"accept" or "apply". The word counts anywhere in the prompt, except in a sentence that is a
question and after a negation in its clause (the user's choice, 2026-12-09, B-159).
Standard library only. A guard script: the Lead's lane.
"""

from __future__ import annotations

import re

# A sentence ends at ".", "!" or "?" before white space or the end, so "accept.md" stays one
# word, and always at ";" and a line break.
SENTENCE_END = re.compile(r"[.!?](?=\s|$)|[;\n]")
NEGATIONS = frozenset(
    {
        *("not", "no", "never", "cannot"),
        *("dont", "wont", "cant", "didnt", "doesnt", "isnt", "arent", "wasnt", "werent"),
        *("shouldnt", "wouldnt", "couldnt", "havent", "hasnt", "mustnt"),
    }
)
ABBREVIATIONS = ("e.g.", "i.e.")
AROUND_A_WORD = ".,!?;:\"'()[]{}*_`"


def says(text: str, word: str) -> bool:
    """True when the prompt says ``word`` (lower case): as a word of its own, in a sentence
    that does not end with ``?``, with no negation before it in its clause (cut at commas)."""
    lowered = text.lower().replace("\u2019", "'")
    for short in ABBREVIATIONS:  # their dots end no sentence
        lowered = lowered.replace(short, short.replace(".", ""))
    for sentence, end in _sentences(lowered):
        if end == "?":
            continue
        for clause in sentence.split(","):
            before: list[str] = []
            for raw in clause.split():
                found = raw.strip(AROUND_A_WORD)
                if found == word and not any(_negation(seen) for seen in before):
                    return True
                before.append(found)
    return False


def _sentences(text: str) -> list[tuple[str, str]]:
    """Each sentence of the text with the mark that ends it (``""`` for the last one)."""
    found: list[tuple[str, str]] = []
    start = 0
    for mark in SENTENCE_END.finditer(text):
        found.append((text[start : mark.start()], mark.group()))
        start = mark.end()
    found.append((text[start:], ""))
    return found


def _negation(word: str) -> bool:
    """True for "not", "no", "never", "cannot", a word ending in "n't", and the common
    forms of such a word written without the apostrophe ("dont", "shouldnt")."""
    return word in NEGATIONS or word.endswith("n't")

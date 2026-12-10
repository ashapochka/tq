"""The phase guard's reading of the user's words (ADR-42 rule 4): whether a prompt says
"accept" or "apply". The word counts anywhere in the prompt, except in a sentence that is a
question and after a negation in its clause (the user's choice, 2026-12-09, B-159). Also
how many changes an answer to the start choice picks (L-73, B-188), and the ``prompt``
mode, which records what the user's words decide.
Standard library only. A guard script: the Lead's lane.
"""

from __future__ import annotations

import re

import guard_phase_record as state

DELIVER = re.compile(r"^\s*/deliver\s+(\S+)")
OVERRIDE = re.compile(r"phase-guard (off|on)\b")
# Numbers apart by a comma, white space or "and" (", and" too), with one full stop at the end.
PICKS = re.compile(r"\d+(?:(?:\s*,\s*(?:and\s+)?|\s+and\s+|\s+)\d+)*\.?")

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


def start_picks(text: str) -> int | None:
    """How many different changes a prompt picks when it answers the start choice: the
    numbers it is made of, or 1 for "go" (the default); None for any other prompt."""
    answer = text.strip().lower()
    if answer == "go":
        return 1
    if not PICKS.fullmatch(answer):
        return None
    return len({int(number) for number in re.findall(r"\d+", answer)})


def prompt(text: str, session: state.State) -> None:
    """Record the user's own words: the override, "apply" or /deliver, "accept", and the
    answer to the start choice. A message the harness injects (a task notice, an agent's
    report) starts with ``<`` and records nothing."""
    lowered = text.lower().strip()
    if lowered.startswith("<"):
        return
    override = OVERRIDE.match(lowered)  # only at the start: a quote lifts nothing
    if override:
        session["off"] = override.group(1) == "off"
    deliver = DELIVER.match(text)
    applied: object = ""
    if deliver:
        applied = deliver.group(1)
    elif says(text, "apply"):
        applied = session.get("g1")
    if isinstance(applied, str) and applied:
        state.edit_changes(applied, {"applied": state.now()})
    if says(text, "accept") and isinstance(session.get("g2"), str):
        session["accepted"] = session["g2"]
    if session.get("start") is True:
        _answer_start(text, session)


def _answer_start(text: str, session: state.State) -> None:
    """An answer to the start choice ends it, and the latest answer decides the run: several
    picks start one, one pick or "go" ends an earlier one (L-73). Any other prompt leaves
    the choice open."""
    picks = start_picks(text)
    if picks is not None:
        del session["start"]
        if picks >= 2:
            session["run"] = True
        else:
            session.pop("run", None)

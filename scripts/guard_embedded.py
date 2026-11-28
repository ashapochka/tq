"""What a shell command carries inside it: quotes, here-documents, command substitutions,
and the command a wrapper (``env``, ``sudo``, ``xargs``, ``timeout``...) runs.

The real-data guard (``guard_shell``) reads quoted text and here-documents as data unless
the command runs them (design D3 of fix-lead-commands). This module only finds that text
and those words; ``guard_shell`` decides whether they run tq.
"""

from __future__ import annotations

import re

# Words that run the command after them, each with its options that take a separate value
# (design D3, corrected during apply). A value given after "=" is part of its option's word.
WRAPPERS: dict[str, frozenset[str]] = {
    "env": frozenset({"-u", "-C", "--unset", "--chdir"}),
    "sudo": frozenset(
        {"-u", "-g", "-p", "-C", "-D", "-r", "-t", "-U", "--user", "--group", "--prompt"}
        | {"--close-from", "--chdir", "--role", "--type", "--other-user"}
    ),
    "nice": frozenset({"-n", "--adjustment"}),
    "exec": frozenset({"-a"}),
    "xargs": frozenset(
        {"-a", "-d", "-E", "-I", "-L", "-n", "-P", "-s", "--arg-file", "--delimiter", "--eof"}
        | {"--replace", "--max-lines", "--max-args", "--max-procs", "--max-chars"}
    ),
    "timeout": frozenset({"-k", "-s", "--kill-after", "--signal"}),
    **dict.fromkeys(("time", "nohup", "command", "builtin"), frozenset[str]()),
}
_ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
# A here-document marker: <<WORD, <<-WORD, <<'WORD' or <<"WORD", but not a <<< here-string.
_HERE_DOCUMENT = re.compile(r"(?<!<)<<(?!<)(-?)\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\2")


def quote_states(text: str, quote: str = "") -> list[str]:
    """For each character, the quote it is inside (``"'"``, ``'"'`` or ``""``).

    One more entry follows: the quote still open after the text. ``quote`` is the one
    already open before it.
    """
    states: list[str] = []
    escaped = False
    for char in text:
        states.append(quote)
        if escaped:
            escaped = False
        elif char == "\\" and quote != "'":
            escaped = True
        elif quote == "" and char in "'\"":
            quote = char
        elif char == quote:
            quote = ""
    return [*states, quote]


def split_here_documents(command: str) -> tuple[str, list[tuple[str, str, bool]]]:
    """Take the here-document bodies out of a command.

    Returns the command without them, and for each body the line that opened it, the body
    itself and whether its marker word was quoted (a quoted marker's body is plain text; an
    unquoted one's still runs its command substitutions). A ``<<`` inside quotes opens no
    here-document; a body with no closing line runs to the end of the command.
    """
    lines = command.split("\n")
    kept: list[str] = []
    bodies: list[tuple[str, str, bool]] = []
    quote = ""  # the quote still open at the end of the kept lines
    index = 0
    while index < len(lines):
        line = lines[index]
        kept.append(line)
        index += 1
        states = quote_states(line, quote)
        quote = states[-1]
        for marker in _HERE_DOCUMENT.finditer(line):
            if states[marker.start()]:
                continue  # inside quotes: not a here-document
            body: list[str] = []
            while index < len(lines) and not _closes(lines[index], marker):
                body.append(lines[index])
                index += 1
            index += 1  # the closing line
            bodies.append((line, "\n".join(body), bool(marker.group(2))))
    return "\n".join(kept), bodies


def _closes(line: str, marker: re.Match[str]) -> bool:
    """Whether ``line`` closes the here-document (``<<-`` allows leading tabs)."""
    closing = line.lstrip("\t") if marker.group(1) else line
    return closing == marker.group(3)


def substitutions(text: str, quotes: bool = True) -> list[str]:
    """The text of each unescaped ``$(...)`` and backtick span outside single quotes.

    With ``quotes=False`` (the body of an unquoted here-document, where quote characters are
    plain text) only a backslash keeps a span from running.
    """
    states = quote_states(text) if quotes else [""] * (len(text) + 1)
    found: list[str] = []
    index = 0
    while index < len(text):
        outside_single = states[index] != "'" and not text[:index].endswith("\\")
        if outside_single and text.startswith("$(", index):
            end = _closing_parenthesis(text, index + 2)
            found.append(text[index + 2 : end])
            index = end + 1
        elif outside_single and text[index] == "`":
            end = text.find("`", index + 1)
            end = len(text) if end < 0 else end
            found.append(text[index + 1 : end])
            index = end + 1
        else:
            index += 1
    return found


def _closing_parenthesis(text: str, start: int) -> int:
    """The index of the ``)`` that closes a ``$(`` whose text starts at ``start``, or the
    text's length when none does."""
    depth = 1
    for index in range(start, len(text)):
        if text[index] == "(":
            depth += 1
        elif text[index] == ")":
            depth -= 1
            if depth == 0:
                return index
    return len(text)


def command_words(segment: list[str]) -> list[str]:
    """The words of a simple command after assignments, wrappers (with their options and
    the values those take) and ``uv run``: the command it really runs, first.
    """
    words = list(segment)
    while words:
        word = words[0]
        if word in WRAPPERS:
            words = _after_options(words[1:], WRAPPERS[word])
            if word == "timeout":
                words = words[1:]  # the duration
        elif _ASSIGNMENT.match(word) or word.startswith("-") or word == "uvx":
            words.pop(0)
        elif word == "uv" and len(words) > 1 and words[1] == "run":
            del words[:2]
        else:
            break
    return words


def _after_options(words: list[str], valued: frozenset[str]) -> list[str]:
    """The words after a wrapper's options, skipping the value of each option in ``valued``."""
    index = 0
    while index < len(words) and words[index].startswith("-"):
        index += 2 if words[index] in valued else 1
    return words[index:]

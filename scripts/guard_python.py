"""Whether text or embedded Python code runs tq: the patterns the real-data guard reads with.

``guard_shell`` reads a command it cannot split with ``TQ_COMMAND`` and ``TQ_MODULE``, and
Python code (a ``python -c`` argument, or a here-document given to Python) with
``python_code_runs_tq`` (design D12 of add-workflow-script, L-43). An extra ask is the safe
failure. A guard script: only the Lead edits it.
"""

from __future__ import annotations

import io
import re
import tokenize

from guard_embedded import WRAPPERS

# tq as a command word, at a line start or after a shell operator, optionally after
# assignments and wrappers (each with its options), with a path prefix (design 4b).
_WRAPPER_WORDS = "|".join(sorted({*WRAPPERS, "uvx"})) + r"|uv\s+run"
_SETTINGS = r"(?:[A-Za-z_][A-Za-z0-9_]*=\S*\s+)*"
_RUNS = rf"\s*{_SETTINGS}(?:(?:{_WRAPPER_WORDS})\s+(?:-\S*\s+)*{_SETTINGS})*(?:\S*/)?tq"
TQ_COMMAND = re.compile(rf"(?:^|[;&|(`]|\$\(){_RUNS}(?=\s|$|[;&|)`])", re.MULTILINE)
# Inside a Python string: no backtick anchor (prose writes `tq` as a code span), and after a
# wrapper any words of the same command may come before tq (``timeout 60 tq``, R-01).
_TEXT_RUNS = rf"\s*{_SETTINGS}(?:(?:{_WRAPPER_WORDS})\s(?:[^\n;&|]*?\s)?)?(?:\S*/)?tq"
TQ_IN_TEXT = re.compile(rf"(?:^|[;&|(]|\$\(){_TEXT_RUNS}(?=\s|$|[;&|)<>])", re.MULTILINE)
TQ_MODULE = re.compile(r"tq\.cli|-m\s+tq\b")
_IMPORT_TQ = re.compile(r"\b(?:import|from)\s+tq\b")
# In Python code: tq as a word of its own, not part of a path or a longer name.
TQ_IN_CODE = re.compile(r"(?<![\w/.-])tq(?![\w/-])")
# A Python string token: its prefix, its quotes, and the text between them.
_STRING = re.compile(r"^[A-Za-z]*(\"\"\"|'''|\"|')(.*)\1$", re.DOTALL)
_FSTRING_START = getattr(tokenize, "FSTRING_START", None)  # Python 3.12 and later
_FSTRING_MIDDLE = getattr(tokenize, "FSTRING_MIDDLE", None)
_FSTRING_END = getattr(tokenize, "FSTRING_END", None)


def python_code_runs_tq(code: str) -> bool:
    """Whether Python code may run tq: ``tq`` as a name, or a string that runs or names it.

    A string counts when tq is a command word in it (at its start, a line start, or after a
    shell operator or a wrapper such as ``uv run``), or when it names ``tq.cli``, ``-m tq``
    or ``import tq``. ``print("every tq run")`` does not count. Code that cannot be
    tokenized counts when tq appears as a word.
    """
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(code).readline))
    except (tokenize.TokenError, SyntaxError):
        return bool(TQ_IN_CODE.search(code))
    if any(token.type == tokenize.NAME and token.string == "tq" for token in tokens):
        return True
    return any(_text_runs_tq(text) for text in _string_texts(tokens))


def _string_texts(tokens: list[tokenize.TokenInfo]) -> list[str]:
    """Each string's text without its prefix and quotes; an f-string's with ``{}`` for fields."""
    texts: list[str] = []
    open_fstrings: list[list[str]] = []  # a stack: f-strings can nest
    for token in tokens:
        if token.type == tokenize.STRING:
            texts.append(_STRING.sub(r"\2", token.string))
        elif token.type == _FSTRING_START:
            open_fstrings.append([])
        elif token.type == _FSTRING_END:
            texts.append("".join(open_fstrings.pop()))
        elif open_fstrings:
            open_fstrings[-1].append(token.string if token.type == _FSTRING_MIDDLE else "{}")
    return texts


def _text_runs_tq(text: str) -> bool:
    text = text.replace("\\n", "\n").replace("\\t", " ")  # the escapes a shell string holds
    return bool(TQ_IN_TEXT.search(text) or TQ_MODULE.search(text) or _IMPORT_TQ.search(text))

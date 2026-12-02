# Design

## Interview

Held on 2026-12-01, before the unattended run of the rest of wave 3 (L-53):

- B-102 (1), the piped empty title answer: the user chose "Always end the line": the error
  starts on its own line whether the answer was typed or piped.
- B-102 (2), the priority refusal's quotes: single quotes everywhere, as the question's
  recommendation said; the user did not object.
- Everything else in B-69 states behavior that already holds; the reviews' fixes were
  accepted by the user when the findings were deferred (2026-11-28, 2026-11-30).

## D1. The prompt's line end (`src/tq/cli/prompts.py`)

`ask(question: str, stdin: TextIO) -> str` keeps its signature. After `stdin.readline()`
it ends the prompt's line on standard error (`print(file=sys.stderr)`) unless
`stdin.isatty()` is true and the answer ends with `"\n"`:

```python
answer = stdin.readline()
if not (stdin.isatty() and answer.endswith("\n")):
    print(file=sys.stderr)
return answer
```

The docstring says: "The prompt's line is ended on standard error after the answer is
read, unless the answer was typed at a terminal with a line end, which the terminal's echo
already ends: so what follows always starts on its own line."

What the user sees, standard error:

| Input | Before | After |
|---|---|---|
| typed at a terminal, `call\n` | `Title: ` | `Title: ` (unchanged) |
| piped `call\n` | `Title: ` | `Title: \n` |
| piped `\n` | `Title: tq: A title is required.\n` | `Title: \ntq: A title is required.\n` |
| ended without a line end (typed or piped) | `Title: \n` | `Title: \n` (unchanged) |
| closed input (`<&-`) | `Title: \n...` | unchanged |

Purge asks only at a terminal, so its question is unchanged; "Answer ended without a line
end" still holds.

## D2. Typed values quoted in single quotes (`src/tq/domain/quoting.py`, new)

B-102 found the priority refusal quoting `don't` as `"don't"` (Python's `repr`). Six more
messages build their quote the same way, so the same word gives the same wrong quotes
there (found at BUILD, 2026-12-02; the user chose "single quotes everywhere" in the
interview). One helper serves all seven:

```python
def quoted(text: str) -> str:
    """Return ``text`` between single quotes, as typed, for a message that repeats it.

    Quotes inside the text are kept as they are. Each control character (Unicode
    category Cc: U+0000-U+001F and U+007F-U+009F) is written as Python writes it in a
    string literal (``\n``, ``\t``, ``\x1b``), so a message cannot move the terminal's
    cursor or change its colours. Every other character, a backslash included, is kept.
    """
```

Built as `"'" + "".join(repr(char)[1:-1] if unicodedata.category(char) == "Cc" else char
for char in text) + "'"`. Examples: `don't` -> `'don't'`; `say "hi"` -> `'say "hi"'`;
`a\b` -> `'a\b'`; `1` ESC `[31m` -> `'1\x1b[31m'`; `é` -> `'é'`.

It replaces `{x!r}` at the first seven places and hand-typed quotes at the four
`render/hints.py` places, with no other change to the messages:

| File | Message |
|---|---|
| `src/tq/domain/priority.py` | `Unknown priority {quoted(text)}. Use high, ...` |
| `src/tq/domain/task_ids.py` | `{quoted(text)} is not a task ID. Write the number, like 3 or #3.` |
| `src/tq/domain/due/__init__.py` | `{quoted(shown)} is not a real date and time. Use ...` |
| `src/tq/domain/due/__init__.py` | `{quoted(shown)} is too far in the future; ...` |
| `src/tq/domain/due/__init__.py` | `Unrecognized due time {quoted(shown)}. Use ...` |
| `src/tq/domain/due/dates.py` | `{quoted(first)} could be day-month or month-day. ...` |
| `src/tq/service/due_text.py` | `{error} Only {quoted(prefix)} reads as a due time.` |
| `src/tq/render/hints.py` | `{program} add: if {quoted(word)} is part of the title, ...` (corrected during apply) |
| `src/tq/render/hints.py` | `{program}: warning: TZ is {quoted(value)}, which is not ...` (corrected during apply) |
| `src/tq/render/hints.py` | `{program}: unexpected {quoted(word)} after --version. ...` (corrected during apply) |
| `src/tq/render/hints.py` | `{program}: unknown {kind} {quoted(word)}. Try '{program} --help'.` (corrected during apply) |

Corrected during apply (code, UX and architecture reviews, F-01 of each): the four
`render/hints.py` messages already wrote hand-typed single quotes, so the first table, made
from the `!r` sites, missed them; they sent control characters to the terminal raw. They
now use `quoted` too (render -> domain is allowed). `'{program} --help'` is a command
example, not a typed value, and keeps its literal quotes. The command-line parser's own
wording (`unrecognized arguments:`, and `ignored explicit argument` with its own `%r` quotes) is
left as it is: the requirement says so (code review rerun, F-01), and B-108 covers it.

Three sites cannot be reached with an apostrophe (`due/__init__.py:71` and `:107`,
`dates.py:112`: their grammars take digits and month names only); their tests check the
single quotes with an ordinary value, and `quoted`'s own tests cover the rest.

A fitness test (`tests/unit/test_architecture_rules.py`,
`test_messages_quote_values_only_through_quoted`; architecture review F-02) walks the
syntax tree of every module under `src/tq` but `domain/quoting.py` and fails on a `!r`
conversion or a `repr(` call, and on a value between hand-typed single quotes in an
f-string (`'{x}'`) unless the value is `program` or `_APP_ID` (a command example and a
fixed name).

`quoted` is domain (pure text, no I/O); `service/due_text.py` may import it (service ->
domain). The command line prints each message as before (`tq: <message>`, status 1, or
argparse's usage error, status 2).

## D3. Scenarios that already hold

These scenarios state current behavior; their tests pass on the current code and are red
only under a mutation (`change-lifecycle`, BUILD step 2, `--passing`):

| Scenario | Mutation that must turn it red |
|---|---|
| Done view lists the highest ID first among tasks done at once | in `src/tq/domain/ordering.py` line 47, sort by `-task.id` in the key (ties lowest ID first) |
| Bin view lists the highest ID first among tasks removed at once | the same at line 61 |
| Impossible calendar value | drop the accepted formats from the "is not a real date and time" message |
| Unknown priority name, Priority number out of range | change the message's wording |
| Text that is not an ID refused, No ID given (done) | change the not-an-ID message |
| No ID given to rm, No ID given to restore | none needed: argparse's own message; a guard against status drift |
| Abbreviated option refused by purge, Watch refuses an abbreviated option | set `allow_abbrev=True` on the purge and watch parsers |
| Titles line up | none: only a date is added |
| Configuration file without a version reported | none: only the requirement's text changed |

The moved scenario "Prompt answered with an empty line" keeps its test; its Gherkin
comment names its new requirement, "Reject an empty title". The Gherkin comment of
"Title entered at the prompt" names "Ask for a missing title".

## Package tree and layers

One module is added: `src/tq/domain/quoting.py` (domain), used by `domain/priority.py`,
`domain/task_ids.py`, `domain/due/__init__.py`, `domain/due/dates.py` and
`service/due_text.py`: seven uses, so the helper is justified. `cli/prompts.py` is
presentation. No layer rule changes.

## Test strategy

- Unit: `tests/unit/cli/test_prompts.py` gains the piped and terminal cases of D1 (a
  `StringIO` is not a terminal; the terminal is a `StringIO` whose `isatty()` returns
  true); `tests/unit/domain/test_priority.py` checks the message for `urgent`, `4` and
  `don't` exactly; `tests/unit/domain/test_quoting.py` (new) checks `quoted` on the D2
  examples, a tab, a line break, DEL and U+009B; each of the six other messages gets one
  apostrophe case in its existing unit test module.
- Behavior: every new or changed scenario of the deltas, in the existing feature files and
  step modules. "Title prompt on standard error" runs at a terminal (the `World`'s
  terminal input, `tests/support/world.py`).
- End-to-end: `tests/e2e/test_command_line_e2e.py`'s closed-pipe test pipes `call mom\n`,
  so its standard error becomes `Title: \n`; `tests/e2e/test_add_e2e.py` keeps its
  closed-input expectation.
- Tools, unchanged: ruff (lint and format, `--no-cache`), mypy strict, pytest with 100%
  branch coverage of `src/` and `scripts/`.

## Spec review of the deltas

Run at PROPOSE (`docs/reviews/spec-review/2026-12-02-close-spec-gaps.md`): five findings, all fixed in the delta. F-01: "Mark tasks done" and "Remove tasks to the bin" now say every task of one command gets the same time, which the tie-order scenarios rely on (the code already takes one time per command). F-02: "Impossible calendar value" checks the accepted formats and status 1, not the message start, which its own requirement states. F-03, F-04: wording restored. F-05: undo's refusal requirement says status 2 too.

## ADR candidates

None: no decision outlives this change.

## Estimate

Counted: 3 task groups (2 test-engineer runs, 1 software-engineer run); about 22 files (2
source, 12 test, 9 delta specs, README and records); 17 scenarios added or changed, 2
code points; reviewers: code, UX, QA (architecture not expected: no structural change).
Size **medium**. Comparable: polish-cli-wording's wording points, slim-test-layers,
tidy-test-support. Range **$12-24, 25-55 min** from G1 to G2 (the plan's estimate holds).

## Risks

None above low. The prompt change could add a blank line for a terminal that does not
echo (a terminal with echo turned off): `tq` never turns echo off, so this is not rated.

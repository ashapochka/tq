# Proposal

## Why

Six ways of using `tq` end in a Python traceback instead of a one-line message:

- a task ID beyond 64 bits (D-01);
- a read-only data directory, or one that cannot be created (D-02);
- a file that is not a tq database (D-03);
- tens of thousands of IDs in one command (D-07);
- another program holding the database locked past the 5-second timeout (found by the architecture audit H-01, not yet in `qa/DEFECTS.md`);
- a closed output pipe, which leaves a stack message and exit status 120 (D-08).

They are the project's only open crash defects, and `CLAUDE.md` says to fix those first.

The audit traced the storage cases to one structural cause. Storage's documented contracts name `sqlite3` exceptions and `OSError`, while `cli` may not import `sqlite3` or `tq.storage` (ADR-04). So nothing above storage can catch a database failure by type.

## What Changes

- **Storage reports its failures as `TqError` subclasses.**
  - Every way the task database or its data location can fail to open, be read or be written is translated inside `storage` into a `TqError` subclass with a one-line message. The cases are: cannot be created, cannot be written, is not a tq database, busy past the timeout, and any other database error.
  - The message names the file or folder and says what the user can do.
  - Storage's docstring contracts stop naming `sqlite3` types.
  - The command line already prints any `TqError` as one `tq:` line with exit status 1, so no new handler is needed there.
- **Task IDs that cannot exist are unknown.** An ID above the largest one SQLite can store gets the usual "There is no task #N." refusal, for `done`, `rm` and `restore`, and nothing changes.
- **Too many IDs are refused up front.** More than 1000 IDs in one `done`, `rm` or `restore` is refused with one line saying the limit, and nothing changes. Up to 1000 works as today.
- **A closed output pipe ends quietly.** If the reader of `tq`'s output goes away (`tq list | head -1`), `tq` stops without a message on standard error. It exits with status 141, as command-line tools stopped by a closed pipe usually do.
- **Error wording rule.** A decision record settles where user-facing error wording lives (B-24), and the new messages follow it. It is drafted with `/architect decide` as ADR-16.
- **Fitness tests for the remaining design rules (B-22):**
  - storage contracts name no `sqlite3` or `OSError` types, which keeps this change's fix in place;
  - the service imports no `sqlite3` or `os`;
  - only `cli` prints, reads input or exits;
  - only `cli` reads the clock;
  - migrations only add, and `len(_MIGRATIONS) == SCHEMA_VERSION - 1`;
  - every domain dataclass is frozen;
  - there is no abstract base or `Protocol`.
- **QA defect log.** The lock-timeout case is logged as D-09, and D-01, D-02, D-03, D-07, D-08 and D-09 are verified fixed by `/qa`.
- Out of scope:
  - B-19 (D-04 to D-06, the due parser and option abbreviations) moves to the next change. It touches `add` and the due specs, which fires B-21 (decide on the QA observations), and the two belong together.
  - A catch-all handler for unexpected exceptions. It would hide real bugs behind a vague message. Every known failure gets a specific translation instead.
  - Changing the wording of existing errors, unless ADR-16 requires it.

## Capabilities

### New Capabilities
- `failure-reporting`: how `tq` fails when its surroundings let it down. A data location or task database that cannot be used ends in one clear line and a non-zero exit, never a traceback, and changes nothing. A closed output pipe ends silently with status 141, after the command's work is done.

### Modified Capabilities
- `task-completion`: "Refuse unknown task IDs and change nothing" now covers an ID of any length, with a new scenario. A new requirement limits `done` to 1000 IDs.
- `task-removal`: the same for `rm` and `restore`: an ID of any length, two new scenarios, and a new 1000-ID requirement.

## Impact

- Code:
  - `src/tq/storage/` translates errors: a new module for the translation, contract docstrings, an ID range filter where tasks are loaded, and the error classes, whose home is settled by ADR-16;
  - `src/tq/service.py` adds the 1000-ID limit;
  - `src/tq/cli/` handles the closed pipe in `run()`. `cli/__init__.py` is at 197 of 200 lines, so the pipe handling goes in a small new module.
- Tests:
  - new feature file `failure_reporting.feature`;
  - end-to-end tests for the read-only directory, the corrupt file, the held lock and the closed pipe;
  - unit tests for the translation;
  - `tests/unit/test_architecture.py` gains the B-22 fitness tests.
- Docs: the README Architecture section, if a module is added.
- `qa/DEFECTS.md` (D-09 logged; fixes verified) and QA scenarios through `/qa`.
- Backlog:
  - completes B-18, B-22 and B-24;
  - B-19 is re-triggered to "with B-21, in the next change that touches add or due";
  - B-20 (QA runner gaps) is touched only if `/qa` needs a held lock. The end-to-end test covers it either way.
- **ADR needed:** yes, ADR-16 (error wording, B-24). It must not contradict ADR-04: storage stays the only layer that touches `sqlite3`, and `cli` still never imports it.
- No dependency, schema or database format change. No settings, hooks or permissions change.

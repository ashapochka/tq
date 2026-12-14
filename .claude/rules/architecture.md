---
paths:
  - "src/tq/**"
---

# Code structure

Layers, dependencies pointing inward only (ADR-04):
`cli` -> `render`, `service`, `domain`; `service` -> `storage`, `domain`;
`storage` -> `domain`. The package tree and each module's job are in the
README "Architecture" section: update it together with the code (a unit test
checks the files match).

- `domain`: stdlib only, pure, no I/O (no `print`, `input`, `sys`, `os`, `sqlite3`).
- `storage`: the only layer that touches the disk or `sqlite3`, and the only one that reads
  the surroundings: environment variables, the zone database, files, package data
  (ADR-22). Outside it, no module imports `os`, `pathlib`, `zoneinfo`, `importlib`,
  `tomllib`, `configparser`, `shutil`, `glob`, `secrets`, `random` or `uuid` (ADR-48),
  calls the builtin `open`, or uses
  `environ`, `environb` or `getenv`. The one allowance is `cli/exits.py`'s `os.open`,
  `os.devnull`, `os.dup2`, `os.close` and `os.O_WRONLY` (ADR-22 rule 4); the argument-less
  `.astimezone()` may appear only in `domain` and `render` (rule 3). Only
  `storage/desktop.py` imports `subprocess`, in any layer (ADR-14 rule 8). Only
  `storage/google_http.py` imports `http.client` or `ssl`, and no module imports
  `urllib.request` (ADR-49 rule 12). Only `storage/calendar_redirect.py` imports `socket`,
  `select` or `selectors`, and no module of `src/tq` imports `http.server` or `socketserver`
  (ADR-49 rule 2). Only `cli/calendar.py` imports `termios`, inside `flush_terminal`, to
  drop a late paste (ADR-49 rule 3e). Random bytes for the sign-in come from `storage/calendar_random.py`
  (`secrets`), beside `trace_file` (ADR-48). Fitness tests in
  `tests/shared/unit/test_architecture_rules.py` check these, except two that review
  checks: the sign-in's random bytes come from `calendar_random` (the test checks only that
  `secrets` stays in storage), and the `termios` import sits inside `flush_terminal` (the
  tests check which module imports it and that `tq list` and `tq watch --once` load none).
- The values `src/tq/config.toml` holds are those ADR-22 rule 5 lists. They are loaded
  once per start by `cli.run` through `service.settings.load_settings()` into a frozen
  `Settings` (`domain/settings.py`) and passed down as arguments: a function or class that
  uses one value takes that value; one that uses two or more, or keeps them, takes the
  whole `Settings` (ADR-22 rule 6). Never a constant, a module global or a cached loader
  (fitness tests in `tests/shared/unit/test_architecture_rules.py`; aliases and hand-made caches
  are left to review).
  Adding a value to the file, or keeping a new name or limit as a code constant, is a
  decision: stop and raise it.
- `service`: one method per user action; never imports `cli`, `argparse`, `sys`.
- `render`: pure text builders; returns strings, never prints. A parser or text that only
  one command uses may instead live, as a pure function or constant, in that command's
  `cli` module (ADR-25); a command's `cli` module never imports another command's.
- `cli`: the only module that reads arguments or stdin, prints, or exits.
  It never imports `sqlite3` or `tq.storage`.
- If a change needs a forbidden import, stop and raise it. Do not add it.
  `tests/shared/unit/test_architecture.py` enforces these rules.
- The program's name comes from `Settings.command`: no string in `src/tq` names the program,
  so a text that says `tq` (the calendar's name, a browser page, a message) is built with a
  `program: str` argument (ADR-22 rules 5 and 6; `test_the_source_names_no_configured_value`
  in `tests/shared/unit/test_configuration_copies.py`).
- In `domain`, `service` and `storage`, no text names a command or an option: an error class
  there builds the cause and carries a hint, and the command's `cli` module adds the hint
  sentence, built there or by a `render` function (ADR-24 rule 7;
  `test_the_layers_below_the_command_line_name_no_command_and_no_option` in
  `tests/shared/unit/test_architecture_rules.py`).
- A message that repeats a value (one the user typed, or the `TZ` value) quotes it with
  `quoted()` from `domain/quoting.py`. Outside that module no code uses `!r`, `repr(` or a
  value between hand-typed single quotes in an f-string; only `program` and `_APP_ID`, a
  command example and a fixed name, may stand between literal quotes (program-help;
  `test_messages_quote_values_only_through_quoted` in
  `tests/shared/unit/test_architecture_rules.py` checks it; string concatenation, `%` and
  `.format`, and quotes not next to a single value are left to review). Words a message
  lists without quotes (argparse's `unrecognized arguments:`) or writes for the shell (the
  hint after a command name that follows task IDs) go through `escaped()` instead
  (program-help); any other message uses `quoted()`.
- Every command-line parser is a `CommandParser` (`cli/command_parser.py`), so its usage
  errors quote an `ignored explicit argument` value with `quoted()` and escape every
  control character of typed words (program-help; `test_every_parser_is_a_command_parser`
  finds `ArgumentParser` imported from `argparse`, or called by its bare name or as an
  attribute of any module, outside that module; a parser class reached through an
  assignment is left to review).
- The reasons behind these rules are the accepted decisions in
  `docs/architecture/decisions/`. A change that contradicts one stops and raises
  it: a decision is superseded by a new record, never edited into its opposite.

## Design judgment

Review judges these; the bullets that name a test are also checked at the gates.

- Plain functions for transformations (parsing, validation); objects where
  state needs protecting (a connection, a service holding its store). Value
  objects are frozen.
- SOLID in a small way: one reason to change per module, dependencies passed
  in through constructors, no inheritance for code reuse: a class's base is only
  `Exception`, the `TqError` family, `Enum` or `IntEnum`, or `argparse.ArgumentParser` for
  `CommandParser`, which overrides `error` as argparse documents (checked by
  `test_no_class_of_tq_inherits_for_code_reuse` in `tests/shared/unit/test_architecture_rules.py`).
- Do not over-abstract: no factory, registry or plugin mechanism until two concrete
  uses exist; no single-method stateless classes. An ABC or `Protocol` base is a
  decision even then: the base-class rule above allows neither, so stop and raise it.
- A layer package's `__init__.py` (`domain`, `storage`, `service`, `render`) is a marker: a
  docstring that re-exports nothing, so each name is imported from the module that
  holds it (`tests/shared/unit/test_architecture_rules.py`). Code in an `__init__.py` is the
  exception and is its package's entry point: `cli` (`run`, `main`, dispatch) and
  `domain/due` (`parse_due`). The `tq` package's own `__init__.py` holds only its
  docstring: names and tuning values come from `src/tq/config.toml` (ADR-22).
- Modules 200 lines or less (`tests/shared/unit/test_architecture.py` enforces it),
  functions about 25 or less. Split by job, not by size alone.
- Every public module, class, function and method has a Google-style
  docstring (purpose, arguments, returns, raises, caller obligations). Ruff
  checks its presence on `src/`. Comments explain why, never what.
- Name each module after its layer and job so the tree reads on its own.
- A comment that defers work is written `TODO(B-nn)` and names an open item in
  `BACKLOG.md`; `tests/records/unit/test_backlog.py` rejects any other TODO.

# Proposal

## Why

B-220. When tq refuses a command it prints one `tq: ...` line on stderr and leaves nothing
behind, so an AI agent asked to troubleshoot tq after the fact has nothing to read. This change
adds an opt-in trace the agent can read. It goes before the Google Calendar work (ADR-47), so
that work's failures are traced from the start; B-224 will add its HTTP details to this trace.

## What Changes

- **command-trace (new):** with `TQ_TRACE=1`, every command appends one JSON line to
  `$XDG_STATE_HOME/tq/trace.jsonl` (default `~/.local/state/tq/trace.jsonl`); an absolute path in
  `TQ_TRACE` names the file instead. Unset, empty or `0` writes nothing and warns of nothing;
  any other value (`true`, a relative path) writes nothing and gives one warning line on stderr
  after the command's output. The file is owner-only.
- The line holds the format version, the time, a run id, tq's version, the data folder, the
  command name, the option names, the task IDs, the count of the other words and the exit status.
  `ts` is the command's start time (for `watch`, the time of each step). Outside an error's
  message it never holds a title, an option value or an unknown command word.
- A usage error (exit 2) is traced with `"error":{"kind":"usage"}`.
- `json` and the formatter load only when tracing is on.
- A refusal is traced with the error's kind and the exact text the user saw. A crash is traced
  with the kind, the message and the traceback frames; stderr keeps today's full traceback.
- A trace that cannot be written gives one warning line on stderr after the command's output;
  stdout and the exit status stay as they were.
- `tq watch` writes a line when it starts, one when it ends and one for each failed check (a busy
  database, a toast that failed); a healthy check writes nothing.
- Code: a pure `domain/trace.py`, a storage `trace_file.py` and `Environment` additions, a
  service `Tracer`, and `main` and `watch` wired to it. Three new settings in `config.toml`.

## Assumptions

- No duration field: the clock is read once (ADR-22).
- A run whose configuration file cannot be read writes no trace: there are no settings yet.
- Usage errors (exit 2) are traced with `"kind":"usage"` only; their message is B-226.
- Ctrl-C (exit 130) is traced without an `error`.
- Only `1` or an absolute path switches the trace on; a named path's folder is not created.
- No rotation; the `/mnt` rule of the data folder does not apply to the trace.

## Non-goals

Ideas the subject-matter expert's consult left out: rotating or trimming the trace file; a debug
mode that prints to stderr; an "include titles" switch; stable error codes; one line per HTTP
call (B-224 may add them). B-226: the usage message, a start line or duration per command, a
session label.

## Capabilities

### New Capabilities

- `command-trace`: the opt-in trace file (9 requirements, 29 scenarios).

### Modified Capabilities

None. `failure-reporting` is unchanged: the stderr line of a refusal still holds.

## Impact

- Code: `src/tq/domain/trace.py` (new), `src/tq/domain/settings.py`,
  `src/tq/storage/trace_file.py` (new), `src/tq/storage/environment.py`,
  `src/tq/storage/configuration.py`, `src/tq/config.toml`, `src/tq/service/tracing.py` (new),
  `src/tq/cli/__init__.py`, `src/tq/cli/watch.py`.
- Rules and drivers: `.claude/rules/storage.md`, `.claude/rules/architecture.md`,
  `docs/architecture/drivers.md` (QS-19's measure, QS-20).
- Specs and tests: the new delta spec; `tests/product/features/command_trace.feature` (new) with
  its step module and `tests/support/steps_trace.py` (new); unit tests for the domain, storage
  and service; `tests/product/e2e/test_trace_e2e.py` (new); `tests/conftest.py` pins
  `XDG_STATE_HOME` and removes `TQ_TRACE`; the fitness tests in
  `tests/shared/unit/test_architecture_rules.py`.
- Docs: `README.md` (a "Tracing for troubleshooting" section, the package tree, the `config.toml`
  copies); ADR-48 (the trace's location, format and privacy rule; written `proposed`); consequence
  lines in ADR-22 (new reads: `TQ_TRACE`, `XDG_STATE_HOME`, randomness for the run id), ADR-10 and
  ADR-47.
- Users see: nothing unless they set `TQ_TRACE`.
- Backlog: `Backlog: B-220` (the change completes it).
- Risks: see the design ("Risks").

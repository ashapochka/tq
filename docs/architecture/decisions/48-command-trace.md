# ADR-48 An opt-in trace for agents: TQ_TRACE switches on JSON lines in the XDG state home, an allowlist of fields plus the error the user saw, built by a pure domain function, written by storage, and loaded only when switched on
- status: accepted
- date: 2026-12-14
- origin: add-agent-logging

## Context

- **The question.** Where, in what format and under what privacy rule does tq leave a record an AI agent can read after a command, and how does the writer fit ADR-04's layers and ADR-22's rule that only storage reads the surroundings and opens files? Forced now by B-220, placed before connect-google-calendar (B-215) so that its failures are traced from the start; B-224 will add HTTP details (add-agent-logging, proposal).
- **Today.** A refusal prints one `tq: ...` line on stderr and leaves nothing behind (proposal, Why). No module of `src/tq` imports `json`, `secrets`, `random` or `traceback` (search of `src/tq`, 2026-12-14). `Environment` reads `TZ`, `PATH`, `XDG_DATA_HOME` and `HOME` through a named method each (`storage/environment.py`).
- **The user's choices** (the change's design, Interview, 2026-12-14): 1, `TQ_TRACE=1` appends to `$XDG_STATE_HOME/tq/trace.jsonl` and an absolute path in `TQ_TRACE` names the file; 2, an unwritable trace gives one stderr line and changes neither stdout nor the exit status; 3, a crash is traced with its frames and its message (the expert recommended frames without the message); 4, a refusal is traced with its kind and the text the user saw; 5, the command's words become the command, the option names, the task IDs and a count, never free text; 6, `watch` writes start, exit and failed-check lines only.
- **Expert consult** (design, Interview): git's `GIT_TRACE` and trace2 (an environment variable, an absolute path, JSON lines with a run id, a warning for a trace value it does not understand), `GH_DEBUG`, npm's logs folder; the XDG base directory spec puts logs in `XDG_STATE_HOME`; an allowlist rather than redaction; the trace must never fail the command.
- **Drivers**, most important first: private by default (RK-21, RK-57; QS-19 for the calendar); data safety (QS-01, QS-02: the trace must never touch `tq.db`); readable for the reviewer (QS-03); testable without the machine (QS-05); fast start (QS-06, RK-01: `watch --once` round medians 0.7 to 2.2 ms under the 45 ms trigger); diagnosable after the fact (QS-20, assumed, written by this change). Constraints: standard library only (ADR-01), Python 3.13, 200-line modules.
- **Facts about the standard library** (CPython 3.13 behaviour, not measured here): `traceback.extract_tb` and `format_exception` look up source lines through `linecache`, which opens the source files; `traceback.walk_tb` and a frame's `f_code` read nothing. `secrets` imports `random`, `hashlib` and `hmac` at import time; `os.urandom` needs no import beyond `os`. A buffered file object may split one long `write` into several system calls; one `os.write` on a descriptor opened with `O_APPEND` positions and writes in one call. `json.dumps(..., ensure_ascii=False)` keeps a lone surrogate (an argument word that was not valid UTF-8, decoded with `surrogateescape`), which a strict UTF-8 encode then refuses with `UnicodeEncodeError`.
- **Hypothesis, not measured:** importing `json` costs about a millisecond (design, Risks).

## Decision

1. **The switch.** Tracing is on only when the variable is exactly `1` or an absolute path. Unset, empty or `0` leave it off with no message; any other value leaves it off and gives one warning line, as git warns of a trace value it does not understand. The variable's name is tq's own name, so it is a setting (`[names] trace_variable = "TQ_TRACE"`, ADR-22 rules 5 and 6), read through `Environment.variable(name)`. Standard names (`TZ`, `XDG_*`, `HOME`) stay literals in `Environment`.
2. **The place.** With `1`, the file is `<state home>/<data folder name>/<trace_file>`. The state home is `XDG_STATE_HOME` when it is absolute, else `.local/state` in the home folder (`HOME` when set and not empty, else the system's), the same rule as ADR-10's data home. Missing folders are created with mode 0o700. With an absolute path, that file is used and its folder is not created. The trace never goes in the data folder, which holds ADR-47's secret. ADR-10's `/mnt` refusal does not apply, because the trace takes no lock.
3. **The write.** Only `storage/trace_file.py` opens the trace: `os.open(path, O_WRONLY | O_APPEND | O_CREAT, 0o600)`. Each event is one `os.write` of the whole encoded line plus `\n`. The mode of an existing file is left alone. There is no rotation and no lock.
4. **The format.** One JSON object per line, ASCII for any input: `json.dumps(..., ensure_ascii=True, separators=(",", ":"))`. Keys in this order, a key with no value left out: `v`, `ts`, `run`, `tq`, `event`, `data`, `cmd`, `options`, `ids`, `words`, `exit`, `error` (the change's design, D2). `v` is 1. It goes up when a key is removed or changes meaning, not when a key is added. The value of `error.kind` is a class name for diagnosis, not a stable code: renaming a class does not change `v`. A usage error (exit status 2) has `error.kind` `usage` and no message, so an unknown command word stays out.
5. **The privacy rule: an allowlist.** Only `cli/command_summary.py`'s `summarize_command` turns arguments into fields; it counts a word as an option only when it has an option name's shape (`--` and a letter, or `-` and one letter), so a dash-digit value or a dashed title word is counted, never kept. A line never holds a free word, the unknown command's word, an option's value, an environment value (the `TQ_TRACE` value included), a frame's local variables or a source line. It holds the data folder's path, which the storage refusals already print. Error messages are kept: a refusal's message as the user saw it (answer 4), and a crash's `str(error)` (answer 3). That is RK-57, accepted. ADR-47 rule 4's "logs" include this file. A field that a later change adds, such as B-224's HTTP details, is named by a dated line on this record, and never a header, a query string, a token or a body.
6. **Layers** (ADR-04; ADR-22 rule 1):
   - `cli/command_summary.py` holds `summarize_command`: the command line's grammar stays in the cli, since the layers below it name no option (a fitness test).
   - `domain/command_summary.py` holds `CommandSummary`, apart from `trace_line` so that building one on every run loads no `json`. `domain/trace.py` is pure and holds `trace_line`. It reads frames from `error.__traceback__` with `traceback.walk_tb` or `tb_next` and the code object's attributes only, never `extract_tb` or `format_*`, which read source files.
   - `storage` holds `Environment.state_home`, `Environment.variable` and `paths.data_folder` (the data folder's path by storage's own rule, unchecked). `storage/trace_file.py` holds `TraceTarget`, `trace_target`, `append_line`, `new_run_id`, `TraceNotWrittenError` and `TraceSettingError`.
   - `service/tracing.py` holds `Tracer`. It owns the target, the run id, the data folder and the summary, turns `TraceNotWrittenError` and `TraceSettingError` into warning text once, and is silent after that. A line `trace_line` cannot encode (`ValueError`, such as an ID of more than 4300 digits) gets the same not-written text, with the reason "the line could not be encoded".
   - `cli` builds the tracer in `main`, passes it only to `watch`, and prints the returned text as `tq: <warning>` after the command's output. `cli` never sees a storage type.
7. **Off costs nothing.** When the switch is off, neither `json` nor `tq.domain.trace` is loaded: `Tracer` imports the formatter only once a target exists. This follows the toast, which is imported only with `--toast` (ADR-14), and `cli/calendar.py` (ADR-47 rule 9). A start-up import test checks it.
8. **The trace never fails the command.** Any failure to make the folder, open the file, encode the line or write it gives at most one warning per process, after the command's standard output, marked as a warning (`tq: warning: cannot write the trace file …; the command itself is not affected.`, as the TZ warning reads; the user's choice at the change's VERIFY). stdout and the exit status stay as they were; a closed output pipe is traced as the 141 it ends with, not as a crash.
9. **Clock and randomness.** `ts` comes from a clock passed in: `cli.run`'s single reading for the `exit` line of every command but `watch`; watch's clock for its `start`, `check` and `exit` lines, so its lines stay in time order (ADR-22 rule 2). Random bytes are external data, read only in storage: `new_run_id()` is `os.urandom(6).hex()`, and nothing outside `tq.storage` imports `secrets`, `random` or `uuid`.
10. **Configuration.** `config.toml` gains `[names] trace_variable` and `trace_file`, and `[tuning] trace_frames = 30` (ADR-22 rule 5).

Out of reach: rotation or trimming; a debug mode that prints to stderr; a switch that keeps titles; stable error codes; one line per HTTP call (B-224); the usage message, a start line or duration per command, a session label (B-226); any tq command that reads the trace back.

## Options considered

| Question | Option | Why not, or why chosen |
|---|---|---|
| Whether to trace | Keep the current choice: no trace, one stderr line | An agent has nothing to read after the fact (B-220) |
| Switch and place [user: 1] | **`TQ_TRACE=1` to the state home, or an absolute path** | Chosen. The XDG spec puts logs in the state home; git's `GIT_TRACE` has the same shape |
| Switch and place [user: 1] | A path only | Every agent must invent a path; no default place to look |
| Switch and place [user: 1] | `TQ_DEBUG=1` in the data folder | Beside ADR-47's calendar secret, in the folder a bug report might copy whole |
| Switch and place | A stderr debug mode (expert's list) | Mixes with the command's own output; gone after the run (proposal, Non-goals) |
| A value not understood | Silently off (the first draft of the design) | The agent believes tracing is on and finds no file (expert's spec finding F-02) |
| A value not understood | **Off, with one warning** | Chosen. Git warns the same way |
| Format | **JSON lines with an allowlist of fields** | Chosen. One line per event; agents parse it; git trace2 does the same (expert) |
| Format | Redaction of a full record (expert compared) | Has to know every way a title can appear; an allowlist fails closed |
| Encoding | `ensure_ascii=False` (the first draft of the design) | A lone surrogate from a non-UTF-8 word makes the write raise `UnicodeEncodeError`, outside rule 8's OSError path |
| Encoding | **`ensure_ascii=True`** | Chosen. Always ASCII; a JSON reader restores the text |
| Crash detail [user: 3] | **Frames and the message** | Chosen by the user; RK-57 accepted |
| Crash detail [user: 3] | Frames without the message (expert's recommendation) | Safer, since a message can quote a title; the user chose the message |
| Writer | The standard `logging` module | Imports more at start-up, and a `FileHandler` lets any layer that imports `logging` open a file, which ADR-22's fitness test cannot see |
| Writer | The trace written in `cli` | `cli` would open a file and read the environment, against ADR-22 rule 1 and its fitness test |
| Writer | **Domain formats, storage writes, a service `Tracer` holds state** | Chosen. Fits ADR-04 edges; `cli` sees only text |
| Run id | `secrets.token_hex(6)` | Pulls `random`, `hashlib` and `hmac` into every start (RK-01) |
| Run id | **`os.urandom(6).hex()` in storage** | Chosen. `os` is already loaded in storage |
| Variable name | A literal in `Environment`, like `TZ` | `TQ_TRACE` is tq's own name; ADR-22 keeps those in `config.toml`, so docs and tests are checked against one value |
| Variable name | **The setting `trace_variable`, read by `Environment.variable(name)`** | Chosen. The name is a configured value, passed in (ADR-22 rule 6) |
| Loading | Import the trace modules at start-up (the first draft of the design) | About 1 ms (hypothesis) against RK-01's 0.7 to 2.2 ms headroom |
| Loading | **Load the formatter only when a target exists** | Chosen. Zero cost when off; precedent ADR-14, ADR-47 rule 9 |

Sensitivity and trade-off points:
- **S-1.** QS-06 depends on `json` and `tq.domain.trace` staying off the start-up path when tracing is off (rule 7).
- **S-2.** Privacy depends on `cli/command_summary.py`'s `summarize_command`, the one function that turns arguments into fields (rule 5).
- **T-1.** Private by default (RK-57) against diagnosis: messages are kept by the user's answers 3 and 4, and the design leans toward diagnosis. Opt-in and mode 600 limit the exposure.
- **T-2.** Stability against simplicity: `kind` is a class name, which ties the trace to internal names (including the database library's, as a `cause`). Not stable by rule 4; stable codes are deferred.

Non-risks:
- **N-1.** QS-01, QS-02: the trace never opens `tq.db` and is written after the command's transaction, so a trace failure cannot change task data.
- **N-2.** QS-05: the shared `conftest.py` pins `XDG_STATE_HOME` and removes `TQ_TRACE`, as the end-to-end environment does.
- **N-3.** Two processes appending: one `os.write` with `O_APPEND` per line, so lines do not interleave on a local Linux filesystem. Under `/mnt` (drvfs) this is not guaranteed, which is accepted: only an explicit `TQ_TRACE` path can land there.

## Consequences

**Easier:**
- An agent reads one known file, one JSON line per command, with the exact refusal text and the data folder it ran against.
- Watch's busy and toast failures leave a record.
- B-224 extends one allowlist instead of adding a log.

**Harder:**
- Messages in the trace can carry what the user typed (RK-57).
- Exception class names become visible in a file that agents read.
- Three settings more; `watch.py` grew to the 200-line limit, and the trace calls `main` and `watch` share went to a shared cli module, `cli/trace_output.py`.

**Must change now** (add-agent-logging):
- ADR-22, ADR-10 and ADR-47, a dated consequence line each.
- `.claude/rules/storage.md`: the boundary list gains `paths.data_folder`, `trace_file.trace_target` (and its `TraceTarget`), `append_line`, `new_run_id`, `TraceNotWrittenError` and `TraceSettingError`, and the surroundings list gains the state home and random bytes. `.claude/rules/architecture.md`: rule 9's import list gains `secrets`, `random` and `uuid`.
- Fitness tests in `tests/shared/unit/test_architecture_rules.py`:
  - with `TQ_TRACE` unset, after `tq list` and `tq watch --once`, neither `json` nor `tq.domain.trace` is loaded;
  - no module of `tq` outside `tq.storage` imports `secrets`, `random` or `uuid`;
  - no module of `tq` names `extract_tb`, `extract_stack`, `format_tb`, `format_exception`, `print_exc` or `linecache`;
  - the boundary list;
  - `_LAYERS` of the trace's frame cut equals the sub-packages of `src/tq`.
- A unit test: an argument word holding a lone surrogate, in a refusal message, is written as a valid line.
- `docs/architecture/drivers.md`: the attribute "Diagnosable after the fact" and QS-20 (assumed); QS-05's measure also says no test writes to the real state home; QS-19's measure also scans the trace written with `TQ_TRACE=1`.
- RK-01: the start-up note. RK-57: the review trigger adds connect-google-calendar (B-215), whose crashes are traced from its first day.
- README: "Tracing for troubleshooting", the package tree, the `config.toml` copies.

**Deferred:**

| Item | Trigger |
|---|---|
| Rotation or trimming | A trace file is reported as too large, or the user asks |
| A switch that keeps titles | An agent's diagnosis fails for lack of a title |
| Stable error codes | An agent or a script depends on a `kind` that a rename broke |
| HTTP detail lines | sync-google-calendar (B-224), by a dated line on this record |
| The usage message, a start line or duration, a session label | B-226's trigger |

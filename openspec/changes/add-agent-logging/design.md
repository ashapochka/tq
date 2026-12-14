# Design

## Interview

The interview of 2026-12-14. Each question, the answer, and the subject-matter expert's
recommendation:

1. **Switch and location.** `TQ_TRACE=1` appends to `$XDG_STATE_HOME/tq/trace.jsonl`; an absolute
   path in `TQ_TRACE` names the file instead. (Recommended, chosen. Rejected: a path only;
   `TQ_DEBUG=1` in the data folder, beside ADR-47's calendar secret.)
2. **A trace that cannot be written.** One warning line on stderr; stdout and the exit status
   unchanged. (Recommended, chosen.)
3. **Crashes** (an unexpected exception, not a refusal). The frames plus the exception's message.
   (The user's choice; the expert recommended frames without the message, since a message can
   quote a title.) Stderr keeps today's full traceback.
4. **Refusals.** The exact text the user saw, plus the error's kind. (Recommended, chosen; follows
   answer 3.)
5. **The command's words.** The command, the option names, the task IDs and a count of the other
   words; never free text. (Recommended, chosen; the grooming's "no task titles by default".)
6. **`tq watch`.** A line when it starts, one when it ends, one per failed check; none for a
   healthy check. (Recommended, chosen.)

Expert consult of 2026-12-14 (subject-matter-expert): git's `GIT_TRACE` and trace2 (an
environment variable, an absolute path, JSON lines with a run id), gh's `GH_DEBUG`, npm's logs
folder, the XDG spec (logs belong in `XDG_STATE_HOME`); an allowlist rather than redaction; the
trace must never fail the command; keep watch's healthy checks out. The ideas it left out are
the proposal's Non-goals.

## D1. Switch and location

- The variable's name is a setting: `config.toml` `[names] trace_variable = "TQ_TRACE"`; the file
  name `[names] trace_file = "trace.jsonl"`; the folder is the `data_directory` name (`tq`), whose
  comment becomes "the folder inside the XDG data and state homes".
- Value exactly `1`: the file `<state home>/tq/trace.jsonl`. State home: `XDG_STATE_HOME` when it
  is an absolute path, else `.local/state` in the home folder (`HOME` when set and not empty, else
  the system's), like `data_home`. tq creates the missing folders there (mode 0o700).
- Value an absolute path: that file; tq does not create its folder.
- Unset, empty or `0`: no trace and no warning.
- Any other value (`true`, a relative path): no trace and one warning line on stderr, after the
  command's output, exit status unchanged: `tq: warning: TQ_TRACE is 'true', which is not
  understood; set it to 1 or an absolute file path to trace, or to 0 for no trace.` (the value
  through `quoted()`; the exception is `TraceSettingError`, whose text starts at `TQ_TRACE`, D5;
  `print_trace_warning` adds `tq: warning: `, as the TZ warning reads; the user's choice at the
  VERIFY escalation, UX F-02).
- The file is opened for appending, created with mode 0o600 (an existing file's mode is left
  alone); each line is one `write` of the JSON text plus `\n`. The `/mnt` rule of the data folder
  does not apply: an absolute `TQ_TRACE` under `/mnt` is accepted, but appends there may
  interleave.

## D2. The line

One JSON object per line, `json.dumps(..., ensure_ascii=True, separators=(",", ":"))`, so a line
is ASCII for any input, a lone surrogate from a non-UTF-8 argument included. Keys in this order,
an absent key left out:

- `v`: 1 (the format version).
- `ts`: UTC, `YYYY-MM-DDTHH:MM:SS.fffZ`; for the `exit` line of any command but `watch` the time
  the command started (the clock is read once, ADR-22); for watch's lines the time of that step,
  its `exit` line the time it stopped (D4).
- `run`: 12 lowercase hex characters, random per process (`os.urandom(6).hex()` in storage, not
  `secrets`, whose import pulls `random`, `hashlib` and `hmac` into every command's start-up,
  RK-01), the same on every line of one process.
- `tq`: the version from `config.toml`.
- `event`: `exit` (a command ends: every command, watch included), `start` (watch begins its
  loop), `check` (a watch check failed).
- `data`: the data folder the command used (the `tq` folder of the data home), after `event`.
- `cmd`: the first argument when it is a command name (`add`, `list`, `when`, `dup`, `done`,
  `undo`, `rm`, `restore`, `purge`, `watch`) or `-h`, `--help`, `--version`; `id` when it is a
  task ID (`3` or `#3`, the id form); `unknown` for any other word (its text is not kept: it may
  be a title typed without `add`); `""` when there is no argument.
- `options`: the later words that are option names, cut at `=`, in order, repeats kept: `--`
  then a letter, then letters, digits or `-` (`--due`, `--due=fri` gives `--due`), or `-` then
  one letter alone (`-p`). Every other word counts in `words`: a dash-digit word is a value, as
  the parsers read it (`-50`, `-1h`), and a dashed word of more letters may be a title word
  (`-pizza`) (VERIFY: code review F-02, architect F-01, QA D-14). After a `--` word every word
  counts in `words`; the `--` word itself counts in neither.
- `ids`: the task IDs, as numbers: the words written as a task ID that come first after the
  command word (for the id form, from the first argument); `add` and `when` keep none (a title
  or a due time may start with a number).
- `words`: the count of the other words (option values included).
- `exit`: the exit status, on `exit` lines only.
- `error`: on an `exit` line after a refusal or a crash, and on every `check` line: `kind` (the
  exception class's name, for diagnosis and not a stable code; a change of a name does not change
  `v`: ADR-48 rule 4), `message` (`str(error)`: for a refusal the line the user saw without
  `tq: `), `cause` when the error has a `__cause__` (`{"kind", "message"}`, one level),
  `traceback` for a crash only (not a `TqError`): strings `<file>:<line> in <function>`,
  innermost last, at most `trace_frames` frames (`config.toml` `[tuning] trace_frames = 30`), the
  innermost kept; `<file>` is the path from the `tq` package folder (`tq/service/tasks.py`: the
  path from the last `/tq/` that is followed by a layer's folder, `cli`, `domain`, `render`,
  `service` or `storage`, keeping `tq/`; a checkout folder named `tq` is not cut there) for tq's
  files, the file name alone for others. Frames are read
  with `traceback.walk_tb` or `tb_next` and the code object's attributes only, never
  `extract_tb`, `format_*` or `linecache`, which open source files.
- A usage error (argparse, an unknown command, words after `--version`) gives `exit` 2 and
  `"error":{"kind":"usage"}` (its message is B-226); Ctrl-C gives `exit` 130 and no `error`.
  The cli passes no error object for a usage error: `trace_line` writes `"error":{"kind":"usage"}`
  for an `exit` line whose `exit_status` is 2 and whose `error` is `None`.

Example:

```
{"v":1,"ts":"2026-12-14T10:15:30.123Z","run":"3f9a1c0d7b2e","tq":"<version>","event":"exit","data":"/home/u/.local/share/tq","cmd":"done","options":[],"ids":[99],"words":0,"exit":1,"error":{"kind":"UnknownTaskError","message":"There is no task #99."}}
```

Argument summary: `tq add call the dentist --due fri -p 1` gives
`"cmd":"add","options":["--due","-p"],"ids":[],"words":5`.

## D3. A trace that cannot be written

When the folder cannot be made or the file opened or written, tq prints one line on stderr, after
the command's own output, and keeps the command's stdout and exit status:

```
tq: warning: cannot write the trace file '<path>': <reason>; the command itself is not affected.
```

(`TraceNotWrittenError`'s text starts at `cannot`; `print_trace_warning` adds `tq: warning: `.)

`<path>` goes through `quoted()`; `<reason>` is the OS error's text (`os.strerror`) with its
first letter lowered by `append_line`, which gives `TraceNotWrittenError` the lowered text (`no such file or directory`, `permission denied`, `is a directory`). At
most one such line per process: after a failure the process writes no more trace lines (watch
included). Any failure to make, open, encode or write gives the warning: a line `json` cannot
encode (an ID of more than 4300 digits raises `ValueError`) gives the reason `the line could not
be encoded`; a plain file where the trace's folder should be gives `not a directory`
(`os.strerror(errno.ENOTDIR)`, not the `file exists` of `mkdir`). `watch` writes it when
its first trace line fails.

## D4. `tq watch`

- A `start` line after watch's start message, before its first check.
- A `check` line for each check that failed with an error the user is not shown as a refusal: a
  busy database (`DatabaseBusyError`) and a toast that failed (`DesktopNotificationError`, every
  failure, not only the first one shown).
- The `exit` line when it ends (Ctrl-C: exit 0); its `ts` is watch's clock at its end.
- `watch --once`: no `start` line; its `check` lines, then its `exit` line.
- A healthy check writes nothing.

## D5. Layers and signatures

ADR-04 layering; ADR-22 rule 9: only storage reads the environment and opens files.

- **domain** `src/tq/domain/command_summary.py` (new; corrected during apply: a module of its own):
  `@dataclass(frozen=True) class CommandSummary` with `command: str`, `options: tuple[str, ...]`,
  `ids: tuple[int, ...]`, `words: int`.
- **domain** `src/tq/domain/trace.py` (pure):
  - `trace_line(event: str, at: datetime, run: str, data: str, summary: CommandSummary,
    settings: Settings, exit_status: int | None = None, error: BaseException | None = None) ->
    str`; `data` is the data folder's path as text, which `Tracer` gives.
  - No `os` or `pathlib` here: the frame file is cut by string.
  - No option word and no configured name here (the fitness tests
    `test_the_layers_below_the_command_line_name_no_command_and_no_option` and
    `test_the_source_names_no_configured_value`): the package's name, for the `tq` key and the
    frame cut at `/tq/`, is `__name__.partition(".")[0]`.
  `CommandSummary` has a module of its own because the cli builds one on every run: from
  `tq.domain.trace` it would load `json` with tracing off (D7); `tq.domain.trace` does not re-export it (corrected during apply).
- **cli** `src/tq/cli/command_summary.py` (new; the command line's grammar stays in the cli):
  - `summarize_command(argv: Sequence[str], command_names: Collection[str]) -> CommandSummary`
    with the rules of D2; `-h`, `--help` and `--version` as a first word are the command;
    `main` passes `_COMMANDS`.
- **domain** `src/tq/domain/settings.py`: `Settings` gains `trace_variable: str`,
  `trace_file: str`, `trace_frames: int`; `src/tq/storage/configuration.py` reads them.
- **storage** `src/tq/storage/environment.py`: `Environment.state_home() -> Path`;
  `Environment.variable(name: str) -> str` (the value, or `""` when not set).
- **storage** `src/tq/storage/trace_file.py`:
  - `@dataclass(frozen=True) class TraceTarget` with `path: Path`, `make_folder: bool`.
  - `trace_target(environment: Environment, settings: Settings) -> TraceTarget | None`.
  - `append_line(target: TraceTarget, line: str) -> None`.
  - `new_run_id() -> str`.
  - `class TraceNotWrittenError(TqError)` with `__init__(self, path: Path, reason: str)` and the
    text of D3 without `tq: `.
  - `class TraceSettingError(TqError)` with `__init__(self, variable: str, value: str)` and the
    text of D1's unknown-value warning without `tq: `; `trace_target` raises it for a value that
    is neither unset, empty, `0`, `1` nor an absolute path; `Tracer` catches it and returns its
    text once, like the write warning.
- **service** `src/tq/service/tracing.py`: `class Tracer` with
  - `Tracer.for_this_process(summary: CommandSummary, now: datetime, settings: Settings) -> Tracer`
  - `Tracer.for_environment(environment: Environment, summary: CommandSummary, now: datetime,
    settings: Settings) -> Tracer`
  - `CommandSummary` is imported for its type only (`TYPE_CHECKING`), so the lazy load holds.
  - `start(self, at: datetime) -> str | None`
  - `check_failed(self, at: datetime, error: TqError) -> str | None`
  - `finish(self, exit_status: int, error: BaseException | None = None) -> str | None`
  - `stop_at(self, at: datetime) -> None`: the time the `exit` line carries in place of the
    start time; watch calls it with its clock when it stops (Ctrl-C or the end of `--once`), D2.

  Each returns the warning text to print (without `tq: `) the first time a write fails, else
  `None`; a tracer with no target does nothing. `Tracer` takes `data` from storage's
  `paths.data_folder(environment, settings.data_directory)` (new: the unchecked data-folder
  path, nothing created or refused; `paths._checked_directory` uses it too), so the trace names
  the folder by storage's own rule even where storage refuses it (architect F-04). A line that
  cannot be encoded is caught in `Tracer` like a failed write (D3). `Tracer` imports `tq.domain.trace`
  (and through it `json`) only once a target exists, so a run with tracing off loads neither
  (RK-01; precedent: ADR-14's toast).
- **cli** `src/tq/cli/__init__.py`: `main` summarizes its words with `summarize_command`, makes the tracer, runs `_dispatch`, calls `finish` with
  the status and the refusal; on an exception that is not a refusal it calls `finish(1, error)`
  and raises it again; it prints a returned warning as `tq: warning: <warning>` on stderr. It
  flushes standard output at the end of its `try`, so a closed pipe shows there: a
  `BrokenPipeError` is finished as `exit` 141 with no error and raised again for `exits.finish`
  to end silently (code review F-03); `print_trace_warning` ignores an `OSError` from that flush. `_dispatch`
  passes the tracer to watch only; `watch_command` gains `tracer: Tracer | None = None`
  (`src/tq/cli/watch.py`, 177 lines: split a helper module out if it passes 200). A run whose
  configuration file cannot be read writes no trace (no settings yet).
- **cli** `src/tq/cli/trace_output.py` (new shared cli module; `exits.py` keeps no service
  import, architect F-03): `print_trace_warning`, `trace_start`, `trace_failed_check`,
  `trace_stop`, the trace calls `main` and `watch` share (a command module imports only the
  shared cli modules, ADR-25 rule 2, `SHARED_CLI_MODULES` in the fitness test);
  `print_trace_warning` flushes standard output first, so the warning comes after the command's
  output on a pipe too. watch calls `trace_stop` on every way out of its loop (`--once`, Ctrl-C,
  a refusal), and prints a failed toast's line before that check's trace warning.
- **service** `src/tq/service/reminders.py`: `claim_reminders(settings, now, on_busy=None)` calls
  `on_busy(error)` with the `DatabaseBusyError` it swallows, so watch can trace a busy check.

Why the new abstractions have two uses: `Tracer` serves `main` (the `exit` line) and `watch` (the
`start` and `check` lines); `trace_line` serves all three events; `Environment.variable` serves
`trace_target` here and any later setting read from the environment. `Environment.variable(name)`
takes the name as an argument because the name is a setting (`trace_variable`, ADR-22 rule 6).

## D6. Privacy rule (for ADR-48)

The line holds only the fields of D2 (an allowlist): never the free words of a command, the
unknown command's word, an option's value or an environment value. Refusal and crash messages are
kept by the user's answers 3 and 4, so a message may quote what was typed. ADR-47 rule 4 holds for
the trace: storage errors carry no token, code, verifier, client secret, URL or body in a message,
so none reaches the trace; ADR-47 rule 4's "logs" include the trace. The line holds the data
folder's path; `TQ_TRACE`'s value is never written. The file is owner-only (0o600).

## D7. Test strategy and layers

(`.claude/rules/testing.md`)

- **Unit:** `summarize_command`; `trace_line` (keys and order, frames, the cap, the cause);
  `trace_target`; `append_line` (modes, append, each OS failure's reason);
  `Environment.state_home` and `variable`; the new settings; `Tracer` (one warning, then
  silence); a refusal message holding the lone surrogate `"\udcff"` is written as a valid line.
- **Fitness tests** (`tests/shared/unit/test_architecture_rules.py`): with `TQ_TRACE` unset,
  after `tq list` and `tq watch --once`, neither `json` nor `tq.domain.trace` is in
  `sys.modules`; no module of `tq` outside `tq.storage` imports `secrets`, `random` or `uuid`; no
  module of `tq` names `extract_tb`, `extract_stack`, `format_tb`, `format_exception`,
  `print_exc` or `linecache`.
- **Behavior (Gherkin):** `tests/product/features/command_trace.feature` with every scenario of the
  spec, step module `tests/product/features/test_command_trace.py`, new steps in
  `tests/support/steps_trace.py`. A crash is injected by patching a service function to raise.
- **End-to-end:** `tests/product/e2e/test_trace_e2e.py`: the installed `tq` with `TQ_TRACE=1` and
  a throwaway `XDG_STATE_HOME`, writing one success line and one refusal line.
- **Fixtures:** `tests/conftest.py` pins `XDG_STATE_HOME` to `tmp_path / "xdg-state"` and deletes
  `TQ_TRACE` for every test; the e2e environment does the same.
- Lint tools and coverage: ruff with `--no-cache` (a stale cache once reported clean code that
  failed on a fresh checkout), mypy strict (the `Tracer` and `trace_line` types are the contract),
  100% branch coverage of `src/` and `scripts/` (the project floor).
- Package tree: three new modules (`src/tq/domain/trace.py`, `src/tq/storage/trace_file.py`,
  `src/tq/service/tracing.py`); the README's package tree gains their lines.

## Estimate

- Counts: 3 task groups (two software-engineer groups, one Lead group); 4 maker runs (two
  test-engineer, two software-engineer); about 35 files (9 source, 12 test, README, ADR-48, the
  decision index, ADR-22, ADR-10, ADR-47, `.claude/rules/storage.md`,
  `.claude/rules/architecture.md`, `docs/architecture/drivers.md`, a QA scenario file, the risk
  register, the plan and the backlog); 29
  scenarios added in a new capability; 12 new public names (D5); reviewers: code, architecture
  (three new modules), UX (a new stderr line), QA; one decision draft (ADR-48); no risk rated high.
- Size: **large** (more than 20 files). The grooming's medium, $12-20 and 45-75 min counted
  neither the 29 scenarios nor ADR-48.
- Comparables (the three closest large `other` changes): add-code-metrics ($36.02, 78 min),
  add-performance-review ($39.44, 70 min), add-team-adoption-skill ($28.61, 45 min).
- Range before the correction: $29-39, 45-78 min. Correction (estimates record): cost x0.66,
  time x0.50.
- Estimate: **$19-26, 25-40 min** from G1 to G2.

## Risks

- **RK-57** (outlives the change; in the risk register): a trace shared in a bug report carries
  what the user typed into a refused or crashing command, since refusal and crash messages are
  kept (answers 3 and 4). Likelihood low, impact medium. Mitigation accept: the trace is opt-in
  and owner-only, the summary fields are an allowlist, and the README says to read a trace
  before sharing it.
- This change: a test that misses the `XDG_STATE_HOME` pin writes into the real
  `~/.local/state/tq/`. Likelihood low, impact low (no task data; the database is untouched).
  Mitigation reduce: the autouse fixture of `tests/conftest.py` and the e2e environment pin it
  and remove `TQ_TRACE`; the QA brief names `TQ_TRACE=<absolute path>` inside each scenario's
  throwaway folder.
- This change: RK-01 (start-up time). `json` and `tq.domain.trace` load only with tracing on
  (D5), and a fitness test checks it; the run id avoids `secrets` (D2). Likelihood low, impact
  low.
- This change: `watch` and another command append at once. Likelihood low, impact low: each
  line is one `write` on a file opened for appending, so lines do not interleave on a local
  filesystem; under `/mnt` they may (D1).
- This change: `src/tq/cli/watch.py` (177 lines) passes the 200-line limit. Likelihood medium,
  impact low: the maker splits a helper module out (D5).

## ADR candidates

- **ADR-48** (new): the trace's location, format and privacy rule (D1, D2, D6); written
  `proposed` at PROPOSE (`docs/architecture/decisions/48-command-trace.md`), accepted at G2.
- **ADR-22**, **ADR-10** and **ADR-47** (a consequence line each): ADR-22, new reads of the
  environment `TQ_TRACE` and `XDG_STATE_HOME`, and randomness for the run id.
- **QS-20** (assumed) and its attribute in `docs/architecture/drivers.md`.

## PROPOSE findings

One line per finding: source, ID, severity, class, what was done.

Spec review (`docs/reviews/spec-review/2026-12-14-add-agent-logging.md`):

- SR F-01 major: auto-fix, a refusal is exit 1; a usage error (exit 2) keeps only `"kind":"usage"`.
- SR F-02 major: auto-fix, `cmd` named for every form; scenarios for the task ID form and an unknown option.
- SR F-03 major: auto-fix, the failed-notification scenario.
- SR F-04 major: auto-fix, `kind` stated openly as the class name, for diagnosis and not a stable code (ADR-48 rule 4); the cause's library class and text not pinned.
- SR F-05 to F-13 minor: auto-fix by the spec edits (words are arguments; `0` and empty; owner-only and no folder for an absolute path; `run` shared and distinct; the 30-frame cap and `<file>`; when the warning comes; a folder as the path; the keys and UTC `ts`; one term, "state home").
- SR F-14 minor: auto-fix, the three silent-off scenarios and the two import fitness tests are named `--passing` in the tasks.

Subject-matter expert, spec mode:

- EX F-01 major: auto-fix, `ts` defined per event; watch's `exit` line takes its stop time.
- EX F-02 major: auto-fix, one warning for a value not understood.
- EX F-03 major: auto-fix in part (`"kind":"usage"`); the usage message went to backlog B-226.
- EX F-04 major: auto-fix, the `data` field.
- EX F-05 minor: backlog B-226 (a new feature, PROPOSE step 5), and a README line: a killed command leaves no line.
- EX F-06 minor: backlog B-226 (a new feature).

Solution architect, decide (ADR-48 drafted, written `proposed`):

- AR F-01 major: auto-fix, the formatter and `json` load only when tracing is on, with a fitness test.
- AR F-02 major: auto-fix, `ensure_ascii=True` and a lone-surrogate unit test.
- AR F-03 to F-07 minor: auto-fix (frames without `linecache`, with a fitness test; `secrets`, `random` and `uuid` only in storage, with a fitness test; the cause not pinned; QS-19's measure scans the trace; the `Environment.variable` sentence).
- AR F-08 minor: auto-fix, the attribute "Diagnosable after the fact" and QS-20 written `assumed`; its weight among the attributes is an open question at G1.

## Spec layout

One new capability, `command-trace`, all ADDED requirements. No change to `failure-reporting`:
its stderr rule for a refusal still holds, and the trace only adds a file beside it.

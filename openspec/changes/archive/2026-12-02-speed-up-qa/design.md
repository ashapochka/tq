# Design: speed-up-qa

## Interview

Asked at PROPOSE on 2026-12-02, in two rounds.

- Round 1 offered three ways to take the seven real-time scenarios off the passes: a slow set
  on the real clock, a fake clock in the runner, or a test-only clock hook in `tq`. The user
  asked to combine them: "combine fake clock and slow set approaches. Keep using real clock
  to the minimum necessary, in other cases use fake clock".
- Round 2, the user's answers:
  - The real clock stays for QA-153 (overdue marking) and QA-127 (the watch loop's 30-second
    rhythm with real sleeps); QA-128, QA-129, QA-174, QA-175 and QA-191 move to the fake
    clock. The fake clock lives in the runner's own install of `tq`; `tq` does not change.
  - The slow set runs in a change's scripted passes only when the change touches the watch
    loop, reminders, overdue marking or the clock, and whenever asked for by hand.
  - The QA engineer runs only the scenarios it writes; `qa-end` and the fixes pass run every
    scenario outside the slow set, plus the slow set by the rule above.
  - The two runner extras merged from B-101 (toast title and text visible to a scenario, a
    digits pattern in expected output) are built in this change.

- At G1 the user approved ("apply") with one addition: the architect proposes quality
  attribute scenario(s) for the team's turnaround (its finding F-01), because "later on we
  will introduce KPI for the project development and some of them should be grounded on
  QAS" (the KPIs are B-117). The slow set is triggered by source files only, not by spec
  capabilities (the Lead's recommendation, approved).

## Context

The QA runner (`scripts/qa_run.py`, `scripts/qa_lib/`) installs the working tree with `uv
tool install` into a throwaway folder and runs each scenario's commands in a sandbox
(ADR-12). `tq` reads the wall clock in two places, both `datetime.now(UTC)`:
`src/tq/cli/__init__.py` (every command's "now") and `src/tq/cli/watch.py` (the loop's
clock, with `time.sleep` between checks). Lock waits use `time.monotonic` and SQLite's busy
timeout.

## Decisions

### D1 The fake clock: a shim in the runner's install (ADR-28)

- `scripts/qa_lib/clock_shim.py` is a standalone module (standard library only, no import
  from `qa_lib`): it is copied as `qa_clock_shim.py` into the installed tool's
  `site-packages`, with `qa_clock_shim.pth` beside it holding the one line
  `import os, qa_clock_shim; qa_clock_shim.apply(os.environ)`. Python runs that line at the
  start of every `tq` process of that install, before `tq` is imported.
- `shifted_datetime(base: type[datetime], offset_seconds: int) -> type[datetime]` builds a
  subclass of `base` whose `now(tz=None)` returns `base.now(tz)` plus `offset_seconds`; every
  other method is the base's. It touches no global state, so tests call it in-process.
- `apply(environ)` reads `QA_CLOCK_OFFSET_SECONDS`: absent, empty or `0`, it does nothing;
  a whole number above 0, it sets `datetime.datetime = shifted_datetime(datetime.datetime,
  n)`; anything else raises `ValueError` (the runner writes only whole numbers).
- `install_tq` installs the shim after `uv tool install`. It finds the one folder
  `root/tools/tq/lib/python*/site-packages`; none or more than one is a `SandboxError`:
  `<root>: expected one site-packages folder in the installed tool, found <n>`.
- `@advance N` (N a whole number above 0; anything else is today's `unknown directive or
  bad value`) moves the scenario's clock N seconds ahead for every later command of the
  scenario; several add up. The setup of `@db` runs at offset 0.
- `build_env` gets `clock_offset: int = 0` and sets `QA_CLOCK_OFFSET_SECONDS` to
  `str(clock_offset)` when it is above 0. `QA_` joins the refused `@env` prefixes, so only
  `@advance` sets the clock: `a scenario may not set QA_CLOCK_OFFSET_SECONDS` (today's
  wording).
- With `--tq`, nothing is installed, so no shim: the given executable sees the variable and
  honours it only if it reads it.
- No canary run: the faked scenarios fail when the shim does not load, since each expects a
  reminder or overdue mark only the moved clock can produce (ADR-28, Options).
- Fitness tests (ADR-28), in `tests/unit/qa/test_fake_clock.py`:
  1. `clock_reads` in `tests/unit/test_architecture_rules.py` is widened: `now`, `utcnow` and
     `today` on any object; `time`, `time_ns`, `localtime`, `gmtime`, `ctime` and `strftime`
     on the name `time`; SQL string literals holding `'now'`, `CURRENT_TIMESTAMP`,
     `CURRENT_DATE` or `CURRENT_TIME`. It reports each read by its name. Every read in
     `src/tq` must be `now`; a sample source with `time.time()`, `date.today()` and an SQL
     `'now'` is flagged three times. `strftime` on a datetime value (`moment.strftime(...)`)
     is not a read and is not flagged.
  2. Every `src/tq` module with a wall-clock read maps to a slow area in `qa/areas.json`.
  3. The real installed `tq` (made by `install_tq`) runs `tq add x --due +1m`, `@advance 62`,
     `tq list`, and the list shows `(overdue)`.

### D2 The slow set and the pack

- `qa/areas.json` gains `"slow": ["real-clock"]` (optional in the file; must be a list:
  `<path>: 'slow' must be a list`). `Areas.slow: list[str]`, default empty. The real file
  maps `real-clock` from `src/tq/cli/__init__.py`, `src/tq/cli/watch.py`,
  `src/tq/service/reminders.py`, `src/tq/storage/reminders.py`,
  `src/tq/storage/rescheduling.py`, `src/tq/domain/task.py` and `src/tq/render/table.py`
  (overdue marking) and `src/tq/config.toml` (the watch interval); no capability maps to it,
  so a spec-only change never runs the slow set.
- `slow_set_problems(scenarios, areas) -> list[str]`: a slow scenario that uses `@advance`
  gives `<ID>: @advance in a slow scenario (line <n>); the slow set runs on the real clock`
  (the first such command's line); a scenario outside the slow set with `@lock` above 10
  seconds gives `<ID>: @lock <N> outside the slow set (line <n>); use @advance, or a lock of
  10 seconds or less` (each such command; `<N>` as written, e.g. `62`). Every run mode of
  `qa_run.py` (not `--explore`, `--list` or `--check-defects`) prints each problem as
  `qa_run: <problem>` on standard error and exits 2 before installing anything.
- A scenario is slow when one of its tags is a slow area. `select` picks a slow scenario only
  when one of its slow areas is wanted (its other tags do not select it); every other rule is
  unchanged, including the run-everything fallback.
- When `select` leaves slow scenarios out, it adds the reason
  `slow set left out: QA-127, QA-153 (no change selects real-clock)` (the IDs in file order,
  the slow areas joined by `, `).
- `select_pack(paths, scenarios, areas)`: every scenario that is not slow, plus the slow ones
  `select` picks. Reasons: `every scenario outside the slow set`, then either the left-out
  line above or `slow set run: QA-127, QA-153 (a change selects real-clock)` (the wanted slow
  areas), or, after the fallback, `select`'s reason `<path> is not in areas.json: running
  everything`. With no slow scenario at all, only the first reason.
- `slow_set(scenarios, areas) -> list[str]`: the IDs of the slow scenarios, in file order.
- `qa_run.py` modes (in the mutually exclusive group):
  - `--pack [REV]` (`nargs="?"`, `const="HEAD"`, help `run every scenario but the slow set,
    and the slow set if the files changed since REV select it`). Prints
    `selected <n> of <m> scenarios for the pack since <REV>:` and each reason indented by two
    spaces, then runs them.
  - `--slow` (help `run only the slow set: the scenarios that wait on the real clock`). Prints
    `selected <n> of <m> scenarios: the slow set (<slow areas joined by ", ">)`.
  - `--since` keeps its lines and gains the left-out line. `--all` and `--ids` are unchanged
    and run slow scenarios like any other.
  - The module docstring's usage lists both modes.

### D3 Who runs the pack

- `flow.py qa-end <dir> [--since REV]` and `flow.py fixes <snapshot> <out> [--since REV]`
  run `qa_run.py --pack <REV>` (default `HEAD`) where they ran `--all`; the step keeps its
  name, `qa scripted pass`, and goes on after a failure as today. The usage docstring lists
  the option. The Lead passes the change's base.
- `/qa` (step 2): the QA engineer runs only the scenarios it adds or changes, by ID, never the
  pack. Step 3 names `qa-end <folder> --since <base>` and the pack.
- `qa-engineer.md`: step 7 becomes "Run every scenario you added or changed by ID, once more
  after your last edit; do not run the pack: the Lead's `qa-end` runs it". The rule "Use
  relative or far-future times, since the clock cannot be controlled" becomes: use `@advance`
  to let time pass; wait on the real clock only in the slow set, and only when the point of
  the scenario is the real clock.
- `change-lifecycle` VERIFY: the fixes task runs the pack, with `--since <base>`.
- Profile, Scripts: the runner's `--pack [REV]` and `--slow`; the flow tasks' `--since REV`.

### D4 Every file and capability mapped (B-111)

- `test_every_tracked_file_is_covered_by_areas_json` also checks untracked files that git does
  not ignore (`git ls-files --cached --others --exclude-standard`).
- `test_every_spec_capability_has_an_entry_in_areas_json` also checks each capability folder
  of a change in progress (`openspec/changes/<name>/specs/<capability>/`, not `archive`).
- The selection code does not change for this: the gates now fail before a QA pass when a new
  module or capability is not mapped.

### D5 Toast lines

- The runner's fake `powershell.exe` reads its standard input (base64 XML, as `tq` sends it),
  decodes it, and appends to `<root>/bin/toasts.txt` the text of every `text` element in
  order, each split on new lines (the title, then the text lines). Then it succeeds, or with
  `fail` writes its line to standard error and exits 1, as today.
- Input that is not base64 XML (two older tests' fake `tq` sends plain text) records nothing
  rather than crashing the fake (found at BUILD; the fake tolerates only `ValueError` and
  `ET.ParseError`).
- `take_toasts(folder: Path) -> list[str]` in `qa_lib.fake_powershell`: the lines recorded in
  `folder / "toasts.txt"`, which it deletes; `[]` when the file does not exist.
- Transcript: after a command, `~ text` is an expected toast line, and a lone `~` an empty
  one (like `!`). `Command.expected_toast: list[str]`. A scenario with a `~` line and no
  `@fake-powershell` is refused: `<source>:<line>: a '~' line needs @fake-powershell` (the
  line of the first `~`).
- The runner compares, after standard output and standard error, `take_toasts(root / "bin")`
  with `expected_toast` for every command run alone, by the same matching: a mismatch is
  `<where>: toast: <mismatch>`. A command with no `~` lines expects no notification.
- Explore shows them after the standard-error lines as `~ <line>`.

### D6 Digits in expected output

- `expand_digits(text: str) -> str` in `qa_lib.expand`: replaces each `<DIGITS:n>` with `1`
  and n−1 zeros (today's rule and error for n < 1); `expand_command` uses it.
- `matching` expands `<DIGITS:n>` in an expected line before the other placeholders; the
  digits match literally.

### D7 The scenarios (Lead)

- QA-128, QA-129, QA-174, QA-175: `@advance 62` replaces `@lock 62` and its `tq when` line.
  QA-191: `@advance 62` and `@advance 124`. QA-128's `@lock 4` busy wait stays.
- QA-174 and QA-175 pin the notification with `~` lines: the title and the due lines as the
  task-reminders spec words them.
- QA-127 and QA-153 gain the tag `real-clock`; the introductions of `90-watch.md` and
  `55-listing.md` say which scenarios wait and why.
- QA-171 to QA-173 expect `#<DIGITS:4400>`.
- `qa/README.md`: `@advance`, the slow set, `--pack` and `--slow`, `~` lines, `<DIGITS:n>` in
  expected lines.

### D8 The pass records its time (the architect's F-01, for QS-11)

- `summarize(results: list[Result], seconds: float) -> tuple[str, int]` in `qa_lib.runner`:
  the last line becomes `<n> scenarios: <p> passed, <k> known, <f> failed, <x> fixed? in <s>
  s`, `<s>` the seconds rounded to a whole number (`round`), e.g. `in 142 s`. It stays pure:
  `qa_run.py` measures `time.monotonic()` around `run_scenarios` (the install not included)
  and passes the difference.
- `qa/README.md`'s run-log format: the scripted-pass line copies the time, so `qa/LOG.md`
  holds every pass's wall time for QS-11 and B-117.

### D8a The review round's fixes (VERIFY)

- `<DIGITS:n>` in an expected line (standard output, standard error or `~`) is checked when
  the file is read, like a command's: a bad one is refused as `<source>:<line>: digits
  <DIGITS:0> needs at least one digit`, not while the pass runs.
- A `@parallel` group's notifications are taken and dropped after the group, so they are not
  charged to the next command; a `~` line after a command run with `@parallel` is refused:
  `<source>:<line>: a '~' line cannot follow a command run with @parallel`. (Explore after a
  timed-out command is left as it is: no practical test for it, and explore judges nothing.)
- `qa_run.py`'s `main` catches `SelectionError` with the others: a malformed `areas.json`
  prints `qa_run: <path>: 'slow' must be a list` (or the section's message) and exits 2, in
  every run mode, with no traceback. The second review round widened this: an `areas.json`
  that is not JSON gives `qa_run: <path>: not valid JSON: <error>`, and a revision git does
  not know (`--since` or `--pack`) gives `qa_run: git <args>: <git's message>`, both exit 2
  with no traceback; the scenarios are chosen before the install, so a bad revision fails
  at once. The diff call ends with `--` (`git diff --name-only <rev> --`), so git reads
  `<rev>` only as a revision: an unknown one gives the one line `fatal: bad revision
  '<rev>'`, and a file name given as the revision is refused instead of diffed as a path.
  The slow-set helpers live in `qa_lib.slow_set` and are imported from there (no
  re-export).
- `select` and `select_pack` read plainly: the slow rule and the tag rule on separate lines;
  `wanted, _ = found` instead of `found[0]`.
- A gate test runs `slow_set_problems` on the real `qa/scenarios/` and `qa/areas.json`.

### D9 The team-turnaround quality scenarios (the user at G1)

The architect's QS-09 (a change reaches G2 within its estimated minutes), QS-10 (a change
costs no more than its estimate) and QS-11 (a change's QA passes stay short) go into
`docs/architecture/drivers.md`, with a new last-ranked attribute, "Team turnaround"; each
scenario's `origin` says "proposed until its G2" (the format has no status field). Whether
to add the attribute itself is asked at G2. ADR-28 cites QS-11.

## Package tree

```
scripts/
  qa_run.py            modes --pack [REV] and --slow
  flow.py              qa-end and fixes: --since REV, the pack (Lead: a guard script)
  qa_lib/
    clock_shim.py      new: the fake clock, copied into the runner's install
    files.py           install_tq installs the shim
    model.py           Command.clock_offset, Command.expected_toast, Pending.clock_offset
    directives.py      @advance
    transcript.py      ~ lines
    sandbox.py         build_env(..., clock_offset), QA_ refused in @env
    selection.py       Areas.slow, the slow rule, select_pack
    slow_set.py        new: slow_set, slow_set_problems, split_slow (split from selection.py
                       at VERIFY to keep it under 200 lines with readable code)
    runner.py          summarize's time (corrected during apply: running commands moved out)
    command_run.py     new: runs a scenario's commands, the offset per command, the toast
                       comparison (split from runner.py at BUILD to keep it under 200 lines)
    explore.py         the offset per command, ~ lines shown
    fake_powershell.py the record of notifications, take_toasts
    expand.py          expand_digits
    matching.py        <DIGITS:n> in expected lines
```

All of it is tooling outside `tq`'s layers. No new abstraction: `clock_shim` is one module
with one function, and it has one job that only a separate file can do (run inside another
process).

## Signatures

- `qa_lib.clock_shim.apply(environ: Mapping[str, str]) -> None`;
  `qa_lib.clock_shim.shifted_datetime(base: type[datetime], offset_seconds: int) ->
  type[datetime]`; `qa_lib.clock_shim.OFFSET_VARIABLE = "QA_CLOCK_OFFSET_SECONDS"`
- `qa_lib.files.install_clock_shim(site_packages: Path) -> None`;
  `qa_lib.files.install_tq(repo: Path, root: Path) -> Path` (today's)
- `qa_lib.model.Command.clock_offset: int = 0`; `Command.expected_toast: list[str]`;
  `qa_lib.model.Pending.clock_offset: int = 0`
- `qa_lib.sandbox.build_env(root: Path, data: Path, settings: dict[str, str],
  clock_offset: int = 0) -> dict[str, str]`
- `qa_lib.selection.Areas.slow: list[str]` (a field with default `[]`, after `widen`);
  `qa_lib.selection.select_pack(paths: list[str], scenarios: list[Scenario],
  areas: Areas) -> Selection`; `qa_lib.slow_set.slow_set(scenarios: list[Scenario],
  areas: Areas) -> list[str]`; `qa_lib.slow_set.slow_set_problems(scenarios:
  list[Scenario], areas: Areas) -> list[str]`
- `tests/unit/test_architecture_rules.py`: `clock_reads(source: str) -> list[str]`
  (today's signature, widened as D1 says)
- `qa_lib.fake_powershell.take_toasts(folder: Path) -> list[str]`
- `qa_lib.expand.expand_digits(text: str) -> str`
- `flow.qa_end_steps(folder: str, since: str = "HEAD") -> tuple[Step, ...]`;
  `flow.fixes_steps(snapshot: str, out: str, since: str = "HEAD") -> tuple[Step, ...]`

## Test strategy

- Unit (`tests/unit/qa/`, `tests/unit/`): every runner rule above, with the fake `tq` of
  `tests/unit/qa/test_qa_run_cli.py` and the helpers of `tests/support/qa_fakes.py`; `apply`
  `shifted_datetime` in-process; `apply` in a subprocess (it swaps a global); the fitness
  tests of D1, the third one on the real installed `tq`; the workflow tasks with the fake
  runner of `tests/unit/test_flow.py`.
- Behavior and end-to-end: none; `tq` does not change.
- Lint and types: ruff (with `--no-cache`) and mypy strict cover `scripts/` as before;
  coverage stays at 100% branches of `src/` and `scripts/`. `clock_shim.py` is covered by
  the in-process tests (the copy in the install runs in a subprocess, which the gate's
  subprocess coverage also counts).

## Estimate

Drivers: 3 build groups (one test-engineer run for groups 1 and 2, one software-engineer
run, the Lead's flow change, the Lead's docs and scenarios); about 30 files (12 runner
modules, 8 test files, 6 QA files, 4 team files, the ADR and index, backlog and plan); 9
scenarios changed; 6 new public functions; reviewers: code, prompt audit (agent, command,
skill, profile), QA; architecture review if the candidates script triggers; one decision
draft. Comparable: improve-qa-runner (large, 3 groups, 27 files, $23.08, 195 min, over by a
109-minute QA run), close-qa-runner-gaps (large, 5 groups, 54 files, $22.29, 239 min),
fix-red-ids-and-qa-commands (medium, 4 groups, $14.40, 35 min).

Size: large. Estimate: $20-38, 70-140 min from G1 to G2.

## Risks

- This change: the shim stops matching how `tq` reads the time (a new clock read added
  later), and the faked scenarios pass while proving nothing. Likelihood low, impact medium.
  Mitigation: the fitness test of D1 and the real-`tq` proof test. Outlives the change: it
  goes to the register as RK-22 if ADR-28 is accepted.
- This change: a slow-set scenario regresses in a change that does not select it, unseen
  until a later change or `--all`. Likelihood low, impact low: the in-process tests cover
  the same rules with an injected clock. Mitigation: the source files that read the clock
  select it; `--slow` by hand.
- This change: the prompt audit finds the QA engineer's new instructions ambiguous on haiku.
  Likelihood medium, impact low; the audit runs before G2.

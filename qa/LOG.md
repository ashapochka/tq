# Run log

One entry per QA run, oldest first. Heading shape:
`## R-01 2026-11-26 | trigger: <what changed> | commit: <short sha or working-tree>`.

## R-01 2026-11-26 | trigger: add-qa-engineer | commit: working-tree
- scope: all areas (first run; the QA tooling itself was just built on top of edcd3fe)
- scripted pass before exploring: 12 seed scenarios, 12 passed, 0 known, 0 failed, 0 fixed?
- explored (qa/scratch, `--explore`): titles, due forms and edges (leap days, year end,
  24:00, 9999, DST gap in Europe/Berlin, odd and unknown TZ), every priority spelling,
  ID forms and sizes, state combinations across the three views, usage errors, v1/v2/new/
  corrupt databases, read-only data directory, LANG=C, TERM=dumb
- defects: D-01 (crash, IDs beyond 64 bits), D-02 (crash, read-only data directory),
  D-03 (crash, corrupt database file), D-04 (wrong, 9999-12-31 "not a real date"),
  D-05 (wrong, due value starting with a dash reported as missing), D-06 (rough,
  abbreviated options accepted)
- not reproduced in this run: more than ~32000 IDs in one command (not tried: the runner
  has no way to build such a command short of a 200 KB hand-written line); closed output
  pipe (`tq list | head -0`; the runner runs without a shell and cannot close stdout)
- added: QA-013 to QA-023 (10-sessions.md), QA-024 to QA-035 (20-errors.md), QA-036 to
  QA-045 (30-storage.md); 33 scenarios
- final `--all`: 45 scenarios, 38 passed, 7 known (QA-031, QA-033, QA-034, QA-035, QA-043,
  QA-044, QA-045), 0 failed, 0 fixed?; concurrency scenarios QA-012 and QA-039 to QA-042
  passed on three further runs each

## R-02 2026-11-26 | trigger: add-qa-engineer runner extensions | commit: working-tree
- scope: follow-up to R-01 by the main session, not an exploration run
- verified by hand in a sandbox: D-04, D-05, D-06 reproduce as logged; two suspicions the stand-in
  could not test also reproduce (more than ~32000 IDs; a closed output pipe)
- runner extended so those could be written down: `<RANGE:a-b>`, `@stdout-closed`, `[exit any]`
- defects: D-07 (crash, a very long list of IDs), D-08 (rough, closed output pipe)
- added: QA-046, QA-047 (40-limits.md)
- the real qa-engineer agent's hooks were probed once: the runner was allowed, `tq --help` and a
  write outside qa/ were blocked, a write inside qa/ was allowed
- final `--all`: 47 scenarios, 38 passed, 9 known (QA-031, QA-033 to QA-035, QA-043 to QA-047), 0 failed, 0 fixed?

## R-03 2026-11-26 | trigger: fix-database-errors (not yet committed) | commit: working-tree
- scope: storage, errors, done, rm, restore, args (the touched areas); scripted pass before exploring: 47 scenarios, 38 passed, 3 known (QA-033 to QA-035), 0 failed, 6 fixed?
- verified on the installed command (status left `open` in DEFECTS.md until the change is archived): D-01 (QA-031), D-02 (QA-043, QA-044), D-03 (QA-045), D-07 (QA-046), D-08 (QA-047). Their `@known` tags are removed and the scenarios tightened to the specs' wording (one `tq:` line naming the folder or file, the 1000-ID limit message, exit status 141 for a closed pipe). Not verified: D-09, because the runner cannot hold a write lock past the 5-second timeout (B-20); it is logged with the closest scenario, QA-052.
- explored (qa/scratch): every command in a read-only data directory and where the data folder cannot be created; corrupt file across done/rm/list and in parallel; IDs of 20, 44 and about 4400 digits, unicode digits, `#`, `+1`, `0x1`, `1_0`, leading zeros, duplicates; 1000, 1001 and 40000 IDs for done, rm and restore; a closed output pipe for list, add, done, rm, restore, when, `--help`, and an error command; LANG=C with non-ASCII titles; check order (limit versus corrupt file versus read-only)
- defects: D-09 (crash, lock past the timeout; deferred B-18, not reproduced by QA), D-10 (wrong, an ID of several thousand digits gets `invalid _task_id value: '<the digits>'` and exit 2)
- observations: (1) the 1000-ID limit is checked after the database is opened, so with a corrupt or read-only database `tq done` with 1001 IDs reports the database error, not the limit; (2) 1000 unknown IDs give one error line of about 20 000 characters, listing "There is no task #N." for each; (3) ADR-16 wording is brittle to match: scenarios match the start of each message only
- added: QA-048 (closed pipe still applies done, rm, restore), QA-049 (closed pipe does not hide an error), QA-050 (exactly 1000 IDs pass the limit), QA-051 (known D-10), QA-052 (16 commands at once, closest to D-09); extended QA-043, QA-044, QA-045, QA-046
- note for the main session: a unit test over `qa/` may require every `open` defect's scenario to carry `@known`; D-01, D-02, D-03, D-07, D-08 are `open` but their scenarios no longer do, and D-09's scenario cannot
- final `--all`: 52 scenarios, 48 passed, 4 known (QA-033, QA-034, QA-035, QA-051), 0 failed, 0 fixed?; QA-052 passed on five further runs

## R-04 2026-11-26 | trigger: add-team-profile (agent definitions and docs/team/profile.md; no product change) | commit: working-tree
- scope: smoke test of the rewritten qa-engineer from the profile alone; scripted pass before exploring: `--since HEAD`, 3 scenarios, 3 passed, 0 known, 0 failed
- full pack at the start: 52 scenarios, 48 passed, 4 known (QA-033, QA-034, QA-035, QA-051), 0 failed, 0 fixed?
- charter: explore storage failures (after fix-database-errors) with combined conditions to discover wrong or doubled messages. Explored (qa/scratch/r04-storage.md): read-only with a new, a v1 and a corrupt database; corrupt database in parallel for add, list, rm, restore; corrupt database with 1001 IDs, with `0` and with a non-ID; closed output pipe with an error; unknown ID with a closed pipe
- results: no defect. Every case gave one `tq: ` line and exit 1 (or the usual usage error, exit 2, for a non-ID). The corrupt-file message wins over the read-only message; the 1000-ID limit still comes after the database check (observation 1 of R-03, unchanged)
- defects: none new; D-04, D-05, D-06, D-10 still open and known
- added: QA-053 (old database in a read-only folder), QA-054 (corrupt database in a read-only folder)
- not tried: a write lock past the timeout (runner cannot hold one, B-20); `@env`-only variations of the data location (XDG_* variables cannot be set in a scenario)
- final `--all`: 54 scenarios, 50 passed, 4 known (QA-033, QA-034, QA-035, QA-051), 0 failed, 0 fixed?

## R-05 2026-11-27 | trigger: gate-script-coverage (tooling only; scripts/qa_lib/sandbox.py edited for type-checking) | commit: working-tree
- scope: the runner's way of running a scenario command (standard input, closed standard output, environment, parallel groups); the product is untouched. Scripted pass before exploring: `--since HEAD`, 3 scenarios, 3 passed, 0 known, 0 failed, 0 fixed?
- charter: explore the QA runner's command execution with the `@stdin`, `@stdout-closed`, `@env` and `@parallel` directives to discover changes of behavior after the `run_command` edit. The diff of sandbox.py was read (it is runner code, not the product): the options are spelled out in both branches instead of a shared dictionary; nothing else changed. Explored (qa/scratch/r05-*.md): a prompted title with plain, multi-line, empty, whitespace and Unicode input; closed output with a prompt, with a title, with errors and usage errors; `TZ`, `LANG`, `TERM` and odd `TZ` values through `@env`; stdin and closed output inside `@parallel` groups; 8 parallel adds
- results: no regression, no defect. Input reaches the command as before (the `Title:` prompt reads it; no input is an empty line); a closed output gives exit 141 and does not hide an error message; an environment variable reaches the command; `@stdin` and `@stdout-closed` apply to the first command of their line only, also inside a `@parallel` group, as the README says
- observations: (1) `@env` is a scenario-wide setting, not a per-command one: every command of the scenario gets the variable, even those before the line, and for the same name the last line wins. The README line reads "an environment variable" and does not say so; a "Travel" session (add in one zone, view in another) therefore cannot be written. (2) `--explore` with `## ` headings that carry no `QA-nn` ID prints nothing (exit status not observed). (3) `tq add` with no title and a closed output stops at the `Title:` prompt, exit 141, and adds nothing, while `tq add some title` with a closed output adds the task; the failure-reporting spec promises "change applied" only for done, rm and restore. (4) A command that would run past the runner's timeout cannot be made with any `tq` command, so the timeout path was not exercised
- added: QA-055 (stdin goes to the next command only), QA-056 (closed output applies to the next command only), in 50-runner.md
- final `--all`: 56 scenarios, 52 passed, 4 known (QA-033, QA-034, QA-035, QA-051), 0 failed, 0 fixed?

## R-06 2026-11-27 | trigger: add-builder-agents (agent definitions, guard hook mode, lifecycle and roster docs; no product change) | commit: working-tree
- scope: confirmation only. `git status` shows no change under `src/`, `tests/e2e/`, the QA runner or its library; the scripted pass mapped every changed file to "no area (smoke only)": `--since HEAD`, 3 scenarios, 3 passed, 0 known, 0 failed, 0 fixed?
- explored: nothing; no product area is plausibly affected
- defects: none new; D-04, D-05, D-06, D-10 still open and known
- added: none
- final `--all`: 56 scenarios, 52 passed, 4 known (QA-033, QA-034, QA-035, QA-051), 0 failed, 0 fixed?

## R-07 2026-11-27 | trigger: add-repository-map (STRUCTURE.md, a unit test, pointer lines in README.md, CLAUDE.md and the profile; no product change) | commit: working-tree
- scope: confirmation only. `git status` shows no change under `src/`, `tests/e2e/`, the QA runner or its library; the one README change is a pointer sentence to `STRUCTURE.md` in the contributor section (`git diff README.md`), which carries no command, option or message. The scripted pass selected the whole pack only because README.md changed: `--since HEAD`, 56 scenarios, 52 passed, 4 known, 0 failed, 0 fixed?
- explored: nothing; no product area is plausibly affected
- defects: none new; D-04, D-05, D-06, D-10 still open and known
- added: none
- final `--all`: 56 scenarios, 52 passed, 4 known (QA-033, QA-034, QA-035, QA-051), 0 failed, 0 fixed?

## R-08 2026-11-27 | trigger: add-work-records (work-record skill, agent costs scripts, agent definitions, lifecycle and roster docs; no product change) | commit: working-tree
- scope: confirmation only. `git status` and `git diff --stat HEAD -- src README.md pyproject.toml uv.lock qa` show no change to the product, its docs, its dependencies or the QA runner; the changes are under `.claude/`, `scripts/` (agent costs and `team_lib`), `docs/team/`, `tests/unit/`, `BACKLOG.md`, `STRUCTURE.md` and `openspec/`. The scripted pass selected the whole pack only because STRUCTURE.md is not in areas.json: `--since HEAD`, 56 scenarios, 52 passed, 4 known, 0 failed, 0 fixed?
- explored: nothing; no product area is plausibly affected. The diffs of the qa-engineer definition and the `/qa` command were read: they add the `work-record` skill and the backlog line to the spawn prompt, nothing about how the runner or `tq` is used
- defects: none new; D-04, D-05, D-06, D-10 still open and known
- observation: `STRUCTURE.md` is not in `areas.json`, so every run that touches it runs the whole pack instead of the smoke scenarios; adding `"STRUCTURE.md": []` to `paths` would avoid that (left unchanged here, for the Lead to decide)
- added: none
- final `--all`: 56 scenarios, 52 passed, 4 known (QA-033, QA-034, QA-035, QA-051), 0 failed, 0 fixed?

## R-09 2026-11-27 | trigger: split-cli-service-store (refactor: cli handlers, service package and storage changes object moved into new modules; no behavior change intended) | commit: working-tree
- scope: every command, since handlers, service and store changes all moved. Scripted pass before exploring: `--since HEAD`, whole pack (the deleted `src/tq/service.py` is not in areas.json, so it ran everything), 56 scenarios, 52 passed, 4 known (QA-033, QA-034, QA-035, QA-051), 0 failed, 0 fixed?
- charter: explore the six command handlers and their failure paths with help, closed output, corrupt data, mixed IDs, repeated and parallel commands to discover a behavior that changed in the move. Explored (qa/scratch/r09-*.md): `--help` and `-h` for every command and with other arguments; `add` with and without prompt, `--due` swallowing title words, `--` forms; `when` with swallowed words; done, rm and restore with repeats, mixed states, unknown IDs in every position, `--`, the `#` form, 1000 and 1001 IDs; closed output for list, when, add, done, rm, restore, errors; corrupt database for every command; check order of title, priority and due errors; LANG=C with non-ASCII titles; six commands at once on the same two IDs
- results: no regression, no defect. Output, messages, order and exit statuses match the README, the specs and the earlier runs (R-03 to R-05); changes are applied when the output pipe is closed
- observations: (1) `tq when tomorrow 9am call dentist` ends with "If the rest is your title, put the title first, or write -- after the due time", but `when` takes no title; the due-preview spec asks for "the same messages as add --due", so this is allowed, and B-21 (hints into `cli`) is the natural place to give `when` its own wording. (2) With a corrupt database, `tq add --due blah` reports the due error (the database is never opened), while `tq add x` reports the database error; the specs do not say which comes first. (3) The scripted pass runs the whole pack because the deleted `src/tq/service.py` is no longer matched; harmless, only for this run. (4) A write lock past the timeout and a newer-version database cannot be made by the runner, as before
- added: QA-057 to QA-061 (60-handlers.md): help for every command, a corrupt database for rm, restore, done, list --done, add and when, repeated and mixed done/rm/restore, unknown IDs in any position, the swallowed-title hint in `when` and `add`
- defects: none new; D-04, D-05, D-06, D-10 still open and known
- final `--all`: 61 scenarios, 57 passed, 4 known (QA-033, QA-034, QA-035, QA-051), 0 failed, 0 fixed?

## R-10 2026-11-27 | trigger: speed-up-change-turnaround (team scripts: gate command, lane fingerprint, review diff, guard changes, agent costs; agents, skills, docs; no product change) | commit: working-tree
- scope: confirmation only. `git status --short src tests/e2e qa scripts/qa_run.py scripts/qa_lib README.md` prints nothing: no change to the product, its docs or the QA runner. Scripted pass: `--since HEAD`, 3 scenarios, 3 passed, 0 known, 0 failed, 0 fixed? (every changed file maps to "no area (smoke only)")
- explored: nothing; the changed tools are team tooling that the QA runner cannot reach (QA is black-box on `tq` and may not read scripts or tests), so no product area is plausibly affected
- defects: none new; D-04, D-05, D-06, D-10 still open and known
- added: none
- final `--all`: 61 scenarios, 57 passed, 4 known (QA-033, QA-034, QA-035, QA-051), 0 failed, 0 fixed?

## R-11 2026-11-27 | trigger: add-architecture-method-skills (five method skills, architect and lifecycle docs, risk register, estimates record, drivers; no product change) | commit: working-tree
- scope: confirmation only. `git status --short src tests/e2e qa scripts/qa_run.py scripts/qa_lib README.md` and `git diff --stat HEAD -- src README.md pyproject.toml uv.lock qa scripts` print nothing: no change to the product, its docs, its dependencies or the QA runner. Scripted pass: `--since HEAD`, 3 scenarios, 3 passed, 0 known, 0 failed, 0 fixed? (every changed file maps to "no area (smoke only)")
- explored: nothing; no product area is plausibly affected (backlog item served: B-29)
- defects: none new; D-04, D-05, D-06, D-10 still open and known
- added: none
- final `--all`: 61 scenarios, 57 passed, 4 known (QA-033, QA-034, QA-035, QA-051), 0 failed, 0 fixed?

## R-12 2026-11-27 | trigger: settle-add-and-due-behavior (add, when, due forms, titles, command line, TZ warning, closed pipe; not yet committed) | commit: working-tree
- scope: add, when, due, args, errors, list, done, rm, restore. Scripted pass before exploring: `--since HEAD`, 61 scenarios, 58 passed, 0 known, 3 failed (QA-003, QA-028, QA-061), 0 fixed?. The three failures are scenarios that the change's specs made out of date, not product defects: program-help (the help lists `--version`; bare `tq` prints the help on standard error, exit 2) and due-preview (`when` no longer gets add's `--` title advice). Their expectations were updated to the specs.
- verified on the installed command: D-04 (QA-033; also `add`, Kiritimati and Pago_Pago zones, `+99999999999999999999d`, QA-066), D-05 (QA-034; also `when -5`, `when -- -1h`, `--due -`), D-06 (QA-035, QA-068; `list --bi`, `add --du`), D-10 (QA-051; also 28 digits, 44 zeros). Status set to `verified`.
- charter: explore the new due and title rules and the command line with spaced am/pm, dash words, odd zones and closed pipes to discover wrong or doubled messages. Explored (qa/scratch/r10a-e.md): `5 pm`, `5:30 pm`, `5 PM`, `13 pm`, `0 am`, `5 pm tomorrow`; dash words in titles, after `--due`, after `--`, `-p`, `-h`; empty and whitespace due values; control characters from the command line and the prompt; repeated `--due` and `-p`; year-9999 limit in four zones; DST gaps in Berlin, New York and Lord Howe (a 30-minute gap); TZ unknown, empty, an offset rule, a `../` path; every command with an unknown TZ; closed output with `add`, with the title prompt and with errors; a corrupt database with each kind of `add` mistake; `today` forms; IDs with leading zeros
- results: no new defect. Every message and exit status matched the delta specs. The Lord Howe gap moves 02:15 to 02:45 (same distance after the change), consistent with the spec's wording.
- observations: (1) `tq add -p=high x` is accepted and gives priority high (the `=` is dropped); `-p=high` is not documented either way. (2) `13 pm` and `0 am` say "is not a real date and time", not the accepted-forms list; fine but terse. (3) `--version` with other words (`tq --version x`, `tq --version --help`) prints the version and exits 0; the specs are silent. (4) `TZ=` (empty) and `TZ=:Europe/Berlin` give no warning; not covered by the spec. (5) `@env` is scenario-wide (R-05), so the DST and TZ scenarios are one zone each. (6) QA-028 holds blank stderr lines as `! ` with a trailing space, which an editor that trims whitespace would break.
- added: QA-062 to QA-075 (70-settle.md): `--version`, spaced am/pm, repeated `--due` and `-p`, DST gap (Berlin, March 2099), year-9999 limit through `add`, dash titles, abbreviated options, control characters, unknown TZ warning, offset-rule TZ, checks before a corrupt database, closed pipe on `add` and at the title prompt, leading-zero IDs, `today` with a passed time. Updated QA-003, QA-028, QA-061 to the new specs.
- not tried: a clock set to 10:00 (the scenarios for `today` after 09:00 cannot be written, the clock is real); a real terminal at the title prompt; the date-only `today` after 09:00 rules apart from `today 00:00`
- final `--all`: 75 scenarios, 75 passed, 0 known, 0 failed, 0 fixed?

## R-13 2026-11-27 | trigger: route-external-reads-through-storage (configuration file, storage classes for the environment and zone database; not yet committed) | commit: working-tree
- scope: args, errors, storage, add, when, list, done, rm, restore. Scripted pass before exploring: `--since HEAD`, whole pack (PLAN.md not in areas.json), 75 scenarios, 73 passed, 0 known, 2 failed (QA-021, QA-026), 0 fixed?
- the two failures: `tq add i -p3` and `tq add -pp call dentist` are now usage errors (exit 2, "unrecognized arguments", with the `--` title hint); before this change `-p3` was accepted (priority low), `-pp` gave "Unknown priority 'p'" and `-p=high` was accepted. The README says a priority is written with a space and `-pp` is not supported, so the new behavior fits the README, but the proposal names no change to option parsing. Scenarios updated to the README (QA-021 uses `-p 3`, QA-026 expects the usage error); reported to the Lead as an unannounced behavior change, not logged as a defect.
- explored (qa/scratch/r13-a.md, r13-b.md): `--version` (alone, with extra words, with `-h`, with an unknown TZ), abbreviated `--versio`, `-V`; unknown TZ with every command kind (list, when, add, help, bare `tq`, unknown command, `add -h`); TZ empty, `:Europe/Berlin`, `../../etc/passwd`, `Europe/../Berlin`, `UTC`, `EST5EDT`; default due time 09:00 (`when`/`add` with a date only, in UTC); the ID limit at 1000 and 1001 for done, rm, restore
- results: no defect. The warning text, one line, exit status and goes-on-in-UTC match the specs and README; the 1000-ID limit message is unchanged; the date-only default is 09:00; `--version` prints the file's version (`<version>` filled by the runner matched).
- observations: (1) `tq --version extra` and `tq --version -h` print the version (as in R-12); (2) 1000 unknown IDs still give one 20 000-character error line (R-03); (3) QA-021 and QA-026 had silently encoded the old attached-option behavior
- not reached: a missing, unreadable, unparsable or incomplete `config.toml` (the failure-reporting delta scenarios): the installed file is outside qa/ and the runner gives no way to alter it; `XDG_DATA_HOME` and home-folder variants (the runner does not allow `@env XDG_*`), so "nothing created at the data location" and the `/mnt/` refusal were not rechecked; a non-default busy timeout, default due time or ID limit (values cannot be changed black-box); the busy wait itself (runner cannot hold a lock, B-20); the program name in messages when run under another name (the runner runs `tq` only)
- added: QA-076 to QA-079 (70-settle.md); updated QA-021, QA-026
- defects: none new; all earlier defects verified or closed
- final `--all`: 79 scenarios, 79 passed, 0 known, 0 failed, 0 fixed?

## R-14 2026-11-27 | trigger: use-sqlite-error-codes (storage recognizes failures by SQLite's result code instead of message text; no behavior change intended; not yet committed) | commit: working-tree
- scope: storage, errors, add, done, rm, restore, list, when, upgrade (the read-only, first-open, validation-order and closed-pipe paths). Scripted pass before exploring: `--since HEAD`, whole pack (PLAN.md is not in areas.json), 79 scenarios, 79 passed, 0 known, 0 failed, 0 fixed?
- charter: explore the storage failures that a runner can produce (read-only data folder, a new, v1, v2 or corrupt database, closed output pipe, first open under contention) with combined conditions to discover a changed or doubled message. Explored (qa/scratch/r14-a.md, r14-b.md): a new database in a read-only folder with every command and the bad-input cases; a v2 database in a read-only folder with add and done mistakes and IDs of 0, 1000 and 1001; a corrupt database with 1000 IDs and a closed pipe; a corrupt database with add and a closed pipe; the three views and rm, restore, done on a new database; a v1 database with a closed pipe; sixteen commands at once on a new database and sixteen reads of a v1 database; a read-only v2 database and a read-only new database with a closed pipe
- results: no defect. Every failure gave one `tq: ` line and exit 1, or the usual usage error (exit 2) for a non-ID; mistakes in `add` were reported before the write error; a closed pipe did not hide an error; the parallel first opens all exited 0 and kept every task. The read-only message for a new database (no file yet) is the same as for an existing one
- defects: none new; `--check-defects`: 0 open, 0 blocking
- observations: (1) PLAN.md is not in areas.json, so the scripted pass ran the whole pack (same as R-08 for STRUCTURE.md); a line `"PLAN.md": []` in `paths` would avoid that; (2) `@stdout-closed` applies to the next command only (R-05), so QA-082 closes the pipe for its first command only
- added: QA-080 (a new database in a read-only folder gives the write error for every command), QA-081 (add mistakes are reported before the write error in a read-only folder), QA-082 (a closed pipe does not hide the write error); in 30-storage.md
- not tried: branches that the runner cannot produce from outside: a read-only file in a writable folder, an unreadable file, a directory where the file should be, an empty file, left-over WAL files, a database from a newer version, a write lock past the timeout (B-20), a full database and an I/O error. These are covered by the unit tests only, not by this run
- final `--all`: 82 scenarios, 82 passed, 0 known, 0 failed, 0 fixed?

## R-15 2026-11-27 | trigger: fix-lead-commands (review-diff path filter, gate and fingerprint fixes, move and shell guards, harvest, plan test, defect format in qa/README.md; no product change) | commit: working-tree
- scope: confirmation with a smoke session. `git status` shows no change under `src/`, `tests/e2e/`, the QA runner or its library; the one QA change is the defect format in `qa/README.md` (`fixing` field and the outstanding-defect rule). Scripted pass: `--since HEAD`, whole pack (PLAN.md is not in areas.json), 82 scenarios, 82 passed, 0 known, 0 failed, 0 fixed?
- charter: smoke-test the core commands (add, list, done, rm, restore, when, `--version`, option errors) on a new database, to discover any output that the tooling change could have moved. Explored (qa/scratch/r15-smoke.md): 18 commands in one session (titles with `--` and a negative number, a repeated `done`, `done` of an unknown ID, bin and done views, `--don`, `when` with a weekday after the time has passed, `when 13 pm`)
- results: no defect. Every line matched README.md and the earlier scenarios (QA-067 covers the dash titles, QA-079 the ID limit); exit statuses as the README gives them. `--check-defects`: 0 open, 0 blocking
- defects: none new; D-04, D-05, D-06, D-10 verified; D-09 fixed, deferred B-20
- observations: (1) `--explore` prints nothing, silently, for a heading without a `[tags]` group (a `## QA-nnn title` heading, as the format in qa/README.md shows, was not enough; the tagged heading works). This is already in B-20; reproduced here; (2) defect log: `commits:` is missing on D-01, D-02, D-03, D-07, D-08 and D-09, although `fix-database-errors` is archived (5686b16) and the fix is 8fe0610181c4abf4ddc9dc073171f978099c99ed; qa/README.md requires `commits:` once the change is archived, for fixed and verified defects; (3) B-36's text asks for `deferred` on every open or fixed defect, while qa/README.md asks for it only on a fixed defect whose change is archived; the Lead should align the backlog text with the format, which is the rule the test checks; (4) hypothesis from the format text, not observed (no new defect logged): a defect logged by QA with neither `deferred` nor `fixing` would make `tests/unit/test_qa_files.py` fail until the Lead triages it, so the Lead should triage before the gates run
- added: none (no new behavior; the smoke output is covered by QA-062 to QA-079)
- final `--all`: 82 scenarios, 82 passed, 0 known, 0 failed, 0 fixed?

## R-16 2026-11-28 | trigger: improve-review-tooling (spec-review candidate script, records and checks, prompt-auditor agent and skill, lifecycle and roster docs; no product change) | commit: working-tree
- scope: confirmation with a smoke session. `git status --short src tests/e2e qa scripts/qa_run.py scripts/qa_lib README.md CLAUDE.md` and `git diff --stat HEAD -- src README.md pyproject.toml uv.lock qa scripts/qa_run.py scripts/qa_lib` print nothing: no change to the product, its docs, its dependencies or the QA runner. Scripted pass: `--since HEAD`, whole pack (openspec/spec-review-accepted.md and PLAN.md are not in areas.json), 82 scenarios, 82 passed, 0 known, 0 failed, 0 fixed?
- charter: smoke-test the core commands (add, list, done, rm, restore, when, `--version`, option errors) on a new database, to discover any output the tooling change could have moved. Explored (qa/scratch/r16-smoke.md, r16-long.md): 14 commands in one session (`--` with a dash title, `+2h` due, repeated done, rm and the bin view, restore, the done view, `when fri 5pm` on a Saturday, `--version`, `--don`, an unknown ID); a title of about 2 000 characters, added and listed
- results: no defect. Every line matched README.md and the earlier scenarios. `when fri 5pm` on Saturday 28 Nov reads Fri 4 Dec, the next such day, as the README says. The long title was stored and listed whole, with no error; the docs set no title length limit
- observations: (1) `--explore` prints nothing for a heading that has a `[tags]` group but no `QA-nnn` ID (`## Smoke ... [add, list]` printed nothing; the same body under `## QA-900 Smoke ... [add, list]` ran). This corrects R-15 observation (1), which says the tagged heading works: the ID is what matters. (2) `--explore` with an absolute path to the scratch file was refused by the hook; a path relative to the repository root works. (3) `openspec/spec-review-accepted.md` is not in areas.json, so this run ran the whole pack, as R-08, R-13 and R-14 did for STRUCTURE.md and PLAN.md; adding `"PLAN.md": []` and `"openspec/spec-review-accepted.md": []` to `paths` would avoid that. (4) D-01, D-02, D-03, D-07, D-08 and D-09 still have no `commits:` line, although fix-database-errors is archived; qa/README.md requires it (R-15 observation 2, unchanged). `--check-defects` does not see it
- defects: none new; D-04, D-05, D-06, D-10 verified; D-09 fixed, deferred B-20; `--check-defects`: 0 open, 0 blocking
- added: none (no new behavior; the smoke output is covered by the existing scenarios)
- not tried: a title of about 10 000 characters (the probe was about 2 000, because the scratch file had to be written in one step; the docs set no limit, so there is no expectation to check); anything in the tooling itself, which QA may not read or run
- final `--all`: 82 scenarios, 82 passed, 0 known, 0 failed, 0 fixed?


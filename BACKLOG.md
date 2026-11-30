# Backlog

Everything deferred lives here, so nothing exists only in a conversation. This is
work to do later, not rules (those are in `CLAUDE.md` and `.claude/rules/`) and
not work in progress (that is an OpenSpec change). `PLAN.md` is the one-page index of these
items: which change each one goes to, in what order, and which are parked.

- Every open item has a **trigger**: the moment it should be picked up, never
  "someday". An item whose trigger never fires is dropped, with one line saying why.
- Every open item has an **estimate** (L-39): `- estimate: <size>, $<low>-<high>,
  <low>-<high> min`, size `small`, `medium` or `large`, the cost in USD and the time from
  G1 to G2, optionally followed by `; <note>`; how to make one is in
  `.claude/skills/effort-estimation/SKILL.md`. A closed item keeps it.
- Kinds: `spec`, `code`, `tooling`, `decision`, `feature`, `data`.
- IDs are never reused. Closing an item moves its block to Done with
  `closed: change <archived-change-name>` or `closed: dropped: <reason>`, and
  `commits: <hash>[, <hash>]` with the full 40-character hashes of the commits that did
  the work (L-30): a change's commits, or the commit of work done directly. Work done
  outside a change is committed first; the item moves to Done, with that hash, in a
  second commit. A dropped item needs one too, unless its reason says `no work in this repository`. Items closed before the rule are listed as exempt in
  `tests/unit/test_backlog.py`.
- Code comments that defer work are written `TODO(B-nn)` and name an open item.
- `tests/unit/test_backlog.py` checks this format.

## Open

### B-01 The due-expression capability: split task-capture, settle the wording, move the time-zone scenario, decide the autumn overlap
- kind: spec
- trigger: the change split-due-expressions (wave 3 of the grooming plan of 2026-11-30), or before adding or changing any due-time form, whichever comes first
- estimate: large, $28-50, 30-80 min; raised at the grooming after R-06 for the storage split (F-04 of 2026-11-30)
- origin: spec-review 2026-11-24 (cohesion)
- why: 14 of its 22 requirements are due-expression grammar, shared with `tq when`; a grammar change edits the 320-line add spec; the whole-spec review of 2026-11-27 (F-05) found it again at 340 lines and also proposed moving "Durable and atomic storage" next to failure-reporting; the user chose to keep it in the backlog rather than split during the B-21 + B-19 + B-31 change; merged from B-02 (Settle store and due-input wording across the specs): the store is called storage, task database and data location; the typed due text is called due value and due expression; merged from B-55 (Move the time-zone-change scenario to task-list): task-capture's "Due time keeps its meaning when the time zone changes" checks `tq list` output, which task-list owns; the date format ("adding the year only when it is not the current year") is also stated three times (confirmation, list, `when`); move the scenario under task-list and consider one shared statement of the format; merged from B-58 (Say which instant a repeated local time means (the autumn daylight-saving overlap)): settle-add-and-due-behavior specifies the spring gap (a skipped time moves forward) but not the autumn overlap: `2027-10-31 02:30` in Europe/Berlin happens twice, and no scenario says whether the first or the second instant is stored; decide, then add a requirement and a scenario; the whole-spec review of 2026-11-28 (`docs/reviews/spec-review/2026-11-28-all.md`, accepted by the user and deferred here): F-01 found the split again at 489 lines (29 requirements, about 17 of them grammar), with the list of what moves and what stays in task-capture; F-07 found the due-time display format stated three times again, and task-capture's "Display times in local time" overlapping task-list's "Show due times in local time"; F-09: "An offset of zero is read like any other time that is not in the future" but its scenario expects "must be in the future" while past dates get "is in the past", so make the two agree or say the zero offset has its own message; F-12: "Future absolute due time", "Slash separated year-first date", "T separator between date and time" and "One-digit hour" set no local date and turn false after 5 March 2027, so give each a GIVEN date; F-13: "accepted forms" against "accepted due formats", and "storage" against "the task database"; the whole-spec review of 2026-11-30 (`docs/reviews/spec-review/2026-11-30-all.md`, deferred here at the grooming after R-06): F-02 found the undated 2027 scenarios again; F-04 found task-capture at 527 lines (31 requirements) doing three jobs and proposed, besides the due-expression capability, moving "Tasks are kept in the data location" and "Stored tasks survive interrupts and crashes" into a storage capability that every command shares, leaving task-capture the `add` command line and its confirmation; F-06: task-capture's Purpose names neither the data location nor the shared grammar, moot once the spec is split
- added: 2026-11-24

### B-40 One place to describe the repository's structure: merge the profile's paths with `STRUCTURE.md`
- kind: decision
- trigger: parked at the grooming of 2026-11-29 (L-49); comes back when a change has to edit both `docs/team/profile.md`'s Paths and `STRUCTURE.md` for the same path
- estimate: medium, $12-22, 25-50 min
- origin: user request during add-work-records, 2026-11-27
- why: `docs/team/profile.md` (Paths, Scripts) and `STRUCTURE.md` both describe where things live, so every new file is described twice and they can drift (add-work-records had to add the work records and the cost script to both); the user likes the `STRUCTURE.md` format and wants one source; keep ADR-17's split: the reusable team core names no project facts and reads them through the profile, so the merged source must still give the agents named keys (source, tests, specs, user-visible text, guard and gate scripts, scripts by role) that `tests/unit/test_team_profile.py` and the maker guard can check; options include the profile pointing into `STRUCTURE.md` by named anchors, `STRUCTURE.md` carrying the named keys itself and the profile keeping only product, gates and safety, or one generated from the other; decide with `/architect decide` (it changes ADR-17's adapter), then fold the test of each into one
- added: 2026-11-27

### B-45 Separate the team core's tools and formats from this project's team records
- kind: decision
- trigger: parked: the first copy of the team core to another project, or packaging it as a plugin, whichever comes first
- estimate: medium, $10-18, 20-45 min
- origin: `/architect decide` for speed-up-change-turnaround (F-02), 2026-11-27
- why: ADR-17 puts per-project records in the core (the cost ledger, the work records, `.retro`, the retro log) and says the core is copied unchanged, so a copy would bring this project's runs and retros along; the retro log already names the product, and the project-term check covers only agents, skills and (from ADR-20) the lessons record; decide which `docs/team` files are copied and which start empty, in a record that names the ADR-17 sentence it changes
- added: 2026-11-27

### B-61 Polish the command-line wording that settle-add-and-due-behavior moved or touched
- kind: spec
- trigger: the change polish-cli-wording (wave 3 of the grooming plan of 2026-11-30), after B-93 in the same change
- estimate: medium, $15-28, 30-60 min; raised at the grooming after R-06 (F-09 of 2026-11-30, the data-folder wording)
- origin: UX review and QA run R-12 of settle-add-and-due-behavior, 2026-11-27
- why: ADR-16 rule 5 keeps wording changes out of a move, so these wait for a spec change: (1) with several IDs, `done`'s restore hint glues the sentence's full stop to the command (`tq restore 1.` is not a task ID) and gives one restore per task, though `restore` takes several; one hint `Restore them first with: tq restore 1 2` reads better; (2) `add`'s "give a time" example is an option fragment (`--due today 17:00`) while `when`'s is a whole command, and it shows for `--due 2026-11-24` too; (3) `tq --versoin` or `tq -V` gets "unknown command", calling an option a command; (4) QA saw `tq --version x` and `tq --version --help` print the version, and `13 pm` or `0 am` get "is not a real date and time" without the accepted forms (QA also saw `-p=high` accepted, which the fixes pass of the same change now refuses); (5) the UX rerun: `-phigh` and `-p=high` are now refused with the title hint only, so add a second line such as `tq add: for a priority, write -p high (with a space).`, built in `render`, with a scenario; (6) the architecture rerun: reading `add`'s arguments is split between `cli/parsers.py` and `cli/capture.py` (`_parse_add_arguments`, `_short_option_lookalike`); move both to `parsers.py` as `read_add_arguments`, next to `read_when_words`, with no behavior change, and cover `add x --priority -hot`, which the tests skip; (7) the UX review of close-qa-runner-gaps (F-01): when the data location reaches `/mnt` through a symbolic link, the refusal names only the path the user gave (`The data directory /home/u/.local/share/tq is under /mnt`), which looks false; name both, as `The data directory {directory} leads to {resolved}, which is under /mnt, ...`, when they differ; (8) QA R-17 (close-qa-runner-gaps): Ctrl-C (INT) while a command waits ends with exit 130 and one blank line on standard error, no message, and no spec says what an interrupt prints; decide each, then specify it; added at reopen-and-purge (QA run R-23, 2026-11-29): the same glued form now also comes from `undo`'s bin refusal and from `purge`'s not-in-bin refusal (`... remove it first with: tq rm 3. Task #1 is not in the bin; ...`), so one fix covers all three; and `tq add call mom -p` with no value gets argparse's `expected one argument` with no title hint; and, by the user's choice at the G2 of reopen-and-purge: whether the prompts (`add`'s `Title:`, `purge`'s list and question) go to standard error, so that `tq purge 1 > out.txt` at a terminal still shows the question; added at the grooming after R-06 from the whole-spec review of 2026-11-30 (`docs/reviews/spec-review/2026-11-30-all.md`): F-09, what Ctrl-D (end of input) and Ctrl-C do at `add`'s `Title:` prompt (the message, the exit status, and that nothing is stored), as purge's question already specifies; and, seen in passing, `tq: Cannot open the data folder <folder>: ...` says "data folder" where the specs and the other messages say "data location"
- added: 2026-11-27

### B-63 Five minor points from the fixes-pass code review of settle-add-and-due-behavior
- kind: code
- trigger: the change polish-cli-wording (wave 3 of the grooming plan of 2026-11-30)
- estimate: medium, $8-15, 15-35 min
- origin: code review rerun of settle-add-and-due-behavior, 2026-11-27 (second-round findings, sent to G2 as they were)
- why: (1) the "is in the past or now" sentence is built in two places with two date forms: `_at` writes `0001-01-01 00:30`, `require_future` writes `DISPLAY_FORMAT`, which shows year 999 as `999-01-01`; one `_past_error(moment)` helper for both, a `0999-01-01 09:00` case, and the design's "as typed" corrected; (2) `_short_option_lookalike` skips the word after `-p`, but no test can tell the skip from its removal (mutation `is_value_of_priority = False` survives): pin `add call -p -hot` or remove the skip; (3) the fitness checker's bare-`--` pattern misses a quoted `'--'` or `(--)`: use `(?<![\w-])--(?![\w-])` with those samples; (4) `run_probe` in the start-up fitness test discards the child's stderr when it crashes: assert the return code with stderr first; (5) `tests/unit/test_qa_files.py` writes the archive match twice (`_is_archived`, `_status_problems`): use one
- added: 2026-11-27

### B-69 Spec gaps from the whole-spec review of 2026-11-28: view tie order, duplicated rules, error messages
- kind: spec
- trigger: the change close-spec-gaps (wave 3 of the grooming plan of 2026-11-30), or the next change that edits the task-list, task-capture or task-priority spec, whichever comes first (it fired at reopen-and-purge, which edited task-capture; the grooming of 2026-11-29 kept it in close-spec-gaps by the user's wave order)
- estimate: medium, $10-20, 20-45 min; raised at the grooming after R-06 (F-05, F-08, F-12, F-13 of 2026-11-30)
- origin: spec-review 2026-11-28 (`docs/reviews/spec-review/2026-11-28-all.md`), accepted by the user and deferred
- why: F-02 (major, coverage gap): task-list's done and bin views order "most recently completed first and then highest ID first" (and the same for removal), but the tie-break is never exercised, though every `tq done 1 2` or `tq rm 1 2` hits it; add one scenario per view; F-08: when the priority shows in the confirmation is defined in both task-capture ("followed by `  [<priority>]` when the priority is not medium") and task-priority; keep it in task-priority; F-10: the empty prompt answer is defined under both "Prompt for a missing title" and "Reject an empty title"; keep it under the second; F-11: "Impossible calendar value", "Priority number out of range" and "Priority option without a value" check only the exit status, though their requirements say the error lists the accepted forms or values; add the message to each, and say which error `-p` without a value gives; added at the grooming after R-06 from the whole-spec review of 2026-11-30 (`docs/reviews/spec-review/2026-11-30-all.md`; its F-03 and F-07 repeat F-11 and F-02 above): F-05, task-removal's Purpose says purge erases only after a confirmation, but `--yes` erases without one; F-08, purge says nothing about abbreviated options and watch has no scenario for one (both are refused today: `tq purge --ye 1` and `tq watch --onc` exit 2), so add scenarios such as `tq purge --ye 1` refused with the bin unchanged; F-12, `done`'s requirement lacks "Text that is not a task ID, and no ID at all, are usage errors", and its scenarios and rm's and restore's "No ID given" allow any non-zero status where undo and rm pin 2; F-13, failure-reporting names the key `project.version` and an undefined "configuration file of the installed `tq`": name the observable and define the file once in user terms; and F-02's task-list scenario "Titles line up" adds a 2027 due time with no local date set
- added: 2026-11-28

### B-73 Decide level 2 of ADR-23: an engine that also starts agents headlessly
- kind: decision
- trigger: parked at the grooming after R-06 (L-49; its R-06 condition fired: 7.7 to 21 scripted Lead calls per task group, VERIFY included); comes back at retro R-07 if the Lead's share of the cost is still above 65%
- estimate: medium, $8-16, 20-45 min; a spike and a decision, like choose-workflow-engine
- origin: choose-workflow-engine (ADR-23, deferred), 2026-11-28
- why: starting makers with `claude -p --agent <maker> --output-format json` and chaining a phase would save about 4 to 6 more Lead calls per change (the stack evaluator's estimate, about $0.25 to $0.6), but harvest counts a headless session as a Lead session (`scripts/team_lib/transcripts.py`), permission prompts become denials, and that frontmatter hooks fire under `--agent` rests on one source; spike first on a throwaway branch and data directory (`--max-budget-usd 1`, a trivial task that also tries one write outside its lane): does the hook deny it, do `effort` and `skills` apply, is `total_cost_usd` present, where does the transcript land; then record how the Lead's red confirmation (ADR-19), the time boxes (L-40) and the risk of a maker running outside the Lead's view carry over
- added: 2026-11-28

### B-84 Allow `git ls-files` and `pytest --collect-only` in the maker guard
- kind: tooling
- trigger: parked at the grooming after R-06 (L-49; its trigger fired at about one denied call per test-engineer run, but the denied forms were chained reads, heredoc appends and `ruff` without the in-lane options, not this item's two commands); comes back when a change's test-engineer runs average more than two denied calls each
- estimate: small, $2-5, 10-20 min; a guard script change (Lead lane) and its tests
- origin: review-test-suite (TE-F04, question Q2; the user: not now), 2026-11-28
- why: the hook denied 26 Bash calls in six test-engineer runs; B-74 first gives the agent working replacements, and widening a security guard is worth it only if denials stay
- added: 2026-11-28

### B-86 Command-level spec gaps: `tq --help`, an unknown command, and `tq when` with no words
- kind: spec
- trigger: the change polish-cli-wording (wave 3 of the grooming plan of 2026-11-30)
- estimate: small, $5-10, 15-30 min; raised at the grooming after R-06 (F-01 of 2026-11-30, per-command `--help`)
- origin: the whole-spec review of 2026-11-28 (second run, `docs/reviews/spec-review/2026-11-28-all-2.md`, F-01, F-02)
- why: these commands have no specified behavior:; added at the grooming after R-06 from the whole-spec review of 2026-11-30 (`docs/reviews/spec-review/2026-11-30-all.md`): F-01 (major), task-reminders says `--help` shows the help and exits with status 0 "as it does for every command", while task-list and task-capture say `list` and `add` refuse any other option; state the per-command `--help` once in program-help, with a scenario such as `tq list --help`, and let the other specs refer to it; its F-10 and F-11 repeat F-01 and F-02 above
  - F-01: program-help never states the stream or exit status of `tq --help`, and no spec covers a mistyped command such as `tq lsit`;
  - F-02: due-preview does not say what `tq when` with no words does; add, for example, a usage error with exit status 2, as the code does today, which QA can confirm.
- added: 2026-11-28

### B-90 The code reviewer reads far more than the diff it reviews
- kind: tooling
- trigger: parked at the grooming after R-06 (L-49; R-06 measured $0.79 to $1.02 per code-review run, $0.86 on average, under the $1.02 that raised it); comes back when a change's code reviews average above $1.20 a run
- estimate: small, $3-6, 15-30 min; the reviewer's brief and agent file (what to read, when to widen), measured against its runs
- origin: fix-red-ids-and-qa-commands, G2 (the user), 2026-11-29
- why: the user: "it looks like code reviewer still reaches for far more content that it actually needs to review (still inefficient localization instructions or diffs?)"; in this change its two runs used 1,167,721 tokens ($2.05, $1.02 per run), against 441,679 for the prompt auditor's two runs, and each listed several widenings (whole files, other tests) beyond the diff; find whether the brief, the diff (full files instead of hunks) or the agent file's reading rules cause it
- added: 2026-11-29

### B-93 Split `render.py` and `cli/parsers.py` by job before the next wording change
- kind: code
- trigger: the change polish-cli-wording (wave 3 of the grooming plan of 2026-11-30), first in it, before B-61's wording changes
- estimate: small, $4-8, 10-25 min; a move of functions into one or two new presentation modules, with the README tree and the layer tests
- origin: architecture review of reopen-and-purge (F-01, RK-12), 2026-11-29
- why: `render.py` is at 198 of 200 lines and `cli/parsers.py` at 195, so the next text or parser lands wherever there is room (RK-12); ADR-25 lets a single command's texts live in its `cli` module, but shared texts stay in `render`, which has no room for polish-cli-wording's changes; split `render.py` by job (for example the task table and its cells apart from the one-line messages) and `parsers.py` likewise, changing no text (ADR-16 rule 5)
- added: 2026-11-29

### B-94 The workflow `red` task takes parametrized test ids and reports a collection error as red
- kind: tooling
- trigger: parked at the grooming after R-06 (L-49); comes back with the next change whose red run needs a parametrized test id with spaces or meets a module that fails at import
- estimate: small, $4-8, 10-25 min; `scripts/flow_red.py` and its tests (a guard and gate script: the Lead's lane)
- origin: add-task-notifications, BUILD, 2026-11-29 (a process finding at G2)
- why: in add-task-notifications the Lead checked failures by hand four times: a node id such as `test_x[= -1-watch_interval_seconds]` is split by the shell into several arguments, and a test module that fails at collection (a new module not written yet, the usual red for a new module) aborts the whole red run, so every other id reads "no test ran"; read the ids from a file or quote them, and count a collection error with the expected import failure as red for each id of that module
- added: 2026-11-29

### B-95 Reschedule a task with `tq <id> --due <value>`, and duplicate one with `tq dup <id> --due <value>`
- kind: feature
- trigger: the change reschedule-and-duplicate (wave 3 of the grooming plan of 2026-11-30), after polish-cli-wording, which splits `cli/parsers.py` (B-93)
- estimate: large, $25-45, 50-100 min; one or two capabilities (a new command, a bare-ID command form, a due change and a copy in storage, help); comparable to reopen-and-purge (two commands, $28.87, 65 min); after B-93, since `cli/parsers.py` has no room (RK-12)
- origin: the user, 2026-11-30, during settle-database-failures
- why: today a task's due time is fixed once it is added. `tq <task id> --due <new value>` should change it, taking any due value `add` accepts. `tq dup <task id> --due <value>` should add a new task that copies the given one, with its due time set to `<value>`. Questions for the PROPOSE interview: can `--due` clear a due time (for example `--due none`); does `tq <id>` also take `-p` or a new title; may a done task or one in the bin be rescheduled or copied; does `dup` copy the priority and print the new task's ID like `add`; is the reminded mark reset when the due time changes (task-reminders); how the bare `tq <id>` form fits the command parser and `tq --help`
- added: 2026-11-30

### B-98 Area test sets in the `green` task, with a full gate at VERIFY (ADR-26 step 2)
- kind: tooling
- trigger: parked at speed-up-test-suite (L-49); comes back when the gate's pytest line is above 30 s as the median of 3 runs, or a time box overruns on the gate (ADR-26, decision 3)
- estimate: large, $18-32, 40-80 min; about 40 test files moved into `tests/product`, `tests/tooling`, `tests/records` and `tests/shared`, a set selector beside `scripts/flow_steps.py`, a full gate step in `verify`, the profile's watched paths
- origin: speed-up-test-suite, architect decide (B-78, F-02), 2026-11-30
- why: the user asked for test sets that run only when their own area changes (B-78, 2026-11-29); ADR-26 adopted parallel workers first (66.7 s to about 15 s) and set this step's trigger; merged from architect F-02 (product tests import `qa_lib.old_database`): put `test_old_database.py` in the shared set and map `scripts/qa_lib/old_database.py` to the product set too
- added: 2026-11-30

### B-99 Settle three small wording and documentation gaps QA found: `-p 01`, a weekday with a date, and `tq when -p`
- kind: spec
- trigger: the change polish-cli-wording (wave 3 of the grooming plan of 2026-11-30)
- estimate: small, $2-4, 5-10 min; one README line, one usage hint, and a decision on `-p 01`
- origin: QA run R-27 (slim-test-layers), 2026-11-30, observations 3 to 5
- why: `-p 01` is refused while the spec names only 1, 2 and 3, so whether a zero-padded number counts is unstated; `--due Tuesday 2027-01-01` is refused with a clear message but the README does not list the combination; `tq when -p high` says `unrecognized arguments: -p` with no hint, while `add` gives the `--` hint; added at tidy-test-support (QA run R-29, observation 3): under `/mnt`, `tq add` asks for the title and refuses only after it is typed, which costs the user the typing (the spec only orders typed mistakes first); added at improve-qa-runner (QA run R-30, observations 3, 4, 5 and 7): under a damaged database the watch loop prints its start line before the damaged-database line, while the other storage failures stop it before the start line; purge's question and the quick check accept spaces around the answer, which the spec does not decide; Ctrl-D at the question may leave `tq: Nothing erased.` on the prompt's line on a real terminal; the `/mnt`-link line names the link path, which does not look like `/mnt`; observation 2 (which instant an autumn-overlap time takes) is already B-01
- added: 2026-11-30

### B-101 Let QA move the clock for the installed `tq`, and set `XDG_DATA_HOME` values
- kind: tooling
- trigger: parked at improve-qa-runner and again at the grooming after R-06 (L-49); comes back when the QA scripted pass takes more than 12 minutes, or a QA run reports the data-home cases as not covered again
- estimate: medium, $10-20, 30-60 min; needs a decision first (a test-only clock hook in the product, or a clock-faking tool such as libfaketime)
- origin: improve-qa-runner, 2026-11-30 (split from B-92)
- why: B-92's 60-second cap on one command makes the watch-loop scenarios (QA-127 to QA-129, about 3.5 minutes of the pack) and QA-153 (65 s) wait on real due times; the installed `tq` reads the real clock, so a runner directive cannot move it without a product hook or a tool that fakes time for a process; `@env XDG_DATA_HOME` values (empty, relative) stay refused because they touch the data-home safety rule (L-47), although the runner's `HOME` is a sandbox; added at improve-qa-runner (QA run R-30): the toast's title and text are not visible to a scenario (the fake `powershell.exe` could echo its input where the runner can read it), expected output cannot name a run of n digits (QA-171 to QA-173 check `#<ANY>`), and QA-174 and QA-175 wait 62 s each on the real clock
- added: 2026-11-30

## Done

### B-92 Give the QA runner a pseudo-terminal, a many-task database and long-ID tokens
- kind: tooling
- estimate: medium, $10-18, 30-60 min; runner directives in `scripts/qa_lib/` and their tests, with `qa/README.md`; raised at add-task-notifications for the fake `powershell.exe` directive, and at settle-database-failures for four storage directives
- closed: change 2026-11-30-improve-qa-runner
- commits: 20d1b1fe0fd182091fcd5c140e0b40db223227f5
- date: 2026-11-30

### B-77 Shared test support: a CLI runner, one git-repository helper, the QA fakes and the hook payloads
- kind: tooling
- estimate: medium, $6-12, 15-30 min; a refactoring of test helpers
- closed: change 2026-11-30-tidy-test-support
- commits: 441ca93066b97701dbdc2d40376aa2eeaf0b7ffa
- date: 2026-11-30

### B-48 Layer tests check the allowed edges, not a list of forbidden imports
- kind: tooling
- estimate: small, $5-11, 10-30 min
- closed: change 2026-11-30-tidy-test-support
- commits: 441ca93066b97701dbdc2d40376aa2eeaf0b7ffa
- date: 2026-11-30

### B-96 Point the `/mnt` tests at a location the user cannot create
- kind: tooling
- estimate: small, $2-5, 5-15 min; one constant in `tests/support/steps_common.py` and the tests that use it
- closed: change 2026-11-30-tidy-test-support
- commits: 441ca93066b97701dbdc2d40376aa2eeaf0b7ffa
- date: 2026-11-30

### B-100 Find why `tq watch` once did not end within 20 s of Ctrl-C in the gate
- kind: code
- estimate: small, $3-6, 10-25 min; a stress run under workers, then a fix in the test or a defect for the product
- closed: change 2026-11-30-tidy-test-support
- commits: 441ca93066b97701dbdc2d40376aa2eeaf0b7ffa
- date: 2026-11-30

### B-75 Assign each check to the lowest layer that can make it, and cut the duplicated end-to-end tests
- kind: tooling
- estimate: large, $12-22, 25-50 min; a rule change and 73 test cuts, each proven by a mutation
- closed: change 2026-11-30-slim-test-layers
- commits: 5b4a18d8ab2b149e09f9c9173b3d2a79f1483b65
- date: 2026-11-30

### B-82 Trim the guard tables: values checked twice and cases that cannot fail on their rule
- kind: tooling
- estimate: medium, $5-10, 15-30 min; watched test files
- closed: change 2026-11-30-slim-test-layers
- commits: 5b4a18d8ab2b149e09f9c9173b3d2a79f1483b65
- date: 2026-11-30

### B-83 Make the weak guard and sandbox tests able to fail
- kind: tooling
- estimate: small, $2-4, 10-20 min
- closed: change 2026-11-30-slim-test-layers
- commits: 5b4a18d8ab2b149e09f9c9173b3d2a79f1483b65
- date: 2026-11-30

### B-78 Run the gate's pytest faster: parallel workers (pytest-xdist, development only) and test sets that run only when their own area changes
- kind: decision
- estimate: large, $14-26, 30-60 min; `/architect decide`, then adoption; the area sets add the test layout move and per-area coverage
- closed: change 2026-11-30-speed-up-test-suite
- commits: 1b93b3f78a327df2b18507ad6390d4ba390b375f
- date: 2026-11-30

### B-79 Shorten the tests' real waits, keeping each check
- kind: tooling
- estimate: medium, $5-10, 15-30 min; test edits with a mutation each
- closed: change 2026-11-30-speed-up-test-suite
- commits: 1b93b3f78a327df2b18507ad6390d4ba390b375f
- date: 2026-11-30

### B-80 Test a script through `main(argv)` in-process, with one subprocess test per script
- kind: tooling
- estimate: medium, $6-12, 15-30 min; a rule in `testing.md` and three watched test files
- closed: change 2026-11-30-speed-up-test-suite
- commits: 1b93b3f78a327df2b18507ad6390d4ba390b375f
- date: 2026-11-30

### B-81 Small cuts in the QA and workflow tests
- kind: tooling
- estimate: small, $1-3, 5-15 min
- closed: change 2026-11-30-speed-up-test-suite
- commits: 1b93b3f78a327df2b18507ad6390d4ba390b375f
- date: 2026-11-30

### B-97 QA verifies the fix of D-13 (a newer database under another program's write lock)
- kind: code
- estimate: small, $1-2, 2-5 min; one scenario (QA-149) in the next QA run's pack
- closed: change 2026-11-30-speed-up-test-suite
- commits: 1b93b3f78a327df2b18507ad6390d4ba390b375f
- date: 2026-11-30

### B-68 Give a damaged task database its own scenario and advice
- kind: spec
- estimate: medium, $11-20, 25-50 min; done with B-71 and B-85 as one change
- closed: change 2026-11-30-settle-database-failures
- commits: a0ff64143f53fcd30b45bd3496f342e1a6016585
- date: 2026-11-30

### B-71 Decide whether a reader waits for another program's write lock
- kind: spec
- estimate: small, $5-16, 10-45 min; done with B-68 and B-85 as one change
- closed: change 2026-11-30-settle-database-failures
- commits: a0ff64143f53fcd30b45bd3496f342e1a6016585
- date: 2026-11-30

### B-85 The data location and its `/mnt` refusal: define the term, name the stream, cover every command, update the Purpose
- kind: spec
- estimate: small, $4-8, 10-25 min; done with B-68 and B-71 as one change
- closed: change 2026-11-30-settle-database-failures
- commits: a0ff64143f53fcd30b45bd3496f342e1a6016585
- date: 2026-11-30

### B-91 Delete the real-data guard that no hook runs
- kind: tooling
- estimate: medium, $6-12, 20-40 min; about 1,190 lines removed (scripts and tests)
- closed: dropped: done in the light lane as delete-real-data-guard, not through an OpenSpec change; its fix is the commit below
- commits: 9df6c09e9bb0cdc4d681cd350356cc2506383795
- date: 2026-11-30

### B-70 Decide terminal notifications: run ADR-14's start-up spike, then accept or revise ADR-14
- kind: decision
- estimate: medium, $8-16, 20-45 min; done with B-07 as one change (L-50)
- closed: change 2026-11-30-add-task-notifications
- commits: f072391d5f715a10832a3d76142df51de9868819
- date: 2026-11-30

### B-07 Terminal notifications: prompt hook and `tq watch`
- kind: feature
- estimate: large, $30-52, 60-120 min; the whole wave with B-70 (L-50)
- closed: change 2026-11-30-add-task-notifications
- commits: f072391d5f715a10832a3d76142df51de9868819
- date: 2026-11-30

### B-16 Reopen a done task
- kind: feature
- estimate: medium, $10-18, 20-45 min
- closed: change 2026-11-29-reopen-and-purge
- commits: 5c87601a10e11b218945ca205536ab505695eb03
- date: 2026-11-29

### B-15 `purge`: delete from the bin for good
- kind: feature
- estimate: medium, $12-22, 25-50 min
- closed: change 2026-11-29-reopen-and-purge
- commits: 5c87601a10e11b218945ca205536ab505695eb03
- date: 2026-11-29

### B-49 Task-state transition rules belong in the domain
- kind: code
- estimate: small, $5-11, 10-30 min
- closed: change 2026-11-29-reopen-and-purge
- commits: 5c87601a10e11b218945ca205536ab505695eb03
- date: 2026-11-29

### B-62 One way to add a task in the service
- kind: code
- estimate: small, $5-11, 10-30 min
- closed: change 2026-11-29-reopen-and-purge
- commits: 5c87601a10e11b218945ca205536ab505695eb03
- date: 2026-11-29

### B-52 Spec gaps in removal, completion and priority
- kind: spec
- estimate: medium, $15-28, 30-60 min
- closed: change 2026-11-29-reopen-and-purge
- commits: 5c87601a10e11b218945ca205536ab505695eb03
- date: 2026-11-29

### B-87 The red task cannot match a parametrized test id that holds a space
- kind: tooling
- estimate: small, $2-5, 10-20 min; a fix to the red judge's reading of pytest's summary, with its test
- closed: change 2026-11-29-fix-red-ids-and-qa-commands
- commits: 6f1ba0e482cddb1bc8b3286fc9f3155cd0058fee
- date: 2026-11-29

### B-88 Give the QA engineer a table of the commands its hook denies, with replacements
- kind: tooling
- estimate: small, $2-4, 10-15 min; a table in the QA agent file, and the `qa-bash` mode in `tests/unit/test_maker_commands.py`
- closed: change 2026-11-29-fix-red-ids-and-qa-commands
- commits: 6f1ba0e482cddb1bc8b3286fc9f3155cd0058fee
- date: 2026-11-29

### B-89 The real-data guard runs the product against a test database instead of asking
- kind: tooling
- estimate: small, $3-6, 10-20 min; the real-database mode rewrites the command instead of asking, asks only for the real data home, with its tests and the safety docs
- closed: change 2026-11-29-fix-red-ids-and-qa-commands
- commits: 6f1ba0e482cddb1bc8b3286fc9f3155cd0058fee
- date: 2026-11-29

### B-74 Brief the test engineer with the files, design sections and signatures it needs
- kind: tooling
- estimate: medium, $6-12, 20-45 min; instruction files only, with a prompt audit
- closed: change 2026-11-29-tune-test-engineer-briefs
- commits: 59cb5f327dee1298fedc76e92032cee583bdc4ce
- date: 2026-11-29

### B-76 Cap a test-engineer run at about 8 test files and split a mechanical migration by layer
- kind: tooling
- estimate: small, $2-5, 10-20 min; a grouping rule in the lifecycle
- closed: change 2026-11-29-tune-test-engineer-briefs
- commits: 59cb5f327dee1298fedc76e92032cee583bdc4ce
- date: 2026-11-29

### B-67 Review the test suite and the test engineer's work to cut testing time, test count and cost without losing quality or coverage
- kind: tooling
- estimate: medium, $12-24, 30-60 min
- closed: change 2026-11-28-review-test-suite
- commits: 2829b78c9c9aa7e7d917bb77ea822f9a2d107da8
- date: 2026-11-28

### B-72 Adopt ADR-23: run the lifecycle's scripted steps as named tasks in one guard script
- kind: tooling
- closed: change 2026-11-28-add-workflow-script
- commits: 12a08b8ff9fadedd1c771819bccea24e12f55617
- date: 2026-11-28

### B-66 Choose a lightweight CI/CD engine that runs the team's workflow instead of the Lead
- kind: decision
- closed: change 2026-11-28-choose-workflow-engine
- commits: 875a64f962db5ad056f2fb858797059ce572a2e7
- date: 2026-11-28

### B-20 Close the QA runner's gaps: lock holding (verifies D-09), the data path and `/mnt`, sandbox imports
- kind: tooling
- closed: change 2026-11-28-close-qa-runner-gaps
- commits: 3b401039d73941a8d952d083fed05d2042d22185
- date: 2026-11-28

### B-11 Spec-review tooling: the noisy heuristic, a known-and-accepted list, the calibration bar, saved reports
- kind: tooling
- closed: change 2026-11-28-improve-review-tooling
- commits: 46cdd6a3b6414af6b6c7c74c0ec91847d2411498
- date: 2026-11-28

### B-60 Decide whether the prompt audit gets its own agent and skills
- kind: decision
- closed: change 2026-11-28-improve-review-tooling
- commits: 46cdd6a3b6414af6b6c7c74c0ec91847d2411498
- date: 2026-11-28

### B-46 Fix the Lead's commands: review-diff path filter, small script fixes, half-done harvest, estimates test, backlog listing, guard false positives
- kind: tooling
- closed: change 2026-11-28-fix-lead-commands
- commits: c1faaaba4cea20a0ac2879a70b8891278edf2101
- date: 2026-11-28

### B-36 Every outstanding defect names its backlog item
- kind: tooling
- closed: change 2026-11-28-fix-lead-commands
- commits: c1faaaba4cea20a0ac2879a70b8891278edf2101
- date: 2026-11-28

### B-65 Recognize storage failures by SQLite's error codes once Python 3.11 is the floor
- kind: code
- closed: change 2026-11-27-use-sqlite-error-codes
- commits: 271ad18841ce478bd86db511757cd80b78d19ff1
- date: 2026-11-27

### B-64 Route every read of external persistent data through storage, and keep the version in one configuration file
- kind: decision
- closed: change 2026-11-27-route-external-reads-through-storage
- commits: 2698bda2497845d958f8ab2736890ab24a662752
- date: 2026-11-27

### B-59 The version number lives in one configuration file and is substituted everywhere
- kind: tooling
- closed: dropped: merged into B-64 at grooming, by the user's choice; no work in this repository
- date: 2026-11-27

### B-04 A formatter hook
- kind: decision
- closed: dropped: its trigger never fired in 15 archives: the format gate catches drift and every maker runs the gates; no work in this repository (grooming 2026-11-27)
- date: 2026-11-27

### B-02 Settle store and due-input wording across the specs
- kind: spec
- closed: dropped: merged into B-01 at grooming; no work in this repository
- date: 2026-11-27

### B-55 Move the time-zone-change scenario to task-list
- kind: spec
- closed: dropped: merged into B-01 at grooming; no work in this repository
- date: 2026-11-27

### B-58 Say which instant a repeated local time means (the autumn daylight-saving overlap)
- kind: spec
- closed: dropped: merged into B-01 at grooming; no work in this repository
- date: 2026-11-27

### B-53 Say what a multi-ID `done`, `rm` or `restore` does when some tasks are already in that state
- kind: spec
- closed: dropped: merged into B-52 at grooming; no work in this repository
- date: 2026-11-27

### B-54 One owner for ID non-reuse, and what `list --bin` shows of a removed task
- kind: spec
- closed: dropped: merged into B-52 at grooming; no work in this repository
- date: 2026-11-27

### B-57 task-priority's Purpose names reminders, which no spec defines
- kind: spec
- closed: dropped: merged into B-52 at grooming; no work in this repository
- date: 2026-11-27

### B-35 QA-verify the fix of D-09 (a write lock held past the busy timeout)
- kind: tooling
- closed: dropped: merged into B-20 at grooming; no work in this repository
- date: 2026-11-27

### B-32 The QA sandbox imports test helpers from `tests/support`
- kind: code
- closed: dropped: merged into B-20 at grooming; no work in this repository
- date: 2026-11-27

### B-56 The `/mnt` refusal for every command, in the failure-reporting format
- kind: spec
- closed: dropped: merged into B-20 at grooming; no work in this repository
- date: 2026-11-27

### B-50 Say that the data directory follows `XDG_DATA_HOME` only when it is absolute
- kind: decision
- closed: dropped: merged into B-20 at grooming; no work in this repository
- date: 2026-11-27

### B-08 A "known and accepted" list for the spec reviewer
- kind: tooling
- closed: dropped: merged into B-11 at grooming; no work in this repository
- date: 2026-11-27

### B-09 Decide the pass bar for the clean calibration fixture
- kind: tooling
- closed: dropped: merged into B-11 at grooming; no work in this repository
- date: 2026-11-27

### B-13 Save spec-review reports in the repository
- kind: decision
- closed: dropped: merged into B-11 at grooming; no work in this repository
- date: 2026-11-27

### B-47 Four small fixes to the Lead's new commands, from the fixes-pass review
- kind: code
- closed: dropped: merged into B-46 at grooming; no work in this repository
- date: 2026-11-27

### B-42 A failed records write after a successful ledger write leaves harvest half done
- kind: code
- closed: dropped: merged into B-46 at grooming; no work in this repository
- date: 2026-11-27

### B-51 Pin the estimates checker's date guards with an exact-list test
- kind: tooling
- closed: dropped: merged into B-46 at grooming; no work in this repository
- date: 2026-11-27

### B-14 A listing script for the backlog
- kind: tooling
- closed: dropped: merged into B-46 at grooming; no work in this repository
- date: 2026-11-27

### B-03 Decide what `--due today 8am` does after 8am, then add a scenario
- kind: spec
- closed: change 2026-11-27-settle-add-and-due-behavior
- commits: 369e591db86f834c6af957682975103d9c2965a2
- date: 2026-11-27

### B-19 Fix the open QA defects D-04, D-05, D-06 and D-10
- kind: code
- closed: change 2026-11-27-settle-add-and-due-behavior
- commits: 369e591db86f834c6af957682975103d9c2965a2
- date: 2026-11-27

### B-21 Decide on the QA observations
- kind: decision
- closed: change 2026-11-27-settle-add-and-due-behavior
- commits: 369e591db86f834c6af957682975103d9c2965a2
- date: 2026-11-27

### B-31 Say what `tq add` does when its output is closed
- kind: spec
- closed: change 2026-11-27-settle-add-and-due-behavior
- commits: 369e591db86f834c6af957682975103d9c2965a2
- date: 2026-11-27

### B-29 Architecture skills for the solution architect: ATAM, ADD, C4, Views and Beyond, effort estimation, risk assessment
- kind: tooling
- closed: change add-architecture-method-skills
- date: 2026-11-27

### B-37 Keep the gate and fitness tests out of the test engineer's reach, or make their changes visible
- kind: decision
- closed: change speed-up-change-turnaround
- date: 2026-11-27

### B-38 The maker fingerprint does not cover ignored paths such as the virtual environment
- kind: tooling
- closed: change speed-up-change-turnaround
- date: 2026-11-27

### B-39 Shorten a change's turn-around: delegation, parallel work and other optimizations
- kind: decision
- closed: change speed-up-change-turnaround
- date: 2026-11-27

### B-41 Reviews start from the diff and widen only as needed
- kind: tooling
- closed: change speed-up-change-turnaround
- date: 2026-11-27

### B-43 Makers cannot delete or rename a file in their own lane
- kind: tooling
- closed: change speed-up-change-turnaround
- date: 2026-11-27

### B-44 Trim the Lead's fixed context: turn off plugins and connectors this project does not use
- kind: tooling
- closed: dropped: done directly, not through a change; the user applied the trim to the personal `.claude/settings.local.json` (claude.ai plugins, skills and connectors off; 9 unused user skills off; 16 bundled skills user-invocable only), and the first call of fresh session 086fcbe2 measured 42,363 tokens against about 106,000 before (-60%)
- date: 2026-11-27

### B-23 Plan one split for `cli`, `service` and `task_store`
- kind: code
- closed: change 2026-11-27-split-cli-service-store
- date: 2026-11-27

### B-17 `cli/__init__.py` is at the module size limit again
- kind: code
- closed: change 2026-11-27-split-cli-service-store
- date: 2026-11-27

### B-30 Agents report the work they did per backlog item
- kind: tooling
- closed: change 2026-11-27-add-work-records
- date: 2026-11-27

### B-33 A map of the repository: what lives where
- kind: tooling
- closed: change 2026-11-27-add-repository-map
- date: 2026-11-27

### B-28 Stage 3 of the agent team: engineer, test engineer and UX reviewer agents
- kind: tooling
- closed: change 2026-11-27-add-builder-agents
- date: 2026-11-27

### B-34 Confirm the maker hooks fire in a real maker run
- kind: tooling
- closed: dropped: verified in the add-builder-agents smoke run once the new agents registered mid-session (test-write, code-write and maker-bash each denied a real agent's out-of-lane attempt)
- date: 2026-11-27

### B-26 Put `scripts/` under the coverage gate
- kind: tooling
- closed: change 2026-11-27-gate-script-coverage
- date: 2026-11-27

### B-27 Stage 2 of the agent team: a project profile and reusable skills
- kind: tooling
- closed: change 2026-11-27-add-team-profile
- date: 2026-11-27

### B-18 Fix the traceback family found by the QA runs
- kind: code
- closed: change 2026-11-26-fix-database-errors
- date: 2026-11-26

### B-22 Turn the remaining design rules into fitness tests
- kind: tooling
- closed: change 2026-11-26-fix-database-errors
- date: 2026-11-26

### B-24 Decide where user-facing error wording lives
- kind: decision
- closed: change 2026-11-26-fix-database-errors
- date: 2026-11-26

### B-25 Correct the README Architecture prose
- kind: code
- closed: change 2026-11-26-fix-database-errors
- date: 2026-11-26

### B-05 Real task #1 is stored at 09:00 UTC, which shows 11:00 Kyiv
- kind: data
- closed: dropped: re-added as #2 for Thu 26 Nov 09:00 Kyiv on 2026-11-25, after the 25 Nov time had passed; #1 stays until B-06
- date: 2026-11-25

### B-12 `cli.py` and `task_store.py` are over the module size limit
- kind: code
- closed: change split-oversized-modules
- date: 2026-11-25

### B-06 `done`, `rm` (to a bin) and `restore`
- kind: feature
- closed: change add-done-and-rm
- date: 2026-11-25

### B-10 Run `/doctor prompt-audit` on the spec-review agent, its command and the CLAUDE.md edits
- kind: tooling
- closed: dropped: done directly, not through a change; the audit ran on 2026-11-25 and its fixes are commit 19ba6fd
- date: 2026-11-25

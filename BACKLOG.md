# Backlog

Everything deferred lives here, so nothing exists only in a conversation. This is
work to do later, not rules (those are in `CLAUDE.md` and `.claude/rules/`) and
not work in progress (that is an OpenSpec change).

- Every open item has a **trigger**: the moment it should be picked up, never
  "someday". An item whose trigger never fires is dropped, with one line saying why.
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

### B-01 Split task-capture into capture and a due-expression capability
- kind: spec
- trigger: before adding or changing any due-time form after settle-add-and-due-behavior (which added `5 pm` without the split, by the user's choice at its PROPOSE)
- origin: spec-review 2026-11-24 (cohesion)
- why: 14 of its 22 requirements are due-expression grammar, shared with `tq when`; a grammar change edits the 320-line add spec; the whole-spec review of 2026-11-27 (F-05) found it again at 340 lines and also proposed moving "Durable and atomic storage" next to failure-reporting; the user chose to keep it in the backlog rather than split during the B-21 + B-19 + B-31 change
- added: 2026-11-24

### B-02 Settle store and due-input wording across the specs
- kind: spec
- trigger: fold into the next change that edits those requirements
- origin: spec-review 2026-11-24 (terminology)
- why: the store is called storage, task database and data location; the typed due text is called due value and due expression
- added: 2026-11-24

### B-03 Decide what `--due today 8am` does after 8am, then add a scenario
- kind: spec
- trigger: before the next change touching named-day dates
- origin: spec-review 2026-11-24 (coverage gap)
- why: the spec does not say whether it is refused like an explicit past time or rolls forward like a bare weekday or a bare time
- added: 2026-11-24

### B-04 A formatter hook
- kind: decision
- trigger: when formatting drift becomes a problem
- origin: housekeeping exploration 2026-11-24; narrowed 2026-11-26
- why: a hook that formats files after an edit would keep ruff format from drifting; the other half of this item, asking before any session runs tq on the real database, is done by add-qa-engineer
- added: 2026-11-24

### B-07 Terminal notifications: prompt hook and `tq watch`
- kind: feature
- trigger: after B-06
- origin: first exploration of the stack, deferred
- why: the original requirement was notifications on the terminal; the `announced_utc` column is already reserved for it; the stack evaluator's first run proposed an approach (ADR-14, status proposed): a shared claim step, a foreground `tq watch` first and an opt-in prompt hook, after a 2-hour spike
- added: 2026-11-24

### B-08 A "known and accepted" list for the spec reviewer
- kind: tooling
- trigger: when a finding you declined comes back in a later review
- origin: add-spec-review-agent design
- why: without it a declined finding is re-reported every review
- added: 2026-11-24

### B-09 Decide the pass bar for the clean calibration fixture
- kind: tooling
- trigger: next edit to `.claude/agents/spec-reviewer.md`
- origin: spec-reviewer smoke test 2026-11-24
- why: the real agent gave three low-confidence findings on the clean fixture; the working bar is "no high or medium findings"
- added: 2026-11-24

### B-11 The "no failure scenario" heuristic is noisy
- kind: tooling
- trigger: after two more spec reviews, if it still lists most requirements
- origin: first real run of the candidate script 2026-11-24
- why: it listed 23 of 38 requirements and the reviewer dismissed nearly all of them
- added: 2026-11-24

### B-13 Save spec-review reports in the repository
- kind: decision
- trigger: when you want to compare reviews over time
- origin: add-spec-review-agent design (open question)
- why: reports are returned in chat only; three reviews have now run
- added: 2026-11-24

### B-14 A listing script for the backlog
- kind: tooling
- trigger: when open items pass 20
- origin: add-backlog design
- why: the format already parses, so a script could group items by trigger; until the list is long, reading the file is enough
- added: 2026-11-24

### B-15 `purge`: delete from the bin for good
- kind: feature
- trigger: when you want a task gone for good, or the bin passes about 100 items
- origin: add-done-and-rm exploration 2026-11-25
- why: `rm` only moves a task to the bin, so nothing can be erased, including a task with something private in it; purge is the one irreversible command, so it needs a confirmation or `--yes`
- added: 2026-11-25

### B-16 Reopen a done task
- kind: feature
- trigger: when you mark something done by mistake
- origin: add-done-and-rm exploration 2026-11-25
- why: `restore` only takes a task out of the bin and does not undo `done`, so a task marked done by mistake cannot be put back on the active list
- added: 2026-11-25

### B-19 Fix the open QA defects D-04, D-05, D-06 and D-10
- kind: code
- trigger: with B-21, in the next change that touches add or due (moved out of fix-database-errors, 2026-11-26)
- origin: first QA run, 2026-11-26
- why: the last day of year 9999 is called "not a real date" (D-04); a due value starting with a dash is reported as missing (D-05); `list --don` and `add --pri` are accepted as abbreviations although the specs list only the full options (D-06); also D-10: an ID longer than 4300 digits gets an unclear usage error (Python's digit limit on reading numbers), deferred here at the G2 of fix-database-errors
- added: 2026-11-26

### B-20 Close the QA runner's gaps
- kind: tooling
- trigger: when a QA run needs one of them
- origin: first QA run, 2026-11-26
- why: the runner cannot yet set up an empty database file, a database from a newer version, left-over WAL files, a directory where the file should be, or a data path under /mnt; cannot change the time zone partway through a scenario; cannot interrupt or kill a command; and `@stdin` cannot carry a tab, a control character or a whitespace-only line; also, from the QA smoke run of add-team-profile: `--explore` prints nothing (exit 0) when a scratch heading is not `## QA-nnn title [tags]` (say "no scenarios found"), and the QA engineer cannot list the scenario files (name them in `qa/README.md` or let the runner print them); from R-05 (gate-script-coverage): `@env` applies to the whole scenario, commands before its line included, and the last line for a name wins, which `qa/README.md` does not say; so the charter's "Travel" session and the spec scenario "Due time keeps its meaning when the time zone changes" cannot be scripted (document the scope, or add a per-command form); from R-12 (settle-add-and-due-behavior): a blank standard-error line is written `! ` with a trailing space, which a whitespace-trimming editor breaks, and `<BLANK>` does not work after `!`
- added: 2026-11-26

### B-21 Decide on the QA observations
- kind: decision
- trigger: before the next change that touches add, due or the specs of task-capture
- origin: first QA run, 2026-11-26
- why: seven behaviors that are not defects but are undocumented or surprising: a time inside a daylight-saving gap silently moves forward; an unknown TZ silently means UTC; a repeated -p or --due keeps the last value; `5 pm` and `5:30 pm` (with a space) are refused, and the `5:30 pm` error talks about putting the title first even for `when`; a title starting with a dash works without `--`; tabs in titles are stored raw; `tq` alone prints only a usage line and there is no --version; ADR-16 (accepted with fix-database-errors) also moves the existing `restore`, `--due today 17:00` and title-first hints out of `domain` and `service` into `cli` in this change, with a fitness test that no string raised under `tq.domain`, `tq.service` or `tq.storage` names a subcommand or an option (no `{COMMAND_NAME}` followed by a word, no `--<letter>`), tried first on a sample built from today's `TaskInBinError` text; `COMMAND_NAME` imports stay free, because ADR-16 rule 1 lets a storage message name the program (`storage/schema.py`) and rule 2 puts command hints in `render` (trial audit H-02, 2026-11-27: the earlier wording "no module outside `cli` imports `COMMAND_NAME`" would fail on code the decision allows); QA R-09 (split-cli-service-store) also saw that with a corrupt database `tq add --due blah` reports the due error (the database is never opened) while `tq add x` reports the database error, an order no spec states
- added: 2026-11-26

### B-31 Say what `tq add` does when its output is closed
- kind: spec
- trigger: the next change that edits the `failure-reporting` spec, or with B-19, whichever comes first
- origin: QA run R-05 (gate-script-coverage), 2026-11-27
- why: the `failure-reporting` spec promises that a change is applied when the output is closed only for `done`, `rm` and `restore`; QA saw `tq add some title` with a closed output store the task and exit 141, and `tq add` with no title stop at the `Title:` prompt, exit 141 and store nothing; this is unspecified, so neither case has a scenario yet
- added: 2026-11-27

### B-32 The QA sandbox imports test helpers from `tests/support`
- kind: code
- trigger: the next change that edits `scripts/qa_lib/sandbox.py` or `tests/support/old_database.py`
- origin: code review of gate-script-coverage (seen in passing), 2026-11-27
- why: `scripts/qa_lib/sandbox.py` puts `tests/` on `sys.path` to import the old-database builders, so a script depends on test code; `mypy_path = "tests"` in `pyproject.toml` now makes that dependency part of the type-check gate; move the builders to a place both can import (for example `scripts/qa_lib`), or say why test code is the right home
- added: 2026-11-27

### B-35 QA-verify the fix of D-09 (a write lock held past the busy timeout)
- kind: tooling
- trigger: with B-20, when the QA runner gains a way to hold a database write lock, or the next change that touches the database connection or busy handling, whichever comes first
- origin: defect log review, 2026-11-27 (user request: all outstanding work in the backlog)
- why: D-09 is `fixed` (fix-database-errors) but not `verified`: the QA runner cannot hold a write lock, so QA could not reproduce it before or after the fix (QA-052 covers only ordinary contention); an end-to-end test with a real 6-second lock passes, but the defect log's rule is that QA verifies each fix; add a runner directive that holds a lock for a set time, a scenario for D-09, and mark it verified
- added: 2026-11-27

### B-36 Every outstanding defect names its backlog item
- kind: tooling
- trigger: the next change that edits `qa/README.md`'s defect format or `tests/unit/test_qa_files.py`, or with B-33 (the repository map), whichever comes first
- origin: defect log review, 2026-11-27 (user request: all outstanding work in the backlog)
- why: open and fixed-but-unverified defects should never exist only in `qa/DEFECTS.md`; the link is now written by hand (`deferred: B-nn` on D-04, D-05, D-06, D-09 and D-10); make `deferred: B-nn` required on every defect whose status is `open` or `fixed`, naming an open backlog item that mentions the defect ID, check it in `test_qa_files.py`, and have the QA engineer fill it in when it logs a defect
- added: 2026-11-27

### B-40 One place to describe the repository's structure: merge the profile's paths with `STRUCTURE.md`
- kind: decision
- trigger: the next change that edits `docs/team/profile.md`'s Paths or `STRUCTURE.md` (add-work-records edited both); B-23 (split-cli-service-store) moved modules without editing either, so it was kept separate at that change's G1 (2026-11-27)
- origin: user request during add-work-records, 2026-11-27
- why: `docs/team/profile.md` (Paths, Scripts) and `STRUCTURE.md` both describe where things live, so every new file is described twice and they can drift (add-work-records had to add the work records and the cost script to both); the user likes the `STRUCTURE.md` format and wants one source; keep ADR-17's split: the reusable team core names no project facts and reads them through the profile, so the merged source must still give the agents named keys (source, tests, specs, user-visible text, guard and gate scripts, scripts by role) that `tests/unit/test_team_profile.py` and the maker guard can check; options include the profile pointing into `STRUCTURE.md` by named anchors, `STRUCTURE.md` carrying the named keys itself and the profile keeping only product, gates and safety, or one generated from the other; decide with `/architect decide` (it changes ADR-17's adapter), then fold the test of each into one
- added: 2026-11-27

### B-42 A failed records write after a successful ledger write leaves harvest half done
- kind: code
- trigger: the next change that edits `scripts/agent_costs.py`'s harvest
- origin: code review of add-work-records (second pass, seen in passing), 2026-11-27
- why: harvest writes the ledger, then the work records; an OSError on the second write (a full disk, a locked file) leaves the ledger updated without the records and ends in a traceback; a rerun repairs it because both merges are idempotent, and the unguarded ledger write predates add-work-records; catch the write errors, say which file was not written, and exit 3
- added: 2026-11-27

### B-45 Separate the team core's tools and formats from this project's team records
- kind: decision
- trigger: the first copy of the team core to another project, or packaging it as a plugin, whichever comes first
- origin: `/architect decide` for speed-up-change-turnaround (F-02), 2026-11-27
- why: ADR-17 puts per-project records in the core (the cost ledger, the work records, `.retro`, the retro log) and says the core is copied unchanged, so a copy would bring this project's runs and retros along; the retro log already names the product, and the project-term check covers only agents, skills and (from ADR-20) the lessons record; decide which `docs/team` files are copied and which start empty, in a record that names the ADR-17 sentence it changes
- added: 2026-11-27

### B-46 A path filter for the review-diff command, for the prompt audit's diff
- kind: tooling
- trigger: the next change that edits `scripts/review_diff.py`, or the second change in which the Lead builds the prompt audit's diff by hand, whichever comes first
- origin: prompt audit of speed-up-change-turnaround (PA-11), 2026-11-27
- why: the lifecycle gives the prompt audit the diff of the agent, skill, command and team-record files only, but `review_diff.py full` has no path filter, so the Lead builds that diff by hand with `git diff` plus `git diff --no-index` for each new file; add `-- <paths>` to `full` and `since`, and name it in the lifecycle
- added: 2026-11-27

### B-47 Four small fixes to the Lead's new commands, from the fixes-pass review
- kind: code
- trigger: the next change that edits `scripts/run_gates.py`, `scripts/lane_fingerprint.py` or `scripts/guard_moves.py`
- origin: code review of speed-up-change-turnaround (fixes pass, F-02, F-03, F-04, F-06), 2026-11-27
- why: (1) `run_gates.py` decodes gate output with the locale's encoding, so under a non-UTF-8 locale a test and UTF-8 output break: add `encoding="utf-8"`; (2) the standard-library-name rule in `guard_moves.py` refuses any extension (`scripts/json.pyc`, a `.so`), which is safer but unstated and untested: the mutation `first.split(".", 1)[0]` to `first.removesuffix(".py")` survived all 340 guard tests; add the cases and say so in the guard's docstring; (3) `lane_fingerprint.py` reports a git failure without git's own reason: append its stderr; (4) `run_gate`'s tuple assignment with an inline conditional reads better as two lines
- added: 2026-11-27

### B-48 Layer tests check the allowed edges, not a list of forbidden imports
- kind: tooling
- trigger: the next change that edits `tests/unit/test_architecture.py`
- origin: trial architecture audit H-02 (add-architecture-method-skills, F-03), 2026-11-27
- why: ADR-04 states the allowed edges (`cli` on `render`, `service` and `domain`; `render` and `storage` on `domain`; `service` on `storage` and `domain`), but the tests list forbidden modules, so a `storage` or `service` import of `tq.render` passes every test today; map each `tq.*` import under the source to its layer and assert every edge is allowed (the root `COMMAND_NAME` allowed from every layer), tried first on a sample "storage imports tq.render"
- added: 2026-11-27

### B-49 Task-state transition rules belong in the domain
- kind: code
- trigger: the change that settles B-15 or B-16, whichever comes first
- origin: trial architecture audit H-02 (add-architecture-method-skills, F-04), 2026-11-27
- why: ADR-08's rule that `done` on a task in the bin is refused is enforced only in `storage/transitions.py`; B-15 (purge) and B-16 (reopen) would add more such rules there, giving storage a second reason to change; move the allowed-transition checks into a pure domain function that storage calls inside its transaction (only the predicate moves, not the read-check-write)
- added: 2026-11-27

### B-50 Say that the data directory follows `XDG_DATA_HOME` only when it is absolute
- kind: decision
- trigger: the next change that touches the data path or writes a record touching ADR-10 (B-20's `/mnt` testing included)
- origin: trial architecture audit H-02 (add-architecture-method-skills, F-05), 2026-11-27
- why: ADR-10 and `.claude/rules/storage.md` say the data directory is `$XDG_DATA_HOME/tq/` "when that variable is set", but the code (rightly, per the XDG convention) ignores a relative value and falls back to the default, so a relative path set for an experiment would reach the real database; state "set to an absolute path" in both
- added: 2026-11-27

### B-51 Pin the estimates checker's date guards with an exact-list test
- kind: tooling
- trigger: the next change that edits the estimates checker in `tests/unit/test_team_docs.py`
- origin: code review of add-architecture-method-skills (fixes pass, F-01), 2026-11-27
- why: the two `_is_date` guards keep a malformed Archived cell from also raising a name-date or ordering problem, but the samples only assert that the expected text is among the problems, so dropping either guard survives; add a test that a sample with `26 Nov` as its Archived date gives exactly one problem, "Archived must be a date"
- added: 2026-11-27

### B-52 Boundary and wrong-ID scenarios for `rm` and `restore`
- kind: spec
- trigger: the next change that edits the `task-removal` spec
- origin: spec-review 2026-11-27 (F-06, coverage gap)
- why: `done` has "Exactly 1000 IDs accepted by done" and "Text that is not an ID refused", but `rm` and `restore` are exercised only at 1001 IDs and never with text such as `tq rm milk`, so an off-by-one in their limit would pass; add "Exactly 1000 IDs accepted by rm" and "Text that is not an ID refused by rm" (and the restore equivalents)
- added: 2026-11-27

### B-53 Say what a multi-ID `done`, `rm` or `restore` does when some tasks are already in that state
- kind: spec
- trigger: the next change that edits the `task-completion` or `task-removal` spec
- origin: spec-review 2026-11-27 (F-08, coverage gap)
- why: every "twice is harmless" scenario names one ID; for `tq done 1 2` with #1 already done and #2 active, no scenario says whether #2 is marked done, which line each ID gets or the exit status, and "changes nothing" can be read as covering the whole command; add one mixed scenario per command
- added: 2026-11-27

### B-54 One owner for ID non-reuse, and what `list --bin` shows of a removed task
- kind: spec
- trigger: the next change that edits the `task-removal` spec or the "Task identifiers are never reused" requirement
- origin: spec-review 2026-11-27 (F-11, overlap)
- why: task-capture and task-removal both define that IDs are never reused, and task-capture's "tasks that no longer exist" names no state now that removed tasks stay in the bin; task-removal's "which `list --bin` shows" reads as if the bin view shows the due time, but "Show the bin" shows the removal time in its place; keep non-reuse in task-capture, point to it from task-removal, and narrow the phrase to the removal time
- added: 2026-11-27

### B-55 Move the time-zone-change scenario to task-list
- kind: spec
- trigger: the next change that edits task-list's "Show due times in local time", or with B-01, whichever comes first
- origin: spec-review 2026-11-27 (F-12, overlap)
- why: task-capture's "Due time keeps its meaning when the time zone changes" checks `tq list` output, which task-list owns; the date format ("adding the year only when it is not the current year") is also stated three times (confirmation, list, `when`); move the scenario under task-list and consider one shared statement of the format
- added: 2026-11-27

### B-56 The `/mnt` refusal for every command, in the failure-reporting format
- kind: spec
- trigger: with B-20 when the QA runner gains a data path under `/mnt`, or with B-50, whichever comes first
- origin: spec-review 2026-11-27 (F-13, coverage gap)
- why: the refusal of a data location under `/mnt` applies to every command but only `tq add` has a scenario, and its THEN says only "prints an error", so it is undecided whether it follows failure-reporting's one line starting `tq: `; add a `tq list` variant and state the format (or move the requirement into failure-reporting)
- added: 2026-11-27

### B-57 task-priority's Purpose names reminders, which no spec defines
- kind: spec
- trigger: the next change that edits the `task-priority` spec, or with B-07 (notifications), whichever comes first
- origin: spec-review 2026-11-27 (F-15, stale purpose)
- why: the Purpose says priority is kept "so later views and reminders can use it"; only the task list uses it; replace with "the task list", or keep "reminders" if B-07 defines them
- added: 2026-11-27

### B-58 Say which instant a repeated local time means (the autumn daylight-saving overlap)
- kind: spec
- trigger: the next change that edits due-time resolution or "Display times in local time", or with B-01, whichever comes first
- origin: spec review of settle-add-and-due-behavior, 2026-11-27 (F-14, coverage gap)
- why: settle-add-and-due-behavior specifies the spring gap (a skipped time moves forward) but not the autumn overlap: `2027-10-31 02:30` in Europe/Berlin happens twice, and no scenario says whether the first or the second instant is stored; decide, then add a requirement and a scenario
- added: 2026-11-27

### B-59 The version number lives in one configuration file and is substituted everywhere
- kind: tooling
- trigger: the next change that bumps the version or adds a place that names it, whichever comes first
- origin: the user, during the BUILD of settle-add-and-due-behavior, 2026-11-27
- why: the user: "specific current version number must be configured in a single place in the repo (make a config file for values like that) and substituted across the repo (in tq sources, in the tests of all kinds, in the documentation)"; today `0.1.0` is written in `pyproject.toml` (with `uv.lock` derived from it), and settle-add-and-due-behavior adds `tq --version`, which reads the installed package's metadata, but its spec scenario and Gherkin ("Version shown" in `program-help`, `tests/features/program_help.feature`) and its design name `0.1.0` literally, as does the README usage line for `tq --version`; make one config file for values like this (the version first), have `pyproject.toml`, the source, every test layer and the docs take it from there (a generated or checked copy where a file cannot read it), and add a test that no other file names the version literally
- added: 2026-11-27

### B-60 Decide whether the prompt audit gets its own agent and skills
- kind: decision
- trigger: retro R-03, or the next change that edits the prompt-audit step of the `change-lifecycle` skill, whichever comes first
- origin: the user, during the VERIFY of settle-add-and-due-behavior, 2026-11-27
- why: the user: "evaluate the need to create a specializad agent and skills for prompt-audit which is currently run by a general purpose agent"; today the lifecycle's VERIFY starts a general-purpose agent on opus / high and spells out its whole brief in the skill (read-only, diff-first, findings format, work record), so the brief is retyped per run, its tools are not limited by a definition, it has no roster row or retro rules, and its checks (contradictions, steps an agent cannot follow, project terms in core files, formats against their tests) live in no skill; weigh a `prompt-auditor` agent (read-only tools, a tier in the roster) and a `prompt-audit` checklist skill against the current setup, using the cost and findings of the prompt-audit runs in the ledger (settle-add-and-due-behavior's included), and record the choice (an ADR if it changes ADR-17's team core)
- added: 2026-11-27

### B-61 Polish the command-line wording that settle-add-and-due-behavior moved or touched
- kind: spec
- trigger: the next change that edits a hint in `render.py`, the top-level dispatch in `cli/__init__.py`, or the `add` options
- origin: UX review and QA run R-12 of settle-add-and-due-behavior, 2026-11-27
- why: ADR-16 rule 5 keeps wording changes out of a move, so these wait for a spec change: (1) with several IDs, `done`'s restore hint glues the sentence's full stop to the command (`tq restore 1.` is not a task ID) and gives one restore per task, though `restore` takes several; one hint `Restore them first with: tq restore 1 2` reads better; (2) `add`'s "give a time" example is an option fragment (`--due today 17:00`) while `when`'s is a whole command, and it shows for `--due 2026-11-24` too; (3) `tq --versoin` or `tq -V` gets "unknown command", calling an option a command; (4) QA saw `tq --version x` and `tq --version --help` print the version, and `13 pm` or `0 am` get "is not a real date and time" without the accepted forms (QA also saw `-p=high` accepted, which the fixes pass of the same change now refuses); (5) the UX rerun: `-phigh` and `-p=high` are now refused with the title hint only, so add a second line such as `tq add: for a priority, write -p high (with a space).`, built in `render`, with a scenario; (6) the architecture rerun: reading `add`'s arguments is split between `cli/parsers.py` and `cli/capture.py` (`_parse_add_arguments`, `_short_option_lookalike`); move both to `parsers.py` as `read_add_arguments`, next to `read_when_words`, with no behavior change, and cover `add x --priority -hot`, which the tests skip; decide each, then specify it
- added: 2026-11-27

### B-62 One way to add a task in the service
- kind: code
- trigger: the next change that edits adding a task in `service/tasks.py` (B-01 or a new `add` option), whichever comes first
- origin: architecture review and code review of settle-add-and-due-behavior, 2026-11-27
- why: `add_command` now calls `check_new_task` and then `TaskService.store_new_task`, so `TaskService.add_task` has no caller under `src/` and survives for 34 test calls; a later change to adding a task has to keep both paths in step, and a test of `add_task` does not show what users get; remove it and point its tests at the two steps (test engineer first), or record why it stays
- added: 2026-11-27

### B-63 Five minor points from the fixes-pass code review of settle-add-and-due-behavior
- kind: code
- trigger: the next change that edits `domain/due/resolve.py`, `cli/capture.py`'s argument reading (with B-61), or `tests/unit/test_architecture_rules.py`, whichever comes first
- origin: code review rerun of settle-add-and-due-behavior, 2026-11-27 (second-round findings, sent to G2 as they were)
- why: (1) the "is in the past or now" sentence is built in two places with two date forms: `_at` writes `0001-01-01 00:30`, `require_future` writes `DISPLAY_FORMAT`, which shows year 999 as `999-01-01`; one `_past_error(moment)` helper for both, a `0999-01-01 09:00` case, and the design's "as typed" corrected; (2) `_short_option_lookalike` skips the word after `-p`, but no test can tell the skip from its removal (mutation `is_value_of_priority = False` survives): pin `add call -p -hot` or remove the skip; (3) the fitness checker's bare-`--` pattern misses a quoted `'--'` or `(--)`: use `(?<![\w-])--(?![\w-])` with those samples; (4) `run_probe` in the start-up fitness test discards the child's stderr when it crashes: assert the return code with stderr first; (5) `tests/unit/test_qa_files.py` writes the archive match twice (`_is_archived`, `_status_problems`): use one
- added: 2026-11-27

### B-64 Route every read of external persistent data through storage, in dedicated classes
- kind: decision
- trigger: the next change (the user put it first, at the G2 of settle-add-and-due-behavior)
- origin: the user's decision 1 at the G2 of settle-add-and-due-behavior, 2026-11-27
- why: the user: "reading environment, tz database, etc. should also go through the storage layer, having dedicated classes for that, so we do not springle persistant external data access all over the code"; today `cli/__init__.py` reads `os.environ` for the TZ warning, `cli/time_zone.py` reads the system zone database and checks paths, and `cli/parsers.py`'s `installed_version()` reads the package metadata, while `storage/paths.py` already reads `XDG_DATA_HOME`; this replaces the architecture review's proposal (F-02) to clarify ADR-04 so that `cli` may read process configuration, which the user declined; run `/architect decide` for a record that amends or supersedes ADR-04 (what counts as external persistent data: environment variables, the zone database, package metadata, later B-59's configuration file), then move those reads into storage classes test-first, with a fitness test that no module outside `tq.storage` reads `os.environ`, `zoneinfo`, `importlib.metadata` or the file system; the start-up import test (RK-01) must keep passing
- added: 2026-11-27

## Done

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

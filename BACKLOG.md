# Backlog

Everything deferred lives here, so nothing exists only in a conversation. This is
work to do later, not rules (those are in `CLAUDE.md` and `.claude/rules/`) and
not work in progress (that is an OpenSpec change).

- Every open item has a **trigger**: the moment it should be picked up, never
  "someday". An item whose trigger never fires is dropped, with one line saying why.
- Kinds: `spec`, `code`, `tooling`, `decision`, `feature`, `data`.
- IDs are never reused. Closing an item moves its block to Done with
  `closed: change <archived-change-name>` or `closed: dropped: <reason>`.
- Code comments that defer work are written `TODO(B-nn)` and name an open item.
- `tests/unit/test_backlog.py` checks this format.

## Open

### B-01 Split task-capture into capture and a due-expression capability
- kind: spec
- trigger: before adding or changing any due-time form
- origin: spec-review 2026-11-24 (cohesion)
- why: 14 of its 22 requirements are due-expression grammar, shared with `tq when`; a grammar change edits the 320-line add spec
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

### B-17 `cli/__init__.py` is at the module size limit again
- kind: code
- trigger: before adding another command to the CLI
- origin: add-done-and-rm, which took it to 197 lines of the 200 allowed
- why: the handlers for done, rm and restore share one helper but the file holds every command; the next command needs the handlers split into their own module (exit codes would move out first to avoid a circular import)
- added: 2026-11-25

### B-18 Fix the traceback family found by the QA runs
- kind: code
- trigger: next change (add-qa-engineer defers D-01, D-02, D-03 and D-07 to it)
- origin: QA exploration 2026-11-25, logged by the first QA run
- why: a task ID beyond 64 bits, more than about 32000 IDs, a read-only data directory and a corrupt database file each end in a Python traceback instead of a one-line message (D-01, D-02, D-03, D-07); a handler for database errors that are not TqError, and a check on ID size, would cover them; D-08 (closed output pipe) fits the same change; the first architecture audit (H-01) adds that a write lock held past the 5-second timeout also ends in a traceback (reproduced in a throwaway data directory, not yet in `qa/DEFECTS.md`) and that creating the data directory can raise `OSError`; the audit traces all of it to storage documenting `sqlite3` exceptions that `cli` may not catch, so decide first, with `/architect decide`, that storage translates its failures into a `TqError` subclass; the ID-size problem (D-01) is a separate check in the domain
- added: 2026-11-25

### B-19 Fix the smaller QA findings D-04 to D-06
- kind: code
- trigger: with B-21, in the next change that touches add or due (moved out of fix-database-errors, 2026-11-26)
- origin: first QA run, 2026-11-26
- why: the last day of year 9999 is called "not a real date" (D-04); a due value starting with a dash is reported as missing (D-05); `list --don` and `add --pri` are accepted as abbreviations although the specs list only the full options (D-06); also D-10: an ID longer than 4300 digits gets an unclear usage error (Python's digit limit on reading numbers), deferred here at the G2 of fix-database-errors
- added: 2026-11-26

### B-20 Close the QA runner's gaps
- kind: tooling
- trigger: when a QA run needs one of them
- origin: first QA run, 2026-11-26
- why: the runner cannot yet set up an empty database file, a database from a newer version, left-over WAL files, a directory where the file should be, or a data path under /mnt; cannot change the time zone partway through a scenario; cannot interrupt or kill a command; and `@stdin` cannot carry a tab, a control character or a whitespace-only line
- added: 2026-11-26

### B-21 Decide on the QA observations
- kind: decision
- trigger: before the next change that touches add, due or the specs of task-capture
- origin: first QA run, 2026-11-26
- why: seven behaviors that are not defects but are undocumented or surprising: a time inside a daylight-saving gap silently moves forward; an unknown TZ silently means UTC; a repeated -p or --due keeps the last value; `5 pm` and `5:30 pm` (with a space) are refused, and the `5:30 pm` error talks about putting the title first even for `when`; a title starting with a dash works without `--`; tabs in titles are stored raw; `tq` alone prints only a usage line and there is no --version; ADR-16 (accepted with fix-database-errors) also moves the existing `restore`, `--due today 17:00` and title-first hints out of `domain` and `service` into `cli` in this change, with the fitness tests that no module outside `cli` imports `COMMAND_NAME` and that no raised string names an option
- added: 2026-11-26

### B-22 Turn the remaining design rules into fitness tests
- kind: tooling
- trigger: with B-18, which touches the same boundary
- origin: architecture audit H-01 (fitness-gap)
- why: rules that no test checks: the service imports no `sqlite3` or `os`; no module outside `cli` prints, reads input or exits; the clock is read only in `cli`; every migration step only adds and `len(_MIGRATIONS) == SCHEMA_VERSION - 1`; every domain dataclass is frozen; no abstract base or `Protocol`; all of these pass today
- added: 2026-11-26

### B-23 Plan one split for `cli`, `service` and `task_store`
- kind: code
- trigger: before adding another user action (B-15, B-16 or B-07 would each add a handler, a service method and a store method), or as the first task of the B-21 change, whichever comes first: `cli/__init__.py` is at 200 of 200 lines and ADR-16 sends the command hints there (architect review of fix-database-errors)
- origin: architecture audit H-01 (structural-risk, cohesion); extends B-17
- why: `cli/__init__.py` is at 98% of the size limit, `service.py` at 91% and `task_store.py` at 85%; `service.py` also holds `check_due_text` (pure due-text logic that only uses the domain) and `open_task_service` (the composition root); split by job in one change, not one file at a time under pressure
- added: 2026-11-26

### B-24 Decide where user-facing error wording lives
- kind: decision
- trigger: with B-21 or B-18, whichever comes first
- origin: architecture audit H-01 (undocumented decision)
- why: domain errors carry the full sentence, including command-line wording such as `--due today 17:00` and `tq restore N`, written where the error is raised, which cannot know the command; this is why the `5:30 pm` hint is wrong for `tq when` (B-21); the choice is between keeping that and having errors carry data with the wording added in `cli` or `render`, and it needs an ADR
- added: 2026-11-26

### B-25 Correct the README Architecture prose
- kind: code
- trigger: the next change that edits the README Architecture section, or the next audit
- origin: architecture audit H-01 (stale documentation)
- why: the sentence on dependencies leaves out `render` (it should read `cli` -> `render`, `service`, `domain`; `service` -> `storage`, `domain`; `storage` -> `domain`), and the `errors.py` line says it holds every `TqError` subclass although `DataDirectoryError` and `DatabaseVersionError` live in storage
- added: 2026-11-26

### B-26 Put `scripts/` under the coverage gate
- kind: tooling
- trigger: the next change that edits `pyproject.toml`'s coverage settings, or Stage 2 (B-27), whichever comes first
- origin: code review of add-team-lifecycle (seen in passing)
- why: `[tool.coverage.run]` measures only `tq`, so the helper scripts (`agent_costs.py`, `qa_run.py`, `architecture_candidates.py` and their libraries) can lose tests without any gate failing; the review found two untested paths in new script code that way
- added: 2026-11-26

### B-27 Stage 2 of the agent team: a project profile and reusable skills
- kind: tooling
- trigger: after add-team-lifecycle is archived and one change has gone through `/deliver`
- origin: add-team-lifecycle (staged plan approved on 2026-11-26)
- why: the agents and commands still name `tq`, its paths and scripts; moving those facts into one project profile file makes the team reusable on another project; the skills to write are spec-writing, tdd-red-green, mutation-spot-check, review-checklist, cli-ux-heuristics, exploratory-charters and defect-writing, adr-writing and fitness-tests, docs-sync, retro-escapes; existing agents move onto the shared findings format
- added: 2026-11-26

### B-28 Stage 3 of the agent team: engineer, test engineer and UX reviewer agents
- kind: tooling
- trigger: after Stage 2 (B-27) is archived
- origin: add-team-lifecycle (staged plan approved on 2026-11-26)
- why: the Lead still builds; a test engineer that sees only the spec and an engineer that cannot edit tests make "never edit a scenario to make a test pass" structural, keep the Lead's context small and move the high-volume work to sonnet / medium; a UX reviewer runs when user-visible text changes (B-21, B-24 show the need); builder escalation after two red loops starts here
- added: 2026-11-26

## Done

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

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
- why: the runner cannot yet set up an empty database file, a database from a newer version, left-over WAL files, a directory where the file should be, or a data path under /mnt; cannot change the time zone partway through a scenario; cannot interrupt or kill a command; and `@stdin` cannot carry a tab, a control character or a whitespace-only line; also, from the QA smoke run of add-team-profile: `--explore` prints nothing (exit 0) when a scratch heading is not `## QA-nnn title [tags]` (say "no scenarios found"), and the QA engineer cannot list the scenario files (name them in `qa/README.md` or let the runner print them); from R-05 (gate-script-coverage): `@env` applies to the whole scenario, commands before its line included, and the last line for a name wins, which `qa/README.md` does not say; so the charter's "Travel" session and the spec scenario "Due time keeps its meaning when the time zone changes" cannot be scripted (document the scope, or add a per-command form)
- added: 2026-11-26

### B-21 Decide on the QA observations
- kind: decision
- trigger: before the next change that touches add, due or the specs of task-capture
- origin: first QA run, 2026-11-26
- why: seven behaviors that are not defects but are undocumented or surprising: a time inside a daylight-saving gap silently moves forward; an unknown TZ silently means UTC; a repeated -p or --due keeps the last value; `5 pm` and `5:30 pm` (with a space) are refused, and the `5:30 pm` error talks about putting the title first even for `when`; a title starting with a dash works without `--`; tabs in titles are stored raw; `tq` alone prints only a usage line and there is no --version; ADR-16 (accepted with fix-database-errors) also moves the existing `restore`, `--due today 17:00` and title-first hints out of `domain` and `service` into `cli` in this change, with the fitness tests that no module outside `cli` imports `COMMAND_NAME` and that no raised string names an option; QA R-09 (split-cli-service-store) also saw that with a corrupt database `tq add --due blah` reports the due error (the database is never opened) while `tq add x` reports the database error, an order no spec states
- added: 2026-11-26

### B-29 Architecture skills for the solution architect: ATAM, ADD, C4, Views and Beyond, effort estimation, risk assessment
- kind: tooling
- trigger: the change after the turn-around change for B-39 (reordered by the user on 2026-11-27 after retro R-02: the turn-around work goes first; B-41 moved into that change, which has its own prompt audit)
- origin: user request, 2026-11-27
- why: the architect reviews conformance and drafts ADRs but has no written method for evaluating trade-offs against quality drivers (ATAM), designing from drivers (ADD), describing structure at fixed zoom levels (C4) or by views with their rationale (Views and Beyond), estimating a change's effort (the G1 brief's Size is a guess today) or keeping a risk register with likelihood, impact and mitigation; each becomes a core skill under ADR-17 (no project facts, no tools), loaded through the architect's `skills:` list and, for estimation and risk, by the Lead at PROPOSE; check first whether the user-level `arch-docs` skill and `architecture-writer` agent already cover part of it, and reuse rather than copy; the prompt audit applies (a skill edit counts as an agent edit); decided at retro R-02: load the method skills only for `audit` and `decide`, not for `review`, so a routine review does not grow
- added: 2026-11-27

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

### B-37 Keep the gate and fitness tests out of the test engineer's reach, or make their changes visible
- kind: decision
- trigger: the lifecycle change for B-39, the next change (reordered by the user on 2026-11-27 after retro R-02: the turn-around work goes first)
- origin: code review of add-builder-agents (seen in passing), 2026-11-27
- why: ADR-19 reserves the guard and gate scripts to the Lead, but the tests that police the lanes, the coverage floor and the size limits sit in the test engineer's lane; a maker could loosen them within its own lane, and the fingerprint would not notice; choose between protecting them in `test-write` (the Lead then writes fitness tests itself) and listing every maker change to them in G2; decide the same for lifecycle tooling inside the software engineer's lane (`scripts/architecture_candidates.py`, `scripts/qa_lib/`), which decides whether a review or QA runs (second code review, seen in passing); decided at retro R-02: make them visible, not protected: the Lead lists every maker edit to these tests and tools in the G2 report, because protecting them would move that writing to the Lead, the costliest role
- added: 2026-11-27

### B-38 The maker fingerprint does not cover ignored paths such as the virtual environment
- kind: tooling
- trigger: the lifecycle change for B-39, the next change (reordered by the user on 2026-11-27 after retro R-02: the turn-around work goes first)
- origin: code review of add-builder-agents (second pass, hypothesis), 2026-11-27
- why: the Lead's fingerprint lists files with `git ls-files -co --exclude-standard`, so ignored paths are not seen; maker code run by the tests could drop a `.pth` file or `sitecustomize.py` into `.venv/` and change the Lead's own gate runs unseen; options: hash the installed packages' file list (`uv pip freeze` plus the `.pth` files), or rebuild the environment with `uv sync` before the Lead's gate run; decided at retro R-02: add the `.pth`, `sitecustomize.py` and `usercustomize.py` files under `.venv/` to the fingerprint
- added: 2026-11-27

### B-39 Shorten a change's turn-around: delegation, parallel work and other optimizations
- kind: decision
- trigger: the next change, with B-37, B-38, B-41 and B-43 (reordered by the user on 2026-11-27 after retro R-02: the turn-around work goes first)
- origin: user request during add-work-records, 2026-11-27
- why: explore how to cut a change's wall-clock time, and its cost where possible, without losing the quality of what is delivered; seen in add-work-records: the BUILD runs strictly one maker at a time, although task groups 1 and 2 were independent; the Lead cannot edit its own files while a maker runs, because any edit outside the maker's lane changes the fingerprint; three of the four test-engineer runs went back once for design gaps (unstated signatures, labels, output format) that a tighter design or a design check before BUILD might have caught; the prompt audit, code review and QA wait for each other; options to weigh include parallel task groups in separate lanes or worktrees, a lane-scoped fingerprint, a short design review before BUILD, batching small task groups, and running independent VERIFY checks together; the work records (B-30) and the cost ledger give the before-and-after evidence; retro R-02 narrowed it to: one gate command that runs the gates in parallel and prints a short summary, merging small task groups, checking signatures and output formats in the design before BUILD, and scoping the fixes-pass review to the fix diff
- added: 2026-11-27

### B-40 One place to describe the repository's structure: merge the profile's paths with `STRUCTURE.md`
- kind: decision
- trigger: the next change that edits `docs/team/profile.md`'s Paths or `STRUCTURE.md` (add-work-records edited both); B-23 (split-cli-service-store) moved modules without editing either, so it was kept separate at that change's G1 (2026-11-27)
- origin: user request during add-work-records, 2026-11-27
- why: `docs/team/profile.md` (Paths, Scripts) and `STRUCTURE.md` both describe where things live, so every new file is described twice and they can drift (add-work-records had to add the work records and the cost script to both); the user likes the `STRUCTURE.md` format and wants one source; keep ADR-17's split: the reusable team core names no project facts and reads them through the profile, so the merged source must still give the agents named keys (source, tests, specs, user-visible text, guard and gate scripts, scripts by role) that `tests/unit/test_team_profile.py` and the maker guard can check; options include the profile pointing into `STRUCTURE.md` by named anchors, `STRUCTURE.md` carrying the named keys itself and the profile keeping only product, gates and safety, or one generated from the other; decide with `/architect decide` (it changes ADR-17's adapter), then fold the test of each into one
- added: 2026-11-27

### B-41 Reviews start from the diff and widen only as needed
- kind: tooling
- trigger: with B-39, the next change (reordered by the user on 2026-11-27 after retro R-02: the turn-around work goes first; folded in with B-29 at R-02 first)
- origin: user request during add-work-records, 2026-11-27
- why: a review should work like a pull-request review of an engineer's work: start from the diff and read further only where a hunk needs it, which keeps reviews focused, shorter and cheaper; in add-work-records the code reviewer was given the diff but read six whole modules and the `/deliver` command "in full" (878,028 tokens, $1.01, the first pass); check the code reviewer's efficiency on the ledger and work records, then give it, and the reviewers of other artifacts (spec reviewer on delta specs, UX reviewer, solution architect's `review`, the prompt audit), a diff-first reading rule with a stated reason to widen (a caller, a contract, a test the hunk depends on), and compare cost and findings before and after; related to B-39 (turn-around)
- added: 2026-11-27

### B-42 A failed records write after a successful ledger write leaves harvest half done
- kind: code
- trigger: the next change that edits `scripts/agent_costs.py`'s harvest
- origin: code review of add-work-records (second pass, seen in passing), 2026-11-27
- why: harvest writes the ledger, then the work records; an OSError on the second write (a full disk, a locked file) leaves the ledger updated without the records and ends in a traceback; a rerun repairs it because both merges are idempotent, and the unguarded ledger write predates add-work-records; catch the write errors, say which file was not written, and exit 3
- added: 2026-11-27

### B-43 Makers cannot delete or rename a file in their own lane
- kind: tooling
- trigger: with B-39, the next change (reordered by the user on 2026-11-27 after retro R-02: the turn-around work goes first), or the next change that moves or removes a file in the source, scripts or tests lane, whichever comes first
- origin: BUILD of split-cli-service-store, 2026-11-27
- why: the maker guard refuses `git mv` and `rm` for both makers, so the software engineer could write `src/tq/service/tasks.py` but not remove `src/tq/service.py`; the Lead may not write the source lane and must not do what a hook refused, so the user removed it by hand; allow `git mv` and `git rm` (or `rm`) when every path named is inside the running maker's lane, with tests in `tests/unit/test_guard_makers.py`, and say in the lifecycle how a move is fingerprinted (a removed file shows in the fresh list)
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

## Done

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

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

### B-04 Permission rule for `tq add` and a formatter hook
- kind: decision
- trigger: when you want any session unable to write the real database unasked
- origin: housekeeping exploration 2026-11-24
- why: the CLAUDE.md safety rule is advisory; only a permission rule enforces it, and a hook would keep formatting from drifting
- added: 2026-11-24

### B-07 Terminal notifications: prompt hook and `tq watch`
- kind: feature
- trigger: after B-06
- origin: first exploration of the stack, deferred
- why: the original requirement was notifications on the terminal; the `announced_utc` column is already reserved for it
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

### B-10 Run `/doctor prompt-audit` on the spec-review agent, its command and the CLAUDE.md edits
- kind: tooling
- trigger: next edit to those files
- origin: add-spec-review-agent tasks
- why: it is a slash command only you can run; a grep for emphasis words was the stand-in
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

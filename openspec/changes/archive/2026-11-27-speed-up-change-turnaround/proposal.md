# Proposal

## Why

A change costs about $14 and takes about 27 minutes from G1 to G2 (split-cli-service-store,
retro R-02). The Lead is the largest part: about $9.4 per change before the context trim
(B-44) and an estimated $7.4 after it. Every one of its ~116 calls re-reads its whole
context, which starts at 42,000 tokens and grows by about 125,000 during a change. The code
reviewer (~$1.85, two passes) and the solution architect (~$0.6 to $1.2) come next. The
makers, QA and UX together cost less than the code reviewer alone.

The evidence says where the time and money go:

- **The Lead's serial work.** About 10 of the 27 minutes are the Lead alone between BUILD and
  VERIFY: running seven gates one by one, and listing, hashing, snapshotting and re-hashing
  the other lane around every maker run. Each step is a Lead call that re-reads the whole
  context, and gate output stays in the context for the rest of the change.
- **Maker bounces.** In add-work-records 3 of 4 test-engineer groups went back once, with 9
  spec-doubts about signatures, labels and output formats the design had not stated. Each
  bounce costs a maker run, several Lead calls and wall-clock time.
- **Reviews read more than the change.** The code reviewer read six whole modules and a
  command "in full" for its first pass ($1.01). Its fixes pass costs as much as the first
  pass ($0.92 and $0.92) although its diff is much smaller. The architect's `review` reads
  every accepted ADR and every module it cites. One finding was reported by both.
- **The Lead reads raw files at PROPOSE that stay in its context.** About 20,000 tokens of
  whole modules and archived changes, read in the first 45 calls, were re-read on the next
  ~90.
- **A refactoring stops for the user.** The maker guard refuses `git mv` and `git rm`, so in
  split-cli-service-store the user had to delete a moved file by hand (B-43).

The user also wants the team built as a reusable core, step by step, with what it learns
recorded so that another project reproduces it. Two lessons already found are recorded in
no core file: start each change in a fresh Lead session (R-02), and measure and trim the
Lead's fixed context (B-44, 106,000 to 42,363 tokens on the first call).

The user reordered the backlog on 2026-11-27: this change goes first, before B-29.

## What Changes

- **One gate command (B-39).** A new script runs every gate, in parallel where they are
  independent, and prints one line per gate with its exact counts (tests passed, failed and
  skipped; coverage) and its time. A failing gate also prints the tail of its output; the
  full output goes to a file. The Lead runs it instead of seven commands, and the makers may
  run it too. It is a gate script, so only the Lead writes it (ADR-19).
- **One fingerprint command (B-39, B-38).** A new script does the Lead's other-lane check
  around a maker run: `save` lists, hashes and snapshots everything outside the maker's lane,
  `check` compares a fresh listing, and `restore` puts the snapshot back. It also covers
  Python's start-up files in the virtual environment (`.pth`, `sitecustomize.py`,
  `usercustomize.py`), which the git listing misses (B-38). It is a guard script, so only the
  Lead writes it.
- **One review-diff command (B-39).** A new script writes the change's diff for the reviewers
  (tracked and new files, without `openspec/changes`), saves a snapshot of what was reviewed,
  and later writes only the diff since that snapshot. The code reviewer's fixes pass gets
  just that fix diff and the findings it fixes.
- **Design before BUILD (B-39).** The design must give, for every new public function,
  command or report, its signature or exact output text, labels and order. The Lead checks
  this before starting the first maker, and task groups that the same maker would build in
  the same files are merged.
- **Reviews start from the diff (B-41).** A new core skill tells every reviewer (code,
  architecture `review`, spec, UX, and the prompt audit's brief) to read the diff in full,
  then go further only with a stated reason (a caller, a contract the hunk implements, a test
  it depends on), and to list where it widened. The code reviewer and the architect get
  separate remits for rule findings, so one finding is not reported twice.
- **The Lead keeps summaries, not raw files (B-39).** At PROPOSE the Lead reads in full only
  the files the change will edit; for wider questions it uses a read-only search agent that
  returns a conclusion. Each change starts in a fresh Lead session.
- **Makers can move and delete files in their own lane (B-43).** `git mv` and `git rm` are
  allowed when every path is inside the running maker's lane; the fingerprint shows a removed
  file in the fresh listing.
- **Maker edits to gate tests and lifecycle tools are listed at G2 (B-37).** The profile names
  these paths; the acceptance report lists every maker edit to them, as decided at R-02
  ("visible, not protected").
- **A lessons record in the team core.** Every lesson, best practice and workflow correction
  is recorded with its evidence, where it is applied, and its status (applied, on trial until
  a named retro, or retired). The retro adds and reviews entries. The record is seeded with
  the lessons so far, including the fresh session per change and the context trim, and with
  this change's practices as trials. How it is shaped is the subject of the decision draft
  (see Impact).
- **The cost report shows the Lead's fixed context.** `agent_costs.py report --run <id>` also
  prints the first call's context size, so the trim can be checked on any project.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` does not change, so the change sets `skip_specs: true`.

## Assumptions

- The savings are estimates from one change (split-cli-service-store), adjusted for the trim:
  about $2 to $3 per change and a noticeably shorter G1-to-G2 time. This change is built
  mostly with the old procedure, because its tools do not exist until it is built, so the
  before-and-after comparison is the next change, measured at retro R-03. The new practices
  enter the lessons record as trials until then.
- Quality does not drop: no check is removed. Reviews still widen where a hunk needs it; the
  fixes pass still runs and may widen; the gate command reports exact counts as before; the
  fingerprint covers more than before.
- Parallel task groups in separate worktrees and a lane-scoped fingerprint stay out: R-02
  narrowed B-39 to the four items above, and they would change ADR-19's lane check.
- The prompt audit stays a general-purpose run on opus / high, as at R-02; only its brief
  changes (diff-first).
- The Lead's fixed-context trim stays in the user's personal `.claude/settings.local.json`;
  the lessons record says how to reproduce and measure it, and the cost report measures it.
  Project settings are not changed.

## Impact

- New:
  - `scripts/run_gates.py` and `scripts/lane_fingerprint.py` (guard and gate scripts, written
    by the Lead under ADR-19);
  - `scripts/review_diff.py` (lifecycle tooling, software engineer);
  - a core skill for diff-first reading;
  - the lessons record and its format test;
  - unit tests for each script.
- Changed:
  - `scripts/guard_makers.py` (per-lane `git mv` and `git rm`; the new protected scripts;
    makers may run the gate command) and the two maker agents' hook lines;
  - `scripts/agent_costs.py` (`report --run` prints the first call's context);
  - the agents `code-reviewer`, `solution-architect`, `spec-reviewer` and `ux-reviewer` (the
    new skill and their reading sections);
  - the `change-lifecycle` skill (PROPOSE reading, design check, task-group sizing, the three
    commands, fixes-pass scope, the G2 list of watched edits, the prompt-audit brief, LEARN
    keeps the lessons record);
  - `.claude/commands/deliver.md` and `architect.md` (allowed scripts, diff-first `review`);
  - `openspec/config.yaml` (design and tasks rules);
  - `docs/team/profile.md` (Scripts, the watched paths), `docs/team/roster.md` (Skills table),
    `STRUCTURE.md`, `docs/architecture/README.md`.
- Prompt audit: required, because agent definitions and skills change (ADR-13, ADR-17).
- Decision: ADR-20 is drafted by `/architect decide` for the lessons record. The new scripts
  extend ADR-19's guard and gate scripts and its fingerprint, and the reading rule is a skill
  (ADR-17), so neither needs a new decision.
- Backlog: completes B-37, B-38, B-39, B-41 and B-43. B-29 follows this change. B-40 (one
  structure file) has its trigger fire, because this change edits the profile's Paths and
  `STRUCTURE.md`; it is kept separate, as at split-cli-service-store's G1, because it needs
  its own `/architect decide` on ADR-17's adapter (G1 question).

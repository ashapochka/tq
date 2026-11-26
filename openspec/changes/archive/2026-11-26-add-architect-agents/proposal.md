# Proposal

## Why

The architecture is enforced only where a tool can check it (layer imports, module size, docstrings). The rest of `.claude/rules/architecture.md`, under "Design judgment (no tool checks these)", is judged by nobody, and the reasons behind the decisions are written down nowhere durable: they sit in twelve archived `design.md` files, the rule files and past conversations. Nothing records why `tq` is Python with no runtime dependencies, why removing a task moves it to a bin, or why done and removed are separate timestamps, so a decision cannot be found, questioned or superseded on purpose. A first look also shows a boundary problem no test can see: the storage layer's documented errors are `sqlite3` exceptions, and `cli` is forbidden to import `sqlite3`, so the command line has no way to catch a database error by type. That is a plausible shared cause of defects D-02, D-03 and D-07 (hypothesis, to be checked). Technology choices, such as how notifications should work (B-07), have no routine for comparing options against stated needs.

## What Changes

- A **solution architect** subagent (`.claude/agents/solution-architect.md`, read-only: Read, Grep, Glob) and a command `/architect [review [<change-name> | since <rev>] | audit | decide <question>]`. It has three modes:
  - **review**: conformance of a change or revision range against the accepted ADRs and the rules; findings with the cited ADR or rule, quoted evidence and a proposed fix;
  - **audit**: a health check of the whole application on request, with a rating per dimension and the trend since the last audit;
  - **decide**: drafts an ADR for a question or a finding, with options that always include keeping the current choice.
  Its proposed fixes take one of four forms: a **fitness test** (preferred), a code change through an OpenSpec change, an ADR draft, or a backlog item. It reports and proposes; it never edits files, and it does not review spec wording (spec-reviewer), runtime behavior (QA) or bugs (code review).
- A **stack evaluator** subagent (`.claude/agents/stack-evaluator.md`: Read, Grep, Glob, WebSearch, WebFetch) and a command `/stack <question>`. It compares technologies against the project's stated drivers using sourced evidence and returns a proposed ADR with an options table, a recommendation, and what would change the recommendation. It is separate because web content is untrusted and costs more, and the architect should not carry web tools. Search queries contain only technology names and generic requirements, never project or personal details.
- **Architecture documentation** in `docs/architecture/`:
  - `README.md`: how the log works and the index of decisions (a test keeps the index equal to the files);
  - `drivers.md`: the quality attributes and constraints every evaluation is judged by;
  - `decisions/NN-slug.md`: one ADR per decision (status, date, context, decision, options considered, consequences, supersession links);
  - `health-log.md`: one entry per audit, with a snapshot of the numbers and what came of the findings;
  - `.audited`: the marker of archives covered by the last audit.
- A **back-fill** of 12 ADRs for decisions already taken, each citing where it was recorded. Only alternatives that were recorded are listed; where none were, the ADR says so instead of inventing history. A 13th ADR records this change's own decision.
- `scripts/architecture_candidates.py` (with `scripts/arch_lib/`), the mechanical half, following the `spec_review_candidates.py` pattern: it lists *candidates* for the agent to judge: layer-edge matrix, module-size headroom, functions over 25 lines, abstractions (ABC, `Protocol`, single-method classes), mutable domain value objects, backend exception types named in docstring contracts, ADR cross-references that do not resolve, archives since the last audit, and a **structural trigger** that says whether a change is big enough for a review (a new or removed module under `src/tq`, an added import across layers, a dependency change, a schema version change).
- **Routine and cadence**: `CLAUDE.md` gets one bullet: run `/architect review` before archive when the candidates script reports a structural trigger; run `/architect audit` when you ask. `openspec/config.yaml` gets a proposal rule (say whether the change needs an ADR; check accepted ADRs it would contradict), a design rule (cross-cutting decisions become ADR drafts) and an archive guideline (promote the change's lasting decisions to ADRs; run the trigger check). A short path-scoped rule file for the ADR format. `.claude/rules/architecture.md` points at the ADR log.
- **Tests** for the candidate script's checks and trigger logic, and for the documentation formats (ADR fields, statuses, supersession links, index equals files, `ADR-nn` references resolve, health-log headings).
- Out of scope: fixing any finding (the first audit's findings become backlog items or later changes), new fitness tests for the remaining design rules (backlog), diagrams and long-form architecture reports (the user-level `architecture-writer` agent stays an on-demand tool), a CI setup, any change to product code, specs or the database.

## Capabilities

### New Capabilities
<!-- None: tooling and process only. The change sets skip_specs: true. -->

### Modified Capabilities
<!-- None. -->

## Impact

- New: `.claude/agents/solution-architect.md`, `.claude/agents/stack-evaluator.md`, `.claude/commands/architect.md`, `.claude/commands/stack.md`, `.claude/rules/adr.md`, `docs/architecture/` (README, drivers, 13 ADRs, health log, marker), `scripts/architecture_candidates.py`, `scripts/arch_lib/`, unit tests under `tests/unit/`.
- Edited: `CLAUDE.md` (one bullet, two lines), `openspec/config.yaml` (proposal, design and tasks rules, archive guidance), `.claude/rules/architecture.md` (a pointer), `BACKLOG.md` (one new item for the remaining design rules).
- Backlog: B-18 and B-17 are the likely first findings of the first audit; B-07 is the stack evaluator's first real question. This change completes no item. B-13 (save spec-review reports) is related but separate.
- No product code, no specs, no dependencies, no database change, no settings or hook change.

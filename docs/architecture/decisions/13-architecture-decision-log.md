# ADR-13 Architecture decisions are recorded as ADRs and reviewed by advisory agents
- status: accepted
- date: 2026-11-26
- origin: add-architect-agents

## Context

The reasons behind decisions sat in twelve archived `design.md` files, rule files
and conversations, and no tool checks the design-judgment rules in
`.claude/rules/architecture.md`.

## Decision

Cross-cutting decisions are written as ADRs in `docs/architecture/decisions/`, with
a decision log, a drivers file and a health log beside them. A `solution-architect`
agent reviews conformance, audits architectural health on request and drafts ADRs; a
separate `stack-evaluator` agent compares technologies with web evidence. Both are
advisory and read-only, and the main session writes files after the user decides. A
review runs when the candidates script reports a structural trigger; an audit runs
on request. The twelve earlier decisions were back-filled from what was recorded.

## Options considered

| Option | Why not |
|---|---|
| One agent with web tools | Different tools, failure modes and cadence; the architect should not carry web tools |
| Leave decisions in each change's `design.md` | None of them is cross-cutting, and a changed decision is invisible |
| Start the log empty and record only new decisions | The reversal of `rm` from deletion to a bin and schema version 3 are the cases the log is for |
| Agents that write ADR files through a hook | Decisions are the user's; the main session writes after they decide |

## Consequences

- A rule that carries a decision cites it as `(ADR-nn)`, and a test fails on a
  reference to a record that does not exist.
- The first findings of an audit become backlog items, not fixes made by the agent.
- Two more agent definitions need prompt audits when they change.

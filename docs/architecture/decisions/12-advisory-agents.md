# ADR-12 Review and QA agents are advisory, and QA is black-box
- status: accepted
- date: 2026-11-25
- origin: add-spec-review-agent, add-qa-engineer

## Context

Tests written by the same side that wrote the code check what was expected. A
fresh-context reviewer and an outside tester find different defects, and agents
that can edit freely could change the thing they are judging.

## Decision

The spec reviewer and the QA engineer are subagents that report; fixes go through
a normal OpenSpec change that starts with a failing test, and their findings are
proposals only. Scripts do what is mechanical and the agent judges the candidates.
The spec reviewer is read-only (Read, Grep, Glob). The QA engineer tests the
installed command as a user would, does not read `src/` or `tests/`, runs `tq` only
through a sandboxed runner that gives every scenario a fresh data directory, and may
write only under `qa/`, enforced by hooks. Real-database safety is a project hook
that asks before any `tq` command runs without a throwaway data directory.

## Options considered

| Option | Why not |
|---|---|
| Advice in `CLAUDE.md` only for real-database safety | Advisory text cannot stop a command, and the stakes rose once an agent runs commands (add-qa-engineer) |
| A QA engineer that reads the source | Its value is testing behavior from the outside, without the author's assumptions |

## Consequences

- An open crash defect that is not deferred blocks archive.
- The runner cannot control the clock of the real binary, so QA uses relative times.
- The project hook is a safety net for accidents, not a security boundary.
- 2026-11-28 (add-workflow-script, the user's request, L-41): the QA agent's Bash also allows
  one read-only search command (`scripts/guard_search.py`), the same as the makers'. The
  black-box rule stays an instruction: QA never searches or reads the source or the tests.

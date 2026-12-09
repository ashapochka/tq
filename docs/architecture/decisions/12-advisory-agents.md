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

Note, 2026-11-29 (fix-red-ids-and-qa-commands, L-45): the hook no longer asks for such a
command. It rewrites the command to export `XDG_DATA_HOME` to a test data home
(`~/.local/share/tq-test`). It asks only when a command may reach the real data anyway: it
clears the environment, or sets `XDG_DATA_HOME` to the real, an empty or a relative value,
or unsets it. Real-database safety stays a project hook.

Note, later on 2026-11-29 (L-47): the user turned the project hook off after it asked again.
Real-database safety is now the rule in `CLAUDE.md` alone: every command that runs `tq`
names an absolute data home. The QA and maker hooks are unchanged.

Note, 2026-11-30 (delete-real-data-guard, B-91): the unhooked guard's code is deleted: the
`real-database` mode of `scripts/claude_guard.py` and the modules that read a command for
it. The guard now asks for any mode it does not know.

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
- 2026-12-02 (speed-up-qa, ADR-28): the runner now shifts the clock of its own install of
  `tq` (a start-up shim, never the user's install), so scenarios let time pass with
  `@advance`; the consequence "QA uses relative times" holds for every scenario outside the
  small real-clock slow set. QA still runs the installed command as a user would.
- 2026-12-09 (qa-exact-clock, ADR-43): scenarios outside the real-clock slow set may also pin
  the runner's install to an exact local instant with `@clock`, so QA is no longer limited to
  relative times. The black-box decision is unchanged.

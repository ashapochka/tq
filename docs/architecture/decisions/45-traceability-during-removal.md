# ADR-45 The traceability gate skips a main-spec scenario whose requirement a checked live change removes
- status: accepted
- date: 2026-12-11
- origin: accept-dotted-year-dates

## Context

- ADR-18 (rule 1, unchanged from ADR-05): every `#### Scenario:` has a Gherkin scenario of
  the same name, and `scripts/check_traceability.py` fails otherwise. The script checks every
  main spec under `openspec/specs/` and the delta of every live change with a ticked task.
- accept-dotted-year-dates reverses the scenario "Year-first date with dots is in no accepted
  form": `2027.01.31` is now accepted. OpenSpec refuses a MODIFIED requirement that drops a
  scenario, so the delta REMOVES the requirement and ADDS it again under a new name, without
  that scenario.
- The main spec keeps the removed scenario until the archive applies the delta, while the
  tests follow the delta from BUILD on. The gate failed in that window. Earlier REMOVED
  requirements kept every scenario name, so the window never showed.

## Decision

1. A main-spec scenario is not checked when the requirement it sits under is listed under
   `## REMOVED Requirements` in the delta of the same capability of a checked live change: a
   change with a ticked task, or every live change with `--all`.
2. `--change NAME` checks that change's delta only, as before; the output and the exit
   statuses are unchanged.
3. Everything else in ADR-18 rule 1 holds.

## Options considered

| Option | Why not |
|---|---|
| Keep the removed scenario's Gherkin until the archive | It asserts the behavior the change reverses, so it fails once the code changes |
| Keep the scenario's name on the new refusal scenario | The name would say a dotted date is refused while the change accepts it |
| Sync the delta into the main spec before the archive | It bypasses the archive step of the lifecycle and the phase guard's CLOSE, and an archive after it has nothing to remove |
| The script learns the removal (chosen) | - |

## Consequences

- A change may delete a scenario: its Gherkin goes with the test edits at BUILD, and the gate
  stays green until the archive deletes the main spec's copy.
- A started change's REMOVED requirement hides its scenarios from the gate even when nothing
  replaces them; the spec review and the code review see the removal in the delta.
- `.claude/rules/testing.md` states the exception and cites this record.

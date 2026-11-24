# Design

## Context

See proposal.md for the review findings behind this change. The code already behaves as the strengthened scenarios describe: `+0m` is accepted as a form and then refused as not in the future; the confirmation prints `[high]`/`[low]` only; `list` prints the lines shown. The Gherkin Background of `task_list.feature` pins the clock to 08:00 on Tuesday 2026-11-24 in UTC, and a step `the local date is ...` already exists in `tests/support/steps_due.py`. `tests/support/crash_writer.py` can kill a process midway through the schema upgrade.

## Goals / Non-Goals

**Goals:**
- Every scenario has a positive, observable outcome and can fail when the feature is broken.
- Every date in an expected string is explained by a stated date.
- Spec and Gherkin say the same thing.

**Non-Goals:**
- New behavior or new scenarios (see `cover-untested-contract`).
- Touching requirements that `cover-untested-contract` edits (the confirmation, display-in-local-time and durable-storage requirements in `task-capture`; the preview requirement in `due-preview`), so the two changes can be archived in either order.

## Decisions

**Wording only for the offset requirement.** The scenario and the code agree; only "positive integer" was wrong. The sentence states that zero is a recognized form that is then refused as not in the future. Scenarios are unchanged.

**Positive line plus the absence check.** The vacuous scenarios keep "does not contain `overdue`" as an AND and gain the exact expected line, so an empty or crashing `list` fails them. The absence check still matters (it is the requirement) and stays.

**State the date in the scenario.** Scenarios whose expected text contains a date or year gain `GIVEN the local date is Tuesday 24 November 2026`, the wording already used by `task-capture` and `due-preview`. The scenarios that only compare order or use relative times do not need it and are left alone. Alternative considered: a spec-level "unless stated, today is..." sentence; rejected because OpenSpec has no background section and each scenario should stand alone.

**Interrupted upgrade, described by commands.** The user runs `tq add`; the interruption is Ctrl-C while it opens the old database for the first time; the user then adds another task and lists. The scenario says "while it opens that database for the first time", which is the one interruption point the test helper can create (killing the migration midway), instead of "at any point", which would claim more than is tested. The outcome is that `tq list` shows the two earlier tasks and the new one at priority `-`, and says nothing about whether the interrupted task itself was saved, because either result is correct.

**Test strategy per layer.** Behavior (Gherkin): update the matching scenarios in `task_list.feature` and `task_priority.feature` and their steps; this is where each changed scenario lives. Unit and end-to-end: unchanged, since no code or interface changes. Proof that each strengthened scenario can fail is by mutation, because the feature already works so a red-first run does not apply: break the code, confirm the named scenario fails, restore.

**Tools and gates.** ruff check and format (style), mypy strict on `src/` (unchanged), pytest with the 90% floor, the traceability script (scenario names must still match; none is renamed), and `openspec validate --strict`. No new dependency, abstraction or module.

**Structure.** No change to `src/` or the package tree.

## Risks / Trade-offs

- [A reworded scenario silently changes meaning] -> every MODIFIED block keeps all scenario names; the traceability check and review of the diff confirm it.
- [The new `GIVEN` date step interacts with the Background clock] -> run each affected scenario and its neighbors, and the whole suite in two time zones.
- [Archive order with `cover-untested-contract`] -> the two changes modify disjoint requirements, so either order merges cleanly; verify with `openspec validate --all` while both are active.

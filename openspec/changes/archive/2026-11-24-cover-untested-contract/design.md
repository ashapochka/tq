# Design

## Context

See proposal.md for the review findings. The behavior already exists: `due_utc` is stored as UTC epoch seconds and formatted in the process's local zone (`TZ`); `render.format_due` adds the year when it differs from the current year, for `add`, `list` and `when` alike; `storage.paths.data_directory` refuses a location under `/mnt` before creating anything (`tq list` with `XDG_DATA_HOME=/mnt/c/x` exits 1 and creates nothing, checked by hand). `tests/support/world.py` has `set_time_zone`, which the existing zone step uses.

## Goals / Non-Goals

**Goals:**
- Every promise in the requirements has a scenario that fails if it is broken.
- State the display rule (year only when not current) in the requirement that owns the confirmation, so `add` and `when` do not rely on `task-list` for it.

**Non-Goals:**
- Rewording existing scenarios (`tighten-spec-contract`) or splitting `task-capture`.
- Touching requirements that `tighten-spec-contract` edits (offset in `task-capture`; three requirements in `task-list`; two in `task-priority`), so the two changes archive cleanly in either order.

## Decisions

**Time-zone scenario lives in `task-capture`, observed through `tq list`.** The clause is in "Display times in local time" of `task-capture`; adding the scenario there avoids editing the `task-list` requirement that the other change modifies. Alternative: put it under `task-list`; rejected for that conflict. The scenario adds in UTC+03:00 and lists in UTC+01:00, so a store that kept wall-clock time shows 09:00, and the correct UTC storage shows 07:00. A new step changes the zone mid-scenario (`the local time zone changes to UTC+01:00`), implemented with the existing `set_time_zone`.

**Year rule stated once, in the confirmation requirement.** `task-list` already says "as the confirmation after `add` does"; making that sentence true needs the rule in the confirmation requirement. `due-preview` gets the same clause because `when` prints the same form. Scenario names are new and unique project-wide (the project rule): "Confirmation shows the year when it is not the current year" and "Preview shows the year when it is not the current year".

**Rename "due date" to "due time" in the confirmation requirement.** One RENAMED entry plus the MODIFIED block under the new name, in the same delta. The heading is a requirement name, not a scenario name, so traceability is unaffected. If this version of OpenSpec rejects RENAMED plus MODIFIED together, the fallback is to keep the old name in MODIFIED and rename in a later change; apply verifies this with `openspec validate`.

**`/mnt` refusal, observable.** The old clause ("keep the data on the Linux filesystem") described a deployment fact. The requirement now says what the user sees: a refusal under `/mnt`. The scenario sets only the data location; the code refuses before touching the disk, so the test never writes under `/mnt`.

**Test strategy per layer.** Behavior (Gherkin): four scenarios across `task_capture.feature` and `due_preview.feature`, plus one step. Unit and end-to-end: unchanged; the unit tests for `paths` and `format_due` already exist, and no interface changes. Because the code already satisfies these scenarios, red-first does not apply; instead each is mutation-checked (break the code, see the scenario fail, restore).

**Tools and gates.** ruff check and format, mypy strict on `src/` (unchanged), pytest with the 90% floor, the traceability script (it must now find four more Gherkin names), `openspec validate --strict`. No new dependency, module or abstraction.

**Structure.** No change to `src/` or the package tree.

## Risks / Trade-offs

- [A scenario that needs `/mnt` behaves differently on a machine without it] -> the refusal is by path prefix, with no filesystem access, so it holds anywhere; the Gherkin step sets `XDG_DATA_HOME` only.
- [The mid-scenario zone change interacts with the injected clock] -> the wall clock is stored naive and read through the local zone; verify the scenario in two host zones and with a mutation that stores local time.
- [RENAMED with MODIFIED may be rejected] -> see the fallback above.

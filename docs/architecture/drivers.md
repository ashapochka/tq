# Drivers

What every architecture decision and technology comparison is judged against. A
driver is a need of this project, not a preference. Each line says where it was
recorded. Change a driver by editing this file in the same change that needs it.

## Quality attributes

In rough order of weight:

- **Data safety.** A crash or interrupt leaves a task whole or absent, never half
  written, and two terminals may write at the same time (add-task-command).
- **Readable for the reviewer.** The user reviews the Python code and is not a
  low-level specialist, so plain code beats clever code (`CLAUDE.md`).
- **Predictable behavior.** The same input always gives the same answer; ambiguous
  input is refused, not guessed (flexible-due-input).
- **Testable without the machine.** The clock, the time zone and the data
  directory are injected or pinned, so tests do not depend on where they run
  (add-task-command, `CLAUDE.md`).
- **Fast start.** The command may later run from a shell prompt hook, so start-up
  time matters; it was measured at about 28 to 43 ms under WSL (add-task-command,
  flexible-due-input; B-07).
- **Recoverable by default.** Nothing a single everyday command does is
  unrecoverable; the one irreversible command, `purge`, is deferred and would ask
  first (add-done-and-rm; B-15).

## Constraints

- Runtime uses the Python standard library only; development tools are not
  runtime dependencies (add-task-command).
- Python 3.10 or newer (`pyproject.toml`).
- Runs mainly under WSL; the data file must be on the Linux filesystem, not under
  `/mnt` (add-task-command).
- One user, one machine, one local SQLite file (add-task-command, add-task-list).
- Behavior is defined by the specs under `openspec/specs/`; code and tests follow
  them (add-task-command).
- Modules stay at 200 lines or less (split-oversized-modules).

## Out of scope

- Several users or several machines sharing tasks, and any network service. The
  design assumes a personal task list on one machine (add-task-list).
- Windows-native operation: the supported environment is Linux, including WSL.
- A graphical interface.

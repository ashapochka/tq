## MODIFIED Requirements

### Requirement: Purge lists its tasks without waiting for a writer
While another program holds a write lock on a task database that an earlier run of this version of `tq` has already opened (so it needs no upgrade), `purge` SHALL show its list and its question, refuse an unknown ID or a task not in the bin, and say `Nothing in the bin.`, without waiting for that lock; erasing waits for it as task-storage's "A changing command waits up to five seconds for a writer" says.

#### Scenario: Purge asks while another program writes
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **AND** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq purge 1` at a terminal while the lock is still held, and answers `n`
- **THEN** standard error starts with the line `#1  -  Tue 24 Nov 08:00  buy milk` and ends with the line `tq: Nothing erased.`
- **AND** the command exits with status 1 before the lock is released

#### Scenario: Purge agreed while another program writes waits for the lock
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **AND** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq purge 1` at a terminal while the lock is still held, and answers `y`
- **THEN** standard error ends with one line starting `tq: ` that names the file, says the task database is busy, and asks the user to try again
- **AND** the command exits with status 1
- **AND** after the lock is released, `tq list --bin` still shows task 1 "buy milk"

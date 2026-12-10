## MODIFIED Requirements

### Requirement: Reading the tasks does not wait for a writer
While another program holds a write lock on a task database that an earlier run of this version of `tq` has already opened (so it needs no upgrade), `tq list`, in every view, SHALL NOT wait for that lock: it SHALL show the tasks as they were before that program's unfinished change, and SHALL exit with status 0. A command that changes tasks, and the first use of a database that has to be created or upgraded, wait as task-storage's "A changing command waits up to five seconds for a writer" says.

#### Scenario: Listing while another program writes
- **GIVEN** the user has added `tq add first`
- **AND** another program holds a write lock on the task database, has written a task "second" that it has not yet saved, and keeps the lock for longer than five seconds
- **WHEN** the user runs `tq list` while the lock is still held
- **THEN** the command prints the line `#1  -  -  first` and no line with "second"
- **AND** exits with status 0 before the lock is released

#### Scenario: Listing the done view while another program writes
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq done 1`
- **AND** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq list --done` while the lock is still held
- **THEN** the command prints one task line, for task 1 "first"
- **AND** exits with status 0 before the lock is released

#### Scenario: Listing the bin view while another program writes
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **AND** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq list --bin` while the lock is still held
- **THEN** the command prints one task line, for task 1 "first"
- **AND** exits with status 0 before the lock is released

## ADDED Requirements

### Requirement: A command name after the IDs gets a hint
When the first word after the leading task IDs names a command that takes task IDs (`done`, `undo`, `rm`, `restore` or `purge`, or `dup` when one task ID is given), the system SHALL end the usage error with the line `tq: to run <command> on these tasks, write: tq <command> <the other words in their order>`, and exit with status 2, changing nothing. Any other word gets the usage error alone.

#### Scenario: Command name after the IDs hinted
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq 1 done`
- **THEN** standard error ends with the line `tq: error: argument ID: 'done' is not a task ID. Write the number, like 3 or #3.` followed by the line `tq: to run done on these tasks, write: tq done 1`
- **AND** the command exits with status 2
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: Hint keeps the other words in their order
- **WHEN** the user runs `tq 1 "#2" rm 3`
- **THEN** the last line of standard error is `tq: to run rm on these tasks, write: tq rm 1 '#2' 3`
- **AND** the command exits with status 2

#### Scenario: Duplicate after one ID hinted
- **WHEN** the user runs `tq 4 dup --due fri`
- **THEN** the last line of standard error is `tq: to run dup on these tasks, write: tq dup 4 --due fri`
- **AND** the command exits with status 2

#### Scenario: Word that takes no task IDs gets no hint
- **WHEN** the user runs each of `tq 1 list` and `tq 1 2 dup`
- **THEN** the last line of standard error of each is the usage error naming the word, `tq: error: argument ID: 'list' is not a task ID. Write the number, like 3 or #3.` and `tq: error: argument ID: 'dup' is not a task ID. Write the number, like 3 or #3.`
- **AND** each exits with status 2

### Requirement: A hint's words are written for the shell
The system SHALL write each word of that hint for a POSIX shell, in single quotes when it holds a character the shell reads specially (`#` and `'` included), with control characters escaped as program-help says.

#### Scenario: Hint quotes a word with an apostrophe for the shell
- **WHEN** the user runs `tq 1 rm "don't"`
- **THEN** the last line of standard error is `tq: to run rm on these tasks, write: tq rm 1 'don'"'"'t'`
- **AND** the command exits with status 2

### Requirement: Showing tasks does not wait for a writer
While another program holds a write lock on a task database that already exists in the current schema, the task ID form without `--due` SHALL NOT wait for that lock: it SHALL answer from the tasks as they were before that program's unfinished change, with the output and exit status that "Show tasks by ID" gives.

#### Scenario: Showing a task while another program writes
- **GIVEN** the user has added `tq add first`
- **AND** another program holds a write lock on the task database, has marked task 1 done but not yet saved it, and keeps the lock for longer than five seconds
- **WHEN** the user runs `tq 1` while the lock is still held
- **THEN** the command prints the line `#1  -  -  first`, with no `(done)`
- **AND** exits with status 0 before the lock is released

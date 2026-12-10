## MODIFIED Requirements

### Requirement: Only active tasks are rescheduled
The system SHALL refuse to reschedule when any named task is unknown, in the bin or done, change nothing, and exit with status 1. The checks run in that order; the first that fails names its tasks in the order given: unknown ones as task-show says, those in the bin with `done`'s hint (task-completion), and done ones as `tq: Task #<id> is done; put it back on the list first with: tq undo <id>`, or `tq: Tasks #1, #2 and #3 are done; put them back on the list first with: tq undo 1 2 3`.

#### Scenario: Reschedule of a done task refused
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq done 2`
- **WHEN** the user runs `tq 1 2 --due +1h`
- **THEN** standard error is the line `tq: Task #2 is done; put it back on the list first with: tq undo 2`
- **AND** the command exits with status 1
- **AND** `tq list` prints exactly the line `#1  -  -  first`

#### Scenario: Reschedule of several done tasks refused
- **GIVEN** the user has added `tq add first`, then `tq add second`, then `tq add third`
- **AND** the user has run `tq done 1 2 3`
- **WHEN** the user runs `tq 3 1 2 --due +1h`
- **THEN** standard error is the line `tq: Tasks #3, #1 and #2 are done; put them back on the list first with: tq undo 3 1 2`
- **AND** the command exits with status 1

#### Scenario: Reschedule of a task in the bin refused
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq 1 --due +1h`
- **THEN** standard error is the line `tq: Task #1 is in the bin; restore it first with: tq restore 1`
- **AND** the command exits with status 1
- **AND** `tq list --bin` prints a line starting `#1`

#### Scenario: Unknown ID refused by reschedule before a done task
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq done 2`
- **WHEN** the user runs `tq 1 7 2 --due +1h`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** the command exits with status 1
- **AND** `tq list` prints exactly the line `#1  -  -  first`

#### Scenario: Task in the bin refused by reschedule before a done task
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1`
- **AND** the user has run `tq done 2`
- **WHEN** the user runs `tq 2 1 --due +1h`
- **THEN** standard error is the line `tq: Task #1 is in the bin; restore it first with: tq restore 1`
- **AND** the command exits with status 1
- **AND** `tq list` prints `No tasks.`
- **AND** `tq list --bin` prints a line starting `#1`

#### Scenario: Unknown ID refused by reschedule before a task in the bin
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq 1 7 --due +1h`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** the command exits with status 1
- **AND** `tq list --bin` prints a line starting `#1`

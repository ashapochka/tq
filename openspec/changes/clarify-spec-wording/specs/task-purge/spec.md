## MODIFIED Requirements

### Requirement: Purge of the whole bin erases only what it listed
The system SHALL erase, for `purge --all`, only the tasks in the bin when it read them, which are those it lists when it asks: nothing when one of them has left the bin before it erases them, and never a task that reached the bin after it read them. With an empty bin it SHALL print `Nothing in the bin.`, ask nothing and exit with status 0, whether or not standard input is a terminal.

#### Scenario: A task restored while purge of the whole bin asks keeps the bin
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1 2`
- **WHEN** the user runs `tq purge --all` at a terminal, `tq restore 1` runs in another terminal before the answer, and the user answers `y`
- **THEN** the command prints `tq: Task #1 is not in the bin; remove it first with: tq rm 1` and exits with status 1
- **AND** `tq list --bin` prints the line `#2  -  Tue 24 Nov 08:00  second`

#### Scenario: A task erased while purge of the whole bin asks keeps the bin
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1 2`
- **WHEN** the user runs `tq purge --all` at a terminal, `tq purge --yes 1` runs in another terminal before the answer, and the user answers `y`
- **THEN** the command prints `tq: There is no task #1.` and exits with status 1
- **AND** `tq list --bin` prints the line `#2  -  Tue 24 Nov 08:00  second`

#### Scenario: A task removed while purge of the whole bin asks is kept
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --all` at a terminal, `tq rm 2` runs in another terminal before the answer, and the user answers `y`
- **THEN** the command prints the line `erased #1  first` and exits with status 0
- **AND** `tq list --bin` prints the line `#2  -  Tue 24 Nov 08:00  second`

#### Scenario: Purge of an empty bin
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq purge --all` at a terminal
- **THEN** the command prints `Nothing in the bin.` and exits with status 0
- **AND** the command asks nothing
- **AND** `tq list` prints the line `#1  -  -  buy milk`

#### Scenario: Purge of an empty bin without a terminal
- **WHEN** the user runs `tq purge --all` with standard input that is not a terminal
- **THEN** the command prints `Nothing in the bin.` and exits with status 0

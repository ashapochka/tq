## MODIFIED Requirements

### Requirement: Most urgent tasks first
The system SHALL order the tasks printed by `list` without a view option by priority (high, then medium, then low), then by due time with the soonest first and tasks without a due time last, then by ID with the lowest first.

#### Scenario: Higher priority first
- **GIVEN** the user has added `tq add errand -p low`, then `tq add report -p high`, then `tq add chores`
- **WHEN** the user runs `tq list`
- **THEN** the tasks are listed in the order "report", "chores", "errand"

#### Scenario: Soonest due time first within a priority
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add later --due fri 5pm`, then `tq add sooner --due tomorrow 9am`
- **WHEN** the user runs `tq list`
- **THEN** the tasks are listed in the order "sooner", "later"

#### Scenario: Task without a due time after dated tasks of the same priority
- **GIVEN** the user has added `tq add whenever`, then `tq add dated --due fri 5pm`
- **WHEN** the user runs `tq list`
- **THEN** the tasks are listed in the order "dated", "whenever"

#### Scenario: Same priority and due time ordered by ID
- **GIVEN** the user has added `tq add first --due fri 5pm`, then `tq add second --due fri 5pm`
- **WHEN** the user runs `tq list`
- **THEN** the tasks are listed in the order "first", "second"

#### Scenario: Priority outranks due time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add urgent-later -p high --due fri 5pm`, then `tq add soon-medium --due tomorrow 9am`
- **WHEN** the user runs `tq list`
- **THEN** the tasks are listed in the order "urgent-later", "soon-medium"

### Requirement: Listing changes nothing
The system SHALL leave every stored task exactly as it was when `list` runs, so that running it again prints the same result.

#### Scenario: Listing twice
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list` twice
- **THEN** both runs print the same output
- **AND** each run prints the line `#1  -  -  buy milk`
- **AND** the stored task is unchanged

### Requirement: List accepts only a view option
The system SHALL accept after `list` only the option `--done` or the option `--bin`, written in full and one at a time, and SHALL reject any other argument, an abbreviation of either option, or both options together, with a usage error and a non-zero exit status, and SHALL NOT print the task list in that case.

#### Scenario: Extra argument rejected
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list soon`
- **THEN** the command prints a usage error and exits with a non-zero status
- **AND** the command does not print the task list

#### Scenario: Both views at once rejected
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list --done --bin`
- **THEN** the command prints a usage error and exits with a non-zero status
- **AND** the command does not print the task list

#### Scenario: Abbreviated view option rejected
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list --don`
- **THEN** the command prints a usage error naming `--don` and exits with status 2
- **AND** the command does not print the task list

## ADDED Requirements

### Requirement: Preview takes only the words of a due time
The system SHALL refuse `tq when` with no words with a usage error that starts with `usage: tq when` and exit status 2. A word given to `when` that starts with a dash, other than a dash and a digit and other than `--help` and `-h`, SHALL be a usage error that names it and ends with the line `tq when: give only the words of a due time, for example: tq when tomorrow 9am.`, with exit status 2.

#### Scenario: Preview with no expression
- **WHEN** the user runs `tq when`
- **THEN** standard error starts with `usage: tq when`
- **AND** the command exits with status 2

#### Scenario: Option given to preview
- **WHEN** the user runs `tq when -p high`
- **THEN** the command prints a usage error naming `-p` whose last line is `tq when: give only the words of a due time, for example: tq when tomorrow 9am.`
- **AND** the command exits with status 2

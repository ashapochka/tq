## MODIFIED Requirements

### Requirement: Add a task from the command line
The system SHALL provide an `add` command that creates a task whose title is the words given after the command, joined by single spaces, without requiring the title to be quoted. It SHALL confirm the new task with one line: `added #<id>  <title>`, followed by the priority as task-priority says, followed by `  (due <due time>)` when the task has a due time.

#### Scenario: Title given as separate words
- **GIVEN** no task has been added yet
- **WHEN** the user runs `tq add write report`
- **THEN** a task titled "write report" is created
- **AND** the command prints the line `added #1  write report` and exits with status 0

#### Scenario: Title given as a single quoted argument
- **WHEN** the user runs `tq add "don't forget milk"`
- **THEN** a task titled "don't forget milk" is created

#### Scenario: Task without a due time
- **GIVEN** no task has been added yet
- **WHEN** the user runs `tq add buy milk` with no `--due` option
- **THEN** the task is created with no due time
- **AND** the command prints the line `added #1  buy milk`

#### Scenario: Confirmation with a priority and a due time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** no task has been added yet
- **WHEN** the user runs `tq add call -p high --due "2026-11-25 09:00"`
- **THEN** the command prints the line `added #1  call  [high]  (due Wed 25 Nov 09:00)`

### Requirement: Reject an empty title
The system SHALL reject a task whose title is empty after trimming whitespace, whether the title comes from the command line or from the prompt, with an error saying a title is required and a non-zero exit status, and SHALL NOT write anything to storage in that case. Title words that hold only whitespace are refused at once, without asking for a title.

#### Scenario: Prompt answered with an empty line
- **WHEN** the user runs `tq add` and submits an empty or whitespace-only line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status

#### Scenario: Only options given
- **WHEN** the user runs `tq add --due +1h` with no title words and enters an empty line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status

#### Scenario: Whitespace-only title argument
- **WHEN** the user runs `tq add "   "`
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status
- **AND** the command does not print the `Title:` prompt

### Requirement: Reject unrecognized due formats
The system SHALL reject a `--due` value that matches none of the accepted forms, with an error that lists the accepted forms, and SHALL NOT write anything to storage.

#### Scenario: Free-text due time
- **WHEN** the user runs `tq add write report --due blah blah`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted due formats and exits with a non-zero status

#### Scenario: Impossible calendar value
- **WHEN** the user runs `tq add write report --due "2026-13-45 25:99"`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted due formats and exits with status 1

## REMOVED Requirements

### Requirement: Prompt for a missing title
**Reason**: Its scenario "Prompt answered with an empty line" restated the empty-title rule; it moves under "Reject an empty title", and the rest of the requirement returns unchanged as "Ask for a missing title".
**Migration**: None: the behavior is unchanged.

## ADDED Requirements

### Requirement: Ask for a missing title
The system SHALL prompt for the title when `add` is run with no title words, and SHALL read the entered line as the title without any shell interpretation. The prompt is written as program-help says for prompts.

#### Scenario: Title entered at the prompt
- **WHEN** the user runs `tq add` with no title words and enters `call mom & dad` at the "Title:" prompt
- **THEN** a task titled "call mom & dad" is created

# demo Specification

## Purpose

Seeded defects for calibrating the spec reviewer. The defects are not marked here.

## Requirements

### Requirement: Add a note
The system SHALL store each note in a SQLite table and confirm it.

#### Scenario: Note stored
- **WHEN** the user adds a note
- **THEN** the system prints the new note's ID

#### Scenario: Empty note refused
- **WHEN** the user adds an empty note
- **THEN** the system prints an error
- **AND** the system exits with status 1

#### Scenario: Nothing saved after refusal
- **WHEN** the user adds an empty note
- **THEN** no note is saved
- **AND** the list does not change

### Requirement: Pin a note
The system SHALL let the user pin a note so it stays at the top, ordered by its due date.

#### Scenario: Note pinned
- **WHEN** the user pins note 1
- **THEN** the note is listed first

#### Scenario: Pin leaves other notes alone
- **GIVEN** notes 1 and 2 exist
- **AND** note 2 is pinned
- **WHEN** the user pins note 1
- **THEN** note 2 is not moved

### Requirement: Remind about a note
The system SHALL show a reminder when a note's due time has passed, and mark notes past their deadline.

#### Scenario: Reminder shown
- **WHEN** a note's due time has passed
- **THEN** the system prints the reminder

### Requirement: Archive old notes
The system SHALL move a note to the archive when it is more than 30 days old.

#### Scenario: Old note archived
- **GIVEN** a note was added 40 days ago
- **WHEN** the user lists notes
- **THEN** the note is shown under "Archived"

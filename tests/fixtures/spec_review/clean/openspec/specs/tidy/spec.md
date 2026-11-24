# tidy Specification

## Purpose

A clean companion spec with no planted defects, used to check the reviewer invents none.

## Requirements

### Requirement: Rename a note
The system SHALL let the user rename a note by its ID.

#### Scenario: Note renamed
- **WHEN** the user renames note 1 to "milk"
- **THEN** the note is listed as "milk"

#### Scenario: Unknown ID refused
- **WHEN** the user renames note 99
- **THEN** the system prints an error naming the ID 99
- **AND** the system exits with status 1

#### Scenario: Refused rename changes nothing
- **WHEN** the user renames note 99
- **THEN** no note is renamed
- **AND** the system exits with status 1

#### Scenario: Name with an apostrophe
- **WHEN** the user renames note 1 to "don't forget milk"
- **THEN** the note is listed as "don't forget milk"

### Requirement: Blank names are not accepted
The system SHALL require a name when renaming a note.

#### Scenario: Blank name
- **WHEN** the user renames note 1 to a blank name
- **THEN** the note keeps its old name
- **AND** the command exits with a non-zero status

## MODIFIED Requirements

### Requirement: Task identifiers are never reused
The system SHALL assign each task an integer ID that is greater than every ID previously assigned, including the IDs of removed tasks, whether they are still in the bin or were erased by `purge`.

#### Scenario: Sequential IDs
- **WHEN** the user adds two tasks one after the other
- **THEN** the first is assigned an ID and the second is assigned a strictly larger ID

## ADDED Requirements

### Requirement: A priority attached to its option is a dash word
The system SHALL treat a priority written attached to `-p`, such as `-p3`, `-phigh`, `-p=high` or `-pp`, as a word that starts with a dash, refused as "Titles that start with a dash" says; a priority is written after a space, as `-p high`.

#### Scenario: Attached priority forms refused
- **WHEN** the user runs each of `tq add call mom -p3`, `tq add call mom -phigh`, `tq add call mom -p=high` and `tq add call mom -pp`
- **THEN** each prints a usage error whose last line is `tq add: if '<word>' is part of the title, write -- before the title words.`, with `<word>` the attached form, and exits with status 2
- **AND** `tq list` prints `No tasks.`

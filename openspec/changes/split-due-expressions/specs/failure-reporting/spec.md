## MODIFIED Requirements

### Requirement: Mistakes in an add command are reported before the database is used
The system SHALL check the title, priority and due value given to `add` before it opens the task database, so that a mistake in them is reported, and nothing changes, even when the database cannot be used.

#### Scenario: Empty title reported although the database is unusable
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq add "   "`
- **THEN** the command prints an error saying a title is required and exits with status 1
- **AND** the file's content is unchanged

#### Scenario: Bad due value reported although the database is unusable
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq add call --due blah`
- **THEN** the command prints an error listing the accepted forms and exits with status 1
- **AND** the file's content is unchanged

#### Scenario: Bad priority reported although the database is unusable
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq add call -p urgent`
- **THEN** the command prints an error listing the accepted priority values and exits with status 1
- **AND** the file's content is unchanged

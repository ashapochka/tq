## ADDED Requirements

### Requirement: A data location under /mnt is refused
For every command that reads or changes the tasks, the system SHALL refuse a data location under `/mnt` (where WSL mounts Windows drives), as written or through symbolic links, with one `tq: ` line that names it and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem, a non-zero exit status, and nothing created there. A mistake typed to `add` SHALL be reported first.

#### Scenario: Data location on a Windows mount refused
- **GIVEN** the data location is under `/mnt/c`
- **WHEN** the user runs `tq add first task`
- **THEN** the command prints one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** exits with a non-zero status
- **AND** no task is created
- **AND** nothing is created at that location

#### Scenario: Listing from a Windows mount refused
- **GIVEN** the data location is under `/mnt/c`
- **WHEN** the user runs `tq list`
- **THEN** the command prints one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** exits with a non-zero status
- **AND** nothing is created at that location

#### Scenario: Data location linked to a Windows mount refused
- **GIVEN** the data location is a symbolic link to a folder under `/mnt/c`
- **WHEN** the user runs `tq list`
- **THEN** the command prints one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** exits with a non-zero status
- **AND** nothing is created at the folder the link points to

#### Scenario: Empty title reported although the data location is on a Windows mount
- **GIVEN** the data location is under `/mnt/c`
- **WHEN** the user runs `tq add "   "`
- **THEN** the command prints `tq: A title is required.` on standard error
- **AND** exits with status 1
- **AND** nothing is created at that location

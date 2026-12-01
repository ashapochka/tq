## ADDED Requirements

### Requirement: One hint names every task in the bin
When `done` or `undo` refuses tasks that are in the bin, the system SHALL print one line that names every such task, in the order given, with one `restore` command for all of them: `tq: Task #1 is in the bin; restore it first with: tq restore 1` for one task, `tq: Tasks #1 and #2 are in the bin; restore them first with: tq restore 1 2` for two, and `tq: Tasks #1, #2 and #3 are in the bin; restore them first with: tq restore 1 2 3` for three or more.

#### Scenario: Several tasks in the bin refused by done
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1 2`
- **WHEN** the user runs `tq done 1 2`
- **THEN** the command prints `tq: Tasks #1 and #2 are in the bin; restore them first with: tq restore 1 2` and exits with status 1

#### Scenario: Several tasks in the bin refused by undo
- **GIVEN** the user has added `tq add first`, then `tq add second`, then `tq add third`
- **AND** the user has run `tq done 1 2 3`
- **AND** the user has run `tq rm 3 1 2`
- **WHEN** the user runs `tq undo 3 1 2`
- **THEN** the command prints `tq: Tasks #3, #1 and #2 are in the bin; restore them first with: tq restore 3 1 2` and exits with status 1

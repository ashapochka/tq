## ADDED Requirements

### Requirement: An unknown time zone is reported
When the `TZ` environment variable names neither a time zone the system knows nor a rule with an offset (such as `EST5EDT` or `UTC-3`), the system SHALL print the warning line `tq: warning: TZ is '<value>', which is not a known time zone; times are read and shown in UTC.` on standard error before anything else, and SHALL go on with the command, reading and showing times in UTC, with the exit status the command has without the warning.

#### Scenario: Unknown time zone warned about
- **GIVEN** `TZ` is set to `Nowhere/Land`
- **AND** the current time is 2026-11-24 08:00 UTC
- **WHEN** the user runs `tq when 2026-11-25 09:00`
- **THEN** standard error is the line `tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.`
- **AND** the command prints `Wed 25 Nov 09:00` and exits with status 0

#### Scenario: Unknown time zone warned about before an error
- **GIVEN** `TZ` is set to `Nowhere/Land`
- **WHEN** the user runs `tq when blah`
- **THEN** the first line of standard error is the line `tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.`
- **AND** the second line of standard error starts with `tq: Unrecognized due time 'blah'.`
- **AND** standard output is empty
- **AND** the command exits with status 1

#### Scenario: Time zone written as an offset rule is not warned about
- **GIVEN** `TZ` is set to `UTC-3`, the rule for three hours ahead of UTC
- **AND** the current time is 2026-11-24 08:00 UTC
- **WHEN** the user runs `tq when +1h`
- **THEN** the command prints `Tue 24 Nov 12:00` and exits with status 0
- **AND** nothing is written to standard error

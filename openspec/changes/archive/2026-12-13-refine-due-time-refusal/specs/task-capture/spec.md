## MODIFIED Requirements

### Requirement: Due expression spanning several words
The system SHALL read all words after `--due`, up to the next option or a `--` separator, as one due expression, so that a due expression needs no quotes. `--due` with no due words SHALL be a usage error, exit status 2. A due expression in no accepted form whose leading words read as a due time SHALL get due-expressions' error, ending with a sentence naming the longest such run of words, then any title advice (below), with or without title words before `--due`.

#### Scenario: Due words after the title
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add call dentist --due tomorrow 9am`
- **THEN** a task titled "call dentist" is created with a due time of Wednesday at 09:00

#### Scenario: Due words before the title with a separator
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add --due tomorrow 9am -- call dentist`
- **THEN** a task titled "call dentist" is created with a due time of Wednesday at 09:00

#### Scenario: Due words before the title without a separator
- **WHEN** the user runs `tq add --due tomorrow 9am call dentist`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms that ends with `Only 'tomorrow 9am' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.`
- **AND** the command exits with status 1

#### Scenario: Due option without a value refused by add
- **WHEN** the user runs each of `tq add call --due`, `tq add call --due -p high` and `tq add --due -- call`
- **THEN** each command prints a usage error and exits with status 2
- **AND** `tq list` prints `No tasks.`

#### Scenario: Title words on both sides of the due expression
- **WHEN** the user runs `tq add call --due fri 5pm dentist`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms that ends with `Only 'fri 5pm' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.`
- **AND** the command exits with status 1

## ADDED Requirements

### Requirement: Title advice only when a plain word is left
`add` SHALL end the error of a due expression whose leading words read as a due time with the sentence `If the rest is your title, put the title first, or write -- after the due time.` only when the words after the longest such run hold a plain word: a word with a letter of any alphabet and no digit, other than `am`, `pm`, `a`, `p`, `z` or `utc` in any letter case, with or without dots. Otherwise the error SHALL end with the sentence naming that run.

#### Scenario: A broken time after a date gets no title advice
- **WHEN** the user runs `tq add demo --due "2027-03-05 9:5"`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms that ends with `Only '2027-03-05' reads as a due time.`
- **AND** the command exits with status 1

#### Scenario: A broken time with a separate PM gets no title advice
- **WHEN** the user runs `tq add demo --due 2027-03-05 9:5 PM`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms that ends with `Only '2027-03-05' reads as a due time.`
- **AND** the command exits with status 1

#### Scenario: A broken time with a dotted p.m. gets no title advice
- **WHEN** the user runs `tq add demo --due 2027-03-05 9:5 p.m.`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms that ends with `Only '2027-03-05' reads as a due time.`
- **AND** the command exits with status 1

#### Scenario: A broken time after at gets no title advice
- **WHEN** the user runs `tq add demo --due tomorrow at 9:5`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms that ends with `Only 'tomorrow at' reads as a due time.`
- **AND** the command exits with status 1

#### Scenario: A title word after a number keeps the title advice
- **WHEN** the user runs `tq add --due tomorrow 3 copies`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms that ends with `Only 'tomorrow' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.`
- **AND** the command exits with status 1

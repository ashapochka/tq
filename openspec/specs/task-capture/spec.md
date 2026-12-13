# task-capture Specification

## Purpose

Lets a user add a task from the command line with `tq add`: its title, a due expression (due-expressions) and a priority (task-priority), and the confirmation line.

## Requirements

### Requirement: Add a task from the command line
The system SHALL provide an `add` command that creates a task whose title is the words given after the command, joined by single spaces, without requiring the title to be quoted. It SHALL confirm the new task with one line: `added #<id>  <title>`, followed by the priority as task-priority says, followed by `  (due <due time>)` when the task has a due time, as "Confirmation names the interpreted due time" says. The value of `--due` is a due expression (due-expressions).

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

### Requirement: Ask for a missing title
The system SHALL prompt for the title when `add` is run with no title words, and SHALL read the entered line as the title without any shell interpretation. The prompt is written as program-help says for prompts.

#### Scenario: Title entered at the prompt
- **WHEN** the user runs `tq add` with no title words and enters `call mom & dad` at the "Title:" prompt
- **THEN** a task titled "call mom & dad" is created

### Requirement: Reject an empty title
The system SHALL reject a task whose title is empty after trimming whitespace, whether the title comes from the command line or from the prompt, with an error saying a title is required and exit status 1, and SHALL NOT change the task database in that case. Title words that hold only whitespace are refused at once, without asking for a title.

#### Scenario: Prompt answered with an empty line
- **WHEN** the user runs `tq add` and submits an empty or whitespace-only line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with status 1

#### Scenario: Only options given
- **WHEN** the user runs `tq add --due +1h` with no title words and enters an empty line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with status 1

#### Scenario: Whitespace-only title argument
- **WHEN** the user runs `tq add "   "`
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with status 1
- **AND** the command does not print the `Title:` prompt

### Requirement: Task identifiers are never reused
The system SHALL assign each task an integer ID that is greater than every ID previously assigned, including the IDs of removed tasks, whether they are still in the bin or were erased by `purge`.

#### Scenario: Sequential IDs
- **WHEN** the user adds two tasks one after the other
- **THEN** the first is assigned an ID and the second is assigned a strictly larger ID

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

### Requirement: Confirmation names the interpreted due time
The system SHALL name the interpreted due time in the confirmation line, written as due-expressions writes a due time ("How a due time is written").

#### Scenario: Weekday and date shown
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add review --due fri 5pm`
- **THEN** the confirmation line shows the due time as `Fri 27 Nov 17:00`

#### Scenario: Confirmation shows the year when it is not the current year
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add visa --due "2027-03-05 14:00"`
- **THEN** the confirmation line shows the due time as `Fri 5 Mar 2027 14:00`

### Requirement: A repeated due option keeps the last value
The system SHALL use the value of the last `--due` option when `add` is given more than one; an earlier value is not checked.

#### Scenario: Second due option wins
- **WHEN** the user runs `tq add call --due tomorrow 9am --due +1h`
- **THEN** a task titled "call" is created with a due time one hour after the current time

#### Scenario: Unreadable first due option is not checked
- **WHEN** the user runs `tq add call --due blah --due +1h`
- **THEN** a task titled "call" is created with a due time one hour after the current time

### Requirement: A due expression may start with a dash
The system SHALL read a word after `--due` that starts with a dash followed by a digit as part of the due expression, not as an option, and SHALL reject such a due expression like any other unrecognized one.

#### Scenario: Due expression starting with a dash
- **WHEN** the user runs `tq add call --due -1h`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms and exits with status 1

### Requirement: Titles that start with a dash
The system SHALL read a word that starts with a dash followed by a digit, and is not part of a due expression, as a title word. Any other word that starts with a single dash and is not an option of `add` SHALL be a title word only after `--`; without it the system SHALL refuse the command with a usage error that also says to write `--` before the title, and SHALL NOT change the task database.

#### Scenario: Title starting with a negative number
- **WHEN** the user runs `tq add -5 degrees outside`
- **THEN** a task titled "-5 degrees outside" is created

#### Scenario: Title starting with a dash after the separator
- **WHEN** the user runs `tq add -- -x marks the spot`
- **THEN** a task titled "-x marks the spot" is created

#### Scenario: Title starting with a dash without the separator
- **WHEN** the user runs `tq add -x marks the spot`
- **THEN** no task is created
- **AND** the command prints a usage error with the line `tq add: if '-x' is part of the title, write -- before the title words.` and exits with status 2

### Requirement: Control characters in a title become spaces
The system SHALL replace each control character in a title (the characters U+0000 to U+001F and U+007F to U+009F: tab, line break and the rest) with a space before the title is trimmed and stored, whether the title comes from the command line or from the prompt.

#### Scenario: Tab in a title
- **WHEN** the user runs `tq add` with the single title word `a`, a tab, `b`
- **THEN** a task titled "a b" is created

#### Scenario: Line break inside a quoted title
- **WHEN** the user runs `tq add` with the single title word `call`, a line break, `mom`
- **THEN** a task titled "call mom" is created

#### Scenario: Control character typed at the prompt
- **WHEN** the user runs `tq add` with no title words and enters `x`, the control character Ctrl-A, `y` at the "Title:" prompt
- **THEN** a task titled "x y" is created

### Requirement: Options of add are written in full
The system SHALL accept the options of `add` only as written in full (`--due`, `--priority`, `-p`), besides `--help` as program-help says, and SHALL refuse any other word starting with `--` before the `--` separator, an abbreviation of an option included, with a usage error naming that word and exit status 2, without changing the task database.

#### Scenario: Abbreviated option refused by add
- **WHEN** the user runs `tq add report --pri high`
- **THEN** no task is created
- **AND** the command prints a usage error naming `--pri` and exits with status 2

#### Scenario: Unknown long option refused by add
- **WHEN** the user runs `tq add --urgent call`
- **THEN** no task is created
- **AND** the command prints a usage error naming `--urgent` and exits with status 2

### Requirement: A priority attached to its option is a dash word
The system SHALL treat a priority written attached to `-p`, such as `-p3`, `-phigh`, `-p=high` or `-pp`, as a word that starts with a dash, refused as "Titles that start with a dash" says; a priority is written after a space, as `-p high`, and the usage error SHALL end with the line `tq add: for a priority, write -p high (with a space).`

#### Scenario: Attached priority forms refused
- **WHEN** the user runs each of `tq add call mom -p3`, `tq add call mom -phigh`, `tq add call mom -p=high` and `tq add call mom -pp`
- **THEN** each prints a usage error with the line `tq add: if '<word>' is part of the title, write -- before the title words.`, with `<word>` the attached form, followed by the last line `tq add: for a priority, write -p high (with a space).`, and exits with status 2
- **AND** `tq list` prints `No tasks.`

### Requirement: An ended or interrupted title prompt stores nothing
When the input ends at the title prompt before a title is entered (Ctrl-D), the system SHALL end the prompt's line, print the error `tq: A title is required.`, exit with status 1 and store nothing. When the user presses Ctrl-C at the prompt, it SHALL store nothing, and exit as program-help says for an interrupt.

#### Scenario: Prompt ended without a title
- **WHEN** the user runs `tq add` with no title words and ends the input at the "Title:" prompt without typing
- **THEN** standard error is `Title: `, a line end, and the line `tq: A title is required.`
- **AND** the command exits with status 1
- **AND** `tq list` prints `No tasks.`

### Requirement: Mistakes are reported before the title prompt
Before `add` asks for a title, the system SHALL check the due expression and the priority given to `add`, and SHALL refuse a data location under `/mnt` or one that cannot be entered, as failure-reporting says, and SHALL report such a mistake or refusal without asking. Other failures of the task database are reported after the title is entered.

#### Scenario: Bad due expression reported before the title prompt
- **WHEN** the user runs `tq add --due blah` with no title words
- **THEN** the command prints an error listing the accepted forms and exits with status 1
- **AND** the command does not print the `Title:` prompt

#### Scenario: Bad priority reported before the title prompt
- **WHEN** the user runs `tq add -p urgent` with no title words
- **THEN** the command prints an error listing the accepted priority values and exits with status 1
- **AND** the command does not print the `Title:` prompt

#### Scenario: Windows mount refused before the title prompt
- **GIVEN** the data location is under `/mnt`
- **WHEN** the user runs `tq add` with no title words
- **THEN** the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** the command does not print the `Title:` prompt
- **AND** exits with status 1
- **AND** nothing is created at that location

#### Scenario: Data location that cannot be entered refused before the title prompt
- **GIVEN** the data location holds a task database
- **AND** the user has no permission at all on the data location: not to enter it, list it or write to it
- **WHEN** the user runs `tq add` with no title words
- **THEN** standard error is the line `tq: Cannot open the data location <folder>: permission denied. Check that you may open that folder and read and write the files in it.`, with the path of the data location for `<folder>`
- **AND** the command does not print the `Title:` prompt
- **AND** no task is created
- **AND** the command exits with status 1

#### Scenario: Database that is not a task database reported after the title prompt
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq add` with no title words and types `call`
- **THEN** the command prints the `Title:` prompt
- **AND** then prints one line starting `tq: ` that names the file, says it is not a tq task database, and suggests moving it aside to start a new one
- **AND** the command exits with status 1
- **AND** the file's content is unchanged

### Requirement: The example of a time is a whole add command
When `add` refuses a due expression that names today without a time because the default time has passed, the error SHALL end with `Give a time, for example: <command>.`, where `<command>` is `tq add`, the title words given on the command line, `--due`, the words of the due expression and `17:00`, each word written so that a shell reads it back as the same word (in single quotes where a shell needs them). When a title word starts with a dash, the title words come last instead, after `--`.

#### Scenario: Example of a time without title words
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add --due today`
- **THEN** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add --due today 17:00.`
- **AND** the command does not print the `Title:` prompt
- **AND** exits with status 1

#### Scenario: Example of a time quotes a title word
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add "call mom & dad" --due today`
- **THEN** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add 'call mom & dad' --due today 17:00.`
- **AND** exits with status 1

#### Scenario: Example of a time puts a dash title word after the separator
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add --due today -- -x go`
- **THEN** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add --due today 17:00 -- -x go.`
- **AND** exits with status 1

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

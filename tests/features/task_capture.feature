Feature: Task capture
  A user captures tasks from the command line, optionally scheduled for a due
  time, with minimal typing and with stored data that survives crashes.

  Unless a scenario says otherwise, the local time is 08:00 on Tuesday
  2026-11-24 and the local time zone is UTC.

  # Requirement: Add a task from the command line

  Scenario: Title given as separate words
    Given no task has been added yet
    When the user runs `tq add write report`
    Then a task titled "write report" is created
    And the command prints the line `added #1  write report` and exits with status 0

  Scenario: Title given as a single quoted argument
    When the user runs `tq add "don't forget milk"`
    Then a task titled "don't forget milk" is created

  Scenario: Task without a due time
    Given no task has been added yet
    When the user runs `tq add buy milk` with no `--due` option
    Then the task is created with no due time
    And the command prints the line `added #1  buy milk`

  Scenario: Confirmation with a priority and a due time
    Given the local date is Tuesday 24 November 2026
    And no task has been added yet
    When the user runs `tq add call -p high --due "2026-11-25 09:00"`
    Then the command prints the line `added #1  call  [high]  (due Wed 25 Nov 09:00)`

  # Requirement: Ask for a missing title

  Scenario: Title entered at the prompt
    When the user runs `tq add` and enters `call mom & dad` at the Title prompt
    Then a task titled "call mom & dad" is created

  # Requirement: An ended or interrupted title prompt stores nothing

  Scenario: Prompt ended without a title
    When the user runs `tq add` with no title words and ends the input at the "Title:" prompt without typing
    Then standard error is `Title: `, a line end, and the line `tq: A title is required.`
    And the command exits with status 1
    And `tq list` prints `No tasks.`

  # Requirement: Mistakes are reported before the title prompt

  Scenario: Bad due value reported before the title prompt
    When the user runs `tq add --due blah` with no title words
    Then the command prints an error listing the accepted due formats and exits with status 1
    And the command does not print the `Title:` prompt

  Scenario: Bad priority reported before the title prompt
    When the user runs `tq add -p urgent` with no title words
    Then the command prints an error listing the accepted priority values and exits with status 1
    And the command does not print the `Title:` prompt

  Scenario: Windows mount refused before the title prompt
    Given the data location is under `/mnt`
    When the user runs `tq add` with no title words
    Then the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
    And the command does not print the `Title:` prompt
    And the command exits with a non-zero status
    And nothing is created at that location

  # Requirement: Reject an empty title

  Scenario: Prompt answered with an empty line
    When the user runs `tq add` and submits an empty or whitespace-only line at the prompt
    Then no task is created
    And the command prints an error saying a title is required and exits with a non-zero status

  Scenario: Only options given
    When the user runs `tq add --due +1h` with no title words and enters an empty line at the prompt
    Then no task is created
    And the command prints an error saying a title is required and exits with a non-zero status

  Scenario: Whitespace-only title argument
    When the user runs `tq add "   "`
    Then no task is created
    And the command prints an error saying a title is required and exits with a non-zero status
    And the command does not print the `Title:` prompt

  # Requirement: Schedule a task with an absolute date and time

  Scenario: Future absolute due time
    When the user runs `tq add write report --due "2026-11-25 09:00"`
    Then the task is created with a due time of 2026-11-25 09:00 local time
    And the confirmation shows that due time in local time

  # Requirement: Schedule a task with a relative offset

  Scenario: Offset in hours
    When the user runs `tq add call dentist --due +2h`
    Then the task is created with a due time two hours after the current time

  Scenario: Zero offset
    When the user runs `tq add call dentist --due +0m`
    Then no task is created
    And the command prints an error saying the due time must be in the future
    And the command exits with a non-zero status

  # Requirement: Schedule a task with a time of day

  Scenario: Time of day later today
    Given the local time is 08:00
    When the user runs `tq add stand-up --due 09:00`
    Then the task is created with a due time of today at 09:00

  Scenario: Time of day already passed today
    Given the local time is 10:00
    When the user runs `tq add stand-up --due 09:00`
    Then the task is created with a due time of tomorrow at 09:00
    And the command does not report an error

  # Requirement: Reject a due time in the past

  Scenario: Explicit past date
    When the user runs `tq add write report --due "2020-01-01 09:00"`
    Then no task is created
    And the command prints an error saying the due time is in the past
    And the command exits with a non-zero status

  Scenario: Today with a time already passed
    Given the local time is 10:00
    When the user runs `tq add review --due today 8am`
    Then no task is created
    And the command prints an error saying the due time is in the past
    And the command exits with a non-zero status

  # Requirement: A repeated due option keeps the last value

  Scenario: Second due option wins
    When the user runs `tq add call --due tomorrow 9am --due +1h`
    Then a task titled "call" is created with a due time one hour after the current time

  Scenario: Unreadable first due option is not checked
    When the user runs `tq add call --due blah --due +1h`
    Then a task titled "call" is created with a due time one hour after the current time

  # Requirement: A due value may start with a dash

  Scenario: Due value starting with a dash
    When the user runs `tq add call --due -1h`
    Then no task is created
    And the command prints an error listing the accepted due formats
    And the command exits with status 1

  # Requirement: A time skipped by a daylight-saving change moves forward

  Scenario: Due time in the daylight-saving gap
    Given the local time zone is Europe/Berlin
    And the local date is Tuesday 24 November 2026
    And no task has been added yet
    When the user runs `tq add call --due 2027-03-28 02:30`
    Then the task is created with a due time of 28 March 2027 at 03:30 local time
    And the command prints the line `added #1  call  (due Sun 28 Mar 2027 03:30)`

  # Requirement: Due times end before 31 December 9999

  Scenario: Last day of year 9999 refused
    When the user runs `tq add far --due 9999-12-31 23:59`
    Then no task is created
    And the command prints `tq: '9999-12-31 23:59' is too far in the future; tq accepts due times before 31 Dec 9999.` and exits with status 1

  Scenario: First minute of 31 December 9999 refused
    When the user runs `tq add far --due 9999-12-31 00:00`
    Then no task is created
    And the command prints `tq: '9999-12-31 00:00' is too far in the future; tq accepts due times before 31 Dec 9999.` and exits with status 1

  Scenario: Huge offset refused
    When the user runs `tq add far --due +99999999d`
    Then no task is created
    And the command prints `tq: '+99999999d' is too far in the future; tq accepts due times before 31 Dec 9999.` and exits with status 1

  Scenario: Day before the limit accepted
    Given no task has been added yet
    When the user runs `tq add far --due 9999-12-30 23:59`
    Then the command prints the line `added #1  far  (due Thu 30 Dec 9999 23:59)`

  # Requirement: Titles that start with a dash

  Scenario: Title starting with a negative number
    When the user runs `tq add -5 degrees outside`
    Then a task titled "-5 degrees outside" is created

  Scenario: Title starting with a dash after the separator
    When the user runs `tq add -- -x marks the spot`
    Then a task titled "-x marks the spot" is created

  Scenario: Title starting with a dash without the separator
    When the user runs `tq add -x marks the spot`
    Then no task is created
    And the command prints a usage error with the line `tq add: if '-x' is part of the title, write -- before the title words.` and exits with status 2

  # Requirement: A priority attached to its option is a dash word

  Scenario: Attached priority forms refused
    When the user runs each of `tq add call mom -p3`, `tq add call mom -phigh`, `tq add call mom -p=high` and `tq add call mom -pp`
    Then each prints a usage error with the line `tq add: if '<word>' is part of the title, write -- before the title words.`, with `<word>` the attached form, followed by the last line `tq add: for a priority, write -p high (with a space).`, and exits with status 2
    And `tq list` prints `No tasks.`

  # Requirement: Control characters in a title become spaces

  Scenario: Tab in a title
    When the user runs `tq add` with the single title word `a`, a tab, `b`
    Then a task titled "a b" is created

  Scenario: Line break inside a quoted title
    When the user runs `tq add` with the single title word `call`, a line break, `mom`
    Then a task titled "call mom" is created

  Scenario: Control character typed at the prompt
    When the user runs `tq add` with no title words and enters `x`, the control character Ctrl-A, `y` at the "Title:" prompt
    Then a task titled "x y" is created

  # Requirement: Options of add are written in full

  Scenario: Abbreviated option refused by add
    When the user runs `tq add report --pri high`
    Then no task is created
    And the command prints a usage error naming `--pri` and exits with status 2

  Scenario: Unknown long option refused by add
    When the user runs `tq add --urgent call`
    Then no task is created
    And the command prints a usage error naming `--urgent` and exits with status 2

  # Requirement: Reject unrecognized due formats

  Scenario: Free-text due time
    When the user runs `tq add write report --due blah blah`
    Then no task is created
    And the command prints an error listing the accepted due formats
    And the command exits with a non-zero status

  Scenario: Impossible calendar value
    When the user runs `tq add write report --due "2026-13-45 25:99"`
    Then no task is created
    And the command prints an error listing the accepted due formats and exits with status 1

  # Requirement: A date or time outside the calendar or the clock lists the accepted forms

  Scenario: Hour outside the clock refused with the accepted forms
    When the user runs each of `tq add call --due 13 pm` and `tq add call --due 0 am`
    Then each prints an error that starts `tq: '<value>' is not a real date and time.`, with `<value>` being `13 pm` and `0 am` respectively, and lists the accepted due formats
    And each exits with status 1
    And `tq list` prints `No tasks.`

  Scenario: Day outside the calendar refused with the accepted forms
    When the user runs `tq add call --due 2026-02-30 10:00`
    Then the command prints an error that starts `tq: '2026-02-30 10:00' is not a real date and time.` and lists the accepted due formats
    And exits with status 1
    And `tq list` prints `No tasks.`

  # Requirement: Task identifiers are never reused

  Scenario: Sequential IDs
    When the user adds two tasks one after the other
    Then the first is assigned an ID and the second is assigned a strictly larger ID

  # Requirement: Display times in local time

  Scenario: Confirmation uses local time
    Given the local date is Tuesday 24 November 2026
    And the local time zone is UTC+03:00
    And no task has been added yet
    When the user runs `tq add review --due "2026-11-25 09:00"`
    Then the command prints the line `added #1  review  (due Wed 25 Nov 09:00)`

  Scenario: Due time keeps its meaning when the time zone changes
    Given the local date is Tuesday 24 November 2026
    And the local time zone is UTC+03:00
    And the user has added `tq add review --due "2026-11-25 09:00"`
    When the local time zone changes to UTC+01:00
    And the user runs `tq list`
    Then the due column of the task reads `Wed 25 Nov 07:00`

  # Requirement: Stored tasks survive interrupts and crashes

  Scenario: Command interrupted during add
    When `tq add` is interrupted before it prints its confirmation
    Then storage contains either the complete new task or no new task
    And later `tq add` commands still work

  Scenario: Two terminals add at the same time
    When two `tq add` commands run at the same moment
    Then both tasks are stored with different IDs
    And neither command fails because of the other

  Scenario: First run
    Given the data location does not exist yet
    When the user runs `tq add first task`
    Then the data location is created and the task is stored

  # Requirement: Tasks are kept in the data location

  Scenario: Tasks kept in the folder XDG_DATA_HOME names
    Given `XDG_DATA_HOME` is set to an absolute path of an empty folder
    When the user runs `tq add first task`
    Then the file `tq/tq.db` exists in that folder
    And `tq list` prints the line `#1  -  -  first task`

  Scenario: Unset XDG_DATA_HOME uses the home folder
    Given `XDG_DATA_HOME` is not set
    And the home folder holds no `.local` folder
    When the user runs `tq add first task`
    Then the file `.local/share/tq/tq.db` exists in the home folder
    And `tq list` prints the line `#1  -  -  first task`

  Scenario: Empty XDG_DATA_HOME ignored
    Given `XDG_DATA_HOME` is set to the empty value
    And the home folder holds no `.local` folder
    When the user runs `tq add first task`
    Then the file `.local/share/tq/tq.db` exists in the home folder
    And `tq list` prints the line `#1  -  -  first task`

  Scenario: Relative XDG_DATA_HOME ignored
    Given `XDG_DATA_HOME` is set to the relative path `data`
    And the home folder holds no `.local` folder
    When the user runs `tq add first task`
    Then the file `.local/share/tq/tq.db` exists in the home folder
    And no folder `data` is created in the current folder
    And `tq list` prints the line `#1  -  -  first task`

  Scenario: Empty database file used as a new database
    Given the task database file exists and is empty
    When the user runs `tq add first task`
    Then the command prints `added #1  first task` and exits with status 0
    And `tq list` prints the line `#1  -  -  first task`

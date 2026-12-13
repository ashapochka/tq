Feature: Task capture
  A user captures tasks from the command line, optionally scheduled for a due
  time, with minimal typing.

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

  Scenario: Bad due expression reported before the title prompt
    When the user runs `tq add --due blah` with no title words
    Then the command prints an error listing the accepted forms and exits with status 1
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
    And exits with status 1
    And nothing is created at that location

  Scenario: Data location that cannot be entered refused before the title prompt
    Given the data location holds a task database
    And the user has no permission at all on the data location: not to enter it, list it or write to it
    When the user runs `tq add` with no title words
    Then standard error is the line `tq: Cannot open the data location <folder>: permission denied. Check that you may open that folder and read and write the files in it.`, with the path of the data location for `<folder>`
    And the command does not print the `Title:` prompt
    And no task is created
    And the command exits with status 1

  Scenario: Database that is not a task database reported after the title prompt
    Given the task database file holds text that is not a database
    When the user runs `tq add` with no title words and types `call`
    Then the command prints the `Title:` prompt
    And then prints one line starting `tq: ` that names the file, says it is not a tq task database, and suggests moving it aside to start a new one
    And the command exits with status 1
    And the file's content is unchanged

  # Requirement: Reject an empty title

  Scenario: Prompt answered with an empty line
    When the user runs `tq add` and submits an empty or whitespace-only line at the prompt
    Then no task is created
    And the command prints the prompt, then an error saying a title is required and exits with status 1

  Scenario: Only options given
    When the user runs `tq add --due +1h` with no title words and enters an empty line at the prompt
    Then no task is created
    And the command prints the prompt, then an error saying a title is required and exits with status 1

  Scenario: Whitespace-only title argument
    When the user runs `tq add "   "`
    Then no task is created
    And the command prints an error saying a title is required and exits with status 1
    And the command does not print the `Title:` prompt

  # Requirement: A repeated due option keeps the last value

  Scenario: Second due option wins
    When the user runs `tq add call --due tomorrow 9am --due +1h`
    Then a task titled "call" is created with a due time one hour after the current time

  Scenario: Unreadable first due option is not checked
    When the user runs `tq add call --due blah --due +1h`
    Then a task titled "call" is created with a due time one hour after the current time

  # Requirement: A due value may start with a dash

  Scenario: Due expression starting with a dash
    When the user runs `tq add call --due -1h`
    Then no task is created
    And the command prints an error listing the accepted forms and exits with status 1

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

  # Requirement: Due value spanning several words

  Scenario: Due words after the title
    Given the local time is 08:00 on a Tuesday
    When the user runs `tq add call dentist --due tomorrow 9am`
    Then a task titled "call dentist" is created with a due time of Wednesday at 09:00

  Scenario: Due words before the title with a separator
    Given the local time is 08:00 on a Tuesday
    When the user runs `tq add --due tomorrow 9am -- call dentist`
    Then a task titled "call dentist" is created with a due time of Wednesday at 09:00

  Scenario: Due words before the title without a separator
    When the user runs `tq add --due tomorrow 9am call dentist`
    Then no task is created
    And the command prints an error listing the accepted forms that ends with `Only 'tomorrow 9am' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.`
    And the command exits with status 1

  Scenario: Due option without a value refused by add
    When the user runs each of `tq add call --due`, `tq add call --due -p high` and `tq add --due -- call`
    Then each command prints a usage error and exits with status 2
    And `tq list` prints `No tasks.`

  Scenario: Title words on both sides of the due expression
    When the user runs `tq add call --due fri 5pm dentist`
    Then no task is created
    And the command prints an error listing the accepted forms that ends with `Only 'fri 5pm' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.`
    And the command exits with status 1

  # Requirement: Title advice only when a plain word is left

  Scenario: A broken time after a date gets no title advice
    When the user runs `tq add demo --due "2027-03-05 9:5"`
    Then no task is created
    And the command prints an error listing the accepted forms that ends with `Only '2027-03-05' reads as a due time.`
    And the command exits with status 1

  Scenario: A broken time with a separate PM gets no title advice
    When the user runs `tq add demo --due 2027-03-05 9:5 PM`
    Then no task is created
    And the command prints an error listing the accepted forms that ends with `Only '2027-03-05' reads as a due time.`
    And the command exits with status 1

  Scenario: A broken time with a dotted p.m. gets no title advice
    When the user runs `tq add demo --due 2027-03-05 9:5 p.m.`
    Then no task is created
    And the command prints an error listing the accepted forms that ends with `Only '2027-03-05' reads as a due time.`
    And the command exits with status 1

  Scenario: A broken time after at gets no title advice
    When the user runs `tq add demo --due tomorrow at 9:5`
    Then no task is created
    And the command prints an error listing the accepted forms that ends with `Only 'tomorrow at' reads as a due time.`
    And the command exits with status 1

  Scenario: A title word after a number keeps the title advice
    When the user runs `tq add --due tomorrow 3 copies`
    Then no task is created
    And the command prints an error listing the accepted forms that ends with `Only 'tomorrow' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.`
    And the command exits with status 1

  # Requirement: Confirmation names the interpreted due time

  Scenario: Weekday and date shown
    Given the local date is Tuesday 24 November 2026
    When the user runs `tq add review --due fri 5pm`
    Then the confirmation line shows the due time as `Fri 27 Nov 17:00`

  Scenario: Confirmation shows the year when it is not the current year
    Given the local date is Tuesday 24 November 2026
    When the user runs `tq add visa --due "2027-03-05 14:00"`
    Then the confirmation line shows the due time as `Fri 5 Mar 2027 14:00`

  # Requirement: Options of add are written in full

  Scenario: Abbreviated option refused by add
    When the user runs `tq add report --pri high`
    Then no task is created
    And the command prints a usage error naming `--pri` and exits with status 2

  Scenario: Unknown long option refused by add
    When the user runs `tq add --urgent call`
    Then no task is created
    And the command prints a usage error naming `--urgent` and exits with status 2

  # Requirement: The example of a time is a whole add command

  Scenario: Example of a time without title words
    Given the local time is 10:00
    When the user runs `tq add --due today`
    Then the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add --due today 17:00.`
    And the command does not print the `Title:` prompt
    And exits with status 1

  Scenario: Example of a time quotes a title word
    Given the local time is 10:00
    When the user runs `tq add "call mom & dad" --due today`
    Then the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add 'call mom & dad' --due today 17:00.`
    And exits with status 1

  Scenario: Example of a time puts a dash title word after the separator
    Given the local time is 10:00
    When the user runs `tq add --due today -- -x go`
    Then the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add --due today 17:00 -- -x go.`
    And exits with status 1

  # Requirement: Task identifiers are never reused

  Scenario: Sequential IDs
    When the user adds two tasks one after the other
    Then the first is assigned an ID and the second is assigned a strictly larger ID

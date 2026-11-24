Feature: Task capture
  A user captures tasks from the command line, optionally scheduled for a due
  time, with minimal typing and with stored data that survives crashes.

  Unless a scenario says otherwise, the local time is 08:00 on Tuesday
  2026-11-24 and the local time zone is UTC.

  # Requirement: Add a task from the command line

  Scenario: Title given as separate words
    When the user runs `tq add write report`
    Then a task titled "write report" is created
    And the command prints the new task's ID and title
    And the command exits with status 0

  Scenario: Title given as a single quoted argument
    When the user runs `tq add "don't forget milk"`
    Then a task titled "don't forget milk" is created

  Scenario: Task without a due time
    When the user runs `tq add buy milk`
    Then the task is created with no due time
    And the confirmation shows no due time

  # Requirement: Prompt for a missing title

  Scenario: Title entered at the prompt
    When the user runs `tq add` and enters `call mom & dad` at the Title prompt
    Then a task titled "call mom & dad" is created

  Scenario: Prompt answered with an empty line
    When the user runs `tq add` and submits an empty line at the Title prompt
    Then no task is created
    And the command prints an error saying a title is required
    And the command exits with a non-zero status

  # Requirement: Reject an empty title

  Scenario: Only options given
    When the user runs `tq add --due +1h` and submits an empty line at the Title prompt
    Then no task is created
    And the command exits with a non-zero status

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

  # Requirement: Reject unrecognized due formats

  Scenario: Free-text due time
    When the user runs `tq add write report --due blah blah`
    Then no task is created
    And the command prints an error listing the accepted due formats
    And the command exits with a non-zero status

  Scenario: Impossible calendar value
    When the user runs `tq add write report --due "2026-13-45 25:99"`
    Then no task is created
    And the command exits with a non-zero status

  # Requirement: Task identifiers are never reused

  Scenario: Sequential IDs
    When the user adds two tasks one after the other
    Then the first is assigned an ID and the second is assigned a strictly larger ID

  # Requirement: Display times in local time

  Scenario: Confirmation uses local time
    Given the local time zone is UTC+03:00
    When the user runs `tq add write report --due "2026-11-25 09:00"`
    Then the confirmation shows the due time in the local time zone

  Scenario: Due time keeps its meaning when the time zone changes
    Given the local date is Tuesday 24 November 2026
    And the local time zone is UTC+03:00
    And the user has added `tq add review --due "2026-11-25 09:00"`
    When the local time zone changes to UTC+01:00
    And the user runs `tq list`
    Then the due column of the task reads `Wed 25 Nov 07:00`

  # Requirement: Durable and atomic storage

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

  Scenario: Data location on a Windows mount refused
    Given the data location is under `/mnt/c`
    When the user runs `tq add first task`
    Then the command prints an error telling the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem and exits with a non-zero status
    And no task is created
    And nothing is created at that location

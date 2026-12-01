Feature: Due preview
  A user checks how a due-time expression will be read before using it,
  without creating a task.

  # Requirement: Preview a due expression

  Scenario: Preview of a valid expression
    Given the local date is Tuesday 24 November 2026 and the time is 08:00
    When the user runs `tq when fri 5pm`
    Then the command prints `Fri 27 Nov 17:00` and exits with status 0
    And no task is created

  Scenario: Preview shows the year when it is not the current year
    Given the local date is Tuesday 24 November 2026 and the time is 08:00
    When the user runs `tq when 2027-03-05 14:00`
    Then the command prints `Fri 5 Mar 2027 14:00` and exits with status 0

  # Requirement: Preview reports the same errors as add

  Scenario: Preview of an invalid expression
    When the user runs `tq when 3/4 10:00`
    Then the command prints the same ambiguity error that `tq add review --due 3/4 10:00` prints
    And the command exits with a non-zero status
    And no task is created

  Scenario: Preview of a due time followed by other words
    When the user runs `tq when tomorrow 9am call`
    Then the command prints an error listing the accepted due formats that ends with `Only 'tomorrow 9am' reads as a due time.`
    And the command exits with status 1

  Scenario: Preview of today after the default time
    Given the local time is 10:00
    When the user runs `tq when today`
    Then the command reports `tq: Today at 09:00 has already passed. Give a time, for example: tq when today 17:00.`
    And the command exits with status 1

  Scenario: Preview of a due value starting with a dash
    When the user runs `tq when -1h`
    Then the command prints an error listing the accepted due formats
    And the command exits with status 1

  # Requirement: Preview takes only the words of a due time

  Scenario: Preview with no expression
    When the user runs `tq when`
    Then standard error starts with `usage: tq when`
    And the command exits with status 2

  Scenario: Option given to preview
    When the user runs `tq when -p high`
    Then the command prints a usage error naming `-p` whose last line is `tq when: give only the words of a due time, for example: tq when tomorrow 9am.`
    And the command exits with status 2

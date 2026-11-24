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

Feature: Program help
  A user who runs tq without a command, or who asks for its version, is told what the
  program offers and which version is installed.

  # Requirement: Running tq alone shows the commands

  Scenario: No command given
    When the user runs `tq` with no arguments
    Then standard error holds the text that `tq --help` prints, with the lines for the commands `add`, `list`, `done`, `undo`, `rm`, `restore`, `purge`, `when` and `watch`
    And the command exits with status 2

  # Requirement: Show the installed version

  Scenario: Version shown
    When the user runs `tq --version`
    Then the command prints the line `tq <version>`, where `<version>` is the version that the configuration file of the installed `tq` names
    And the command exits with status 0

  Scenario: Help names the version option
    When the user runs `tq --help`
    Then the options it lists include `--version`

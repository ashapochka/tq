# Runner directives

Scenarios that pin down how the QA runner feeds a command (standard input, closed standard
output), so a change to the runner is noticed. They assert only what the specs and
`qa/README.md` promise.

## QA-055 Standard input is given to the next command only [add, errors]
- origin: R-05 (sandbox.py edited for type-checking, change gate-script-coverage); qa/README.md (`@stdin`: input for the next command); specs task-capture (prompt for a missing title, empty line refused)
@stdin first title
$ tq add
Title: added #1  first title
$ tq add
Title: <ANY>
! tq: A title is required.
[exit 1]
$ tq list
#1  -  -  first title

## QA-056 A closed output applies to the next command only [add, list, errors]
- origin: R-05; qa/README.md (`@stdout-closed`: run the next command with its output already closed); specs failure-reporting (closed output pipe)
$ tq add first
added #1  first
@stdout-closed
$ tq list
[exit 141]
$ tq list
#1  -  -  first
@stdout-closed
$ tq done 99
! tq: There is no task #99.
[exit 1]
$ tq done 1
done #1  first

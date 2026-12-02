# Runner directives

Scenarios that pin down how the QA runner feeds a command (standard input, closed standard
output), so a change to the runner is noticed. They assert only what the specs and
`qa/README.md` promise.

## QA-055 Standard input is given to the next command only [add, errors]
- origin: R-05 (sandbox.py edited for type-checking, change gate-script-coverage); qa/README.md (`@stdin`: input for the next command); specs task-capture (prompt for a missing title, empty line refused)
@stdin first title
$ tq add
! Title: <ANY>
added #1  first title
$ tq add
! Title: <ANY>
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

## QA-092 A tab and a backslash typed at the prompt are kept, and the tab becomes a space [add, list]
- origin: R-17, qa/README.md (`@stdin` escapes `\t` and `\\`); specs task-capture (control characters in a title become spaces; the prompt reads the line as typed)
@db new
@stdin x\ty\\z
$ tq add
! Title: <ANY>
added #1  x y\z
$ tq list
#1  -  -  x y\z

## QA-093 A whitespace-only answer at the title prompt is refused [add, errors]
- origin: R-17, qa/README.md (`@stdin` escape `\x20` writes a whitespace-only line); specs task-capture (prompt answered with an empty line; reject an empty title)
@stdin \x20\x20
$ tq add
! Title: <ANY>
! tq: A title is required.
[exit 1]
$ tq list
No tasks.

# Title advice after a broken time (refine-due-time-refusal)

Written in R-80 for the change refine-due-time-refusal (B-210, B-211): `add` ends a refusal
with the title advice only when the words after the readable part hold a plain word, and
`when` never gives that advice. The clock is pinned so the years are fixed. The forms text in
the refusals is the change's own wording, quoted in the `<ANY>` parts.

## QA-252 A broken time after a date gets no title advice [add, due, errors]
- origin: change refine-due-time-refusal (B-211), specs task-capture (requirement "Title advice only when a plain word is left", scenario "A broken time after a date gets no title advice"); due-expressions (requirement "A due expression in no accepted form is refused with the forms listed", scenario "Time with a one-digit minute is in no accepted form")
@clock 2026-11-24 09:00
$ tq add demo --due "2027-03-05 9:5"
! tq: Unrecognized due time '2027-03-05 9:5'. <ANY> Only '2027-03-05' reads as a due time.
[exit 1]
$ tq list
No tasks.

## QA-253 A broken time with a separate PM gets no title advice [add, due, errors]
- origin: change refine-due-time-refusal (B-211), specs task-capture (requirement "Title advice only when a plain word is left", scenario "A broken time with a separate PM gets no title advice")
@clock 2026-11-24 09:00
$ tq add demo --due 2027-03-05 9:5 PM
! tq: Unrecognized due time '2027-03-05 9:5 PM'. <ANY> Only '2027-03-05' reads as a due time.
[exit 1]
$ tq list
No tasks.

## QA-254 A broken time after at gets no title advice [add, due, errors]
- origin: change refine-due-time-refusal (B-211), specs task-capture (requirement "Title advice only when a plain word is left", scenario "A broken time after at gets no title advice")
@clock 2026-11-24 09:00
$ tq add demo --due tomorrow at 9:5
! tq: Unrecognized due time 'tomorrow at 9:5'. <ANY> Only 'tomorrow at' reads as a due time.
[exit 1]
$ tq list
No tasks.

## QA-255 A title word after a number keeps the title advice [add, due, errors]
- origin: change refine-due-time-refusal (B-211), specs task-capture (requirement "Title advice only when a plain word is left", scenario "A title word after a number keeps the title advice")
@clock 2026-11-24 09:00
$ tq add --due tomorrow 3 copies
! tq: Unrecognized due time 'tomorrow 3 copies'. <ANY> Only 'tomorrow' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.
[exit 1]
$ tq list
No tasks.

## QA-256 when gives no title advice for a broken time [when, due, errors]
- origin: change refine-due-time-refusal (B-211), specs due-expressions (requirement "A due expression in no accepted form is refused with the forms listed"); the proposal's Assumption (the "Only ... reads as a due time." sentence stays in when, the advice does not apply to when)
@clock 2026-11-24 09:00
$ tq when 2027-03-05 9:5
! tq: Unrecognized due time '2027-03-05 9:5'. <ANY> Only '2027-03-05' reads as a due time.
[exit 1]

## QA-257 A broken time with a dotted p.m. gets no title advice [add, due, errors]
- origin: change refine-due-time-refusal (B-211), specs task-capture (requirement "Title advice only when a plain word is left", scenario "A broken time with a dotted p.m. gets no title advice"); the user's answer 1a (a time-letter word counts with or without dots, as the plain word does; design decision 1a), pinned with the brief's input `tomorrow 5:30 p.m.`
@clock 2026-11-24 09:00
$ tq add demo --due tomorrow 5:30 p.m.
! tq: Unrecognized due time 'tomorrow 5:30 p.m.'. <ANY> Only 'tomorrow 5:30' reads as a due time.
[exit 1]
$ tq list
No tasks.

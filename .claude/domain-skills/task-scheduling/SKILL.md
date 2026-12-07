---
name: task-scheduling
description: Facts and judgments on how task trackers handle due, start and defer dates, all-day against timed dates, time zones and daylight saving, recurring tasks (fixed against after completion, missed occurrences, editing and ending a series), natural-language date entry, and overdue handling. Use when consulting on a date, deadline, reminder, recurrence or "today" feature of a task tracker, before a change is proposed, when reviewing its specs, or when watching a demo.
---

# Task scheduling

Research date: 2026-12-07. Facts age; say how old a claim is, and check it on the web as the subject matter expert's agent file says (Searching safely).

Numbers in brackets point to the Sources list. "Unconfirmed" marks what a source did not
state. This skill holds facts about other tools and standards, not about this product: read
the product's specs for what it does.

## Kinds of date

- Trackers expose up to four kinds of date: when work may start (defer, start, "When"), when it is planned (scheduled), when
  it is due (deadline), and when a series ends (until). Many tools collapse these into one due date. OmniFocus, Things, Org
  mode and Taskwarrior keep them apart [5][7][9][10].
- OmniFocus: a defer date is when an item becomes available; until then it is greyed out. A due date is the finish deadline.
  Items turn amber when due soon (two days by default) and red when overdue [7].
- OmniFocus inheritance: a child takes its parent's defer date if that is later than its own, and the earliest due date in
  the hierarchy applies to every child [7].
- Things: "When" is the start date. A to-do with a future When waits in Upcoming and moves to Today on that date. A Deadline
  is a separate hard date. The advice is to set When several days earlier if the work needs more than a day [10] (the support
  article read covers deadlines on repeats; the When behavior came from a search summary).
- Org mode: SCHEDULED is when you plan to start, "not an appointment". DEADLINE is when it must be finished, with a warning
  window of N days before (a default, overridable per entry). A missed scheduled item stays on every later day's agenda until
  done [9].
- Org mode: a scheduled date can carry a delay so the item appears later than its date. For a repeating item the delay
  applies to every occurrence unless the double-dash form is used, which applies it to the first only [9].
- Taskwarrior: the recurrence RFC treats the wait and scheduled dates as offsets before the due date [4]. The pages fetched
  did not define wait, scheduled or until semantics (unconfirmed from [5]).
- todo.txt: the core format defines only creation and completion dates. A due date there is an example of free-form key-value
  metadata, not a defined field [12].
- Todoist and Microsoft To Do have one date. The Todoist pages show a single "Date" field [2]; the Microsoft claim comes from
  no page read (unconfirmed).
- Judgment, not a sourced fact: a deadline is a commitment others may depend on; a start or planned date is the user's own
  intention. Tools that show both make that difference visible [9][10].

## All-day against timed

- A date with no time has to mean something. OmniFocus gives a due date without a time 5:00 PM and a defer date 12:00 AM,
  both configurable. So an "all-day" date there is a time with a per-kind default, not a pure date [7].
- Taskwarrior stores dates as UTC epoch seconds, and a date typed without a time becomes 00:00:00 local [5]. Its end-of-day
  synonym is 23:59:59 [5].
- Consequence: an all-day due date stored as midnight is overdue from 00:00 on its own day, which users may find wrong (judgment). The
  two tools above resolve it in opposite directions [5][7].
- Todoist lets a due time be fixed-zone or floating, per its help index; the page read in full did not explain floating time
  (unconfirmed detail) [2].
- Todoist's scheduler needs a colon in a time; a bare four-digit form is not recognized [2].

## Time zones and daylight saving

- RFC 5545 has three date-time forms. Floating: no zone, the same wall-clock time in any zone; the RFC says to use it only
  where that is the intended behavior. UTC: an absolute instant. Local with a named zone: wall-clock time plus the zone [6].
- RFC 5545 daylight-saving rules: an ambiguous local time (clocks fall back, an hour repeats) means the first occurrence. A
  nonexistent local time (clocks spring forward, an hour is skipped) is read with the offset in effect before the gap [6]. In
  recurrence expansion the RFC instead ignores instances whose local time does not exist, and does not count them [6]. The
  two texts look different; the recurrence text is the one that governs a repeating series.
- Taskwarrior's RFC: periods such as a day, month or year drift, because month length, year length and daylight saving vary.
  Its proposed fix is to compute each instance as the template's due date plus N periods, never as the previous instance plus
  one period [4].
- Apple Reminders before iOS 26 kept a reminder at the creating zone's clock time after travel, and users edited times by
  hand (forum reports, not Apple documentation). iOS 26 added per-reminder time zones and a global display zone (news report;
  the interaction with repeat rules is unconfirmed) [16].
- Todoist suggests "every 24 hours starting 6 am" for people who finish daily tasks after midnight [1]. It shows that "today"
  for a late-night user is a known pain.

## Recurrence

### Fixed schedule against after completion

Every major tool offers both modes, under different names [1][3][4][7][8][10][13].

| Tool | Fixed schedule | After completion |
|---|---|---|
| Todoist | "every ..." from the scheduled date | "every! ..." from the completion day [1] |
| Taskwarrior | periodic, the shipped model | "chained" is a proposal, not shipped as far as sources say [3][4] |
| OmniFocus | Repeat Every | Defer Another (start date), Due Again (due date) [7] |
| Org mode | plain repeater | restart-from-completion repeater [8] |
| Things | fixed schedule | after completion [10][11] |
| Tasks.org | from the due date | from the completion date [13] |
| TickTick | from the due date | "repeat from completion date" (2013 post, search summary only) [17] |
| Microsoft To Do | fixed only, per user reports; no official statement found [15] | not offered (unconfirmed) |

- Todoist example: "every 3 months" on 10 January goes to 10 April even if finished late. "every! 3 months" finished on 20
  January goes to 20 April [1].
- Rule of thumb from the docs: fixed schedule for bills and fixed events; after completion for maintenance with a gap, such
  as a check-up every N weeks [7][13]. OmniFocus separates "a gap since last done" (Defer Another) from "must be done within
  N after finishing" (Due Again) [7].
- Taskwarrior RFC example: a lawn mowed four days late should be due again in seven days, not three; the periodic model keeps
  the original cycle [4].
- Things 3.23 lets users complete a repeating to-do early. Before, the template could not be completed and the real copy did
  not appear until its start date. Now fixed-schedule repeats move to the next interval after the current one, and after-
  completion repeats restart from the finish date [11] (secondary source).
- RFC 5545 is a calendar format with no concept of completion: every recurrence rule in it is fixed schedule, and an after-
  completion series must be modeled by the application [6] (inference; unconfirmed in the text).

### One template with copies, or one live task

- Taskwarrior keeps a hidden template (status recurring) and visible instances, each holding the template's UUID as parent.
  The template's mask has one character per generated instance (pending, completed, deleted, waiting) and stops duplicates. A
  limit setting (default 1) caps how many future instances exist, and completing one does not generate the next right away
  [3].
- The RFC's own criticism of that design: the mask grows without bound, instance edits do not propagate cleanly (its
  propagation section is marked TBD), waiting a template does not carry to children, instances cannot expire individually,
  and instances created on two devices collide because their UUIDs differ [4].

### Missed occurrences

- Org mode gives the clearest three-way split. The plain repeater moves by exactly one interval, so a task several intervals
  late stays overdue after each completion. The catch-up repeater moves by as many intervals as needed to land in the future,
  skipping missed ones. The restart repeater counts from the completion day [8].
- Org mode rent example: after three unpaid months, marking a monthly plain repeater done leaves it overdue; the user must
  mark it done repeatedly or use a catch-up repeater [8].
- Todoist "every": if the next date would also be in the past, it moves to a future date, so missed ones are skipped. An
  overdue daily task completed today goes to tomorrow [1].
- Todoist caution: rescheduling a recurring task by hand and then completing it computes the next date from the new date,
  which can skip occurrences (search summary; the page read confirms only the overdue rules) [1].
- Microsoft To Do, forum reports only (mixed quality): no real skip; users edit the date by hand; some report that "skip to
  current" then "done" completes the next one as well [15]. The Microsoft Graph Planner docs reportedly say today's date is
  not used when computing recurring due dates, so late work is not lost (search summary, not read directly) [15].
- Tasks.org says nothing about missed occurrences [13].

### Editing one occurrence, or the series

- Things: changes go to the template; since 3.23 a single copy can be rescheduled like a normal to-do, by date picker or drag
  [10][11].
- Todoist: changing the time through the scheduler affects only the next occurrence; editing the date text changes all of
  them [1].
- Taskwarrior: instance edits are meant to propagate, but the RFC says they do not do so cleanly [4]; the recurrence page
  says instance changes usually reach the template [3].
- RFC 5545 model: one rule plus exception dates and override components keyed by recurrence id. The excerpts read did not
  give their details (unconfirmed) [6].

### Ending a series

- Todoist: an end date, a duration ("for 3 weeks"), or a from-until range [1].
- Tasks.org: never, on a date, or after a count of completions [13].
- Taskwarrior: an until date on the template [3].
- Things: Pause stops new copies until resumed; Stop turns the template into a plain to-do [10].
- RFC 5545: at most one of an end date or a count per rule. The end date must match the start's type: a date or floating
  start takes a date or floating end; a UTC or zoned start takes a UTC end [6].
- RFC 5545, monthly on the 31st: instances with no such date in that month are ignored and not counted [6]. Many trackers
  clamp to the last day instead (unconfirmed for any named product).

## Natural-language date entry

- Todoist accepts a date typed after the task name (up to 150 characters), highlights the recognized words, and lets the user
  click one to undo it. It supports many languages, not all [2].
- Todoist "next <weekday>": if the weekday has not come yet this week, "next" means the one in the following week. Documented
  example: on Monday 20 October, "next Tuesday" is 28 October, skipping 21 October [2]. Users may read it as the nearest
  Tuesday (judgment, unconfirmed).
- Todoist lets the user choose which day "next week" and "weekend" mean [2].
- Todoist lists several numeric formats but does not state which wins when both readings are valid, such as 12/01 [2].
- Taskwarrior input must match its date-format setting (default year-month-day); ISO 8601 always works. A loose format can
  clash with other syntax, such as task id ranges [5].
- Taskwarrior synonyms: today, tomorrow, yesterday and start of day are 00:00:00; end of day is 23:59:59; a weekday name
  means the next such day after today; a month name means the 1st of that month; "later" and "someday" are a far-future date;
  period-edge words exist (start or end of week, month), with a next or previous prefix. A calculator command shows what a
  synonym resolves to [5].
- dateparser, a Python library, for comparison: English with no locale order falls back to month-day-year, so 01/02/2023 is 2
  January; a setting changes the order. A setting resolves partial dates toward past, future or the current period. Another
  sets the "now" that words like "tomorrow" are relative to (read via search summary) [14].
- Relative to now against relative to today: "in 2 hours" needs the instant, while "in 2 weeks" may keep or drop the time of
  day. Taskwarrior shows both: "now" keeps the time, "today" is midnight, end of day is 23:59:59 [5]. Whether "in 2 weeks"
  keeps the time of day in Todoist is unconfirmed [2].
- Todoist recurrence text combines with start and end phrases but not with two patterns at once; a single time applies to all
  listed weekdays [1].

## Overdue, rescheduling, and what "today" means

- Todoist shows overdue in red. A Reschedule action sits next to the Overdue section on the web, or top right on mobile; in
  filter or label views it shows only when grouped by date [2]. Postponing an overdue task moves it to tomorrow, not today
  [1].
- OmniFocus: due soon amber, overdue red, threshold adjustable [7].
- Org mode: scheduled items keep appearing on today's agenda until done; deadlines show a warning window before the date and
  keep warning after it until done [9].
- Things: no bulk reschedule is described in the pages read (unconfirmed).
- "Smart reschedule" features that suggest new dates for overdue tasks were not found in the sources (unconfirmed).
- "Today" near midnight: no source defines a configurable day-start hour. Todoist's workaround suggests that "today" follows
  the clock [1]. Taskwarrior's "today" is a fixed 00:00:00 of the current local date [5]. A rollover-hour setting for late-
  night users is a design idea with no source.

## Pitfalls

1. A date without a time means different times in different tools: 5 PM due and midnight defer in OmniFocus [7]; midnight in
   Taskwarrior [5]. Overdue at 00:00 for an all-day due date feels wrong.
2. Repeating from the due date after a long absence yields a task due in the past or a burst of overdue tasks. Repeating from
   completion drifts the schedule off the calendar [1][4][8].
3. "next Friday" and "next week" are read differently by users and by tools [2].
4. A numeric date such as 12/01 depends on locale, and a library's default may be US order [14].
5. Floating times on a travelling user fire at odd hours; fixed-zone times fire at the wrong local hour. Apple users
   complained for years before iOS 26 [16].
6. Monthly rules on the 29th to 31st: the RFC drops those months [6]; other tools clamp (unconfirmed).
7. Daylight saving: a due time in the skipped hour has no instant; a time in the repeated hour has two [6]. Adding 24 hours
   differs from adding one day across a change [4][6].
8. Template-plus-copies models are hard to edit: edits that do not propagate, an unbounded mask, sync collisions [4]; Things
   users could not complete a repeat early until 3.23 [11].
9. Combining a due date with a completion-based mode can silently change behavior; OmniFocus users report that a due date can
   override a defer-based repeat, with conflicting forum answers (secondary) [7].
10. Skipping one occurrence is poorly supported in some tools; users hand-edit dates [15].
11. Rescheduling by hand before completing a recurring task changes the series' next date [1].

## Questions to ask of a feature

1. Which date kinds does it add (due, start, planned, deadline), and can a user tell them apart? A separate planned date is a
   third concept that users blur with start [7][9][10].
2. What does a date with no time mean, and when exactly does it become overdue? Faking midnight or 5 PM makes the overdue
   logic dishonest [5][7].
3. Whose clock and zone apply, and what happens when the user travels or when daylight saving skips or repeats an hour? The
   RFC's first-of-two and offset-before-the-gap rules are a reference point [6].
4. For a recurrence: fixed or after completion, are both named clearly, and what does a missed occurrence do (pile up, skip
   to the future, restart)? Catch-up avoids a heap of overdue copies but hides that work was missed; one-step advance keeps
   the heap visible [1][8].
5. Is each occurrence derived from the series' anchor or from the previous one? Only the anchor avoids month-length and
   daylight-saving drift [4]. What happens on the 29th to 31st: clamp or skip [6]?
6. Can one occurrence be edited, skipped or completed early without damaging the series, and how is a series ended or paused
   (date, count, stop, pause) [10][11][13]?
7. Does a template with generated copies, or one live task with a rule, fit the feature? The first costs propagation, masks
   and sync collisions; the second costs per-occurrence history and editing one future copy [3][4].
8. For typed dates: which words are accepted, what does a bare or "next" weekday mean, and how is 12/01 resolved? Is the
   resolved date shown back to the user so a wrong guess is visible at once [2][5][14]?
9. What is "today", near midnight and for a late-night user, and would a rollover hour earn its extra setting (no source; a
   judgment)?
10. How does a user see and clear a backlog of overdue tasks: days-late listing, one bulk move, and where a postponed task
    lands (tomorrow, not today) [1][2]?

## Sources

1. Todoist Help, "Introduction to recurring dates", https://www.todoist.com/help/articles/introduction-to-recurring-dates, fetched 2026-12-07
2. Todoist Help, "Introduction to dates and time" (read together with its search-result summaries for time-zone options), https://www.todoist.com/help/articles/introduction-to-dates-and-time-q7VobO, fetched 2026-12-07
3. Taskwarrior docs, "How Recurrence Works", https://taskwarrior.org/docs/recurrence/, fetched 2026-12-07
4. Taskwarrior design RFC, "Recurrence", https://djmitche.github.io/taskwarrior/rfcs/recurrence.html, fetched 2026-12-07
5. Taskwarrior docs, "Date & Time", https://taskwarrior.org/docs/dates/, fetched 2026-12-07
6. IETF RFC 5545, "Internet Calendaring and Scheduling Core Object Specification (iCalendar)", https://datatracker.ietf.org/doc/html/rfc5545, fetched 2026-12-07
7. Omni Group, "OmniFocus for Mac 2.7: Dates and Times", https://support.omnigroup.com/documentation/omnifocus/mac/2.7/en/dates-and-times, fetched 2026-12-07
8. Org mode manual, "Repeated tasks", https://orgmode.org/manual/Repeated-tasks.html, fetched 2026-12-07
9. Org mode manual, "Deadlines and Scheduling", https://orgmode.org/manual/Deadlines-and-Scheduling.html, fetched 2026-12-07
10. Cultured Code, Things support article on repeating to-dos, https://culturedcode.com/things/support/articles/2803564/, fetched 2026-12-07
11. iDropNews, "Things 3 Finally Fixes Its Most Infuriating Flaw" (Things 3.23, secondary source), https://www.idropnews.com/news/things-3-repeating-tasks-update-2026/267466/, fetched 2026-12-07
12. todo.txt format repository, https://github.com/todotxt/todo.txt, fetched 2026-12-07
13. Tasks.org, "Recurrence", https://tasks.org/docs/recurrence, fetched 2026-12-07
14. dateparser documentation, "Settings", https://dateparser.readthedocs.io/en/latest/settings.html (read via search summary, not fetched in full), fetched 2026-12-07
15. Microsoft Tech Community To Do forum threads on recurring tasks (user reports, secondary), https://techcommunity.microsoft.com/t5/microsoft-to-do/completing-an-old-daily-recurring-todo-i-want-to-advance-due/m-p/3072618, fetched 2026-12-07 (search summary only)
16. Apple Support Communities, "Time zone support for Reminders", https://discussions-cn-prz.apple.com/thread/255105999 and 9to5Mac, "iOS 26's Reminders app got a new feature inspired by Calendar", https://9to5mac.com/2025/12/22/ios-26s-reminders-app-got-a-new-feature-inspired-by-calendar/, fetched 2026-12-07 (search summaries only)
17. TickTick blog, "Repeat your tasks upon completion date", https://blog.ticktick.com/2013/10/29/repeat-your-tasks-upon-completion-date/, fetched 2026-12-07 (search summary only)

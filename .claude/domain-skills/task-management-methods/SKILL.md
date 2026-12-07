---
name: task-management-methods
description: Sourced facts on personal task management methods (GTD, Kanban, Eisenhower, Ivy Lee, Autofocus), how trackers model priority, projects, tags, dependencies and task states (including removal, undo and purge), plain-text capture formats, and why people abandon trackers. Use when judging a proposed feature of a minimalist task tracker, reviewing a change's specs in this area, or watching a demo.
---

# Task management methods and the task model

Research date: 2026-12-07. Facts age; say how old a claim is, and check it on the web as the subject matter expert's agent file says (Searching safely).

Cite a fact by its source number, for example [1]. "Unconfirmed" means no readable source
backed it. Most sources are vendor, blog or opinion pages, not research; some are only
search-result summaries (the source list says which).

## What the methods share

- Personal methods differ in ceremony but share a core: capture everything quickly,
  decide what is actionable, pick a small set to do now, and review regularly. Review is
  where systems most often break [5][6][7].
- The minimal state set seen across tools is open, done and removed. Richer tools add
  waiting, someday and cancelled [3][11][12].
- Abandonment is mostly about fit and review, not missing features; the sources are
  opinion, so treat the causes as plausible, not proven [7][8][17].

## Methods

### GTD (Getting Things Done)

- The official site gives five steps: capture (collect what has your attention), clarify
  (is it actionable? if yes, define the next action and any project; if no, discard, file
  as reference or put on hold), organize, reflect (review often) and engage (choose what
  to do) [5].
- A next action is the next physical, visible step. Setup guides suggest sorting next
  actions by context (calls, computer, office, home, errands, anywhere), and say context
  lists are optional: one single next-actions list is acceptable [6].
- Someday/Maybe holds things you might do with no current commitment. The only commitment
  is to look at the list in the weekly review [6].
- The weekly review covers every actionable list: next actions, waiting for, someday/maybe
  and projects. It includes emptying the inbox, marking finished actions, checking that
  each project has at least one next action, and promoting or deleting someday/maybe
  items [6]. The wording and order of the review checklists differ between years [6].
- A project is any outcome that needs more than one step, and each one needs at least one
  next action [5][6].

### Kanban and Personal Kanban

- Two rules: make work visible, and limit work in progress (WIP) [9].
- The limit applies to tasks being worked on now, not to total commitments [9].
- Suggested starting limits in secondary sources are three, or three to five [9]. The
  Personal Kanban primer page was only an index; the claims come from search-result
  summaries, so treat the numbers as soft [9].

### Eisenhower matrix

- Tasks are rated on importance and urgency and placed in four quadrants: do now,
  schedule, delegate, drop [10].
- Popular accounts credit Stephen Covey for the box form; this is a secondary claim [15].
- One criticism: two levels of importance are too coarse; one writer proposes a finer
  scale sorted by priority first and date second [15]. This is a single blog's view.
- No source measured "priority inflation" directly: unconfirmed.

### Ivy Lee and "most important tasks"

- List the day's tasks in order of importance and work through them one at a time as the
  day allows. The advice is credited to the consultant Ivy Lee and Charles Schwab [10].
  Todoist's guidance echoes it: mark your three most important tasks with the top
  priority [14].
- The rule "at most six, carry the rest over" is commonly told with this method, but no
  source confirmed it: unconfirmed.

### Time blocking and Pomodoro

- Time blocking (tasks assigned to calendar slots): no source read for details:
  unconfirmed [10]. Pomodoro: 25 minutes of work, 5 of break, a longer break after
  four rounds [10].

### Autofocus

- Tasks are written in order in a notebook; the user goes through the list by mechanical
  rules and picks what to work on. It deliberately avoids categories, due dates and
  priorities, as a reaction to ranking by one's opinion of importance. Mark Forster
  revised it several times (AF1, AF2, Final Version) [16].
- The exact rules were not confirmed because the primary page redirected: unconfirmed.
  Wikipedia, as quoted in search results, says Forster died on 12 October 2025 [16].

## Priority and urgency

Trackers model priority in three ways: a few fixed levels, a computed urgency score, or a
manual order.

- Taskwarrior computes urgency as a weighted sum. Defaults: the +next tag 15, due date 12,
  blocking other tasks 8, priority H/M/L 6.0/3.9/1.8, scheduled 5, active 4, age 2,
  annotations 1, tags 1, having a project 1, waiting -3, blocked -5. All coefficients can
  be changed. The docs advise starting with the defaults, changing in small steps and
  avoiding a term that dominates [1].
- todo.txt: priority is a capital letter in parentheses at the start of a line, such as
  (A). Completed tasks often lose it, so the format suggests keeping it as a key:value
  pair [2].
- Todoist shows its top priority in red and suggests it for your three most important
  tasks. Tasks without a date do not appear in Today or Upcoming [14]. Its other levels
  were not confirmed from the page.
- Things: no priority field in what was read; it uses lists (Inbox, Today, Anytime,
  Someday, Upcoming) and deadlines [12]. Whether it has no priority field anywhere else:
  unconfirmed.
- Autofocus shows manual order, or no priority at all, as a deliberate design choice [16].
- What users actually use: no usage survey for priority fields was found. A UBC study of
  personal task management reports large individual differences and that many people
  still prefer paper; only a search-result summary was read [8]. "Most people use few
  levels" is unconfirmed.
- A computed score ranks well but needs tuning and is hard to explain; fixed levels or a
  manual order are easier to explain (judgment from [1][14]). No evidence says whether
  no-priority lists work for most people [16].

## Projects, tags, contexts, sub-tasks and dependencies

- Taskwarrior: project is an attribute (project:Home); a tag is one word with no spaces,
  added with +name; dependencies enter the urgency score as blocking and blocked terms
  [1][11].
- todo.txt: projects are +word and contexts are @word, both case-sensitive, any number per
  task; other metadata is key:value with no whitespace [2].
- Things: areas, projects, headings and tags are the structure; through its URL commands,
  a tag must already exist before it can be applied [12].
- GTD contexts were designed around places and tools, and the official guides call them
  optional [6].
- A minimal model as seen in these tools: title, state, optionally one project (or tags),
  optionally a due date. Sub-tasks and dependencies are the first things a lean tool
  drops, and the urgency table shows blocking and blocked add weight only where
  dependencies exist [1]. This is a judgment from the sources, not a stated rule.

## States and lifecycle

- Taskwarrior: pending, completed, deleted (no longer relevant, or done by someone else)
  and waiting (hidden until a wait date). Recurring is listed but undefined on the page
  read [11].
- Org mode: two states by default, TODO and DONE. Users define sequences; a vertical bar
  separates "still needs action" from "finished" states, and without the bar the last
  keyword counts as done. State changes can be logged with a timestamp [3][4]. CANCELED
  and WAIT do not appear on the manual page that was read [4].
- Things: Someday holds deferred items; the Logbook holds completed and cancelled items,
  so cancelled is a distinct end state in its model [12]. A trash is not mentioned on the
  page read [12].
- Todoist: there is no trash for tasks; deleted tasks come back only from a backup made
  before the deletion. Completed tasks can be shown and restored by unchecking them.
  Archived projects and completed tasks are not in backups [13].
- todo.txt: done is a lowercase x at the start of the line, with an optional completion
  date [2].
- Reopen: Todoist un-completes by unchecking [13]; other tools: unconfirmed.
- Undo: Taskwarrior is believed to have an undo command, but the doc page failed to load:
  unconfirmed [11].
- Soft delete and purge: Taskwarrior's "deleted" is a status, not an erasure, so it acts
  as a soft delete [11]. Its purge behavior: unconfirmed. Archive as a separate state was
  not covered by any source beyond Things' Logbook [12]; treat other claims about it as
  unconfirmed.
- A waiting state with a return date is a simple form of GTD's Waiting For and of
  Taskwarrior's wait [6][11].

## Capture speed and plain-text formats

- GTD starts with capture into a trusted collection tool, with no organizing yet [5].
  Things sends a new item to the Inbox when no list or date is given [12].
- todo.txt: one line, one task, readable and editable in any editor; the syntax is the
  whole database [2].
- Taskwarrior documents JSON import and export, a task representation, and hooks (from
  its docs index) [11].
- Trade-off: plain text needs no migration but has no enforced schema. Rules such as a
  case-sensitive +project or a priority that must come first are conventions [2].

## What minimalism trades away

- No priority score: no automatic ordering; the user orders by hand or by date.
- No review prompt: GTD's reflect step needs a nudge a tool does not give by itself [5][6].
- No dependencies: blocked work is invisible, yet Taskwarrior weights it strongly [1].
- No recurrence, reminders or sync: common reasons to choose richer apps (judgment, not
  source-confirmed). Taskwarrior's docs list recurrence and sync as separate topics [11].
- No trash: a mistaken delete is recoverable only from a backup, as in Todoist [13].
- Gain: fast capture, a small mental model, fewer places to put a task.

## Why people abandon trackers

All causes are qualitative; no survey with numbers was found, so numeric abandonment
rates are unconfirmed.

- The system does not fit the person or the workflow [7].
- Tasks are captured but the list is not reviewed [7].
- People expect a list to guarantee that priorities get done [17] (coaching article,
  opinion, search summary only).
- Anxiety from deadline focus and interface choices [8] (newsletter claim, opinion).
- Upkeep: an app does not make you productive by itself and needs ongoing effort [8]
  (essay).
- Individual differences: researchers suspect electronic task tools do not fit a wide
  range of people, and many prefer paper [8].
- Gap between planned and done: one commentary cites research that few reported
  accomplishments had been on a to-do list; the study was not verified: unconfirmed [8].

## Pitfalls

- Priority levels drift toward "everything is high"; scores like Taskwarrior's need
  tuning, and one term can dominate [1]. No source measured the drift: unconfirmed.
- Capture without review turns the list into a graveyard [7].
- A missing trash, or a delete that cannot be reversed, makes mistakes costly [13].
- A tag or project that must exist first, or case sensitivity (+Home against +home),
  causes silent duplicates [2][12].
- A task with no date can vanish from date-based views [14].
- Completed lines losing their priority in todo.txt tools [2].
- Treating a project as a task: GTD says a project needs a concrete next action [6].
- Counting all tasks against a WIP limit misleads; it applies to active tasks [9].
- Org mode without a done-state bar treats the last keyword as done, which may
  surprise [4].

## Questions to ask of a feature

1. Does it serve capture or review? Capture without review is the main failure mode, so
   ask which side the feature strengthens [5][6][7].
2. How many states does it add, and is each end state (done, cancelled, removed)
   distinguishable in history and in lists [3][11][12]?
3. Can the user get back from a mistake: reopen a done task, restore a removed one? Is
   there a separate, explicit way to erase for good [11][13]?
4. Does it need a field at capture time, or can a task be added in one line and clarified
   later [5][12]?
5. For priority or ordering: can the user explain why task A sorts above task B in one
   sentence? Would a computed score need tuning [1][14]?
6. Does it depend on a name existing first, or on case, so that a typo creates a silent
   duplicate [2][12]?
7. Does a task with a missing field (no date, no project) disappear from a view where
   the user expects it [14]?
8. Is the structure it adds (sub-tasks, dependencies, contexts) one that the sources
   call optional or first to drop [1][6]?
9. Does it keep data readable outside the tool, or does export lose fields [2][11]?
10. Does it assume a habit (weekly review, WIP limit) that the user must keep up, and what
    happens when they do not [6][7][9]?

## Sources

1. Taskwarrior documentation, Urgency. https://taskwarrior.org/docs/urgency/ - fetched 2026-12-07
2. todo.txt format repository (README with format rules). https://github.com/todotxt/todo.txt - fetched 2026-12-07
3. Org mode manual, TODO Extensions. https://orgmode.org/manual/TODO-Extensions.html - fetched 2026-12-07
4. Org mode manual, Workflow states. https://orgmode.org/manual/Workflow-states.html - fetched 2026-12-07
5. David Allen Company, What is GTD. https://gettingthingsdone.com/what-is-gtd/ - fetched 2026-12-07
6. David Allen Company, weekly review checklists and setup guides (via search result summary of gettingthingsdone.com PDFs, e.g. https://gettingthingsdone.com/wp-content/uploads/2014/10/Weekly_Review_Checklist.pdf) - fetched 2026-12-07
7. Zapier, why you hate every to-do list app. https://zapier.com/blog/why-you-hate-every-to-do-list-app/ - fetched 2026-12-07
8. UBC task management research (Haraty et al., https://www.cs.ubc.ca/~joanna/papers/GI2012_Haraty.pdf; PDF not readable, used search-result summary), with TechCrunch essay and Five Finds newsletter as listed in the same search - fetched 2026-12-07
9. Personal Kanban sources (Personal Kanban site https://www.personalkanban.com/pk/primer/ index only; claims from search summary of Lean Enterprise Institute, Any.do and others) - fetched 2026-12-07
10. Wikipedia, Time management. https://en.wikipedia.org/wiki/Time_management - fetched 2026-12-07
11. Taskwarrior documentation, Terminology and docs index. https://taskwarrior.org/docs/terminology/ and https://taskwarrior.org/docs/ - fetched 2026-12-07
12. Things (Cultured Code) URL scheme support article. https://culturedcode.com/things/support/articles/2803573/ - fetched 2026-12-07
13. Todoist help, backups and viewing completed tasks (search result summary of https://www.todoist.com/help/articles/download-or-restore-backups-in-todoist) - fetched 2026-12-07
14. Todoist help, introduction to priorities. https://todoist.com/help/articles/introduction-to-priorities-UVUXaiSs - fetched 2026-12-07
15. Eisenhower matrix critiques (LessWrong post https://www.lesswrong.com/posts/dJQ7BFz9ZPqstP3an; Todoist and ClickUp pages, vendor material) via search - fetched 2026-12-07
16. Autofocus (Mark Forster site and Wikipedia, via search summary; https://markforster.squarespace.com/blog/2009/6/27/autofocus-2-time-management-system-af2.html redirected and was not read) - fetched 2026-12-07
17. Inc., Why most people don't accomplish their priorities. https://www.inc.com/matt-plummer/why-most-people-dont-accomplish-their-priorities.html - fetched 2026-12-07 (search summary only)

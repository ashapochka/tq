---
name: task-notifications
description: Reminders and notifications in task trackers - reminder kinds, delivery channels (including what command-line tools do), snooze and dismiss, quiet hours and alert fatigue, delivery reliability of a daemon against checks on demand, and the wording and accessibility of a reminder. Use when a proposed feature, spec or demo touches reminders, due-date alerts, notifications, snoozing, digests or scheduled checks.
---

# Task notifications

Research date: 2026-12-07. Facts age; say how old a claim is, and check it on the web as the subject matter expert's agent file says (Searching safely).

Numbers in brackets are the sources at the end. "Unconfirmed" means the research found no
source for the claim, or read only a search summary or general knowledge. Sources 12, 14,
15 and 18 were read only as search summaries, and 17 gave no body text, so facts resting
on them are weaker. No source read covers Windows toasts from inside WSL.

## Reminder kinds

- Todoist adds an automatic reminder to any task with a date and time, set relative to the
  due time. Its lead time and channel can change, or it can be turned off. A date-only
  task gets no automatic reminder [1].
- Todoist custom reminders are either a fixed date and time or "N before the task". The
  free plan allows one custom reminder per task; paid plans allow several [1].
- Todoist: a fixed-time custom reminder on a recurring task fires only once. One per
  occurrence needs a relative or a recurring reminder. This is a known trap [1].
- Todoist location reminders fire on arrival at a place and need location services on the
  device [1][2]. An "urgent" full-screen alarm exists on some mobile platforms, is paid,
  and is absent on web and desktop [1].
- TickTick allows up to 5 reminders per task (store listing), with presets such as "30
  minutes before" and a custom "X minutes, hours or days before" [15]. A "Reminder" without
  a time gets a default time, for example 9:00 (old blog post) [15]. How TickTick treats
  all-day tasks: unconfirmed.
- Things: through its URL scheme a reminder is added when the `when` value carries a time,
  in the local time zone. A date-only value is only a schedule day. Deadlines are dates
  without times and are not reminders [16]. The Things app's own all-day behavior:
  unconfirmed.
- Microsoft To Do: the due date is date-only by design; the reminder is a separate field
  with an exact time. Choices are later today, tomorrow, next week, or a picked date and
  time (secondary sources) [13]. A default reminder time for all-day tasks: unconfirmed.
- Microsoft To Do on Android creates a recurring task's next occurrence only after the
  previous one is completed, so its reminder cannot fire before that [13].
- iCalendar (VALARM, RFC 5545): an alarm trigger can be relative to the start or the end of
  the item, with a parameter to choose which (default start) [19]. Absolute triggers,
  repeat counts and the action types (audio, display, email): general knowledge,
  unconfirmed.

Reading across them, "reminder" splits into four design choices: how the time relates to
the task (absolute, relative to due, relative to start); how many per task; what default
applies to a task with no explicit reminder; and what happens for a date-only task (a
clock-time default such as a morning hour, or no reminder). Both answers to the last one
are seen in practice [1][15].

## Channels

- Todoist offers desktop, mobile push and email per account, with a test button for each
  channel [1][2].
- Windows toast: a local app notification can carry buttons, text, images and quick reply.
  Microsoft says it should save the user time and should not distract or add work [4]. It
  can launch the app or run a background action, console apps are supported, and elevated
  (administrator) apps cannot send or receive app notifications [6].
- Windows: a tag plus a group identify a scheduled toast, so it can be cancelled or
  replaced later [5]. Microsoft's own example is a reminder-style toast with action
  buttons [4][6].
- freedesktop (Linux): the specification defines passive popups over D-Bus, not modal
  boxes. A notification carries actions (id and label pairs), an expiry in milliseconds
  (0 never, -1 server default), hints and an urgency [3].
- freedesktop: a server may ignore actions if it lacks the `actions` capability, and a
  client must not rely on getting the action signal. A `persistence` capability keeps a
  notification until acknowledged, but servers may lack it. Clients can ask the server for
  its capabilities first [3].
- `notify-send` supports urgency levels, an icon and light body markup [9]. Its expiry and
  action options are in its manual page, which was not read [9].
- macOS and iOS have interruption levels (passive, active, time sensitive, critical),
  grouping into threads and scheduled summaries. This is general knowledge, since the
  guideline page did not load: unconfirmed [17].
- Email is a channel in Todoist [1] and a VALARM action type (unconfirmed [19]). For a
  local tool it needs a mail setup.
- A calendar feed (ICS) lets any calendar app raise alarms through VALARM. Whether clients
  honor alarms from a subscribed feed varies: unconfirmed.
- Windows toasts sent from a Linux process inside WSL: no source read covers it,
  unconfirmed.

### What command-line tools do

- Taskwarrior: hooks (`on-launch`, `on-add`, `on-modify`, `on-exit`) are scripts that
  receive tasks as JSON, and a non-zero exit stops processing. They run when a command
  runs, not on a clock, so they do not make reminders by themselves [7].
- Taskwarrior pattern: a cron job exports tasks, picks those with a due date and writes
  them into another engine. One author converts them to GNU Remind lines every 5 minutes,
  rewrites the file only if it changed, and restarts the Remind daemon through a file
  watcher (incron) [8].
- Taskwarrior pattern: a script reads pending tasks and calls `notify-send` from cron. Its
  author calls it only an idea. Cron jobs lack the desktop session, so such scripts must
  set the D-Bus session address and the display first [18][9].
- `at` and `atq` schedule one future command per reminder. The `at` daemon must be running,
  not only installed. Errors sent to /dev/null make a failed scheduling silent, and a
  "clear all" that removes every queued job is a hazard [9].
- calcurse: a background daemon issues reminders of upcoming appointments. It stops when
  the interactive interface is entered, has an optional log file, and a status flag shows
  running instances. Its `--next` prints the next appointment within 24 hours and the time
  left, meant for a status bar or a prompt. Key names changed between versions [10].
- Remind is a daemon-style calendar tool that reads rule files and runs popups or commands.
  Its own page could not be fetched, so its flags are unconfirmed; the Taskwarrior blog
  shows it popping alerts through a helper [8].

## Snooze, dismiss, complete and nagging

- Todoist snooze is on mobile only, not on web or desktop; after a snooze the user picks a
  later interval [1][2].
- Microsoft's toast guidance: buttons let the user finish a task inside the notification;
  the sample is an event reminder with an action button and a "Dismiss" button. A
  background action should not open the app [4].
- Microsoft: clear stale notifications once the user has handled the item elsewhere, so
  the notification center stays trustworthy [4].
- Dismiss and complete differ: dismissing removes the notification, completing changes the
  task. Fixed snooze choices (such as 10 minutes, 1 hour, tomorrow) plus a custom time are
  the common set. The sources confirm only the mobile snooze, not the exact choice lists:
  unconfirmed.
- Repeated nagging until acknowledged: Todoist's "urgent" alarms are the nearest [1]. The
  freedesktop `persistence` capability keeps a popup until acknowledged, if the server has
  it [3]. Research warns that repeated identical alerts lower response; one secondary
  source cites a 30% fall in acceptance per repeat, not checked against the study [11].

## Quiet hours, digests and notification fatigue

- Windows 11 Focus Sessions suppress extra notifications. Apps can detect a session and
  quieten themselves, or place the notification straight into the notification center
  without an alert. Microsoft warns that too many interruptions make users turn the
  channel off [4].
- Windows Focus Assist blocks Todoist by default until it is allowed. Do Not Disturb and
  Focus modes on macOS, Windows, iOS and Android can all suppress alerts [2][13].
- Apple summaries group low-priority notifications into a scheduled digest, and
  time-sensitive ones can break through Focus: general knowledge, unconfirmed [17].
- Alert fatigue (AHRQ): busy workers become desensitized and dismiss alerts, critical ones
  included. Most alerts are inconsequential, so ignoring them is rational. Fixes: cut
  low-value alerts, make them fire only when relevant, tier by severity, and make only the
  top tier interruptive [11]. The evidence is from clinical settings, not task trackers.
  Habituation belongs to the same family as desensitization (secondary source) [11].
- Interruption research (Mark and others, CHI 2008): interrupted people finished their work
  but reported more stress, frustration and time pressure, with no significant rise in
  errors; they worked faster to compensate. About two intervening tasks pass before people
  return to the original one [12].

## Delivery reliability: daemon against check on demand

- Windows scheduled toasts have a 5 minute delivery window; if the machine is off past it,
  the toast is dropped as stale. Guaranteed delivery needs a background task with a time
  trigger. Scheduled toasts fire even if the app is not running [5].
- Todoist notifications depend on the app being open or minimized on desktop and on a
  browser tab being open for web. Updating the app and using the per-channel test help [2].
- Microsoft To Do on Android: battery optimization, data saver, Do Not Disturb, background
  limits and no internet all cause missed reminders, and the OS may suppress some. One
  forum user reported reminders 5 to 10 minutes late on some days (single report) [13].
- systemd timers: `Persistent=true` records the last run on disk and runs a missed
  calendar timer once at start-up; it covers calendar timers only. After suspend, timers
  may not catch up, and a run missed during suspend can be skipped. `WakeSystem=true` can
  wake the machine, and after resume a job may start before the network is up [14]. One
  course suggests that important jobs should alert a human when a run was missed instead
  of silently catching up [14].
- cron and anacron on a sleeping machine: no source read confirms it. Anacron catching up
  daily-or-longer jobs but not minute-level ones is general knowledge, unconfirmed.
- Duplicates: the Remind flow rewrites its file only on change to avoid needless daemon
  restarts [8]; the Windows tag plus group allow replace and cancel without a duplicate
  [5]. That a tracker which checks on demand must remember "already notified" per
  reminder is an inference, not from a source.
- Clock changes, time zones and daylight saving: Things reads times in the local zone [16].
  Behavior on a clock change or travel: unconfirmed.
- A daemon is timely and can show snooze and actions, but needs start-up, a restart on
  file change [8], knowledge of the desktop session, and monitoring. calcurse's daemon
  stops when the interface is launched, which surprises users [10].
- A check on demand (shell prompt hook, cron every N minutes, `at`) needs no resident
  process and is easy to reason about. A prompt hook fires only when the user is at a
  terminal, cron lacks the D-Bus session [18][9], and `at` fails silently if its daemon is
  down [9].
- Missed-reminder rules seen in practice: drop after a short window (Windows) [5]; fire
  once on wake (systemd persistent) [14]; alert a human instead of catching up [14].
  Showing a missed list on the next command is an option no source covers.

## Wording and accessibility of a reminder

- Microsoft: make the intent clear so the user understands the notification at once; pick
  elements by scenario (buttons for actions, plain text for information). Clicking the body
  should open the app at the relevant item, and a button should do its own action with
  consistent behavior [4].
- The useful shape in Microsoft's sample is item name, time, place and two buttons. A
  reminder should not create work [4].
- freedesktop: body markup and actions may be unsupported, so the text must make sense
  without them; clients must strip markup when the server lacks it. Icons are optional, so
  meaning must not live in an icon alone. Sound is a server capability [3].
- Screen-reader behavior, sound-only against visual cues, and color use: no source read
  covers them (unconfirmed).
- That a terminal reminder should be plain text, never color-only, and leave a stable
  machine-readable form for scripts is an inference, not from a source.

## Pitfalls

- A fixed-time reminder on a recurring task fires once, not per occurrence [1].
- A date-only task has no reminder time unless a default rule gives one [1][13].
- Reminders depend on the app or daemon running [2][10], on operating-system focus modes
  [2][13] and on battery rules [2][13].
- Cron cannot reach the desktop notification service without the session variables
  [18][9].
- A hook-based design runs only when a command runs, so it will not fire at 9:00 by itself
  [7].
- A daemon restarted after every file change can lose state, which is why the
  Taskwarrior-to-Remind flow rewrites its file only on change [8].
- Too many alerts lead people to ignore all of them [4][11].
- Recurring tasks in Microsoft To Do create the next one only after completion, so the
  reminder for it waits [13].

## Questions to ask of a feature

1. Which time relation does a reminder use (absolute, relative to due, relative to start),
   and what happens to it on a recurring task? A fixed time fires once there [1].
2. What happens for a task with a date but no time: a documented default clock time, or no
   reminder [1][15]?
3. What does a user get who is away when a reminder falls due: nothing, one late alert, a
   burst, or a summary line? Is each reminder marked as notified so none repeats [5][14]?
4. Who runs the check: a resident process, a scheduler or the user? What does the user see
   when it is not running, and how can they find out [9][10]?
5. How does a user postpone, dismiss and complete, and are the three kept apart? Does a
   postponed reminder survive a restart [4]?
6. What stops it from becoming noise: a quiet window, a digest, a severity tier so that
   only the top tier interrupts [4][11][12]?
7. Does the text stand alone, with no markup, icon, color or sound, and name the item, its
   time and the next step [3][4]?
8. Can a user test the channel and learn why it failed, as Todoist's test button does
   [2]?
9. Does the feature depend on a channel the environment may lack (desktop session, D-Bus
   actions, a mail setup, Windows toasts through WSL)? Is that stated [3][9]?
10. Is the evidence for the claim from task trackers or only from other fields (clinical
    alerts [11], interruption studies [12])?

## Sources

1. Todoist Help, "Introduction to reminders" - https://todoist.com/help/articles/introduction-to-reminders-9PezfU - fetched 2026-12-07
2. Todoist Help, "Troubleshoot notifications not received from Todoist" - https://todoist.com/help/articles/troubleshoot-notifications - fetched 2026-12-07
3. freedesktop.org, Desktop Notifications Specification (protocol and capabilities) - https://specifications.freedesktop.org/notification/latest/protocol.html - fetched 2026-12-07
4. Microsoft Learn, "Notifications design basics" (app notification UX guidance) - https://learn.microsoft.com/en-us/windows/apps/develop/notifications/app-notifications/app-notifications-ux-guidance - fetched 2026-12-07
5. Microsoft Learn, "Schedule an app notification" - https://learn.microsoft.com/en-us/windows/apps/develop/notifications/app-notifications/app-notifications-scheduled - fetched 2026-12-07
6. Microsoft Learn, "App notifications overview for Windows apps" - https://learn.microsoft.com/en-us/windows/apps/develop/notifications/app-notifications/ - fetched 2026-12-07
7. Taskwarrior documentation, "Hooks" - https://taskwarrior.org/docs/hooks/ - fetched 2026-12-07
8. eshapard, "Export Taskwarrior dates to Remind" - https://eshapard.github.io/export-taskwarrior-dates-to-remind.html - fetched 2026-12-07
9. opensource.com, "Send desktop notifications and reminders from Linux terminal" (with reader comments) - https://opensource.com/article/22/1/linux-desktop-notifications - fetched 2026-12-07
10. calcurse(1) manual page (Arch Linux) - https://man.archlinux.org/man/calcurse.1.en - fetched 2026-12-07
11. AHRQ Patient Safety Network, "Alert fatigue" primer - https://psnet.ahrq.gov/primer/alert-fatigue - fetched 2026-12-07
12. Mark, Gudith, Klocke, "The Cost of Interrupted Work: More Speed and Stress", CHI 2008 (read through search summary only) - https://www.ics.uci.edu/~gmark/chi08-mark.pdf - fetched 2026-12-07
13. Microsoft Support, "Troubleshoot reminder issues in Microsoft To Do for Android" (plus Tech Community forum thread and due-date/reminder search summaries) - https://support.microsoft.com/en-us/todo/troubleshoot-reminder-issues-in-microsoft-to-do-for-android - fetched 2026-12-07
14. systemd.timer manual and user threads on missed runs after suspend (search summary only) - https://manpages.debian.org/buster/systemd/systemd.timer.5.en.html - fetched 2026-12-07
15. TickTick App Store listing and TickTick blog on reminders (search summary only) - https://blog.ticktick.com/?p=81 - fetched 2026-12-07
16. Things URL scheme documentation (Cultured Code) - https://culturedcode.com/things/support/articles/2803573/ - fetched 2026-12-07
17. Apple notifications documentation / HIG - https://developer.apple.com/design/human-interface-guidelines/notifications - fetched 2026-12-07 (page returned no body text; content from general knowledge, unconfirmed)
18. Search results on Taskwarrior with cron and notify-send (gists, GNOME bug thread, habitual tool) - https://gist.github.com/sinarf/ab2b556e749f16c98b74cd3fe5ec52e8 - fetched 2026-12-07
19. IETF RFC 5545, iCalendar (only the TRIGGER related parameter was visible) - https://www.rfc-editor.org/rfc/rfc5545 - fetched 2026-12-07

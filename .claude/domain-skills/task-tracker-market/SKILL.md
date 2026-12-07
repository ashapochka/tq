---
name: task-tracker-market
description: The market for task trackers as of December 2026 - command-line and plain-text tools, cloud apps, a sourced comparison table, what users praise and complain about, trends, and where a minimalist local single-user command-line tracker sits. Use when judging a proposed feature against what competitors do, reviewing a change's specs for features users expect, or watching a demo and asked whether it fits the market.
---

# Task tracker market

Research date: 2026-12-07. Market facts age fastest of all; say how old a claim is, and check it on the web as the subject matter expert's agent file says (Searching safely).

Numbers in square brackets are the sources listed at the end. "Unconfirmed" means no fetched source showed it; do not cite it as a fact. "?" in the table means the same. Many release pages show a day and month without a year; where the year is inferred or not known, the text says so.

How to use this: cite a product's feature with its source number and its age; apply the judgments in the last three sections to the feature in front of you. The product's own behavior is in its specs, not here.

## The market in short

- The market splits in two. Cloud apps (Todoist, TickTick, Things, OmniFocus, Any.do, Apple Reminders, Google Tasks) compete on polish, natural-language capture, reminders, calendars and now AI. Plain-text and command-line tools (Taskwarrior, todo.txt, dstask, Org mode, `t`, ultralist) compete on ownership, speed and scriptability.
- Taskwarrior 3 moved to SQLite storage and a new sync design; its releases continue (3.6.0 on 25 Nov, 2026 inferred) [1][2].
- Microsoft announced that To Do retires on 30 June 2027, with no automatic move of tasks and no Planner access for personal accounts [22][23]. It is a fresh, public example of the lock-in risk of a hosted service.
- Recurrence and reminders are the hardest features to get right; every product has quirks (see the sections below).

## Command-line and plain-text tools

### Taskwarrior 3

- Storage: version 3 keeps tasks in one SQLite file, `taskchampion.sqlite3`; the 2.x data files are imported once with an import command [2][1].
- Sync: the old `taskd` server is gone. A new design replaces it, with cloud-storage backends recommended [2]. Releases added AWS S3 (3.3.0), Git (3.5.0) and S3-compatible endpoints (3.6.0) [1].
- Recurrence: a hidden template task plus generated instances; a look-ahead limit (default 1) sets how many future copies exist; the docs warn users not to touch the template directly [3]. Whether this is unchanged in 3.x is unconfirmed on that page [3]. Older advice: enable recurrence on one client only, to avoid duplicates after sync [31].
- Reminders: none built in; users script them with hooks or cron (unconfirmed in the sources fetched).
- Natural dates: synonyms such as `tomorrow`, `eow`, `eom`, weekday names, `later`; not free-form sentences [4].
- Licence: unconfirmed in the fetched pages (believed MIT, not verified).
- Activity: 3.6.0 on 25 Nov and 3.5.0 on 16 Aug; years are not shown, 2026 inferred from a changelog that dates 3.5.0 to Aug 2026 [1][31]. Active.
- A discussion describes a task vanishing while others synced [31]. Undated; treat it as an anecdote.

### todo.txt and its command-line client

- Format: one task per line; optional `(A)` priority, ISO creation date, `+project`, `@context`, free `key:value` pairs such as `due:`; a leading lowercase `x` marks done [7].
- Recurrence: not in the base format [7]; `rec:`-style extensions exist in some tools (unconfirmed).
- Reminders: none built in. Natural dates: none in the client (unconfirmed).
- Sync: none built in; users use Dropbox, Syncthing or git. A review calls the missing sync the main drawback [29].
- Licence: the client is GPL-3.0 [6]. Last release v2.15.0 on 30 Nov, year unconfirmed [5]. The repository has about 800 commits and 7 open issues [6].

### dstask

- Storage: a git repository (default `~/.dstask`) with one file per task and a markdown note per task [8].
- Sync: a sync command pulls, pushes and makes a merge commit; conflicts are resolved by hand in git [8]. Licence: MIT [8].
- Recurrence: not mentioned on the README (unconfirmed). Templates exist [8].
- Last release v1.0.1 on 10 Jan, year unconfirmed [9]. Looks quiet.
- Positioned as Taskwarrior-like with git sync and a single binary [29].

### Org mode (Emacs)

- Plain-text outline files; tasks carry `TODO` states and `SCHEDULED` and `DEADLINE` timestamps, and the agenda collects them [12].
- Recurrence: repeaters on timestamps (`+1w`); the variants `++` and `.+` restart the interval from now or from completion [12]. Completing a repeating item moves its date instead of closing it [12].
- Reminders and sync: through Emacs packages or outside tools (unconfirmed here). Natural dates: the date prompt accepts short phrases (unconfirmed). Licence: GPL (unconfirmed). Active (date unconfirmed).

### `t`

- A deliberately tiny Python tool; tasks in a plain text file; IDs are short SHA1 prefixes so merges under version control rarely conflict; MIT [11].
- No recurrence, reminders or dates described [11]. Last activity not shown (97 commits) [11]; treat as stable and unmaintained by design.

### ultralist

- Tasks in a local `.todos.json`; optional sync needs a paid tier; MIT [10].
- Looks maintained, but the page shows no release date [10]. Natural dates and recurrence: unconfirmed.

### Others, not researched in depth

- Super Productivity (open source, keyboard driven) and Mindwtr (local-first, imports Todoist and TickTick exports) appear in alternatives lists [27]. Vikunja offers import and export [26]. Details unconfirmed.

## Apps and services

### Todoist

- Platforms: web, Windows, Mac, Android, iPhone, iPad [18].
- Natural dates and recurrence: typed phrases like `every day at 11 AM`; in Quick Add a single `!` prefix makes a reminder (`!every 5pm`, `!30mb` for 30 minutes before) on paid plans [14]. A custom reminder on a recurring task fires once only [14]. A Product Hunt guide notes a quirk with done tasks and recurrence (secondary, unconfirmed) [24b].
- Reminders: basic on Free, custom on Pro; a loud "urgent" reminder exists on newer OS versions [13][14].
- Price: Free; Pro $5 a month billed yearly ($7 monthly); Business $8 per user per month yearly [13]. Free limits: 5 projects, 3 filters, 10 AI capture sessions a month [13].
- Export: not confirmed from the help page; third parties mention CSV with gaps such as completed tasks [26].
- AI: Assist and Ramble voice capture [13][28].

### TickTick

- Platforms: web, Android, Windows, Mac, iPhone, iPad [18].
- Recurrence and reminders: reviews rate its recurrence above Todoist's in aggregated scores (a vendor-neutral source is not confirmed) [25b]; the free tier limits reminders per task (sources disagree: 2 or 5) [25].
- Price: Premium about $36 a year; free tier 9 lists, 99 tasks per list [25]. The official pricing page returned an error when fetched.
- Export: a CSV backup made from the web app; text and structure only, checklist items may be merged [26]. Natural dates: yes (detail unconfirmed).

### Things 3 (Cultured Code)

- Platforms: Mac, iPhone, Watch, iPad, Vision Pro; its own sync service, described as fast [15][17].
- Recurrence: repeating items are copies made from a template; they can repeat after completion or on a fixed schedule; deadlines and reminders attach to the repeat [16].
- Price: one-time per platform; Zapier lists $49.99 Mac, $19.99 iPad, $9.99 iPhone [18][17]. AI: little; relies on Siri [18]. Export: unconfirmed.

### Microsoft To Do

- Retires on 30 June 2027 on all platforms; tasks do not move to Planner automatically; personal accounts get no Planner; export tools promised but not yet published; the retirement itself does not delete data [22][23].
- Recurrence, natural dates and reminders were not fetched: unconfirmed. It was free. It is a poor target to copy now.

### Google Tasks

- Platforms: web, Android, iPhone, iPad; free; integrated in Google apps; barebones [18]. The help page mentions due dates and notifications only [30]. Recurrence, natural dates and export: unconfirmed.

### Apple Reminders

- Apple devices only; free [18]. iOS 26 added natural-language time parsing suggestions, quick-add controls, and Apple Intelligence features such as suggested reminders and auto-categorised lists, limited to supported hardware [24]. Recurrence: unconfirmed (believed supported). Sync via iCloud; export unconfirmed.

### OmniFocus 4

- Mac, iPhone, iPad, Watch, Vision Pro, plus a web version for other systems [20].
- Price: perpetual Standard $74.99 and Pro $149.99, or a Pro subscription at $9.99 a month or $99.99 a year (launch figures, may have changed) [21]. Omni says it will keep offering one-time purchases [21].
- Recurrence, natural dates, export: unconfirmed.

### Any.do

- Platforms: web, Android, Windows, Mac, iPhone, iPad [18].
- Free: tasks, reminders, calendar, planner, sync. Premium, $4.99 a month yearly ($7.99 monthly), adds recurring tasks, location reminders and AI [19]. So recurrence is paywalled here. The desktop app is seen as cluttered [18].

## Comparison table

Legend: ? = unknown or unconfirmed. Sources are in the sections above.

| Product | Data format / storage | Recurrence | Reminders | Natural dates | Sync | Licence / price | Activity or last release |
|---|---|---|---|---|---|---|---|
| Taskwarrior 3 | SQLite file | template + instances | none built in (?) | synonyms (`eow`) | cloud storage, S3, Git, server | ? (open source) | 3.6.0, 25 Nov (inferred 2026) |
| todo.txt CLI | one-line text file | none in base format | none | ? | none built in | GPL-3.0 | v2.15.0, 30 Nov (year ?) |
| dstask | git repo, file per task | ? | ? | ? | git | MIT | v1.0.1, 10 Jan (year ?) |
| Org mode | plain text outline | repeaters `+ ++ .+` | via packages (?) | ? | external tools | GPL (?) | ? |
| `t` | plain text file | no | no | no | via version control | MIT | ? (stable) |
| ultralist | `.todos.json` | ? | ? | ? | paid tier | MIT | ? |
| Todoist | cloud | typed phrases | yes, custom on Pro | yes | cloud | Free; Pro $5/mo yearly | active |
| TickTick | cloud | strong (reviews) | yes, capped free | yes (?) | cloud | Free; ~$36/yr | active |
| Things 3 | cloud (own) | template copies | yes | ? | Things Cloud | one-time per platform | active |
| Microsoft To Do | cloud | ? | ? | ? | cloud | free; retires 30 Jun 2027 | retiring |
| Google Tasks | cloud | ? | notifications | ? | Google | free | ? |
| Apple Reminders | iCloud | ? | yes | yes (iOS 26) | iCloud | free, Apple only | active |
| OmniFocus 4 | cloud / Omni sync | ? | notifications | ? | Omni sync | $74.99 / $149.99 or $99.99/yr | active |
| Any.do | cloud | Premium only | free basic; location paid | ? | cloud | Free; $4.99/mo yearly | active |

Platforms: Taskwarrior, todo.txt, dstask, `t` and ultralist run on Linux, macOS and (mostly) Windows (unconfirmed); the apps' platforms are listed above. Export of cloud apps: TickTick CSV [26]; others unconfirmed.

## What users praise and complain about

- Speed of capture: praised for Todoist's typed natural-language entry [18] and Apple's new quick-add controls [24]. Plain-text users praise that a line in a file is the whole interface [11][27].
- Recurrence quirks: Taskwarrior's hidden template and look-ahead are a known source of confusion [3]; Org has three repeater types with different meanings after completion [12]; Todoist reminders on recurring tasks fire once unless set as recurring [14]; Things warns that copies cannot repeat [16]. Old Taskwarrior bugs about daylight saving and an ignored due time exist (around 2018, undated here) [31].
- Reminder reliability: scattered single reviews (a Capterra review says recurring reminders sometimes fail) [25b]; no clear pattern found, so treat it as anecdote. Command-line tools mostly have no reminders at all.
- Lock-in: commenters say plain text lets them leave any app [27]; the Microsoft To Do retirement shows the risk of a hosted service [22]. Exports from hosted apps are lossy (TickTick CSV) [26].
- Subscriptions: a forum thread has people refusing a subscription for an offline list and finding about 25 euros a year too much [27]; Things and OmniFocus keep one-time options [17][21]; Todoist and TickTick are cheap per month but recurring [13][25].
- Sync conflicts: dstask sends them to git by hand [8]; todo.txt has no sync [29]; Taskwarrior had a lost-task report [31].
- Bloat: Any.do's desktop app is called cluttered [18]; Todoist is said to feel like a web app [18]; Apple Reminders is weak for many projects [18].
- Weigh the sources: most reviews are vendor blogs. Zapier's list is an editorial roundup (updated Dec 2026) [18], and the ClickUp comparisons come from a competing vendor [25b].

## Trends

- AI: Todoist offers AI capture and voice (Ramble), limited on the free plan [13]; Any.do puts AI in Premium [19]; Apple adds on-device suggestions and categorisation [24]; roundups predict agents that act on tasks [28]. Things is said to lean on Siri [18]. Most claims come from vendor blogs [28].
- Calendar integration: Todoist plans count connected calendars (1 free, 3 paid) [13]; Any.do bundles a calendar and daily planner [19]; TickTick's free tier has 1 calendar [25].
- Local-first and privacy: demand shows in forum threads and in new local-first apps with import from Todoist and TickTick [27]; the git and S3 options in Taskwarrior and dstask follow the same idea [1][8]. Vendors of AI features stress that data should not train models [28] (a vendor claim).
- Consolidation risk: a large vendor ending a free app [22].

## Where a minimalist, local, single-user command-line tracker sits

The niche:

- Between `t` (almost nothing) and Taskwarrior (very rich): a small command set, one local database, fast startup, scriptable output.
- Its rivals for the same user are text files and Taskwarrior. Its draw is ownership: no account, no subscription [27].

The baseline its users expect:

- Add in one command, list, done, edit, delete, with short IDs [11].
- Due dates with a few natural words (`tomorrow`, `eow`, a weekday) [4].
- Tags or projects and a filter; priority is optional [7].
- Simple recurrence that behaves predictably (see the pitfalls) [3][12][16].
- Readable, exportable data (plain text, JSON, CSV) and no lock-in [27][26].
- Never losing data, safe concurrent use, clear errors.

What they would not miss:

- Accounts, a cloud sync service, teams and sharing, AI, calendar sync, gamified stats, a heavy interface [18][27].
- Reminders pushed to phones; most command-line rivals have none [29].
- Hidden template tasks and many repeater types [3][12].

Open questions (unconfirmed): how many command-line users want built-in reminders; real demand for sync across machines versus a folder the user manages.

The baseline list and the "would not miss" list are the research's own judgment from the cited sources, not a survey of users. Use them as a starting position and say so.

## Pitfalls when copying a competitor's feature

- Taskwarrior's recurrence: a hidden template plus a look-ahead is powerful but confusing, and has had duplicate and timezone bugs [3][31]. A feature that hides state from the user invites the same complaints.
- "From due date" or "from completion" left unsaid: Org needs three repeater kinds for this [12]; Things offers both [16]. Whichever is chosen must be stated, and the user should be able to see the next date after completing.
- Reminders on recurring tasks: Todoist's one-shot custom reminder surprises users [14]. A command-line tool has no phone push; its reminders depend on a desktop channel or a scheduler, which the task-notifications skill covers (judgment).
- Natural-language dates: the grammar grows without end and depends on locale and week start; Taskwarrior keeps a small documented list [4].
- Sync: it brings conflict handling; dstask hands conflicts to git [8], Taskwarrior rewrote its sync [2]. It is out of scope for a local tool.
- Paywalled core features (Any.do recurrence, Todoist Pro reminders) [13][19] suit a business, not a local tool; users of local tools resent them [27].
- AI capture depends on cloud services and breaks the privacy promise local users value [28].
- Export: even CSV exports lose structure [26]; a copied "export" feature is only worth having if nothing is lost.
- Format extensions: todo.txt's `key:value` is flexible, but tools disagree on keys [7].
- Prices and versions change: every figure here is dated by its source and may be stale.
- A rival's feature may exist because of its platform (phones, teams, a calendar), not because users of a local tool need it.

## Questions to ask of a feature

1. Which products have it, and what do their users complain about? A feature with a known quirk list needs a stated answer to each quirk.
2. Is it in the baseline users expect, or only in cloud apps? If only in cloud apps, what makes a local single-user tool need it?
3. Does it need something a local command-line tool lacks (an account, a network, a phone push)? If so, say what the tool would need to deliver it; for reminders, read the task-notifications skill.
4. What happens at the edges users have been bitten by elsewhere: completion of a repeating item, time zones and daylight saving, a week start, a deleted or edited item?
5. Can the user see what the tool decided (the next date, the matched filter) without reading the manual?
6. Does it keep the data readable and leavable, or does it add hidden state or a format only this tool understands?
7. Is the claim about a competitor sourced and dated here, or unconfirmed? Check it on the web before it goes into a spec or a decision, and say how old it is.
8. What would users not miss if it were left out? Leaving a feature out is a legitimate answer for a minimalist tool.

## Sources

Fetched 2026-12-07 unless stated. "via search" means the source was seen only through search results or excerpts, not read in full.

1. Taskwarrior releases page (GitHub) - https://github.com/GothenburgBitFactory/taskwarrior/releases - fetched 2026-12-07
2. Upgrading to Taskwarrior 3 - https://taskwarrior.org/docs/upgrade-3/ - fetched 2026-12-07
3. Taskwarrior recurrence docs - https://taskwarrior.org/docs/recurrence/ - fetched 2026-12-07
4. Taskwarrior dates docs - https://taskwarrior.org/docs/dates/ - fetched 2026-12-07
5. todo.txt-cli releases - https://github.com/todotxt/todo.txt-cli/releases - fetched 2026-12-07
6. todo.txt-cli repository - https://github.com/todotxt/todo.txt-cli - fetched 2026-12-07
7. todo.txt format repository - https://github.com/todotxt/todo.txt - fetched 2026-12-07
8. dstask repository - https://github.com/naggie/dstask - fetched 2026-12-07
9. dstask releases - https://github.com/naggie/dstask/releases - fetched 2026-12-07
10. ultralist repository - https://github.com/ultralist/ultralist - fetched 2026-12-07
11. `t` repository - https://github.com/sjl/t - fetched 2026-12-07
12. Org manual, Repeated tasks (via search excerpts) - https://orgmode.org/manual/Repeated-tasks.html - fetched 2026-12-07
13. Todoist pricing - https://todoist.com/pricing - fetched 2026-12-07
14. Todoist, create a recurring task (reminders) - https://www.todoist.com/hc/en-us/articles/205348301-Create-a-recurring-task - fetched 2026-12-07
15. Things home page - https://culturedcode.com/things/ - fetched 2026-12-07
16. Things support, repeating to-dos - https://culturedcode.com/things/support/articles/2803564/ - fetched 2026-12-07
17. Things pricing page - https://culturedcode.com/things/pricing/ - fetched 2026-12-07
18. Zapier, best to-do list apps (updated Dec 2026) - https://zapier.com/blog/best-todo-list-apps/ - fetched 2026-12-07
19. Any.do pricing - https://www.any.do/pricing - fetched 2026-12-07
20. OmniFocus product page - https://www.omnigroup.com/omnifocus/ - fetched 2026-12-07
21. OmniFocus 4 pricing, TidBITS and Omni forum (via search) - https://tidbits.com/watchlist/and-omnifocus-4-0-1/ and https://discourse.omnigroup.com/t/of4-subscription-or-traditional-purchase-plan/69737/2 - fetched 2026-12-07
22. The Register, Microsoft To Do retirement - https://www.theregister.com/personal-tech/2026/11/11/microsoft-to-do-will-soon-become-microsoft-done/5310973 - fetched 2026-12-07
23. Microsoft To Do retirement coverage (Thurrott, 9to5Mac, via search) - https://thurrott.com/cloud/344071/microsoft-will-retire-its-to-do-app-on-in-june-2027 - fetched 2026-12-07
24. 9to5Mac, Reminders in iOS 26 (via search) - https://9to5mac.com/2025/10/13/heres-everything-new-in-reminders-with-ios-26/ - fetched 2026-12-07
24b. Product Hunt, TickTick vs Todoist (via search) - https://www.producthunt.com/stories/ticktick-vs-todoist - fetched 2026-12-07
25. TickTick pricing coverage (Capterra, Lark, via search) - https://www.capterra.com/p/170641/TickTick/pricing/ - fetched 2026-12-07
25b. ClickUp, TickTick vs Todoist (vendor blog, via search) - https://clickup.com/blog/ticktick-vs-todoist/ - fetched 2026-12-07
26. TickTick export and other app exports (via search) - https://portmap.dtinit.org/articles/tasks2.md/ - fetched 2026-12-07
27. HN mirror on local-first pricing, and Product Hunt Tasks.txt (via search) - https://hn.svelte.dev/item/45810856 - fetched 2026-12-07
28. Asian Efficiency, best AI task managers (updated July 2026, via search) - https://www.asianefficiency.com/task-management/best-ai-task-managers/ - fetched 2026-12-07
29. LWN, command-line task managers (via search) - https://lwn.net/Articles/824604 - fetched 2026-12-07
30. Google Tasks help - https://support.google.com/tasks/answer/7675772 - fetched 2026-12-07
31. Taskwarrior sync discussion and changelog (via search) - https://github.com/GothenburgBitFactory/taskwarrior/discussions/3324 - fetched 2026-12-07

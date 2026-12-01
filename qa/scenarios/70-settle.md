# Add and due behavior settled

Written in R-10 for settle-add-and-due-behavior: spaced am/pm, dash words, control
characters, abbreviated options, the year-9999 limit, the daylight-saving gap, the time-zone
warning, checks before the database, and a closed pipe on `add`. Dates are far in the
future (2099) or relative, because the clock cannot be controlled.

## QA-062 tq --version prints the version and exits 0 [args]
- origin: R-10; spec program-help (Show the installed version)
$ tq --version
tq <version>

## QA-063 am and pm may follow a space [due, add, when]
- origin: R-10; spec task-capture (12-hour and named times of day: `5 pm`, `5:30 pm`)
$ tq add call --due tomorrow 5 pm
added #1  call  (due <ANY> 17:00)
$ tq add review --due tomorrow 5:30 pm
added #2  review  (due <ANY> 17:30)
$ tq add backup --due tomorrow 12 am
added #3  backup  (due <ANY> 00:00)
$ tq when tomorrow 5 pm
<ANY> 17:00
$ tq add call --due 9 am call
! tq: Unrecognized due time '9 am call'. <ANY> Only '9 am' reads as a due time. <ANY>
[exit 1]
$ tq list
#3  -  <TIME>  backup
#1  -  <TIME>  call
#2  -  <TIME>  review

## QA-064 A repeated --due or -p keeps the last value [add, due, priority]
- origin: R-10; specs task-capture (a repeated due option keeps the last value), task-priority
$ tq add call --due blah --due 2099-01-02 10:00
added #1  call  (due Fri 2 Jan 2099 10:00)
$ tq add call -p high -p low
added #2  call  [low]
$ tq add call --due 2099-01-02 10:00 --due blah
! tq: Unrecognized due time 'blah'. <ANY>
[exit 1]
$ tq add call -p high -p urgent
! tq: Unknown priority 'urgent'. <ANY>
[exit 1]
$ tq list
#1  -    Fri 2 Jan 2099 10:00  call
#2  low  -                     call

## QA-065 A due time in a daylight-saving gap moves forward [due, add, when]
- origin: R-10; spec task-capture (a time skipped by a daylight-saving change moves forward); Berlin on 29 Mar 2099 (a Sunday, the last in March; clocks go 02:00 to 03:00)
@env TZ=Europe/Berlin
$ tq add call --due 2099-03-29 02:30
added #1  call  (due Sun 29 Mar 2099 03:30)
$ tq when 2099-03-29 02:00
Sun 29 Mar 2099 03:00
$ tq when 2099-03-29 01:59
Sun 29 Mar 2099 01:59
$ tq when 2099-03-29 03:00
Sun 29 Mar 2099 03:00

## QA-066 Due times stop before 31 December 9999, on add too [due, add, when, errors]
- origin: R-10; spec task-capture (Due times end before 31 December 9999), defect D-04
$ tq add far --due 9999-12-30 23:59
added #1  far  (due Thu 30 Dec 9999 23:59)
$ tq add far --due 9999-12-31 23:59
! tq: '9999-12-31 23:59' is too far in the future; tq accepts due times before 31 Dec 9999.
[exit 1]
$ tq add far --due 9999-12-31 00:00
! tq: '9999-12-31 00:00' is too far in the future; tq accepts due times before 31 Dec 9999.
[exit 1]
$ tq add far --due +99999999d
! tq: '+99999999d' is too far in the future; tq accepts due times before 31 Dec 9999.
[exit 1]
$ tq when +99999999999999999999d
! tq: '+99999999999999999999d' is too far in the future; tq accepts due times before 31 Dec 9999.
[exit 1]
$ tq list
#1  -  Thu 30 Dec 9999 23:59  far

## QA-067 A title word like -5 stays a title; other dash words need -- [add, args, errors]
- origin: R-10; spec task-capture (Titles that start with a dash)
$ tq add -5 degrees outside
added #1  -5 degrees outside
$ tq add -- -x marks the spot
added #2  -x marks the spot
$ tq add -x marks the spot
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: unrecognized arguments: -x
! tq add: if '-x' is part of the title, write -- before the title words.
[exit 2]
$ tq add -p high -5 foo
added #3  -5 foo  [high]
$ tq list
#3  high  -  -5 foo
#1  -     -  -5 degrees outside
#2  -     -  -x marks the spot

## QA-068 Abbreviated and unknown long options of add are refused [add, args, errors]
- origin: R-10; spec task-capture (Options of add are written in full), defect D-06
$ tq add report --pri high
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: unrecognized arguments: --pri
[exit 2]
$ tq add --urgent call
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: unrecognized arguments: --urgent
[exit 2]
$ tq add --du tomorrow call
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: unrecognized arguments: --du
[exit 2]
$ tq add -- --urgent call
added #1  --urgent call
$ tq list
#1  -  -  --urgent call

## QA-069 Control characters in a title become spaces [add, errors]
- origin: R-10; spec task-capture (Control characters in a title become spaces)
$ tq add "a	b"
added #1  a b
$ tq add "x	"
added #2  x
$ tq add "	"
! tq: A title is required.
[exit 1]
@stdin   padded title  
$ tq add
! Title: <ANY>
added #3  padded title
$ tq list
#1  -  -  a b
#2  -  -  x
#3  -  -  padded title

## QA-070 An unknown TZ gives one warning line and the command goes on in UTC [errors, when, list]
- origin: R-10; spec failure-reporting (An unknown time zone is reported)
@env TZ=Nowhere/Land
$ tq when 2099-01-02 09:00
Fri 2 Jan 2099 09:00
! tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.
$ tq add call dentist
added #1  call dentist
! tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.
$ tq done 7
! tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.
! tq: There is no task #7.
[exit 1]

## QA-071 A TZ written as an offset rule is not warned about [errors, when]
- origin: R-10; spec failure-reporting (Time zone written as an offset rule is not warned about)
@env TZ=UTC-3
$ tq when 2099-01-02 09:00
Fri 2 Jan 2099 09:00
$ tq add call dentist
added #1  call dentist

## QA-072 add reports a bad title, priority or due value before it uses the database [add, storage, errors]
- origin: R-10; spec failure-reporting (Mistakes in an add command are reported before the database is used)
@db corrupt
$ tq add "   "
! tq: A title is required.
[exit 1]
$ tq add call --due blah
! tq: Unrecognized due time 'blah'. <ANY>
[exit 1]
$ tq add call -p urgent
! tq: Unknown priority 'urgent'. Use high, medium or low (or h, m, l, or 1, 2, 3).
[exit 1]
$ tq add call --due 9999-12-31 00:00
! tq: '9999-12-31 00:00' is too far in the future; tq accepts due times before 31 Dec 9999.
[exit 1]
$ tq add call
! tq: <ANY>tq.db is not a tq task database. It has not been changed; <ANY>
[exit 1]

## QA-073 add with its output closed stores the task, title prompt included, and the title prompt is not stopped [add, errors, list]
- origin: R-10; spec failure-reporting (A closed output pipe ends quietly; "Reader goes away before the title is asked for", modified in polish-cli-wording: the prompt is on standard error, so a closed output does not stop it), B-31
@stdout-closed
$ tq add some title
[exit 141]
$ tq list
#1  -  -  some title
@stdin call mom
@stdout-closed
$ tq add
! Title: <ANY>
[exit 141]
$ tq list
#1  -  -  some title
#2  -  -  call mom

## QA-074 An ID with leading zeros is named without them [done, rm, restore, args, errors]
- origin: R-10; spec task-completion (an ID with leading zeros is named without them)
$ tq add first
added #1  first
$ tq done 0007
! tq: There is no task #7.
[exit 1]
$ tq rm 000
! tq: There is no task #0.
[exit 1]
$ tq done 00001
done #1  first

## QA-075 today with a time of day that has passed is refused [add, when, due, errors]
- origin: R-10; spec task-capture (Reject a due time in the past, today with a passed time), backlog B-03. Fails only if run at exactly midnight.
$ tq add call --due today 00:00
! tq: The due time <ANY> is in the past or now. It must be in the future.
[exit 1]
$ tq when today 00:00
! tq: The due time <ANY> is in the past or now. It must be in the future.
[exit 1]
$ tq list
No tasks.

## QA-076 An unknown TZ warns beside the version line [args, errors]
- origin: R-13; specs program-help (Show the installed version), failure-reporting (unknown TZ); change route-external-reads-through-storage
@env TZ=Nowhere/Land
$ tq --version
tq <version>
! tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.

## QA-077 A priority written attached to -p is refused with the title hint and the priority hint, as the README says [add, args, errors]
- origin: R-13; README (a priority is written with a space; counted flags such as -pp are not supported). Behavior changed in route-external-reads-through-storage: -p3, -phigh and -p=high were accepted before. The last line is the priority hint of polish-cli-wording (task-capture, "A priority attached to its option is a dash word")
$ tq add call -phigh
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: unrecognized arguments: -phigh
! tq add: if '-phigh' is part of the title, write -- before the title words.
! tq add: for a priority, write -p high (with a space).
[exit 2]
$ tq add call -p=high
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: unrecognized arguments: -p=high
! tq add: if '-p=high' is part of the title, write -- before the title words.
! tq add: for a priority, write -p high (with a space).
[exit 2]
$ tq add call --priority=high
added #1  call  [high]
$ tq list
#1  high  -  call

## QA-078 A path-like TZ is an unknown zone and warns [errors, list]
- origin: R-13; spec failure-reporting (unknown TZ), README time zone paragraph; the zone database is now read through storage
@env TZ=../../etc/passwd
$ tq list
No tasks.
! tq: warning: TZ is '../../etc/passwd', which is not a known time zone; times are read and shown in UTC.

## QA-079 The task-ID limit is 1000: 1000 pass, 1001 are refused before anything changes [done, rm, restore, args, errors]
- origin: R-13; spec task-completion (limit of IDs), configured value moved to config.toml in route-external-reads-through-storage
$ tq add only
added #1  only
$ tq done <RANGE:1-1001>
! tq: At most 1000 task IDs can be given at once; 1001 were given.
[exit 1]
$ tq rm <RANGE:1-1001>
! tq: At most 1000 task IDs can be given at once; 1001 were given.
[exit 1]
$ tq restore <RANGE:1-1001>
! tq: At most 1000 task IDs can be given at once; 1001 were given.
[exit 1]
$ tq list
#1  -  -  only

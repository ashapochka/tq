# Sessions

Realistic sessions, one or more per feature, written from the README and the specs in R-01.
Due times use fixed dates in 2099 or later (or `<TIME>` for relative ones), so the
expectations do not depend on the day the pack runs. 2099-01-01 is a Thursday.

## QA-013 Morning triage: mixed priorities and due times, then finish some [add, priority, due, list, done]
- origin: R-01, charter "Morning triage"; specs task-list (ordering, alignment), task-completion
$ tq add pay rent -p high --due 2099-03-01 09:00
added #1  pay rent  [high]  (due Sun 1 Mar 2099 09:00)
$ tq add buy milk
added #2  buy milk
$ tq add call plumber --due 2099-01-02 08:30
added #3  call plumber  (due Fri 2 Jan 2099 08:30)
$ tq add tidy garage -p low
added #4  tidy garage  [low]
$ tq add file taxes -p h --due 2099-01-15
added #5  file taxes  [high]  (due Thu 15 Jan 2099 09:00)
$ tq add water plants --due 2099-01-02 08:30
added #6  water plants  (due Fri 2 Jan 2099 08:30)
$ tq list
#5  high  Thu 15 Jan 2099 09:00  file taxes
#1  high  Sun 1 Mar 2099 09:00   pay rent
#3  -     Fri 2 Jan 2099 08:30   call plumber
#6  -     Fri 2 Jan 2099 08:30   water plants
#2  -     -                      buy milk
#4  low   -                      tidy garage
$ tq done 3 #6
done #3  call plumber
done #6  water plants
$ tq list
#5  high  Thu 15 Jan 2099 09:00  file taxes
#1  high  Sun 1 Mar 2099 09:00   pay rent
#2  -     -                      buy milk
#4  low   -                      tidy garage
$ tq list --done
#6  -  <TIME>  water plants
#3  -  <TIME>  call plumber
$ tq done 3
#3 is already done

## QA-014 Weekly cleanup: bin a done task and a stale one, restore by mistake, fix it [rm, restore, done, list]
- origin: R-01, charter "Weekly cleanup"; specs task-removal, task-list (bin view)
$ tq add old report
added #1  old report
$ tq add stale idea -p low
added #2  stale idea  [low]
$ tq add keep me
added #3  keep me
$ tq done 1
done #1  old report
$ tq rm 1 2
removed #1  old report  (restore with: tq restore 1)
removed #2  stale idea  (restore with: tq restore 2)
$ tq list --bin
#2  low  <TIME>         stale idea
#1  -    <TIME> (done)  old report
$ tq list --done
No done tasks.
$ tq restore 1
restored #1  old report
$ tq list --done
#1  -  <TIME>  old report
$ tq list
#3  -  -  keep me
$ tq rm 1
removed #1  old report  (restore with: tq restore 1)
$ tq rm 1
#1 is already in the bin
$ tq restore 3
#3 is not in the bin
$ tq list --bin
...
$ tq list --done
No done tasks.
$ tq list
#3  -  -  keep me

## QA-015 Restore keeps priority and due time, and IDs are never reused [rm, restore, add, list]
- origin: R-01; specs task-removal (restore keeps details, removed task keeps its ID), task-capture (IDs never reused)
$ tq add call dentist -p high --due 2099-01-02 09:00
added #1  call dentist  [high]  (due Fri 2 Jan 2099 09:00)
$ tq rm "#1"
removed #1  call dentist  (restore with: tq restore 1)
$ tq list
No tasks.
$ tq add next one
added #2  next one
$ tq restore "#1"
restored #1  call dentist
$ tq list
#1  high  Fri 2 Jan 2099 09:00  call dentist
#2  -     -                     next one

## QA-016 Every documented absolute due form reads the same moment [due, when, add]
- origin: R-01; README due table, specs task-capture (numeric forms, month names, 12-hour times, forgiving shape)
$ tq when 2099-01-02 14:00
Fri 2 Jan 2099 14:00
$ tq when 2099/01/02 14:00
Fri 2 Jan 2099 14:00
$ tq when 2099-01-02T14:00
Fri 2 Jan 2099 14:00
$ tq when jan 2 2099 2pm
Fri 2 Jan 2099 14:00
$ tq when 2 January 2099 at 2:00pm
Fri 2 Jan 2099 14:00
$ tq when JAN   2 2099   14:00
Fri 2 Jan 2099 14:00
$ tq when 2099-01-02 9:30
Fri 2 Jan 2099 09:30
$ tq when jan 2 2099
Fri 2 Jan 2099 09:00
$ tq when jan 2 2099 noon
Fri 2 Jan 2099 12:00
$ tq when jan 2 2099 12am
Fri 2 Jan 2099 00:00
$ tq when jan 2 2099 midnight
Fri 2 Jan 2099 00:00
$ tq when jan 2 2099 12pm
Fri 2 Jan 2099 12:00
$ tq add review --due 2 jan 2099 5:30pm
added #1  review  (due Fri 2 Jan 2099 17:30)
$ tq list
#1  -  Fri 2 Jan 2099 17:30  review

## QA-017 Relative and named due forms are accepted [due, when, add]
- origin: R-01; README due table (offsets, named days, time alone), specs task-capture. R-25: the list lines at the end check the title only. The due column is padded to its widest value, so the spaces after a due time depend on the day (`Mon 30 Nov 12:42` is one character wider than `Tue 1 Dec 09:00`); the scripted pass failed on 2026-11-30 for that reason
$ tq when +30m
<TIME>
$ tq when +2h
<TIME>
$ tq when +1d
<TIME>
$ tq when +1w
<TIME>
$ tq when +1h30m
<TIME>
$ tq when in 2 hours
<TIME>
$ tq when in 1 week
<TIME>
$ tq when tomorrow 9am
<TIME>
$ tq when Friday 5pm
<TIME>
$ tq when fri@5pm
<TIME>
$ tq when tomorrow at 9AM
<TIME>
$ tq when 17:30
<TIME>
$ tq when noon
<TIME>
$ tq when dec 15 10:00
<TIME>
$ tq when 15 dec
<TIME>
$ tq add call dentist --due +2h -p high
added #1  call dentist  [high]  (due <TIME>)
$ tq add --due tomorrow 9am -- stand-up
added #2  stand-up  (due <TIME>)
$ tq list
#1  high  <ANY>call dentist
#2  -  <ANY>stand-up

## QA-018 Leap days, year end and the year rule [due, when]
- origin: R-01, corner-case class "Due times"; specs due-preview (year shown when not the current year)
$ tq when 2096-02-29
Wed 29 Feb 2096 09:00
$ tq when feb 29 2096 23:59
Wed 29 Feb 2096 23:59
$ tq when 2099-12-31 23:59
Thu 31 Dec 2099 23:59
$ tq when 2100-01-01 00:00
Fri 1 Jan 2100 00:00
$ tq when 2100-02-29
! tq: '2100-02-29' is not a real date and time. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM.
[exit 1]
$ tq when 2099-04-31
! tq: '2099-04-31' is not a real date and time. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM.
[exit 1]

## QA-019 Titles are kept as typed: Unicode, quotes, punctuation, leading dash [add, list]
- origin: R-01, corner-case class "Titles"; specs task-capture (title words), task-list (title printed in full)
$ tq add café naïve 日本語 🎉 שלום
added #1  café naïve 日本語 🎉 שלום
$ tq add "don't forget milk"
added #2  don't forget milk
$ tq add 'call mom & dad (urgent!)'
added #3  call mom & dad (urgent!)
$ tq add -- -5 degrees
added #4  -5 degrees
$ tq add -p h -- --due is a title here
added #5  --due is a title here  [high]
$ tq add "  padded  "
added #6  padded
$ tq list
#5  high  -  --due is a title here
#1  -     -  café naïve 日本語 🎉 שלום
#2  -     -  don't forget milk
#3  -     -  call mom & dad (urgent!)
#4  -     -  -5 degrees
#6  -     -  padded

## QA-020 The Title prompt reads the line as typed [add]
- origin: R-01; specs task-capture (prompt for a missing title)
@stdin call mom & dad; echo $HOME `x`
$ tq add
! Title: <ANY>
added #1  call mom & dad; echo $HOME `x`
@stdin first line\nsecond line
$ tq add -p low
! Title: <ANY>
added #2  first line  [low]
$ tq list
#1  -    -  call mom & dad; echo $HOME `x`
#2  low  -  first line

## QA-021 Every priority spelling is accepted [priority, add, list]
- origin: R-01, corner-case class "Priorities"; specs task-priority
$ tq add a -p HIGH
added #1  a  [high]
$ tq add b -p H
added #2  b  [high]
$ tq add c --priority 1
added #3  c  [high]
$ tq add d -p Medium
added #4  d
$ tq add e -p m
added #5  e
$ tq add f -p 2
added #6  f
$ tq add g -p L
added #7  g  [low]
$ tq add h --priority=low
added #8  h  [low]
$ tq add i -p 3
added #9  i  [low]
$ tq add -p h j --due 2099-01-02 09:00
added #10  j  [high]  (due Fri 2 Jan 2099 09:00)
$ tq list
#10  high  Fri 2 Jan 2099 09:00  j
#1   high  -                     a
#2   high  -                     b
#3   high  -                     c
#4   -     -                     d
#5   -     -                     e
#6   -     -                     f
#7   low   -                     g
#8   low   -                     h
#9   low   -                     i

## QA-022 Each list view says when it is empty, and listing changes nothing [list]
- origin: R-01; specs task-list (no tasks, no done tasks, empty bin, listing changes nothing)
$ tq list
No tasks.
$ tq list --done
No done tasks.
$ tq list --bin
Nothing in the bin.
$ tq add buy milk
added #1  buy milk
$ tq list
#1  -  -  buy milk
$ tq list
#1  -  -  buy milk
$ tq list --done
No done tasks.
$ tq list --bin
Nothing in the bin.

## QA-023 Several IDs in one command, with repeats and both ID forms [done, rm, restore, args]
- origin: R-01, corner-case class "IDs"; specs task-completion, task-removal (several at once)
$ tq add one
added #1  one
$ tq add two
added #2  two
$ tq add three
added #3  three
$ tq done 001
done #1  one
$ tq rm 2 "#2" 3
removed #2  two  (restore with: tq restore 2)
removed #3  three  (restore with: tq restore 3)
$ tq restore 3 3
restored #3  three
$ tq done 1 3
#1 is already done
done #3  three
$ tq list
No tasks.

## QA-090 Travel: a due time added in one time zone is read in others as the same moment [due, list, add]
- origin: R-17, charter "Travel" (add in one zone, view in another); qa/README.md (`@env` after a command applies from the next command on); specs task-capture (due time keeps its meaning when the time zone changes)
@db new
@env TZ=Europe/Berlin
$ tq add review --due 2099-03-05 09:00
added #1  review  (due Thu 5 Mar 2099 09:00)
@env TZ=Asia/Tokyo
$ tq list
#1  -  Thu 5 Mar 2099 17:00  review
@env TZ=America/New_York
$ tq list
#1  -  Thu 5 Mar 2099 03:00  review
$ tq add call --due 2099-03-05 17:00
added #2  call  (due Thu 5 Mar 2099 17:00)
$ tq list
#1  -  Thu 5 Mar 2099 03:00  review
#2  -  Thu 5 Mar 2099 17:00  call

# Storage, upgrades and concurrency

Older databases, damaged or unwritable storage, and several commands at once. Written in
R-01. The v1 and v2 seed databases hold two tasks: #1 "earlier task one" (no due time)
and #2 "earlier task two" (due 15 Jan 2027, so its line is matched with `<ANY>`).

## QA-036 Upgrade day from version 1: every command works on the old tasks [upgrade, storage, done, rm, restore, list]
- origin: R-01, charter "Upgrade day"; specs task-priority and task-completion (existing data survives the upgrade)
@db v1
$ tq list
#2  -  <ANY>  earlier task two
#1  -  -<ANY>  earlier task one
$ tq list --done
No done tasks.
$ tq list --bin
Nothing in the bin.
$ tq add new -p high --due 2099-01-02 09:00
added #3  new  [high]  (due Fri 2 Jan 2099 09:00)
$ tq done 1
done #1  earlier task one
$ tq rm 2
removed #2  earlier task two  (restore with: tq restore 2)
$ tq list
#3  high  Fri 2 Jan 2099 09:00  new
$ tq list --done
#1  -  <TIME>  earlier task one
$ tq restore 2
restored #2  earlier task two
$ tq list
#3  high  <ANY>  new
#2  -     <ANY>  earlier task two

## QA-037 Upgrade day from version 2: old tasks can be binned, restored and finished [upgrade, storage, rm, restore, done, list]
- origin: R-01, charter "Upgrade day"; specs task-completion (tasks from before completion stay active)
@db v2
$ tq rm 1 2
removed #1  earlier task one  (restore with: tq restore 1)
removed #2  earlier task two  (restore with: tq restore 2)
$ tq list
No tasks.
$ tq list --bin
#2  -  <TIME>  earlier task two
#1  -  <TIME>  earlier task one
$ tq restore 1
restored #1  earlier task one
$ tq done 1
done #1  earlier task one
$ tq add after upgrade
added #3  after upgrade
$ tq list
#3  -  -  after upgrade

## QA-038 A new empty database lists nothing and numbers from 1 [storage, list, add]
- origin: R-01, corner-case class "Storage"
@db new
$ tq list
No tasks.
$ tq add first
added #1  first

## QA-039 Eight adds at once all succeed with distinct IDs [concurrency, add]
- origin: R-01, charter "Two terminals"; specs task-capture (two terminals add at the same time)
@parallel 8
$ tq add p1
$ tq add p2
$ tq add p3
$ tq add p4
$ tq add p5
$ tq add p6
$ tq add p7
$ tq add p8
$ tq list
#1  -  -  p<ANY>
#2  -  -  p<ANY>
#3  -  -  p<ANY>
#4  -  -  p<ANY>
#5  -  -  p<ANY>
#6  -  -  p<ANY>
#7  -  -  p<ANY>
#8  -  -  p<ANY>
$ tq add p9
added #9  p9

## QA-040 done on the same task from four terminals is harmless [concurrency, done]
- origin: R-01, corner-case class "Interruption and concurrency" (done and done on the same ID)
$ tq add one
added #1  one
@parallel 4
$ tq done 1
$ tq done 1
$ tq done 1
$ tq done 1
$ tq list --done
#1  -  <TIME>  one
$ tq list
No tasks.

## QA-041 add, done, rm and restore at once each apply [concurrency, add, done, rm, restore]
- origin: R-01, corner-case class "Interruption and concurrency" (add and done at once)
$ tq add one
added #1  one
$ tq add two
added #2  two
$ tq add three
added #3  three
$ tq rm 3
removed #3  three  (restore with: tq restore 3)
@parallel 5
$ tq rm 1
$ tq done 2
$ tq restore 3
$ tq add four
$ tq list
$ tq list
#3  -  -  three
#4  -  -  four
$ tq list --done
#2  -  <TIME>  two
$ tq list --bin
#1  -  <TIME>  one

## QA-042 The first use of a version 1 database from several terminals at once [concurrency, upgrade, storage]
- origin: R-01, charters "Upgrade day" and "Two terminals"
@db v1
@parallel 4
$ tq list
$ tq add a
$ tq add b
$ tq list --done
$ tq list
#2  -  <ANY>  earlier task two
#1  -  -<ANY>  earlier task one
#3  -  -<ANY>  <ANY>
#4  -  -<ANY>  <ANY>

## QA-043 A read-only data directory gives a one-line error, not a traceback [storage, errors]
- origin: R-01, corner-case class "Storage" (read-only directory); defect D-02
@known D-02
@db v2
@readonly
$ tq list
! tq: <ANY>
[exit 1]
$ tq add buy milk
! tq: <ANY>
[exit 1]
$ tq when +1h
<TIME>

## QA-044 A data directory that cannot be created gives a one-line error [storage, errors]
- origin: R-01, corner-case class "Storage" (no data directory, read-only parent); defect D-02
@known D-02
@readonly
$ tq add buy milk
! tq: <ANY>
[exit 1]

## QA-045 A corrupt database file gives a one-line error, not a traceback [storage, errors]
- origin: R-01, corner-case class "Storage" (corrupt file); defect D-03
@known D-03
@db corrupt
$ tq list
! tq: <ANY>
[exit 1]
$ tq add x
! tq: <ANY>
[exit 1]

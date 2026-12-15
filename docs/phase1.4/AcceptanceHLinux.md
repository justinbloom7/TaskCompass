<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Stage H manual acceptance — Linux

This is the proposed consolidated Linux interactive checkpoint for Stage H;
the owner has not authorized Stage H implementation or execution yet. Use it
only after the corresponding approval. Access to a database fixture or any
protected database operation requires separate explicit authorization.

Run on CentOS Stream 9. Use an isolated authorized fixture and injected evaluation instants.
Record revision, timestamps, environment report and evidence paths. Preserve failed
evidence. Use PASS, FAIL, NOT RUN, BLOCKED, NOT APPLICABLE or DEFERRED;
record approval and impact for any deferral.

## H-01 — Organization and capture

**Precondition.** Active pillar/subpillar, project, objective, inbox and independent fixtures.

1. Navigate each branch and use its New Task entry point.
2. Create an owned and an independent task; inspect menus and counts.

**Expected.** Ownership defaults, inbox and counts follow existing rules; each new task has an initial allocation.

**Observations.** ____________________

## H-02 — Deadline editing

**Precondition.** Active task with one allocation and a valid dataset zone.

1. Set a date-only deadline; enable time and enter midnight.
2. Change the fixed date, then disable time and finally date; edit the title separately.

**Expected.** Fixed is the timed default; changes convert the date and time together; clearing time preserves date, clearing date removes all deadline fields, title edits preserve deadline.

**Observations.** ____________________

## H-03 — Floating and fixed zones

**Precondition.** Fixture offers a fold, gap, fractional offset and a fixed conversion crossing midnight.

1. Search IANA zones; check region, recent zones and offset/DST details.
2. Try a fixed gap and both fold occurrences, then save an identical floating wall time; change dataset zone.

**Expected.** Fixed gap explains rejection; fold requires choice; fixed instant and original-zone detail survive; floating retains wall time under valid gap/fold resolution.

**Observations.** ____________________

## H-04 — Multiple commitments

**Precondition.** Two contexts and a task with one implicit commitment.

1. Add an explicit commitment in each context on the same date; try a duplicate.
2. Edit the task title and change one allocation priority.

**Expected.** Implicit row becomes Unallocated; duplicate leaves state intact; title updates all rows and priority only the selected row.

**Observations.** ____________________

## H-05 — Scheduling and history

**Precondition.** An Unallocated row and a seeded Missed row.

1. Schedule the Unallocated row, move its explicit date and remove the schedule.
2. Reschedule the Missed row and inspect history and IDs.

**Expected.** Initial scheduling keeps ID; explicit changes preserve Rescheduled history and prior dates; the Missed row stays historical.

**Observations.** ____________________

## H-06 — Done for Now

**Precondition.** Repeatable and two consumable variants, with and without same-context future commitments.

1. Invoke Done for Now on one row per variant; inspect current and historical rows.
2. Advance the fixture to the next day.

**Expected.** Source becomes Satisfied, other commitments remain, successor follows type/context rule and inherits priority when new; no deadline edit or automatic reactivation.

**Observations.** ____________________

## H-07 — Completion and reopening

**Precondition.** Consumable with multiple ongoing allocations and a repeatable control.

1. Attempt repeatable completion; complete consumable from a selected row.
2. Inspect completed view, then reopen.

**Expected.** Repeatable stays active; consumable source Satisfied, others Cancelled, one completed representative; reopen creates Unallocated with source context/priority and retained deadline.

**Observations.** ____________________

## H-08 — Work history

**Precondition.** A task with linked work on a date different from its planned date.

1. Inspect the linked entry; Record Work independently; correct an eligible entry.

**Expected.** Actual date/zone and planning date are distinct; independent work and correction remain available.

**Observations.** ____________________

## H-09 — Mixed undo and redo

**Precondition.** Action history starts empty and fixture clock can advance.

1. Edit a deadline, reschedule, and Done for Now; undo the sequence.
2. Advance day and redo the sequence, comparing snapshots.

**Expected.** Each user action is one unit, with exact logical state restoration and absolute replay.

**Observations.** ____________________

## H-10 — Calendar Preferences

**Precondition.** Existing work, explicit schedule and date-only deadline.

1. Change zone, week start and working days independently.
2. Schedule work on a nonworking day and inspect prior records.

**Expected.** One consolidated dialog and correct relative date behavior; changes preserve historical/explicit dates, and advisory days allow all actions.

**Observations.** ____________________

## H-11 — Missed reconciliation across startup, resume and calendar boundary (proposed)

This additional checkpoint is proposed for Stage H review; it is not yet an
accepted acceptance criterion or authorization to run database operations.

**Precondition.** After Stage H implementation approval, prepare an explicitly
authorized isolated fixture with an unfinished allocation and a controllable
evaluation clock in the dataset calendar zone.

1. Launch before the applicable calendar boundary and confirm the allocation
   remains ongoing.
2. Advance the evaluation instant across the boundary, resume the application,
   and inspect the resulting allocation and receipt history.
3. Close and relaunch at the same instant, then confirm reconciliation is
   idempotent and unrelated/later commitments remain unchanged.

**Expected.** Reconciliation uses the dataset calendar boundary, persists one
valid Missed transition with frozen source/date and revision history, does not
duplicate it on repeated startup/resume, and does not rewrite later commitments.
Automated T04.27/T06.07 coverage remains required; this GUI observation does
not replace it.

**Observations.** ____________________

## Copyable result summary

```text
Stage H | Linux
Revision / environment report =
Fixture and user / timestamp =
Evidence paths =
H-01 = NOT RUN
H-02 = NOT RUN
H-03 = NOT RUN
H-04 = NOT RUN
H-05 = NOT RUN
H-06 = NOT RUN
H-07 = NOT RUN
H-08 = NOT RUN
H-09 = NOT RUN
H-10 = NOT RUN
H-11 = NOT RUN (proposed)
Failures, observations or approved deferrals =
```

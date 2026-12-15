<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Stage H manual acceptance — Linux

This is the approved consolidated Linux interactive checkpoint for Milestone
1.4, Stage H. The owner has authorized implementation and preparation only;
the GUI session and any native database access or writes still require a
separate explicit approval. Do not run this checklist before that approval.

Run on CentOS Stream 9 using the Stage H build and an owner-authorized isolated
schema 4 fixture. Record revision, timestamps, environment report and evidence
paths. Preserve failed evidence. Use PASS, FAIL, NOT RUN, BLOCKED, NOT
APPLICABLE or DEFERRED; record approval and impact for any deferral.

### Prepared setup and execution boundary

The application supports an owner-controlled evaluation-clock file:

```sh
cmake --build build --parallel 2 --target TaskCompass
printf '%s\n' '1798761540000' > /tmp/taskcompass-stage-h-clock-ms
```

Launch the app with `--evaluation-clock-file /tmp/taskcompass-stage-h-clock-ms`.
The file contains only a positive UTC epoch-millisecond integer. Update it
while the app is open to advance the acceptance clock; the app polls once per
second only in this explicit test mode. This does not change the host clock or
time zone. The clock value above is an example and must be replaced with
reviewed instants for the scenario. `--evaluation-instant-ms <epoch-ms>` is
available when a fixed clock is sufficient.

**Execution blocker:** the application must connect using an already-authorized
least-privilege runtime account for the schema 4 fixture. The known Stage E
fixture identities expose a migrator and reader; the reader cannot perform
acceptance writes, and AGENTS.md prohibits using an elevated migrator as the
application account. No fixture or account/grant changes are authorized here.
Before GUI approval, confirm an existing authorized runtime identity is
available and its credential can be retrieved from the protected local store.
If unavailable, stop; do not create an account, change grants, or put a
password in shell history, environment files, or conversation.

The complete H-01–H-11 checklist is intended as one GUI session after a
separately reviewed isolated-fixture setup. Preserve the fixture, prior rows,
backups and evidence. No fixture replacement, restore, cleanup, migration or
replay of an interrupted write is part of this checklist.

The final application launch command and fixture-seeding procedure remain
blocked on runtime identity confirmation. Do not substitute a development
database, use the migrator as the application account, or put passwords in
shell commands. The GUI approval request will include the exact fixture,
existing account identity, expected additive rows and backup plan only after a
permitted runtime path is established.

### Deterministic session sequence

Use one application launch for H-01–H-11. Create the scenario records through
the GUI actions being tested, then reuse those records in later checks; no
separate data-building session is needed. Use stable visible prefixes such as
`H-01`, `H-04`, and `H-11` in test titles. The acceptance clock file controls
all date transitions. For America/Denver, use noon local time on the listed
dates so the cases do not depend on host time or midnight DST ambiguity.

| Checklist items | Scenario built in the same session |
| --- | --- |
| H-01–H-03 | Create an independent Consumable and an owned Consumable. Reuse the independent task for date-only, fixed, floating, DST gap/fold and zone-conversion edits. |
| H-04–H-05 | Create two Contexts and one task with contextless and context-bound Unallocated rows. Exercise deterministic D-08 reuse, then schedule three same-Task commitments on consecutive dates to inspect reached/unreached Missed behavior, rescheduling and history. |
| H-06–H-07 | Create one Repeatable and two Consumables, one with multiple ongoing allocations. Use separate titles and inspect each row's identity, work history, completion and reopening. |
| H-08–H-10 | Record work for a planned task on another actual date; reuse the same task for mixed undo/redo. Change Calendar Preferences and create a nonworking-day allocation. |
| H-11 | Create an earlier unfinished commitment and a later same-Task commitment. Start the clock before the later commitment's date, then advance it to that date. Repeat startup/resume at the same instant and inspect the frozen Missed record and unchanged later/unrelated rows. |

The only records added by GUI actions or automatic reconciliation are synthetic
Stage H rows and their ordinary CommandRecord/LocalChange/WorkEntry history.
Calendar preference saves update DatasetPlanning. No schema, migration or
account data is part of the session. Before execution, the separately approved
setup wrapper must capture full-schema and row-only backups with hashes, a
redacted exact-grant snapshot and a fixture identity/readiness checkpoint. It
must preserve all artifacts. No restoration, cleanup or automatic replay is
allowed. If a write's outcome is uncertain, stop and reconcile its operation
identity and evidence before any continuation; recovery or read-only native
inspection requires its own authorization.

### Runtime account proposal — approval required

Offline review of `ProvisionFixture.py`, the port 34142 provisioning marker,
its saved grant records and `NativeRehearsal.md` confirms only
`taskcompass_phase14_migrate` and `taskcompass_phase14_read` were provisioned
for the schema 4 fixture. The old `taskcompass_phase13_app` identity is scoped
to the separate schema 3 compatibility database and is not an authorized
runtime for this schema 4 fixture. No live account inspection was performed.

If approved, the minimum new identity is
`taskcompass_phase14_app@127.0.0.1`, restricted to the existing Linux fixture
on port 34142 and schema `taskcompass_phase14_test`, data directory
`/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/r/34142/data`
(the preserved provisioning marker). Its password must be chosen by the owner
and entered through a secure local non-echoing prompt. After successful
authentication, the owner may explicitly opt into reuse through Linux Secret
Service under fixture label
`TaskCompass-Milestone-1.4-Stage-H-port-34142`; no plaintext fallback is
permitted.

The proposed exact privileges are table-level and limited to the listed
operations. SELECT covers workspace reads, operation-outcome lookup and the
read-only schema/version fingerprint that the desktop verifies on every
session. The mutable entity tables need INSERT/UPDATE for normal edits and
tombstones. WorkEntry needs INSERT/UPDATE for append-only recording and
correction. CommandRecord and LocalChange are append-only from the desktop.
DatasetPlanning is read and updated by Calendar Preferences. The application
does not need DELETE, DDL, grant authority, migration writes, or writes to
Dataset, SchemaMigration, MigrationAttempt, ApplicationUser or UserPreference.

```sql
CREATE USER 'taskcompass_phase14_app'@'127.0.0.1' IDENTIFIED BY '<entered securely at execution time>';
GRANT SELECT ON taskcompass_phase14_test.SchemaMigration TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT ON taskcompass_phase14_test.MigrationAttempt TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT ON taskcompass_phase14_test.Dataset TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON taskcompass_phase14_test.Task TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON taskcompass_phase14_test.Pillar TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON taskcompass_phase14_test.Project TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON taskcompass_phase14_test.Objective TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON taskcompass_phase14_test.Context TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT ON taskcompass_phase14_test.LegacyTaskContext TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON taskcompass_phase14_test.Allocation TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON taskcompass_phase14_test.WorkEntry TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT ON taskcompass_phase14_test.CommandRecord TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT ON taskcompass_phase14_test.LocalChange TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, UPDATE ON taskcompass_phase14_test.DatasetPlanning TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT ON taskcompass_phase14_test.ApplicationUser TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT ON taskcompass_phase14_test.UserPreference TO 'taskcompass_phase14_app'@'127.0.0.1';
```

Before CREATE USER, the approved setup procedure must verify the exact server,
port, datadir, schema and current account/grants. If the proposed account
already exists, stop and preserve its redacted grants; never reset its
password. After setup, verify the exact grant set and authenticate the app
account before any GUI writes. Account/grant DDL changes MariaDB privilege
metadata, while the GUI session changes only the listed fixture tables. Capture
pre-session schema/row backups and redacted grant evidence; do not restore them
under this approval.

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

1. Search the filtered Region/City IANA list and check offset/DST details.
2. Try a fixed gap and both fold occurrences, then save an identical floating wall time; change dataset zone.

**Expected.** Fixed gap explains rejection; fold requires a choice; fixed instant and original-zone detail survive; floating retains wall time and is interpreted in the dataset calendar zone.

**Observations.** ____________________

## H-04 — Multiple commitments

**Precondition.** Two contexts, one task with an Unallocated row, and a second
eligible Unallocated row in a different context.

1. Add commitments through the task action, verifying matching-context,
   contextless, then other-context Unallocated reuse. Exhaust reusable rows,
   add one explicitly requested commitment, then try a duplicate.
2. Edit the task title and change one allocation priority.

**Expected.** Reused identity is updated to the requested context/date; remaining
rows stay unchanged; a new row is created only after reusable rows are exhausted
and the user explicitly adds a commitment. Duplicate rejection leaves state
intact; title updates all rows and priority only the selected row.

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

## H-11 — Missed reconciliation across startup, resume and calendar boundary

**Precondition.** After Stage H implementation approval, prepare an explicitly
authorized isolated fixture with an unfinished allocation and a controllable
evaluation clock in the dataset calendar zone.

1. Seed an unfinished earlier explicit allocation and a later qualifying
   commitment for the same Task. Launch at a calendar date before the later
   commitment is reached; confirm the earlier allocation remains ongoing.
2. Advance the evaluation-clock file to the later commitment's date and wait
   for the one-second poll/resume reload. Inspect the Missed transition, frozen
   date, revision and automatic receipt.
3. Restart at the same instant and verify idempotence. Confirm an earlier
   allocation without a later reached commitment, the later commitment and
   unrelated records remain unchanged.

**Expected.** Midnight alone does not mark every earlier unfinished allocation
Missed. Reconciliation uses the persisted dataset calendar zone and only marks
an earlier unfinished allocation when its applicable later commitment is
reached. It persists one valid Missed transition with frozen source/date and
revision history, does not duplicate it on repeated startup/resume or zone
changes, and does not rewrite later commitments.
Focused synthetic T04.27/T04.28/T06.07 automation is recorded in the current
Stage H milestone update. This GUI observation remains required for interactive
acceptance and does not replace the automated checks or establish MariaDB
interruption behavior.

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
H-11 = NOT RUN
Failures, observations or approved deferrals =
```

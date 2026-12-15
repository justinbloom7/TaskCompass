<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Stage H manual acceptance — Linux

This is the prepared consolidated Linux interactive checkpoint for Milestone
1.4, Stage H. The account setup and read-only application-row preservation
check are complete and accepted by the owner. The GUI session and its expected
application-data writes still require separate explicit approval. Do not run
the commands below until that approval is given.

Run on CentOS Stream 9 using the Stage H build and an owner-authorized isolated
schema 4 fixture. Record revision, timestamps, environment report and evidence
paths. Preserve failed evidence. Use PASS, FAIL, NOT RUN, BLOCKED, NOT
APPLICABLE or DEFERRED; record approval and impact for any deferral.

### Prepared setup and execution boundary

**Authorized target prepared for approval:** the existing isolated Linux
fixture at `127.0.0.1:34142`, schema `taskcompass_phase14_test`, data directory
`/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/r/34142/data`.
The application identity is the already-provisioned
`taskcompass_phase14_app@127.0.0.1`. The exact grants, runtime authentication,
and unchanged application rows were verified. The existing owner-selected
reader and app credentials are retrieved from the protected Linux Secret
Service when available; otherwise the runner prompts locally without echo.
No account operation is part of GUI acceptance.

**Evaluation clock:** the runner creates a private file containing a positive
UTC epoch-millisecond value and launches the app with
`--evaluation-clock-file`. The app polls once per second. Editing that file
does not change the system clock or time zone. The initial value is
`1797361200000` (2026-12-15 12:00 America/Denver); H-11 advances it to
`1797447600000` (2026-12-16 12:00 America/Denver).

The first command verifies the account checkpoint, fixture identity and
grants, retrieves the existing protected credentials, writes a fresh full
schema and row-only pre-session backup with SHA-256 sidecars, records the
environment/build, creates the clock file, and launches the app. H-01–H-10
and the H-11 live boundary-timer check use this launch. After closing it
normally, the runner stores a read-only row snapshot. The second command is solely the
necessary H-11 startup/resume check. It requires the exact first-session
evidence directory, successful exit and post-session snapshot, matching backup
hashes and binary, no earlier resume attempt, and the clock set to the Dec 16
boundary. It records a pre-resume row snapshot, launches the same build once,
and records a post-resume row snapshot. It does not rebuild, reset the clock,
repeat completed GUI actions or replay the first launch.

Both commands preserve the original fixture and every checkpoint. They do not
restore, clean, replace or migrate the fixture, change accounts/grants/passwords,
or automatically retry an uncertain GUI write. On any failed check or uncertain
result, stop; preserve the console output, journal, evidence directory and
fixture, and do not rerun either command without a separately reviewed recovery
decision. If any UI result or evidence check differs, mark that H item FAIL,
stop, preserve the console output, journal, evidence directory, clock file and
fixture, and do not rerun either command, undo a surprising state, or attempt
repair or cleanup. Close the app only if it is responsive and safe to close.

### Consolidated launch commands (approval required)

First launch:

```bash
python3 scripts/phase14/stage-h/linux-acceptance.py --launch-gui --remember-credentials
```

After H-01–H-10, use H-11's controlled clock and keep the app open through the
boundary-timer observation. The runner prints the exact clock-file path. Set
it to the Dec 15 start instant before creating the H-11 commitments:

```bash
printf '%s\n' '1797361200000' > '/absolute/evidence/path/evaluation-clock-ms.txt'
```

After confirming the earlier allocation is still ongoing, advance to the
Dec 16 boundary while the app remains open:

```bash
printf '%s\n' '1797447600000' > '/absolute/evidence/path/evaluation-clock-ms.txt'
```

Inspect the timer-triggered Missed transition. Then close the app normally,
wait for the first-session snapshot and evidence-directory report, and use the
one-time resume command below.

Then run the one-time H-11 restart with the same evidence directory printed by
the first command:

```bash
python3 scripts/phase14/stage-h/linux-acceptance.py --resume-gui '/absolute/evidence/path' --remember-credentials
```

The resume command refuses incomplete/failed first sessions, changed backup or
binary hashes, a wrong clock value, or any prior resume start. It records its
start before launching, so an uncertain resume is never replayed.

### Deterministic session sequence

Use one initial application launch for H-01–H-10 and H-11's boundary-timer
check, then the single approved restart command for H-11 startup/idempotence.
Create scenario records through the GUI actions being tested and reuse them;
no separate data-building session is needed. Use visible prefixes such as
`H-01`, `H-04`, and `H-11` in titles. The evaluation clock controls date
transitions independently of the machine clock and time zone. For
America/Denver, use the listed noon values to avoid midnight and DST ambiguity.

| Checklist items | Scenario built in the same session |
| --- | --- |
| H-01–H-03 | Create an independent Consumable and an owned Consumable. Reuse the independent task for date-only, fixed, floating, DST gap/fold and zone-conversion edits. |
| H-04–H-05 | Create two Contexts and one task with contextless and context-bound Unallocated rows. Exercise deterministic D-08 reuse, then schedule three same-Task commitments on consecutive dates to inspect reached/unreached Missed behavior, rescheduling and history. |
| H-06–H-07 | Create one Repeatable and two Consumables, one with multiple ongoing allocations. Use separate titles and inspect each row's identity, work history, completion and reopening. |
| H-08–H-10 | Record work for a planned task on another actual date; reuse the same task for mixed undo/redo. Change Calendar Preferences and create a nonworking-day allocation. |
| H-11 | Create an earlier unfinished commitment and a later same-Task commitment. Advance the clock while the app is running to test the calendar-boundary timer, close normally, then use the one-time resume command at the same instant to test startup and idempotence. |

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

Offline review of `NativeRehearsal.md`, both Linux provisioning markers and
their saved grants resolves the port discrepancy. Port numbers are local to
each host: Windows Stage C used port 34142; Linux Stage C assigned port 34142
to the populated migration source and port 34152 to its schema 4 clone for
constraint probes. Linux Stages D–F then used port 34152 and added accepted
synthetic records there. Both Linux markers describe separate MariaDB 10.5.29
servers, schema `taskcompass_phase14_test`, strict mode and enabled foreign-key
and check enforcement. They are not interchangeable.

Stage H will use the existing Linux port 34142 schema 4 source fixture at
`/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/r/34142/data`.
It has the populated organization/workspace baseline. Keeping Stage H's
synthetic GUI records on this fixture leaves the accepted Stage D–F evidence
and records on port 34152 intact. The runner will reverify the port 34142
marker, process/listener, server identity, datadir, schema and grants and will
capture fresh backups before account setup and GUI execution. No live account
or row inspection was done in this review.

Saved provisioning records list only `taskcompass_phase14_migrate` and
`taskcompass_phase14_read` on the Linux schema 4 fixtures. The old
`taskcompass_phase13_app` belongs to a separate schema 3 compatibility
fixture. The Stage H identity is
`taskcompass_phase14_app@127.0.0.1`, scoped to port 34142 and
`taskcompass_phase14_test`. The owner chooses and enters its password through
a local non-echoing prompt. Optional reuse uses Linux Secret Service under
`TaskCompass-Milestone-1.4-Stage-H-port-34142`; no plaintext fallback is used.

### Runtime grant review

The Stage H production read/write path requires these table operations:

| Table | Required operations | Stage H use |
| --- | --- | --- |
| SchemaMigration, MigrationAttempt, Dataset | SELECT | Runtime schema/version/dataset verification |
| Task, Pillar, Project, Objective, Context | SELECT, INSERT, UPDATE | Workspace/org reads, creation, edits, archive/restore, task edits |
| Allocation | SELECT, INSERT, UPDATE | Scheduling, rescheduling, lifecycle, automatic Missed reconciliation |
| WorkEntry | SELECT, INSERT, UPDATE | Work History, recording and correction/voiding |
| CommandRecord, LocalChange | SELECT, INSERT | Operation outcome checks, undo/redo receipts and local-change history |
| DatasetPlanning | SELECT, UPDATE | Shared Calendar Preferences with revision checks |

The app does not require DELETE, DDL, grant authority, migration writes or
LegacyTaskContext access. It constructs a PreferenceService but the Stage H
window calls only its DatasetPlanning operations; it calls neither
ApplicationUser nor UserPreference repository operations. SELECT-only on
UserPreference would permit reads but not preference creation, revisioned
updates or tombstones. Since Stage H exposes no UserPreference UI, the exact
Stage H minimum omits both UserPreference and ApplicationUser privileges. Any
later UI using shared user/application preference scopes needs a separate
privilege review. The exact grant SQL printed by `--offline-plan` is:

```sql
GRANT SELECT ON `taskcompass_phase14_test`.`SchemaMigration` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT ON `taskcompass_phase14_test`.`MigrationAttempt` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT ON `taskcompass_phase14_test`.`Dataset` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON `taskcompass_phase14_test`.`Task` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON `taskcompass_phase14_test`.`Pillar` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON `taskcompass_phase14_test`.`Project` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON `taskcompass_phase14_test`.`Objective` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON `taskcompass_phase14_test`.`Context` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON `taskcompass_phase14_test`.`Allocation` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE ON `taskcompass_phase14_test`.`WorkEntry` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT ON `taskcompass_phase14_test`.`CommandRecord` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, INSERT ON `taskcompass_phase14_test`.`LocalChange` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT, UPDATE ON `taskcompass_phase14_test`.`DatasetPlanning` TO 'taskcompass_phase14_app'@'127.0.0.1';
```

### Existing reader credential reset — separately authorized

The reader password cannot be recovered from the fixture marker or grant
record. The owner authorized a one-time reset for only
`taskcompass_phase14_read@127.0.0.1` on Linux port 34142. The procedure
verifies fixture identity and the exact existing SELECT grant through the
local socket administrator, saves redacted before/after grants and identity
evidence, prompts for an owner-chosen replacement without echo, then
authenticates the reader. It changes no schema rows or grants and does not
create or alter any other account. Optional credential storage uses Linux
Secret Service; there is no plaintext fallback.

The reset journal is
`build-phase14-native-resume.H0VIHFwa/stage-h/reader-password-reset.jsonl`.
`RESET_STARTED` is durably recorded before `ALTER USER`; an uncertain result
blocks replay. There is no automatic retry or rollback. No schema backup is
needed because application data is not modified; account identity and
redacted grant evidence are preserved. Execute the owner-approved reset with:

```bash
python3 scripts/phase14/stage-h/linux-acceptance.py --reset-reader-password --remember-credentials
```

The later runtime-account setup remains a separate operation and must verify
the reset reader credential before any app-account changes.

### Account execution and interruption handling

The single account command, after approval, is:

```bash
python3 scripts/phase14/stage-h/linux-acceptance.py --execute-account-setup --remember-credentials
```

The procedure uses the existing local socket-authenticated MariaDB
administrator, never the migrator. It verifies the marker/process/listener,
server identity, datadir, schema and SQL enforcement settings; authenticates
the existing reader; compares saved and live reader grants; and captures
full-schema and row-only backups with SHA-256 evidence before checking whether
the app account exists. If that account exists, it saves its redacted grants
and stops unchanged. If absent, it accepts the owner-chosen password only via
a non-echoing prompt, then issues CREATE USER and each exact table GRANT once.
It verifies the complete live grant set and authenticates the new account
before optionally saving its credential in Secret Service.

The append-only journal is
`build-phase14-native-resume.H0VIHFwa/stage-h/account-setup.jsonl`; backups and
redacted evidence are under `stage-h/evidence/account-setup-<run-id>/`. Each
CREATE USER/GRANT has a durable begin and completion event. A partial or
uncertain account/grant operation blocks replay. No automatic rollback or
grant replay is attempted; any read-only investigation of partial state needs
separate approval. No password, SQL containing the password, or credential is
written to evidence. If Secret Service is unavailable, the procedure does not
fall back to a plaintext file and future sessions prompt again.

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

**Precondition.** After runtime-account setup and GUI session receive separate
approval, use the explicitly verified isolated fixture, an unfinished
allocation and the controllable evaluation clock in the dataset calendar zone.

1. In the initial session, complete H-01–H-10. Before H-11, set the controlled
   clock back to `1797361200000` (2026-12-15 12:00 America/Denver) with the
   printed `printf` command. Set Calendar Preferences to `America/Denver`.
2. Create an explicit unfinished allocation dated 2026-12-14 and a later
   qualifying commitment for the same Task dated 2026-12-16. Confirm the earlier
   row remains ongoing before the later commitment date is reached.
3. While the app remains open, set `evaluation-clock-ms.txt` to
   `1797447600000` (2026-12-16 12:00 America/Denver). Wait for the one-second
   clock poll and calendar-boundary reconciliation. Inspect the Missed
   transition, frozen date, revision and automatic receipt. This tests the
   production boundary timer without changing the OS clock or time zone.
4. Close the app normally and wait for the runner to save the first session's
   post-session row snapshot. Copy its printed evidence directory. Run the
   one-time `--resume-gui` command from above using that exact directory; it
   launches the same binary with the same boundary clock. Verify startup
   reconciliation is idempotent and the Missed receipt is not duplicated.
5. Confirm an earlier allocation without a later reached commitment, the later
   commitment and unrelated rows remain unchanged. Do not run the resume command
   more than once; it journals `GUI_RESUME_STARTED` before launching.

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
H-01 = [PASS / FAIL / NOT RUN / BLOCKED]
H-02 = [PASS / FAIL / NOT RUN / BLOCKED]
H-03 = [PASS / FAIL / NOT RUN / BLOCKED]
H-04 = [PASS / FAIL / NOT RUN / BLOCKED]
H-05 = [PASS / FAIL / NOT RUN / BLOCKED]
H-06 = [PASS / FAIL / NOT RUN / BLOCKED]
H-07 = [PASS / FAIL / NOT RUN / BLOCKED]
H-08 = [PASS / FAIL / NOT RUN / BLOCKED]
H-09 = [PASS / FAIL / NOT RUN / BLOCKED]
H-10 = [PASS / FAIL / NOT RUN / BLOCKED]
H-11 = [PASS / FAIL / NOT RUN / BLOCKED]
Failures, observations or approved deferrals =
```

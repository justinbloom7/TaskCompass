<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Stage H manual acceptance — Linux

This is the prepared consolidated Linux interactive checkpoint for Milestone
1.4, Stage H. The account setup and read-only application-row preservation
check are complete and accepted by the owner. The GUI session and its expected
application-data writes still require separate explicit approval. Do not run
the commands below until that approval is given. Current status and the grant
correction are recorded in the final addendum below; earlier sections preserve
the chronology of the first failed startup.

Run on CentOS Stream 9 using the Stage H build and an owner-authorized isolated
schema 4 fixture. Record revision, timestamps, environment report and evidence
paths. Preserve failed evidence. Use PASS, FAIL, NOT RUN, BLOCKED, NOT
APPLICABLE or DEFERRED; record approval and impact for any deferral.

### Prepared setup and execution boundary

**Execution attempt on 2026-12-16:** The approved initial command was invoked
from the Codex restricted execution environment and stopped before credential
retrieval, backup capture or GUI launch. The shared readiness guard reported
port 34142 listener state indeterminate because `ss` could not open a netlink
socket (`Operation not permitted`). It did not rename markers or start another
MariaDB instance. No GUI acceptance action was performed. The command was not
retried; any new launch attempt requires a fresh explicit authorization after
the execution environment can inspect listener state.

**Approved launch started:** After the owner approved a fresh host-level
invocation, the same initial command passed fixture readiness. It classified
port 34142 as `starting-existing-fixture`, restarted and verified the existing
fixture, authenticated the existing accounts, captured the pre-session
backups, and launched the application. The private run directory is
`/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261217T020652Z-11809`.
The GUI session is in progress; no H-item result has been reported yet. Close
the application normally after the initial-session checklist and let the
runner record its post-session snapshot. Do not start another initial session.

**Initial session closed with startup failure:** The owner reported the GUI
warning `Uninitialized, partial, or unexpected schema. Use the reviewed
migration/recovery procedure. Use View → Reload after resolving the problem.`
This warning is not expected for the Stage H schema 4 application. No H
checklist action was performed. The owner dismissed the warning and closed the
window normally. The runner exited 0 and wrote the post-session row snapshot;
the full-schema backup SHA-256 is
`51b568d7ca866aa2f18fbb7b88561fc17b72370e5a619756695f6f9c3e6c6c19`, and
both before/after row-only snapshots have SHA-256
`7d3b25fe791ec5077ff191836b9671a98e528c78c96dc673d763d8141d94d8d0`.
Application stdout/stderr are empty. Treat H-01 as FAIL/BLOCKED at startup;
H-02–H-11 remain NOT RUN. Preserve this run and do not reload, migrate, repair,
or relaunch pending a separate diagnosis and authorization.

**Offline root-cause review:** The preserved schema 4 backup contains the 16
expected tables, while the approved app grant snapshot contains only 13
table-level grants. It has no privilege on `LegacyTaskContext`,
`ApplicationUser`, or `UserPreference`. The app's startup calls
`MigrationRunner::verify()`, whose schema-shape check expects all 16 names
from `information_schema.TABLES`; its subsequent structural/fingerprint
checks also issue `SHOW CREATE TABLE` for every expected table. MariaDB
filters table listings to objects for which the account has a privilege, and
`SHOW CREATE TABLE` requires `SELECT`. Thus the exact startup message is
explained by the verified 13-versus-16 visibility mismatch. No evidence
indicates partial DDL or an application write; the before/after row snapshot
hashes match.

**Resolution requires approval:** The source verifier's full-schema check
cannot run under the current 13-table grant set. The least disruptive
integrity-preserving correction is three additive table-level `SELECT`
grants for the existing `taskcompass_phase14_app@127.0.0.1` account on this
isolated fixture:

```sql
GRANT SELECT ON `taskcompass_phase14_test`.`LegacyTaskContext` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT ON `taskcompass_phase14_test`.`ApplicationUser` TO 'taskcompass_phase14_app'@'127.0.0.1';
GRANT SELECT ON `taskcompass_phase14_test`.`UserPreference` TO 'taskcompass_phase14_app'@'127.0.0.1';
```

These grants would allow the runtime account to read those three tables' rows
as well as inspect their schemas. `ApplicationUser` and `UserPreference` are
also the approved shared-preference storage path; `LegacyTaskContext` is
needed only because the verifier validates the complete retained schema.
No DML, DDL, global or grant-option privilege is proposed. The prior GUI
approval explicitly excluded account/grant changes, so none were executed.
Any authorization to apply the statements and verify them must be separate.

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

For the other date-driven checks, replace the path with the exact clock-file
path printed by the first command and use these values:

```bash
printf '%s\n' '1797534000000' > '/absolute/evidence/path/evaluation-clock-ms.txt'  # 2026-12-17 12:00 America/Denver (H-05)
printf '%s\n' '1797620400000' > '/absolute/evidence/path/evaluation-clock-ms.txt'  # 2026-12-18 12:00 America/Denver (H-05/H-06)
printf '%s\n' '1797706800000' > '/absolute/evidence/path/evaluation-clock-ms.txt'  # 2026-12-19 12:00 America/Denver (H-09)
printf '%s\n' '1797793200000' > '/absolute/evidence/path/evaluation-clock-ms.txt'  # 2026-12-20 12:00 America/Denver (H-09 redo)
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
| H-04–H-05 | Create two Contexts and one task with contextless and context-bound Unallocated rows. Exercise deterministic D-08 reuse, then schedule three same-Task commitments on Dec 16, 17 and 18, 2026. Advance the clock to Dec 17 and Dec 18 to inspect reached/unreached Missed behavior, reschedule and history. |
| H-06–H-07 | At Dec 18, create one Repeatable and two Consumables, one with a same-context Dec 20 commitment, and one with multiple ongoing allocations. Use separate titles and inspect each row's identity, work history, completion and reopening. |
| H-08–H-10 | Record work dated Dec 18 for a planned Dec 20 task; use a separate task for mixed undo/redo on Dec 19–20. Change Calendar Preferences and create a nonworking-day allocation. |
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
| UserPreference | SELECT, INSERT, UPDATE | Shared per-user/application time-display preference |

The app does not require DELETE, DDL, grant authority, migration writes or
LegacyTaskContext access. `ApplicationUser` remains SELECT-only. Stage H's
shared 12/24-hour display preference is stored in the application scope of
`UserPreference`; saving it requires INSERT for the first value and UPDATE for
subsequent revisions/tombstones. The original runtime grant set incorrectly
left this table SELECT-only. The owner approved adding only INSERT and UPDATE
for this isolated fixture after the GUI reported a preference-write error.
The migration runner also inspects the complete schema-4 table set and requires
`SHOW CREATE TABLE` access; the final grants are listed in the addenda below.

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

### Final addendum — schema-verifier grant correction and current status

On 2026-12-17, after the owner-reported startup failure, the owner explicitly
approved exactly three additional read-only grants. The approved command
completed successfully against only the existing Linux fixture at
`127.0.0.1:34142`, schema `taskcompass_phase14_test`:

```text
python3 scripts/phase14/stage-h/linux-acceptance.py --add-schema-inspection-select-grants
```

The runner first checked the exact prior 13 grants and corresponding visible
table set, then added `SELECT` on `LegacyTaskContext`, `ApplicationUser`, and
`UserPreference`. It verified the exact final 16 grants, all 16 expected
schema tables visible to the runtime account, and successful `SHOW CREATE
TABLE` for each newly visible table. The protected journal and evidence are
preserved at the evidence root; the operation evidence directory is
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/schema-inspection-grants-20261217T031109Z-18794`.
The change added no write, DDL, global or grant-option privilege and changed no
application data or password. The original 13-grant snapshot and failed GUI
startup artifacts remain intact.

The grant correction fixes the identified metadata-visibility blocker, but it
does not establish GUI acceptance. The prior GUI session remains H-01
FAIL/BLOCKED at startup and H-02–H-11 NOT RUN. No GUI relaunch was performed
under the grant approval. A fresh consolidated GUI session, including its
pre-session backups and evidence journal, requires separate approval. All
application-row snapshots from the failed initial attempt remain equal.

The read grants on `ApplicationUser` and `UserPreference` are limited to
schema verification and the approved Stage H runtime table set; they do not
authorize or enable preference writes. Any expanded user-preference write
surface must undergo its own application-path and least-privilege review.

### Current GUI session after grant correction

The owner approved one fresh GUI acceptance session after the grant correction.
The initial invocation exposed a runner checkpoint bug: the account-setup
`COMPLETE` event was present, but subsequent failed-session events meant it was
not the journal's last event. The code now searches for the verified app
account completion event in the append-only journal, consistent with the
resume checkpoint verifier. The focused regression and all 18 offline tests
pass; compilation and `git diff --check` pass.

The corrected command is running the application against the same verified
fixture and runtime account. Its evidence is
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261217T031343Z-19068`.
It has completed preflight and captured fresh pre-session full-schema and
row-only backups. The controlled clock starts at `1797361200000`
(2026-12-15 12:00 America/Denver). Complete the approved H-01–H-10 checks in
this single session; use the exact clock values in the corresponding checklist
sections for H-05/H-06/H-09/H-11. Keep the app open through H-11's live boundary
check. If any check fails or is uncertain, stop, close normally if possible,
preserve the session and evidence, and do not replay or clean up. After the
initial session and its post-session evidence are verified, the separately
authorized one-time H-11 resume command may be used. No H result is marked
PASS until owner results and preserved snapshots are reconciled.

**Session closed at the H-01 precondition:** The owner confirmed the schema
warning was gone, but the workspace showed no existing Pillars. They closed
the application normally without performing H-item actions. The runner exited
0 and recorded the post-session row snapshot. Before/after row-only hashes
match exactly at
`7d3b25fe791ec5077ff191836b9671a98e528c78c96dc673d763d8141d94d8d0`; no
application rows changed. Mark H-01 BLOCKED (required organizational test
fixtures are absent) and H-02–H-11 NOT RUN. The preserved session directory is
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261217T031343Z-19068`.

The currently approved expected writes cover Task, Context, Allocation,
WorkEntry, CommandRecord, LocalChange, DatasetPlanning and automatic Missed
transitions. They do not explicitly include creating Pillar, Project or
Objective records. Do not create those records or relaunch the app until this
fixture-preparation scope is clarified and authorized. This session does not
count as GUI acceptance.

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

**Fixture preparation.** If these entries are absent, create the synthetic
organization hierarchy through the GUI: **Organize → New Pillar…** named
`H-01 Acceptance Pillar`; select it and right-click → **New Subpillar…** named
`H-01 Acceptance Subpillar`; select the Pillar and choose **Organize → New
Project…** named `H-01 Acceptance Project`; select that Project and choose
**Organize → New Objective…** named `H-01 Acceptance Objective`. Confirm the
Project is under the Pillar and the Objective is under the Project. Leave
descriptions blank. Pillars/Subpillars are navigation containers; tasks are
owned by Projects/Objectives.

1. Select the Project and choose **Organize → New Task Under Selection…**.
   Create `H-01 Project Task` as **Consumable**, with no deadline, **No
   context**, and **Schedule on a specific date** unchecked. Confirm its owner
   is the Project and it has one initial Unallocated allocation.
2. Select the Objective and create `H-01 Objective Task` with the same type and
   initial allocation settings. Confirm the Objective owner.
3. Select **Independent tasks** and choose **Task → New Task…**.
   Create `H-01 Independent Deadline Task` with the same settings. Confirm it
   appears in the independent view. Reuse this task for H-02/H-03 and leave it
   with a date-only deadline for H-10.
4. Navigate the Pillar, Subpillar, Project, Objective, **All tasks**, and
   **Independent tasks** views.
   Inspect the New Task/organization menus where available and verify task
   counts remain deduplicated by Task identity.

**Expected.** Ownership defaults, independent-task capture and counts follow
existing rules; each new task has an initial allocation.

**Observations.** ____________________

**Count verification moved to H-04.** The count assertion that multiple
allocations for one Task do not inflate organizational task counts is tested
in H-04 after multiple commitments exist. This moves the verification point; it
does not waive the requirement.

**Owner-reported result — 2026-12-17: PASS.** All 17 applicable checks passed:
organizational navigation, task creation and ownership defaults, initial
Allocations, context menus, correct view placement, independent-task behavior
and organizational counts. The report's “Inbox” entry refers to the same
Independent tasks view, not a separate view. The multiple-Allocation count
assertion is deferred to H-04 solely because that scenario creates the needed
multiple commitments; coverage is not waived. H-02 is next.

## H-02 — Deadline editing

**Precondition.** Active task with one allocation and a valid dataset zone.

1. Set a date-only deadline of **2026-12-18**; confirm no time is present.
2. Enable time. Confirm the editor defaults to Fixed, set **09:30** in
   `America/Denver`, and save. Change the date to **2026-12-19**; verify 09:30
   remains. Disable time and verify the date remains; clear the date and verify
   all deadline fields clear. Set the deadline again, edit the title, and verify
   the deadline is unchanged.

**Expected.** Fixed is the timed default; changes convert the date and time together; clearing time preserves date, clearing date removes all deadline fields, title edits preserve deadline.

**Observations.** ____________________

**Owner-reported result — 2026-12-17: PASS.** The owner reports all date-only,
timed, preservation and clearing checks passed. They tested both **00:00** and
the planned **09:30** example; midnight was retained after save/reopen, and
date, time and zone were preserved during the subsequent date/title edits.
Disabling time retained the date, and disabling the date cleared all deadline
fields. No test-value deviation remains. No corrective work is required before
H-03 based on this report. The owner reports all 16 applicable H-02 checks
completed without issues.

## H-03 — Floating and fixed zones

**Precondition.** Use the existing independent timed task from H-02. Do not
create a replacement fixture or alter operating-system time/time zone. Run
these fixed-time checks first; proceed to floating checks only if all fixed
checks pass.

1. **Region, City, search and keyboard.** Open the deadline editor. Confirm
   separate Region and City controls. Select Region `Asia`; verify City options
   are restricted to Asia. Filter for `Kathmandu`, select `Asia/Kathmandu`,
   clear the filter and confirm the full identifier is still selected. Type
   and navigate with the keyboard in both selectors without a crash or an
   unintended deadline change. Repeat with Region `America`, City `Denver`.
2. **Date-specific offset and DST status.** Set a fixed deadline to
   `America/Denver`, **2027-03-14 03:30 AM**. Confirm the preview names the
   selected IANA zone, reports **UTC−06:00**, and says daylight saving time is
   in effect. Change to **2027-01-14 03:30 AM** and confirm **UTC−07:00** and
   daylight saving time is not in effect. The displayed status must follow the
   selected deadline date, not today's date.
3. **Fixed DST gap.** Set **2027-03-14 02:30 AM America/Denver**. Confirm an
   understandable gap explanation, Save is rejected, and no invalid deadline
   is saved.
4. **Fixed DST fold.** Set **2027-11-07 01:30 AM America/Denver**. Confirm
   both occurrences are shown: first **UTC−06:00** with DST in effect and
   second **UTC−07:00** with DST not in effect. Select the first occurrence,
   save, reopen and verify it remains selected. Then select the second, save,
   reopen and verify the second remains selected. Confirm the two instants
   differ by one hour.
5. **Fractional offset and 12-hour time.** Set **2026-12-20 12:00 PM
   Asia/Kathmandu**. Confirm **UTC+05:45**, successful save/reopen, and exact
   preservation of date, time and zone. Verify the default 12-hour format shows
   noon as `12:00 PM` and midnight as `12:00 AM`.
6. **Fixed-zone conversion.** Save **2026-12-20 11:30 PM America/Denver**.
   Reopen and change only the deadline zone to `America/New_York`. Confirm the
   displayed value converts to **2026-12-21 1:30 AM**, the selected zone is
   `America/New_York`, and the fixed instant is unchanged. Save/reopen to
   verify date rollover and zone persistence in the editor summary. The task
   list Deadline column shows the effective dataset-zone time and must not
   append the original deadline zone. Separately change only the
   dataset Calendar Preferences zone; in the editable **Dataset time zone**
   field, choose the exact `America/Denver` suggestion and save, reopen the
   dialog to confirm it persisted, then choose and save the exact
   `America/New_York` suggestion. Reopen once more and verify New York is
   still selected before judging the task list. Confirm the fixed instant and
   its selected `America/New_York` deadline zone remain unchanged while the
   task's dataset calendar display converts appropriately.
7. **Display preference and precision.** In View, enable `Use 24-hour time`;
   verify the deadline editor and task deadline display use `13:30` rather than
   `1:30 PM`, then switch back to the preferred 12-hour format. Set a new time
   with the minute controls and verify no seconds or milliseconds are exposed.
   For an automated/evidence-backed check, explicitly enter `12:00 PM`, save,
   and confirm the persisted deadline seconds and milliseconds are zero; keep
   the separate date-only task unset to distinguish no time from midnight.
   Do not rewrite existing higher-precision deadlines merely by opening or
   changing their zone.
8. **Floating checks, only after fixed checks pass.** Select Floating and set
   `2027-03-14 02:30` and `2027-11-07 01:30`. Confirm the explanation says the
   value is a wall-clock time in the dataset calendar zone. Save/reopen. Change
   the dataset zone to `Asia/Kathmandu`; confirm the floating date/time remains
   unchanged while its interpretation changes. Confirm the approved gap and
   fold behavior without changing the saved wall-clock value.

**Expected.** Fixed-zone selection preserves the established instant and
converts displayed local date/time. Explicit date/time edits resolve a new
instant. Dataset-zone changes preserve a fixed instant and its own selected
zone. Floating retains wall-clock values. All displayed/editable deadline
times are minute precision; new or explicitly time-edited values store zero
seconds and milliseconds.

**Observations.** ____________________

**Owner-reported result — 2026-12-17: FAIL.** The owner reports that the
implementation exposed one combined editable zone selector instead of separate
Region and City controls, had no filtering, and crashed when a key was pressed
while using the selector. Preserve the partial attempt; H-03 is not complete.
The checklist above is corrected to exercise the separate controls and filter.

**Owner corrective findings — 2026-12-17:** H-03 remains FAIL. The owner
specifically observed no date-dependent daylight-saving indication and that
changing the selected zone retained the same local time, changing the fixed
instant. The required conversion example is **2026-12-20 11:30 PM
America/Denver** to **2026-12-21 1:30 AM America/New_York**, preserving the
instant. The owner intentionally stopped before floating-time testing.

The other newly requested individual GUI outcomes (Denver DST gap/fold,
Kathmandu fractional offset, saved fold occurrence, 12/24 display behavior and
minute storage) had no separately recorded owner result and remain
**NOT RECORDED**. The earlier Region/City, filtering and keyboard crash defects
have focused offline regression coverage and their source fixes are present;
that does not mark their new GUI verification PASS. The consolidated
corrective checklist above is the continuation procedure. All H-04–H-11 remain
NOT RUN.

**Approved session attempt — 2026-12-17:** The owner approved one run of
`python3 scripts/phase14/stage-h/linux-acceptance.py --launch-gui --remember-credentials`.
It stopped before launch because listener inspection on port 34142 was
indeterminate (`ss` could not open the netlink socket: Operation not
permitted). The readiness adapter failed closed; this does not establish
whether MariaDB is running. No database or GUI operation occurred. The exact
output is preserved at
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/h03-preflight-20261217T231940Z/readiness-failure.txt`.
Do not repeat the command until the readiness permission issue and safe
recovery path have been reviewed and a new execution is approved.

**Later owner-reported result — 2026-12-18:** After the planning revision
transition was corrected, the owner saved `America/New_York`, reopened
Calendar Preferences and confirmed it persisted. The owner reports the task's
Deadline column showed the expected converted effective time, while the
original `America/Denver` suffix beside it was misleading. The before/after
snapshots at
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261218T053025Z-292198`
confirm DatasetPlanning advanced from Denver revision 1 to New York revision
2; the Task row was unchanged. The table now omits the original zone suffix
and keeps `(fixed)`; the selected IANA zone remains visible in the editor
summary. The owner has since confirmed the effective time was correct and the
original-zone suffix was gone. Record this focused no-suffix display check as
PASS. H-03 remains incomplete; do not infer
the unreported gap/fold, Kathmandu, display preference or floating GUI checks
as PASS.

**Display-only GUI check execution — 2026-12-18:** The approved session ran
and closed with runner exit 0 at
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261218T054014Z-299960`.
Its before/after row snapshots validate and are semantically identical
(137 statements; zero changed rows); DatasetPlanning remains New York at
revision 2. The owner confirms the effective time was correct and the suffix
was absent; this focused display check is PASS.

## H-04 — Multiple commitments

**Precondition.** Two active Contexts and an active, organizationally owned
Consumable Task with one ongoing Unallocated Allocation. A fresh GUI task can
create at most one reusable Unallocated row through normal actions; deterministic
selection among several candidates is covered by focused automated tests.

1. Create Contexts `H-04 Context A` and `H-04 Context B`. Record the Task's
   current organizational count. In the owned-task view, select the test Task
   and use Task → Add Allocation to request Context B while its existing row is
   Unallocated. Verify the existing row is reused and moved to Context B; no
   extra outstanding row remains in Context A.
2. Schedule that Allocation for **2026-12-20**. Add a second explicitly
   requested Allocation for the same Task in Context B on **2026-12-21**.
   Verify two distinct commitments are visible for the same Task.
3. Edit the Task title and verify both Allocation rows show the new title.
   Change one Allocation's priority and verify the other Allocation is
   unchanged.
4. Try to add the same Task/Context/date commitment again. Verify duplicate
   rejection and that both existing commitments remain intact.
5. Compare the organizational Task count before and after these operations.
   It must remain unchanged even though the Task has two Allocations.

**Expected.** The initial Unallocated identity is reused across Contexts; an
additional Allocated commitment is created only after the first is scheduled
and the user explicitly requests another. Duplicate rejection leaves state
intact. Task edits affect every representation of the Task, priority affects
only the selected Allocation, and the organizational count remains deduplicated
by Task identity. Deterministic matching-context, contextless and other-context
tie-break cases are covered by `AllocationCreateCommandTests` and
`CommandServiceTests`.

**Observations.** ____________________

**H-04 manual count check:** Record the selected task's organizational count
before creating commitments. Create the two named Contexts through the Contexts
menu. Use an active owned Consumable Task with one ongoing Unallocated row. If
none exists, create one from its organizational view and select Context A in
the New Task dialog. Use Task → Add Allocation to request Context B while the
row is still Unallocated; verify it reuses the existing row and updates its
Context rather than leaving a phantom Context A commitment. Schedule that row
for 2026-12-20. Then add a second explicitly requested allocation for the same
Task, Context B, date 2026-12-21. Verify two distinct commitment rows, edit the
Task title and confirm both rows update, then change one priority and confirm
the other is unchanged. Record the organizational task count again; it must
remain unchanged because both rows belong to one Task. Finally attempt the
same Task/Context/date commitment a second time; verify the duplicate is
rejected and both rows remain intact. The deterministic matching-context,
contextless and other-context tie-break cases are covered by focused
`AllocationCreateCommandTests` and `CommandServiceTests`; the GUI check covers
reuse behavior and the user-visible deduplicated count.

## H-05 — Scheduling and history

**Precondition.** An Unallocated row and a seeded Missed row.

1. Schedule an Unallocated row on **2026-12-16**, reschedule it to **2026-12-17**,
   then unallocate it. Confirm scheduling keeps its allocation ID and history
   retains the rescheduled source.
2. For a separate task, create same-context Allocated commitments dated
   **2026-12-16**, **2026-12-17** and **2026-12-18**. At the initial Dec 15
   clock all remain ongoing. Set the evaluation clock to **Dec 17 noon**
   (`1797534000000`) and wait for the timer: the Dec 16 source should become
   Missed because the Dec 17 commitment is reached. Advance to **Dec 18 noon**
   (`1797620400000`): the Dec 17 source should become Missed; the Dec 18 later
   commitment stays ongoing. Reschedule one Missed source to **2026-12-20**;
   verify the historical source stays Missed and links to its successor.

**Expected.** Initial scheduling keeps ID; explicit changes preserve Rescheduled history and prior dates; the Missed row stays historical.

**Observations.** ____________________

## H-06 — Done for Now

**Precondition.** Repeatable and two consumable variants, with and without same-context future commitments.

1. Set the evaluation clock to **Dec 18, 2026 noon** (`1797620400000`). Create
   a Repeatable with one allocation and a Consumable with one allocation and
   no later same-context commitment. Invoke Done for Now on each selected row.
2. Create a second Consumable with a selected allocation and another same-
   context Allocated commitment on **2026-12-20**. Invoke Done for Now on the
   selected row. Inspect active, historical and outstanding rows for all three
   cases; do not advance to Dec 20 during H-06.

**Expected.** Source becomes Satisfied, other commitments remain, successor follows type/context rule and inherits priority when new; no deadline edit or automatic reactivation.

**Observations.** ____________________

## H-07 — Completion and reopening

**Precondition.** Consumable with multiple ongoing allocations and a repeatable control.

1. Create a Repeatable and verify Complete is unavailable or rejected. Create
   a Consumable with two ongoing allocations in different contexts, then
   complete it from one selected allocation.
2. Inspect completed view, then reopen.

**Expected.** Repeatable stays active; consumable source Satisfied, others Cancelled, one completed representative; reopen creates Unallocated with source context/priority and retained deadline.

**Observations.** ____________________

## H-08 — Work history

**Precondition.** A task with linked work on a date different from its planned date.

1. Create a task with an allocation scheduled **2026-12-20**. Record work on
   **2026-12-18** and inspect the linked entry. Correct an eligible entry and
   verify the original work record remains in history.

**Expected.** Actual date/zone and planning date are distinct; independent work and correction remain available.

**Observations.** ____________________

## H-09 — Mixed undo and redo

**Precondition.** Action history starts empty and fixture clock can advance.

1. Set the evaluation clock to **Dec 19, 2026 noon** (`1797706800000`). On a
   dedicated task, set a deadline to **2026-12-20 09:30 America/Denver**;
   schedule an allocation for **2026-12-21**, reschedule it to **2026-12-22**,
   then invoke Done for Now on it. Note the Task and Allocation IDs and visible
   states after each operation.
2. Undo three times in reverse order and verify the task deadline and original
   allocation state/date return. Set the clock to **Dec 20 noon**
   (`1797793200000`) and redo three times in original order. Verify the same IDs
   and logical states return, and the Done for Now effective date remains Dec 19.

**Expected.** Each user action is one unit, with exact logical state restoration and absolute replay.

**Observations.** ____________________

## H-10 — Calendar Preferences

**Precondition.** Existing work, explicit schedule and date-only deadline.

1. Change the calendar zone to `America/Denver`, set week start to Monday, and
   choose Monday–Friday as working days. Save and reopen the consolidated dialog
   to verify persistence; compare a fixed deadline and a floating deadline.
2. Create an allocation for **2026-12-19** (Saturday), which is nonworking under
   that mask. Schedule it and verify the advisory does not block the action or
   rewrite prior allocation dates.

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
H-02 = [PASS / FAIL / NOT RUN / BLOCKED] (owner-reported; timed values 00:00 and 09:30)
H-03 = [FAIL / PASS / NOT RUN / BLOCKED] (owner-reported FAIL; correction pending)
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

## Latest H-01 fixture attempt and Task dialog correction — 2026-12-17

The owner authorized the missing synthetic organizational entries and a new
GUI session. During that session the owner created the Pillar, Subpillar,
Project and Objective, and saved an Objective-owned task and an independent
task. The attempted Project-owned task was not saved; the owner reported that
the form remained blank and supplied a screenshot showing a stray `2000-01-01`
date editor at the upper-left, overlapping the Title label. The exact session
directory is
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261217T032227Z-19447`.
The row-only snapshot comparison confirms additions of 2 Pillar, 1 Project, 1
Objective, 2 Task, 2 Allocation, 6 CommandRecord and 6 LocalChange rows; no
Project-owned task or its receipt was added. All pre-existing rows are present
in the after snapshot. Preserve these synthetic records and both snapshots;
do not replay, remove or restore them.

The screenshot exposed a schema-4 Task dialog defect: the legacy schema-3 due
date editor was constructed with the dialog as parent but never inserted in
the schema-4 form layout, so Qt displayed it at the origin over the Title
label. The editor and checkbox are now constructed only in the schema-3 branch.
A focused Qt regression asserts one correctly laid out date editor and
successful Project ownership/initial Allocation creation. Validation passed:
`cmake --build build --parallel 2 --target PersistentDesktopTests` and
`QT_QPA_PLATFORM=offscreen ./build/PersistentDesktopTests schema4ProjectTaskDialogDoesNotShowOrphanedDateEditor`
(targeted test PASS), plus `git diff --check`.

The session ended before H-01 could be completed. H-01 remains BLOCKED pending
one fresh GUI session on the same fixture to create the Project-owned task and
continue the acceptance checklist. That launch requires separate approval;
all saved H-01 entries and their history remain preserved.

## 2026-12-18 — 24-hour preference write failure and grant correction

The owner reports that choosing **View → Use 24-hour time** produced “Atomic
preference write lost its expected revision.” The captured GUI-session evidence
is `build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261218T054539Z-304112`.
Its pre-session and after-session row snapshot checksums validate. The after
snapshot contains no `UserPreference` row, so the display-format preference was
not persisted. The same session's row delta includes user-directed Task,
CommandRecord, LocalChange and DatasetPlanning changes from the H-03 checks;
those records are preserved and must not be replayed or reverted.

The verified grants in that session show only SELECT on `UserPreference`.
The preference repository reads the existing value, then uses INSERT when no
preference exists and UPDATE for a later revision. Its old combined check
reported every SQL execution failure as an expected-revision loss, masking a
missing runtime privilege. The application error is corrected to distinguish
SQL execution failure from a successful write that affects no row. Offline
focused checks passed before the approved grant operation.

**Owner authorization — 2026-12-18:** The owner approved adding only INSERT
and UPDATE on `taskcompass_phase14_test.UserPreference` to the existing
`taskcompass_phase14_app@127.0.0.1` account on isolated port 34142. No other
account or privilege change is authorized. The runner's dedicated
`--add-time-display-preference-write-grants` operation verifies the fixture and
existing grants, requires the existing protected app/reader credentials,
journals before the one GRANT, verifies exact final grants and authentication,
and compares row-only snapshots to prove application data did not change. An
uncertain journal blocks replay. One sandbox attempt stopped before database
access because netlink inspection was denied. A subsequent host-level attempt
hit an evidence serializer `KeyError` before the journal's `STARTED` event and
before the GRANT; that pre-write failure is preserved. The corrected guarded
operation then passed using
`--add-time-display-preference-write-grants`. Evidence is
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/time-display-preference-grants-20261218T061451Z-326574`.
The exact resulting grant set includes SELECT, INSERT and UPDATE on
`UserPreference`, and the runtime account authenticated successfully after the
change. Before/after row-only snapshots have the same SHA-256
`2e87ef5607639c36cdb0ccf0dd40b8747534338fc9bf3d68d46e69a877f768bf` (119902
bytes each), proving the grant operation changed no application rows. No
preference write was replayed. H-03's 24-hour preference checks remain NOT RUN;
the owner must resume GUI acceptance and explicitly retry the preference
toggle there.

## Owner-reported H-03 corrective GUI retest — 2026-12-18

The owner reports H-03 complete: **68/68 PASS, 0 FAIL, 0 BLOCKED, 0 NOT RUN**.
The report covers Region/City dependent selection, filtering and keyboard
stability; date-specific offsets/DST; fixed DST gap rejection and both fold
occurrences; Kathmandu's fractional offset and recent-zone restoration; fixed
instant preservation across deadline-zone conversion; independent dataset
calendar-zone conversion; shared 12/24-hour display preference; minute
precision, midnight/noon; floating wall-clock preservation across calendar
zone changes; and floating gap/fold behavior. H-01 and H-02 remain accepted
PASS. H-04–H-11 remain NOT RUN. This is owner-reported interactive evidence;
the runner also exited 0 and finalized the after-snapshot in
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261218T061823Z-329428`.
Both snapshot hashes validate. The row comparison reports 103 before and 120
after: 8 CommandRecord and 8 LocalChange inserts, one UserPreference insert,
one DatasetPlanning replacement and one Task replacement; no Task was added
or removed. The stored `timeDisplayFormat.v1` is `12-hour` at revision 8,
consistent with the owner reporting restoration of the preferred 12-hour
display. Before SHA-256 is
`2e87ef5607639c36cdb0ccf0dd40b8747534338fc9bf3d68d46e69a877f768bf`; after
SHA-256 is `1e3de7f1ff6ed6e45a4d673ae26f80c6df62982f8c91ac9e5310d270ba747476`.
No H-04 operations are included in these H-03 results.

Owner-reported item results (all PASS):

1. **Region, City and search:** Separate selectors; America restricts its City
   choices; Denver filtering; filtering does not change the selected zone;
   clearing restores the City list; keyboard navigation and filter typing do
   not crash; saving/reopening America/Denver retains Region and City.
2. **Date-dependent DST:** Complete IANA identifier shown; Dec 20, 2026 noon
   is UTC−07:00 with DST explicitly off; Jul 15, 2027 noon is UTC−06:00 with
   DST explicitly on; offset/DST preview updates when the deadline date changes.
3. **Fixed DST gap/fold:** Denver Mar 14, 2027 2:30 AM explains the gap and
   cannot be saved. Denver Nov 7, 2027 1:30 AM offers both occurrences: first
   UTC−06:00/DST on, second UTC−07:00/DST off. Each occurrence remains selected
   after save and reopen.
4. **Fractional offsets/recent zones:** Asia/Kathmandu can be found and shows
   UTC+05:45 with DST off; Dec 20, 2026 noon saves/reopens with date, time and
   zone retained; recent zones appear; selecting America/Denver from recents
   updates Region and City.
5. **Fixed instant, deadline-zone conversion:** Denver Dec 20, 2026 11:30 PM
   changes to New York Dec 21 1:30 AM with the same instant, survives
   save/reopen, and converts back to the original Denver value on selection.
6. **Fixed instant, dataset calendar zone:** Denver calendar shows Dec 20
   11:30 PM; New York calendar shows Dec 21 1:30 AM; the editor retains the
   deadline's Denver zone and Dec 20 11:30 PM value; restoring the Denver
   calendar zone restores the effective display.
7. **Time format/precision:** Default 12-hour AM/PM (unless already preferred);
   no seconds/milliseconds exposed; 1:30 PM saves/reopens; enabling the shared
   24-hour preference shows 13:30 in editor and task display; disabling returns
   to 1:30 PM; midnight shows 12:00 AM, noon 12:00 PM; format changes do not
   modify the deadline.
8. **Floating wall-clock preservation:** Floating mode is selectable and
   explained; fixed-zone controls are unavailable; Dec 20, 2026 11:30 PM saves
   and reopens; changing the dataset zone Denver→New York leaves the floating
   value unchanged; restoring Denver also leaves it unchanged.
9. **Floating DST transitions:** Denver floating Mar 14, 2027 2:30 AM saves
   and reopens through the gap; floating Nov 7, 2027 1:30 AM requires no fixed
   fold choice and saves/reopens with the same wall-clock value.

**H-04 preparation:** The checklist now gives a GUI-reproducible sequence for
reusing an existing Unallocated Allocation across Contexts, adding a second
explicit dated commitment after scheduling the first, testing duplicate
rejection, confirming Task edits propagate, confirming Allocation priority
is isolated, and comparing organizational Task counts before/after. The
deterministic matching-context/contextless/other-context selection order is
already covered by focused `AllocationCreateCommandTests` and
`CommandServiceTests`; it is not represented as GUI-tested. No implementation
or automated validation was rerun for this documentation-only checklist
update. H-04 is prepared but not started.

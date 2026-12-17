<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Milestone 1.4 automated verification matrix

Each row is a mandatory behavior. IDs are permanent. A requirement may have
multiple verification rows and one parameterized test may cover several IDs.
Stage A baseline tests establish pre-change regression evidence only. New
coverage starts **NOT RUN**; see the milestone for results. Existing anchors below denote suites to
retain or extend, with isolated probes explicitly gated. Record real
file/case names and results against the IDs as implementation lands.
Requirement definitions are in the [specification](Specification.md) and
[migration contract](Migration.md). The [manual checklists](Acceptance.md)
complement the matrix.

Use injected clocks and synthetic workspaces. Exercise real constraints and
QMYSQL through explicitly authorized isolated fixtures on both native targets
where required. Never point ordinary CTest at a database. Inject transaction
failures with attributable evidence and compare the complete affected logical
state after rejection or rollback. Parameterize nullable combinations, date
edges, zones, context/priority bands and reversal directions. Avoid changing
host clock, zone or personal settings. Keep failed artifacts immutable.

Use targeted checks at Steps B/C/D, focused Stage E implementation checks,
then consolidated automated native Linux and Windows validation at Stage E;
continue with F/G/H and I, desktop regression at J, full applicable native
regression at K, and migration/smoke verification at L. Stage A uses the
existing full offline inventory. Expand scope when shared code or an unexpected
failure warrants it and document why. Include native Windows checkpoints
Stages C, E, J, K and L. Stage H remains the next manual GUI acceptance
checkpoint; no interactive functional testing is planned for Stage E.

Use PASS, FAIL, NOT RUN, BLOCKED, NOT APPLICABLE or DEFERRED. Record failure
evidence, cause (implementation, expectation or environment), scoped correction
and focused plus neighboring retests. Change superseded expectations only
with a requirement reference or demonstrated test defect. Never count skips as
passes. Integrity, deadline, allocation, transaction, recovery, isolation and
required-platform failures block acceptance. A deferral requires explicit
approval, impact and follow-up, including minor cosmetic deferrals.

## Stage E validation execution package

**Acceptance record (2026-12-11):** Stage E Steps 1–7 are COMPLETE / ACCEPTED.
Linux Stage E validation passed. Windows validation passed 7/7; Windows Step
7 is accepted by the preserved offline reconciliation checkpoint
`stage-e/evidence/07-reconciliation-20261211T180026Z-11632/`. The original
native attempt `stage-e/evidence/07-20261211T172005Z-6652/` remains a historical
FAIL and is preserved. Its four WorkEntry additions are accepted as
append-only completion, closure, and Done for Now undo/redo correction
receipts. See the formal acceptance record in
[Milestone 1.4](../milestones/Phase1.4.md#stage-e-formal-acceptance-and-closure--2026-12-11).

This is an owner acceptance and evidence reconciliation, not a new test run.
The reconciliation is valid only for the specific preserved attempt, when raw
backup hashes match, all lifecycle progress markers and semantic row links and
states are present, pre-existing rows are unchanged, exact total deltas match,
and the sole native diagnostic is the known stale WorkEntry count assertion.
It does not authorize replay, cleanup, restore, or database access.

Stage E validation has seven numbered Windows scripts under
`scripts/phase14/stage-e/`; Steps 1–6 are offline build/focused-test and
validation-infrastructure checks. Step 7 is the single native schema 4
lifecycle probe. Run Steps 1–6 in order and require their hash-verified PASS
checkpoints before Step 7. On native Linux, use
`scripts/phase14/linux-stage-e-native-fixture.py` for the corresponding probe.
Both native probes require separate owner approval and the explicit
`--execute-native` option.

The Linux probe reuses the existing isolated port 34152 fixture and the
`taskcompass_phase14_migrate` and `taskcompass_phase14_read` accounts. Windows
reuses the accepted Stage C isolated port 34142 fixture and the same scoped
accounts, after verifying every Stage C checkpoint. Each probe validates the
saved fixture identity and exact grants, uses shared automatic readiness, takes
full schema and row-only backups with checksums, injects and verifies complete
transaction rollback, and makes one additive lifecycle run. Expected additions
are Task=2, Allocation=6, WorkEntry=4, CommandRecord=16 and LocalChange=16;
every pre-existing row must remain byte-identical. WorkEntry includes one
completion receipt, one closure receipt, and the two correction receipts
created by Done for Now undo/redo. The new synthetic rows are preserved. No
cleanup, restore, migration, account/grant change or development database
access is part of this procedure. The Windows row comparator canonicalizes
table identifier casing from native dumps.

Linux uses the OS Secret Service when an authorized value exists and otherwise
prompts without echo. `--remember-credentials` is an optional explicit choice
to store a newly entered owner-selected value. Windows reuses the existing
DPAPI-protected Stage C credentials. Credentials are never generated, reset,
printed, passed as command arguments or saved to evidence.

For either platform, a failure before the durable possible-write checkpoint is
preflight-only and may be retried after preserving its evidence. Once a
RUNNING/FAIL checkpoint says a write may have started, do not rerun the probe.
Use only the `--inspect-native` read-only continuation against the recorded
pre-write backup; it cannot mark the attempt PASS or clean up data. Missing or
changed backups, fixture identity/grant/credential mismatches, unexpected
process/listener state, probe failure, changed prior rows or row-count mismatch
stop validation and preserve the fixture/evidence for review. See the milestone
record for current approval status and exact operator commands.

## Stage A register reconciliation before Stage B

Reviewed every specification and migration section against T01–T13 and the
manual checklists. The initial register referenced all requirement IDs, but
some consolidated rows were too broad to make the expected behavior explicit.
Added coverage at the end of each affected group; existing IDs retain their
original meanings. The additions clarify review expectations without changing
the approved behavior. Scope exclusions and protected-operation approvals
remain release and review gates in the specification and milestone.

## T01 — Calendar

Stage coverage: B; H/J refresh. Existing regression anchors: DailyWorkTests, PersistentDesktopTests.

| Coverage ID | Requirement | Behavior or scenario |
| --- | --- | --- |
| T01.01 | R01.1 | Today/yesterday/tomorrow |
| T01.02 | R01.1 | Calendar-zone changes |
| T01.03 | R01.1 | DST transitions |
| T01.04 | R01.1 | Fractional offsets |
| T01.05 | R01.1 | Skipped civil dates |
| T01.06 | R01.1 | Midnight and resume |
| T01.07 | R01.2 | All seven week starts |
| T01.08 | R01.2 | Working-day configuration and weekend independence |
| T01.09 | R01.2 | Month/year boundaries |
| T01.10 | R01.2 | Leap years |
| T01.11 | R01.2 | Inclusive UI and half-open intervals |
| T01.12 | R01.3 | Nonworking actions remain allowed |
| T01.13 | R01.3 | Zone changes preserve historical and explicit dates |
| T01.14 | R01.1 | Relative filters, scheduling, workload and work capture share injected dataset evaluation |
| T01.15 | R01.2 | Sunday and Monday–Friday defaults, Monday at bit zero, reject bits outside the mask |
| T01.16 | R01.1 | First valid day boundary across midnight gap, midnight fold or skipped day |

## T02 — Deadlines

Stage coverage: Stage B core; Stage E atomic deadline/allocation coordination (T02.16–T02.20); Stage H editor presentation and Stage I filtering. Existing regression anchors: DailyWorkTests, ContextStageTests, WorkspaceCodecTests.

| Coverage ID | Requirement | Behavior or scenario |
| --- | --- | --- |
| T02.01 | R02.1 | All four states |
| T02.02 | R02.1 | Midnight |
| T02.03 | R02.1 | Fixed conversion across midnight |
| T02.04 | R02.1 | Floating wall-clock preservation |
| T02.05 | R02.1 | Fixed instant preservation |
| T02.06 | R02.1 | Invalid field combinations |
| T02.07 | R02.1 | Original zone preservation |
| T02.08 | R02.2 | Date-only expiration |
| T02.09 | R02.2 | Timed expiration |
| T02.10 | R02.2 | DST gaps |
| T02.11 | R02.2 | DST folds |
| T02.12 | R02.2 | Invalid zone identifiers |
| T02.13 | R02.2 | Completed exclusion |
| T02.14 | R02.2 | Chronological actual-deadline sorting |
| T02.15 | R02.2 | Native Linux/Windows Qt zone data |
| T02.16 | R02.3 | Atomic edit and undo/redo |
| T02.17 | R02.3 | Deadline clearing |
| T02.18 | R02.3 | Time clearing |
| T02.19 | R02.3 | Unrelated edit preservation |
| T02.20 | R02.3 | Fixed default for a new timed deadline; explicit date/time edits resolve in the selected zone |
| T02.21 | R02.3 | Separate dependent Region/City selectors, city search/filtering, full IANA identity restoration, recent-zone restoration, keyboard input, date-specific offset/DST state, floating explanation and original-zone tooltip |
| T02.22 | R02.2 | Date-only actual-sort expiration and safe range edges |
| T02.23 | R02.1 | Fixed UTC authoritative even when conversion changes the displayed date |
| T02.24 | R02.2 | Explicit occurrence required for fixed folds and fixed gaps rejected |
| T02.25 | R02.2 | Floating fold chooses earliest and gap advances instant without altering displayed wall time |
| T02.26 | R02.3 | Changing an established fixed deadline zone preserves the exact instant and converts local date/time across midnight; selecting a zone for a new deadline retains its entered wall time |
| T02.27 | R02.3 | Date-specific DST status and offset refresh, Denver 2027 gap/fold, occurrence restoration, Kathmandu UTC+05:45 and dataset-zone changes preserving fixed instant/original zone |
| T02.28 | R02.3 | 12/24-hour shared preference and AM/PM display, minute-only editor/display, explicit truncation, midnight versus unset, legacy sub-minute comparisons without rewriting stored values, unrelated timestamp precision, and preserving legacy sub-minute values when only the date changes |
| T02.29 | R07.1 | Time display preference resolves and revision-saves in the per-user application scope without schema changes |

## T03 — Allocation integrity

Stage coverage: C/D; E integration. Existing regression anchors: TaskCoreTests, ContextStageTests, SchemaConstraintsTests.

| Coverage ID | Requirement | Behavior or scenario |
| --- | --- | --- |
| T03.01 | R03.1 | Allocation ownership of context/priority/order |
| T03.02 | R03.1 | Shared task properties and separate IDs |
| T03.03 | R03.2 | Atomic initial creation |
| T03.04 | R03.2 | Active invariant |
| T03.05 | R03.2 | Completed invariant |
| T03.06 | R03.2 | Multiple dates and contexts |
| T03.07 | R03.2 | NULL context |
| T03.08 | R03.2 | Duplicate scheduled rejection |
| T03.09 | R03.2 | Duplicate unallocated rejection |
| T03.10 | R03.2 | History and tombstone uniqueness exclusion |
| T03.11 | R03.2 | Dataset/task relationship constraints |
| T03.12 | R03.2 | Final proposed state validation |
| T03.13 | R03.3 | Implicit eligibility |
| T03.14 | R03.3 | Historical exclusion from ongoing counts |
| T03.15 | R03.3 | Unallocated deadline override |
| T03.16 | R03.3 | Implicit invalidation and no reactivation |
| T03.17 | R03.4 | Effective Time only on matching date |
| T03.18 | R03.1 | Separate creation, revision, tombstone and replacement identities |
| T03.19 | R03.2 | Positive numeric priority with 1 highest and 5 default |
| T03.20 | R03.3 | Explicit schedule precedence and invalid undated Allocated state |
| T03.21 | R03.3 | Derived relative conditions and no explicit date for implicit scheduling |
| T03.22 | R03.3 | Resolved Effective Date fixed and may be absent |
| T03.23 | R03.4 | No independent Scheduled Time authority |

## T04 — Allocation lifecycle

Stage coverage: Stage E, Steps 1, 2 and 5. Existing regression anchors: ContextStageTests, DailyWorkTests, CommandServiceTests.

| Coverage ID | Requirement | Behavior or scenario |
| --- | --- | --- |
| T04.01 | R04.1 | Initial explicit scheduling |
| T04.02 | R04.1 | Identity preservation |
| T04.03 | R04.1 | Explicit schedule independence from deadline |
| T04.04 | R04.1 | Context priority and order preserve history |
| T04.05 | R04.2 | Explicit reschedule |
| T04.06 | R04.2 | Schedule removal |
| T04.07 | R04.2 | Missed reschedule |
| T04.08 | R04.2 | Reuse any same-task Unallocated row regardless of prior Context; prefer matching Context, contextless, then other rows by allocation ID. Preserve other commitments; reject duplicates atomically. |
| T04.09 | R04.2 | Duplicate replacement rejection |
| T04.10 | R04.3 | Final commitment removal |
| T04.11 | R04.3 | Scheduled cancellation |
| T04.12 | R04.3 | Redundant unallocated tombstone |
| T04.13 | R04.3 | Archive/deletion semantics |
| T04.14 | R04.4 | Earlier unfinished |
| T04.15 | R04.4 | Later reached date |
| T04.16 | R04.4 | Cross-context Missed |
| T04.17 | R04.4 | Same-day preservation |
| T04.18 | R04.4 | Startup/offline catch-up |
| T04.19 | R04.4 | Idempotence |
| T04.20 | R04.4 | Clock changes |
| T04.21 | R04.4 | Zone changes |
| T04.22 | R04.4 | Historical date preservation |
| T04.23 | R04.4 | Audit only for automatic Missed |
| T04.24 | R04.4 | Nonmutating view |
| T04.25 | R04.1 | New defaults for dated, undated, explicitly scheduled and override cases |
| T04.26 | R04.1 | Adding a deadline does not allocate and implicit unallocation can update in place |
| T04.27 | R04.4 | Rollover, resume and before-command reconciliation |
| T04.28 | R04.4 | No automatic work, successor or deadline changes and no reversal after later removal |

## T05 — Work and completion

Stage coverage: Stage E, Steps 3–4; Stage H integration. Existing regression anchors: DailyWorkTests, ContextStageTests, PersistentDesktopTests.

| Coverage ID | Requirement | Behavior or scenario |
| --- | --- | --- |
| T05.01 | R05.1 | Selected allocation resolution and preservation of other allocations |
| T05.02 | R05.2 | Repeatable active |
| T05.03 | R05.2 | Repeatable successors |
| T05.04 | R05.2 | Consumable with/without future same-context date |
| T05.05 | R05.2 | Existing Unallocated reuse |
| T05.06 | R05.2 | Remaining scheduled commitments |
| T05.07 | R05.2 | No implicit successor reactivation |
| T05.08 | R05.2 | Deadline preservation |
| T05.09 | R05.2 | Successor priority |
| T05.10 | R05.3 | WorkEntry allocation linkage |
| T05.11 | R05.3 | Actual work date/zone |
| T05.12 | R05.3 | Independent recording |
| T05.13 | R05.3 | History and corrections |
| T05.14 | R05.3 | Planned versus actual dates |
| T05.15 | R05.4 | Completion and cancellation |
| T05.16 | R05.4 | Repeatable completion restriction |
| T05.17 | R05.4 | Reopen and inherited defaults |
| T05.18 | R05.4 | Deterministic completed representative |
| T05.19 | R05.1 | Replace old primary actions and preserve Record Work entry points |
| T05.20 | R05.2 | No task-wide suppression, recurrence generation or midnight reactivation |
| T05.21 | R05.2 | Future strictly after today, same-context only |
| T05.22 | R05.4 | Record completion work and timestamp, preserve prior history, reopen as a distinct command without old dates |
| T05.23 | R05.3 | Legacy nullable allocation linkage |

## T06 — Transactions and undo/redo

Stage coverage: Stage E, Steps 6–7; Stage C/K compatibility. Existing regression anchors: CommandServiceTests, ContextStageTests, DailyWorkTests, StorageSafetyTests, WorkspaceCodecTests; Schema3NativeProbe (isolated).

| Coverage ID | Requirement | Behavior or scenario |
| --- | --- | --- |
| T06.01 | R06.1 | Undo/redo for each lifecycle action |
| T06.02 | R06.1 | Deadline-induced allocation changes |
| T06.03 | R06.1 | Command-induced Missed |
| T06.04 | R06.1 | Mixed multi-entity history |
| T06.05 | R06.2 | Absolute redo |
| T06.06 | R06.2 | Revision conflicts |
| T06.07 | R06.2 | Automatic reconciliation conflicts |
| T06.08 | R06.2 | Failure before mutation |
| T06.09 | R06.2 | Failure during SQL |
| T06.10 | R06.2 | Failure before commit |
| T06.11 | R06.2 | No partial writes |
| T06.12 | R06.2 | No failed-operation undo entry |
| T06.13 | R06.2 | Uncertain commit |
| T06.14 | R06.2 | Mutation lease |
| T06.15 | R06.3 | Legacy command history |
| T06.16 | R06.3 | Migration undo boundary |
| T06.17 | R06.3 | Independent modification metadata |
| T06.18 | R06.1 | Receipt lineage, before/after state and affected/dependency identities in one atomic command |
| T06.19 | R06.2 | GUI acknowledges only confirmed commit and a failed conflict leaves history position intact |
| T06.20 | R06.3 | Last modified shows task metadata, session-scoped undo and readable old records |

## T07 — Preferences

Stage coverage: F; C/J/K integration. Existing regression anchors: PersistentDesktopTests, WorkspaceCodecTests, Phase12Schema2BackupTests, Phase12Schema2RestoreTests.

| Coverage ID | Requirement | Behavior or scenario |
| --- | --- | --- |
| T07.01 | R07.1 | Persistent default user |
| T07.02 | R07.1 | Stable cross-device identity |
| T07.03 | R07.1 | Separate users |
| T07.04 | R07.1 | All scopes |
| T07.05 | R07.1 | Inheritance and override removal |
| T07.06 | R07.2 | Calendar persistence |
| T07.07 | R07.2 | Capacity persistence |
| T07.08 | R07.3 | Invalid and unknown values |
| T07.09 | R07.3 | Revision conflicts |
| T07.10 | R07.3 | Atomic compound update |
| T07.11 | R07.3 | Exclusion from task undo |
| T07.12 | R07.3 | Unavailable dataset references |
| T07.13 | R07.4 | Authoritative import |
| T07.14 | R07.4 | Prevent silent second-device overwrite |
| T07.15 | R07.4 | Preserve local settings |
| T07.16 | R07.4 | Backup and restore |
| T07.17 | R07.1 | Dataset planning separated from personal preferences and application overrides do not leak |
| T07.18 | R07.2 | Invalid, NULL and positive capacities for dataset and context |
| T07.19 | R07.3 | Versioned stable keys, preserved unknown compatible values and device-local geometry |
| T07.20 | R07.4 | Conflicting source/import values handled explicitly with evidence |

### Stage F focused implementation coverage — 2026-12-11

Stage F implementation is authorized and in progress; accepted Milestone 1.4
progress remains 52%. The new `UserPreferencesTests` target covers stable
default identity, separate users, user/application/dataset scope precedence,
fallback after removing an override, valid/invalid JSON and planning values,
revision conflicts, atomic fake-batch failure, explicit import conflict
choices, remapping to the selected target user without mutating the source,
and Context capacity commit/undo/redo independently of task undo. Schema 4
Context snapshot codec coverage checks capacity round-trip and invalid capacity
rejection. Focused application, codec and schema 3 compatibility targets build
on Linux. The schema 4 MariaDB adapter compiles but has not been exercised
against a database.

| T07 coverage | Offline implementation evidence | Native database evidence |
| --- | --- | --- |
| T07.01, .04–.05, .17 | Focused preference service/domain tests cover stable identity, scopes and fallback, removal tombstones, multiple users, JSON values and separation from planning; local QSettings remain separate. | Preserved native attempt and separate offline reconciliation verify the stable default user, exact user/dataset/application preference rows and application > dataset > user resolution on a fresh read connection. Override removal and multi-user isolation remain offline-only. |
| T07.02–.03, .08, .11, .13, .15, .19–.20 | Focused tests cover stable identity contract, user isolation, invalid/unknown JSON values, task-undo independence, import remapping/conflict choices and separation of local settings. | Not fully exercised by the native probe; cross-device identity behavior, invalid-value DB denial, import workflow and device-local geometry are not covered there. |
| T07.06–.07, .09, .18 | Planning validation, Context capacity codec and command undo/redo are tested offline. | Preserved attempt verified durable planning update and stale-revision refusal through a fresh read connection. The separate offline reconciliation verifies the Context capacity/revision/timestamp from the read-account after snapshot and the complete linked v4 receipt payload. Negative-capacity SQL denial and a simultaneous two-client race are not covered. |
| T07.10 | Preference batch transaction failure is covered by offline injected failure. | Preserved attempt completed the duplicate active-scope rollback assertion and added exactly three preference rows; the separate reconciliation recomputed the exact semantic delta with no rollback-row residue or unrelated changes. |
| T07.12 | Dataset identity validation and schema FK are implemented. | Missing-dataset FK denial is outside the proposed probe and remains unverified against native MariaDB. |
| T07.14 | Explicit import conflict handling is covered offline. | Native preference import/second-device conflict is outside the proposed probe; native stale planning CAS is a separate check and does not prove preference sync conflict handling. |
| T07.16 | No preference/planning restore or destructive test was performed. | The preserved native attempt contains hash-verified full-schema and row-only pre-write backups; it did not restore them. Backup/restore verification remains deferred to separately approved isolated work. |

The first approved native attempt and its exact failure are recorded in the
Stage F Step 6 execution entry in the milestone record. Its native process
remains FAIL because it exited before the final C++ checks. A separate offline
reconciliation PASS now verifies the sealed snapshots, exact row delta,
Context/Planning fields, receipt linkage and payload semantics, and preserves
the original FAIL. It does not claim the skipped C++ statements executed.
Windows native validation remains deferred to the approved later
cross-platform checkpoint, and no GUI testing is planned for Stage F.

### Stage F acceptance and deferred T07 coverage assignment

On 2026-12-14 the owner accepted Stage F Steps 1–6 with documented validation
deferrals. Accepted Milestone 1.4 progress is 60%. The original native FAIL
and separate reconciliation PASS remain immutable. This table records the
remaining coverage precisely; every item below remains OPEN/DEFERRED until its
assigned later evidence is actually produced. Acceptance does not waive R07.

| Verification ID | Current coverage | Remaining gap | Assigned checkpoint |
| --- | --- | --- | --- |
| T07.02 / R07.1 | Stable identity contract and persistent default identity covered offline/native; same database cross-client behavior not demonstrated. | Verify shared identity and preference visibility from a second client/device. A bidirectional synchronization service is not in Milestone 1.4. | Stage K for shared-database cross-client behavior; actual sync service remains Milestone 5. |
| T07.03 / R07.1 | Multiple-user isolation covered by focused offline tests. | Native persistence/read isolation for distinct user identities has not been exercised; no authentication or user-management feature is implied. | Stage K native Linux and Windows matrix, using isolated records and authorized accounts only. |
| T07.05 / R07.1 | Scope inheritance and tombstone/override removal covered in focused service tests. | Stage H integrates shared DatasetPlanning controls, but does not yet expose all user/application preference overrides or their fallback UI; no interactive verification. | Remaining preference override UI and fallback behavior: later approved desktop scope; persistent cross-client behavior: Stage K. |
| T07.06 / R07.2 | Native planning snapshot shows the updated weekday and preserved zone/mask; repository/domain behavior has focused coverage. | Cold-restart and second-client persistence of the complete calendar settings tuple is not demonstrated. | Stage K native Linux and Windows. |
| T07.08 / R07.3 | Invalid/unknown values and fallback are covered in focused service/codec tests. | Native MariaDB denial for invalid values and durable handling of compatible unknown values are not established. | Stage K native Linux and Windows constraint/persistence probes. |
| T07.09 / R07.3 | Sequential stale planning revision was rejected and unchanged state was verified in the reconciled native evidence. | Simultaneous competing-client preference/planning revision conflict is untested. | Stage K native concurrent-client validation. |
| T07.11 / R07.3 | Preference independence from task undo has focused offline coverage. | Desktop command history integration has not been verified. | Stage H application/undo integration; retain a focused automated check. |
| T07.12 / R07.3 | Dataset identity checks and SQL foreign key are implemented. | Native rejection of a missing/unavailable dataset reference is unverified. | Stage K native Linux and Windows. |
| T07.13 / R07.4 | Explicit authoritative import, remapping and source preservation have focused offline coverage. | Actual import from a second device/source into the native persistent store is untested. | Stage K isolated native import procedure on Linux and Windows. |
| T07.14 / R07.4 | Explicit conflict choices are covered offline. | Native second-device conflict and proof against silent overwrite are untested. | Stage K isolated native cross-client import/conflict scenario. |
| T07.15 / R07.4 | QSettings/local state remains separate in code and focused tests. | Desktop integration and cross-platform preservation of machine-local values are not verified. | Stage J desktop regression on Linux and Windows; reconfirm with Stage K integrated cross-platform suite. |
| T07.16 / R07.4 | Full and row-only pre-write backups are hash-verified and preserved. | No restore or integrity comparison of preference/planning data was performed. | Stage K isolated backup/restore and post-restore integrity verification on both platforms; separate live approval required. |
| T07.17 / R07.1 | Native evidence verifies separate planning/preference rows and all three preference scopes. Stage H implements the consolidated dataset Calendar Preferences dialog and focused controller persistence coverage. | User/application preference override behavior and interactive persistence are not verified; local presentation separation remains unverified. | Remaining preference UI: later approved desktop scope; Stage J/K local-setting and cross-platform checks. |
| T07.18 / R07.2 | Native evidence verifies NULL-to-positive Context and dataset capacity values. | Native rejection of zero/negative capacities across both capacity owners is unverified. | Stage K native Linux and Windows constraint probes. |
| T07.19 / R07.3 | Versioned keys and preservation of compatible unknown values have offline tests. | Actual desktop geometry persistence and native cross-platform local/shared boundary are unverified. | Stage J desktop regression on Linux/Windows, then Stage K cross-platform confirmation. |
| T07.20 / R07.4 | Conflict-resolution choices and evidence structure are covered offline. | Actual imported conflict, selected resolution and durable evidence on a second client are untested. | Stage K isolated native import/conflict procedure on Linux and Windows. |

**Explicitly closed verification IDs:** T07.01, T07.04, T07.07 and T07.10
are accepted by focused/native evidence as detailed above. T07.09's sequential
stale-revision case is also verified; its concurrent-conflict case remains
open. T07.06 and T07.18 have the partial coverage stated in the table. Stage H
is the next manual GUI checkpoint, while native Windows checks retain the
previously approved schedule at J/K/L. Stage K validation must not be reported
as a new synchronization service test; true cross-device sync remains
deferred to Milestone 5.

## T08 — Workload

Stage coverage: G; J summary. Existing regression anchors: New calculation fixture; DailyWorkTests for history regression.

| Coverage ID | Requirement | Behavior or scenario |
| --- | --- | --- |
| T08.01 | R08.1 | Committed and remaining |
| T08.02 | R08.1 | Distinct tasks |
| T08.03 | R08.1 | Multiple allocations |
| T08.04 | R08.1 | Overall and context capacity |
| T08.05 | R08.1 | Disabled capacity |
| T08.06 | R08.1 | Explicit versus implicit |
| T08.07 | R08.1 | Unallocated exclusion |
| T08.08 | R08.1 | Earlier unfinished exclusion |
| T08.09 | R08.1 | Nonworking advisory |
| T08.10 | R08.1 | Deduplicated overdue |
| T08.11 | R08.2 | Satisfied and Missed history |
| T08.12 | R08.2 | Cancelled and Rescheduled exclusion |
| T08.13 | R08.2 | Historical planned dates |
| T08.14 | R08.2 | Actual work independence |
| T08.15 | R08.2 | Filter independence |
| T08.16 | R08.2 | Advisory-only |
| T08.17 | R08.2 | Accessible summary |
| T08.18 | R08.1 | Both schedule sources contribute equally and remain distinguishable |
| T08.19 | R08.2 | Capacity never confirms, blocks, moves or reprioritizes |
| T08.20 | R08.2 | Summary optional in status bar without mandatory pane |

### Stage G focused implementation results — 2026-12-14

Stage G Steps 1–5 are implemented. At the time this results entry was first
recorded, accepted progress was 60% pending owner review. The owner later
formally accepted Stage G; accepted progress is now 65% (see the acceptance
record above). The new `calculateWorkload` projection is
UI-independent and read-only. It receives a consistent workspace, persisted
DatasetPlanning and an explicit planning date; it does not accept WorkEntry or
presentation-filter inputs. Effective Date for ongoing implicit allocations
uses the existing `effectiveDate` rule and ongoing-allocation count. The caller
provides the selected date; for a current-day selection the caller must derive
that date using the persisted dataset calendar zone through the shared calendar
path.

D-09 is resolved without a schema change. The existing Allocation rows preserve
`scheduledDate`, frozen `resolvedEffectiveDate`, and `resolvedDateSource`.
Ongoing Allocated rows classify from their explicit scheduled date or as
implicit; Satisfied/Missed history uses its stored source enum. `none` and
`unknown` history without a frozen date is excluded and never reconstructed
from current Task fields. Focused tests cover historical implicit Missed and
date-less unknown/none cases.

**Focused Linux result:**

```text
cmake --build build --parallel 2 --target WorkloadTests  PASS
./build/WorkloadTests  PASS (allocation versus distinct-task counts; explicit/implicit sources; multiple allocations; Effective Date; earlier and frozen dates; Satisfied/Missed; Unallocated/Cancelled/Rescheduled exclusions; overall/Context capacities; disabled capacity; nonworking advisory; deduplicated overdue; actual-work independence; read-only snapshot; invalid date/mask rejection)
```

Coverage status:

| Verification IDs | Result | Remaining checkpoint |
| --- | --- | --- |
| T08.01–T08.16, T08.18–T08.19 | PASS by focused deterministic Linux synthetic-workspace tests. These tests did not access a database or GUI. | T08.17 accessible summary and T08.20 optional status-bar integration remain Stage J. Native Linux/Windows cross-platform validation remains at the previously approved later checkpoints. |
| T08.17 | DEFERRED | Stage J accessible summary/detail validation. |
| T08.20 | DEFERRED | Stage J optional status-bar summary integration; no permanent pane required. |

The test compares the workspace snapshot before and after calculation and
checks repeat calculations; no records or command receipts are written. Capacity
and nonworking indicators are output-only. GUI presentation, status-bar wiring,
accessible details, native database integration and Windows validation were
not run. No accepted Stage C–F tests, broad regressions, native fixtures or
database operations were repeated.

**Formal acceptance — 2026-12-14:** The owner accepted Stage G Steps 1–5.
T08.01–T08.16 and T08.18–T08.19 are recorded PASS from the focused Linux
workload tests. D-09 is RESOLVED using `scheduledDate`,
`resolvedEffectiveDate` and `resolvedDateSource` already present in schema 4;
no migration is required. T08.17 and T08.20 remain DEFERRED to Stage J.
Accepted Milestone 1.4 progress is 65%. This acceptance adds no native database,
Windows or GUI evidence and preserves the Stage F validation deferrals.

### Stage H implementation and validation status — 2026-12-14

The owner approved Stage H Steps 1–7. Focused Linux implementation and
automated validation are in progress. H-01–H-11 are approved as the planned
interactive Linux checkpoint; none has been executed. T08.17/.20 remain Stage
J. Windows validation remains on the approved J/K/L schedule. No native
database access or GUI execution has been authorized.

| Coverage | Planned evidence | Status |
| --- | --- | --- |
| T09.01–T09.20 | Focused Linux desktop tests and implementation review | PARTIAL. Automated coverage directly exercises multi-allocation Task/Allocation identity and row refresh, task edit propagation, allocation-scoped actions, repeatable completion gating, deadline/DST editor behavior, Calendar Preferences, controller reconciliation invocation and D-08 allocation creation. Production navigation/count deduplication, persisted receipt/history display, all GUI editor/action paths and end-to-end undo/redo remain NOT RUN in H-01–H-11. |
| Stage H account/setup procedure | Offline runner and procedure tests; owner-run account setup and data-preservation verification | Offline runner PASS; owner-run reader reset and app runtime account creation/authentication/exact grants PASS. Initial row comparison was blocked by readiness; the later approved read-only comparison PASS matched the preserved before/after row hashes. GUI launch remains NOT RUN pending separate approval. |
| T04.27 | R04.4 | Production-window synthetic test verifies timer interval is derived from the persisted dataset zone when it differs from the machine zone, plus startup, explicit reload and application resume hooks. `MissedReconciliationTests` verifies the service transitions only when the applicable later date is reached. Focused Linux tests PASS; no DB or host clock/zone access. |
| T04.28 | R04.4 | `MissedReconciliationTests` verifies unchanged Task/work state, no new Task/Allocation rows, preservation of later and unrelated commitments, and no reversal of historical Missed rows after later-row removal. Focused Linux test PASS. |
| T06.07 | R06.2 | `MissedReconciliationTests` verifies an injected transaction interruption leaves no partial state, a simulated competing allocation revision is retained without overwrite, retry commits once, repeat is idempotent, and automatic reconciliation creates no user undo entry. Focused Linux test PASS. Accepted Stage E `CommandServiceTests` coverage of multi-allocation transaction rollback remains preserved and was not rerun. |
| T09.01–T09.20 | R09 | Focused Linux tests cover schema 4 multi-allocation Task/Allocation identity, Task edit propagation to every row, stable allocation selection across refresh, completion gating, deadline/DST editors, Calendar Preferences, controller reconciliation, D-08 creation and actions. Production navigation/count behavior, persisted receipt/history GUI, and end-to-end editor/actions remain for H-01–H-11 and are not marked PASS by automation. |
| H-01–H-11 | Consolidated interactive Linux acceptance checklist | NOT RUN; pending verification of fixture process/socket state and post-setup row preservation, then separate GUI execution approval |
| H-11 | Interactive startup/resume Missed reconciliation at the appropriate later commitment date, repeated-resume idempotence and preservation of earlier/later commitments | APPROVED; not run. The focused automated service/timer checks supplement, but do not replace, this interactive check. |
| T08.17, T08.20 | Accessible workload summary and optional status-bar integration | DEFERRED to Stage J |
| Applicable Windows checks | Previously approved later cross-platform checkpoints | DEFERRED to J/K/L |

#### Stage H readiness recovery update — 2026-12-15

The first Stage H row-preservation attempt exposed a shared Linux readiness
defect: restricted `ss`/`/proc` inspection was treated as proof that the
existing fixture was stopped. The shared adapter and offline coverage are now
corrected. `DatabaseReadinessTests.py` passes 17/17, the Stage E Linux
readiness suite passes 15 tests with 2 platform skips, and
`StageHLinuxAcceptanceTests.py` passes 15/15, including TCP reader validation
that does not rely on the displaced admin socket pathname. These checks are
offline only; they do not establish the current live process state.

The Stage H fixture at Linux port 34142 remains identity-bound to the saved
schema/data directory and its preserved account-setup backups remain hash
verified. The owner approved one read-only comparison, which positively
identified the fixture as stopped, started the same existing data directory,
and matched the before/after application-row SHA-256 values. The new PASS
report is recorded in the Stage H milestone entry; the original readiness FAIL
remains unchanged. The fixture was left running. H-01–H-11 remain NOT RUN and
require separate interactive execution approval, so Stage H is not formally
accepted.

## T09 — Desktop model

Stage coverage: H. Existing regression anchors: PersistentDesktopTests, OrganizationDesktopTests, GuiStartup.

| Coverage ID | Requirement | Behavior or scenario |
| --- | --- | --- |
| T09.01 | R09.1 | Unified rows |
| T09.02 | R09.1 | Shared task identity |
| T09.03 | R09.1 | Task and allocation edits |
| T09.04 | R09.1 | Organization navigation |
| T09.05 | R09.1 | Stable row identity after refresh |
| T09.06 | R09.2 | Initial allocations |
| T09.07 | R09.2 | All deadline editor modes |
| T09.08 | R09.2 | Zone search |
| T09.09 | R09.2 | DST ambiguity/invalid feedback |
| T09.10 | R09.2 | Scheduling and rescheduling |
| T09.11 | R09.2 | Done for Now |
| T09.12 | R09.2 | Completed |
| T09.13 | R09.2 | Work history |
| T09.14 | R09.2 | Context menus |
| T09.15 | R09.2 | Calendar Preferences |
| T09.16 | R09.2 | Completed representatives |
| T09.17 | R09.2 | Schema gates |
| T09.18 | R09.1 | Organizational count remains task-deduplicated when rows multiply |
| T09.19 | R09.2 | Unallocation and additional commitments available from appropriate task/allocation actions |
| T09.20 | R09.1 | Preserve archive and independent-task capture conventions |

## T10 — Filters and ordering

Stage coverage: I; J integration. Existing regression anchors: PersistentDesktopTests, ContextStageTests, OrganizationDesktopTests.

| Coverage ID | Requirement | Behavior or scenario |
| --- | --- | --- |
| T10.01 | R10.1 | Effective due and scheduled predicates |
| T10.02 | R10.1 | Cumulative and bounded periods |
| T10.03 | R10.1 | Yesterday today tomorrow |
| T10.04 | R10.1 | Week and month periods |
| T10.05 | R10.1 | Specific dates and ranges |
| T10.06 | R10.1 | All/no-date/future |
| T10.07 | R10.1 | Time-aware overdue |
| T10.08 | R10.1 | Dynamic wording |
| T10.09 | R10.1 | Invalid ranges |
| T10.10 | R10.1 | Midnight refresh |
| T10.11 | R10.1 | Persistent definitions |
| T10.12 | R10.2 | Default visibility |
| T10.13 | R10.2 | Explicit deadline revelation of Unallocated |
| T10.14 | R10.2 | Explicit status precedence |
| T10.15 | R10.2 | Combined categories |
| T10.16 | R10.2 | Clear preserves navigation |
| T10.17 | R10.2 | Transient state not persisted |
| T10.18 | R10.3 | Chronological grouping |
| T10.19 | R10.3 | Context-first grouping |
| T10.20 | R10.3 | Effective Time |
| T10.21 | R10.3 | Typed comparisons |
| T10.22 | R10.3 | Missing values last both directions |
| T10.23 | R10.3 | Stable ties |
| T10.24 | R10.3 | Hidden-field sorting |
| T10.25 | R10.4 | Manual ordering |
| T10.26 | R10.4 | Context/priority movement |
| T10.27 | R10.4 | Cross-date/time rejection |
| T10.28 | R10.4 | Restrictive-filter protection |
| T10.29 | R10.4 | Duplicate drag conflict |
| T10.30 | R10.4 | Shared manual key |
| T10.31 | R10.4 | Normalization |
| T10.32 | R10.1 | Independent cumulative defaults and retention when nonapplicable |
| T10.33 | R10.1 | Retain period and hidden range start after cumulative toggle |
| T10.34 | R10.1 | Active-filter indication and date/source-specific wording |
| T10.35 | R10.1 | Undated exclusion in ordinary predicates and converted fixed due dates |
| T10.36 | R10.2 | AND categories, OR selections including no context, status override and priority ranges |
| T10.37 | R10.3 | Typed field coverage includes organization, type, allocation status and each timestamp |
| T10.38 | R10.4 | Dragging explains disabled state, retains keyboard controls and does not alter deadlines or dates |

## T11 — Columns and appearance

Stage coverage: J. Existing regression anchors: PersistentDesktopTests, OrganizationDesktopTests, GuiStartup.

| Coverage ID | Requirement | Behavior or scenario |
| --- | --- | --- |
| T11.01 | R11.1 | Default layout |
| T11.02 | R11.1 | Visibility |
| T11.03 | R11.1 | Dialog drag |
| T11.04 | R11.1 | Keyboard ordering |
| T11.05 | R11.1 | Mandatory name |
| T11.06 | R11.1 | Hidden-field access |
| T11.07 | R11.1 | Apply and Cancel |
| T11.08 | R11.2 | Resizing and fit |
| T11.09 | R11.2 | Column lock |
| T11.10 | R11.2 | Independent header sorting |
| T11.11 | R11.2 | Database persistence |
| T11.12 | R11.2 | Restore Defaults |
| T11.13 | R11.2 | Obsolete/invalid layout recovery |
| T11.14 | R11.2 | Logical widths and DPI |
| T11.15 | R11.3 | Independent urgency systems |
| T11.16 | R11.3 | Overdue precedence |
| T11.17 | R11.3 | Name coloring modes |
| T11.18 | R11.3 | Date-source indicators |
| T11.19 | R11.3 | Noncolor indicators |
| T11.20 | R11.3 | Completed muting/strikethrough |
| T11.21 | R11.3 | Missed history |
| T11.22 | R11.4 | Light dark high contrast |
| T11.23 | R11.4 | Selected readability |
| T11.24 | R11.4 | Time-dependent refresh |
| T11.25 | R11.4 | Nonmutating presentation |
| T11.26 | R11.4 | Workload summary persistence |
| T11.27 | R11.1 | Status visible for development and explicitly reviewed at acceptance |
| T11.28 | R11.2 | Lock preserves resizing and dialog movement, header-click setting preserves indicator and row drag |
| T11.29 | R11.2 | No continuous autofit and horizontal scrolling supports clipped layouts |
| T11.30 | R11.3 | Deadline/scheduling defaults, field-specific roles, colors and independent customization |
| T11.31 | R11.4 | Refresh at deadline, midnight, clock, zone, resume, theme and data changes without mutations |

## T12 — Migration

Stage coverage: C/K/L. Regression anchors: DatabaseSchemaTests, MigrationSqlPreview, SchemaConstraintsTests, WorkspaceCodecTests, DailyWorkTests, Migration4Tests, ReviewBackupTests, Schema3NativeProbe (isolated).

| Coverage ID | Requirement | Behavior or scenario |
| --- | --- | --- |
| T12.01 | R12.2 | Empty schema 3 |
| T12.02 | R12.2 | Active dated and undated |
| T12.03 | R12.2 | Context priority order transfer |
| T12.04 | R12.2 | Completed representatives |
| T12.05 | R12.2 | Archived/deleted |
| T12.06 | R12.2 | Work history |
| T12.07 | R12.2 | Preserve legacy Done for Today audit and its persisted scheduling outcome under the approved R12.2 correction |
| T12.08 | R12.2 | Command/change history |
| T12.09 | R12.2 | Original timestamps |
| T12.10 | R12.2 | Invalid source data |
| T12.11 | R12.2 | Authoritative zone and day |
| T12.12 | R12.1 | Default user/planning defaults |
| T12.13 | R12.1 | Generated uniqueness |
| T12.14 | R12.1 | Foreign keys |
| T12.15 | R12.1 | CHECK constraints |
| T12.16 | R12.3 | Undo boundary |
| T12.17 | R12.3 | Manifest consistency |
| T12.18 | R12.3 | Legacy app rejection |
| T12.19 | R12.3 | Incomplete/unsupported app rejection |
| T12.20 | R12.4 | Duplicate invocation |
| T12.21 | R12.5 | Native Linux and Windows |
| T12.22 | R12.6 | Authorized migration and postcondition smoke |
| T12.23 | R12.1 | Allocation lookup and ordering indexes, safe sentinel exclusions and same-task WorkEntry/replacement keys |
| T12.24 | R12.1 | Retire superseded editable authority only after preservation |
| T12.25 | R12.2 | Legacy timed fields NULL and no synthetic schedules, work or completion |
| T12.26 | R12.2 | Task identity, ownership, name, description, type/lifecycle and deadline preservation |
| T12.27 | R12.3 | Mermaid/SVG, resource and manifest parity with unmodified 001–003 |
| T12.28 | R12.6 | Preference-import authorization and native restart read verification |
| T12.29 | R12.2 | Dated repeatable remains implicit Allocated after a legacy advance; cleared consumable becomes Unallocated |
| T12.30 | R12.2 | Initial allocation uses the current persisted date for both task types, including absent receipts, no-op actions, undo/redo and later edits |
| T12.31 | R12.2 | Differing historical and dataset civil dates leave the allocation and stored due date unchanged |
| T12.32 | R12.2 | Retained capture details and matching receipt/change bytes remain intact; malformed source or broken pairs fail preflight |
| T12.33 | R12.4 | Refuse superseded migration plans and compare restored plan, checksum and source digest before 004 |

## T13 — Recovery

Stage coverage: C/K/L. Existing regression anchors: Phase12Schema2BackupTests, Phase12Schema2RestoreTests, Phase12MigrationRehearsalScripts, Phase12UpgradeInspectionScripts, StorageSafetyTests.

| Coverage ID | Requirement | Behavior or scenario |
| --- | --- | --- |
| T13.01 | R12.4 | Complete backup |
| T13.02 | R12.4 | Checksums |
| T13.03 | R12.4 | Isolated restoration |
| T13.04 | R12.4 | Logical equality |
| T13.05 | R12.4 | Failed backup protection |
| T13.06 | R12.4 | Interrupted structural expansion |
| T13.07 | R12.4 | Interrupted transformation |
| T13.08 | R12.4 | Interrupted validation |
| T13.09 | R12.4 | Interrupted finalization |
| T13.10 | R12.4 | Interrupted version publication |
| T13.11 | R12.4 | Access blocking |
| T13.12 | R12.4 | Ambiguous state refusal |
| T13.13 | R12.4 | Reviewed recovery or restoration |
| T13.14 | R12.4 | Evidence preservation |
| T13.15 | R12.5 | Least privilege |
| T13.16 | R12.5 | Applicable Milestone 1.3 rehearsals |
| T13.17 | R12.6 | Authorized target and restorable backup binding |
| T13.18 | R12.4 | Preflight rejects wrong target, schema, SQL modes or unexpected journal before writes |
| T13.19 | R12.4 | DDL before journal acknowledgment and uncertain data/metadata commit evidence |
| T13.20 | R12.4 | Capture actual catalog, identity and fingerprints before any reviewed recovery |
| T13.21 | R12.5 | Native versions and evidence provenance |
| T13.22 | R12.6 | K approval does not authorize L, and live write verification requires named records and authorization |

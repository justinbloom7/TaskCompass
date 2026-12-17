# Implementation roadmap

Current status (2026-12-14). **Milestone 1.3 was formally accepted by the owner on 2026-12-04 on Linux and native Windows MSYS2 UCRT64.**
Stages A–G are complete, with combined offline results of 32/32 on Linux
and 34/34 on Windows, four integrated GUI checkpoints per platform and
accepted primary Stage F database validation on both. The
[Milestone 1.3 record](milestones/Phase1.3.md#2026-12-04--formal-phase-13-acceptance)
preserves the original failed runs, recovery evidence and seven deferred
database scenarios. Milestone 1.4 Stages A–G are formally accepted; accepted
progress is **65%**. Stage C Steps 1–8 passed on Linux and Windows, including
the targeted Linux Step 7 reader DDL denial probe. Stage D Steps 1–4 passed
focused Linux validation and the approved schema 4 adapter probe. Stage E
Steps 1–7 are COMPLETE / ACCEPTED: Linux validation passed and Windows passed
7/7, with Step 7 accepted by offline reconciliation of the preserved native
attempt. Preserve its original FAIL and separate reconciliation PASS
evidence. Stage F Steps 1–6 are COMPLETE / ACCEPTED WITH DOCUMENTED
VALIDATION DEFERRALS. Its original Linux native FAIL, all sealed evidence and
backups, and the separate accepted offline reconciliation PASS are preserved.
The outstanding R07/T07 checks are assigned to Stage H/J/K and Milestone 5 in
the verification matrix. Stage G Steps 1–5 are COMPLETE / ACCEPTED; focused
Linux T08.01–T08.16 and T08.18–T08.19 passed. D-09 is resolved using persisted
source/date fields without a schema change. T08.17/.20 remain deferred to J.
Stage H Steps 1–7 are authorized and implementation is in progress. Focused
Linux desktop and synthetic Missed-reconciliation tests pass. H-01–H-11 remain
unrun. Offline review selected the Linux port 34142 migration-source fixture
for H to preserve accepted Stage D–F records on port 34152. The existing reader
password reset completed and its grants/authentication were verified. The
schema 4 application runtime account setup completed with exact grants and
protected credential storage. Preserved backup hashes verify, but post-setup
application-row equality and current fixture socket/process readiness remain
unverified after the assistant sandbox could not inspect the host process. GUI
launch is blocked pending safe owner review of the preserved markers. No
Windows H testing is planned. See the
[Milestone 1.4 record](milestones/Phase1.4.md).

## Progression terminology

Use **Milestone** for the numbered project level, **Stage** for an alphabetic
subdivision, **Step** for a numbered subdivision of a stage, and decimal
numbering for further subdivisions (for example, Milestone 1.4, Stage C,
Step 7. Earlier records may retain their historical wording; in Milestone 1.4
the old “Stages 01–08” refer to current Steps 1–8 within Stage C. Filenames,
evidence paths, checkpoint keys and other compatibility-sensitive identifiers
retain their original names.

Historical status (2026-11-22): **Phase1.2 FORMALLY ACCEPTED by the owner on Linux
and Windows**, including completed B7.1–B7.9 and B7.10 reconciliation. E1's accepted
protected-task variance retains the original FAILED checkpoint; E2's accepted
functional persistence retains the historical restart comparison as NOT CAPTURED.
Known limitations/evidence boundaries remain recorded in the
[final acceptance report](Phase1.2B710.md). Preserve all databases/accounts/QA/
backups/failed evidence. No new tests, live changes, cleanup, Git publication or
Phase1.3 implementation is authorized. Phase1.3 planning is a recommended next
separately authorized activity, not begun here. Earlier pending statements below
remain historical.

**Phase 1.1 was accepted by the owner on 2026-11-14.** Linux and Windows validation
evidence is preserved in the milestone, including confirmed Windows GUI restart
with persisted data intact. Preserve backups, exports and restored integration
databases. **Phase 1.2 Step B source-only implementation was authorized on 2026-11-16
and resumed after the owner-requested pause. Source/offline checks are delivered;
Linux Stage 1A and corrected Stage 1B passed (owner-reported), including approved
fixture cleanup. Windows compilation/offline checks passed across the original
run plus focused portability retest (owner-reported). Windows Stage 1A provisioning
and Windows Stage 1B also passed (owner-reported). Both isolated platform gates
are met. The [B7 review package](Phase1.2B7.md) is prepared; read-only development
preflight passed on both platforms (owner-reported, 2026-11-17), including schema-1
verification with existing SELECT-only migrators. Corrected-source offline checks
passed on both platforms (16 tests each; Windows also reported 2 live skips).
Earlier failures remain in the milestone. B7.2 fresh schema-1 backup/private exports
are approved for owner execution on both platforms; [numbered operator scripts](Phase1.2B72.md)
are prepared and offline-mock-tested (Linux 17/17 tests). B7.2 capture/sealing and
owner-confirmed private SQL review passed on both platforms on 2026-11-17. Retained
paths/digests and all earlier failures are in the milestone. B7.3 exact-snapshot
isolated restore/rehearsal is approved for owner execution; [numbered scripts](Phase1.2B73.md)
are prepared and Linux offline tests passed (18/18). B7.3 populated restore/schema1/
full-data-and-DDL preservation passed on both platforms (owner-reported); retain
both populated clones and exact source artifacts. B7.4a narrow-migrator grant
transition and clone-only migration002 are approved for operator execution on both
platforms; [four numbered scripts](Phase1.2B74a.md) are prepared with offline mocks.
B7.4a all four stages passed on Linux and Windows (owner-reported, 2026-11-17),
preserving original data/history in both schema2 clones. Nothing executed by the agent. B7.4b runtime-role rehearsal is approved for owner execution using
[three numbered scripts](Phase1.2B74b.md); all three stages passed on Linux and Windows
(owner-reported, 2026-11-17). B7.5 development upgrade scripts and
[operator guide](Phase1.2B75.md) are prepared. Linux stages01/02 and reviewed schema2 preservation completion passed
(owner-reported, 2026-11-17), after the recorded implicit-index comparison correction.
Linux runtime transition04 and final verification05 also passed (owner-reported,
2026-11-17). Linux development upgrade/final privileges/preservation/health are
verified; Windows B7.5 stages01–05 also passed (owner-reported, 2026-11-17).
Both development upgrades, final least-privilege grants, original preservation and
health are verified; earlier authentication failures remain historical. B7.7 [GUI acceptance guide](Phase1.2B77.md) and separate
[Linux](Phase1.2B77Linux.md)/[Windows](Phase1.2B77Windows.md) checklists are prepared
(2026-11-18); live Linux QA authorization and manual results remain pending.
GUI and schema2 backup/restore remain separately gated.
Phase 1.2 is not accepted.** See the
[scripted Windows sequence](WindowsPhase1.1.md). Live provisioning, grants and
migrations remain behind their specific approval checkpoints. Phase 0.1 is accepted on owner
reported Linux/Windows builds, GUI launches and MariaDB diagnostics; earlier dated
pending observations below remain historical and are superseded by final acceptance.
The architecture stays C++20/Qt 6 Widgets/CMake with MariaDB, a shared UI-independent
core, later mobile SQLite and Linux/Windows bidirectional synchronization service.

## Milestone documents

Keep one document per milestone under `docs/milestones/`, named `Phase<version>.md`.
Each records its status, prerequisites/evidence, scope, implementation plan, safety
and approval gates, tests/completion criteria, and actual results/remaining work.
Create documents as milestones are planned; keep this roadmap as the cross-milestone
overview and requirements/architecture as the shared design baseline.

- [Phase 1.1 — Persistent Task Foundation](milestones/Phase1.1.md): implementation report, validation evidence and
  concrete database SQL/procedure approval checkpoint.
- [Phase 1.2 — Organizational Management](milestones/Phase1.2.md): Step A architecture
  review, proposed incremental migration, staged implementation/testing plan and
  source-only implementation progress, pause/resume checkpoints and live approval requests. No live database changes authorized.

- [Phase 1.4 — Dates, Scheduling, Filtering and Task Presentation](milestones/Phase1.4.md)
  records stage status, evidence and authorization.

| Milestone | Intended delivery | Dependencies / principal exit gate |
| --- | --- | --- |
| 0 | Initial architecture/organization review | Recorded requirements and single-parent ownership decisions. |
| 0.1 (accepted) | Desktop technology prototype | Owner accepted; Linux/Windows build, GUI launch and MariaDB diagnostics reported successful. |
| 0.2 (documentation delivered) | Requirements, interactions, command design, logical schema, roadmap and GPL license | Documentation consistency and licensing review; no production features. |
| 1.1 (accepted 2026-11-14) | Persistent task foundation with undo from its first edits | Owner accepted Linux/Windows validation, GUI restart/persistence, transaction/history and backup/restore evidence. |
| 1.2 (source review / validation pending) | Organizational management | B1–B5 source/B6 offline tools delivered; Linux 10.5 isolated integration passed (owner-reported). Windows 13 isolated integration also passed (owner-reported); development migration, narrow privilege validation, GUI and backup/restore remain separate pending gates. |
| 1.3 | Everyday progress, contexts, numeric priority and drag ordering | 1.1/1.2; context order first, then grouped insertion/atomic moves and undo. |
| 1.4 (65% accepted) | Dates, scheduling, filtering and task presentation | Stages A–G accepted. Stage G focused Linux T08.01–T08.16 and T08.18–T08.19 PASS; D-09 resolved without migration. T08.17/.20 remain for Stage J. Stage H Steps 1–7 are authorized and in progress; focused Linux desktop/Missed tests and offline account runner tests pass. H-01–H-11 remain NOT RUN. Linux port 34142 is selected to preserve accepted D–F data on 34152; the dedicated runtime account and GUI session each await separate approval. Windows validation retains the approved J/K/L schedule. |
| 2 | Recurrence, dependencies, related/next actions | 1.x; stable occurrence identity and preserved instance history. |
| 3 | Quarter/sprint/week/day planning and period filters | 1.4/2; persisted period ranges and independent objective selections. |
| 3.1 | Custom task fields | 3 and shared commands/typed filtering; no Task column per custom field. |
| 4 | Guided planning | 3; resumable drafts and atomic, stale-aware confirmation. |
| 5 | Service and synchronization | Stable persistence/contracts; conflict/retry/tombstone/authentication validation. |
| 6 | Native mobile interface | 5 plus framework/licensing/device evaluation; separate possibly reduced UI. |

## Phase 0.1 actual validation — 2026-11-10

Implementation: QMainWindow with menus/toolbar/status bar, horizontal splitter,
fixture navigation tree, sortable/filterable task table, modal editing/new-task
flows, shortcuts, and QSettings layout restoration. A separate QCoreApplication
probe lists/loads QMYSQL and optionally connects to an explicitly configured
isolated database. It never creates tables/users/databases or accesses eEnvelopes.
The desktop prototype does not link SQL or connect to a server.

| Acceptance check | Observed result |
| --- | --- |
| Environment inspection before GUI implementation | GCC 11.5.0, CMake 3.31.8, Ninja 1.10.2 and MariaDB 10.5.29 packages present; Qt 6 development/QMYSQL and connector headers initially missing. Initial configure stopped at missing Qt6Config.cmake. |
| Dependencies | User confirmed installation of qt6-qtbase-devel 6.10.3, qt6-qtbase-mysql 6.10.3 and mariadb-connector-c-devel 3.2.6 after the sudo attempt could not authenticate. |
| C++20/Widgets build on CentOS Stream 9 | Passed: `cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug`, then `cmake --build build --parallel 2`. |
| Model/dialog/action/layout tests | Passed: eight behavior cases in PrototypeTests, including proxy sorting without source reordering, consistent ownership/view fixtures, editing sorted selection, filtering/navigation, independent capture, cancel/validation and layout restoration. |
| Automated application startup | Passed: GuiStartup starts the real executable offscreen and closes with temporary settings. Both CTest targets pass via `ctest --test-dir build --output-on-failure`. |
| Actual display startup | Passed: `./build/TaskCompassPrototype --smoke-test` showed/closed on DISPLAY=:1 with exit 0. Interactive visual/keyboard usability review remains pending. |
| Qt SQL/MariaDB library compatibility | QMYSQL available and loadable; plugin resolves installed libmariadb.so.3 with no missing libraries. |
| Diagnostic with no connection | Passed: `./build/TaskCompassDbDiagnostic` lists drivers and skips connection with exit 0; automated incomplete-configuration case returns exit 3 without networking. |
| Successful isolated database connection/version query | Pending as of 2026-11-11: target taskcompass_dev@127.0.0.1:3306 specified, but service initially inactive and sudo needs interactive authentication. Dedicated setup/CLI/Qt live checks await administrator action; do not infer existing resource names or emptiness. |
| Windows build/runtime/plugin deployment | Pending: no Windows environment available; instructions supplied, no Windows success claimed. |

**Phase 0.1 is not complete.** Finish the live isolated MariaDB check, Windows
build/runtime checks and interactive desktop review before closing the milestone.
The observed Linux results support Widgets as a suitable starting point; they do
not validate the full task manager, synchronization or mobile architecture.
See [Building.md](Building.md) for exact commands and limitations. No schema,
migration, persistent task data, sync or mobile implementation was introduced.

### Connectivity/ordering follow-up — 2026-11-11

Context order, optional single primary assignment, priority 5 default, ascending
numeric priority and hidden manual position/UUID ties are now approved. Same-band
drags leave priority unchanged; crossing bands uses the displayed insertion-anchor
priority and updates only moved task values. Cross-context assignment/order changes
are one undoable command; unrelated priorities and relative order stay intact.
Fractional-token encoding and normalization details are implementation choices,
not unresolved user-visible ordering policy. No ordering source code was added.

Executed `cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug`,
`cmake --build build --parallel 2`, `ctest --test-dir build --output-on-failure`,
and `./build/TaskCompassDbDiagnostic`: configure/build passed, both CTest targets
passed, QMYSQL available/loadable, optional connection skipped with exit 0.
Installed MariaDB server/client packages are 10.5.29; both mysql/mariadb commands
exist. Initial privileged service inspection reports inactive/no TCP listener;
admin socket queries and sudo authentication could not proceed. No new package,
database/account or application table creation is claimed. A reviewed temporary
provisioner and read-only validator are prepared outside the repository; live CLI/
Qt results remain pending operator authentication. See Building.md for exact
commands and privilege/credential policies. Windows and interactive review remain
pending; Phase 0.1 stays incomplete and Phase 1.1 is not authorized.

### Reusable development scripts

Added repository Bash environment, isolated setup/inspection and read-only testing
helpers for Linux and Windows/UCRT64. Passwords are prompted, kept in memory/child
environments, never written to files by these helpers. Setup stops on any existing
target resource and never upgrades credentials/privileges, starts services or
creates application tables. Tests use only the restricted development account and
the existing Qt diagnostic. Prior temporary credential files are not read/deleted
by the repository helpers.

Configured/built with CMake and ran CTest: all three targets passed, including
six mock-client/environment test groups. Bash syntax checks passed. A live Linux
read-only helper invocation failed with ERROR 2002 before authentication while
connecting to 127.0.0.1:3306; no writes were attempted. Successful live database
validation and Windows execution remain pending. The user reported Windows QMYSQL
available/loadable, which closes neither the Windows build/runtime review nor live
server validation. See Building.md for the short scripted workflows. These are
Phase 0.1 development tools, not production persistence or Phase 1.1 work.

### MariaDB client-warning parsing correction

Fixed the database helper's merging of successful client stderr into SQL result
stdout. A client TLS warning could previously make an empty resource query look
nonempty and stop setup with a false already-exists message. Sanitized warnings
now remain visible separately; no SSL/password/account policy was changed. Added
regression coverage for fresh setup and read-only validation with successful-query
warnings, retained secret redaction and existing-resource rejection. This is a
Phase 0.1 helper correction, not production persistence or a new live connection
validation result. Windows live setup still needs a rerun of the corrected script.

### Grant-source and MariaDB 13 client handling follow-up

The Phase 0.1 helper now distinguishes direct-account, role and inherited PUBLIC
grants. Unrelated PUBLIC grants on test/test_% are accepted; exact/global/wildcard
write or DDL authority covering taskcompass_dev remains rejected. Applicable,
enabled and nested roles are inspected, including inactive roles the account can
activate. Unknown syntax or unreadable role grants fail closed before Qt runs.
The exact repeated passwordless-login TLS warning is shown and explained once per
invocation; TLS verification is not disabled and other diagnostics remain visible.
Mock regressions exercise safe/unsafe sources and assert the Qt validation gate.
This changes no account privileges or passwords and performs no live provisioning.
Windows/MariaDB 13 live helper validation, Windows build/runtime verification and
interactive desktop review remain pending; Phase 1.1 has not started.

### Organizational refinement validation

The current hierarchy decisions supersede the earlier many-to-many organizational
link proposal. The in-memory tree now nests projects and objectives under their
owners, includes direct pillar objectives and project tasks, and shows independent
independent-task captures. Objective and sprint branches reference the same fixture keys/rows;
one objective is selected in two static sprint views. New samples are independent
captures rather than inheriting an arbitrary navigation filter as ownership.

Rebuilt with `cmake --build build --parallel 2` and reran
`ctest --test-dir build --output-on-failure`: both CTest targets passed. The added
fixture-view case verifies hierarchy contexts and one edited task row shared by
organizational/objective/sprint presentations. No production ownership model,
planning algorithms, database/schema or sync behavior was implemented. Phase 0.1
is ready to continue its outstanding validation; Phase 1 still requires approval.

## Acceptance, prerequisites and deferrals

### Phase 0.1 — finish the technology validation

Prerequisite: the existing prototype and approved development packages. Deliver
read-only SELECT VERSION() evidence against an existing isolated MariaDB database,
a Windows build/runtime/plugin-deployment check on Windows/VM, and an interactive
desktop usability review. Preserve the existing offscreen tests. Automated checks:
compile/CTest/diagnostic error paths; manual checks: real server/Windows/UI results.
Complete only when those pending checks have evidence. Defer all actual domain,
persistence, schema, sync and mobile features. Existing Linux results below are
historical evidence, not new claims that the remaining checks passed.

### Phase 0.2 — requirements and architecture refinement (documentation delivered)

Prerequisite: repository/prototype review and owner decisions. Deliver updated
requirements/architecture/model, Interactions.md, Licensing.md, GPL LICENSE and
this phased plan. User-visible result is a reviewable design, not new GUI controls.
Automated validation: Markdown links/fences/consistency, unchanged prototype source
hashes, exact standard-license copy. Manual review: progress semantics, priority/
context policy, undo failure handling, date boundaries and license obligations.
Exit when requested designs are documented and remaining policy choices explicit;
owner approval is needed before their implementation. Defer all production code,
database changes, dependency installs, synchronization and mobile work.

### Phase 1.1 — persistent task foundation

Prerequisites: close 0.1 checks; approve persistence/command design and authorize
implementation. Deliver the smallest shared domain/application layer, dataset/task
storage, numbered MariaDB migrations, capture/edit, active/completed lifecycle,
completedAt, default active filtering, durable history and dormant change tracking.
WorkEntry may initially contain completion history only; actual progress recording
arrives in 1.3. Do not deploy the complete logical schema.

Introduce CommandService, receipts/inverses and commit-gated session undo/redo with
the first create/edit/complete/reopen commands. User can capture independently,
restart and recover edits; completed rows hide by default and can be shown/reopened.
Tests: real isolated MariaDB, migration recovery, invalid completion states,
transaction rollback, failed undo/redo without index drift, redo invalidation,
create-undo with dependencies, restart persistence, and GUI consistency across views.
Manual: capture/edit/undo during a session, restart persistence and explicit reopen,
backup/restore and clear errors. Session undo itself does not survive restart.
Exit when persistent edits/history stay atomic and these workflows pass. Defer
organization, contexts/order, progress, due/allocations, recurrence, periods and sync.

### Phase 1.2 — organizational management

Prerequisite: 1.1 command/migration layer. Deliver pillar/subpillar, project/
subproject and flat objective create/edit/rename/move/archive/restore controls,
parent-aware task creation/editing, hierarchy navigation and undoable changes.
User sees derived organizational context with no redundant ownership fields.
Tests: exact parent combinations, deep trees/cycles, cross-dataset rejection,
subtree moves, inherited archive, explicit restore flags, deletion-with-children
rejection, inverse failure and transaction rollback. Manual: menus/context menus,
Move dialogs/impact preview, alternate views and accessibility. Exit when IDs/history/
schedules survive reorganization and undo. Defer progress/context groups and drag,
recurrence, advanced planning and organizational destructive subtree deletion.

### Phase 1.3 — everyday task management

**Complete and accepted on 2026-12-04.** The original scope and validation goals follow.

Prerequisite: 1.1/1.2; ordering/priority/primary-context behavior is approved.
Specify/test canonical fractional-token encoding and bounded normalization first. First deliver
context CRUD/assignment and persistent context order, then numeric priorities and
rank storage, then grouped drag-and-drop. The daily-task correction delivers
Consumable and daily Repeatable types, Done for Today, and permanent completion
for Consumable tasks. Done for Today clears or advances the task date and
supports undo/redo. Preserve work history.

Validate context and priority ordering, drag/keyboard parity, atomic moves,
calendar boundaries, date restoration, completion eligibility and restart
persistence. Basic due-date entry, editing and clearing are included in Phase 1.3.
Broader date features are approved for Phase 1.4. The planning wizard remains future work.
Advanced recurrence, independent occurrence history and schedule rules remain
in Phase 2. Multiple commitments are outside Phase 1.3. Phase 1.4 assigns context and
manual order to each allocation.

### Phase 1.4 — dates, scheduling, filtering and task presentation

The [approved specification](phase1.4/Specification.md) and
[milestone record](milestones/Phase1.4.md) define the Stage A–L sequence
and verification gates. Deliver a shared calendar and timed deadlines,
one task/allocation list, scheduling and work history with atomic
undo/redo, advisory workload, database-backed preferences, filtering,
sorting and customizable presentation. Schema 4 introduces allocations
without requiring PlanningPeriod rows. Done for Now replaces the
schema 3 due-date mutation. Period management, planning wizards and
automated recurrence remain future work.

The exit gates require native Linux and Windows acceptance, isolated
migration, restoration and interrupted-operation recovery, cross-device
preferences and separately authorized final migration per target.

### Phase 2 — advanced task management

Prerequisite: 1.x command/storage/date foundations. Deliver recurring templates,
stable instances, repeat rules/history, occurrence completion/work/order overrides,
dependencies, next actions and related tasks. Context stays template-level initially;
instance context gestures explicitly disclose series-wide effects.
Tests: idempotent occurrence generation, missed work retained, month-end/DST,
reschedule identity, instance/template separation, rule edits, dependency cycles,
recurring blocking-link policy and undo. Manual: combined daily categories, backlog,
instance vs series scope and history correction. Exit when recurring work preserves
history without auto-rollover and next-action results match rules. Defer full RRULE,
completion-relative recurrence unless approved, per-occurrence custom fields and sync.

### Phase 3 — multi-horizon planning

Prerequisite: 1.4 dates/allocations and 2 task semantics. Deliver persisted calendar
quarters, calendar-month/custom-date sprints, weekly/daily periods, explicit overlap/
current-period resolution, objective selections/period rank, due/scheduled sprint/
quarter filters, unfinished reviews, advisory capacity and protected-day preferences.
User can select one objective across sprints without moving/completing it; protected
days remain overridable, and period edits do not move dated work silently.
Tests: ranges/boundaries, current-period gaps/overlaps, range edits/undo, UUID/link
stability, objective deselection with allocations intact, filter predicates and no
double-counted workload. Manual: review/reschedule, objective priorities and warnings.
Exit when persisted periods drive filters and planning selection is distinct from
ownership/due/scheduling/history. Defer fiscal-quarter generation and wizard UI.

### Phase 3.1 — custom fields

Prerequisite: 3 and typed filters/commands/migrations. Deliver task definitions,
typed values/options, dialog controls, optional columns, sorting/filtering and
undoable definition/value edits. User adds a field without altering Task schema.
Tests: all types, null vs false/zero, decimal precision, choice ownership/cardinality,
option archive/rename, incompatible definition edits, migration/restart and undo.
Manual: capture with missing required values, editors/columns and filter/sort clarity.
Exit when definitions and typed values persist safely with deterministic queries.
Defer project/objective value tables, formulas, scripts and occurrence custom values.

### Phase 4 — guided planning

Prerequisite: 3 (3.1 if custom fields appear in wizard screens). Deliver resumable
quarter/sprint/week/day planning sessions: review objectives/commitments, capture/
unallocated work, unfinished work, reschedule, select/allocate, review workload,
confirm. Tests: draft version/restart, no mutation on abandonment, stale inputs,
atomic confirmation/undo and no rollover. Manual: complete every wizard, resume
and cancel with advisory overrides. Exit when reviewed intent applies once safely.
Defer remote collaborative drafts and automatic scheduling algorithms.

### Phase 5 — synchronization

Prerequisite: stable migrations/UUIDs/outbox/command audit and domain conformance
fixtures; design endpoint ownership, authentication and retention. Deliver separate
Linux/Windows background service, MariaDB hub, authenticated HTTPS, enrollment/
bootstrap, bidirectional change exchange, conflicts, retries/tombstones and device
recovery. Financial data/models remain independent from eEnvelopes.
Tests: two simulated offline clients, lost responses/duplicates/crashes, revision
conflicts, delete/edit, ordering anchors, recurrence duplicates, expired cursors,
auth failures, inverse commands after remote changes and restored-device identity.
Manual: service without GUI, both host OSs, reconnect/conflict review and backup.
Exit when accepted changes converge without silent loss and session undo cannot
replay stale external state. Defer multi-hub replication and native mobile UI.

### Phase 6 — native mobile application

Prerequisite: 5, device access/macOS-Xcode, and a resolved licensing/distribution
route. Evaluate Qt Quick/QML vs other native presentation with shared C++ services;
choose a possibly reduced feature set. Deliver local SQLite/offline commands,
sync and selected capture/today/progress/completion/basic-editing flows; provider-
neutral voice adapter when scoped. Tests: adapter conformance, suspension/restart,
zone changes, offline mutations/conflicts and authentication recovery. Manual:
iPhone signing/device accessibility and chosen-channel compliance; Android only if
authorized. Exit when selected features work offline and converge safely on devices.
Desktop parity and mobile drag-and-drop are not initial requirements; architecture
does not forbid later mobile reorder gestures using the same commands.

## Recommended next step — historical Phase 0.2 recommendation

Ordering defaults/drop policy/one primary context are approved. Review remaining
Phase 0.2 recommendations and finish outstanding Phase 0.1 validation checks.
Then explicitly authorize a small Phase 1.1 persistence/command slice. Do not begin Phase 1 or deploy the whole proposed schema from this document.

This recommendation predates owner acceptance of Phase 0.1 and authorization of
Phase 1.1 Step B. The current next checkpoint is the explicit live integration
approval recorded in [Phase 1.1](milestones/Phase1.1.md); source approval does not
authorize live provisioning or migrations.


## Phase 1.1 source implementation checkpoint — 2026-11-12

TaskCore, Qt SQL storage, migration 001/explicit CLI and a separate TaskCompass
persistent desktop are implemented in source. The accepted fixture prototype is
unchanged. Ordinary tests do not contact MariaDB. Live tests are explicit opt-in,
restricted to taskcompass_integration and its dedicated account; no taskcompass_dev
reset is supported. Phase 1.1 stays incomplete pending approved provisioning,
migration/live integration checks on MariaDB 10.5/13, Windows validation of the new
code, and manual restart/backup/usability checks. Full file inventory, actual test
results, limitations and proposed SQL are in [the milestone](milestones/Phase1.1.md).

## Phase 1.2 Step A planning checkpoint — 2026-11-15

Owner authorized architecture review and an implementation plan on branch
jb_20261114_ms1p2. [Phase1.2.md](milestones/Phase1.2.md) records the confirmed
ownership rules, proposed common command/transaction extension, incremental
migration 002/journal strategy, exact draft SQL/least privileges, isolated test
target, staged work and acceptance matrix. These are proposals, not implementation
or migration execution. Phase 1.1 remains accepted on 2026-11-14; its evidence,
backups/exports and restored integration databases are preserved. Stop at Step A
for explicit Step B source approval; live SQL/provisioning/backup/restore retain
separate concrete approval checkpoints. No Phase 1.3+ work is authorized.

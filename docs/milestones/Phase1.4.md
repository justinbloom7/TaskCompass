<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Phase 1.4 — Dates, Scheduling, Filtering and Task Presentation

## Current status

**Stages A and B formally accepted. Accepted weighted progress is 12%.**
Stage C Linux rehearsal stopped at provisioning verification. The revised
R12.2 implementation and offline checks are accepted. The isolated 34140
fixture was shut down with owner approval. A fresh Linux retry awaits
separate approval. Windows and Stages D–L are NOT RUN.
The approved design is frozen in the
[specification](../phase1.4/Specification.md) and
[schema 4 contract](../phase1.4/Migration.md). Database operations need
separate authorization. The [automated matrix](../phase1.4/Verification.md)
and [manual checklists](../phase1.4/Acceptance.md) define verification scope.

## Repository and prior milestone baseline

On 2026-12-04 (America/Denver), the configured origin was
`git@github.com:justinbloom7/TaskCompass.git`. The clean checkout used
`jb_20261204_ms1p4` at `53c46989f9f08c7be4e21e53d9923c05139d084a`
and had zero ahead/behind against the local upstream tracking ref. Repository
inspection used `git status --short --branch`, `git log -4 --oneline`,
`git rev-parse HEAD`, `git remote -v` and
`git rev-list --left-right --count HEAD...@{u}`. The HEAD subject is
`Merge branch 'jb_20261122_ms1p3'`; the commit has one parent. Upstream
comparison used local refs.

The checked-in [Phase 1.3 acceptance](Phase1.3.md#2026-12-04--formal-phase-13-acceptance)
records formal owner acceptance on 2026-12-04, combined Linux 32/32 and native
Windows 34/34 offline tests, eight manual GUI passes, and primary native
migration, runtime, restart and restore evidence. Those are prior recorded
results and cover the revision pins and limitations in that report. Stage A
does a fresh Linux build and offline run. Native Windows, manual GUI and live
database checks were NOT RUN in Stage A.

Reviewed repository instructions, requirements, architecture, data model,
interactions, roadmap, building/installation and testing guidance, schema and
manifest resources, MigrationRunner and physical constraints, command/work
encoding, repository and GUI schema checks, and Phase 1.3 acceptance and
deferrals. The implementation baseline is C++20, Qt 6 Widgets, CMake and
MariaDB. Retain the terminal workflow, UI-independent core, Linux/Windows and
existing prototype.

## Stage plan and weighted progress

Stages execute in order. The dependencies below identify required inputs from
earlier stages in addition to that sequence. Apply focused automated tests in
routine stages and broader E/J/K regression. A, C, E, H, J, K and L have
owner checkpoints. B, D, F, G and I have no extra conversational checkpoint
when automated tests pass and protected operations or material questions are
absent. Protected operations require their own explicit approval.

| Stage | Weight | Scope and dependencies | Exit evidence | Status |
| --- | ---: | --- | --- | --- |
| A | 3% | Freeze repository-based scope, traceability, evidence and decisions | Fresh build/offline baseline, documentation, approval | Accepted |
| B | 9% | R01–R02, R03.3–R03.4. Shared calendar, deadline and effective date/time calculations | Deterministic T01/T02/T03 | Accepted |
| C | 13% | R03, R06.3, R07 persistence, R12. Schema 4, 004, manifests, diagrams and isolated migration fixtures | T03/T12/T13, Linux and Windows native MariaDB, schema acceptance | Linux stopped at 02; Windows NOT RUN |
| D | 10% | R03. Allocation domain, persistence, workspace, initial creation and invariants on B/C | Focused T03 | NOT RUN |
| E | 17% | R02.3, R04–R06 on D. E1 management, E2 rescheduling, E3 Done for Now, E4 completion/reopening, E5 Missed, E6 undo/redo, E7 transaction safety | Focused then broad core T02–T06, Linux and Windows, lifecycle acceptance | NOT RUN |
| F | 8% | R07 on C. Users, scopes, repositories, planning, revisions and authoritative import | Focused T07 | NOT RUN |
| G | 5% | R08 on B/D/E/F. Shared workload and capacity service | Focused T08 | NOT RUN |
| H | 10% | R01–R05, R07, R09 on core and preferences. Unified model, editors and actions | Desktop automation, Linux H-01–H-10, core desktop acceptance | NOT RUN |
| I | 8% | R10 on H. Date and other filters, typed/grouped sort and manual movement | Focused T10; manual at J | NOT RUN |
| J | 7% | R07, R08, R11 on G/H/I. Layout, appearance and workload summary | Desktop regression T07–T11 and J-01–J-12 on Linux and Windows, desktop acceptance | NOT RUN |
| K | 7% | All requirements, including native integrated checks, cross-device preferences, isolated migration and recovery | Full applicable native regression, K-01–K-10 both platforms, recovery, formal acceptance | NOT RUN |
| L | 3% | R12.6 and applicable preservation/persistence after K | Per-target protected approvals, verified migration/restore/smoke, L-01–L-06 both platforms, final acceptance | NOT RUN |
| **Total** | **100%** | Accepted stage weights alone advance acceptance progress | | **12% accepted** |

## Decision register

| ID | Repository baseline or open case | Approved direction and next review |
| --- | --- | --- |
| D-01 | Task/TaskContext hold context, priority, manual rank. The desktop derives Allocated from a due date; earlier model/roadmap mention PlanningPeriod and different ordering. | Approved supersession R03/R10. Move authority to Allocation and keep one unified model. No PlanningPeriod dependency. Update schema gates in C/D/H. |
| D-02 | Schema 3 Done for Today clears consumable dates or advances repeatable dates and writes audit only. It can be a no-op. WorkspaceCodec persists scheduledOn date/zone/capturedAt, changed fields, and compensation/reapply links; no disposition table. | R04/R05 supersede ongoing behavior. The [approved R12.2 correction](#2026-12-04--approved-r122-policy-correction) makes the currently persisted due date authoritative for the initial allocation. Receipt evidence stays preserved and independently validated. |
| D-03 | Calendar zone is device-local QSettings, with system-zone fallback. Schema 3 has no portable authoritative zone, stable user or shared preferences. | Establish approved authoritative zone/input and deterministic migration day for C/L before transformation. Resolve missing/conflicting settings explicitly. F defines scoped preferences and opt-in import. No automatic first-device overwrite. |
| D-04 | Native Qt baseline differs by platform and existing TaskCore has no Qt link. Current CMake requires Qt 6.2, while the build uses newer packages. | B must choose a compatible UI-independent zone boundary and verify DST rules with supported versions. Obtain approval before a material dependency or minimum-version change. |
| D-05 | Current journal/shape logic and workspace codecs are version-specific, and existing 003 execution has isolated-target guards. | C extends reviewed paths for 004 and keeps 001–003 intact. Verify both version refusals and SQL enforcement, design constraint-safe patch sequencing for validated whole-state changes and preserve legacy receipts. Existing guarded operators confer no authority for 004. |
| D-06 | Missed history edge cases lack a schema 3 precedent, including whether previously resolved or later removed commitments qualify during offline catch-up and how command-induced transitions interact with newer automatic revisions. | E5/E6 must review exact historical transition/undo preconditions before coding. Ask for clarification if the approved lifecycle and evidence leave an ambiguous outcome. Never reverse resolved history automatically. |
| D-07 | Existing storage has no completed allocation source or frozen planning dates for legacy rows. The current work model also reserves one live quick marker per task/day. | C must design a deterministic representative using available evidence, allow unknown dates without inventing events and preserve legacy records. E must support work per selected allocation without treating a legacy quick-marker rule as a limit on distinct allocation actions. |
| D-08 | Some approved rules require precise implementation decisions, including how an eligible replacement is distinguished from a duplicate, and how historical explicit/implicit workload classification survives when a planned date is absent. | Resolve against R03–R05/R08 in C/E/G. Keep resolved history, reject conflicting duplicates and record any owner clarification where the source and approved design leave ambiguity. |

These items identify superseded behavior and later-stage decisions. Stage A
makes no schema, lifecycle or architecture deviation. The dated acceptance entry below authorizes Stage B. Remaining lifecycle edges are review gates for their dependent stages.

## Phase 1.3 recovery obligations

All seven [Phase 1.3 deferred cases](Phase1.3.md#remaining-database-scenarios-and-proposed-disposition)
keep their historical status. Stage K must address applicable recovery obligations
on isolated fixtures before actual migration:

| Case | Phase 1.4 disposition |
| --- | --- |
| Interrupted migration 003 | Outstanding rehearsal. Test representative DDL/journal gaps, refusal and reviewed recovery in K; close before reliance. |
| Schema 2 rollback restoration | Outstanding rehearsal. Restore an accepted synthetic schema 2 backup to an isolated target, compare logical data and schema, verify native schema 2 startup in K before reliance. |
| Empty migration 003 | Run the empty source path when establishing K's 003/recovery baseline; distinguish from the mandatory empty schema 3 → 4 case. |
| Actual COMMIT acknowledgement loss | E7/K must cover new uncertain-commit handling. Retained Phase 1.3 evidence does not prove a real lost response. Use isolated fault evidence. |
| Simultaneous lock contention | Review as part of E7/K native concurrency, preserving existing lease and bounded-failure behavior. Sequential revision checks are distinct evidence. |
| Exhaustive raw constraint rejection | C/K verify new schema integrity through native probes and preserve earlier limitations. Record applicability of legacy raw cases. |
| Original Windows Stage 23 interruption | Historical root cause remains unconfirmed; preserved dump and guarded byte comparison are evidence. Reproduce on fresh fixture only if recurrence or support need makes it applicable and authorized. |

None of these rehearsals was run in Stage A. Keep all existing databases,
backups, failed fixtures and diagnostics. No broad deferral of Phase 1.4
requirements is implied by the accepted Phase 1.3 deferrals.

## Authorization and final criteria

Stage A authorization covered documentation and baseline validation. The
owner subsequently authorized Stage B source and focused offline checks. Routine builds and authorized isolated tests may proceed within
later approved stages. Obtain specific approval for actual migration,
database accounts/grants, destructive actions, evidence overwrite/deletion,
unexpected recovery, material deviations or expansion, and Git commit,
merge, tag or push. Never infer live migration permission from schema,
isolated test or Stage K approval. Use ordinary conversational permission,
without exact phrases. Preserve target/identity/evidence guards and
credential handling, and use least privilege.

Final acceptance requires all twelve packages, intact invariants and prior
supported behavior, passing native and manual checkpoints, schema 4 preservation
and recovery, stable cross-device preferences, reconciled documentation/SQL/
manifests/diagrams, no blockers, explicit disposition of permitted deferrals and
recorded final owner acceptance. The [migration contract](../phase1.4/Migration.md)
defines the Stage L order.

## 2026-12-04 — Stage A preparation evidence

### Documentation and schema

- Added this milestone, [Specification](../phase1.4/Specification.md),
  [Migration](../phase1.4/Migration.md),
  [Verification](../phase1.4/Verification.md) and
  [Acceptance](../phase1.4/Acceptance.md), with seven platform/checkpoint files.
- Updated README, Requirements, Architecture, DataModel, Interactions and
  Roadmap to identify the approved Phase 1.4 design and superseding decisions.
- Schema/SQL/diagram changes are NOT APPLICABLE to Stage A. The schema documentation generator's status text was corrected after the
  baseline failure below. No application code, build configuration or test
  expectations changed. No database operations
  or Git publication. All B–L implementation, native checks and manual
  acceptance remain pending.

### Native Linux build and first offline regression

Agent-executed on CentOS Stream 9 x86_64, kernel 5.14.0-749.el9.x86_64, GCC
11.5.0, CMake 3.31.8 and Qt 6.10.3 (CMake package metadata). Debug/Ninja
configure and clean build passed (102 build steps). Server version was not
queried. The target MariaDB versions come from prior evidence and the approved
baseline. No native Windows or interactive GUI run was performed.

Commands from the repository root (the first command produced the evidence
path `build-phase14-stage-a.kS0AfwfB/`):

```bash
buildDir=$(mktemp -d "$PWD/build-phase14-stage-a.XXXXXXXX")
set -eo pipefail
for key in ${!TASKCOMPASS_@} ${!MYSQL_@} ${!MARIADB_@}; do unset "$key"; done
unset MSYS2_ARG_CONV_EXCL MSYS2_ENV_CONV_EXCL
cmake -S . -B "$buildDir/build" -G Ninja -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON 2>&1 | tee "$buildDir/configure.log"
cmake --build "$buildDir/build" --parallel 2 2>&1 | tee "$buildDir/build.log"
bash scripts/environment-report.sh --build-dir "$buildDir/build" --output-dir "$buildDir/environment" --context phase14-stage-a-linux
python3 scripts/phase13/run-stage-e-offline.py --platform linux --tier full --build-dir "$buildDir/build" --evidence-dir "$buildDir/regression"
```

The runner verified 32 offline tests, with no live test, skip or deferral.
The first run had **31 PASS, 1 FAIL**, 248.63 seconds CTest wall time.
`DatabaseSchemaTests` failed `testArtifactsMatchCumulativeSource` and
`testCheckIsIndependentOfWindowsDefaultEncoding` with stale Markdown.
The schema reference had been updated to record accepted migration 003
validation, but the generator still emitted its pre-acceptance status text.
The failure was an existing documentation-generator mismatch at the baseline
revision.

Evidence retained under the fresh build root: `configure.log`, `build.log`,
`environment/BuildNotes.md`, the timestamped environment JSON, and
`regression/{ctest-inventory.json,selection.json,ctest.log,ctest.xml}`.
Environment timestamps use UTC (2026-12-05); the local date was 2026-12-04.

### Documentation correction and targeted regression

Updated the status text in `docs/diagrams/GenerateDatabaseSchema.py` to match the
accepted schema reference. The SQL, diagram artifacts, generator logic and tests
are unchanged. The generator check verified 12 tables, 123 columns, 29 SQL
foreign keys and two logical references. The failed test and neighboring
constraint/SQL-preview tests passed **3/3** (0.13 seconds CTest wall time).
Combined baseline coverage is **32/32 passing across the initial and targeted
runs**, with the original failure retained. No rebuild or second full run was
needed because the correction only changed generated prose and the impacted
checks ran against the existing build. Native Windows remains NOT RUN for this
correction; the portable encoding test ran on Linux.

```bash
buildDir="$PWD/build-phase14-stage-a.kS0AfwfB"
set -eo pipefail
for key in ${!TASKCOMPASS_@} ${!MYSQL_@} ${!MARIADB_@}; do unset "$key"; done
unset MSYS2_ARG_CONV_EXCL MSYS2_ENV_CONV_EXCL
mkdir "$buildDir/schema-retest"
python3 docs/diagrams/GenerateDatabaseSchema.py --check 2>&1 | tee "$buildDir/schema-retest/diagram-check.log"
ctest --test-dir "$buildDir/build" -R '^(DatabaseSchemaTests|SchemaConstraintsTests|MigrationSqlPreview)$' --output-on-failure --output-log "$buildDir/schema-retest/ctest.log" --output-junit "$buildDir/schema-retest/ctest.xml"
bash scripts/environment-report.sh --build-dir "$buildDir/build" --output-dir "$buildDir/schema-retest" --context phase14-stage-a-schema-doc-retest
```

### Documentation validation

From the repository root ran `git diff --check` and
`python3 build-phase14-stage-a.kS0AfwfB/check-stage-a-docs.py`. The latter
checked new or changed local links and headings, UTF-8/LF and whitespace,
requirement references and unique coverage IDs, checklist IDs and result
summaries, and weighted stage totals. Both passed. The verified inventory
includes 43 requirement IDs, 254 automated coverage IDs, 66 checklist entries
across seven manual platform/checkpoint documents, and 100% total weight.

### Approval Requested

Accept Stage A (3%) and authorize **Stage B source and focused offline tests**
in this checkout. Stage B implements shared calendar and deadline
representation/resolution, and Effective Date and Effective Time calculations
under R01, R02 and R03.3–R03.4. Use deterministic injected-time tests for zone,
DST, date boundaries and schedule derivation. The scope is limited to source
and offline tests, with review of the native zone dependency boundary and no
database operation, version bump, package installation or Git publication.
Changes are reviewable in the working tree and can be reverted as a scoped
source patch if needed. Stage B has not begun.


## 2026-12-04 — Stage A formal acceptance and Stage B authorization

The owner formally accepted Stage A and authorized Stage B. Accepted weighted
progress is 3%. No authorization was extended to schema changes, database
operations, package changes or Git publication. The preceding approval request
is closed.

Before writing functional code, reviewed R01–R12 and the detailed migration
contract against the automated matrix and manual checklists. Stage A had IDs
for all requirement clauses, but consolidated assertions left several distinct
behaviors implicit. Added stable IDs within T01–T13 for those behaviors,
including calendar defaults/midnight transitions, fixed editor decisions and
floating DST policies, allocation state precedence, command receipt and GUI
commit boundaries, preference/device isolation, filter toggling, header
behavior, data preservation and interrupted publication. Existing IDs and
approved semantics were preserved. See the [reconciled register](../phase1.4/Verification.md).

## 2026-12-04 — Stage B implementation and focused verification

### Source and design

Stage B started from the owner's intervening planning commit
`9b559b0d9ba5f2488772fa02c59556c0dbf7e4c9` on `jb_20261204_ms1p4`.
The Stage A build evidence retains its original pin. The working tree holds
the Stage B source and documentation.

- `src/domain/Calendar.{h,cpp}` provides civil-day arithmetic, all seven
  week starts, independent working-day masks, half-open weeks/months/ranges,
  explicit-instant relative days and local-time resolution. One policy engine
  enumerates UTC candidates from zone transition intervals and finds the
  first valid instant after a gap. The first occurrence is chronological.
  Re-evaluating after resume takes a new explicit instant. Calendar preferences,
  event wiring and shared caller adoption occur in their planned stages.
- `src/domain/Deadline.{h,cpp}` represents all four states and validates
  field combinations. Fixed capture validates the chosen zone through the
  provider and stores UTC date/time plus the original identifier. Reading a
  fixed deadline depends on the dataset zone and stored UTC components, so an
  unavailable original zone on another device does not change its instant.
  Floating gap/fold resolution uses the approved policies and preserves the
  displayed wall time. Date-only resolution gives the first valid boundary
  of the next civil date, including a skipped day. Millisecond time values
  represent midnight naturally and retain precision. Stored dates follow the
  existing 1000–9999 range and internal boundary arithmetic permits adjacent
  dates. Schema 4 field encoding, task ownership wiring and editors are later
  stages. Schema 3 still uses its existing date field and workflow.
- `src/domain/AllocationDates.{h,cpp}` computes Effective Date/Time from
  explicit schedules, eligible implicit deadlines or frozen historical dates.
  It reports invalid implicit input and leaves transaction-level conversion
  and uniqueness to the lifecycle/persistence stages. Effective Time is
  calculated only when displayed deadline date matches Effective Date.
  `src/domain/Task.cpp` reuses the same civil-date validation while keeping
  the schema 3 string interface.
- `src/infrastructure/calendar/QtTimeZoneRules.{h,cpp}` provides date-specific
  offsets, DST offsets and transition instants via Qt Core. `CMakeLists.txt`
  keeps `TaskCore` independent of Qt, Widgets and SQL, and registers the two
  tests. The adapter uses the existing Qt Core dependency and the Qt 6.2
  minimum remains unchanged. The adapter avoids the Qt 6.7
  `QDateTime::TransitionResolution` API. API use was reviewed against Qt
  references; the build used Qt 6.10.3. Qt 6.2 itself was NOT RUN. The native
  Windows backend can differ in IANA mappings and historical data, so its
  tests must run at the native checkpoint before claiming platform parity.
  [Qt QTimeZone reference](https://doc.qt.io/qt-6/qtimezone.html) ·
  [Qt QDateTime reference](https://doc.qt.io/qt-6/qdatetime.html)

### Automated evidence

`tests/CalendarTests.cpp` covers T01.01–T01.11 and T01.15–T01.16 at the
calculation boundary using explicit instants, fixed offsets and synthetic
fractional DST transitions. It exercises T02.01–T02.14 and T02.22–T02.25
where they are core behaviors (including chronological deadline instants,
rather than UI sorting), and T03.13, T03.15, T03.17, T03.20, T03.22 and T03.23
for effective planning. `tests/QtTimeZoneRulesTests.cpp` additionally covers
native DST gap/fold, midnight transitions, Samoa's skipped date, fractional
offset, date-specific fixed time conversion and invalid zones. T02.15 passed
on Linux and remains NOT RUN on native Windows. Runtime resume hooks, command
atomicity, editor details, task-list sorting and persistence are still
NOT RUN and are assigned to later stages in the register. No manual GUI
checkpoint is required at B.

Agent-executed on CentOS Stream 9 with GCC 11.5.0, CMake 3.31.8, Ninja and
Qt 6.10.3. The initial configure and focused build passed, and the initial
five-test run passed. Added explicit synthetic half-hour transitions and
tightened rejection of Qt's non-IANA UTC-offset aliases after source review.
The follow-up compiled the production desktop entry point as well and reran
both new suites and three adjacent existing suites. Final result **5/5 PASS**
in 0.10 seconds, with no skips. No full Stage A rerun. No database process
was contacted and no server version was queried.

Initial run from the repository root:

```bash
set -eo pipefail
buildDir=$(mktemp -d "$PWD/build-phase14-stage-b.XXXXXXXX")
cmake -S . -B "$buildDir/build" -G Ninja -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON 2>&1 | tee "$buildDir/configure.log"
cmake --build "$buildDir/build" --parallel 2 --target CalendarTests QtTimeZoneRulesTests TaskCoreTests DailyWorkTests ContextStageTests 2>&1 | tee "$buildDir/build.log"
bash scripts/environment-report.sh --build-dir "$buildDir/build" --output-dir "$buildDir/environment" --context phase14-stage-b-linux
ctest --test-dir "$buildDir/build" -R '^(CalendarTests|QtTimeZoneRulesTests|TaskCoreTests|DailyWorkTests|ContextStageTests)$' --output-on-failure --output-log "$buildDir/ctest.log" --output-junit "$buildDir/ctest.xml"
```

Final run:

```bash
set -eo pipefail
buildDir="$PWD/build-phase14-stage-b.EWu8FWlT"
evidenceDir="$buildDir/final"
mkdir "$evidenceDir"
for key in ${!TASKCOMPASS_@} ${!MYSQL_@} ${!MARIADB_@}; do unset "$key"; done
unset MSYS2_ARG_CONV_EXCL MSYS2_ENV_CONV_EXCL
cmake --build "$buildDir/build" --parallel 2 --target TaskCompass CalendarTests QtTimeZoneRulesTests TaskCoreTests DailyWorkTests ContextStageTests 2>&1 | tee "$evidenceDir/build.log"
bash scripts/environment-report.sh --build-dir "$buildDir/build" --output-dir "$evidenceDir/environment" --context phase14-stage-b-linux-final
ctest --test-dir "$buildDir/build" -R '^(CalendarTests|QtTimeZoneRulesTests|TaskCoreTests|DailyWorkTests|ContextStageTests)$' --output-on-failure --output-log "$evidenceDir/ctest.log" --output-junit "$evidenceDir/ctest.xml"
git diff --check
```

Evidence root `build-phase14-stage-b.EWu8FWlT/` retains both runs' logs,
JUnit and timestamped environment reports. The report timestamps are
2026-12-05 UTC (2026-12-04 Mountain time). The final Markdown and traceability
check used `python3 build-phase14-stage-a.kS0AfwfB/check-stage-a-docs.py`
and `git diff --check`. The register now contains 314 coverage IDs across
43 requirement IDs. The Stage A inventory is recorded above unchanged.

### Approval Requested — Stage C source scope

Stage B routine implementation and focused Linux checks are complete. No
separate B approval gate is required. Stage C source work is outside the
Stage B authorization. To proceed, authorize schema 4 and migration 004 source
work, manifest/diagram updates and offline fixture development. Stage C will
prepare exact native rehearsal targets, SQL, backup and recovery steps before
requesting separate approval for protected database actions. Schema changes
carry preservation and interrupted-DDL risks addressed by R12 and the
recorded preflight/recovery contract. No migration, schema version change,
package installation, database account operation or Git publication occurred
during Stage B.


## 2026-12-04 — Stage B formal acceptance and Stage C authorization

The owner formally accepted Stage B and focused Linux evidence. Weighted
accepted progress is 12%. The owner authorized Stage C source, manifests,
diagrams, offline fixtures and preparation of protected native procedures.
No database access, provisioning, grants, actual migration, destructive
operations, package installation or Git publication are authorized by this
decision. The Stage C source approval request is closed.

Stage C review identified two linked migration-policy questions. A no-op
Done for Today click and an absent audit trail cannot prove that a dated
task was handled. Also, the workstation's captured civil day and the
authoritative dataset day may differ for the same instant. Requested owner
decisions before implementing those branches. Schema and other independent
work can proceed while those decisions are pending.

## 2026-12-04 — Stage C schema candidate and offline verification

### Implemented source (R03, R06.3, R07, R12)

Stage C began at `228fb37ca2cca22bddaa16610185930e491e7581` on
`jb_20261204_ms1p4`. Accepted weighted progress remains 12%.

- Added [004 SQL](../../migrations/mariadb/004_AllocationsAndPreferences.sql)
  and [Schema4Manifest.json](../../migrations/mariadb/Schema4Manifest.json).
  The unchanged 001–003 SQL and manifests remain the schema 3 authority.
  Allocation owns context, priority and the original binary ordering value.
  Its normalized ongoing uniqueness uses NULL for inactive task keys, an empty
  context token and numeric day zero. Require status, resolution, timestamp,
  UUID, rank and date constraints and task/dataset-scoped replacement and
  WorkEntry relationships. Historical `resolvedDateSource` records explicit,
  implicit, none or unknown provenance with the frozen planning date. WorkEntry
  and legacy CommandRecord/LocalChange references start NULL. Version 4 audit
  targets can reference an Allocation; application writes and codecs follow
  in D/E. DatasetPlanning uses ISO weekday numbering, Sunday 7, mask 31,
  approved calendar zone and nullable allocation-count capacity. The seeded
  ApplicationUser UUID is `bdd1dce9-b6b7-4d56-a8fe-273912d3515c`. UserPreference
  supports scoped, revisioned, versioned JSON; Stage F owns preference values,
  inheritance, updates and authorized legacy import.
- Added `Migration4.cpp` and `LegacyScheduleEvidence.{h,cpp}`. QMYSQL fixture
  identity/port guards, explicit plan generation, audit/outbox pair matching,
  before/after and undo/redo evidence, canonical file hashing and projection
  checks precede DDL. Migration persists the approved dataset zone independently
  of later preference import. One deterministic UUIDv5 allocation per legacy
  task retains context, rank, priority, task timestamps and tombstone state.
  Completed representatives use Satisfied and the actual completion timestamp,
  unknown date source and NULL planning date; no work or completion is invented.
  TaskContext is retired by renaming it LegacyTaskContext after validation,
  retaining all link IDs and tombstones as evidence outside runtime writes.
  Task rank/priority are retired only after verifying the original projection.
  The runner rechecks a reconstructed schema 3 projection after retirement.
- Extended `DatabaseConfig`, `MigrationRunner`, `MigrateMain.cpp`,
  `Migrations.qrc` and `CMakeLists.txt` for source preview, guarded fixture
  planning and apply, explicit schema 4 verification and fault checkpoints.
  Journal checkpoints distinguish the 9 expansion DDL statements, transactional
  data transformation, preservation validation, 2 retirement statements and
  atomic metadata publication. Unknown commits require fresh inspection; no
  blind resume. Current desktop and schema 2/3 workspace repository explicitly
  refuse schema 4 until D adds workspace support. The migrated reference schema
  already rejects incompatible legacy payload targets; Stage E owns the
  application-level undo boundary and constraint-safe write ordering.
- Updated diagram reader, manifest, Mermaid and SVG for cumulative 001–004,
  with LegacyTaskContext and every FK/index/CHECK documented. Verified both
  rendered and structural outputs contain 16 tables, 172 columns, 38 SQL FKs
  and two logical references. The visual pass found that SQL `IS NOT NULL`
  inside a generated expression had been mistaken for column nullability.
  Fixed the reader and also corrected one-to-one cardinality for a child FK
  equal to its primary key. Regenerated and inspected the Chromium rendering
  with the sandbox enabled. Existing XHTML labels require a compatible
  browser and the 6,927 × 3,361 diagram needs zoom for detail. No dependency
  installation. Artifacts are in [DatabaseSchema](../diagrams/DatabaseSchema.md).
- Added `tests/Migration4Tests.cpp`, `tests/ReviewBackupTests.py`, and focused
  schema/codec assertions in existing suites. Prepared `scripts/phase14/`
  provisioning with inherited native identity/private-directory guards,
  synthetic schema 3 seed, offline backup seal comparison and 24 exact
  rollback-scoped native SQL probe cases. Updated the DataModel, Building and
  Roadmap references. The [native runbook](../phase1.4/NativeRehearsal.md)
  identifies targets and grants, describes native backup/restore, specifies
  interruption points and defines fail-closed recovery. The scripts'
  protected native paths are NOT RUN.

### Chronological validation

- The first diagram render in the workspace sandbox exited with a Mermaid
  subprocess error. Enabled stderr reporting in the generator and reran the
  installed Mermaid CLI with sandbox escalation approval. The generator and
  Chromium visual snapshots succeeded. No browser-sandbox flags were disabled.
  The full diagram and layout inspections are retained in the Stage C evidence
  root as `schema4-first-overview.png` and `schema4-final-overview.png`.
- An early direct `python3 tests/DatabaseSchemaTests.py` run failed because its
  old unsupported-syntax assertion used DROP COLUMN, a required operation for
  R12.1. Updated the case to an invalid column name and retained unsupported
  TRUNCATE and SELECT checks. New tests assert the exact permitted drops,
  generated key nullability and migration shape. Direct rerun passed (8 cases).
- Linux configure/build passed in `build-phase14-stage-c.6MgOYMsS/`
  (CentOS Stream 9, GCC 11.5.0, CMake 3.31.8, Qt 6.10.3). The first focused
  run passed 6/7. WorkspaceCodecTests expected version 4 preview to fail.
  Updated the unsupported version to 5 per R12.3 and added offline guards
  for 004 without the dedicated fixture. Retained `focused-01/` logs and JUnit.
- Focused rerun passed **8/8**. The CLI preview matched migration 004 byte
  for byte. The schema checker and Python compilation passed. No complete
  offline regression was repeated. Linux MariaDB 10.5.29 and Windows MariaDB
  13.0.2 SQL behavior, native Windows Qt, actual backup/restoration, grants,
  compatibility and interrupted migration fixtures are NOT RUN.
  No actual database connection, account/grant mutation, migration, package
  installation or Git publication occurred.

Commands from repository root:

```bash
stageDir="$PWD/build-phase14-stage-c.6MgOYMsS"
cmake -S . -B "$stageDir/build" -G Ninja -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON
python3 docs/diagrams/GenerateDatabaseSchema.py --manifest-only
python3 docs/diagrams/GenerateDatabaseSchema.py
python3 docs/diagrams/GenerateDatabaseSchema.py --check
python3 tests/DatabaseSchemaTests.py
python3 tests/ReviewBackupTests.py
python3 scripts/phase14/ProvisionFixture.py --help
python3 scripts/phase14/Schema4ProbePlan.py
python3 scripts/phase14/Schema4ProbePlan.py history-exclusion
testDir="$stageDir/focused-01"
cmake --build "$stageDir/build" --parallel 2 --target TaskCompassMigrate TaskCompass Migration4Tests StorageSafetyTests WorkspaceCodecTests SchemaConstraintsTests QtTimeZoneRulesTests
bash scripts/environment-report.sh --build-dir "$stageDir/build" --output-dir "$testDir/environment" --context phase14-stage-c-source-linux
ctest --test-dir "$stageDir/build" -R '^(Migration4Tests|DatabaseSchemaTests|MigrationSqlPreview|StorageSafetyTests|WorkspaceCodecTests|SchemaConstraintsTests|QtTimeZoneRulesTests)$' --output-on-failure --output-log "$testDir/ctest.log" --output-junit "$testDir/ctest.xml"
testDir="$stageDir/focused-02"
cmake --build "$stageDir/build" --parallel 2 --target TaskCompassMigrate TaskCompass Migration4Tests StorageSafetyTests WorkspaceCodecTests SchemaConstraintsTests QtTimeZoneRulesTests
bash scripts/environment-report.sh --build-dir "$stageDir/build" --output-dir "$testDir/environment" --context phase14-stage-c-source-linux-retest
ctest --test-dir "$stageDir/build" -R '^(Migration4Tests|DatabaseSchemaTests|ReviewBackupTests|MigrationSqlPreview|StorageSafetyTests|WorkspaceCodecTests|SchemaConstraintsTests|QtTimeZoneRulesTests)$' --output-on-failure --output-log "$testDir/ctest.log" --output-junit "$testDir/ctest.xml"
"$stageDir/build/TaskCompassMigrate" --print-migration 4 > "$testDir/004-preview.sql"
cmp migrations/mariadb/004_AllocationsAndPreferences.sql "$testDir/004-preview.sql"
python3 -m py_compile scripts/phase14/{ReviewBackup,ProvisionFixture,Schema4ProbePlan}.py
python3 build-phase14-stage-a.kS0AfwfB/check-stage-a-docs.py
git diff --check
```

### Historical migration policy questions (superseded)

Malformed or contradictory evidence fails preflight. A surviving recorded
action whose captured and converted dates agree about migration-day
applicability receives the corresponding state. The remaining two cases
are marked `review` in a dated task's plan and block execution before DDL:

1. Dated task lacking provable applicable evidence, including unrecoverable
   no-op clicks. Decide whether to use ordinary dated/undated defaults with
   a documented reason, or require an owner-reviewed disposition.
2. Captured civil date and dataset date converted from the recorded instant
   disagree about applicability. Decide whether to use the instant in the
   approved dataset zone or require reviewed disposition of each mismatch.

### Earlier native rehearsal request (superseded by the revised request below)

After resolving those policies and updating the populated fixture expectations,
approve the named Linux and Windows isolated targets and operations in the
[native runbook](../phase1.4/NativeRehearsal.md#targets-and-requested-permissions).
The request covers fresh fixture provisioning and scoped account/grant
creation, synthetic bootstrap, backup and verification, isolated 004 execution,
rollback fault/constraint probes and protected independent restorations.
The runbook specifies exact server/target identities, SQL, grant scope,
fault stages and recovery procedure. System or development database
changes remain outside the request. Preserve all failed targets and backups.
Stage C schema acceptance is separate from rehearsal approval and requires
reconciled native results.


## 2026-12-04 — Approved R12.2 policy correction

The owner explicitly removed the legacy Done for Today exception. This
decision closes both historical migration-policy questions above and
supersedes that approval request. The starting branch pin for this
correction was `c0b8c7e` on `jb_20261204_ms1p4`. Weighted accepted
progress remains 12%. No native database action was authorized.

### Phase 1.3 source verification before implementation

Reviewed the actual schema 3 command, repository and desktop behavior
before changing 004:

- [CommandService](../../src/application/CommandService.cpp) sets the repeatable
  deadline to the day after the captured calendar date and clears the consumable
  deadline. When the task already has the desired state it returns `noChange`
  before generating a receipt. Undo and redo restore the stored nullable dates.
- [The schema 3 workspace repository](../../src/infrastructure/storage/MariaDbWorkspaceRepository.cpp)
  binds `dueDate` in the normal task patch and commits it with the command and
  change records. The primary list reads the persisted field.
  [The desktop model](../../src/desktop/persistent/PersistentTaskModel.cpp)
  derives Allocated for active tasks solely from date presence.
- Found no counterexample for valid active tasks. A no-op already has the
  intended persisted date or NULL. A later edit or compensation supersedes
  that date. Changing the zone changes which date a future command would
  compute, while the date already stored by an earlier command stays fixed.
  Completed and tombstoned records continue under their separate migration rules.

### Revised source and fixtures

- Migration 004 plans an implicit Allocated commitment exactly when an active,
  non-tombstoned legacy task has a persisted due date, regardless of type. An
  undated active task is Unallocated. The date remains on Task and
  `Allocation.scheduledDate` stays NULL. No history replay, legacy receipt
  requirement or date-zone comparison affects the mapping.
- Replaced `LegacyScheduleEvidence.{h,cpp}` with `Migration4Source.{h,cpp}`.
  Preflight validates present schema 3 task receipt envelopes, target and
  revision identity, captured field structure and exact audit/change payload
  bytes independently. Missing actions or capture evidence can be legitimate.
  Broken pair integrity, invalid source task data and changed preservation
  projections still stop migration. Completed representatives and the
  authoritative dataset zone check are unchanged.
- Migration plan format 2 lists the current due date and disposition. Old plan
  formats fail CLI review and restoration sealing. The retired allocation
  exception cannot be carried forward in an old plan. SQL, manifests and diagrams
  are unchanged because the correction changes data transformation only.
- Expanded `SeedSchema3.sql` for an already-dated repeatable with no receipt,
  a recorded consumable clear and an undated repeatable. Existing recorded
  advance and Kathmandu/Denver difference remain. Updated the [migration
  specification](../phase1.4/Migration.md), [verification register](../phase1.4/Verification.md)
  (T12.07 and T12.29–T12.33), [native runbook](../phase1.4/NativeRehearsal.md),
  and K/L manual checklists. `Migration4Tests`, `DailyWorkTests` and
  `ReviewBackupTests` cover revised policy, actual no-op behavior, intact
  audit/change validation and obsolete plan rejection.

### Offline verification of the correction

Agent-run CentOS Stream 9, GCC 11.5.0, CMake 3.31.8, Qt 6.10.3. Initial
configure passed. The first compile failed because replacing the historical
reducer removed a transitive Task.h include. GCC reported `isUuid` and
`validWorkDate` were not declared in Migration4.cpp. Added the direct
include. The follow-up desktop/migration build and **9/9 focused tests
passed** in 0.31 seconds, with no skips. Embedded migration 004 still
matched the SQL source byte for byte. Diagram/manifest check and Markdown,
traceability and whitespace verification passed. The complete regression
suite was not repeated. Evidence is retained in
`build-phase14-stage-c-policy.7pkfXkQj/`, including the first failed compiler
log, the follow-up build log, CTest log/JUnit and environment report.
The verification register now contains 319 coverage IDs.

Commands from the repository root:

```bash
set -eo pipefail
stageDir=$(mktemp -d "$PWD/build-phase14-stage-c-policy.XXXXXXXX")
for key in ${!TASKCOMPASS_@} ${!MYSQL_@} ${!MARIADB_@}; do unset "$key"; done
unset MSYS2_ARG_CONV_EXCL MSYS2_ENV_CONV_EXCL
cmake -S . -B "$stageDir/build" -G Ninja -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON 2>&1 | tee "$stageDir/configure.log"
cmake --build "$stageDir/build" --parallel 2 --target TaskCompassMigrate TaskCompass Migration4Tests StorageSafetyTests WorkspaceCodecTests SchemaConstraintsTests QtTimeZoneRulesTests DailyWorkTests 2>&1 | tee "$stageDir/build.log"
# After correcting the missing direct include:
cmake --build "$stageDir/build" --parallel 2 --target TaskCompassMigrate TaskCompass Migration4Tests StorageSafetyTests WorkspaceCodecTests SchemaConstraintsTests QtTimeZoneRulesTests DailyWorkTests 2>&1 | tee "$stageDir/build-retest.log"
bash scripts/environment-report.sh --build-dir "$stageDir/build" --output-dir "$stageDir/environment" --context phase14-stage-c-policy-linux
ctest --test-dir "$stageDir/build" -R '^(Migration4Tests|DailyWorkTests|DatabaseSchemaTests|ReviewBackupTests|MigrationSqlPreview|StorageSafetyTests|WorkspaceCodecTests|SchemaConstraintsTests|QtTimeZoneRulesTests)$' --output-on-failure --output-log "$stageDir/ctest.log" --output-junit "$stageDir/ctest.xml"
"$stageDir/build/TaskCompassMigrate" --print-migration 4 > "$stageDir/004-preview.sql"
cmp migrations/mariadb/004_AllocationsAndPreferences.sql "$stageDir/004-preview.sql"
python3 docs/diagrams/GenerateDatabaseSchema.py --check
python3 build-phase14-stage-a.kS0AfwfB/check-stage-a-docs.py
git diff --check
```

### Approval Requested — revised protected native Stage C rehearsals

Approve execution of the [revised runbook](../phase1.4/NativeRehearsal.md#targets-and-requested-permissions)
on fresh CentOS Stream 9 MariaDB 10.5.29 and Windows MSYS2 UCRT64 MariaDB
13.0.2 fixtures, loopback ports 34140–34154 only. The requested scope includes
isolated provisioning and scoped accounts/grants, schema 3 synthetic
bootstrap, capture and independent restoration of checksummed backups, format
2 plan review, isolated 004, constraint and interruption probes, and
read-only compatibility and recovery verification. Use the revised expected
persisted-date outcomes in the runbook. Interruption can leave committed DDL.
Capture journal, physical shape and logical data, then preserve failed
fixtures and use the documented isolated restoration route, with separate
approval for any unexpected recovery. Development or user database work
remains outside this request. Both native runs remain NOT RUN. Stage C
acceptance is pending their results. No protected operation was performed.

## 2026-12-04 — Revised R12.2 acceptance and Linux rehearsal authorization

The owner accepted the revised R12.2 source and focused offline verification.
Stage C remains unaccepted and weighted accepted progress stays at 12%.
The owner approved the protected rehearsal sequence on native Linux only, at
loopback ports 34140–34154. The approval includes disposable fixture
provisioning, scoped accounts and grants, synthetic bootstrap, checked backup
and restoration, isolated 004, constraint/compatibility and interruption
probes. Unexpected results or identity differences stop the sequence.
Unexpected recovery and destructive operations need separate permission.
No Windows, development/user database, previous Phase 1.3 fixture,
system configuration, Stage D or Git publication action is authorized.

### Numbered Linux results

| Stage | Scope | Result |
| --- | --- | --- |
| 01 | Pin source and tools, verify versions and targets, compile and check focused offline prerequisites | PASS |
| 02 | Provision and verify private fixtures and scoped accounts | STOPPED at the first fixture, 34140; valid grants rejected by the verifier |
| 03 | Native schema 3 bootstrap and populated fixture seed | NOT RUN |
| 04 | Schema 3 backup, independent restore, plan and seal comparison | NOT RUN |
| 05 | Isolated migration 004 and verification | NOT RUN |
| 06 | Schema 4 backup/restore and schema 3 compatibility refusal | NOT RUN |
| 07 | Scoped permission and rollback-only constraint cases | NOT RUN |
| 08 | Invalid input and interrupted migration/publication cases | NOT RUN |

### Linux execution and evidence chronology

- Verified a clean `jb_20261204_ms1p4` at
  `3f9a635409929600859e7b81850fb2fbd884f004` and zero ahead/behind relative to
  the local tracking ref. Native CentOS Stream 9, UID 1000, MariaDB server,
  client and dump tools 10.5.29, Qt 6.10.3. An initial sandboxed listener
  inventory failed with `Cannot open netlink socket: Operation not permitted`;
  the escalated read-only inventory confirmed the approved ports free before
  any creation.
- Built the current migration and desktop binaries and a separate legacy
  migrator from a `git archive` of `228fb37ca2cca22bddaa16610185930e491e7581`.
  `QtTimeZoneRulesTests` and `MigrationSqlPreview` passed **2/2**. The native
  runner checked all four embedded SQL files byte for byte and logged the
  binary SHA-256 values. No unrelated regression ran.
- Created an owner-private evidence root
  `build-phase14-native-linux.061MET5D/` and, under it, one loopback server
  at `f/34140`. The isolated accounts used temporary credentials held only
  in process memory. No password or authentication hash was saved. Stage 02
  verified the migrator's selected database, authenticated account, port,
  exact datadir, version and modes. The next assertion stopped with
  `Unexpected grants on port 34140 for taskcompass_phase14_migrate.`
  No attempt was made to start the remaining 14 listeners.
- Used the existing UID/PID/config/listener guard and the exact fixture Unix
  socket for read-only diagnosis. Native MariaDB presents the account in
  backticks. The execution wrapper assumed single quotes and rejected the
  approved grants despite a matching privilege set and scope. Read-only
  inspection confirmed the exact migrator and reader grants from the runbook
  and zero objects in the rehearsal database. The diagnostic files redact
  authentication fields. The failed fixture remains running and preserved.
  No bootstrap, backup, migration, replay or unexpected recovery was attempted.
- Preserved the original `ExecuteLinux.py` and made an offline
  `ExecuteLinux.corrected.py` verifier that accepts both native identifier
  quote styles and compares complete privilege sets without regard to order.
  Its focused offline check passed for both recorded grant sets and both
  quote styles, including authentication redaction, and rejected ten
  mismatched or expanded grant cases. This correction has not been run on
  a database. No application SQL or migration source changed.
- Added the exact [native Windows preparation and execution
  handoff](../phase1.4/NativeRehearsal.md#native-windows-preparation-and-execution-handoff).
  Use it after Linux reconciliation and separate Windows authorization.

Exact initial build and prerequisite commands, from the repository root:

```bash
phase14Build="$PWD/build-phase14-native-linux.061MET5D"
git status --short --branch
git rev-parse HEAD
git rev-list --left-right --count HEAD...@{u}
/usr/sbin/mariadbd --no-defaults --version
/usr/bin/mariadb --no-defaults --version
/usr/sbin/ss -H -ltn 'sport >= :34140 and sport <= :34154'
git archive 228fb37ca2cca22bddaa16610185930e491e7581 | tar -x -C "$phase14Build/legacy-source"
cmake -S . -B "$phase14Build/build" -G Ninja -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON
cmake -S "$phase14Build/legacy-source" -B "$phase14Build/legacy-build" -G Ninja -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=OFF
cmake --build "$phase14Build/build" --parallel 2 --target TaskCompassMigrate TaskCompass QtTimeZoneRulesTests
cmake --build "$phase14Build/legacy-build" --parallel 2 --target TaskCompassMigrate
bash scripts/environment-report.sh --build-dir "$phase14Build/build" --output-dir "$phase14Build" --context phase14-native-linux-build
ctest --test-dir "$phase14Build/build" -R '^(QtTimeZoneRulesTests|MigrationSqlPreview)$' --output-on-failure --output-log "$phase14Build/native-prerequisites.log"
"$phase14Build/build/TaskCompassMigrate" --print-migration 4 > "$phase14Build/004-preview.sql"
cmp migrations/mariadb/004_AllocationsAndPreferences.sql "$phase14Build/004-preview.sql"
python3 "$phase14Build/ExecuteLinux.py"
python3 "$phase14Build/InspectGrants.py"
python3 build-phase14-stage-a.kS0AfwfB/check-stage-a-docs.py
git diff --check
```

The build logs, timestamped environment report and `01-evidence/` record the
native prerequisites. `commands.log` records invoked program arguments
without credentials. `02-evidence/` holds the read-only diagnosis and focused
grant-verifier retest. The server PID, config, datadir and logs remain under
`f/34140/`. The read-only diagnosis ran
`SHOW GRANTS FOR '<fixture account>'@'127.0.0.1'` for both accounts and checked
the isolated schema's metadata table count. No SQL was sent to a default
socket or another database.

### Approval Requested — isolated Linux recovery and retry

Approve a graceful shutdown of only the guarded private server
`build-phase14-native-linux.061MET5D/f/34140` on loopback port 34140. First
rerun the fixture's owner/config/PID/listener and socket-administrator
identity checks. Then use `SHUTDOWN` only through its explicit Unix socket.
Expect a clean shutdown and an empty listener inventory for the approved
ports. Keep the entire datadir, accounts and all evidence untouched.
After that, approve a fresh private root on the same approved range with
the corrected grant verifier and the already checked source/binaries.
Review source hashes before reuse. Stop on any mismatch or non-clean
shutdown; do not kill, repair, delete, overwrite or reset the failed server.
The risk is stopping the wrong process, controlled by the exact identity
and socket guard. The recovery preserves the original evidence and reruns
only the uncompleted native work. Windows remains separately gated.


## 2026-12-04 — Approved shutdown of isolated fixture 34140

The owner approved shutdown of the existing private 34140 fixture. This
approval covered shutdown only. From the repository root ran
`python3 build-phase14-native-linux.061MET5D/Shutdown34140.py` with native
socket access. The script verified the owner, PID, server configuration,
listener and Unix socket administrator identity, then issued `SHUTDOWN;`
through the fixture's explicit Unix socket. The server log recorded
`2026-12-04 22:23:36 0 [Note] /usr/sbin/mariadbd: Shutdown complete`.
Port 34140 had no listener and MariaDB removed its own PID and socket files.
The datadir, accounts and prior evidence remain preserved. Shutdown evidence
is under `build-phase14-native-linux.061MET5D/02-shutdown-evidence/`.

No fresh fixture was started and no rehearsal was retried. The retry portion
of the preceding approval request remains open. Stage C remains unaccepted
and weighted accepted progress is 12%.

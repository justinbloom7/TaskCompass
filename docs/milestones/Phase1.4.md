<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Milestone 1.4 — Dates, Scheduling, Filtering and Task Presentation

Terminology note: this milestone document and earlier execution records were
written before the repository-wide hierarchy was adopted. Their historical
“Phase 1.4” labels identify Milestone 1.4, and their numbered “Stage 01–08”
labels identify current Steps 1–8 within Stage C. Existing evidence paths,
checkpoints and command names retain their original spelling.

## Current status

**Stages A–G are formally accepted; accepted weighted progress is 65%. Stage F
Steps 1–6 are COMPLETE / ACCEPTED WITH DOCUMENTED VALIDATION DEFERRALS. Focused
Linux validation passed. The approved native Linux attempt remains an original
FAIL (exit 1), and a separate offline reconciliation PASS was formally
accepted from sealed evidence. Preserve both records and all fixture data.
Stage G Steps 1–5 are COMPLETE / ACCEPTED. Focused Linux workload validation
passed; T08.01–T08.16 and T08.18–T08.19 are PASS. D-09 is RESOLVED. T08.17
and T08.20 remain DEFERRED to Stage J.**
Stage E Steps 1–7 are COMPLETE / ACCEPTED. Linux native validation passed;
Windows validation passed 7/7, with Step 7 accepted by documented offline
reconciliation of the original native probe attempt. Its separate PASS
checkpoint and original failed evidence are both preserved.
Linux and Windows Stage C Steps 1–8 passed; the supplemental Linux Step 7
reader DDL denial probe also passed. The formal acceptance and all earlier
failures/recovery history are recorded at the end of this document. Stage E is
formally accepted. Stage F remains accepted with its documented R07/T07
validation deferrals; its original native FAIL and separate offline
reconciliation PASS are preserved. Stage G is formally accepted at 65% total
accepted progress. Stage H implementation and focused Linux validation are
underway following owner approval. H-01–H-11 remain NOT RUN. The fixture target
and minimum runtime grants are reconciled; the account setup runner and GUI
session procedure passed focused offline review. Account setup awaits separate
owner approval, and GUI execution will require a later approval. Later-stage
Windows validation remains on the approved schedule.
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
routine stages, with consolidated automated native Linux/Windows validation at
Stage E as approved below. A, C, E, H, J, K and L have
owner checkpoints. B, D, F, G and I have no extra conversational checkpoint
when automated tests pass and protected operations or material questions are
absent. Protected operations require their own explicit approval.

| Stage | Weight | Scope and dependencies | Exit evidence | Status |
| --- | ---: | --- | --- | --- |
| A | 3% | Freeze repository-based scope, traceability, evidence and decisions | Fresh build/offline baseline, documentation, approval | Accepted |
| B | 9% | R01–R02, R03.3–R03.4. Shared calendar, deadline and effective date/time calculations | Deterministic T01/T02/T03 | Accepted |
| C | 13% | R03, R06.3, R07 persistence, R12. Schema 4, 004, manifests, diagrams and isolated migration fixtures | T03/T12/T13, Linux and Windows native MariaDB, schema acceptance | Accepted 2026-12-09; Linux and Windows Steps 1–8 PASS; supplemental Linux Step 7 DDL probe PASS |
| D | 10% | R03. Allocation domain, persistence, workspace, initial creation and invariants on B/C | Focused Linux T03 and approved native Linux adapter probe; formal owner acceptance | COMPLETE / ACCEPTED 2026-12-09 |
| E | 17% | R02.3, R04–R06 on D. Allocation lifecycle, rescheduling, Done for Now, completion/reopening, Missed, undo/redo and transaction safety. Historical labels E1–E7 are mapped to Stage E Steps 1–7 in the plan below. | Focused Linux development checks and consolidated automated native Linux/Windows validation | COMPLETE / ACCEPTED 2026-12-11; Linux PASS; Windows PASS 7/7; Step 7 offline reconciliation PASS |
| F | 8% | R07 on C. Users, scopes, repositories, planning, revisions and authoritative import | Focused T07 | COMPLETE / ACCEPTED 2026-12-14 with documented validation deferrals; native attempt FAIL preserved and separate offline reconciliation PASS accepted |
| G | 5% | R08 on B/D/E/F. Shared workload and capacity service | Focused T08 | COMPLETE / ACCEPTED 2026-12-14; focused Linux PASS |
| H | 10% | R01–R05, R07, R09 on core and preferences. Unified model, editors and actions | Focused automation, proposed Linux H-01–H-11, core desktop acceptance | Plan proposed; implementation not authorized |
| I | 8% | R10 on H. Date and other filters, typed/grouped sort and manual movement | Focused T10; manual at J | NOT RUN |
| J | 7% | R07, R08, R11 on G/H/I. Layout, appearance and workload summary | Desktop regression T07–T11 and J-01–J-12 on Linux and Windows, desktop acceptance | NOT RUN |
| K | 7% | All requirements, including native integrated checks, cross-device preferences, isolated migration and recovery | Full applicable native regression, K-01–K-10 both platforms, recovery, formal acceptance | NOT RUN |
| L | 3% | R12.6 and applicable preservation/persistence after K | Per-target protected approvals, verified migration/restore/smoke, L-01–L-06 both platforms, final acceptance | NOT RUN |
| **Total** | **100%** | Accepted stage weights alone advance acceptance progress | | **65% accepted** |

## Decision register

| ID | Repository baseline or open case | Approved direction and next review |
| --- | --- | --- |
| D-01 | Task/TaskContext hold context, priority, manual rank. The desktop derives Allocated from a due date; earlier model/roadmap mention PlanningPeriod and different ordering. | Approved supersession R03/R10. Move authority to Allocation and keep one unified model. No PlanningPeriod dependency. Update schema gates in C/D/H. |
| D-02 | Schema 3 Done for Today clears consumable dates or advances repeatable dates and writes audit only. It can be a no-op. WorkspaceCodec persists scheduledOn date/zone/capturedAt, changed fields, and compensation/reapply links; no disposition table. | R04/R05 supersede ongoing behavior. The [approved R12.2 correction](#2026-12-04--approved-r122-policy-correction) makes the currently persisted due date authoritative for the initial allocation. Receipt evidence stays preserved and independently validated. |
| D-03 | Calendar zone is device-local QSettings, with system-zone fallback. Schema 3 has no portable authoritative zone, stable user or shared preferences. | Establish approved authoritative zone/input and deterministic migration day for C/L before transformation. Resolve missing/conflicting settings explicitly. F defines scoped preferences and opt-in import. No automatic first-device overwrite. |
| D-04 | Native Qt baseline differs by platform and existing TaskCore has no Qt link. Current CMake requires Qt 6.2, while the build uses newer packages. | B must choose a compatible UI-independent zone boundary and verify DST rules with supported versions. Obtain approval before a material dependency or minimum-version change. |
| D-05 | Current journal/shape logic and workspace codecs are version-specific, and existing 003 execution has isolated-target guards. | C extends reviewed paths for 004 and keeps 001–003 intact. Verify both version refusals and SQL enforcement, design constraint-safe patch sequencing for validated whole-state changes and preserve legacy receipts. Existing guarded operators confer no authority for 004. |
| D-06 | Missed history edge cases lack a schema 3 precedent, including whether previously resolved or later removed commitments qualify during offline catch-up and how command-induced transitions interact with newer automatic revisions. | Stage E Steps 5 and 6 must review exact historical transition/undo preconditions before coding. Ask for clarification if the approved lifecycle and evidence leave an ambiguous outcome. Never reverse resolved history automatically. |
| D-07 | Existing storage has no completed allocation source or frozen planning dates for legacy rows. The current work model also reserves one live quick marker per task/day. | C must design a deterministic representative using available evidence, allow unknown dates without inventing events and preserve legacy records. E must support work per selected allocation without treating a legacy quick-marker rule as a limit on distinct allocation actions. |
| D-08 | Replacement eligibility versus duplicate commitments and phantom Unallocated work. | **Resolved by owner clarification on 2026-12-09.** Reuse eligible same-Task Unallocated rows across prior Contexts with the deterministic preference order below; preserve other commitments and reject conflicts. |
| D-09 | How historical explicit/implicit workload classification survives when a planned date is absent. | **Resolved in Stage G, 2026-12-14:** schema 4 persists `resolvedDateSource` (`explicit`, `implicit`, `none`, `unknown`) alongside `resolvedEffectiveDate`. Use the stored source for Satisfied/Missed history; only rows with a matching frozen date and explicit/implicit source enter a selected-day workload. `none`/`unknown` rows have no frozen date and are excluded. Ongoing Allocated rows use `scheduledDate` for explicit source, otherwise implicit source, with Effective Date rules determining whether they belong to the selected day. No dates or source values are inferred for date-less history; no schema change is needed. |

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
| Actual COMMIT acknowledgement loss | Stage E Step 6 / Stage K must cover new uncertain-commit handling. Retained Phase 1.3 evidence does not prove a real lost response. Use isolated fault evidence. |
| Simultaneous lock contention | Review as part of Stage E Step 6 / Stage K native concurrency, preserving existing lease and bounded-failure behavior. Sequential revision checks are distinct evidence. |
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

## 2026-12-04 — Approved Linux Stage 02 retry and native stop at Stage 05

The owner approved retrying Stage 02 in a fresh private root and proceeding
through 03–08 on success, with 34140–34154 as the only native targets.
The approval retains the stop condition on unexpected failures and excludes
destructive recovery, Windows, development/user databases and publication.

### Consolidated Linux outcomes

| Stage | Result | Evidence |
| --- | --- | --- |
| 01 | PASS, retained | Prior build/check results reused. The retry rechecked the exact binaries, port availability, native version, owner-private root and source equivalence. |
| 02 | PASS | All 15 targets authenticated with their exact schema-specific grants. The corrected verifier accepted MariaDB backtick quoting and unordered privileges. |
| 03 | PASS | 001–003 and independent schema 3 verification on 34140 and 34142. Synthetic rows loaded only on 34142. |
| 04 | PASS | Both backups captured, hashed, independently restored on 34141 and 34143, verified and sealed. Format 2 source/restored plans agreed apart from port. |
| 05 | FAIL, stopped | Empty-source 004 on 34140 rejected DDL 3 with MariaDB error 1901. No populated 004 invocation. |
| 06 | NOT RUN | Schema 4 restoration and legacy refusal. |
| 07 | NOT RUN | Rollback-only constraint and scoped permission probes. |
| 08 | NOT RUN | Invalid-source and interruption probes. |

### Commands and retained evidence

- The clean retry checkout was `c20897bcec114fbadfa2b034c7450f9e3bd63ef4`.
  `git diff --name-status 3f9a635409929600859e7b81850fb2fbd884f004 HEAD`
  showed changes only in this milestone and NativeRehearsal.md. The two
  retained native binaries matched their Stage 01 SHA-256 records. The
  retry did not recompile or repeat the Stage 01 tests. It reran native
  MariaDB tool version checks and confirmed no listeners on every approved
  port, including 34140, before creating fixtures.
- Allocated `build-phase14-linux-retry.GD0hkkvZ/` with
  `mktemp -d "$PWD/build-phase14-linux-retry.XXXXXXXX"` and invoked
  `python3 build-phase14-linux-retry.GD0hkkvZ/ExecuteRetry.py` with native
  socket/process permissions. The execution log `commands.log` contains
  exact program arguments without credentials and the numbered boundaries.
  Each operation's input and captured results are under the stage evidence
  directory. The original run and shutdown evidence remain under
  `build-phase14-native-linux.061MET5D/`. The retry uses new process-memory-only
  fixture credentials.
- Native version, authenticated identity, socket/datadir ownership,
  independent port isolation and scoped grants are retained under
  `f/<port>/`. The Stage 02 environment report identifies saved
  authenticated metadata for MariaDB 10.5.29, Qt 6.10.3 and CentOS Stream 9.
  The Stage 03 native logs include successful schema 2 and 3 verification on
  both sources. Stage 04 verified the empty plan and the populated
  persisted-date dispositions under R12.2, including the advanced repeatables
  and the cleared consumable. SQL backup hashes and plan/digest bindings are
  in `04-evidence/`. The empty backup SHA-256 is
  `7a279d8634280857626a3a2bdb8f017b5c8d25498acfd9a167d1728ad24ef66e`; the
  populated backup SHA-256 is
  `f44a3aa7444364451e41c4bf2685effc9fe78401f97efc804251a1072b1fb845`.
- The first 004 invocation exited 1 with
  `004 DDL 3 failed (MariaDB code 1901). Preserve and inspect.`
  DDL 3 is `CREATE TABLE Allocation`. Local
  `/usr/bin/perror 1901` identifies
  `ER_GENERATED_COLUMN_FUNCTION_IS_NOT_ALLOWED`; the runner reports only
  the numeric code, so the rejected expression is **unconfirmed**.
  MariaDB documents restrictions on indexed generated expressions that
  vary with SQL mode. That is a diagnostic lead, not evidence of the
  exact cause. [MariaDB generated-column reference](https://mariadb.com/docs/server/reference/sql-statements/data-definition/create/generated-columns)
- Ran `python3 build-phase14-linux-retry.GD0hkkvZ/InspectStop05.py` with
  native socket permissions. The read-only diagnosis recorded actual journal
  rows, published versions, table names and expanded-column presence on
  34140–34143 under `05-readonly-diagnosis/`. Port 34140 has attempt 4
  `failed`, last completed step 3 and no published schema 4. Both earlier
  ALTER TABLEs persisted, adding Task timed fields and Context capacity.
  Allocation does not exist. There was no data transformation or retirement.
  Ports 34141, 34142 and 34143 retain schema 3 tables and metadata without
  a version 4 attempt. No failed operation was replayed. No fix, shutdown,
  reset, grant change or recovery was executed after the stop.

### Approval Requested — isolated diagnostic replay on a fresh 34144 fixture

Approve a separately staged diagnosis to capture the full native error from
the third DDL statement without changing 34140 or its sealed backups:

1. Verify the current empty 34144 fixture's identity and graceful-stop only
   that guarded server through its Unix socket. Preserve its data and logs.
2. Provision one replacement private instance on the now-free 34144 port
   with the same reviewed scoped accounts. Verify the server, identity,
   grants and empty catalog. Restore the sealed empty schema 3 backup from
   Stage 04 and verify its checksum, schema and logical source data.
3. Submit the unchanged first three 004 DDL statements from the pinned
   migration to that clone through the scoped migrator, with native SQL
   error details captured. Stop at the first failure and preserve
   diagnostics. Do not publish schema 4 or run the remaining migration.

This uses the reviewed backup and dedicated fixture privileges. The
diagnostic DDL may leave a partial clone through implicit commits.
Existing attempted and verified fixtures, including 34140–34143, stay
untouched. Any resulting source correction will receive focused offline
verification before separate review of the native resume/recovery procedure.
The native Windows [preparation and execution handoff](../phase1.4/NativeRehearsal.md#native-windows-preparation-and-execution-handoff)
remains pending Linux completion and separate Windows authorization.
Stage C acceptance requires completed Linux 05–08, native Windows results,
and formal owner acceptance. Accepted weighted progress remains 12%.

## 2026-12-04 — Approved diagnostic replay on isolated 34144

The owner approved the separate diagnostic replay on a fresh 34144 fixture.
Ran `python3 build-phase14-diag34144.ws6S9LAv/Diagnose.py` with native socket
permissions. Verified the original empty 34144 server's owner, configuration,
listener, authenticated identity and catalog before graceful shutdown. Its
datadir and logs remain intact. Provisioned a fresh private instance on the
now-free port and verified MariaDB 10.5.29, loopback, native process identity,
strict SQL modes, scoped grants and the empty replacement catalog. The
runner used temporary process-memory-only fixture credentials.

The sealed schema 3 backup from empty source 34140 matched SHA-256
`7a279d8634280857626a3a2bdb8f017b5c8d25498acfd9a167d1728ad24ef66e`.
Restoration into the replacement passed native schema 3 verification. Its
format 2 review plan matched the original sealed plan with only port changed.
The pinned 004 SQL matched SHA-256
`8f731724656483a4b526ce43c7e6bcf7754be79905a5ca944bd5d678ee528242`.

The scoped migrator submitted the three exact SQL statements separately
through `mariadb --batch --raw --binary-mode --show-warnings`. The Task
and Context ALTER statements exited 0. CREATE TABLE Allocation exited 1:

```text
Error (Code 1901): Function or expression 'case when `contextId` is null then '' else rtrim(`contextId`) end' cannot be used in the GENERATED ALWAYS AS clause of `normalizedContextId`
Warning (Code 1105): Expression depends on the @@sql_mode value PAD_CHAR_TO_FULL_LENGTH
```

The diagnostic replay confirmed the exact rejected expression. The native
compatibility defect is in the indexed generated normalization of the
nullable context key. The approved uniqueness semantics and strict SQL mode
remain required. A source correction should make the entire key expression
independent of CHAR padding and retain a reserved NULL-context key. It will
need focused offline verification and a separate native rerun under both
padding modes before claiming compatibility.

The runner stopped at DDL 3. It left the diagnostic clone and its
two successful DDL changes intact. This replay used direct SQL and did
not reserve a migration journal row or publish schema 4. Evidence is under
`build-phase14-diag34144.ws6S9LAv/`, including the predecessor and
replacement identities, restore/plan results, exact submitted SQL,
`ddl-3.out` warnings and `ddl-3.err`. No other fixture was changed.
No corrected SQL or further native operation was attempted. Stage C
remains unaccepted at 12% weighted accepted progress.

## 2026-12-04 — Source correction for MariaDB error 1901

Changed the 004 generated context key to
`RTRIM(COALESCE(contextId, ''))`. Trimming now applies to the complete
nullable expression, addressing the native padding-mode diagnostic.
NULL still maps to the reserved empty context token, a non-NULL context
retains its canonical UUID, and the unique index, foreign keys and strict
mode requirements are unchanged. This source correction does not establish
native compatibility until rehearsed. The corrected 004 SHA-256 is
`febad296f8eb1ea871c9a7602cfe954d44952b5b8e0d8335989c911f620353ba`.
The prior SQL, attempt checksum and failed fixture evidence remain recorded.
Any new migration must use a fresh verified schema 3 target and regenerated
plan/seal carrying the corrected checksum.

Regenerated Schema4Manifest.json and the Mermaid/SVG schema references.
The initial sandboxed renderer failed with Chromium
`shutdown: Operation not permitted (1)`. The approved native renderer
succeeded without disabling browser sandboxing. Compared the regenerated
SVG's viewBox, entity labels and positions, and relationship path geometry
with the previously visually inspected SVG. All matched. The structural
checker confirmed 16 tables, 172 columns, 38 FKs and two logical links.
Updated DatabaseSchemaTests to assert the complete trim expression and
retain its uniqueness/sentinel checks.

Commands from the repository root:

```bash
python3 docs/diagrams/GenerateDatabaseSchema.py
buildDir="$PWD/build-phase14-stage-c-policy.7pkfXkQj/build"
fixDir="$PWD/build-phase14-padding-fix.hjxvrCSr"
cmake --build "$buildDir" --parallel 2 --target TaskCompassMigrate Migration4Tests
bash scripts/environment-report.sh --build-dir "$buildDir" --output-dir "$fixDir" --context phase14-padding-fix
ctest --test-dir "$buildDir" -R '^(DatabaseSchemaTests|Migration4Tests|MigrationSqlPreview)$' --output-on-failure --output-log "$fixDir/ctest.log" --output-junit "$fixDir/ctest.xml"
"$buildDir/TaskCompassMigrate" --print-migration 4 > "$fixDir/004-preview.sql"
cmp migrations/mariadb/004_AllocationsAndPreferences.sql "$fixDir/004-preview.sql"
python3 docs/diagrams/GenerateDatabaseSchema.py --check
python3 build-phase14-stage-a.kS0AfwfB/check-stage-a-docs.py
git diff --check
```

Build and all **3/3 focused tests passed**. Embedded 004 matched source
byte for byte. Build, test and environment evidence is in
`build-phase14-padding-fix.hjxvrCSr/`. Neither failure fixture was altered.
No native database operation was run for this correction. Stage 05 remains
failed at the historical revision, Windows remains NOT RUN, and weighted
accepted progress remains 12%.

### Approval Requested — focused native verification of corrected DDL

Approve a targeted verification on fresh private replacements at Linux
loopback ports 34144 and 34145. First verify and gracefully stop only the
currently designated diagnostic server on 34144 and the empty reserved
server on 34145, through their individually guarded local sockets. Retain
both datadirs and all evidence. Provision replacements with the reviewed
fixture roles, restore the sealed empty schema 3 backup, and verify logical
equality. Submit corrected DDL 1–3 under the normal strict session on one
clone and the same strict modes plus PAD_CHAR_TO_FULL_LENGTH on the other.
Check the generated key for NULL and valid UUID inputs and duplicate
rejection in rollback-scoped synthetic probes. Stop on first unexpected
result and retain the state. MariaDB DDL may commit implicitly. This request
covers no production migration, journal replay, schema 4 publication or
change to either preserved failed fixture. Full Stage 05–08 recovery and
Windows execution remain separate.

## 2026-12-04 — Approved two-mode test stopped at normal-mode DDL 3

The owner approved focused native verification on fresh loopback fixtures
34144 and 34145, with and without PAD_CHAR_TO_FULL_LENGTH. Ran
`python3 build-phase14-pad-native.GLYzvmu1/Check.py` with native socket
permissions. The harness verified the corrected embedded 004 against source
and the sealed empty schema 3 backup against its recorded SHA-256. It
authenticated the old diagnostic fixture on 34144 and used its guarded Unix
socket for graceful shutdown. The predecessor log recorded
`2026-12-04 22:49:45 0 [Note] /usr/sbin/mariadbd: Shutdown complete`.
The predecessor datadir and diagnostics remain preserved.

Provisioned the fresh 34144 instance under
`build-phase14-pad-native.GLYzvmu1/f/34144/`. Verified the process identity,
strict modes, scoped grants, and empty catalog. Restored the checked
schema 3 backup using the scoped migrator. Native schema 3 verification
and logical plan comparison passed. The old plan checksum was retained as
historical evidence; the fresh plan binds the corrected 004 checksum.

DDL 1 and 2 passed under
`STRICT_ALL_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION`.
DDL 3 rejected the **corrected expression**:

```text
Error (Code 1901): Function or expression 'rtrim(coalesce(`contextId`,''))' cannot be used in the GENERATED ALWAYS AS clause of `normalizedContextId`
Warning (Code 1105): Expression depends on the @@sql_mode value PAD_CHAR_TO_FULL_LENGTH
```

The runner stopped at this unexpected failure. The 34144 replacement remains
partial after the two ALTER statements. No journal or schema 4 version was
published. The existing 34145 fixture was untouched and its padding-enabled
test is NOT RUN. Neither rollback probe ran. The original failed 34140
fixture and sealed backups were untouched. The inputs, outputs and identities
are in `build-phase14-pad-native.GLYzvmu1/34144/`, including
`ddl-3.sql`, `ddl-3.out` and `ddl-3.err`.

The outer-trim correction failed native verification. A further SQL design
review and a separately approved native check are required. Stage C remains
unaccepted at 12% weighted accepted progress.

## 2026-12-04 — Stage C stabilization and safe checkpoint

The user paused Linux native work. The runner was already stopped before
another DDL or fixture operation. Stabilization performed source and offline
checks and one OS listener inventory. It issued no SQL, stopped no server,
and provisioned or changed no fixture. The only accepted stage weight is 12%.

### Status and valid evidence

| Linux stage | Status at pause | Valid evidence or remaining condition |
| --- | --- | --- |
| 01 | PASS retained | Clean baseline pin, compiler/Qt, native versions, binary/embedded SQL hashes and 2/2 prerequisites. Re-hash the new source and binary before use; no unrelated rebuild or retest. |
| 02 | PASS on retry | Exact identities/grants on all 15 original retry targets. A valid historical result, scoped to those instances; replacement targets require their own checks. |
| 03 | PASS | Native migrations 001–003 on empty and populated sources, synthetic seed only on 34142. Inputs and legacy migration SQL unchanged. |
| 04 | PASS | Both raw schema 3 dumps, hashes, independent restore and logical equality remain valid. New 004 checksum requires newly generated plans and seals. Preserve old plans/seals as evidence. |
| 05 | FAIL, paused | Original 004 on 34140 stopped at DDL 3. Both subsequent direct diagnostic candidates stopped at DDL 3. Populated 004 never ran. New candidate is offline-tested only. |
| 06 | NOT RUN | Requires verified and published schema 4 and a checked backup. |
| 07 | NOT RUN | Requires a verified schema 4 constraint clone and rollback-only probes. |
| 08 | NOT RUN | Requires verified schema 3 backups, corrected binary, and independent fault/invalid-source clones. |

### Failure and defect register

| Failure or defect | Classification | Confirmed cause and correction |
| --- | --- | --- |
| Stage A baseline schema generator test (historical carry-in) | Test infrastructure defect | Checked-in Markdown status text and generator text diverged. Corrected generator wording and targeted retest passed. |
| Stage C Mermaid browser start inside workspace sandbox, including padding-fix render | Environment or permission issue | Browser failed to start inside the sandbox, including a reported `shutdown: Operation not permitted`. Native rendering under explicit tool approval passed with browser sandboxing enabled. |
| Stage C early diagram structural test | Incorrect test expectation | The old unsupported-syntax test expected every DROP COLUMN to fail. 004 requires reviewed retirement. Invalid columns and unsupported statements still fail. |
| Stage C schema diagram nullability and relationship rendering review | Test infrastructure defect | The generator interpreted `IS NOT NULL` inside a generated expression as declaration nullability and omitted PK-backed one-to-one cardinality. Corrected both and retained explicit assertions. |
| Initial Stage C WorkspaceCodecTests failure | Incorrect test expectation | Version 4 was treated as unsupported after its preview was added. Switched the unsupported-version case to 5 and added target guards for 4. |
| First R12.2 correction build | Migration implementation defect | Replacing the audit reducer removed the transitive declaration of isUuid and validWorkDate. Added direct Task.h include. Targeted rebuild passed. |
| First Linux listener inventory | Environment or permission issue | Sandbox denied netlink. Native read-only ss succeeded. |
| First Linux Stage 02 stop | Test infrastructure defect | Wrapper assumed single-quoted account names. MariaDB used backticks. Both grants and the empty schema were verified read-only. Corrected verifier passed its offline checks and native Stage 02 retry. No provisioning defect was confirmed. |
| Native 004 DDL 3 on 34140; raw reproduction on first replacement 34144 | Native MariaDB compatibility issue; migration implementation defect; partial DDL recovery state | 34144 reproduced MariaDB 1901/1105 and identified the generated context CASE expression as dependent on PAD_CHAR_TO_FULL_LENGTH. Allocation was absent after both failures. 34140 retains failed attempt 4 at step 3 and physical Task/Context expansion. No data loss or corruption was observed. |
| Outer-trim DDL retest on second replacement 34144 | Native MariaDB compatibility issue; migration implementation defect; partial DDL recovery state | MariaDB identified `RTRIM(COALESCE(contextId,''))` with the same 1901/1105 in the ordinary strict session. The outer trim hypothesis was disproved. The run stopped before the padding-enabled 34145 leg or rollback probes. |

MariaDB's SQL-mode dependency analysis rejected both expressions. It has
not established that a more elaborate CHAR cast or padding expression
would work. The candidate now avoids that dependency entirely. The similar
preference scope expression was a compatibility risk identified by inspection,
not a reported native failure.

### Existing fixtures and evidence

Native OS command `/usr/sbin/ss -H -ltnp 'sport >= :34140 and sport <= :34154'`
reported all 15 ports listening individually on `127.0.0.1`. Fixture
states below come from the last guarded diagnostics and execution records;
no fresh SQL inspection was needed or authorized.

| Current instances | State and owner-private evidence |
| --- | --- |
| 34140 (PID 112035) | `build-phase14-linux-retry.GD0hkkvZ/f/34140`. Failed 004, step 3, schema 3 published only, timed/capacity expansion physically present. |
| 34141 / 34142 / 34143 (112173 / 112281 / 112410) | Same retry root. Verified empty schema 3 restore, populated schema 3 source, populated schema 3 restore respectively. Neither populated fixture was migrated. |
| 34144 (115308) | `build-phase14-pad-native.GLYzvmu1/f/34144`. Latest direct DDL probe, partial Task/Context expansion. No attempt 4 reservation or version publication. Stopped at corrected DDL 3. |
| 34145–34154 | Retry root. PIDs in port order: 112644, 112759, 112887, 113035, 113186, 113313, 113458, 113592, 113710, 113848. Reserved empty instances as last observed; 34153 is the isolated legacy-name compatibility control. |
| Retired predecessors | `build-phase14-native-linux.061MET5D/f/34140`, `build-phase14-linux-retry.GD0hkkvZ/f/34144` and `build-phase14-diag34144.ws6S9LAv/f/34144` have preserved datadirs and shutdown evidence. |

Retain both schema 3 backups and restore evidence in
`build-phase14-linux-retry.GD0hkkvZ/04-evidence/`. Preserve original journal
and physical inspection in `05-readonly-diagnosis/`. Preserve both raw
DDL 3 error reports in the diagnostic roots and all logs under the original
wrapper. Existing TCP account passwords were intentionally held only in the
exited runner processes. Their grants and identity evidence are retained,
but later protected actions cannot assume those credentials remain available.

### Proactive review and implemented corrections

- **Generated keys.** Replaced fragile generated CHAR values with numeric
  eligibility flags. For an ongoing allocation with a context, the unique
  key uses the actual context FK and the normalized day (zero for absent
  date). The second index puts contextless ongoing allocations in one
  dataset/task/day group. Inactive rows carry NULL flags and do not block
  later commitments. Context identity is still constrained by the canonical
  Context FK. The three preference scopes now each have their own unique
  index, with numeric flags excluding tombstones. No generated expression
  must return a string derived from a CHAR column. This preserves the
  approved duplicate rules. Both padding modes and native case coverage
  are still required. Historical date/source and lifecycle constraints
  have not changed.
- **Server and grants.** Promoted exact grant parsing into
  `scripts/phase14/ProvisionFixture.py`. Accept both observed account quote
  forms, compare ordered-normalized privilege lists, require the exact
  principal and schema and reject unexpected global grants or grant option.
  Persist only non-secret scope evidence. The Stage C helper rejects ports
  outside 34140–34154. Existing PID/owner/config/executable/listener guards
  and per-connection database/account/version rechecks remain required.
- **Probe handling.** `Schema4ProbePlan.py` and the runbook now require exact
  successful result rows, or exit 1 plus the expected MariaDB error. Duplicate
  probes also verify the relevant index name. The deadline SELECT explicitly
  formats time; the comparator accepts CRLF only for the result protocol and
  leaves raw captured files untouched. Added duplicate coverage for non-NULL
  contexts, dataset preferences and application preferences. A guard failure,
  timeout, different index or empty successful query cannot pass. Native
  cases remain transaction-scoped, without --force, and require before/after
  ordered-data comparison. Do not reuse archived runners that expect the old
  key names or merely match a prefix of a deadline result.
- **Diagnostics.** The reviewed DDL path now attempts to capture MariaDB
  warnings 1901 and 1105 immediately from the connection that executed the
  failing statement. This avoids an otherwise unnecessary diagnostic clone
  when the server provides its cause. Output is bounded. The change neither
  retries SQL nor changes the commit/journal rules.
- **Backup and replay.** Existing successful schema 3 dumps used no DROP-table
  output and were verified by independent native restoration and logical
  comparison. Keep exact raw hashes. Under the candidate checksum, generate
  fresh source and independent restored plans before sealing. Never patch
  the port or checksum in old plan bytes. Before each restore verify a truly
  empty private catalog, exact PID/datadir and authenticated account, then
  verify shape and ordered logical state. Stage 06 compatibility must fail
  on the legacy history check after successful authentication. An auth
  failure is not a compatibility pass.
- **Journal and evidence.** Reviewed unchanged DDL order and checkpoint
  sequencing: reservation step 1, expansion steps 2–10, transformed data
  plus journal commit at step 11, validation step 12, retirement 13–14,
  prepublication fault 15, committed-publication fault 16 and pre-transform
  commit fault 17. Negative checkpoints occur after DDL and before journal
  advancement. Capture catalog and rows, not just a step counter. Process
  exits, SQL errors, and failure on a wrong condition are distinguished.
  Evidence directories must be fresh, private and exclusive. For a failed
  attempt, inspect then preserve; no replay or version repair. For expected
  refusals compare before/after evidence. Derive expected seed counts from
  the sealed plan rather than assuming a fixed workspace size.

### Focused offline evidence

Linux build passed. **6/6** focused CTest cases passed in 0.29 seconds.
The embedded migration matches source byte for byte. The migration
checksum is `0dc7a20e581e7cc4109c3562d3b06d9e4ceea60fc2b51dbe4d861bcf749fc5d0`.
The cumulative manifest and diagram validate 16 tables, 173 columns,
38 FKs and two logical links. Visually inspected the full diagram in
Chromium. The viewBox is about 6,930 × 3,387; browser zoom remains useful
for individual columns. The browser capture is `schema-overview.png`.
A complete regression was not repeated. Evidence is in
`build-phase14-stabilization.BpDzA5MM/`.

```bash
buildDir="$PWD/build-phase14-stage-c-policy.7pkfXkQj/build"
stabDir="$PWD/build-phase14-stabilization.BpDzA5MM"
python3 tests/Phase14RehearsalChecks.py
python3 docs/diagrams/GenerateDatabaseSchema.py --manifest-only
python3 docs/diagrams/GenerateDatabaseSchema.py
cmake --build "$buildDir" --parallel 2 --target TaskCompassMigrate Migration4Tests WorkspaceCodecTests
bash scripts/environment-report.sh --build-dir "$buildDir" --output-dir "$stabDir" --context phase14-stage-c-stabilization
ctest --test-dir "$buildDir" -R '^(DatabaseSchemaTests|Migration4Tests|MigrationSqlPreview|WorkspaceCodecTests|Phase14RehearsalChecks|ReviewBackupTests)$' --output-on-failure --output-log "$stabDir/ctest.log" --output-junit "$stabDir/ctest.xml"
"$buildDir/TaskCompassMigrate" --print-migration 4 > "$stabDir/004-preview.sql"
cmp migrations/mariadb/004_AllocationsAndPreferences.sql "$stabDir/004-preview.sql"
python3 docs/diagrams/GenerateDatabaseSchema.py --check
python3 build-phase14-stage-a.kS0AfwfB/check-stage-a-docs.py
git diff --check
```

### Earliest safe resume and consolidated approval request

The earliest native checkpoint is a **focused DDL/probe gate before resuming
Stage 05**. Preserve 01–04 and the previous failures. No routine stage
between these steps needs another approval if the expected checks pass.
Approve the following bounded Linux actions as one package:

1. Recheck the reviewed source, embedded SQL, binary hashes, installed
   MariaDB 10.5.29 and private root. Verify and gracefully stop only the
   guarded existing 34144 and 34145 instances. Preserve the complete old
   datadirs. Provision fresh scoped replacements on those ports. Restore
   the sealed empty schema 3 dump onto both and verify the restored logical
   source. Run the corrected structural expansion DDL on one in normal
   strict mode and on the other with PAD_CHAR_TO_FULL_LENGTH, then run
   rollback-only generated-key/duplicate and preference-scope tests.
   Do not publish schema 4 on these diagnostic copies. This isolates the
   compatibility question before any full 004.
2. On success, resume Stage 05 using fresh replacements on 34140 and 34142
   as sources and 34141 and 34143 as independent controls. Gracefully stop
   only the individually verified old processes occupying these ports and
   preserve them. Reuse the exact old dumps, skip 001–003 bootstrap and
   reseeding, and verify the restored projection. Generate and seal fresh
   candidate plans then apply 004 to the two source clones. Verify version,
   full preservation and repeat-apply refusal. A recovered source is a new
   instance, never a modification of a failed datadir.
3. Continue Stages 06–08 only on verified success. Where an existing
   process occupies an approved target port or its prior credentials are
   unavailable, use the same graceful identity-checked replacement
   procedure. Replace the temporary 34144 and 34145 diagnostic clones
   at their scheduled roles, and use 34146–34154 for the already documented
   fault, compatibility, invalid-input and constraint roles. Restore
   checked backups only on empty replacements. Run the stabilized
   probe-result checks and retain actual per-checkpoint evidence.
   Run all remaining acceptance-relevant native checks, including the
   committed-publication control.

The planned stop, provisioning, scoped account/grant and restore operations
above require this explicit approval. Within the approved sequence,
recomputing a read-only plan, verifying a restore or advancing to the next
successful stage is routine. Any new unexpected error, uncertain commit,
identity mismatch, occupied foreign port, destructive action, or change in
scope stops the sequence. Leave existing directories intact, retain
partial and completed evidence, and request approval for any unforeseen
recovery. This approval does not cover Windows, a development/user database,
Stage D, package changes or Git publication.

## 2026-12-04 — Consolidated native Linux resume complete

The owner accepted the stabilization review and numeric-key implementation
for native verification and explicitly approved the guarded replacements,
two-mode focused gate, and incremental Linux Stages 05–08. This closes the
preceding Linux execution request. No Windows, development/user database,
package, destructive recovery, Stage D or Git publication action was authorized.

### Consolidated Linux results

| Stage | Result | Observed evidence |
| --- | --- | --- |
| 01 | PASS retained | Original build/prerequisites remain attributable to their pin. The corrected binary and SQL were independently hash-checked. |
| 02 | PASS retained | Earlier full provisioning passed. Each approved replacement was individually identified and authenticated, with exact scoped grants and an empty catalog before restore. |
| 03 | PASS retained | Native schema 3 bootstrap and synthetic seed evidence retained. No bootstrap or reseed repeated. |
| 04 | PASS retained and re-bound | Both sealed raw backups reused. Fresh sources and independent controls verified with matching schema 3 data and new format 2 plans for the corrected 004 checksum. |
| Focused gate | PASS | All nine expansion statements and 11 rollback probes passed on each of 34144 and 34145, under normal strict mode and strict plus PAD_CHAR_TO_FULL_LENGTH respectively. Probe rows rolled back. No schema version published on these copies. |
| 05 | PASS | Empty 34140 and populated 34142 migrated and verified as schema 4. Both rejected a repeat invocation. Verified persisted due-date outcomes and the completed representative with actual completion timestamp and unknown planning-date source. |
| 06 | PASS | Schema 4 backup independently restored on 34144. Ordered logical exports were byte-identical. The archived pre-C migrator authenticated on 34153 and refused newer schema history. |
| 07 | PASS | All 27 native rollback and permission cases matched exact positive output or expected error; duplicate cases matched the intended index. Ordered rows after probes were identical to the source clone. |
| 08 | PASS | Invalid source failed preflight before schema 4 journal reservation. Seven independent interruption cases matched actual state and preserved the before/after refusal evidence. |

Stage 07 tested the reader UPDATE denial directly. The reader was verified to
have only SELECT and no DDL privilege; no separate raw reader DDL statement
was issued. Stage 06 compatibility evidence is from the verified historical
migrator binary, as specified in the runbook. No interactive GUI was run.
There was no unexpected failure in this approved resume. Historical failures,
the unsuccessful trim-based candidates, and earlier partial data directories
remain preserved as separate evidence.

### Chronological execution and retained evidence

- Verified a clean `jb_20261204_ms1p4` at
  `89f958e31f19472ad9cd37fe5ec89fb4d0a4b178`, with candidate SQL SHA-256
  `0dc7a20e581e7cc4109c3562d3b06d9e4ceea60fc2b51dbe4d861bcf749fc5d0`.
  The retained Stage C migrator binary SHA-256 was
  `d06a94b0fa4f2e8d8b997e2f798138c366be493dec0aa83f4d5633d3e273a875`.
  No unrelated full regression was repeated.
- Created `build-phase14-native-resume.H0VIHFwa/` with
  `mktemp -d "$PWD/build-phase14-native-resume.XXXXXXXX"`. Ran
  `python3 build-phase14-native-resume.H0VIHFwa/Focused.py` with native
  permissions. Captured predecessor identities and clean shutdowns, replacement
  authenticated account identities, strict-mode output, sealed logical plan
  comparison, exact DDL and 22 rollback probe outcomes. Evidence is in
  `34144/`, `34145/`, and `focused-complete.txt`.
- Ran `python3 build-phase14-native-resume.H0VIHFwa/Resume.py` with native
  permissions. The runner required the focused gate and clean source and
  binary hashes before protected work. Fixture credentials were held in process
  memory only. For each scheduled port, guarded the exact predecessor,
  captured identity, issued `SHUTDOWN;` through the explicit local socket,
  verified listener/PID/socket clearance and retained the old datadir.
  Replacements and grants are recorded under `r/<port>/`. The two direct
  probe fixtures were likewise retained when vacating their approved ports
  for the later restore and interruption roles.
- Stage 05 restored the exact earlier empty and populated schema 3 dumps
  into fresh sources and independent controls. Rechecked existing sealed
  evidence, matching the original logical plan apart from the corrected
  migration checksum, and produced fresh seals from raw new plan bytes.
  `05-evidence/` contains the format 2 bindings, successful verify outputs,
  repeat-apply refusal, persisted due dates and the actual completion case.
- Stage 06 schema 4 backup SHA-256 was
  `51b568d7ca866aa2f18fbb7b88561fc17b72370e5a619756695f6f9c3e6c6c19`.
  Source, restored and post-probe ordered row exports all hash to
  `7d3b25fe791ec5077ff191836b9671a98e528c78c96dc673d763d8141d94d8d0`.
  The legacy reader failed with
  `Unsupported/gapped/newer schema history; use a compatible TaskCompass build.`
  Exact evidence is in `06-evidence/` and `07-evidence/`.
- Stage 08 corrupted only the named disposable invalid-source clone at 34154;
  planning rejected the broken receipt/change pair and the attempt count for
  version 4 stayed zero. Interruption controls preserved the following states:

| Port | Fault checkpoint | Journal step/state | Version 4 rows | Allocation rows |
| --- | ---: | --- | ---: | ---: |
| 34145 | -3, DDL before acknowledgement | 3/running | 0 | 0 |
| 34146 | 17, transformation before commit | 10/running | 0 | 0 |
| 34147 | 11, committed transformation | 11/running | 0 | 9 |
| 34148 | 12, validation complete | 12/running | 0 | 9 |
| 34149 | -10, rename before acknowledgement | 12/running | 0 | 9 |
| 34150 | 15, publication before commit | 14/running | 0 | 9 |
| 34151 | 16, committed publication before caller success | 14/completed | 1 | 9 |

All six incomplete controls refused ordinary verification, all seven refused
another apply, and 34151 verified schema 4 on a fresh connection. Raw dumps
before and after the refusal probes matched byte for byte on every control.
`08-evidence/` includes journals, catalogs, observed rows and dumps;
`08-evidence/complete.txt` confirms the runner exited successfully. The
root `commands.log` records exact program arguments without credentials.
The runner stopped after Stage 08 and retained all instances and evidence.
No restore or other operation used any development or user database.

### Remaining Stage C acceptance

Native Windows is NOT RUN. Use the [Windows preparation and execution
handoff](../phase1.4/NativeRehearsal.md#native-windows-preparation-and-execution-handoff)
on MSYS2 UCRT64 with MariaDB 13.0.2. Windows validation is authorized but
cannot execute in this Linux-only environment. Stage C remains pending native
Windows results and formal owner acceptance. Accepted progress remains 12%.

## 2026-12-04 — Windows rehearsal authorized; host unavailable

The owner accepted the consolidated Linux result and authorized equivalent
Windows native validation on MSYS2 UCRT64 with MariaDB 13.0.2. The scope
includes isolated provisioning, schema 3 restore, migration 004, schema 4
backup/restore, constraints, compatibility and interruption cases. No Windows,
development/user database or destructive recovery operation was executed in
this turn.

### Pin reconciliation and environment

Current HEAD is `1b79a43a1ddd17681f3c19e92c8e27c1af3a2574` on
`jb_20261204_ms1p4`, clean at inspection. Relative to the Linux tested pin
`89f958e31f19472ad9cd37fe5ec89fb4d0a4b178`, the committed diff contained only
`docs/milestones/Phase1.4.md` and `docs/phase1.4/NativeRehearsal.md`; migration
004 and application/test source had no changes. Windows validation must use a
clean reviewed source tree and record any further code changes. The current
execution host reports Linux x86_64; `cygpath`, `/ucrt64/bin/python.exe` and
Windows tooling are unavailable. MariaDB client tools found on this host are
Linux binaries, so they cannot establish MariaDB 13.0.2 or native Windows
behavior. All Windows Stages 01–08 are therefore NOT RUN.

### Disclosed limitations and focused reconciliation

Linux Stage 07 proved that the isolated reader's grant list contained only
SELECT and separately proved UPDATE denial. It did not issue raw DDL as the
reader. The earlier result is valid for UPDATE and grant inspection, but does
not count as direct DDL-denial evidence. The Windows handoff now requires one
raw `CREATE TABLE` attempt as the reader, exact permission-denial error
verification, and an absence check. Unexpected success stops the run without
attempting cleanup.

Linux Stage 06 verified the archived Phase 1.3 migrator's refusal of schema 4.
It did not launch the legacy desktop. Inspection of the archived desktop at
`228fb37ca2cca22bddaa16610185930e491e7581` shows startup calls
`MigrationRunner::verify()` before constructing the workspace repository. That
runner rejects history above version 3. `PersistentMain` separately rejects
versions below 2. The resulting failure is surfaced by the window's
database/validation error UI. This is code-level evidence only, not a native
startup test. The Windows handoff now builds the historical
desktop from `228fb37ca2cca22bddaa16610185930e491e7581`, provisions a dedicated
read-only `taskcompass_phase13_app` on the isolated compatibility database,
and requires direct startup refusal with before/after logical data equality.
The fixture grant verifier requires exactly SELECT for this identity.

The provisioning helper and its focused offline test were updated accordingly.
This affects only isolated Windows fixture identity/grant setup; schema SQL,
migration code, Linux rehearsal results and Linux fixture state are unchanged.
The first focused run exposed a test expectation error (expected privilege
token instead of the verifier's normalized GRANT line); the expectation was
corrected without changing the assertion. Final commands and results:

```text
python3 tests/Phase14RehearsalChecks.py
Ran 4 tests — PASS
python3 -m py_compile scripts/phase14/ProvisionFixture.py tests/Phase14RehearsalChecks.py
PASS
git diff --check
PASS
```

No full regression was repeated because application or migration behavior did
not change. Native Windows results remain untested. Exact preparation,
provisioning and new focused checks are in the [Windows handoff](../phase1.4/NativeRehearsal.md#native-windows-preparation-and-execution-handoff).

### Windows execution checkpoint and owner interaction

The owner must make the reviewed source, including the documented helper
change, available in a clean Windows checkout. Follow Windows Stages 01–08 in
the handoff, verify the environment is native UCRT64 and MariaDB 13.0.2, and
stop on every identity/version mismatch or unexpected output. Preserve all
pre-existing Windows databases and evidence; use only the isolated ports
34140–34154 under a fresh private ACL-protected fixture root. The handoff
includes the additional Stage 06 desktop refusal and Stage 07 raw reader DDL
checks. Keep the Linux evidence and fixtures untouched. Stage C acceptance is
pending all Windows stage results, these two direct checks, review of recovery
evidence, and owner acceptance. Weighted accepted progress remains 12%.

## 2026-12-05 — Automated Windows Stage C package prepared

The owner requested an automated eight-stage native Windows execution package
with only the legacy desktop GUI inspection left manual. Work was limited to
the authorized Phase 1.4 Stage C scripts, validation helpers, focused offline
tests and documentation. No native database command, Windows command, account
operation, development/user database, package installation or Git publication
was performed.

### Source reconciliation and implementation

The clean starting checkout was branch `jb_20261204_ms1p4` at
`b0891df21d9f5a3990af4b4e21a4baec1dc7c42d`. Against the Linux-tested pin
`89f958e31f19472ad9cd37fe5ec89fb4d0a4b178`, the prior committed differences
were the milestone/runbook updates, the isolated compatibility runtime grant,
and its grant-verifier regression. The migration SQL remains the Linux-tested
byte sequence. The new Stage 01 gate checks clean source ancestry and limits
the intervening paths to the reviewed Phase 1.4 documentation, helper, tests,
and Windows execution package; it verifies current and legacy embedded build
inputs and hashes the binaries before database work.

Created eight numbered MSYS2 Bash entry points backed by shared native Windows
Python execution logic. The package retains exact loopback target and process
identity checks, inherited ACL checks, scoped grants, backup seals, migration
journal checks, deterministic synthetic data, raw output evidence, and stop
on failure behavior. A user-bound DPAPI vault stores only encrypted fixture
credentials under the ACL-protected evidence root. PASS checkpoints are
hash-verified and skipped on continuation. Interrupted, failed, tampered, or
identity-mismatched checkpoints block automatic replay. A single execution
lock prevents concurrent numbered stage runs.

The existing Windows ACL guard originally allowed initialized-data ACL
repair only under its Phase 1.3 fixture path. Reuse by the Phase 1.4 adapter
would therefore fail closed before provisioning. Extended that guard to accept
only Phase 1.4 generation directories `f`, `g06`, or `g08` and ports
34140–34154; its Phase 1.3 path remains accepted. Added a focused static
regression for the added path boundary. This is a required Stage C fixture
infrastructure adjustment, not a change to MariaDB or application behavior.

Windows execution maps to these scripts:

| Script | Stage | Automated work |
| --- | --- | --- |
| `01-windows-build.sh` | 01 | Native version/source checks, current and historical builds, Qt/QMYSQL and focused prerequisite checks, 004 byte comparison, environment report |
| `02-windows-provision.sh` | 02 | Private ACL root, ports 34140–34154, exact process/server identity, isolated schemas/accounts/grants, encrypted credentials |
| `03-windows-schema3.sh` | 03 | Empty schema 3 bootstrap at 34140, populated synthetic schema 3 at 34142, source verification |
| `04-windows-backup-restore.sh` | 04 | Native schema 3 backups, format 2 plan capture, independent restores at 34141/34143, logical equality and seals |
| `05-windows-migrate.sh` | 05 | Nine DDL expansion statements and eleven rollback probes under normal strict mode and `PAD_CHAR_TO_FULL_LENGTH`; then migration 004, repeat refusal and R12.2 outcome checks |
| `06-windows-compatibility.sh` | 06 | Schema 4 backup/restore, historical migrator refusal, legacy desktop launch, manual GUI observation, automatic before/after row hash check |
| `07-windows-constraints.sh` | 07 | Schema 4 constraints, all approved permission and uniqueness probes, direct reader `CREATE TABLE` denial and unchanged-row verification |
| `08-windows-recovery.sh` | 08 | Invalid-source refusal and seven interruption/publication cases, refusal integrity checks and final status summary |

The focused two-mode gate occupies only 34144 and 34145 after restoration of
the empty schema 3 backup. Their DDL-only datadirs are retained. Stage 06 and
Stage 08 perform identity-checked graceful shutdown and provision new
generation directories `g06` and `g08` for those ports; original datadirs,
logs and probe evidence remain untouched. Stage 06's GUI checklist records a
single P/F observation. The runner then compares ordered rows before and after
the desktop exits. No typed confirmation phrase is required.

The detailed operator checklist, exact commands, stage behavior, continuation
policy, manual checkpoint, target boundaries and evidence path are in the
[Windows handoff](../phase1.4/NativeRehearsal.md#native-windows-preparation-and-execution-handoff).
The automatic final report is written to
`build-phase14-native-windows/evidence/08/summary.json` after Stage 08. The
DPAPI file and all fixtures remain under the same protected root for review.

### Offline verification

The first package-test run found an incorrect fake-vault test double: a
`cipher:` marker did not actually obscure the secret bytes. The at-rest test
correctly failed. The fake protector was replaced with a reversible byte
transform; the production Windows implementation uses DPAPI. No SQL or native
Windows tests were run.

Final focused commands and results:

```text
python3 tests/Phase14WindowsPackageTests.py
Ran 6 tests — PASS
python3 tests/Phase14RehearsalChecks.py
Ran 4 tests — PASS
python3 -m py_compile scripts/phase14/WindowsExecution.py scripts/phase14/WindowsSecretVault.py scripts/phase14/ProvisionFixture.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/windows-execution.sh scripts/phase14/0*-windows-*.sh
PASS
git diff --check
PASS
```

These checks cover the numbered launcher set, stage order and checkpoint
transitions, evidence status vocabulary, two-mode DDL gate inputs, vault
at-rest behavior through the test double, compatibility grants, PowerShell
path-scope assertion and existing rehearsal grant/error parsing. They do not
establish native UCRT64, Qt/QMYSQL, DPAPI, MariaDB 13.0.2, ACL, SQL, backup,
restoration, GUI or interruption behavior.

### Current acceptance state and remaining work

All Windows Stages 01–08 remain NOT RUN. The Windows package is implemented
and focused-offline-tested, not natively validated or accepted. Stage C
acceptance still requires clean source review/publication by the owner, native
Windows execution of all eight scripts, PASS results including the direct
reader DDL check and legacy desktop checkpoint, preserved backup/restoration
and interruption evidence, and formal owner acceptance. No Stage D work has
started. Accepted weighted Phase 1.4 progress remains **12%**. Source files
remain uncommitted for owner review; Git publication was not performed.

## 2026-12-05 — Windows Stage 01 startup path correction

The owner reported that the first native Windows invocation of
`01-windows-build.sh` stopped in `WindowsRehearsal.stage_path()` with
`AttributeError: 'WindowsRehearsal' object has no attribute 'BASE'`. The
traceback reaches `begin()` after initialization and before creating the Stage
01 evidence directory or acquiring its stage lock. By code path, initialization
has created the protected evidence root and NOT RUN state; preserve that root
and continue from that checkpoint after the corrected source is reviewed.
This was an execution-package defect, not a Windows/database result. No native
database operation was reached or run.

Review found five mistaken `self.BASE` references where `BASE` is a module
constant. Corrected command journaling, installation metadata lookup, stage
evidence path/reporting and schema 3 metadata path. Added a focused regression
that constructs the runner, resolves the Stage 01 evidence directory and
asserts there are no remaining `self.BASE` references.

Focused Linux offline verification after correction:

```text
python3 tests/Phase14WindowsPackageTests.py
Ran 7 tests — PASS
python3 tests/Phase14RehearsalChecks.py
Ran 4 tests — PASS
python3 -m py_compile scripts/phase14/WindowsExecution.py scripts/phase14/WindowsSecretVault.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/windows-execution.sh scripts/phase14/0*-windows-*.sh
PASS
git diff --check
PASS
```

The corrected package remains uncommitted and native Windows execution is
untested by the agent. Once the owner reviews and publishes the correction to a
clean checkout, rerun Stage 01 using the existing protected root; do not delete
or recreate it. Stage C remains unaccepted and accepted weighted progress
remains **12%**.

## 2026-12-05 — Stage 01 fresh-process retry correction

The owner supplied the actual `results.json` after retrying the prior fix. It
records Stage 01 `FAIL` with reason `Missing fixture evidence:
C:/Users/justin/repo/TaskCompass/build-phase14-native-windows/installation.json`.
This supersedes the preceding entry's assumption that the latest observed
failure left Stage 01 as `NOT RUN`. The original uncaught `self.BASE` exception
did leave the initial state before stage start. On the subsequent invocation,
the runner created an empty Stage 01 evidence directory and lock, then a fresh
Python process attempted to load installation metadata that had not yet been
written. The resulting caught error was saved as `FAIL`; the normal finish path
removed the stage lock. No MariaDB fixture, credential vault or database
operation was reached.

Corrected Stage 01 to initialize the Windows adapter when installation metadata
does not yet exist. Added a narrow retry path for only this precise missing
installation metadata failure. It requires no active lock; no fixture process,
generation, vault, command log or installation file; an empty nonsymlink Stage
01 evidence directory; and the otherwise pristine expected evidence root. It
preserves the failed attempt in `results.json`, verifies the current clean
checkout against the Linux-tested source pin and approved path list, records
the new reviewed revision, and resumes Stage 01 without deleting/recreating
the evidence root. Stage 01 rechecks ACLs before proceeding. Every other failed
or interrupted stage remains blocked for review.

The runbook now documents this exact recovery. A focused offline test exercises
the recognized failure and preservation of the prior failure record. Linux
offline checks after this correction:

```text
python3 tests/Phase14WindowsPackageTests.py
Ran 9 tests — PASS
python3 tests/Phase14RehearsalChecks.py
Ran 4 tests — PASS
python3 -m py_compile scripts/phase14/WindowsExecution.py scripts/phase14/WindowsSecretVault.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/windows-execution.sh scripts/phase14/0*-windows-*.sh
PASS
git diff --check
PASS
```

The owner-reported Windows Stage 01 is **FAIL** pending this corrected package;
Stages 02–08 are **NOT RUN**. The retry was not executed by the agent. No
database operations or Git publication occurred. Stage C remains unaccepted;
weighted accepted progress remains **12%**.

The first offline run of the added retry regression exposed a mismatch in the
test's expected error-string shape. The fixture now uses the exact absolute
path and the retry predicate compares the full expected diagnostic; no
production assertion was weakened. The focused package tests passed after
that correction.

## 2026-12-05 — Owner-reported Windows Stage 02 grant stop

The owner reported Windows Stage 01 **PASS** and Stage 02 **FAIL** with
`Unexpected grants for taskcompass_phase14_migrate in taskcompass_phase14_test`.
Stages 03–08 remain **NOT RUN**. Stage 02 proceeds in ascending port order;
the failure occurred during grant verification before the first fixture's
completion marker, so preserve the entire root and all servers/datadirs. Do not
rerun Stage 02 or shut down/replace anything. The reported MariaDB client TLS
warnings did not terminate the run; it reached authenticated identity and
grant verification.

The original grant-verification exception omitted MariaDB's returned grant
text, and that run did not preserve it. Thus the report alone cannot distinguish
a formatting difference from an actual privilege mismatch. Confirmed defect:
the verifier's diagnostic was insufficient for independent analysis. A
MariaDB output-format difference is a hypothesis pending the read-only
fixture inspection. Updated the parser to accept harmless whitespace,
case/quoting and optional terminal-semicolon variants while still requiring
exactly one USAGE line, exactly one schema-scoped grant, the exact privilege
set with no duplicates, exactly two grant lines, and no grant option. Stage 02
now writes redacted grant output before evaluating it; hashes in authentication
clauses are redacted, and mismatch errors include only this redacted output.

Added `diagnose-windows-grants.sh`, a guarded read-only diagnostic for this
recorded failure on port 34140. It verifies the failed stage reason, inactive
lock, clean reviewed source, installed MariaDB stamp, DPAPI vault, fixture
generation, server identity, saved writer identity and open-client state. It
then runs only `SHOW GRANTS`, stores redacted output under the existing failed
Stage 02 evidence, and leaves the failed stage state and database unchanged.
It cannot replay or replace Stage 02. Any replacement/recovery after its result
requires separate review and approval.

Focused Linux offline results after these changes:

```text
python3 tests/Phase14WindowsPackageTests.py
Ran 9 tests — PASS
python3 tests/Phase14RehearsalChecks.py
Ran 4 tests — PASS
python3 -m py_compile scripts/phase14/ProvisionFixture.py scripts/phase14/WindowsExecution.py scripts/phase14/WindowsSecretVault.py tests/Phase14RehearsalChecks.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/windows-execution.sh scripts/phase14/0*-windows-*.sh scripts/phase14/diagnose-windows-grants.sh
PASS
git diff --check
PASS
```

No Windows diagnostic, further SQL, fixture provisioning, shutdown, recovery,
or development/user database operation was run by the agent. The updated
package remains uncommitted for owner review. After publication to a clean
checkout, run only `./scripts/phase14/diagnose-windows-grants.sh`; retain its
redacted output and stop. Stage C remains unaccepted and weighted accepted
progress remains **12%**.
## 2026-12-05 — Grant diagnostic schema selection correction

The owner ran the read-only diagnostic and reported MariaDB error 1044 while
connecting the Phase 1.4 migration account to `taskcompass_phase13_test` on
port 34140. This establishes a diagnostic setup defect: the reused adapter's
module default is the Phase 1.3 schema, and the new diagnostic had not selected
the Phase 1.4 schema before its identity query. The connection was denied as
expected for that account. The diagnostic stopped before `SHOW GRANTS` and
before creating diagnostic output; it did not change the database or Stage 02
state. The accompanying client TLS warning was nonfatal.

Added a shared port-to-schema selector and set the port 34140 schema before
diagnostic identity validation. Fixture and setup paths now use the same
selector. Added focused coverage for Phase 1.4 versus Phase 1.3 port mapping.
The prior grant parser/evidence changes remain in place. The existing failed
fixture and Stage 02 `FAIL` record must remain untouched. After this correction
is reviewed and published, the same read-only diagnostic command can be run
again; it will still perform no provisioning, grants, shutdown, replacement or
Stage 02 replay.

Focused Linux offline verification:

```text
python3 tests/Phase14WindowsPackageTests.py
Ran 10 tests — PASS
python3 tests/Phase14RehearsalChecks.py
Ran 4 tests — PASS
python3 -m py_compile scripts/phase14/ProvisionFixture.py scripts/phase14/WindowsExecution.py scripts/phase14/WindowsSecretVault.py tests/Phase14RehearsalChecks.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/windows-execution.sh scripts/phase14/0*-windows-*.sh scripts/phase14/diagnose-windows-grants.sh
PASS
git diff --check
PASS
```

Owner-reported statuses remain Stage 01 **PASS**, Stage 02 **FAIL**, Stages
03–08 **NOT RUN**. No native Windows diagnostic or database operation was run
by the agent. Stage C remains unaccepted; accepted weighted progress remains
**12%**.

## 2026-12-05 — Confirmed MariaDB Windows PUBLIC grants and bounded replacement

The owner supplied redacted `SHOW GRANTS` output from the corrected read-only
diagnostic. The intended writer grant was present with exactly the requested
Phase 1.4 schema privileges. The same output also contained two grants to
`PUBLIC`, one for `test.*` and one for `test\_%.*`, each carrying the default
test-database privilege set. This confirms an actual inherited privilege
condition, not a formatting-only verifier defect. The earlier formatting
hypothesis is superseded. Existing diagnostic evidence demonstrates the
verifier correctly rejected effective privileges beyond the approved target.

Root cause: the Windows `mariadb-install-db.exe` path did not suppress its
default `test`/`test_%` grants. The Linux adapter already passes
`--skip-test-db`; the documented Windows utility option list does not document
that switch. The [MariaDB initializer guide](https://mariadb.com/docs/server/clients-and-utilities/deployment-tools/mariadb-install-db)
describes the test-schema defaults and Unix skip option, while the
[Windows initializer guide](https://mariadb.com/docs/server/server-management/install-and-upgrade-mariadb/installing-mariadb/installing-system-tables-mariadb-install-db/mariadb-install-db-exe)
documents the Windows option set. The Windows fixture bootstrap now revokes
only `PUBLIC` grants on `test.*` and the literal `test\_%.*` pattern, then drops
the default `test` database. It verifies that database and both PUBLIC grant
scopes are absent before creating accounts. Grant verification remains strict;
no `PUBLIC` privileges are ignored. Stage C now also reuses the two vaulted
credentials during each fixture initialization, avoiding repeated
administrator password prompts.

Because Stage 02 already failed and the original `f/34140` fixture must be
preserved, routine Stage 02 replay remains blocked. Prepared an automated
recovery entry point `recover-windows-stage02.sh` that requires the fresh
read-only diagnostic to confirm exactly these known default grants. It
revalidates the current clean source and Stage 01 binary/migration hashes,
fixture identities, grants, process and listener ownership, and free approved
ports. With explicit approval, it gracefully shuts down only the confirmed
failed listener on 34140, preserves the entire `f` generation, provisions a
complete fresh fixture set in `g02` using the corrected bootstrap, and records
Stage 02 PASS only after all checks complete. An interrupted or unexpected
result leaves the recovery lock and evidence for review. The ACL guard now
permits the exact `g02` datadir path. No replacement or shutdown has been run.

Focused Linux offline checks after this change:

```text
python3 tests/Phase14WindowsPackageTests.py
Ran 11 tests — PASS
python3 tests/Phase14RehearsalChecks.py
Ran 6 tests — PASS
python3 tests/Phase13WindowsValidationMocks.py
Ran 10 tests — PASS
python3 -m py_compile scripts/phase13/windows-db-validation.py scripts/phase14/ProvisionFixture.py scripts/phase14/WindowsExecution.py tests/Phase13WindowsValidationMocks.py tests/Phase14RehearsalChecks.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/windows-execution.sh scripts/phase14/0*-windows-*.sh scripts/phase14/diagnose-windows-grants.sh scripts/phase14/recover-windows-stage02.sh
PASS
git diff --check
PASS
```

These offline tests do not establish native MariaDB bootstrap/revoke behavior.
Windows owner-reported results remain Stage 01 **PASS**, Stage 02 **FAIL**,
Stages 03–08 **NOT RUN**. Stage C remains unaccepted and accepted weighted
progress remains **12%**.

### Approval Requested — isolated Stage 02 failed-fixture replacement

Authorize one execution of `./scripts/phase14/recover-windows-stage02.sh` in
the reviewed clean MSYS2 UCRT64 checkout. The exact target is the verified
isolated Windows Stage C fixture on loopback port 34140 in
`build-phase14-native-windows/f/34140`, followed by a new private generation
`g02` covering loopback ports 34140–34154. The procedure rechecks the
diagnostic's known PUBLIC grants and source/backup evidence, then performs one
identity-checked graceful shutdown of the failed 34140 server, retains its
complete datadir/logs/evidence, and provisions the replacement fixture set
with scoped credentials/grants and the test-schema cleanup described above.
It does not delete or overwrite generation `f`, modify other databases or
system-wide MariaDB configuration, or install packages. If any identity,
grant, process, listener, source, evidence or restoration check differs, it
stops and preserves all state. After replacement, Stage 02 must pass before
Stages 03–08 may continue. No actual development/user database migration or
Git publication is included.

## 2026-12-05 — Windows source reconciliation gate correction

The owner reported that both `diagnose-windows-grants.sh` and
`recover-windows-stage02.sh` stopped with `Unreviewed source changes since
Linux test pin`. I compared the actual repository paths from Linux-tested pin
`89f958e31f19472ad9cd37fe5ec89fb4d0a4b178` to current `HEAD`
`cac06e34110f4a5fbf5016a5d03f465b30c7fe9a` (also current branch upstream),
and to the owner-reported Stage 01 revision
`5d5ffa69c7452dccf7918580435d5ffa34573cba`.

**Confirmed root cause:** the main `assert_run_pin()` allowlist omitted exactly
`tests/Phase13WindowsValidationMocks.py`, despite the approved Phase 1.4
Windows validation adapter and its tests being among the reviewed Stage C
corrections. The complete Linux-pin-to-HEAD diff has 21 paths. The other 20
paths were already in the exact allowlist. The recovery routine had a second,
narrow allowlist which already included this test path, but recovery calls the
main gate first, so it could not reach that check. This was a test-infrastructure
source reconciliation defect, not a database, MariaDB or permission result.

The correction adds that single exact path to the explicit allowlist and makes
the main diagnostic and recovery checks share the same named set and Git-path
comparison helper. No directory wildcard or blanket bypass was introduced.
The gate still requires the Linux pin to be an ancestor and a clean Windows
checkout. It now also compares the working `004_AllocationsAndPreferences.sql`
bytes directly to the SQL at the Linux-tested pin. The Stage 01 binary hashes
and embedded migration comparison remain required by recovery. Thus the
reviewed Windows-only scripts, adapter, tests and documentation can advance
without permitting application or migration SQL changes.

### Actual repository reconciliation evidence

The focused test now queries Git in this checkout rather than supplying mocked
path lists. It checks both committed (`HEAD`) and tracked working-tree paths
against the Linux pin, checks the actual Stage 01 revision delta, confirms the
recovery and Phase 1.3 adapter test paths are in the reviewed set, and compares
Migration 004 bytes at the Linux pin, Stage 01 revision and working tree.
Observed before this correction:

| Comparison | Result |
| --- | --- |
| Linux pin → `HEAD` | 21 changed paths; the prior main allowlist missed only `tests/Phase13WindowsValidationMocks.py`. |
| Linux pin → working tree | Same 21 paths; no untracked package files. |
| Stage 01 revision → `HEAD` | 12 changed paths, all within the explicit reviewed path set. |
| Migration 004: Linux pin vs Stage 01 vs working tree | Byte-identical. |
| `HEAD` vs `origin/jb_20261204_ms1p4` | Both `cac06e34110f4a5fbf5016a5d03f465b30c7fe9a`. |

The Linux pin → current-source set is precisely: `docs/milestones/Phase1.4.md`,
`docs/phase1.4/NativeRehearsal.md`, `scripts/phase13/windows-db-guard.ps1`,
`scripts/phase13/windows-db-validation.py`, all eight numbered
`scripts/phase14/0*-windows-*.sh` entry points, `scripts/phase14/ProvisionFixture.py`,
`scripts/phase14/WindowsExecution.py`, `scripts/phase14/WindowsSecretVault.py`,
`scripts/phase14/diagnose-windows-grants.sh`,
`scripts/phase14/recover-windows-stage02.sh`,
`scripts/phase14/windows-execution.sh`, `tests/Phase13WindowsValidationMocks.py`,
`tests/Phase14RehearsalChecks.py` and `tests/Phase14WindowsPackageTests.py`.

Review of both helper paths and all numbered entry points found no additional
stale source revision assumption. Both helpers use the shared launcher and
central gate. The diagnostic remains read-only with respect to MariaDB and
does not reset Stage 01. Recovery separately validates Stage 01's sealed
evidence and binary/migration hashes, exact Stage 02 failure reason, saved
fixture identity and grants, diagnostic result, expected process/listener,
and free replacement ports before any shutdown or provisioning. The numbered
runner preserves PASS evidence and blocks replay of failed/interrupted stages;
Stage 01 PASS plus Stage 02 FAIL is handled only by the dedicated recovery
path, not by restarting Stage 01. Owner-provided output indicates the two
rejected invocations stopped at the source gate; the Linux agent cannot inspect
the Windows fixture directly. No new shutdown, provisioning, restore or native
database operation was executed for this correction.

Focused Linux offline verification after correction:

```text
python3 tests/Phase14WindowsPackageTests.py
Ran 12 tests — PASS (includes actual Git path and migration-byte comparisons)
python3 tests/Phase13WindowsValidationMocks.py
Ran 10 tests — PASS
python3 tests/Phase14RehearsalChecks.py
Ran 6 tests — PASS
python3 -m py_compile scripts/phase13/windows-db-validation.py scripts/phase14/ProvisionFixture.py scripts/phase14/WindowsExecution.py tests/Phase13WindowsValidationMocks.py tests/Phase14RehearsalChecks.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/windows-execution.sh scripts/phase14/0*-windows-*.sh scripts/phase14/diagnose-windows-grants.sh scripts/phase14/recover-windows-stage02.sh
PASS
git diff --check
PASS
```

These results establish reconciliation against actual local Git history and
tree, not native Windows execution. The corrected source is not yet published
or executed on Windows. Windows remains owner-reported Stage 01 **PASS**,
Stage 02 **FAIL**, Stages 03–08 **NOT RUN**. All prior fixture, backup, log and
diagnostic preservation requirements remain in force. Stage C is not accepted;
accepted weighted progress remains **12%**.

### Next Windows checkpoint

After publishing the reviewed correction as a clean checkout, run the existing
read-only Stage 02 grant diagnostic once. It validates source reconciliation
and confirms whether the preserved `f/34140` fixture still has the exact
expected default PUBLIC grants. It does not repeat Stage 01 or alter the
fixture. Any recovery remains separately approval-gated; a successful
diagnostic alone does not authorize shutdown or replacement.

## 2026-12-06 — Owner-reported Windows Stage 02 diagnostic

The owner ran `./scripts/phase14/diagnose-windows-grants.sh` from the corrected
published Windows checkout and supplied this result:

```text
Read-only diagnostic confirmed MariaDB's default PUBLIC grants on test/test_%.
Stage 02 remains FAIL; replacement requires separate approval.
Redacted evidence: build-phase14-native-windows/evidence/02/
  grant-diagnostic-20261206T040644Z
```

Two MariaDB client SSL verification warnings preceded the result; no credential
was printed. This confirms the source reconciliation gate passed and the
read-only diagnostic connected to the recorded failed fixture and reproduced
the expected default PUBLIC grant condition. It does not make Stage 02 PASS or
authorize fixture shutdown/replacement. The owner reports no further stage
execution. Preserve generation `f`, prior diagnostics and all other evidence.

### Approval Requested — guarded Windows Stage 02 replacement

Authorize one execution of `./scripts/phase14/recover-windows-stage02.sh` in
the reviewed clean MSYS2 UCRT64 checkout. It is limited to the confirmed
isolated failed fixture on loopback port 34140 in generation `f`, followed by
provisioning generation `g02` on the approved isolated ports 34140–34154. The
script rechecks the diagnostic result, source and Stage 01 artifact hashes,
fixture identities and grants, process/listener ownership, and replacement
port availability. It then gracefully shuts down only the identity-verified
34140 fixture, retains generation `f` intact, and provisions the new isolated
generation. Any mismatch, uncertain shutdown or unexpected state stops the
procedure and preserves evidence. It does not modify a development/user
database, install packages, or publish Git changes. Stage 01 is not rerun.

At the time this request was recorded, recovery approval was pending and no
recovery or further Windows fixture operation was authorized. This status is
superseded by the owner's approval recorded below. Stage C remains unaccepted
and weighted accepted progress remains **12%**.

## 2026-12-06 — Authorized Windows recovery handoff review

The owner explicitly approved one guarded execution of the Windows Stage 02
recovery procedure and supplied the successful diagnostic result. Latest
evidence: `evidence/02/grant-diagnostic-20261206T040644Z`, confirming exactly
the installer `test` and `test_%` PUBLIC grants. Owner-reported status remains
Stage 01 **PASS**, Stage 02 **FAIL**, Stages 03–08 **NOT RUN**. The diagnostic
does not promote Stage 02 to PASS.

### Recovery preflight review

Reviewed `recover-windows-stage02.sh`, its common UCRT64 launcher and
`recover_stage02_default_public_grants()` against the diagnostic and existing
checkpoints:

1. Requires the exact Stage 02 writer-grant failure and refuses an active or
   interrupted recovery lock.
2. Requires Stage 01 source/build revisions to agree, then checks the clean
   source reconciliation gate and explicit reviewed-path set.
3. Rediscovers MariaDB and compares it to Stage 01's saved installation
   record; verifies the credential-vault hash and private ACL before loading
   credentials.
4. Verifies Stage 01 PASS evidence hashes, all four application/legacy binary
   hashes, the Migration 004 hash and the executable's embedded migration
   bytes.
5. Requires all fixture generations to be `f`; checks the latest diagnostic
   result and grant set; independently rechecks writer/admin identities,
   fixture marker, process PID and listener ownership.
6. Requires ports 34141–34154 to be free and `g02` absent. It records recovery
   evidence and creates an owned lock before shutdown.
7. Sends `SHUTDOWN` only to the identity-verified failed fixture on 34140,
   waits for listener/PID/process exit, verifies the final shutdown log record,
   and retains generation `f`. It provisions `g02` only on ports 34140–34154
   and records Stage 02 PASS only after all fixtures succeed.

The source gate passed during the owner's latest diagnostic execution. At this
review, repository `HEAD` and `origin/jb_20261204_ms1p4` both resolved to
`15a41e4f80943bba759c5761471c0dc230a2f7fa`. Review found no additional stale
assumption in recovery or the numbered launchers. Recovery does not reset or
rerun Stage 01. Its actual Windows artifacts are not accessible from Linux, so
the script rechecks their sealed hashes before shutdown. A focused offline
regression verifies that a valid Stage 01 PASS evidence checkpoint remains
unchanged and that tampered evidence blocks reuse; this does not attest to the
owner's actual Windows artifacts.

Focused offline checks on Linux:

```text
python3 tests/Phase14WindowsPackageTests.py
Ran 13 tests — PASS
python3 tests/Phase13WindowsValidationMocks.py
Ran 10 tests — PASS
python3 tests/Phase14RehearsalChecks.py
Ran 6 tests — PASS
python3 -m py_compile scripts/phase13/windows-db-validation.py scripts/phase14/ProvisionFixture.py scripts/phase14/WindowsExecution.py tests/Phase13WindowsValidationMocks.py tests/Phase14RehearsalChecks.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/windows-execution.sh scripts/phase14/0*-windows-*.sh scripts/phase14/diagnose-windows-grants.sh scripts/phase14/recover-windows-stage02.sh
PASS
git diff --check
PASS
```

No native Windows operation was executed and no database, fixture or evidence
was changed by this review. The owner is authorized to run the single recovery
command below after publishing the pending documentation and regression update
to a clean checkout. If it stops unexpectedly, preserve the lock and evidence
and request review before retry or cleanup. Stage 02 remains **FAIL** until
native recovery reports PASS. Stage C remains unaccepted; weighted accepted
progress remains **12%**.

## 2026-12-06 — Windows Stage 02 shutdown-log assertion failure

The owner ran the authorized `recover-windows-stage02.sh` procedure. The
reported result was: `Failed fixture shutdown was not confirmed; preserve
generation f.` The result summary showed Stage 01 **PASS**, Stage 02 **BLOCKED**,
and Stages 03–08 **NOT RUN**. Four MariaDB client SSL warnings preceded the
failure. No native Windows files are available to the Linux agent.

**Code-path finding:** this error is reached only after the `SHUTDOWN;` client
call returns successfully and the polling loop observes all three conditions:
no listener on port 34140, no `server.pid`, and no MariaDB process referencing
the fixture root. The subsequent assertion rejected the operation solely
because the final line of `server.log` did not contain the literal
`Shutdown complete`. The log line was not copied to evidence before the
assertion. This confirms an overly specific Windows log-format assumption;
the exact log text remains unavailable.

The invocation had already marked Stage 02 RUNNING, mapped fixture generations
to `g02`, created `active-stage` and created a replacement evidence directory.
It stopped before creating `g02`; generation `f` remains the source fixture.
The summary renders RUNNING as BLOCKED. The ordinary recovery mode cannot be
repeated from this state because it requires the original FAIL state and no
lock. Do not run ordinary recovery again.

### Correction and guarded continuation

Shutdown confirmation uses the successful SQL response and independent
listener, PID-file and fixture-process absence checks. The raw server log is
copied to evidence before validation. The normal “Shutdown complete” marker is
still required, but it may appear anywhere in the log rather than only on its
final line; marker presence and the final line are both recorded. If the marker
is absent from the entire log, the operation stops and preserves state. The
same corrected check is used by the later fixture replacement helper.

The existing recovery command now accepts `--resume-after-shutdown` for this
specific checkpoint. It will not issue another `SHUTDOWN`. It requires Stage
02's RUNNING state, the expected lock and generation map, the prior recovery
process to be absent, and only explicitly reviewed platform-tooling changes
since that interrupted revision. It verifies both source transitions and
evidence hashes, rechecks Stage 01 evidence/binaries/embedded Migration 004,
and requires generation `f` to remain private and stopped, all approved ports
to be free, and `g02` not to exist. A read-only Windows guard action checks the
prior lock owner's PID. Only after those checks will it record the missing log
snapshot, take over the stale lock and continue with the already-authorized
`g02` provisioning. Application sources and migration SQL remain pinned. A
mismatch stops before server start or shutdown.

Stage 01 PASS is retained and reverified; no rebuild or Stage 01 rerun occurs.
The focused offline regression verifies that saved Stage 01 evidence remains
unchanged when valid and that tampered evidence blocks reuse. Linux offline
results after correction: `Phase14WindowsPackageTests.py` 14 PASS,
`Phase13WindowsValidationMocks.py` 10 PASS, `Phase14RehearsalChecks.py` 6
PASS, Python compilation PASS, Bash syntax PASS, and `git diff --check` PASS.
No Windows command was run by the agent, and no database or fixture was
modified in this Linux workspace.

After publishing the reviewed changes to a clean checkout, the owner may run
the continuation within the previously approved isolated recovery scope:

```bash
./scripts/phase14/recover-windows-stage02.sh --resume-after-shutdown
```

It preserves generation `f` and does not repeat shutdown. Stage 02 remains
**BLOCKED** until the owner reports native continuation PASS. Stage C remains
unaccepted and accepted weighted progress remains **12%**.

The first focused run of the new no-repeat-shutdown assertion failed because
the test rejected the token `SHUTDOWN;` even in an explanatory error message.
This was an incorrect test expectation, not a recovery-code failure. The test
was narrowed to reject only an actual `oldInstance.sql("SHUTDOWN;")` call
inside the continuation. The package suite then passed all 14 tests; the
affected suite and adjacent checks were rerun successfully. This Linux host
has neither `pwsh` nor Windows PowerShell, so native parsing/execution of the
new Windows `process-status` guard remains unverified until the owner's
Windows run. No PowerShell installation was attempted.


## 2026-12-06 — Windows shutdown marker source correction

The owner ran the guarded continuation. It stopped with
`The preserved server log has no normal shutdown marker; preserve state and request review.`
and reported Stage 01 **PASS**, Stage 02 **BLOCKED**, Stages 03–08 **NOT RUN**.
The continuation did not send another shutdown or provision `g02`. It saved
a diagnostic continuation record before stopping; the active Stage 02 lock and
generation `f` must remain preserved.

**Confirmed root cause:** the Windows fixture starts `mysqld.exe` with
`--console`; the Windows adapter redirects both stdout and stderr to
`launcher.log`. Its option file also sets `log-error=server.log`. MariaDB's
Windows option documentation states that `--console` writes log messages to
stdout/stderr and takes precedence over `--log-error` when both are specified
([MariaDB `--console` option](https://mariadb.com/docs/server/server-management/starting-and-stopping-mariadb/mariadbd-options#console)).
The continuation searched `server.log`, which is not the authoritative
console stream for this fixture. The prior attempt's control flow and absent
marker in `server.log` therefore did not establish an abnormal database
shutdown; the correct stream has not yet been read by the corrected package.

The correction now copies both `launcher.log` and `server.log`, requires the
normal shutdown marker in `launcher.log`, and records whether it also appears
in `server.log`. The same correction applies to the initial Stage 02 recovery
and later fixture replacement helper. The failure report prints the exact
preserved evidence directory. Before proceeding, the continuation validates
all prior continuation evidence directories and records their hashes, checks
the Windows recovery process is gone, and still does not issue another
shutdown. It will continue provisioning only if the launcher log contains the
normal marker and all existing identity, port, source, Stage 01 and evidence
checks pass.

Focused Linux offline checks after this correction:
`Phase14WindowsPackageTests.py` 14 PASS,
`Phase13WindowsValidationMocks.py` 10 PASS,
`Phase14RehearsalChecks.py` 6 PASS, Python compilation PASS, Bash syntax PASS,
and `git diff --check` PASS. These tests verify source routing and the
failure-path guards only; the Windows PowerShell query and MariaDB log routing
remain unverified natively. No database operation was run by the Linux agent.

The new correction is local and must be published before the owner retries.
The next command is still the guarded continuation:

```bash
./scripts/phase14/recover-windows-stage02.sh --resume-after-shutdown
```

Stage 02 remains **BLOCKED** until that native run reports PASS. Stage C remains
unaccepted; weighted accepted progress remains **12%**.

## 2026-12-06 — Owner-reported Windows Stage 02 bootstrap failure

The owner ran the guarded `--resume-after-shutdown` continuation. It preserved
shutdown evidence at
`build-phase14-native-windows/evidence/02-resume-after-shutdown-20261206T051727Z-13016`,
then began fixture provisioning. MariaDB's initializer printed
`Creation of the database was successful`; the subsequent `mysqld.exe
--bootstrap` for `g02/34140` exited with status 1. The owner-reported summary
remains Stage 01 **PASS**, Stage 02 **BLOCKED**, Stages 03–08 **NOT RUN**.

**Confirmed failure:** the Phase 1.3 Windows adapter supplied
`stdout=DEVNULL, stderr=DEVNULL` to the bootstrap process. Thus the detailed
MariaDB error was discarded, and the reported `CalledProcessError` contains no
diagnostic output. The underlying bootstrap/SQL/environment cause is unknown;
no claim is made that MariaDB 13 compatibility, fixture contents, or the
migration itself caused this. The failure is classified as a fixture
provisioning diagnostic defect; the native bootstrap outcome is an unresolved
environment/implementation failure pending evidence.

**Preservation status:** the failing code path does not call `start()` or write
the fixture-set completion marker after bootstrap exits nonzero. The initialized
`g02/34140` directory is therefore partial and must be preserved. The prior
`f` generation and shutdown evidence remain preserved. Other `g02` ports may
not yet exist. Do not rerun provisioning against `g02`, remove it, shut down
any server, or alter the active-stage lock/evidence. The lost process output
cannot be reconstructed by this Linux session, which has no access to the
owner's Windows files.

### Correction prepared

The Windows adapter now captures bootstrap stdout/stderr and writes them to
exclusive `bootstrap.stdout.log` and `bootstrap.stderr.log` files in the
already private fixture root. It redacts both the supplied fixture password
and derived authentication hash, preserves raw line-ending bytes, and raises a
sanitized error naming the evidence files and exit status. On failure it leaves
the partial fixture untouched and never starts the server. If either evidence
filename already exists, exclusive creation fails closed instead of
overwriting it. The focused offline regression simulates a failure whose
output echoes the hash and checks redaction, CRLF preservation, fixture
retention, and no server start.

This source correction improves diagnostics but does not make the current
partial `g02` safe to retry. Further native execution requires a read-only
identity/evidence review and explicit authorization of a recovery procedure
for that partial generation or a separately designated fresh target. No
Windows command is authorized by this entry. Stage C acceptance and weighted
accepted progress remain **12%**; this owner-reported bootstrap attempt is not
a passing Stage 02 result.

Focused Linux verification after the correction:

```text
python3 tests/Phase13WindowsValidationMocks.py
Ran 11 tests — PASS
python3 tests/Phase14WindowsPackageTests.py
Ran 14 tests — PASS
python3 -m py_compile scripts/phase13/windows-db-validation.py tests/Phase13WindowsValidationMocks.py
PASS
git diff --check
PASS
```

The initial run of `Phase13WindowsValidationMocks.py` exposed a stale success
mock returning `None` instead of a completed process result. The fixture was
corrected to model captured subprocess output and rerun; no production
expectation was weakened. These are offline tests only and provide no native
Windows result. No database command or fixture operation was run from Linux.

## 2026-12-06 — Approved g03 recovery redesign and Windows subprocess audit

The owner authorized fresh isolated generation `g03` on loopback ports
34140–34154, preserving both generation `f` and partial `g02`. Stage 02 remains
**BLOCKED** until native Windows provisioning succeeds. The previous
`--resume-after-shutdown` handoff is superseded and its launcher now refuses to
continue. Stage 01 remains owner-reported **PASS** and will be verified by
evidence/binary hashes, not rebuilt.

### Root cause and limitations of the reported bootstrap stop

The 2026-12-06 owner output shows initialization reported success, followed by
`mysqld.exe --bootstrap` exit status 1 for `g02/34140`. The detailed error is
unknown: the earlier adapter passed both stdout and stderr to `DEVNULL` and
also passed `--log-error=NUL`. The prior failure cannot be reproduced from
Linux and its discarded process output cannot be recovered. No native database
root cause is asserted. The initialized `g02/34140` remains partial; the code
path never starts that server or creates the completed fixture marker.

### Native MariaDB requirements review

Reviewed the full Windows fixture path against the MariaDB Windows system-table
installation and server option documentation. The documented Windows utility
supports `--datadir`, `--port`, `--skip-networking`, `--verbose-bootstrap`,
and `--config`; the latter is a template copied into the data directory as
`my.ini`, with generated settings appended. The adapter sends absolute Windows
paths as individual process arguments, uses no shell, omits `--service`, and
does not expose the password using the utility's documented `--password`
argument. Root authentication is set using offline bootstrap SQL through
stdin. See [MariaDB Windows system-table installation](https://mariadb.com/docs/server/server-management/install-and-upgrade-mariadb/installing-mariadb/installing-system-tables-mariadb-install-db/mariadb-install-db-exe).

The server config is the reviewed private option file. It explicitly sets
datadir, PID, log, temporary directory, loopback binding, selected port,
name resolution, local-infile, and strict SQL mode. `--defaults-file` is the
first server argument. Bootstrap now uses `--console` instead of the prior
`--log-error=NUL` override so errors are routed to captured stdout/stderr.
MariaDB's Windows option documentation specifies that `--console` routes
messages to stdout/stderr and takes precedence over `--log-error`
([MariaDB server options](https://mariadb.com/docs/server/server-management/starting-and-stopping-mariadb/mariadbd-options#console)).
The installed native executable itself has not been rerun after this change;
the exact 13.0.2 version is checked against Stage 01's saved installation
stamp and queried again by the g03 recovery.

The verified lifecycle checks remain strict: post-initialization ACL ownership
and reparse checks; no registered service; server-owned loopback listener and
PID; root and application-account identity; expected schema and MariaDB
version; SQL mode, foreign-key and CHECK enforcement; no default `test`
schema or owner-reported default PUBLIC grants on `test`/`test_%`; exact scoped
account grants; and empty fixture schemas. No compatibility assertions were
weakened.

### Subprocess and recovery corrections

Reviewed every `subprocess.run`/`Popen` call in the Windows Stage C package,
including the Stage 03–08 CLI and SQL paths. Confirmed additional diagnostic
gaps: initialization did not capture streams, provisioning SQL could lose
error detail, dump stderr was inherited, PowerShell guard failures lacked
retained output paths, server-start failures reported only a generic message,
and historical desktop output was not credential-redacted.

The corrected package captures initializer output with `--verbose-bootstrap`,
records exit status and redacted stdout/stderr, and stops after each failed
operation. Bootstrap uses `--console`; fixture password and derived root hash
are redacted, partial datadirs are preserved, and a failed instance is never
started. Provisioning SQL diagnostics are captured with administrator and
fixture credentials redacted. Version, process-start, SQL and dump failures
include status and evidence paths; failed partial dumps remain preserved.
PowerShell guard output is saved under protected evidence. Stage build, SQL,
application, and reporter failures include output and evidence locations.
Database passwords remain in the environment or SQL input, not process command
lines or command records. Historical desktop output is streamed through
chunk-boundary-safe redaction before storage.

The g03 recovery validates the stale runner process, lock owner, clean reviewed
source revision, unchanged Migration 004 bytes, Stage 01 binary/evidence
hashes, installed MariaDB stamp, port/process identities, and hashes of `f`
and `g02` before provisioning. It provisions only port 34140 first. Only after
initialization, startup, authentication, exact grants, identity, PUBLIC/test
absence, SQL mode and empty-schema checks pass does it proceed with ports
34141–34154.

Each port records a completion marker only after full validation. Continuation
reauthenticates completed markers and checks process/listener identity before
reusing them. Missing ports continue without replacing successful fixtures.
An incomplete unmarked port is left intact and receives a unique new attempt
under `g03/replacements/`; previous partial attempts remain preserved. An
active process/listener without a valid marker blocks and is not stopped.
Before Stage 02 passes, the runner compares sealed `f` and `g02` tree hashes
with their pre-recovery snapshots.

Stage 03 uses captured SQL/CLI paths and database identity checks. Stage 04
captures dump stderr and preserves failed partial backups; restore errors
retain SQL and identity/checksum evidence. Stage 05 keeps strict and
`PAD_CHAR_TO_FULL_LENGTH` modes and exact expected constraint errors. Stage 06
retains restore and historical CLI output, runs the sole manual GUI checkpoint,
sanitizes desktop output, and compares database rows before and after. Stage 07
preserves constraint errors, including direct reader DDL denial and proof no
table was created. Stage 08 retains interruption plans, backups, journal
state, exit-86 output, and replay refusals; it does not automatically repair or
resume interrupted SQL. Unexpected results stop while preserving evidence and
the active lock.

### Focused offline verification

```text
python3 tests/Phase13WindowsValidationMocks.py
Ran 13 tests — PASS (including initializer, bootstrap, and SQL failure diagnostics/redaction)
python3 tests/Phase14WindowsPackageTests.py
Ran 18 tests — PASS (actual repository source reconciliation, Linux-pin migration-byte equality, g03 first-port sequencing, checkpoint reuse, and credential redaction)
python3 tests/Phase14RehearsalChecks.py
Ran 6 tests — PASS
python3 -m py_compile scripts/phase13/windows-db-validation.py scripts/phase14/WindowsExecution.py tests/Phase13WindowsValidationMocks.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/recover-windows-stage02.sh scripts/phase14/windows-execution.sh
PASS
git diff --check
PASS
```

The g03 success-path test uses isolated temporary directories and mocked native
adapters; it verifies the 34140 call precedes exactly the remaining fourteen
ports, completed fixture state is reused, and the preserved fixture test trees
stay unchanged. Source reconciliation inspected the actual working-tree diff
from the Linux test pin and actual Migration 004 bytes; it does not simulate a
clean published Windows revision. Tests do not establish native Windows,
MariaDB 13.0.2, ACL, or PowerShell behavior. No database operations, fixture
provisioning, package installation, development/user DB access, or Git
publication were performed on Linux.

During focused development, the first simulated initializer-failure test
exposed that a mocked output containing the fixture password was not redacted
by the initializer path; the code now applies the full session secret set to
all child output. The first chunk-boundary test also found that a secret split
across a stream flush boundary could escape redaction; the streaming filter
now retains a boundary-spanning match before writing. Both affected focused
suites were rerun successfully. These were test-infrastructure defects and no
assertions were weakened.

### Stage C Windows status

Existing successful Linux stages remain retained; no Linux native test was
repeated. Windows results remain Stage 01 **PASS** (owner-reported), Stage 02
**BLOCKED**, and Stages 03–08 **NOT RUN**. The reviewed g03 source is local and
awaits owner publication. After publication, only the documented
`./scripts/phase14/recover-windows-stage02.sh --g03` command is needed; the
existing isolated recovery authorization covers it. Stop on mismatches and
preserve all state. Stage D has not begun. Weighted accepted Phase 1.4
progress remains **12%**.

### Final focused recheck before owner review

After the complete recovery-path and remaining-stage review, the focused checks
were rerun against the final local source tree:

```text
python3 tests/Phase13WindowsValidationMocks.py
Ran 13 tests in 0.011s — PASS
python3 tests/Phase14WindowsPackageTests.py
Ran 18 tests in 0.037s — PASS
python3 tests/Phase14RehearsalChecks.py
Ran 6 tests in 0.002s — PASS
python3 -m py_compile scripts/phase13/windows-db-validation.py scripts/phase14/WindowsExecution.py tests/Phase13WindowsValidationMocks.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/recover-windows-stage02.sh scripts/phase14/windows-execution.sh
PASS
git diff --check
PASS
```

The g03 PASS line printed during `Phase14WindowsPackageTests.py` is from the
mocked temporary-directory success-path test only. Native Windows Stage 02
remains **BLOCKED**; no Windows execution can be performed from this Linux
session. The repository source reconciliation test reads the actual local Git
diff from the pinned Linux-tested revision and checks the unchanged migration
SQL digest. The exact published revision must still pass the runtime source
gate on Windows. No file publication, database operation, fixture operation,
Stage D work, or Git publication was performed.

## 2026-12-06 — Operator-visible Stage 02 progress and diagnostics

The owner requested more console feedback for the next Windows recovery attempt
so the native run can be diagnosed from copied stdout without requiring an
initial evidence-file request. Stage 02 remains **BLOCKED** until native
provisioning passes; Stage 01 remains owner-reported **PASS**. No Windows or
database operation was run from this Linux session.

The g03 runner now emits timestamped Stage 02 progress for checkpoint/lock
validation, prior-process exit, MariaDB installation and source checks,
credential/Stage 01 integrity, preserved generation hashes, process identity,
first-instance gating, and final fixture/hash verification. Per-port messages
identify initialization attempt paths, ACL checks, server startup and periodic
readiness checks, authenticated SQL operations, grants, schema checks, and
reused completion markers. The initializer and offline bootstrap now use a
captured subprocess loop that emits a heartbeat every 15 seconds while still
capturing both streams. Failure output states the operation and exit status,
then prints separate redacted stdout and stderr excerpts up to 12,000
characters, with full log paths; g03 also writes a failure report after its run
evidence directory exists. Secrets remain redacted and progress output omits
SQL statement text.

Focused verification:

```text
python3 tests/Phase13WindowsValidationMocks.py
Ran 14 tests in 0.011s — PASS (includes simulated slow-child heartbeat and
initializer/bootstrap failure status, stream/path reporting, and redaction)
python3 tests/Phase14WindowsPackageTests.py
Ran 18 tests in 0.032s — PASS (mocked g03 sequence prints ordered timestamped
checkpoints and retains successful fixtures)
python3 tests/Phase14RehearsalChecks.py
Ran 6 tests in 0.002s — PASS
python3 -m py_compile scripts/phase13/windows-db-validation.py scripts/phase14/WindowsExecution.py tests/Phase13WindowsValidationMocks.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/recover-windows-stage02.sh scripts/phase14/windows-execution.sh
PASS
git diff --check
PASS
```

The mocked g03 console output is not native validation. Windows Stage 02 remains
**BLOCKED**, Stages 03–08 remain **NOT RUN**, and accepted Phase 1.4 progress
remains **12%**. After owner publication, the operator should paste the full
console output if the command stops. If the report names `failure-report.txt`,
initializer/bootstrap logs, or `launcher.log`, those files can be supplied for
additional detail. Do not provide the DPAPI credential vault. No Stage D work,
database operation, fixture operation, or Git publication occurred.

## 2026-12-06 — Native g03 bootstrap failure and fix

The owner executed `./scripts/phase14/recover-windows-stage02.sh --g03` on
native Windows. Reported results: Stage 01 remains PASS; g03 preflight passed;
port 34140 initialization exited 0 in 2.8 seconds; initialized-data ACL
verification passed; offline bootstrap exited 1; Stage 02 is **BLOCKED** and
Stages 03–08 are **NOT RUN**. The failed `g03/34140` attempt remains preserved.

The decisive reported server error was:

```text
ERROR: 1290 The MariaDB server is running with the --skip-grant-tables option so it cannot execute this statement
```

The native error did not include a query or SQL line number. Source-order
analysis identifies the first grant-managed statement after the direct
`mysql.global_priv` edits as `REVOKE ... FROM PUBLIC`; the bootstrap invoked
`mysqld --bootstrap`, which is running with grant tables disabled. MariaDB
documents that `FLUSH PRIVILEGES` re-enables those tables under
`--skip-grant-tables` ([server option](https://mariadb.com/docs/server/server-management/starting-and-stopping-mariadb/mariadbd-options#skip-grant-tables),
[FLUSH PRIVILEGES](https://mariadb.com/docs/server/reference/sql-statements/administrative-sql-statements/flush-commands/flush)).
This confirms a bootstrap SQL ordering defect; no environment, ACL, credential,
or fixture identity failure was reported.

Correction: the offline bootstrap now issues `FLUSH PRIVILEGES;` after the
initial direct grant-table cleanup/root-host-and-authentication update and
before the approved PUBLIC-grant revocation statements. This leaves the
security checks and approved grant removal intact. Focused tests assert the
statement order and that fixture credentials are not present in the generated
bootstrap input. No migration SQL or schema was changed.

The existing checkpoint behavior retains the failed `g03/34140` tree and
creates a new isolated per-port attempt under `g03/replacements/` when the
owner resumes with the already-authorized recovery procedure. It does not
replace successful checkpoints or touch generations `f` and `g02`. No recovery
was rerun here. Stage 02 remains **BLOCKED** pending the owner-published source
and native Windows verification.

Focused validation after the correction:

```text
python3 tests/Phase13WindowsValidationMocks.py
Ran 15 tests in 0.011s — PASS
python3 tests/Phase14WindowsPackageTests.py
Ran 18 tests in 0.037s — PASS (actual working-tree source reconciliation and
mocked checkpoint sequence)
python3 tests/Phase14RehearsalChecks.py
Ran 6 tests in 0.002s — PASS
python3 -m py_compile scripts/phase13/windows-db-validation.py scripts/phase14/WindowsExecution.py tests/Phase13WindowsValidationMocks.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/recover-windows-stage02.sh scripts/phase14/windows-execution.sh
PASS
git diff --check
PASS
```

These results are offline only. No Windows operation, database access,
fixture change, Stage D implementation, or Git publication was performed.

## 2026-12-06 — Owner-reported native Windows Stage 02 PASS

The owner reran `./scripts/phase14/recover-windows-stage02.sh --g03` after the
bootstrap-order correction. The reported output confirms the previously failed
port 34140 attempt remained preserved and its replacement ran under
`g03/replacements/34140-attempt-01`. All 15 ports (34140–34154) passed system
table initialization, ACL verification, offline bootstrap, loopback startup,
root and application authentication, schema/SQL-mode/constraint checks,
PUBLIC grant checks, exact scoped-grant checks, and empty-schema checks. The
final preservation hash comparison for generations `f` and `g02` passed. The
script reported Stage 02 **PASS**, with Stage 01 **PASS** and Stages 03–08
**NOT RUN**. This is owner-reported native Windows evidence; Codex did not
execute Windows database operations. Stage C is not yet accepted and weighted
accepted Phase 1.4 progress remains **12%**.

The owner noted that the successful run's per-query output was excessive. The
console now suppresses repetitive SQL-operation messages and detailed
per-check progress for ports after the first-instance gate, while retaining
port 34140 detail, one fixture completion line per later port, and
15-second initializer/bootstrap heartbeats. Failure output remains
operation-specific with exit status, redacted stdout/stderr, and evidence
paths. Focused offline checks after this console adjustment:

```text
python3 tests/Phase13WindowsValidationMocks.py
Ran 15 tests — PASS
python3 tests/Phase14WindowsPackageTests.py
Ran 19 tests — PASS (includes concise-output policy, actual source
reconciliation, and mocked g03 checkpoint sequencing)
python3 tests/Phase14RehearsalChecks.py
Ran 6 tests — PASS
python3 -m py_compile scripts/phase13/windows-db-validation.py scripts/phase14/WindowsExecution.py tests/Phase13WindowsValidationMocks.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/recover-windows-stage02.sh scripts/phase14/windows-execution.sh
PASS
git diff --check
PASS
```

The output adjustment has not been executed natively on Windows. The next
authorized Windows work is Stage 03, using the approved numbered procedure;
preserve successful Stage 02 fixtures and evidence.

## 2026-12-06 — Optional verbose Windows rehearsal mode

Following the owner's report that default Stage 02 console output was too
large, the default remains concise. Added an explicit `--verbose` option to
each numbered Windows Stage C script and to the g03 recovery command. Verbose
mode restores detailed later-port and SQL progress and prints successful
captured SQL/application/initializer/bootstrap output; SQL statements,
passwords, and encrypted credentials remain suppressed. Failures include
detailed output regardless of mode. The operator may choose verbose mode when
investigating a failure or when successful operation-level output is useful.

Offline verification:

```text
python3 tests/Phase13WindowsValidationMocks.py
Ran 15 tests — PASS
python3 tests/Phase14WindowsPackageTests.py
Ran 20 tests — PASS (verbose argument parsing, detailed-output bypass,
concise default, source reconciliation, and mocked checkpoint flow)
python3 tests/Phase14RehearsalChecks.py
Ran 6 tests — PASS
python3 -m py_compile scripts/phase13/windows-db-validation.py scripts/phase14/WindowsExecution.py tests/Phase13WindowsValidationMocks.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/windows-execution.sh scripts/phase14/recover-windows-stage02.sh scripts/phase14/0*-windows-*.sh
PASS
git diff --check
PASS
```

Verbose behavior has not been run on native Windows. Stage 02 remains
owner-reported **PASS**; Stages 03–08 remain **NOT RUN**. The owner can use
`./scripts/phase14/03-windows-schema3.sh --verbose` for Stage 03 after the
reviewed change is published. No database or fixture operation was run, and
no Git publication or Stage D work was performed.

## 2026-12-06 — Owner-reported Stage 03 source-checkpoint failure and correction

The owner ran `./scripts/phase14/03-windows-schema3.sh --verbose`. The reported
status remained Stage 01 **PASS**, Stage 02 **PASS**, Stage 03 **FAIL**, and
Stages 04–08 **NOT RUN**. The output showed a clean Git checkout at
`31ac0b23b8e98a789668cf0866b59f1cc68b1bc9`, then failed with
`Checkout changed after the reviewed native build; preserve evidence and stop.`
This confirms that the old readiness gate demanded exact equality with the
source pin recorded at Stage 02, despite the intervening approved verbose-mode
script/test update. The error occurred before secret loading or Stage 03
database work. No Stage 03 database operation was attempted; the failure is a
test-harness checkpoint defect, not a MariaDB or migration failure.

### Correction and guards

The readiness gate now reconciles the current clean checkout against the
approved Linux test pin and the saved native build/source checkpoints. It
rejects paths outside the existing allowlist and verifies the unchanged
Migration 004 against both the Linux pin and Stage 01 evidence, including the
embedded migration bytes in the already-built executable. It preserves the
Stage 01 build revision separately from a later approved source checkpoint.

The exact known Stage 03 preflight failure has a narrow automatic retry path.
It requires Stage 01 and 02 to remain verified PASS, no active/interrupted
stage lock, matching recorded source/build pins, a clean descendant checkout,
approved path changes only, intact Stage 01 binaries/evidence, and unchanged
migration bytes. It hashes and preserves the failed Stage 03 evidence, stores a
source transition record, and starts the retry in a unique Stage 03 evidence
directory. It does not re-run Stage 01/02 or replace database fixtures. The
retry cannot handle any other failure reason; all other failures remain
blocked for review.

Changed source files: `scripts/phase14/WindowsExecution.py`,
`tests/Phase14WindowsPackageTests.py`,
`docs/phase1.4/NativeRehearsal.md`, and this milestone record. No SQL, schema,
database, fixture, or Stage D implementation changed.

Focused offline verification on Linux:

```text
python3 tests/Phase13WindowsValidationMocks.py
Ran 15 tests — PASS
python3 tests/Phase14WindowsPackageTests.py
Ran 22 tests — PASS (includes exact-failure retry preservation, rejection of
unapproved application changes, actual current Git diff reconciliation and
unchanged Migration 004 checks)
python3 tests/Phase14RehearsalChecks.py
Ran 6 tests — PASS
python3 -m py_compile scripts/phase13/windows-db-validation.py scripts/phase14/WindowsExecution.py tests/Phase13WindowsValidationMocks.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/windows-execution.sh scripts/phase14/recover-windows-stage02.sh scripts/phase14/0*-windows-*.sh
PASS
git diff --check
PASS
```

These checks are offline and do not establish native Windows Stage 03 success.
The owner must publish the reviewed correction before retrying the same command:
`./scripts/phase14/03-windows-schema3.sh --verbose`. The retry path verifies its
guards, records a new evidence attempt, and proceeds with Stage 03 only if all
guards pass. Preserve the original Stage 03 evidence. Current owner-reported
Windows state remains Stage 01 **PASS**, Stage 02 **PASS**, Stage 03 **FAIL**,
Stages 04–08 **NOT RUN**. Stage C is not accepted; accepted Phase 1.4 progress
remains **12%**. No native database test, actual database operation, Windows
execution, Stage D work, or Git publication was performed in this correction.

The first focused rerun after adding private ACL application to the new evidence
directory exposed a test-fixture defect: the retry unit fixture had no adapter
stub for that method. The offline fixture now models the adapter's `private()`
call; production ACL behavior was not weakened. The corrected package suite
then passed all 22 tests, along with module compilation and `git diff --check`.

## 2026-12-06 — Owner-reported Stage 03 schema 2 checkpoint and missing arguments

The owner reran `./scripts/phase14/03-windows-schema3.sh --verbose` at native
checkout revision `4d413448766fc83fa10179659f5a930bddf664e3`. The previously
failing source gate was reconciled successfully. Stage 01 and Stage 02 evidence
and fixture identities passed rechecks. The runner created and verified the
empty schema 2 on port 34140, then the schema 3 migration command exited 1 with
`003 requires an isolated fixture and the reviewed dataset and baseline
fingerprint.` Stage 03 remains **FAIL**; Stages 04–08 remain **NOT RUN**.

### Failure classification and state assessment

Confirmed defect: `WindowsExecution.py::stage03()` invoked Migration 003 with
only `--apply --to-version 3`, omitting required `--expected-dataset` and
`--expected-baseline-fingerprint` arguments. `MigrateMain.cpp` enforces these
arguments before creating `DatabaseConfig`, so Migration 003 did not connect to
or mutate a database. This does not indicate a schema or MariaDB compatibility
failure. The preceding schema 2 bootstrap and verification did succeed. Based
on the sequential stage loop, port 34140 is at verified schema 2 and port 34142
was not reached and remains empty. No recovery, shutdown, fixture replacement,
or destructive operation is needed for this specific failure.

### Correction and retry guard

Stage 03 now reads and validates the schema 2 dataset UUID and recorded version
2 schema fingerprint and supplies both to the Migration 003 command. A
source-controlled retry handles only the exact reported missing-baseline
preflight error. Before it changes the stage checkpoint, it verifies Stage 01
and Stage 02 evidence, the clean reviewed source ancestry and path allowlist,
Stage 01 binaries and embedded Migration 004, then performs read-only checks:
port 34140 must verify as schema 2 and its dataset/fingerprint are captured;
port 34142 must remain empty. The failed attempt directory and hashes are
retained. The resumed stage skips schema 2 creation only on port 34140, checks
its baseline again against the saved preflight identity, and continues with
schema 2 creation on port 34142. Migration 003 is never replayed after an
uncertain/partial attempt. Existing source/build revision distinctions remain
in place. No database SQL or Migration 004 bytes changed.

The first focused package run caught an assertion-index mistake in the new
offline test (CLI call arguments include both port and account before the tag).
The fixture assertion was corrected without changing production behavior. The
final focused Linux offline results were:

```text
python3 tests/Phase14WindowsPackageTests.py
Ran 24 tests — PASS (source reconciliation against the actual repository,
specific missing-baseline retry, preservation of failed evidence, refusal of
unapproved source changes, and Stage 03 baseline arguments/resume behavior)
python3 tests/Phase13WindowsValidationMocks.py
Ran 15 tests — PASS
python3 tests/Phase14RehearsalChecks.py
Ran 6 tests — PASS
python3 -m py_compile scripts/phase14/WindowsExecution.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/0*-windows-*.sh
PASS
git diff --check
PASS
```

These are offline results only. Windows Stage 03 remains owner-reported
**FAIL** pending publication and a successful owner-run retry. The next command
after publishing this correction is again
`./scripts/phase14/03-windows-schema3.sh --verbose`; its narrowly scoped
preflight will first prove the live schema 2 checkpoint and untouched peer
before allowing the migration command to proceed. Preserve all existing g03
fixtures, Stage 01/02 evidence and both Stage 03 failure attempts. Stage C is
not accepted; weighted accepted progress remains **12%**. No Windows execution,
native Linux database operation, Stage D work, or Git publication was performed.

## 2026-12-06 — Owner-reported Stage 03 retry evidence-path guard

The owner's next execution reported that the schema 2 retry preflight passed:
port 34140 was verified at schema 2, port 34142 was confirmed empty, and the
failed Migration 003 attempt was retained. The runner then stopped with
`Stage 03 retry evidence path is invalid; preserve state.` The Stage summary
reported Stage 01/02 **PASS**, Stage 03 **NOT RUN**, and Stages 04–08 **NOT
RUN**. The cause is confirmed in the runner: `begin()` validated only the
`03-source-retry-*` evidence name, while the new safe continuation correctly
uses `03-schema2-retry-*`. The failure happened before lock creation or any
further database command. No database recovery is required.

The validator now permits only the two explicit Stage 03 retry name formats and
continues to reject unsafe paths and retries for other stages. Added a focused
test that `begin()` accepts the schema 2 retry checkpoint and refuses a path
traversal value. Offline verification:

```text
python3 tests/Phase14WindowsPackageTests.py
Ran 25 tests — PASS
python3 -m py_compile scripts/phase14/WindowsExecution.py tests/Phase14WindowsPackageTests.py
PASS
git diff --check
PASS
```

No native operation or database access was performed. The latest owner-reported
status remains Stage 01/02 **PASS**, Stage 03 **NOT RUN** after read-only
preflight, and Stages 04–08 **NOT RUN**; the preceding Stage 03 migration
argument failure remains preserved in the stage's prior failure evidence. Once
this source correction is published, rerun the same command:
`./scripts/phase14/03-windows-schema3.sh --verbose`. Its retry preflight will
validate the saved schema 2 identity again before allowing Stage 03 to proceed.
Accepted Phase 1.4 progress remains **12%**; Stage C is not accepted.

## 2026-12-08 — Owner-reported Windows Stage 04 listener guard failure

The owner ran `./scripts/phase14/04-windows-backup-restore.sh`. Stage 01–03
remained **PASS**, Stage 04 became **FAIL**, and Stages 05–08 remained **NOT
RUN**. The failure was `The listener is not the expected fixture-owned loopback
endpoint.` This confirms the shared native fixture identity guard rejected the
listener row, but concise mode and the generic error omitted its port, expected
PID, and observed row. Source review shows the failing operation itself stops
before SQL. The summary does not identify which Stage 04 operation failed, so
prior backup or restore checkpoints could have completed. We must preserve the
evidence and cannot assume the restore targets are empty.

### Diagnostic and safe continuation correction

`process_identity()` now includes port, expected loopback listener row/PID and
observed listener rows in failures, independent of verbose output. Added a
Stage 04 retry limited to the recorded listener-identity error. Before it resets
the failed stage checkpoint, it verifies PASS evidence for Stages 01–03,
source/build ancestry and approved paths, Migration 004 equality and Stage 01
binary evidence. Its read-only database preflight checks identity on ports
34140–34143, verifies schema 3 on source ports 34140/34142 and requires both
restore targets 34141/34143 to remain empty. If any identity check fails or a
restore target contains data, it preserves the failed run and stops with the
new preflight evidence location. On success, it hashes the old `evidence/04`
contents from the immediately preceding failed attempt, records the verified
checkpoint and uses a new Stage 04 retry directory; repeated failures therefore
keep each attempt's evidence separately. It does not overwrite old backups or
fixture evidence.

Focused offline validation on Linux:

```text
python3 tests/Phase13WindowsValidationMocks.py
Ran 15 tests — PASS (listener diagnostics include port, expected and observed endpoint)
python3 tests/Phase14WindowsPackageTests.py
Ran 26 tests — PASS (Stage 04 listener retry preflight, source/restore checks,
failed-evidence preservation and retry evidence-directory acceptance)
python3 tests/Phase14RehearsalChecks.py
Ran 6 tests — PASS
python3 -m py_compile scripts/phase13/windows-db-validation.py scripts/phase14/WindowsExecution.py tests/Phase13WindowsValidationMocks.py tests/Phase14WindowsPackageTests.py
PASS
bash -n scripts/phase14/0*-windows-*.sh
PASS
git diff --check
PASS
```

No Windows commands or database operations were executed by Codex. Native Stage
04 remains **FAIL** until it passes. Owner-reported Stage 01–03 remain **PASS**;
Stages 05–08 are **NOT RUN**. After publication, the owner can rerun
`./scripts/phase14/04-windows-backup-restore.sh`; the narrowly scoped retry
first rechecks all identities and schema/restore state. If the listener
mismatch persists or any restore target is nonempty, it stops without attempting
the stage. Stage C remains unaccepted; weighted accepted Phase 1.4 progress is
**12%**.

## 2026-12-06 — Owner-reported native Windows Stage 03 PASS

After publishing the evidence-path guard correction, the owner reran Stage 03
and reported the final summary: Stage 01 **PASS**, Stage 02 **PASS**, Stage 03
**PASS**, and Stages 04–08 **NOT RUN**. The output included MariaDB's
`--ssl-verify-server-cert` warning for passwordless login; the Stage 03 result
nevertheless completed with PASS. This is owner-reported native Windows
evidence; Codex did not execute Windows commands or database operations.

The earlier source-checkpoint, missing schema 2 baseline arguments, and retry
evidence-path failures remain recorded as historical failures with their
preserved evidence. The corrected Stage 03 retry verified its schema 2
checkpoint and peer before continuing. Stage C remains in progress and is not
accepted until Stages 04–08 and the documented reconciliation criteria pass.
Accepted weighted Phase 1.4 progress remains **12%**. The next owner-run command
is `./scripts/phase14/04-windows-backup-restore.sh`; retain Stage 03 evidence and
do not repeat it unless a later integrity check requires review.

## 2026-12-08 — Owner-reported Stage 04 preflight confirms missing listener

After publishing the Stage 04 diagnostic/retry correction, the owner reran
`./scripts/phase14/04-windows-backup-restore.sh`. The retry preflight stopped on
port 34140 and reported expected listener `127.0.0.1` owned by PID 7296, but the
observed listener set was empty. The PID file still contains 7296. The preflight
therefore did not reach database identity checks or any SQL. No Stage 04 action
ran after this read-only preflight failure. The underlying immediate condition
is established: no process is listening on the expected endpoint. It is not yet
known whether PID 7296 exited, still exists without its listener, or the fixture
server was otherwise interrupted; additional verbose output from the same
listener query will not resolve that.

Current owner-reported statuses remain Stages 01–03 **PASS**, Stage 04
**FAIL**, and Stages 05–08 **NOT RUN**. Preserve all Stage 04 retry evidence and
fixture files. Before any retry, establish the process state for PID 7296 and
inspect the isolated fixture's MariaDB launcher/server log. Do not start or
restart the server, remove its PID file, shut down processes, or replace the
fixture as part of diagnosis. No database operation, Windows command, or
recovery action was executed by Codex.

The owner subsequently ran the read-only PowerShell `process-status` guard for
PID 7296 and reported `{"exists":false,"processId":7296}`. This confirms that
the MariaDB process has exited and the fixture PID file is stale. The reason
for process exit remains undetermined pending review of the fixture's
`launcher.log`; do not remove the PID file or restart the fixture until that
evidence is reviewed. Stage 04 remains **FAIL** and all fixture/retry evidence
must be preserved.

The owner then supplied the isolated `launcher.log` tail for port 34140. It
shows MariaDB 13.0.2 initialized InnoDB, bound `127.0.0.1:34140`, and reported
`ready for connections` under PID 7296. The supplied tail has no subsequent
normal-shutdown marker, crash/error report, or other explanation for process
termination. Combined with the read-only process-status result, the server
started successfully and later disappeared; the reason is still unknown. This
log does not justify restarting the fixture or removing its stale PID file.
Further verbose output from the rehearsal would not recover historical process
exit details. A read-only Windows last-boot check can establish whether the host
restarted since the fixture was launched; if it did not, further recovery
analysis is needed before any restart. Preserve all existing fixture and Stage
04 evidence. Any unexpected server restart/recovery remains outside the current
authorization and requires separate approval.

### Approval Requested — Restart existing isolated fixtures after host reboot

The owner reported Windows `LastBootUpTime` as Sunday, 2026-12-06 02:13:22 AM.
The MariaDB launcher log shows port 34140 started at 2026-12-06 01:04:16 and
reached ready state. Thus the host rebooted about 69 minutes after fixture
startup, which explains why the detached server process and listener disappeared
while the PID file remained. This confirms the environmental cause of the
missing listener.

Request authorization for one guarded restart/recovery of only the already
provisioned isolated Windows Stage C fixtures on ports 34140–34154 using their
existing `g03` datadirs. The procedure will verify the recorded fixture
generation, executable/version, data-directory ACL, process state and listener
availability for every target; archive each stale PID marker without deleting
it; start only fixtures whose process is confirmed absent; and verify each
server's exact identity, schema, account grants and loopback listener. It will
preserve all datadirs, existing backups, logs, Stage 01–03 PASS evidence, and all
Stage 04 failure/reconciliation evidence. It will not reseed, restore, drop or
replace any fixture, nor modify development/user databases. Normal MariaDB
startup may perform its built-in crash recovery against the existing fixture
datadirs. If any target is occupied, process state is unexpected, identity or
grant differs, or startup reports an error, the procedure will stop and retain
all evidence without attempting further recovery. On successful restart, the
already implemented Stage 04 read-only retry gate will verify schema 3 and
restore-target emptiness before allowing the backup/restore stage to continue.

No fixture process restart or stale PID-file change was performed by Codex at
that point. Stage 04 remained **FAIL** pending owner authorization and native
verification.

## 2026-12-08 — Standing fixture restart authorization and shared readiness

### Owner-reported evidence and authorization

The owner reported Windows `LastBootUpTime` as 2026-12-06 02:13:22 AM. The
preserved launcher log recorded port 34140 reaching ready state at 01:04:16 AM;
the owner also confirmed PID 7296 no longer existed. This establishes a host
restart between fixture startup and Stage 04 retry, leaving a stale PID marker.
It explains the prior missing-listener failure. It does not establish any
interrupted SQL write: the failed Stage 04 listener retry stopped in preflight
before it issued SQL.

The owner then authorized automatic startup/restart of previously provisioned,
verified isolated TaskCompass Phase 1.4 fixtures on Linux and Windows throughout
the milestone, including MariaDB's normal built-in crash recovery. The standing
authorization excludes development/user databases, unrelated services, fixture
replacement, destructive recovery, reseeding, backup restoration, and replay of
an uncertain database operation. The authorization is recorded permanently in
[AGENTS.md](../../AGENTS.md) and [NativeRehearsal.md](../phase1.4/NativeRehearsal.md).

### Implemented

- Added `scripts/phase13/DatabaseReadiness.py`, a shared fail-closed lifecycle
  coordinator used by both native adapters.
- Linux and Windows adapters distinguish a verified running instance, a safely
  stopped fixture, and ambiguous/conflicting process/listener states. They
  validate fixture permissions, configuration, executable, listener and exact
  process ownership/arguments before reusing or starting a server.
- A stopped fixture starts with its existing data directory/configuration and a
  bounded startup wait. Stale PID markers are renamed to unique evidence names;
  Linux stale socket markers are also preserved. Reused PIDs, matching server
  processes without expected listeners, and unexpected listeners block startup.
- Windows Stage C reads and validates each sealed fixture marker before readiness,
  then rechecks the saved account/database/server identity and exact grants on
  every fixture access. The Stage 04 read-only retry still checks schema 3 on
  source fixtures and emptiness of both restore targets before the stage proceeds.
- Successful Stage 01–03 checkpoints, all generations f/g02/g03, prior failed
  fixtures, Stage 04 evidence and backups are not rewritten by readiness logic.
  Restart does not trigger a seed, restore, migration or other database command.
- Added the implementation/test paths and `AGENTS.md` to Stage C's reviewed
  source-transition allowlist. Migration 004 bytes remain pinned and compared to
  the Linux-tested migration SQL.

### Focused offline verification

Executed on Linux (no MariaDB process or database connection):

```text
python3 tests/DatabaseReadinessTests.py
Ran 10 tests in 0.004s — OK
python3 -m py_compile scripts/phase13/DatabaseReadiness.py scripts/phase13/linux-db-validation.py scripts/phase13/windows-db-validation.py scripts/phase14/WindowsExecution.py tests/DatabaseReadinessTests.py
PASS
git diff --check
PASS
```

The tests cover already-running instances, reboot/stopped continuation, stale
PID preservation, PID reuse, unexpected listeners, startup failure and timeout,
post-start identity/grant/journal mismatch blocking, checkpoint nonmutation,
and Linux/Windows adapter observations. These are offline callback/platform
adapter tests; they do **not** establish native Windows restart behavior.

The first Stage C package run found that `scripts/phase13/linux-db-validation.py`
was missing from the Windows source reconciliation allowlist. After adding that
specific reviewed path, the test correctly flagged the two new untracked
allowlisted files in its final clean-tree assertion. That assertion now checks
untracked paths against the same exact allowlist; the runner itself still
requires a clean published checkout. Reconciliation was then exercised against
the actual Linux pin, Stage 01 build pin and current tree.

Final focused commands and results:

```text
python3 tests/Phase14WindowsPackageTests.py — 26 tests, OK (includes actual-tree source reconciliation)
python3 tests/Phase13WindowsValidationMocks.py — 15 tests, OK
python3 tests/DatabaseReadinessTests.py — 10 tests, OK
python3 -m py_compile scripts/phase13/DatabaseReadiness.py scripts/phase13/linux-db-validation.py scripts/phase13/windows-db-validation.py scripts/phase14/ProvisionFixture.py scripts/phase14/WindowsExecution.py tests/DatabaseReadinessTests.py — PASS
git diff --check — PASS
```

Reviewed the Stage 04–08 call paths: database clients use `WindowsRehearsal.fixture`
or its CLI/SQL/backup/restore wrappers, so the common adapter readiness check
precedes database access. Their stage-specific schema, target-empty, backup hash,
migration journal and restoration checks remain in place. No stage contains a
generic retry loop for SQL or migration operations. Native Windows Stages 04–08
remain unverified; Stages 01–03 remain owner-reported PASS; Stage 04 remains
**FAIL** until rerun natively. Stages 05–08 remain **NOT RUN**. Accepted weighted
progress remains **12%**. No Stage D work began.

### Current Windows handoff

After the reviewed source correction is published, execute only:

```bash
./scripts/phase14/04-windows-backup-restore.sh --verbose
```

The existing Stage 04 listener retry gate will validate successful Stage 01–03
evidence and current schema/empty-target contents. The fixture accessor will
restart only verified stopped g03 fixtures, preserve stale PID evidence, and
recheck identities/grants. If any fixture or retry checkpoint is ambiguous, it
will stop with diagnostics and retain Stage 04 FAIL. This is source preparation
only; Codex did not restart a database, perform native Windows validation, alter
fixture contents, or publish changes. Stop for owner review before publication.

## 2026-12-08 — Owner-reported Windows Stage 04 resumed after reboot

The owner executed:

```text
./scripts/phase14/04-windows-backup-restore.sh --verbose
```

The clean source reconciliation passed against Linux-tested pin ancestry and
the Stage 01 build pin; Migration 004 matched its recorded bytes. The Stage 04
retry gate confirmed all four target process identities, verified schema 3 on
source ports 34140 and 34142, and confirmed ports 34141 and 34143 were empty.
For ports 34140–34143, the runner found absent server processes/listeners and
stale PID markers. It archived the markers under the respective fixture roots
as `server.pid.stale-20261208T220040Z-8080`, `...220050Z...`,
`...220100Z...` and `...220110Z...`, then restarted the same fixture data
directories using their recorded MariaDB 13.0.2 executable and option files.
All four servers passed process/listener checks and authenticated database,
schema, version, SQL mode and grant verification. The server logs reported
MariaDB's normal Aria/InnoDB/table crash recovery before readiness. Stage 04
then captured schema 3 backups, restored them to the two empty targets, and
verified the restored schema and migration plans.

The runner's final summary reported **01 PASS, 02 PASS, 03 PASS, 04 PASS** and
**05–08 NOT RUN**. The owner-reported Stage 04 evidence directory is
`build-phase14-native-windows/evidence/04-listener-retry-20261208T220152Z-8080`;
the prior failure/reconciliation evidence and stale PID markers remain
preserved. This is native Windows owner-reported verification, not a Codex-run
test. No fixture was replaced, reseeded or restored outside Stage 04's approved
empty restore targets. Stage C is still not formally accepted; accepted weighted
Phase 1.4 progress remains **12%**. Continue with Stage 05 under the existing
authorization and shared readiness rules; do not rerun Stages 01–04.

## 2026-12-08 — Owner-reported Stage 05 evidence handoff failure and correction

The owner ran `./scripts/phase14/05-windows-migrate.sh --verbose` after Stage
04 passed. The stage stopped with `Missing fixture evidence:
.../evidence/04/seal-34140.json`; Stages 01–04 remained **PASS**, and Stages
06–08 remained **NOT RUN**. This was a runner path bug: Stage 04's successful
retry saved its sealed backup evidence in the retry directory recorded in its
PASS checkpoint, while Stage 05 hardcoded the original `evidence/04` directory.

`source_record()` now first verifies Stage 04's recorded evidence tree against
its PASS hashes, then reads the seal from that recorded directory. The exact
Stage 05 missing-seal failure occurs in the focused DDL gate before its restore
or migration writes. A narrowly scoped continuation retains and hashes the
failed Stage 05 evidence, verifies the prior Stage 01–04 PASS checkpoints and
reviewed source/build ancestry, and starts Stage 05 in a fresh evidence
directory. It does not rerun Stages 01–04 or infer/replay an interrupted write.
Other Stage 05 failures still require inspection and recovery review.

Focused offline verification on Linux:

```text
python3 tests/Phase14WindowsPackageTests.py
Ran 27 tests — PASS, including Stage 05 seal lookup from a recorded Stage 04 retry directory
python3 -m py_compile scripts/phase14/WindowsExecution.py tests/Phase14WindowsPackageTests.py
PASS
git diff --check
PASS
```

This does not establish native Windows behavior. The owner-reported Stage 05
attempt did not reach the two-mode DDL gate or apply migration 004. Stage 05 is
still **FAIL** pending the corrected native retry; Stages 01–04 remain
owner-reported **PASS**, and Stages 06–08 remain **NOT RUN**. Preserve all
previous evidence. After committing/publishing this correction, rerun only
`./scripts/phase14/05-windows-migrate.sh --verbose`.

### Required follow-up before Stage 06

Before Stage 06 begins, inspect and correct the validation checkpoint handoff
design across the remaining stages. Downstream stages must use a shared
checkpoint accessor that reads the evidence directory recorded by the prior
PASS stage, verifies its saved hashes, and never assumes the default numbered
directory. Add offline coverage proving that a downstream stage can consume a
valid checkpoint produced in a retry directory. This requirement was raised
after Stage 05 exposed the hardcoded Stage 04 evidence path; it is pending
review and implementation and must be included in the next Stage 06 work
prompt. It does not change the current Stage 05 retry scope.

## 2026-12-08 — Owner-reported Stage 05 DDL probe fixture mismatch

The owner reran `./scripts/phase14/05-windows-migrate.sh --verbose` after the
seal-path correction. Stage 05 passed source reconciliation, the retry
preflight, and fixture readiness, then failed on
`ddl-gate-probe-34144-duplicate-scheduled`: the runner expected duplicate-key
error **1062** but MariaDB returned **1452**, `allocationTask` foreign-key
failure. In the focused DDL gate, the first nine Migration 004 DDL statements
had already run on disposable gate fixture 34144; these DDL statements commit
individually. The failed insert did not create the requested allocation rows.
The Stage 05 sequence applies Migration 004 to source fixtures 34140 and 34142
only after the focused gate completes, so that source migration was not
reached. Stage 05 is **FAIL**; Stages 01–04 remain **PASS**; Stages 06–08
remain **NOT RUN**.

The defect is in the probe setup. The gate restored its disposable clone from
the empty schema 3 backup on port 34140, but the probe references the seeded
task/context/work identifiers from port 34142. Thus the task foreign key
failed before the duplicate-allocation constraint could be exercised. The
offline correction now uses the sealed populated 34142 backup for both DDL
gate clones, inserts a scoped temporary `ApplicationUser` inside each probe
transaction for preference cases, and compares row counts before and after
the probes rather than requiring a populated fixture to be empty. The probe
file is added to the reviewed Stage C source-path allowlist.

The current native Stage 05 attempt is not replayable as-is: port 34144 holds
the first nine DDL changes from the failed gate attempt. Its original evidence
and fixture state must be inspected and preserved. A future continuation must
verify the recorded Stage 04 backup and Stage 05 journal/checkpoint state,
then use only the authorized gate-fixture recovery procedure. It must not
reapply DDL directly to the partially changed fixture or repeat source
migration 004. No native database inspection or recovery was performed by
Codex.

Focused offline verification on Linux:

```text
python3 tests/Phase14RehearsalChecks.py — 6 tests, PASS
python3 tests/Phase14WindowsPackageTests.py — 28 tests, PASS
python3 -m py_compile scripts/phase14/WindowsExecution.py scripts/phase14/Schema4ProbePlan.py tests/Phase14WindowsPackageTests.py — PASS
git diff --check — PASS
```

### Recovery decision needed before another Stage 05 run

The ordinary Stage 05 command cannot safely resume: its restore helper requires
an empty target, while port 34144 now contains the first nine committed DDL
changes. Do not rerun Stage 05 or manually apply/drop DDL.

Prepared recovery target: **only** the disposable DDL-gate database on loopback
port 34144 in the recorded g03 fixture. A recovery command must first verify
the exact Stage 05 error evidence, intact Stage 01–04 PASS checkpoints, schema
3 on both source fixtures, Stage 04's hash-verified populated backup from port
34142, the exact partial schema produced by Migration 004 statements 1–9 on
34144, and zero committed probe rows. It must save/hash a pre-recovery
schema/data dump and retain the failed attempt. Only then may it drop the
verified gate tables on 34144 and let Stage 05 restore the sealed populated
backup to its normal disposable gate targets and rerun the gate. It must not
drop the database, alter ports 34140/34142, replace fixture directories, or
replay Migration 004 on the source fixtures. Any state mismatch or interrupted
cleanup stops for inspection.

The fixed drop list is the 12 schema 3 tables plus the four tables created by
the first nine DDL statements: `Allocation`, `ApplicationUser`,
`CommandRecord`, `Context`, `Dataset`, `DatasetPlanning`, `LocalChange`,
`MigrationAttempt`, `Objective`, `Pillar`, `Project`, `SchemaMigration`,
`Task`, `TaskContext`, `UserPreference`, and `WorkEntry`. Cleanup would run
with `FOREIGN_KEY_CHECKS=0` only in that authenticated connection, followed by
an empty-schema check; the existing Stage 05 restore would then use the sealed
34142 backup.

### 2026-12-08 — Guarded Stage 05 recovery prepared

The code now has a separate explicit recovery entry point:

```sh
./scripts/phase14/05-windows-migrate.sh --recover-ddl-gate --verbose
```

It is intentionally not the normal Stage 05 command. Before any DDL cleanup it
checks the recorded exact 1452 failure and its first-probe evidence, Stage
01–04 PASS evidence, source ancestry and approved source paths, Stage 04's
hash-verified populated 34142 backup, schema 3 on source fixtures 34140/34142,
the untouched empty peer 34145, and the exact 16-table partial schema and
expected row/column checkpoint on 34144. It captures and hashes a dump of
34144 before dropping its fixed table list. It confirms the target is empty
before resetting Stage 05's failure checkpoint and invoking the regular Stage
05 flow, which restores the sealed populated backup and reruns the gate.
Interrupted cleanup is resumable only from the recorded recovery marker and an
empty target; any unexpected partial state stops for inspection. No live
database, source fixture, database account, or fixture directory is altered by
the preparation work.

Offline validation on Linux after preparing the recovery path:

```text
python3 tests/Phase14RehearsalChecks.py — 6 tests, PASS
python3 tests/Phase14WindowsPackageTests.py — 29 tests, PASS
python3 -m py_compile scripts/phase14/WindowsExecution.py scripts/phase14/Schema4ProbePlan.py tests/Phase14WindowsPackageTests.py — PASS
bash -n scripts/phase14/05-windows-migrate.sh — PASS
git diff --check — PASS
```

These checks do not establish native Windows behavior. Codex has not run the
recovery command and has not accessed or modified the Windows database. It
will drop only the previously enumerated 16 tables on the verified isolated
34144 gate fixture, capture the pre-recovery dump, and then resume Stage 05.
The command can also apply migration 004 to source fixtures 34140 and 34142
after the focused gate passes; that is the normal authorized Stage 05 work,
but it has not yet occurred in the reported failed attempt.

**Approval Requested — execute one-time Stage 05 DDL-gate recovery.** Approve
running the exact command above on the native Windows MSYS2 UCRT64 host against
the recorded g03 fixture. This authorizes the guarded checks, pre-recovery dump,
drop of the fixed 16-table list only on isolated database port 34144, restore
from the verified Stage 04 backup, and continuation of Stage 05. Recovery stops
on any mismatch or unexpected interrupted state; evidence and the partial
fixture are retained for inspection. This is destructive recovery and a
backup restore outside standing restart authorization. Until approved, preserve
the evidence and fixtures and do not run either normal Stage 05 or the recovery
command.

### 2026-12-08 — Recovery preflight casing correction

The owner ran the approved recovery command at source revision
`78d38799e700a6f7b3c60cd4b3e660fce99b6c4d`. Git/source checks, readiness,
schema 3 checks for ports 34140/34142, and the empty-peer check for 34145 all
passed. The read-only table inventory on 34144 returned the exact expected 16
partial-gate tables, but MariaDB on Windows returned their names in lowercase
(for example `allocation`, `taskcontext`), while the recovery guard compared
them case-sensitively against the canonical mixed-case SQL names. It stopped
at this preflight comparison. It had not yet dumped or dropped any tables and
had not altered the Stage 05 checkpoint; no recovery cleanup or restore ran.

The guard now compares table names case-insensitively while retaining the
fixed canonical table list for the later drop statement. An offline regression
check covers lowercase and canonical names. This correction has not been
validated on Windows. After reviewing and committing the correction, rerun the
same explicit command:

```sh
./scripts/phase14/05-windows-migrate.sh --recover-ddl-gate --verbose
```

The command must repeat all preflight checks and stop if the observed schema
or evidence differs. No manual SQL cleanup and no ordinary Stage 05 rerun.

### 2026-12-08 — Owner-reported successful-probe stderr false negative

The owner ran the approved recovery command at source revision
`47487e9c4f06952a18c0e7673e20c04d30087b1d`. The recovery preflight passed,
preserved the prior failed evidence, captured a 40,104-byte pre-recovery dump,
and removed only the verified 16 tables on isolated port 34144. The retry
restored the populated Stage 04 backup and applied the first nine Migration
004 DDL statements to the gate fixture. The duplicate scheduled,
duplicate-unallocated, and duplicate-context probes each returned the expected
1062 error. The `different-contexts` probe returned exit 0 and the expected
stdout `2`, but its result verifier rejected the MariaDB client warning on
stderr: `WARNING: option --ssl-verify-server-cert is disabled, because of an
insecure passwordless login.` This is a probe-result validation defect. The
successful SQL result was correct; the migration did not reach source fixtures
34140/34142, and Stage 05 remains **FAIL**. Stages 06–08 remain **NOT RUN**.

The offline correction accepts only that exact warning line for successful
probe results and still rejects other stderr output. The recovery guard now
recognizes this specific false-negative evidence as well as the original 1452
FK failure. For this case it requires the first three expected 1062 probes,
`different-contexts` stdout `2`, exactly the known client warning, no later
probe or source-migration output, the exact 16-table partial DDL shape, and
the populated baseline counts `Task=9`, `Context=1`, `Allocation=0`,
`ApplicationUser=0`, `UserPreference=0`. It then follows the existing
preserve-dump, fixed-table-drop, empty-check and sealed-backup restore flow.
The code has not accessed the native Windows evidence or database.

Offline Linux validation after the correction:

```text
python3 tests/Phase14RehearsalChecks.py — 6 tests, PASS
python3 tests/Phase14WindowsPackageTests.py — 29 tests, PASS
python3 -m py_compile scripts/phase14/WindowsExecution.py scripts/phase14/Schema4ProbePlan.py tests/Phase14WindowsPackageTests.py tests/Phase14RehearsalChecks.py — PASS
git diff --check — PASS
```

This does not establish native Windows behavior. The reported native failure
is in evidence directory
`05-ddl-gate-retry-20261208T231729Z-12516`; port 34144 is expected to contain
the populated seeded data and the nine committed gate DDL changes. Preserve
the original evidence and do not run the normal Stage 05 command. After this
source correction is committed and available on Windows, inspect the exact
journal and evidence again, then use the recovery command below only with the
approval recorded for this new recovery instance.

**Approval Requested — repeat Stage 05 DDL-gate recovery.** Approve one run of
`./scripts/phase14/05-windows-migrate.sh --recover-ddl-gate --verbose` on the
same isolated native g03 fixture. It will require the exact false-negative
probe evidence and populated partial-schema checkpoint, preserve a new
pre-recovery dump, drop only the fixed 16 tables on loopback port 34144, verify
the schema is empty, restore the hash-verified populated Stage 04 backup, and
resume Stage 05. It will stop on any evidence, identity, row-count, schema,
source or interrupted-operation mismatch. Ports 34140 and 34142 will not be
cleaned or restored as part of recovery; source migration 004 is reached only
after the focused DDL gate passes.

### 2026-12-08 — Stage 05–08 pre-recovery review and harness corrections

The owner authorized one additional guarded DDL-gate recovery on isolated
port 34144, and directed that source publication wait for a comprehensive
review. Codex did not access the native Windows evidence or database, did not
run recovery, and did not change fixture or source data. Stage 01–04 PASS
records and all earlier failure evidence remain in place.

#### Comparison with the executed Linux Stage C sequence

The Linux completion record documents two independently restored populated
schema 3 gate clones (34144 and 34145), nine individual expansion DDL
statements checked under strict mode and strict mode plus
`PAD_CHAR_TO_FULL_LENGTH`, all eleven focused probes on both clones, committed
row-count comparison before/after, then migration 004/verification/repeat
refusal and persisted outcome checks on 34140 and 34142. Windows follows that
same ordering and target separation in `run_focused_gate()` and `stage05()`.
The Windows runner uses the same `Schema4ProbePlan.py`, migration SQL, seed
identifiers, expected TSV, and sealed populated Stage 04 backup. Its
platform-specific boundaries are byte subprocess capture, MariaDB 13.0.2
client output, Windows table-name casing, and MSYS2 path/argument conversion.
There is no separate checked-in Linux Stage 05 driver to diff against; this
comparison uses the successful Linux execution record and the authoritative
native rehearsal procedure. The corrected Windows-only result wrapper now
normalizes returned SQL row output to LF while retaining raw CRLF evidence,
allows only the exact client SSL notice, and treats SQL error alternatives as
alternatives. The table-casing normalization was already added after the
previous recovery preflight. Native argument conversion and filesystem
behavior still require owner validation on Windows.

#### Probe review

Every focused probe runs in one client session with `START TRANSACTION` and
an explicit trailing `ROLLBACK`; fixture setup inserts the probe user in that
same transaction. Expected success stdout is exact (`2`, `3`, or the expected
deadline TSV); expected SQL failures require one exact error code, empty
stdout, and the intended duplicate index where applicable. The runner checks
seeded task/context/allocation/user/preference counts before the probes and
requires the same counts afterward.

| Focused case | Seed prerequisite and operation | Expected result |
| --- | --- | --- |
| `duplicate-scheduled` | Seeded dataset and task `...0003`; two contextless allocated rows for 2099-01-01 | 1062, `allocationContextlessOngoing` |
| `duplicate-unallocated` | Same task; two contextless unallocated rows with NULL date | 1062, `allocationContextlessOngoing` |
| `duplicate-context-scheduled` | Seeded context `...0002`; two same-task allocations on the same day/context | 1062, `allocationOngoing` |
| `different-contexts` | Same task/day, one contextless and one in seeded context | exit 0, stdout `2` |
| `sentinel` | Same task; 1000-01-01 scheduled row and NULL-date unallocated row | exit 0, stdout `2` |
| `history-exclusion` | Insert an active dated row, resolve it as `missed` with explicit date, then insert a replacement active row | exit 0, stdout `2` |
| `tombstone-exclusion` | Insert dated row, soft-delete it, then insert another active row in the same slot | exit 0, stdout `2` |
| `preference-overlap` | Transaction-local user; user, dataset, and application scopes for one preference key | exit 0, stdout `3` |
| `preference-duplicate` | Transaction-local user; duplicate user-scope key | 1062, `preferenceActiveUser` |
| `preference-duplicate-dataset` | Transaction-local user; duplicate dataset-scope key | 1062, `preferenceActiveDataset` |
| `preference-duplicate-application` | Transaction-local user; duplicate application-scope key | 1062, `preferenceActiveApplication` |

Stage 07's additional raw-SQL probe cases are reviewed against the same
transaction/result contract:

| Probe family | Cases | Fixture dependency | Expected result |
| --- | --- | --- | --- |
| Cross-task composite foreign keys | `replacement-cross-task`, `work-cross-task`, `cross-dataset-task` | Seeded task 003, task 004 allocation, and WorkEntry 016 on the completed task; cross-dataset case creates a transaction-local second dataset | 1452; stdout empty |
| Allocation CHECK constraints | `unallocated-dated`, `no-resolution-metadata`, `priority-zero` | Existing task 003 allocation from schema 4 migration | 4025; stdout empty |
| Deadline successes | `fixed-midnight`, `floating-midnight`, `date-only` | Seeded task 003 | Exit 0 with exact `SUCCESS_ROWS` TSV |
| Deadline CHECK constraints | `negative-time`, `long-time`, `fixed-missing-zone`, `floating-with-zone`, `time-without-date` | Seeded task 003 | 4025; stdout empty |
| Preference scope CHECK | `preference-bad-scope` | Transaction-local user and dataset | 4025; stdout empty |
| Reader DML denial | `reader-cannot-write` | Reader has SELECT only; targets seeded task 003 | 1142; stdout empty; query is only `UPDATE Task` |

The remaining `CASES` entries in this Stage 07 plan include the eleven focused
cases in the preceding table, so the full plan is 27 transactional cases.
The Stage 07 runner also separately attempts reader CREATE TABLE and accepts
one denial code (1142 or 1044), then requires zero matching table rows and
compares the before/after ordered row dumps. A denial failure never triggers
cleanup.

DDL probes also depend on source task/context rows. The exact populated gate
baseline is required (`Task=9`, `Context=1`, and zero Allocation,
ApplicationUser and UserPreference rows) before testing. Source migration 004
remains ordered after both gate clones pass. The owner-reported successful
native run applied it on 34140 and 34142 after the focused gate passed.

Review of the broader `Schema4ProbePlan.py` found that Stage 07's
`reader-cannot-write` query inherited the common prefix, which first inserted
an `ApplicationUser`. That could make the read-only test fail before the
intended task update. The query now has its own read-only transaction setup
and attempts only `UPDATE Task`; it does not insert the probe user.
Stage 07's direct reader DDL guard passes `(1142,1044)` as alternatives. The
SQL wrapper incorrectly treated that tuple as a required sequence; it now
requires exactly one error whose code is one of the alternatives. Additional
SQL errors still fail, and unrecognized MariaDB warning diagnostics fail
without being removed from captured stderr.

#### Windows output, warnings and paths

Successful SQL protocol output now returns LF-normalized bytes for comparisons
while saving the unmodified stdout/stderr bytes as evidence. Probe success
verification allows only the exact known MariaDB client SSL warning. SQL
commands reject other warning diagnostics; expected-error probes still require
exactly one error code and successful commands reject `ERROR` diagnostics even
if a client exits zero. SQL errors and their full raw stderr remain captured.
CRLF normalization is limited to returned SQL protocol output and warning-line
classification; sealed dumps and saved evidence are not rewritten.

The shared `checkpoint_path(stage)` accessor now resolves the recorded
`evidenceDirectory` from a PASS record, rejects unsafe/reparse/symbolic paths,
hashes the full evidence tree, and returns that verified directory. Stages
05–08 use it for Stage 01 build artifacts, Stage 04 seals/backups and Stage 08
summary lookup; normal stage dependency checks also use the same accessor.
The one remaining `evidence/04` literal in Stage 05 is an exact historical
failure-reason matcher for the already-recorded seal-path defect, not a
checkpoint lookup.

#### Offline validation and limits

The new offline package simulation runs the complete Stage 05 call sequence:
two clone restores, both nine-statement SQL-mode passes, all eleven probes on
each clone, exact success/error protocol verification, rollback row-count
checks, source applies/verifications/repeat refusals on 34140 and 34142, and
the persisted deadline/completed-task outcome comparisons. Additional offline
checks cover LF/CRLF handling, raw evidence preservation, known/unknown client
warnings, one-of-two SQL error alternatives, reader probe statement shape,
retry-directory checkpoint resolution and evidence hash changes.

Agent-executed Linux checks:

```text
python3 tests/Phase14RehearsalChecks.py — 7 tests, PASS
python3 tests/Phase14WindowsPackageTests.py — 34 tests, PASS
python3 -m py_compile scripts/phase14/WindowsExecution.py scripts/phase14/Schema4ProbePlan.py tests/Phase14WindowsPackageTests.py tests/Phase14RehearsalChecks.py — PASS
bash -n scripts/phase14/05-windows-migrate.sh — PASS
git diff --check — PASS
```

The sequence simulation is mocked offline coverage; it does not establish
MariaDB behavior, subprocess behavior on native Windows, MSYS2 conversion,
Windows filesystem casing, or native Windows Stage 05 success. Native Windows
Stage 05 is now owner-reported PASS below. No Linux database regression was
rerun. The focused corrective changes were published by the owner before the
native run.

#### Recovery authorization and handoff

The owner's approval covers one additional run of
`./scripts/phase14/05-windows-migrate.sh --recover-ddl-gate --verbose` after
these changes are published, only against the verified isolated g03 fixture
on port 34144. The recovery may capture/hash a new dump, drop only the fixed
16 gate tables on that port, verify emptiness, restore the sealed populated
Stage 04 backup, and continue Stage 05. It must not clean or restore source
fixtures 34140 or 34142. Their Migration 004 execution remains authorized only
after the focused gate passes. Stop if any exact evidence, identity, table,
row-count, backup, source-pin or interrupted-operation guard fails. This
authorization was exercised by the owner-reported run below. Codex did not
publish changes or execute native Windows validation.

### 2026-12-08 — Owner-reported legacy checkpoint field mismatch

After reviewing the proposed corrections, the owner ran the authorized
recovery command. It stopped immediately with
`Stage 01 has no recorded evidence directory.` No database identity checks,
dump, DDL or restore ran in this invocation. The stop came from the new shared
checkpoint accessor requiring a field that the existing Stage 01 PASS journal
does not contain. The previous accessor had permitted the legacy numbered
directory `evidence/01` when that field was absent. The offline coverage used
only newer PASS records containing `evidenceDirectory`, so it did not model
the persisted journal format being recovered.

The accessor now resolves the legacy numbered directory only when the PASS
record lacks the path field and the entire directory tree exactly matches the
saved `evidenceSha256` map. A present but unsafe, missing or mismatched recorded
path remains a hard failure; the fallback is never used in those cases. The
PASS record and directory are not rewritten. An offline regression covers
successful legacy resolution, hash mismatch rejection and rejection of a bad
recorded path.

Focused Linux validation after this correction:

```text
python3 tests/Phase14WindowsPackageTests.py — 34 tests, PASS
python3 -m py_compile scripts/phase14/WindowsExecution.py tests/Phase14WindowsPackageTests.py — PASS
git diff --check — PASS
```

No Windows or database operation was performed by Codex. This compatibility
fix has not been published or natively validated. The owner-authorized single
recovery run remains unused: the reported invocation stopped before database
operations. After review and publication, the same guarded recovery command
can be run once. It must still preserve all Stage 01–04 evidence and stop if
the saved hash map does not exactly verify the legacy numbered directory.

### 2026-12-09 — Owner-reported native Windows Stage 05 PASS

The owner reports that `./scripts/phase14/05-windows-migrate.sh
--recover-ddl-gate --verbose` completed Stage 05 successfully after the
legacy checkpoint compatibility correction was published. The run preserved
the prior evidence, performed the authorized guarded recovery on isolated
port 34144, passed both DDL-gate modes, and then applied and verified
Migration 004 on source fixtures 34140 and 34142. The run ended with:

```text
Windows Stage C results
01 PASS
02 PASS
03 PASS
04 PASS
05 PASS
06 NOT RUN
07 NOT RUN
08 NOT RUN
```

The owner supplied excerpts rather than the full console log. The displayed
duplicate-entry errors are expected negative probes: duplicate scheduled and
unallocated allocation rows returned MariaDB error 1062 for
`allocationContextlessOngoing`; duplicate context-scheduled allocations
returned 1062 for `allocationOngoing`; and duplicate user, dataset, and
application preferences returned 1062 for `preferenceActiveUser`,
`preferenceActiveDataset`, and `preferenceActiveApplication`, respectively.
For these cases the expected stdout is empty. The runner requires exactly the
expected error code and index name, permits only the known MariaDB SSL client
warning, and verifies transaction rollback and unchanged fixture row counts.
The run continued through success probes (including the expected counts 2
and 3), rollback counts (`9, 1, 0, 0, 0`), both source migrations and their
schema 4 verification, repeat-migration refusal, and persisted outcome checks.

This is owner-reported native Windows evidence; Codex did not execute the
Windows command. Stage 05 is now **PASS**. Stage 06–08 Windows validation and
Stage C formal acceptance remain pending. Earlier Stage 05 failures and the
preflight-only legacy checkpoint stop are retained above as historical
evidence.

### 2026-12-09 — Owner-reported native Windows Stage 06 stop

The owner reports that `./scripts/phase14/06-windows-compatibility.sh` stopped
in its pre-restore shutdown guard for fixture 34144. The command had passed
source revision/clean-checkout checks, verified the embedded Migration 004,
authenticated to the intended isolated fixture, and saved the schema 4 source
backup `evidence/06/schema4-34142.sql` (52,941 bytes). `SHUTDOWN` then returned;
the subsequent guard observed no fixture process and no listener. It stopped
with `Fixture 34144 launcher/server log is missing or unsafe; preserve its
datadir.` No replacement fixture was created, no restore was started, and
Stage 06 reports FAIL; Stages 07–08 did not run. The provided excerpt does not
identify which log path was absent, and Codex did not inspect the Windows
evidence directory or access the database.

**Confirmed guard defect; exact trigger remains unconfirmed:** the Windows adapter launches MariaDB with
`--console` and redirects stdout/stderr to `launcher.log`. MariaDB's Windows
`--console` behavior makes this the authoritative log; `server.log` is a
configured `log-error` path and may not be created in console mode. The Stage
06 guard incorrectly required both files before it would inspect the launcher
log. Since the excerpt does not distinguish which file was missing, this is a
plausible explanation of the observed stop, not proof that `server.log` was
the missing path. The guard now requires the launcher log, reads `server.log` only if present,
rejects a symlink or non-file at that optional path, and records its presence
and marker status. The same logic was applied to the shared shutdown and
Stage 02 stopped-fixture evidence paths so their behavior agrees with the
documented log routing. The source edits are local and not yet published or
verified natively.

Do not rerun Stage 06 against this stopped fixture as-is: its checkpoint is
FAIL, and the current run has no reviewed continuation path. Preserve the
34144 datadir and all Stage 06 evidence. After review/publication, inspect the
preserved fixture directory listing and raw `launcher.log`/`server.log` to
confirm which file triggered the original guard; then prepare a reviewed
recovery/continuation plan before any fixture restart or restoration. No
database restart, restore, migration, or destructive operation is authorized
by this report. Stage 06 remains FAIL pending that review; Stage 07–08 remain
NOT RUN.

The focused local check `python3 tests/Phase14WindowsPackageTests.py` ran 34
tests and passed. `python3 -m py_compile scripts/phase14/WindowsExecution.py
tests/Phase14WindowsPackageTests.py` and `git diff --check` also passed. The
new offline regression covers absent/present auxiliary `server.log` and
rejects symlink paths. These checks do not verify native Windows log capture,
the preserved Stage 06 evidence, or permit resuming its failed database
checkpoint. No application build or database operation was run.

The follow-up diagnostic refinement distinguishes a missing required
`launcher.log`, a symbolic link, a non-regular file, and an OS read failure,
including the affected path and OS error text where available. The run also
reports launcher log byte count and explicitly says when optional `server.log`
is absent. Regression coverage now checks missing required log, absent and
present optional log, symlink rejection, and directory rejection. The same
35-test package suite, Python compilation, Bash syntax check, and whitespace
check passed after the Stage 06 continuation was added. The 7-test Phase 1.4
rehearsal documentation/checkpoint suite also passed. These local offline
checks do not establish native Windows behavior.

### 2026-12-09 — Owner-supplied Stage 06 fixture log inspection

The owner inspected `g03/34144` read-only. `launcher.log` is a regular 5,421
byte file; `server.log` is absent. The launcher log records a MariaDB startup
with crash recovery at 2026-12-08 15:33, reaching ready state, followed at
18:50:37 by `Normal shutdown` and `Shutdown complete`. This confirms the
original guard's actual trigger was the absent optional `server.log`; the
required launcher log was present and proves the server stopped normally. The
fixture directory also contains the preserved stale marker
`server.pid.stale-20261208T223326Z-8492`; do not remove it. It is distinct from
the active `server.pid` path, and the owner-reported Stage 06 checks found no
listener or process after shutdown.

The owner reports the current `results.json` has Stage 06 status `BLOCKED`,
generation mapping `34144=g03`, and no evidence directory field. This supersedes
the earlier report's uncertainty about which log was absent. The source guard
fix addresses the confirmed file-presence defect. A narrowly scoped
continuation command is now implemented locally as
`./scripts/phase14/recover-windows-stage06.sh --resume-after-shutdown`. It
accepts only the known Stage 06 FAIL/BLOCKED state, verifies Stages 01–05,
reconciles published source changes, verifies the schema 4 backup checksum
and shutdown command, confirms no restore evidence exists, confirms the g03
34144 marker/configuration and stopped process/listener state, and requires
`launcher.log` to show normal shutdown. It preserves hashes of the old Stage
06 evidence and fixture tree, copies shutdown log evidence, and then reruns
ordinary Stage 06 under a fresh retry evidence directory. The standard
readiness path revalidates/restarts the existing isolated fixture, logs its
normal shutdown again, and creates a separate g06 replacement; it does not
reset or delete g03/34144 or remove the stale PID marker. A mismatched
checkpoint stops before the retry.

The continuation code is local, not published, and not natively verified.
After review and publication to a clean Windows checkout, run exactly:

```bash
./scripts/phase14/recover-windows-stage06.sh --resume-after-shutdown --verbose
```

That owner-run continuation executes Stage 06's planned isolated restore and
compatibility checks. Codex has not run it or performed any database
operation. Stages 07–08 remain NOT RUN.

### 2026-12-09 — Owner-reported Stage 06 post-restore code failure

The owner reports the shutdown recovery continuation passed its checkpoint,
created a separate `g06/34144` fixture, restored schema 4 to ports 34144,
34152, and 34153, verified the independent restore, and confirmed the source
and restored row dumps matched. The command then stopped at the historical
migrator compatibility check with:
`WindowsRehearsal.cli() got an unexpected keyword argument 'old'`.
This is a Python caller defect, not a MariaDB duplicate-entry or schema error.
The intended helper option is `legacy=True`; the caller passed the unsupported
`old=True` keyword. The local source now uses `legacy=True`, but the fix has not
been published or verified on Windows.

This supersedes the preceding recovery plan's assumption that a fresh ordinary
Stage 06 retry would complete. The retry already performed the three restores;
do not rerun Stage 06 or the shutdown recovery command against its current
checkpoint, because ordinary Stage 06 starts by creating/restoring fixtures
again and the shutdown recovery command deliberately rejects an existing retry
checkpoint. Stage 06 remains FAIL and Stages 07–08 remain NOT RUN.

A narrowly scoped continuation is now implemented locally:

```bash
./scripts/phase14/recover-windows-stage06.sh --resume-after-restores
```

It accepts only the recorded `old` keyword TypeError checkpoint, verifies
Stages 01–05, recovery and retry evidence paths, the backup checksum, all three
empty-before/restore command artifacts, and the saved matching source/restored
row dumps. It then uses the shared readiness adapter and read-only schema 4
verification/row comparisons on ports 34144, 34152, and 34153 before running
only the legacy migrator and desktop compatibility checks. It does not call the
restore helper. It writes new evidence under a unique
`06-post-restore-resume-*` directory and retains the failed retry evidence.
The historical desktop checklist still requires an interactive owner response.

The caller typo fix and continuation are local and have not been verified on
Windows. After review/publication to the clean Windows checkout, run the command
above without `--verbose`; share only its final summary and any first error.
Do not run Stage 06 or `--resume-after-shutdown` again. No database action has
been performed by Codex. Native continuation and Stage 06 PASS remain pending;
Stages 07–08 remain NOT RUN.

Local offline validation for this correction passed:

- `python3 tests/Phase14WindowsPackageTests.py` — 36 tests passed, including
  parser and source guards that ensure the post-restore path does not call the
  restore helper.
- `python3 -m py_compile scripts/phase14/WindowsExecution.py tests/Phase14WindowsPackageTests.py`
  — passed.
- `bash -n scripts/phase14/recover-windows-stage06.sh` — passed.
- `git diff --check` — passed.

These checks do not establish native Windows behavior. No build, database
connection, restart, restore, migration, or live Stage 06 continuation was run
by Codex.

### 2026-12-09 — Owner-reported Stage 06 continuation account mismatch

The owner ran the post-restore continuation. The saved restore checks passed
and the shared readiness path confirmed the fixtures on ports 34142, 34144,
34152, and 34153 were already running. It stopped before the legacy checks with
`Fixture marker lacks taskcompass_phase14_read identity on 34153.` This is a
continuation defect: port 34153 is the Phase 1.3 compatibility fixture and its
recorded read-capable account is `taskcompass_phase13_test` (`LEGACY_USER`),
not the Phase 1.4 `READER` account. The preceding continuation made only
read-only readiness checks, schema verification, and row dumps before stopping;
it did not replay any restore.

The local continuation now selects `LEGACY_USER` for read-only schema
verification and row comparison on port 34153, and still uses `READER` on
34144 and 34152. It accepts this one exact prior account-mismatch failure as a
retry checkpoint, retains its evidence, and repeats the read-only verification
under a fresh evidence directory. The restore helper remains unreachable from
this continuation. This correction is local and has not been published or
verified natively.

After publishing this correction to the clean Windows checkout, run the same
command:

```bash
./scripts/phase14/recover-windows-stage06.sh --resume-after-restores
```

Do not run Stage 06 or `--resume-after-shutdown`. Codex did not connect to or
modify a database. Stage 06 remains FAIL; Stages 07–08 remain NOT RUN pending
the native continuation and interactive desktop checklist.

Local offline checks after this correction passed: the 36-test
`python3 tests/Phase14WindowsPackageTests.py` suite, Python compilation of the
runner and package tests, `bash -n scripts/phase14/recover-windows-stage06.sh`,
and `git diff --check`. Native Windows validation is pending.

### 2026-12-09 — Owner-reported Stage 06 compatibility verifier configuration error

The owner reran the continuation after the account correction. Ports 34142,
34144, and 34152 passed readiness and their preceding read-only checks. Port
34153 then failed with `Explicit isolated Phase 1.4 fixture configuration is
required.` The Stage 1.4 migrator intentionally rejects `taskcompass_phase13_test`
as a Phase 1.4 target; this was another invalid verifier choice in the recovery
code. No restore was replayed. The failed continuation had only performed
readiness, verification/dump reads, and failed before the legacy compatibility
check.

The continuation now verifies port 34153's migration history with a read-only
SQL query for versions 1 through 4, then compares its row dump to the source.
The current Phase 1.4 migrator remains used for ports 34144 and 34152; the
historical Phase 1.3 migrator's expected refusal remains the actual
compatibility test on 34153. The exact configuration-error checkpoint is
allowed for another read-only continuation, preserving earlier evidence and
never invoking restore. This correction is local and has not been verified on
Windows. After this correction, `python3 tests/Phase14WindowsPackageTests.py`
passed all 36 tests. Python compilation, the recovery wrapper's `bash -n`
check, and `git diff --check` also passed. These offline checks do not establish
native Windows behavior. No database access was performed by Codex.

### 2026-12-09 — Owner-reported Stage 06 desktop evidence formatter crash

The owner reports the compatibility window checklist was printed, followed by
an `IndexError` at the `pumpErrors[0]` expression. The list was empty; Python
evaluated the f-string even though `self.require(not pumpErrors, ...)` would
otherwise succeed. Because the exception occurred before `legacy-desktop-exit.txt`
was saved, the prior desktop process's exit code and operator observation are
not checkpointed. The stage runner therefore likely remains `RUNNING` with its
active-stage lock. The GUI behavior itself is owner-observed but no pass/fail
response was recorded.

The formatter now handles the empty list safely, and orchestration catches
`IndexError` so a similar defect cannot silently leave the stage marked
`RUNNING`. A new recovery path is prepared for this exact interrupted checkpoint:

```bash
./scripts/phase14/recover-windows-stage06.sh --resume-desktop-check
```

It confirms the prior runner process has exited, checks the saved schema 4,
legacy refusal, pre-launch dump, and partial desktop-output artifacts, transfers
the stale stage lock to the recovery process, and rechecks the pre-launch rows.
Since the prior app exit code was lost, it repeats only the read-only legacy
migrator refusal and desktop compatibility check in a fresh evidence directory;
it does not replay any restore. The owner will need to observe the window again
and record P/F at the prompt. This recovery is local and not yet published or
verified on Windows. After this change, the 37-test
`python3 tests/Phase14WindowsPackageTests.py` suite, Python compilation, wrapper
`bash -n`, and `git diff --check` passed. Stage 06 is expected to remain at an
interrupted RUNNING checkpoint until native recovery completes; Stages 07–08
remain NOT RUN. These offline checks do not establish native Windows behavior.

### 2026-12-09 — Owner-reported native Windows Stage 06 PASS

The owner ran `./scripts/phase14/recover-windows-stage06.sh
--resume-desktop-check` on the existing post-restore checkpoint. The saved
compatibility evidence was accepted, the desktop compatibility check ran, and
the owner reported `P` after observing the schema 4 validation error, no
editable workspace, and closing the empty window. The script completed with
Stages 01–06 PASS and Stages 07–08 NOT RUN. This is owner-reported native
Windows evidence; Codex did not access the Windows evidence files or database.
The prior Stage 06 failures and their recovery history remain documented above.

### 2026-12-09 — Owner-reported native Windows Stage 07 PASS

The owner reports Stage 07 completed successfully. The final output recorded
the port 34152 fixture as already running, captured the 17,557-byte
`evidence/07/after-constraints.sql` backup, and summarized Stages 01–07 as
PASS with Stage 08 NOT RUN. The full earlier probe output was not included in
the report; this entry records the provided final summary and backup evidence
metadata without claiming unseen individual probe output. Codex did not access
the Windows evidence directory or database. Stage 08 and Stage C formal
acceptance remain pending.

### 2026-12-09 — Owner-reported native Windows Stage 08 first-refusal mismatch

The owner reports Stages 01–07 PASS and Stage 08 FAIL at
`refuse-incomplete-34145`. The expected exit code was 1, and the command did
exit 1 with `Uninitialized, partial, or unexpected schema. Use the reviewed
migration/recovery procedure.` This confirms the intended fail-closed refusal
of the partially altered schema. The assertion had expected the later
`Unexpected migration attempt` diagnostic, which cannot be reached while
`MigrationRunner::verify()` rejects the partial physical schema first. The
failure is in Stage 08's expected diagnostic, not evidence that this refusal
failed.

The local Stage 08 runner now expects the partial-schema refusal and has a
targeted `--resume-after-first-refusal` continuation. Before continuing, it
checks the exact Stage 08 evidence, Stage 01–07 PASS checkpoints, source/build
ancestry, the sealed Stage 04 backup, the recorded step-3 interruption state
on port 34145, and the absence of artifacts showing that later fault ports
started. It preserves the original `evidence/08` and uses a new evidence
directory. The continuation rechecks port 34145 without restoring its schema
or replaying migration, compares its read-only dump before and after refusal,
and then runs only the untouched fault cases on ports 34146–34151. Any mismatch
stops the continuation before those cases. The ordinary Stage 08 fault matrix
also now expects the partial-schema refusal for incomplete interruptions.

After publishing the source correction to the clean native Windows checkout,
run exactly:

```bash
./scripts/phase14/08-windows-recovery.sh --resume-after-first-refusal
```

Do not rerun Stage 08 normally or restore/replay port 34145. This continuation
has not yet been validated on native Windows; the owner-reported refusal and
the offline checks are distinct evidence. Local offline validation passed:
`python3 tests/Phase14WindowsPackageTests.py` (37 tests), Python compilation of
the runner and package tests, `bash -n scripts/phase14/08-windows-recovery.sh`,
and `git diff --check`. No database was accessed by Codex.

### 2026-12-09 — Owner-reported Stage 08 resume adapter initialization error

The owner ran the first-refusal continuation and it stopped at
`resume_stage08_after_first_refusal()` while reading the Stage 04 source record:
`AttributeError: 'NoneType' object has no attribute 'load'`. The continuation
had not initialized its Windows database/evidence adapter. This happened during
preflight, before fixture readiness, any database operation, creation of a new
continuation evidence directory, or lock/state transition. The prior Stage 08
FAIL record and evidence remain the checkpoint.

The continuation now calls `setup_adapter()` before `source_record(34142)`. A
focused offline regression verifies that order, that the continuation contains
no restore call, and that only the remaining fault cases are passed to the
matrix. After the source correction is available in a clean native Windows
checkout, rerun:

```bash
./scripts/phase14/08-windows-recovery.sh --resume-after-first-refusal
```

This update is not yet validated on native Windows. The 38-test package suite,
Python compilation, wrapper `bash -n`, and `git diff --check` are the required
local checks for this correction; no database was accessed by Codex.

### 2026-12-09 — Owner-reported native Windows Stage 08 PASS

The owner reran `./scripts/phase14/08-windows-recovery.sh
--resume-after-first-refusal`. The continuation reached the final fault fixture
on port 34151 and completed with Stages 01–08 all reported PASS. The automated
summary path reported by the owner is
`build-phase14-native-windows/evidence/08-resume-after-first-refusal-20261209T054915Z-12060/summary.json`.
This is owner-reported native Windows evidence; Codex did not access the
Windows evidence directory or database. The prior failures and recovery
history above remain part of the record. Stage C formal acceptance remains
pending; this report records the Stage 08 result and does not itself grant
formal milestone acceptance.

## 2026-12-09 — Final Stage C acceptance reconciliation

This section uses the adopted hierarchy: Milestone 1.4, Stage C, Steps 1–8.
Earlier dated entries preserve their original numbered “Stage” wording as
historical execution terminology; it maps to the corresponding numbered Step.

### Reconciliation result

Stage C implementation, recorded automated checks, and both native eight-step
checkpoint sequences are complete. Linux ran on MariaDB 10.5.29. Windows ran
on MariaDB 13.0.2 under MSYS2 UCRT64. The owner reports all Windows Steps
1–8 PASS; final Steps 7/8 results and the Step 6 manual GUI P are
recorded below and in the preceding chronological entries.

The owner authorized and ran one targeted Linux reader DDL denial probe to
close the only evidence discrepancy. Its recorded output and preserved
evidence report MariaDB error 1142, unchanged SELECT-only grants, an absent
target table and matching logical rows before/after. Together with the
previously reported Linux and Windows Steps 1–8 PASS, all Stage C acceptance
checks now have passing evidence. No other native tests were run or needed for
this reconciliation.

### Requirements and evidence reconciliation

| Stage C acceptance area | Required behavior | Reconciled evidence and status |
| --- | --- | --- |
| Schema 4 source, manifest and diagrams (R03, R06.3, R07 persistence, R12.1) | Migration 004 and cumulative diagrams agree; preserve 001–003 and legacy evidence. | Implemented; focused schema/migration/backup suites and generated artifact checks are recorded above. Cumulative validation recorded 16 tables, 173 columns, 38 SQL FKs and two logical links. PASS. |
| Native prerequisites, isolation and schema 3 sources (Steps 1–3) | Pin source/tools; verify isolated identities/grants; bootstrap empty and populated schema 3 fixtures. | Linux Steps 1–3 PASS in the consolidated native record. Windows Steps 1–3 PASS in owner-reported summaries. No development or user database is a target. PASS. |
| Backup, restoration and migration planning (Step 4; T12/T13) | Checksummed backups, independent restores, ordered logical equality, source-plan and backup binding. | Linux records schema 3 backups, independent restores and matching plan/seal evidence. Windows Step 4 PASS is owner-reported. Local Linux source/restored row dumps from Step 6 both hash to `7d3b25fe791ec5077ff191836b9671a98e528c78c96dc673d763d8141d94d8d0`; schema 4 backup hash matches `51b568d7ca866aa2f18fbb7b88561fc17b72370e5a619756695f6f9c3e6c6c19`. PASS. |
| DDL compatibility, transformation and repeat refusal (Step 5; T12) | Both strict modes, expansion/rollback probes, schema 4 migration, source preservation, outcome verification and duplicate invocation refusal. | Linux focused gate recorded both modes and all 22 rollback probes; Step 5 migrated empty/populated fixtures and verified outcomes. Windows Step 5 PASS is owner-reported. PASS. |
| Constraints and least privilege (Step 7; T03/T13.15) | CHECK/FK/unique constraints, exact expected errors, scoped grants, unauthorized-write rejection and unchanged rows. | Linux Step 7 has 27 probe SQL artifacts and directly tests reader UPDATE denial. The additional targeted Linux reader CREATE attempt reports MariaDB error 1142; SELECT-only grants remained exact, the table is absent before/after, and row dumps match. Windows Step 7 PASS is owner-reported and its runner includes reader CREATE denial, table-absence and row checks. PASS on both. |
| Compatibility and manual test (Step 6; T12.18–T12.19) | Schema 4 restore; historical migrator and desktop refuse schema 4 before workspace opens; preserve rows. | Linux verified historical migrator refusal and independent restore. Windows Step 6 PASS includes owner-observed GUI P: validation error shown, no editable workspace, empty window closed. PASS, owner-reported on Windows. |
| Invalid source and interruption recovery (Step 8; T12.10, T13.06–T13.20) | Reject invalid source before journal reservation; test seven interruption/publication boundaries; reject verify/replay without changing fixture state; preserve evidence. | Linux `08-evidence/complete.txt` records Steps 5–8 passed; evidence contains seven retained interrupted dumps and replay-refusal outputs, with committed publication separately verified. Windows final continuation reached port 34151 and ended with Steps 1–8 PASS; summary: `build-phase14-native-windows/evidence/08-resume-after-first-refusal-20261209T054915Z-12060/summary.json`. Windows result is owner-reported. PASS. |

Automated tests are not repeated here. Prior entries record focused migration,
schema, backup, storage, codec, constraints, SQL-preview and Windows
rehearsal/package checks with their actual commands and results. Native database
validation is separate from these offline tests; neither substitutes for the
other.

### Evidence preservation, limitations and deferred work

- Linux workspaces, fixtures, backups and failure records remain under
  `build-phase14-native-linux.061MET5D/`,
  `build-phase14-native-resume.H0VIHFwa/` and the other dated build roots. The
  final Linux resume root is about 1.9 GB and contains Steps 5–8 evidence,
  including `08-evidence/complete.txt`. Read-only hashing confirmed the
  recorded Stage 06 backup checksum and identical source/restored row dumps.
  No evidence, fixture or backup was deleted or modified for this review.
- The Windows evidence directory is on the owner’s Windows host and was not
  accessible from this Linux workspace. Windows statuses, the 17,557-byte
  Step 7 `evidence/07/after-constraints.sql` backup, Step 8 summary path,
  and Step 6 GUI P are owner-reported. I did not independently inspect
  Windows hashes or database contents. Earlier failed attempts remain in the
  chronology; recovery used separate continuation evidence and preserved the
  original Stage 08 failure evidence.
- Stage C validates schema/migration behavior on isolated fixtures. It does
  not authorize migration of a development/user database; target-specific live
  migration remains governed by Stage L and separate approval. Stages D–L
  implementation remains pending. No Stage D work began.
- No remaining Stage C acceptance evidence gap or unapproved scope change was
  identified. Existing approved Milestone 1.4 deferrals remain unchanged;
  this review adds none.

### Windows infrastructure lessons for later stages

The Windows run exposed repeated harness and recovery defects before reaching
the database acceptance checks. Carry these practices into later Windows work:

1. Treat each continuation as production code: test its exact checkpoint,
   arguments, state field names, evidence paths and setup order. Initialize
   required adapters before reading sealed records. Exercise each recovery
   entry point in offline tests.
2. Separate an expected database refusal from a harness assertion failure.
   Match the error emitted at the first failing validation layer; capture exit
   status and stderr before classifying the database result. Keep a regression
   for each corrected expectation.
3. Make optional artifacts truly optional. With `mysqld --console`,
   `launcher.log` may be authoritative while `server.log` is absent. Report
   the actual path, exit status and available error text instead of turning an
   optional missing log into a stage failure or secondary exception.
4. Keep operator output concise and useful: throttle repeated readiness
   heartbeats, show the failing stage and actual error, and retain full output
   in evidence files. This reduces console noise without losing diagnostics.
5. Validate Windows-specific assumptions against native output: account and
   grant formatting, process/listener ownership, argument conversion, explicit
   fixture configuration and historical executable arguments. Mocks cannot
   establish native Windows behavior.
6. Preserve fail-closed recovery. Each retry must prove its exact checkpoint,
   keep prior evidence immutable, use a fresh continuation directory, and
   avoid replaying restores or writes that may have committed. Stage 08's
   continuation followed this rule by rechecking port 34145 and continuing
   only with untouched fault fixtures.

### Historical first attempts — targeted Linux Step 7 DDL probe

The owner approved one additional native Linux check to close the documented
Step 7 cross-platform evidence gap before formal Stage C acceptance. Its only
target is the existing isolated Milestone 1.4 schema 4 reader fixture on
loopback port 34152 at
`build-phase14-native-resume.H0VIHFwa/r/34152`. Before connecting, the guarded
procedure must revalidate the fixture identity, server, datadir, schema and
exact reader grant; capture table/row state; then issue exactly:

```sql
CREATE TABLE ReaderDdlDenied (id INT);
```

as `taskcompass_phase14_read`. Expected result is MariaDB permission error
1142 or 1044, followed by a metadata check that the table is absent and an
unchanged logical-row comparison against
`07-evidence/schema4-after-probes-rows.sql`. If the statement unexpectedly
succeeds or any precondition differs, stop and preserve state; never attempt
cleanup. This performs no migration, restore, grant change, fixture
replacement or development/user database access. The approved operation
creates only its evidence output under a new evidence directory; it preserves
all fixtures, backups, prior success/failure evidence and account grants.

Before the attempt, the fixture was verified from its saved marker,
read-account identity and grant record, and was cleanly stopped. The approved
command used the shared readiness adapter to start the same fixture against
its existing datadir. It then failed at reader authentication with MariaDB's
logged error `Access denied for user 'taskcompass_phase14_read'@'127.0.0.1'
(using password: YES)`. The approved `CREATE TABLE` statement was not issued;
no account, grant or database contents were changed by the attempt. The
original reader password was generated only in memory by the completed Step 7
runner and was not saved, so the owner did not set or retain it.

The failed attempt is preserved at
`build-phase14-native-resume.H0VIHFwa/07-evidence/reader-ddl-denial-20261209T081947Z-383870/`.
Its `stop.txt` records the authentication command failure; the fixture's
`server.log` contains the MariaDB access-denied diagnostic, and `readiness.log`
records the guarded restart. The attempt left the fixture PID/socket markers
and logs intact. A post-attempt listener check could not be completed from the
restricted shell because `ss` returned `Cannot open netlink socket: Operation
not permitted`; no further readiness, restart or database action was taken.

The one-purpose guarded command remains:

```bash
python3 scripts/phase14/linux-step7-reader-ddl-probe.py
```

It is run from the repository root, prompts without echoing the password, and
uses a fresh `07-evidence/reader-ddl-denial-*` directory. It cannot be used
successfully with the lost generated credential. The script has passed syntax
compilation; the recorded attempt accessed only the isolated fixture and
stopped before the target DDL.

No successful native test or unrelated regression will be repeated. No
development/user database will be accessed or migrated.

### Owner approved — reset isolated Linux reader password for Step 7

The original reader secret is unrecoverable. Approval is requested to change
only the password for `taskcompass_phase14_read`@`127.0.0.1` on the isolated
fixture at port 34152, then run the single previously approved reader DDL
denial probe. The database, schema, account grants, fixture files and all
existing evidence remain untouched except for the account password and fresh
probe evidence. No privilege or schema repair is included.

After approval, the guarded operation will first revalidate the existing
fixture process, listener, datadir, MariaDB/schema identity, account and
SELECT-only grants; verify the MariaDB general log is disabled; and confirm
the target table is absent and logical rows match the sealed baseline. It will
then apply this account-only statement using an owner-chosen password entered
securely and passed through SQL input, never a command argument or log:

```sql
ALTER USER 'taskcompass_phase14_read'@'127.0.0.1' IDENTIFIED BY '<owner-chosen password>';
```

The operation will verify the grants are unchanged, authenticate as the reader,
issue exactly `CREATE TABLE ReaderDdlDenied (id INT);`, require MariaDB error
1142 or 1044, and verify table absence and unchanged rows. It will preserve
fresh output and stop on any unexpected state or error without cleanup or
replay. The old random password cannot be restored because it was not retained;
the owner-chosen password must be retained securely if needed later. This
The owner approved the isolated password reset and probe on 2026-12-09. During
the guarded attempt, readiness verified the expected port 34152 process and
the admin checks confirmed the expected server, disabled general log,
SELECT-only reader grant, absent target table and baseline rows. The command
then stopped before password entry or account mutation because the execution
environment did not provide an interactive terminal; its `getpass` prompt
could not safely accept input. The follow-up read-only check confirmed PID
384026 running `/usr/sbin/mariadbd` with the recorded `server.cnf` and listening
on `127.0.0.1:34152`. The temporary marker-path disturbance caused by the
restricted-shell readiness attempt was repaired by restoring the exact PID and
socket markers after verifying that live process/listener identity. No
password reset or DDL was executed. The script now checks for an interactive
terminal before prompting, so it stops cleanly instead of showing a traceback.
The second attempt's evidence is preserved at
`build-phase14-native-resume.H0VIHFwa/07-evidence/reader-ddl-denial-20261209T083219Z-394464/`,
including the admin row dump matching the sealed baseline. Its historical
attempt ended with a `getpass` EOF traceback before the script's stop-record
handler was added; the first restricted-shell timeout evidence remains at
`build-phase14-native-resume.H0VIHFwa/07-evidence/reader-ddl-denial-20261209T082702Z-2/`.

The approved command must be run in the owner's native Linux interactive
terminal, where the owner can enter a new password without echo:

```bash
python3 scripts/phase14/linux-step7-reader-ddl-probe.py
```

It performs the approved password reset and the one DDL denial probe in the
same guarded invocation. No other tests or database operations are authorized.

### 2026-12-09 — Repository terminology standardization

Added the permanent Milestone/Stage/Step hierarchy to `AGENTS.md` and the
roadmap. Updated current Milestone 1.4 specification, migration contract,
verification matrix, manual acceptance checklist and native rehearsal to use
the hierarchy. Updated the current reconciliation and status summary while
retaining historical logs and the `Phase1.4.md`, `01`–`08` script, evidence
directory and checkpoint-key names. Core requirements, architecture and data
model headings now call the numbered project level a Milestone. The Windows
Stage C console now labels numbered operations “Stage C, Step N”; persisted
status fields, recovery comparisons and evidence names remain unchanged.

Validation performed: `git diff --check`; Python AST parsing of
`scripts/phase14/WindowsExecution.py`; and focused checks of its operator label
formatter for one step, a step range and an alphabetic stage. All passed. No
application build, database operation or native/regression test was performed
for terminology changes. The one-purpose probe script received a Python
syntax compilation check; its native result is owner-reported PASS and its
saved evidence was inspected read-only.

### Superseding targeted Step 7 result and formal acceptance request

The owner ran `python3 scripts/phase14/linux-step7-reader-ddl-probe.py` in a
native Linux terminal. It reported PASS at
`build-phase14-native-resume.H0VIHFwa/07-evidence/reader-ddl-denial-20261209T083540Z-397162/`.
The saved summary reports expected MariaDB error 1142, table absence before
and after, unchanged rows and the sealed baseline hash. Saved grant output
retains only SELECT on the fixture schema; its password hash is redacted. The
explicit acceptance gaps are closed. The earlier authentication/readiness/
prompt failures and their separate evidence directories remain in the report
as history; they do not change the successful final result.

**Superseded approval checkpoint:** the following formal Stage C acceptance
request was resolved by the owner's acceptance recorded immediately below.

**Approval Requested — formal Stage C acceptance.** Confirm acceptance of
Milestone 1.4, Stage C based on the reconciled implementation, automated
checks, Linux and Windows native Steps 1–8, Windows Step 6 manual compatibility
check and the targeted Linux Step 7 probe. On acceptance, record accepted
Milestone 1.4 progress as 25% (from 12%). No database migration or Stage D
implementation is included or authorized by this request.

## 2026-12-09 — Stage C formal acceptance and Stage D plan

The owner formally accepted Milestone 1.4, Stage C, including all required
Linux and Windows validation Steps 1–8 and the supplemental Linux Step 7
reader DDL denial probe. Record Stage C **COMPLETE / ACCEPTED**. Its 13% weight
raises accepted Milestone 1.4 progress from 12% to **25%**. All fixtures,
backups, successful and failed evidence, and recovery history remain preserved.
No Stage C testing was repeated for acceptance. Stage D implementation has
not begun.

### Proposed Stage D implementation and validation plan

**Scope:** implement the already approved R03 allocation domain, persistence,
workspace representation, initial Task-plus-Allocation creation and integrity
invariants on the accepted B/C foundation. Schema 4 already contains the
Allocation schema; Stage D does not plan a new migration or change Milestone
scope.

1. **Domain contracts:** review existing B/C interfaces; implement allocation
   types, state rules, final-proposed-state validation and duplicate-ongoing
   detection, independent of GUI/database adapters.
2. **Persistence and workspace:** add repository mapping and workspace
   encoding/decoding for allocation IDs, lifecycle, schedule, order, revision
   and historical fields, preserving task/allocation identity boundaries.
3. **Atomic creation and invariants:** make initial Task and Allocation
   creation one transaction; enforce active/completed allocation rules,
   duplicate detection, NULL-context uniqueness, and history/tombstone
   exclusions without partial writes.
4. **Focused validation:** add/run focused T03 tests and builds on Linux,
   reconcile the applicable T03.01–T03.23 requirements, and record exact
   commands/results. Windows-specific offline checks may run on Linux; native
   Windows validation is deferred to Stage E. Do not rerun the broad Stage C
   native suite.

**Stage C lessons carried forward:** keep each continuation's entry point,
state fields and evidence paths covered by offline tests; distinguish fixture
or harness failures from expected database refusals; check actual captured
stderr and exit status; make optional logs genuinely optional; throttle
readiness output while preserving full logs; use the shared readiness adapter
and verify process/listener/datadir/account/grants before database access;
use fresh evidence directories and immutable prior evidence; stop rather than
replay uncertain writes; make simulated-platform fixtures explicit and fail
closed instead of falling through to a real database client.

The owner authorized source implementation and focused Linux validation on
2026-12-09. Native database-backed Stage D validation is required to verify the
schema 4 SQL adapter mappings and atomic persisted writes. It has not been run.
The prepared opt-in target is `TaskCompassPhase14AllocationProbe`; it uses the
existing Linux Stage C schema 4 fixture on port 34152, the existing
`taskcompass_phase14_test` schema and its existing `taskcompass_phase14_migrate`
identity. It checks the shared readiness identity variables and server
identity, and it stops if its unique task-title marker already exists. No new
fixture, schema, account, grant or migration is part of the plan.

The proposed operation is limited to one additive probe on that fixture:

1. Use the shared readiness path to verify port 34152, its recorded datadir,
   MariaDB 10.5 identity, the explicit `taskcompass_phase14_test` schema,
   `taskcompass_phase14_migrate@127.0.0.1`, strict SQL mode and enabled FK/CHECK
   enforcement. Capture a fresh logical row backup and table counts first.
2. Build only with
   `cmake --build build --target TaskCompassPhase14AllocationProbe -j2`.
   Run `python3 scripts/phase14/linux-allocation-adapter-probe.py` from native
   Linux. It prompts with `getpass`, passes the password only through the
   probe process environment, and never writes it to evidence or logs.
3. The probe verifies schema 4, unique-marker absence and baseline counts. It
   injects a failure after the Task insert and requires transaction rollback
   with all four table counts unchanged. Then it creates one dated Task and
   implicit Allocation through `CommandService` and checks their separate
   IDs, persisted rows, schema 4 audit/outbox equality and uncertain-commit
   lookup. The successful records are additive and retained.
4. Capture post-run counts and row backup. Compare every pre-existing row to
   the pre-run baseline; only the new probe Task, Allocation, CommandRecord
   and LocalChange may be added. Preserve fixture, backups and evidence. Never
   drop rows or replay the probe: a prior title marker requires read-only
   journal/evidence reconciliation. Stop on identity/checkpoint mismatch,
   unexpected count changes, SQL errors, or uncertain commit.

Only the guarded additive native write and its fresh backup/evidence capture
require separate approval. No development/user database, migration, account,
grant, or fixture replacement is included.

**Historical approval checkpoint (superseded):** Stage D implementation was
authorized by the owner on 2026-12-09. Its source and focused offline work were
then in progress; accepted progress remained 25% until formal acceptance. The
Stage D acceptance later in this record supersedes that status.

## 2026-12-09 — Stage D implementation and focused validation

The owner authorized Stage D Steps 1–4, with focused Linux validation and
native Windows validation deferred to Stage E. No database connection or
fixture write was made during implementation.

| Step | Implementation status | Validation/evidence |
| --- | --- | --- |
| 1 — Domain contracts | Implemented. Added Allocation state and resolved-date contracts, per-record validation, effective-date calculation, and final workspace validation for task/context/replacement relationships, active/completed invariants, NULL-context uniqueness, historical/tombstone exclusion, and implicit eligibility. | `AllocationTests` covers active/completed state, duplicate unallocated/scheduled rows, distinct dates/contexts, tombstones, and implicit deadline rules. |
| 2 — Persistence and workspace | Implemented. Added schema 4 Allocation table/column mapping, date formatting, allocation decoding, schema 4 receipt payload/target binding, and revision/CAS writes. Schema 2/3 mappings remain version-specific. | `WorkspaceCodecTests` checks schema 4 Allocation round trip, rejects it in schema 3, and confirms schema 4 Task payload omits removed priority/order columns. The native schema 4 probe passed its persisted adapter write and audit/outbox checks. |
| 3 — Atomic creation and invariants | Implemented. New schema 4 Tasks get a separate initial implicit Allocated row when dated, otherwise Unallocated, in the same receipt/transaction. Clearing an implicit deadline atomically changes that row to Unallocated. Undo/redo tombstones/restores Task and Allocation together. Schema 4 completion/reopen remains deferred to Stage E. | `CommandServiceTests` covers atomic workspace receipt, deadline invalidation, transaction-state validation, and coordinated undo/redo. The native probe confirmed the adapter operation persisted atomically. |
| 4 — Focused validation and requirements reconciliation | Focused Linux validation and final Stage D reconciliation complete; later formally accepted. | Focused build/CTest commands and native probe evidence are recorded below. The schema 4 write probe passed once; no broad suite was repeated. |

No broad Stage C native tests or unrelated regression tests were repeated. No
Stage E implementation or native Windows validation was performed. At the time
of this historical implementation entry, accepted progress was **25%**; the
later owner acceptance below raised it to **35%**.

### Stage D requirement reconciliation

| Requirement area | Result in this Step set | Boundary |
| --- | --- | --- |
| R03.1 identity/ownership and independent revisions | Implemented in domain/workspace and codec; Task and Allocation use separate IDs and allocation task relation is immutable. | Native adapter write confirmed distinct persisted Task/Allocation IDs and schema 4 receipt binding. PASS. |
| R03.2 atomic initial allocation, active/completed invariants, duplicate key handling and history/tombstone exclusions | Implemented for validated proposed state and Task creation; focused tests passed. | Native injected failure left all four tracked table counts unchanged and the failed Task ID absent; success added exactly one row to each expected table. Allocation lifecycle commands and task completion/reopen belong to Stage E. PASS for Step D scope. |
| R03.3 implicit eligibility, effective date and invalidation on deadline removal | Implemented for initial dated creation and deadline removal; focused tests passed. | Native row verified as a separate implicit Allocated row with no scheduled date. Additional allocation lifecycle transitions remain Stage E. PASS for Step D scope. |
| R03.4 effective-time authority | Existing Stage B `effectiveSchedule` remains the authority; no independent scheduled-time field was introduced. | No repeated Stage B tests. |
| T03.01–T03.23 | Domain checks, command creation, state validation and codec cases have focused coverage as listed above; effective-time checks remain accepted Stage B evidence. | Native adapter checks pass for the Step D Task/Allocation creation path. This Step set does not implement the remaining T04/T05 lifecycle behavior. |

### Stage C lessons applied

The Stage D probe is an explicit opt-in build target and is not registered with
CTest. It checks fixture identity and an existing unique marker before writes,
captures rollback behavior, emits task/operation identifiers, and refuses to
replay after a committed marker. The planned run requires a pre-run backup,
actual server/datadir/account/grant checks, redacted diagnostics, post-run row
comparison, and preservation of all prior evidence. Native Windows execution
remains deferred to Stage E. These controls address Stage C readiness,
checkpoint, diagnostic and narrow-recovery failures.

**Superseded approval checkpoint — approved and completed once.** The owner
approved one additive Linux schema 4 adapter probe on the existing isolated
fixture 34152. It completed successfully as recorded in the final Step D
acceptance report below. No migration, fixture replacement, development/user
database access, Windows validation or unrelated test run occurred.

### 2026-12-09 — Authorized probe execution attempt (not run)

The owner approved the single additive Linux schema 4 adapter probe against the
existing isolated fixture on port 34152, including pre/post logical row
snapshots, rollback verification, exact additive record checks and preservation
of all evidence. The initial shared readiness check found the fixture stopped.
Its first restart attempt was blocked by sandbox networking (`Cannot open
netlink socket: Operation not permitted`; MariaDB reported `Can't create IP
socket: Operation not permitted`). The failed attempt is retained in
`build-phase14-native-resume.H0VIHFwa/r/34152/launcher.log` and
`readiness.log`. The same shared readiness path then restarted and verified
the identity-marked fixture under elevated execution; no data directory,
account, grant or schema was changed.

The one-shot runner was prepared to verify the saved fixture marker, migrator
identity and exact grant, take a fresh row-only backup, compare it to the sealed
pre-probe baseline, invoke `TaskCompassPhase14AllocationProbe` once, and take
a post-run backup even if the probe returned failure. It reached a secure
`getpass` prompt for the existing isolated migrator account. No approved secret
vault contains that account's password, and no password was supplied through
chat or the command line. The process was interrupted at that prompt before
authentication, backup creation or any database operation. The local
interactive runner is now available at
`scripts/phase14/linux-allocation-adapter-probe.py`; it reuses the one securely
entered password for the before/after backups and single probe invocation.
Therefore the probe has **not run**, no probe evidence directory was created, and no probe
rows were written. The prepared probe refuses to repeat if its unique marker is
present; do not rerun until the owner can supply the password through a local
interactive secure prompt. The approved operation remains exactly one run; no
additional authorization is needed for that same operation.

The runner’s Python syntax check (`python3 -m py_compile
scripts/phase14/linux-allocation-adapter-probe.py`) and `git diff --check`
passed. The runner itself has not been executed. Its local execution command is
`python3 scripts/phase14/linux-allocation-adapter-probe.py`; it creates a fresh
private evidence directory, verifies the current row dump matches the sealed
baseline, and after the single probe compares every pre-existing dumped row and
the exact per-table additions. The owner must run it in a local interactive
Linux terminal so the existing migrator password can be entered at the hidden
prompt. The fixture was verified running at the end of this attempt.

Current Step 4 disposition: focused offline checks/builds remain PASS; native
adapter verification and Stage D requirements reconciliation remain pending.
Accepted Milestone 1.4 progress remains **25%**. Do not replay a probe or clean
up records after any unexpected result. No Stage E work or validation began.

### 2026-12-09 — Owner-reported migrator authentication refusals

The owner ran `python3 scripts/phase14/linux-allocation-adapter-probe.py`
twice. Both attempts stopped with MariaDB `ERROR 1045 (28000): Access denied
for user 'taskcompass_phase14_migrate'@'127.0.0.1' (using password: YES)`.
Read-only inspection found each attempt directory contains only the saved
fixture marker, saved migrator identity and saved migrator grants. Neither has
an observed live identity, row backup, probe output or summary. Thus neither
attempt authenticated, captured a backup or executed the adapter probe; no
probe write occurred. Both directories are preserved at
`build-phase14-native-resume.H0VIHFwa/step-d-evidence/allocation-probe-20261209T221007Z-15477`
and
`build-phase14-native-resume.H0VIHFwa/step-d-evidence/allocation-probe-20261209T221025Z-15491`.

The runner now creates its evidence directory only after live migrator
identity and exact-grant verification, preventing failed password attempts
from looking like started probes. Python syntax and whitespace checks passed
after this edit. The isolated account password cannot be recovered from saved
identity/grant evidence. Resetting it would change the existing account
credential, which is outside the current probe authorization; no reset has
been performed. Stage D Step 4 remains pending that credential or separate
authorization to reset only this isolated account while retaining its grants.

### 2026-12-09 — Owner-authorized isolated migrator password reset

After the two `ERROR 1045` refusals above, the owner stated that the password
must be reset because they do not know the original value. This supersedes the
earlier restriction for exactly one password-only change to
`taskcompass_phase14_migrate@127.0.0.1` on the existing isolated port 34152.
The saved schema-scoped grant must remain unchanged. No other account, grant,
fixture or database is in scope.

The local helper
`scripts/phase14/linux-reset-allocation-probe-migrator-password.py` is prepared
to check the saved marker, use the shared readiness path, verify the local
administrative socket's fixture identity and the account's exact current
grants, and prompt twice with `getpass` for a user-selected replacement
password. It sends only an `ALTER USER ... IDENTIFIED BY` statement through
stdin, suppresses SQL error output that might echo the statement, verifies the
same grant afterward, and authenticates the new password. It does not save or
print the password. A reset journal prevents repeating a submitted or verified
reset automatically. The helper passed `py_compile` and `git diff --check`;
the owner subsequently ran it locally with the hidden password prompt. Its
preserved summary reports PASS: the password changed, no password was saved,
the existing schema grant was preserved, and the new credential authenticated.
The evidence is
`build-phase14-native-resume.H0VIHFwa/step-d-evidence/migrator-password-reset-20261209T222021Z-15836`.
The owner ran:

```sh
python3 scripts/phase14/linux-reset-allocation-probe-migrator-password.py
```

After it reports PASS, run the one-shot adapter probe once:
`python3 scripts/phase14/linux-allocation-adapter-probe.py`. Do not run either
helper again after an unexpected/submitted reset or probe result; inspect the
preserved evidence first. The two failed probe-authentication directories and
all earlier fixtures and evidence remain preserved.

**Superseding Step 4 note:** The owner then ran the adapter probe. Authentication
succeeded, but the runner stopped before backup or writes because it compared
the complete `SHOW GRANTS` result (which includes MariaDB's `USAGE` line) to
the saved schema-only grant file. The reset evidence confirms the schema grant
was preserved. The adapter runner now uses the existing `ProvisionFixture.py`
grant verifier, checks the exact expected scoped privileges and permitted
`USAGE` line, and records redacted grants after authentication. This check
failure happened before a row backup and before invoking the native probe; no
probe write occurred. The earlier attempt did not create an evidence directory
for this grant-check stop; its owner-provided terminal output is recorded here.
The runner passed `py_compile` and `git diff --check` after the fix. Stage D
Step 4 remains pending the single adapter probe; accepted progress remains
**25%**. No Stage E work has started.

## 2026-12-09 — Stage D final acceptance report

**Status:** Stage D Steps 1–4 implementation and authorized validation are
complete and formally accepted by the owner on 2026-12-09. Accepted Milestone
1.4 progress is **35%**.

**Implementation files:** `CMakeLists.txt`; `src/application/CommandService.cpp`,
`ContextCommands.cpp`, `OrganizationCommand.h`, `WorkspaceRepository.h`;
`src/domain/Allocation.cpp`, `Allocation.h`;
`src/infrastructure/storage/MariaDbWorkspaceRepository.cpp`,
`WorkspaceCodec.cpp`, `WorkspaceCodec.h`;
`tests/AllocationTests.cpp`, `CommandServiceTests.cpp`,
`MemoryWorkspaceRepository.h`, `Phase14AllocationNativeProbe.cpp`,
`WorkspaceCodecTests.cpp`. Probe and reset operators added during validation:
`scripts/phase14/linux-allocation-adapter-probe.py` and
`scripts/phase14/linux-reset-allocation-probe-migrator-password.py`. Milestone
and overview records: `docs/milestones/Phase1.4.md`, `docs/Roadmap.md`.

### Step results

| Step | Result | Evidence and scope boundary |
| --- | --- | --- |
| 1 — Domain contracts | PASS | Allocation identity, lifecycle/date state, effective-date rules, task/context/replacement links, uniqueness, tombstones and implicit eligibility are implemented and covered by `AllocationTests`. |
| 2 — Persistence and workspace | PASS | Schema 4 Allocation mapping, Task allocation linkage, receipt/outbox payload mapping and revision/CAS behavior are implemented. `WorkspaceCodecTests` covers schema 4 round-trip and schema 3 exclusion. Native persisted schema 4 writes and receipts passed in the Step 4 probe. No schema migration was run. |
| 3 — Atomic creation and invariants | PASS | New dated Task and initial implicit Allocated record are committed together; deadline clearing and undo/redo behavior are covered by `CommandServiceTests`. The native probe confirmed rollback and the successful atomic persistence path. Allocation lifecycle commands and task complete/reopen remain Stage E. |
| 4 — Focused validation and requirements reconciliation | PASS; accepted | Focused Linux tests and the single approved native Linux probe passed. Requirements and boundaries are reconciled below. No broad Stage C suite or unrelated regression tests were repeated. |

### Validation evidence

Focused commands run during Steps 1–4:

```text
cmake --build build --target TaskCoreTests AllocationTests CommandServiceTests WorkspaceCodecTests -j2
ctest --test-dir build --output-on-failure -R '^(TaskCoreTests|AllocationTests|CommandServiceTests|WorkspaceCodecTests)$'   # 4/4 PASS
cmake --build build --target TaskCompass -j2                              # PASS
cmake --build build --target TaskCompassPhase14AllocationProbe -j2        # PASS; build only
```

The focused test/build evidence predates the native run and was not repeated.
The environment report is
`build/validation-notes/environment-2026-12-09T091114.071550_0000-d977c35a.json`.

The owner ran this command once after the runner fixes:

```text
python3 scripts/phase14/linux-allocation-adapter-probe.py
```

The native run used only the existing identity-verified isolated MariaDB
fixture on `127.0.0.1:34152`, schema `taskcompass_phase14_test`, account
`taskcompass_phase14_migrate@127.0.0.1`, MariaDB 10.5.29, strict mode and
enabled FK/CHECK enforcement. Its unique marker was absent before writing. The
probe result and preserved evidence are:

- Evidence: `build-phase14-native-resume.H0VIHFwa/step-d-evidence/allocation-probe-20261209T222418Z-16074/`.
- `summary.json`: PASS, exit 0; expected and actual additions both equal one
  each for `Task`, `Allocation`, `CommandRecord` and `LocalChange`.
- `probe.stderr`: empty. `probe.stdout` records PASS and baseline counts:
  Task=10, Allocation=10, CommandRecord=5, LocalChange=5. Post-run counts are
  therefore 11, 11, 6 and 6 respectively.
- Injected failure occurred after the root Task write. The probe verified all
  four table counts unchanged after rollback and confirmed the injected Task
  ID absent. No partial row from the failed operation remained.
- Successful records have distinct Task and Allocation IDs, with the initial
  Allocation in implicit Allocated state and no scheduled date. The schema 4
  audit and outbox receipt agree and uncertain-commit lookup succeeds. Task ID
  `24e3d241-2318-458a-a4ff-0f72c379c376`; operation ID
  `be401dda-498a-47a2-b7af-3af37af9b48a`.
- Every pre-existing row in the row-only logical dump remains in the post-run
  dump. The pre-run dump exactly matches the sealed earlier baseline at SHA-256
  `7d3b25fe791ec5077ff191836b9671a98e528c78c96dc673d763d8141d94d8d0`; the
  post-run dump is
  `ebd549f02ba43a525fc0d1c5b98327441db669e051cf419cc3c8f404466f5062`.
  The per-table comparison found no other rows added, removed or changed.
- Evidence directory mode is 0700. Its summary SHA-256 is
  `350abf131137f219c4f0c13cfb02c37a203343be0f1b8602137bee6584a51946`;
  row-comparison SHA-256 is
  `4fa05cbcece99b57e6e778f08085abde2e1de06d5afa6bdca44cba4370e216b4`.

The separately owner-authorized password-only reset for the same isolated
migrator account is recorded above; its summary verifies the existing scoped
grant stayed unchanged. No migration, schema change, fixture replacement,
development/user database access or other account/grant modification occurred.
Failed startup, two authentication refusals, the corrected grant-check stop,
reset evidence and all prior successful/failed evidence remain preserved. The
successful probe record has not been cleaned up and must not be replayed.

### Final requirements reconciliation and limitations

R03.1–R03.4 and the Stage D portion of T03.01–T03.23 are implemented and have
the focused domain/codec/service coverage recorded above. The native adapter
probe closes the schema 4 persistence gap for the initial Task/Allocation
creation path, including rollback, audit/outbox and row-preservation behavior.
Stage B effective-time authority remains the accepted source for R03.4; its
tests were not repeated.

The following are intentionally deferred to Stage E under the approved plan:
the remaining Allocation lifecycle commands, completing/reopening Tasks with
allocations, shared calendar and preferences, native Windows validation and
Stage E recovery validation. No Stage E implementation has started. Windows
validation and the broad Stage C native suite were not rerun. No unresolved
Stage D discrepancy remains; the historical credential and grant-check
failures were resolved without replaying the native write.

### Owner acceptance — Milestone 1.4 Stage D

The owner formally accepted Stage D Steps 1–4 on 2026-12-09, including focused
Linux tests, application build, native schema 4 adapter probe, transaction
rollback, persisted record verification and requirements reconciliation.
Stage D is COMPLETE / ACCEPTED and accepted Milestone 1.4 progress is **35%**.
All fixtures, backups, successful/failed evidence and successful additive probe
rows remain preserved. No further Stage D testing is required. At the time of
Stage D acceptance, Stage E had not started and required separate plan approval;
the approved Stage E plan is recorded below.


## 2026-12-09 — Stage E plan and permanent database credential policy

**Plan status:** The plan below was approved by the owner on 2026-12-09.
Implementation is authorized and underway. Accepted
Milestone 1.4 progress remains **35%** until Stage E is formally accepted.
Stage H remains the next scheduled manual GUI acceptance checkpoint. No manual
GUI testing is planned during Stage E; its functional behavior is covered by
automated domain, application, persistence and native database validation.

### Permanent database credential policy

The owner established a project-wide policy now recorded in `AGENTS.md` and
applicable database provisioning, validation and recovery guidance:

- Never generate passwords. The owner explicitly chooses every database
  password, including temporary and isolated test account passwords.
- Reuse authorized accounts/credentials when appropriate. Obtain secrets only
  through secure non-echoing local prompts; never ask for them in Codex chat.
- Support owner-approved reusable storage using OS-protected facilities
  (Windows user-bound DPAPI and Linux Secret Service/keyring where available).
  Do not fall back to plaintext persistence. Until Linux protected storage is
  implemented, Linux rehearsal prompts locally and retains the value only in
  memory for that run.
- Never expose passwords in output, arguments, logs, evidence, source, build
  artifacts or Git. Never automatically change/reset a password; require
  explicit owner authorization for the exact account and fixture. On missing
  credentials or authentication failure, stop and identify the account and
  fixture without modifying either.
- Do not change existing accounts or passwords to implement this policy.

The script audit found no automatic password generation in the reviewed
Phase 1.3/1.4 provisioning paths. Linux prompts for values; Windows uses its
user-bound DPAPI vault. The historical Linux Stage C reader probe and Stage D
migrator reset helper submit `ALTER USER`; their command-line entry points now
require explicit owner-authorization flags before they can proceed. No database
was accessed and no account was changed during this policy update. Earlier
owner-authorized resets and generated-password credential history remain
preserved as historical evidence and do not authorize future changes.

Applicable documentation updated: `AGENTS.md`, this milestone,
`docs/Roadmap.md`, `docs/Building.md`,
`docs/WindowsMariaDbRecovery.md`, `docs/phase1.4/NativeRehearsal.md`,
`docs/phase1.4/Specification.md` and `docs/phase1.4/Verification.md`.

### Approved Stage E implementation steps

| Step | Scope | Planned focused evidence |
| --- | --- | --- |
| 1 — Allocation management and deadline coordination | Initial explicit scheduling, unallocation/cancellation, identity-preserving edits, duplicate refusal, and atomic due-date/time edits with consequential allocation changes (R02.3, R04.1). | Focused allocation/domain/service tests for initial/edit/clear deadline cases, preservation, identity, undo/redo and no-partial-write invariants. Editor presentation remains Stage H scope. |
| 2 — Rescheduling and removal | Reschedule/removal/replacement, replacement reuse, duplicate refusal and Missed-source semantics (R04.2–R04.3). | Focused tests for resolved history, eligible replacement selection, cancellation, tombstones, final-commitment behavior and rejection without an undo entry. |
| 3 — Done for Now and work | Resolve the selected allocation, record linked work, and apply repeatable versus consumable successor rules atomically while preserving other commitments, deadlines and independent Record Work (R05.1–R05.3). | Focused DailyWork/CommandService tests for both task types, dates, context, future commitments, successor reuse and rollback. |
| 4 — Completion and reopening | Consumable completion resolves/cancels appropriate allocations, records work and completion time; reopening creates a distinct Unallocated successor without resurrecting old dates. Repeatable completion stays restricted; completed display is deterministic (R05.4). | Focused completion/reopen, history, timestamp, representative selection and undoable receipt tests. |
| 5 — Missed reconciliation | Deterministic catch-up at startup, rollover, resume, relevant zone changes and before dependent commands; idempotence, frozen planning dates, audit/revision conflicts, no work/successor/deadline mutation or automatic reversal (R04.4). | Injected clock/zone tests covering offline gaps, same-day and cross-context cases, repeated reconciliation and command conflicts. |
| 6 — Undo/redo | Lifecycle commands record task/allocation/work/revision dependencies; undo restores logical state; redo reapplies recorded absolute decisions; reject conflicts as a whole; preserve uncertain-commit resolution (R06.1–R06.3). | Focused command/history/lease tests across lifecycle edges and revision conflicts. |
| 7 — Transaction safety and requirements reconciliation | Inject failures before writes, between related writes, before commit and around commit acknowledgement; verify no partial task/allocation/work/audit/outbox state and resolve uncertainty by operation identity before continuation. Reconcile R02.3/R04–R06 and T02.16–T02.20/T04–T06 (R06.1–R06.2). Prepare credential/vault and validation infrastructure under the permanent policy. | Focused fault-injection comparisons of complete affected logical state and command history, credential-store/redaction offline checks, plus a traceable requirements matrix. No automatic replay after interruption. |

This numbering applies the historical planning shorthand E1–E7 in the same
sequence as Stage E Steps 1–7 (management, rescheduling, Done for Now,
completion/reopening, Missed, undo/redo and transaction safety). Requirement and
test IDs remain unchanged. Scope and the existing Stage E weight remain
unchanged. Shared calendar/preferences and Stage H desktop work stay in their
already-approved later scopes.

### Approved Stage E validation and infrastructure

- Run narrowly focused Linux tests during implementation steps. Do not repeat
  the broad Stage C native suite or unrelated regression suites.
- After implementation, run one consolidated automated Stage E validation on
  native Linux and native Windows. Windows validation is native UCRT64; Linux
  offline tests may exercise Windows script behavior but do not substitute for
  native results. Do not conduct manual GUI tests in Stage E; Stage H is the
  scheduled manual GUI checkpoint.
- Supply numbered, self-contained Windows validation scripts. Each script
  reports Milestone 1.4 / Stage E / Step N, automatically calls shared database
  readiness, checks fixture process/listener/datadir/server/schema/account/grant
  identity, handles credentials through protected vault or hidden prompt, and
  writes to a unique evidence directory. Use explicit checkpoints and narrowly
  scoped `--resume-after-...` recovery commands. Recovery must inspect
  journal/evidence and never replay an uncertain write.
- The proposed Windows runner set is numbered by Stage E validation operation:
  `scripts/phase14/stage-e/01-windows-allocation-management.sh`,
  `02-windows-rescheduling.sh`, `03-windows-done-for-now-work.sh`,
  `04-windows-completion-reopen.sh`, `05-windows-missed-reconciliation.sh`,
  `06-windows-undo-redo.sh`, and
  `07-windows-transaction-safety-and-reconciliation.sh`. Each will stand alone for its
  numbered operation, including platform/environment preflight, automatic
  readiness, secure credential retrieval, checkpoint validation, unique
  evidence output and safe continuation instructions. Shared helpers may
  implement common mechanics, but operators will not need to run an undocumented
  setup command or manually start the fixture.
- Reuse existing authorized isolated accounts and credentials. Do not create
  accounts, alter grants, reset passwords, replace fixtures, restore backups
  or migrate any database without separate approval. Missing credentials or
  failed authentication stops with the account and fixture identified.
- Linux cross-session secure credential storage is a prerequisite for reusable
  credentials; use the OS credential service and fail closed when unavailable,
  with local hidden prompting as the no-storage option. Keep Windows DPAPI
  storage. Do not install packages or introduce an unapproved plaintext
  fallback. Implement/test this as Stage E Step 7 validation infrastructure:
  owner-selected values only, explicit opt-in to protected storage, secure
  retrieval across invocations, and no secret in logs, arguments or evidence.
- Native database-backed Stage E validation needs a separate concise execution
  plan and approval naming fixture(s), identity/grants, backup/checkpoint
  locations, expected writes, rollback/recovery and stop conditions. This plan
  does not authorize a native database operation.

**Interactive functional testing assessment:** No Stage E requirement needs
interactive functional testing. Allocation lifecycle, work, completion,
reconciliation, undo/redo and failure atomicity are observable through focused
automated tests and isolated native validation. Stage H remains the next manual
GUI acceptance checkpoint. If implementation uncovers a concrete requirement
automated validation cannot establish, document the requirement and evidence gap
before requesting additional approval.

### Owner approval — Stage E implementation plan

The owner approved Milestone 1.4 Stage E Steps 1–7 on 2026-12-09, including
source implementation and focused Linux tests. Additional validation controls
require credential usability preflight, a reviewed seven-script Windows package,
focused offline coverage of validation infrastructure, preserved checkpoints and
concise numbered operator instructions. No manual GUI testing is authorized.
Native database execution still requires separate approval of a consolidated
isolated fixture plan. The approval does not cover account/grant changes,
password resets, fixture replacement/restoration, migrations, development/user
database access, or Stage F/H implementation.

## 2026-12-09 — Stage E implementation begins

Stage E is authorized, implementation progress is **Step 1 underway**; accepted
Milestone 1.4 progress remains **35%**. Current-step investigation confirmed schema 4 allocation persistence and
receipt/outbox support; at the start of implementation, `CommandService` blocked
schema 4 lifecycle commands and daily work was limited to schema 3. Stage E is
extending the existing transactional patch/receipt path while preserving
version-specific schema 3 behavior. No database access,
account/grant/password changes, migration, fixture operation, Windows test or
GUI test has occurred under this authorization.

| Stage E step | Implementation status | Validation status |
| --- | --- | --- |
| 1 — Allocation management and deadline coordination | In progress; schema 4 timed Task persistence, DatasetPlanning calendar-zone loading, and injected zone-aware implicit-date resolution implemented. | Focused `TaskCoreTests`, `CommandServiceTests` and `WorkspaceCodecTests` PASS. Stage H UI integration remains. |
| 2 — Rescheduling and removal | In progress; explicit reschedule, date removal, successor reuse and scheduled cancellation implemented. | Focused `CommandServiceTests` PASS. |
| 3 — Done for Now and work | In progress; selected-allocation resolution, linked work and successor reuse implemented. | Focused `CommandServiceTests`, `DailyWorkTests` and `WorkspaceCodecTests` PASS. |
| 4 — Completion and reopening | In progress; consumable completion resolves ongoing allocations atomically, reopening creates a fresh Unallocated allocation and preserves the deadline. | Focused `CommandServiceTests` PASS for completion, undo/redo, linked work and reopen behavior. |
| 5 — Missed reconciliation | In progress; deterministic, idempotent transition planner and atomic receipt implemented. Startup/resume calendar orchestration remains open. | Focused `CommandServiceTests` PASS for cross-Context catch-up, later-date qualification, same-day/future preservation and idempotence. |
| 6 — Undo/redo | In progress; allocation and task lifecycle compensation covers linked work and successor patches. | Focused `CommandServiceTests` PASS for Done for Now, completion and reopen undo/redo, rollback, and stale external successor edits. |
| 7 — Transaction safety and requirements reconciliation, credential store and validation package | In progress; credential-store helper, shared offline Windows runner and seven numbered wrappers are drafted. | Linux mock/offline checks PASS. Native Windows execution, fixture readiness/credential preflight, native lifecycle probe, and consolidated fixture plan remain pending. |

### 2026-12-09 — Stage E follow-up: D-08 planning invariant and credential store

**Implementation progress:** Steps 1–6 remain in progress; Step 7 is underway.
Accepted Milestone 1.4 progress remains **35%**. No native database, Windows,
GUI or live credential operation was performed.

**D-08 implementation check:** The owner's clarification is the controlling
rule for every planning and wizard path: reuse any eligible same-Task
Unallocated row regardless of its prior Context, preferring requested-Context
match, then contextless, then the lowest allocation ID among remaining
candidates. Update the selected row to the requested Context/date, preserve all
other commitments and resolved history, reject a uniqueness conflict atomically,
and never create a Task as part of allocation/rescheduling/planning. Repeated
planning is a no-op when state already matches and does not create another
outstanding row. Existing `CommandServiceTests` cover repeated scheduling,
cross-Context selection, deterministic fallback, Missed-source preservation,
conflict rejection with no partial write, and bounded outstanding-row counts.
The replacement selection rule is now one shared application helper used by
rescheduling and Done for Now successor handling, so future planning operations
can reuse the same deterministic policy rather than introduce a competing
selector. A focused rebuild and `CommandServiceTests` rerun passed after this
consolidation.

**Credential implementation:** Added `scripts/phase14/CredentialStore.py` for
owner-entered, non-echoing credentials and optional explicit persistence. Linux
uses Secret Service through `secret-tool`; Windows uses the existing
user-bound DPAPI vault. A remembered credential is looked up by fixture and
account. Writing to the protected store requires `remember=True`; unavailable
protected storage fails without a plaintext fallback when saving was requested.
When no saved value exists, the owner is prompted locally and the secret stays
in memory unless protected storage was explicitly selected. Errors name the
fixture/account and do not include credential values. This helper does not
create database accounts or change passwords.

Focused offline command `python3 tests/Phase14CredentialStoreTests.py` passed
**5/5**. Coverage verifies opt-in persistence, Linux Secret Service lookup and
stdin-only store submission, Windows vault adapter use, and credential-free
failure diagnostics. `python3 -m py_compile scripts/phase14/CredentialStore.py
tests/Phase14CredentialStoreTests.py` passed. These are mock-only tests; neither
Secret Service nor Windows DPAPI was invoked. Existing Stage C provisioning
entry points were inspected: they obtain password values through local hidden
prompts and the Windows rehearsal retains them in its existing DPAPI vault; no
automatic password generator was found. Historical owner-authorized reset
helpers remain explicit, isolated and outside this Stage E execution.

**Outstanding Step 7 work:** The seven Windows Stage E scripts, shared
checkpoint/recovery runner, credential usability preflight for every required
account, script-package offline tests, and consolidated native Linux/Windows
fixture execution plan are not complete. Do not run database-backed validation
until that package is reviewed and the separate execution plan is approved.
The plan must preserve existing fixtures and evidence, take verified backups,
use only the existing authorized scoped account/grants, and add only the
declared Stage E probe rows. It must stop on identity, grant, baseline, backup,
authentication or uncertain-commit discrepancies without replay or cleanup.
The `CommandService::reconcileMissed` transition API is implemented and tested,
but startup/resume/calendar-change orchestration and the production caller
remain outside Stage E's implemented integration and are recorded as a Stage H
integration dependency for review; this does not claim automatic runtime
reconciliation in the current desktop application.

**Current implementation status:** Step 1 — in progress; Step 2 — in progress;
Step 3 — in progress; Step 4 — in progress; Step 5 — in progress; Step 6 — in
progress; Step 7 — in progress. Linux focused tests for lifecycle behavior and
transaction rollback have passed as recorded above. No native tests have been
repeated. Accepted progress remains **35%**.

### 2026-12-09 — Stage E validation package progress

**Implementation progress:** Step 7 now has a shared checkpointed Windows
offline runner and seven numbered entry scripts. Stage E Steps 1–6 remain in
progress; Step 7 remains incomplete. Accepted Milestone 1.4 progress remains
**35%**. These scripts have only been inspected and syntax-tested on Linux; no
Windows or database-backed command was run.

The entry points are
`scripts/phase14/stage-e/01-windows-build.sh` through
`07-windows-native-fixture.sh`, with
`scripts/phase14/stage-e/windows-execution.sh` supplying the native UCRT64
launcher. `scripts/phase14/StageEValidation.py` records numbered checkpoints,
hashes all evidence files, verifies prerequisite checkpoint contents, preserves
prior attempts, and writes stdout, stderr and exit status separately. Steps 1–6
are focused offline build/test operations. Step 7 currently fails closed with a
message that the separately approved fixture plan is required; it does not
contact a database. This is an intentional guard while the native fixture
probe and recovery workflow are still being completed, and means the Windows
package is not yet ready for owner execution.

Added `tests/Phase14StageEValidationPackageTests.py`. Focused Linux offline
commands and results:

```bash
python3 tests/Phase14CredentialStoreTests.py                 # PASS, 8/8
python3 tests/Phase14StageEValidationPackageTests.py         # PASS, 5/5
python3 -m py_compile scripts/phase14/CredentialStore.py scripts/phase14/StageEValidation.py tests/Phase14CredentialStoreTests.py tests/Phase14StageEValidationPackageTests.py  # PASS
git diff --check                                            # PASS
```

The package tests validate the seven wrapper-to-step mappings, shell syntax,
MSYS2 conversion controls, no database subprocess on the Step 7 approval gate,
and preserved per-step diagnostics when an offline check fails. Mocked Windows
platform checks do not establish native UCRT64 behavior. The credential tests
exercise protected-store access and per-account authentication preflight through
mocks only. `windows_fixture_preflight` now requires all eight Stage C PASS
checkpoints, verifies their evidence, loads the existing user-bound DPAPI vault,
and calls shared readiness plus exact-grant checks for the existing 34142
migrator and reader accounts. The package test exercises this ordering with a
fake adapter; neither Windows DPAPI nor fixture readiness was invoked. Final
results for this turn: the credential suite is **8/8 PASS**, and the Stage E
package suite is **5/5 PASS**. Still outstanding are Windows preflight execution,
credential usability checks against the actual fixture, integrating the
preflight into a complete Step 7 execution, the additive Stage E schema 4
lifecycle probe, per-operation database checkpoints/recovery and the concise
consolidated Linux/Windows fixture plan.
No fixture, account, grant, password, backup or database state was changed.


### 2026-12-09 — Stage E Step 1 implementation progress

**Implementation progress:** Step 1 has an initial schema 4 allocation command path; Step 1 remains in progress. **Accepted Milestone 1.4 progress remains 35%.** No native database operation or GUI test was performed.

Added `AllocationCommand` operations for scheduling an existing ongoing allocation, editing its context and rank, unallocating it, and cancelling it while freezing the explicit, implicit or absent effective date in resolved history. These commands require schema 4, a current allocation revision and an active task. The full proposed snapshot is checked with `validateAllocationState`; allocation-root receipts use the existing compensation path for undo/redo. Added four-field timed deadlines (`dueDate`, `dueTime`, `dueTimeMode`, `dueTimeZone`) to the Task model and schema 4 command/codec/repository paths. Date-only changes preserve legacy behavior, time clearing preserves the date, and clearing the date clears all deadline fields and converts the implicit allocation to Unallocated in the same transaction. A timed date edit requires a complete validated `Deadline`. Added focused coverage for allocation identity, cancellation date history, timed deadline validation/serialization, time clearing, atomic allocation invalidation, undo/redo and transaction rollback.

**Files changed:** `src/application/AllocationCommand.h`, `src/application/CommandService.h`, `src/application/CommandService.cpp`, `src/application/TaskCommand.h`, `src/application/WorkspaceRepository.h`, `src/domain/Deadline.h`, `src/domain/Deadline.cpp`, `src/domain/Task.h`, `src/domain/Task.cpp`, `src/infrastructure/storage/WorkspaceCodec.cpp`, `src/infrastructure/storage/MariaDbWorkspaceRepository.cpp`, `tests/CommandServiceTests.cpp`, `tests/WorkspaceCodecTests.cpp`.

**Focused Linux evidence:** `cmake --build build --target TaskCoreTests CommandServiceTests WorkspaceCodecTests -j2` completed successfully. `./build/TaskCoreTests` passed. `./build/CommandServiceTests` passed. `./build/WorkspaceCodecTests migrations/mariadb/002_OrganizationalManagement.sql ./build/TaskCompassMigrate ./build/OrganizationIntegrationTests` passed and reports four typed codecs, immutable v1 interpretation, 64-bit values, migration resources and isolated configuration guards with no live SQL. An initial direct invocation omitted the three arguments required by the registered test and failed its argument-count assertion; rerunning with the registered arguments passed. The codec test assertion helper now reports the source line on failure. No database was contacted.

**Known Step 1 gaps:** scheduling currently updates an existing allocation, while changing/removing an explicit schedule with Rescheduled history and successor reuse belongs to Step 2. Dataset planning/calendar-zone loading is not yet connected to the workspace command path, so fixed-deadline display-date coordination remains outstanding. Done for Now/work-to-allocation linking, completion/reopen, missed reconciliation, broader lifecycle undo conflict handling, offline Windows package tests, and consolidated native validation remain in later steps. The focused codec/resource test passes with the exact arguments from its CTest registration.


#### 2026-12-09 — Stage E Step 1 timed deadline coordination update

Extended the Task domain and schema 4 adapter to preserve `dueTime`, `dueTimeMode` and `dueTimeZone` alongside `dueDate`. Added canonical millisecond time parsing/formatting, validated the four deadline shapes using the existing `Deadline` contract, and included timed fields in version 4 Task JSON snapshots and MariaDB repository projections/writes. No migration was changed; migration 004 already defines these columns. Date-only schema 3 behavior is unchanged. `TaskCommand.deadlineChange` atomically applies a complete deadline. Clearing only time preserves date and clears mode/zone; clearing date clears every deadline field and changes the implicit Allocation to Unallocated in the same receipt. A timed date edit through the legacy date-only field is rejected, requiring a complete validated deadline.

Focused tests cover schema 4 deadline serialization/invalid fields, implicit allocation identity across timed edits, clearing time, injected rollback on date clearing, and undo/redo. Exact Linux command: `cmake --build build --target TaskCoreTests CommandServiceTests WorkspaceCodecTests -j2 && ./build/TaskCoreTests && ./build/CommandServiceTests && ./build/WorkspaceCodecTests migrations/mariadb/002_OrganizationalManagement.sql ./build/TaskCompassMigrate ./build/OrganizationIntegrationTests`. All three test executables passed. `git diff --check` passed. No database was contacted.

Step 1 remains in progress: fixed-time displayed-date coordination needs the workspace path to load/use `DatasetPlanning.calendarZone`, which is not presently part of `WorkspaceSnapshot`. At the time of this entry, Step 2 awaited the D-08 replacement clarification; the owner resolved that point in the later entry below.


### 2026-12-09 — Owner clarification and Stage E Step 2 progress

**D-08 resolution:** The owner clarified that rescheduling/replanning may reuse any live Unallocated allocation for the same Task regardless of its previous Context, provided the resulting state satisfies allocation integrity and uniqueness. Selection order is exact requested Context, then contextless, then any other Unallocated allocation by allocation ID. Update the reused row to the requested Context and scheduled date, or keep it Unallocated when an explicit date is removed. Preserve other commitments, reject conflicts atomically, never create a Task for planning, and avoid unintended accumulations of Unallocated rows. Ordinary ongoing sources resolve as Rescheduled; Missed sources remain Missed and the successor points to the source. This rule applies to future planning operations and wizards. The separate historical explicit/implicit workload classification question in D-08 remains unresolved.

**Step 2 implementation:** `AllocationCommand` now supports explicit rescheduling and removal of an explicit schedule. It reuses candidates according to the clarified deterministic selection order, creates a successor only when no Unallocated candidate exists, and keeps source history. Replanning a Missed source leaves its state unchanged and links the successor. Explicit cancellation resolves the source as Cancelled; cancelling the final scheduled commitment reuses/retains a contextless Unallocated row or creates one when none exists. Explicit schedule date changes cannot bypass the Reschedule operation, and a repeated identical Schedule is a no-op. No operation creates a Task.

**Focused Linux validation:** `cmake --build build --target CommandServiceTests -j2 && ./build/CommandServiceTests` passed after adding cases for repeated schedule no-op, requested-Context preference, contextless preference, deterministic fallback by allocation ID, cross-Context reuse, duplicate conflict with no partial write or new undo entry, explicit-date removal, Missed-source preservation, final-commitment cancellation/undo/redo, unchanged Task count and no new phantom Unallocated rows. The broader focused Step 1 suite passed earlier in this turn; no database was contacted.

**Current limits:** Step 1 fixed-time displayed-date coordination remains open because the workspace snapshot/repository command path does not yet load `DatasetPlanning.calendarZone`. Step 2’s automated deletion/reconciliation coverage is not yet complete. No Windows validation, native database validation, credential preflight, or GUI test has run. Accepted Milestone 1.4 progress remains **35%**.


### 2026-12-09 — D-08 owner resolution and Stage E Steps 2–4 progress

**D-08 resolution:** The owner clarified that rescheduling and planning may reuse any live Unallocated allocation belonging to the same Task regardless of its prior Context, if the final state satisfies allocation uniqueness and integrity. Prefer requested-Context match, then contextless, then another eligible row by allocation ID. Update the reused row to requested Context and date; preserve history and other commitments; reject conflicts atomically. Ordinary Allocated sources resolve Rescheduled, Missed sources remain Missed and successors link to the source. Planning never creates a Task and may not accumulate unintended Unallocated rows. Apply this rule to all future planning operations and wizards. The separate historical workload-classification question is now tracked as D-09.

**Step 2 implementation:** `AllocationCommand` implements explicit scheduling, explicit rescheduling/date removal, deterministic reuse and scheduled cancellation. Replanning a Missed source preserves Missed history. Tests verify repeated allocation/rescheduling, cross-Context row reuse, conflicts without partial writes or undo entries, preserved Task count and no phantom Unallocated accumulation.

**Step 1 follow-up:** Schema 4 workspace loads now carry the persisted `DatasetPlanning.calendarZone`. `CommandService` accepts injected `TimeZoneRules`; implicit timed allocation resolution uses the task’s complete deadline and the dataset calendar zone, and fails safely when the rules or zone are unavailable. Focused command coverage verifies that a fixed UTC deadline resolves to the previous displayed date west of UTC. The persistent desktop remains schema 3 and visual integration is scheduled for Stage H.

**Step 3 implementation:** Added `DoneForNowCommand` for schema 4. It resolves one selected ongoing allocation, records a CLOSURE work row linked to that allocation, and applies the Repeatable/Consumable successor rule in the same receipt. Existing Unallocated rows follow D-08 selection and are updated in place. Independent Record Work remains allocation-null. Allocation-linked work is loaded/written through the schema 4 MariaDB adapter and decoded compatibly when the field is absent. Allocation-root undo/redo compensates both allocation patches and work history without deleting history.

**Step 4 implementation:** Schema 4 consumable completion resolves one deterministic or explicitly selected outstanding allocation as Satisfied, cancels the task’s other ongoing commitments, writes linked completion work and updates completion time in one transaction. Reopening restores Active state and creates one distinct Unallocated allocation, inheriting context/rank from the latest resolved allocation when available and retaining the Task deadline without restoring prior scheduled dates. Repeatable completion remains rejected.

**Focused Linux validation:** `cmake --build build --target TaskCompass TaskCoreTests CommandServiceTests DailyWorkTests WorkspaceCodecTests -j2 && ./build/TaskCoreTests && ./build/CommandServiceTests && ./build/DailyWorkTests && ./build/WorkspaceCodecTests migrations/mariadb/002_OrganizationalManagement.sql ./build/TaskCompassMigrate ./build/OrganizationIntegrationTests && git diff --check` passed. Coverage includes rollback, completion/reopen, successor reuse, linked-work codec, missed catch-up/idempotence and undo conflict detection. The schema 4 adapter was built but no database was contacted; Windows, native database, credentials and GUI remain untested/unrun.

**Scope note:** The legacy schema 2 Done-for-Today test exposed that this command was not rejected on schema 2 despite its existing test expectation. Added an explicit schema gate; the focused daily-work test now passes. No schema SQL or migration changed.

**Step 5 implementation:** Added `CommandService::reconcileMissed(WorkDay)`. It applies only to schema 4, uses the caller-captured calendar day/zone, transitions earlier Allocated commitments to Missed only after a later same-Task commitment has been reached, freezes the source date and date source, preserves same-day/future/current commitments, and is idempotent. One receipt can contain multiple allocation transitions atomically. Automatic Missed transitions clear ordinary session undo history rather than adding an undo action or reversing later. Focused tests cover catch-up across contexts and the requirement that a later qualifying date exists.

**Step 6 implementation:** Done for Now and completion receipts include task/allocation dependencies, successor patches and linked work. Reopen receipts carry the new Unallocated allocation. Compensation tests verify all three lifecycle operations undo/redo their task/allocation/work state. Automatic reconciliation is not an ordinary undo command.

**Current limits:** Stage E Steps 1–6 remain in progress. Persistent desktop wiring for schema 4 timed display and Missed reconciliation is deferred to Stage H, as approved. Missed reconciliation also needs startup/resume/calendar-change orchestration and an application caller that derives the captured date from the dataset calendar zone. Step 7 cross-platform validation infrastructure and the consolidated native validation package remain. Accepted Milestone 1.4 progress remains **35%**.

### 2026-12-09 — Stage E Step 7 runner and lifecycle probe progress

**Implementation progress:** Steps 1–6 remain in progress and Step 7 remains in
progress. The seven numbered Windows scripts now share a UCRT64 launcher and
checkpoint runner. Native Step 7 is wired behind the explicit
`--execute-native` option, verifies the six offline PASS checkpoints and all
Stage C checkpoints before fixture access, and stops if a prior Step 7 attempt
is RUNNING or FAIL. A PASS checkpoint is hash-verified and reused. An interrupted
or failed native attempt is preserved and cannot be replayed automatically.
Accepted Milestone 1.4 progress remains **35%**.

Added `tests/Phase14LifecycleNativeProbe.cpp` and the opt-in
`TaskCompassPhase14LifecycleProbe` target (`EXCLUDE_FROM_ALL`). The probe requires
the existing isolated Windows port 34142, schema 4, the existing scoped
migrator identity, the recorded datadir and MariaDB version, and enforced
foreign-key/check constraints. It injects a failure after the Task root write
and checks that Task, Allocation, WorkEntry, CommandRecord and LocalChange counts
return to their original values. Its single successful run exercises
consumable/repeatable creation, schedule/reschedule, cancellation, Done for Now,
completion, reopening and undo/redo. It rejects a repeated run marker. The runner
backs up the schema and row data through the reader account before the probe,
then performs a read-only row comparison requiring every original row to remain
byte-identical and exact additions of Task=2, Allocation=6, WorkEntry=2,
CommandRecord=16 and LocalChange=16. It does not restore or clean up. Any
identity, grant, backup, authentication, probe, or comparison discrepancy
preserves state/evidence and blocks replay. No native database access was
performed while implementing or testing this code.

Focused Linux offline results for this update:

```text
cmake --build build --target TaskCompassPhase14LifecycleProbe -j2      PASS
python3 tests/Phase14CredentialStoreTests.py                           PASS, 8/8
python3 tests/Phase14StageEValidationPackageTests.py                   PASS, 7/7
python3 -m py_compile scripts/phase14/CredentialStore.py scripts/phase14/StageEValidation.py tests/Phase14CredentialStoreTests.py tests/Phase14StageEValidationPackageTests.py  PASS
git diff --check                                                       PASS
```

The package tests cover seven wrapper mappings and shell syntax, MSYS2 argument
conversion controls, refusal before any database call without the execution
flag, interrupted-attempt refusal without invoking readiness, preservation of
failure diagnostics and prior evidence, exact Stage C checkpoint preflight, and
row-comparison detection of a changed prior row. Credential tests are mock-only.
The C++ probe was built but deliberately not run. No native Windows behavior,
protected credential retrieval, automatic fixture readiness, MariaDB privilege,
row backup/delta, or recovery behavior has yet been established.

**Remaining before requesting native validation approval:** Review and finish the
consolidated Linux/Windows fixture procedures, confirm both use the owner-approved
protected credential source and readiness adapter, verify the full Windows
seven-step package on Windows only after approval, and document the exact backup,
expected writes, evidence paths and stop/recovery rules. There is no authorization
yet for any Stage E database-backed operation. Steps 1–7 are not complete and
Stage E has not been submitted for acceptance. No Stage F or Stage H work has
started.

### 2026-12-09 — Stage E Linux fixture-runner progress

Added `scripts/phase14/linux-stage-e-native-fixture.py` as the native Linux
companion to Windows Step 7. It requires an explicit `--execute-native` option
and refuses immediately without it. It targets only the existing Linux fixture
on port 34152, validates the saved marker, server version, datadir, schema,
SQL mode, identities and exact grants, and uses the shared Linux readiness
adapter to restart only that verified fixture. The credential helper retrieves
owner-entered values from the Linux Secret Service when available and otherwise
prompts without echo; an optional `--remember-credentials` flag permits
owner-approved protected storage. It preflights both existing migrator and
reader credentials before backup or writes. It creates a private evidence
directory, saves schema and row-only backups, records a RUNNING checkpoint before
the C++ probe, and will refuse any subsequent invocation once that checkpoint
exists. The post-probe phase is read-only and compares every original row plus
exact expected additions. No restore, cleanup, replay, account change, grant
change or migration is implemented.

If failure occurs during readiness, credential preflight, grant verification or
backup, the runner preserves diagnostic evidence but has not written the
RUNNING checkpoint, so an operator can correct that pre-write issue and invoke
the script again. The RUNNING checkpoint is persisted immediately before
starting the probe; any later exception or interruption preserves the fixture
and prevents replay. Recovery after that point is inspection-only and requires
a new scoped procedure; the runner contains no automatic recovery or cleanup.

Focused offline validation for the Linux runner and Windows package:

```text
python3 tests/Phase14CredentialStoreTests.py                 PASS, 8/8
python3 tests/Phase14StageEValidationPackageTests.py         PASS, 7/7
python3 tests/Phase14StageELinuxValidationTests.py           PASS, 2/2
python3 -m py_compile scripts/phase14/CredentialStore.py scripts/phase14/StageEValidation.py scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14CredentialStoreTests.py tests/Phase14StageEValidationPackageTests.py tests/Phase14StageELinuxValidationTests.py  PASS
git diff --check                                            PASS
```

The Linux tests verify the explicit no-approval guard runs before fixture
readiness and that the row comparator detects both exact additions and changes
to pre-existing rows. All checks are offline/mocked. The native Linux probe
binary was built but not executed. Windows wrappers have syntax and package
tests only; no Windows command or DPAPI access was run. These checks do not
establish native platform, MariaDB, credential-store, readiness, backup or
recovery behavior.

**Updated Step 7 status:** Linux and Windows orchestration sources now exist,
including credential/identity/grant preflight, backups, atomic rollback
verification, strict added-row comparison, evidence and no-replay checkpoint
guards. Before requesting native execution approval, review both scripts and
the final fixture plan as one package. Windows Steps 1–6 are ready for focused
offline execution after native Windows is separately scheduled; Windows Step 7
and the Linux native companion are not authorized to run yet. Implementation
progress remains Stage E Steps 1–7 **in progress**; accepted Milestone 1.4
progress remains **35%**.

### 2026-12-09 — Stage E native runner recovery review

The consolidated runner review found two needed safeguards and both are now
implemented. First, Windows Step 7 now records its non-replayable RUNNING
checkpoint only after account authentication, fixture identity/grant checks and
both backups pass. A pre-write failure is recorded with
`possibleWriteStarted: false`, its evidence is retained, and a later explicit
invocation may retry that safe preflight while preserving the failed attempt.
Once the checkpoint says a write may have started, ordinary retry is refused.
Second, Linux and Windows each expose an inspection-only continuation for a
RUNNING/FAIL attempt with a verified pre-write row backup. It writes a new
inspection report and current row dump, compares original rows and observed
additions, leaves the original checkpoint unchanged, and never marks the Step
PASS. Missing/changed baseline evidence or failed identity/grant checks stop the
inspection. Neither inspection nor retry performs rollback, restore or cleanup.

Windows Step 7 readiness, backups, probe diagnostics and inspection output are
directed to Stage E evidence; the shared Stage C command ledger is disabled for
Stage E operations. The shared Windows logging wrapper now honors that disabled
recorder without changing normal Stage C recording. Step 7 operator options are
`--execute-native` for the separately approved single probe and
`--inspect-native` for read-only inspection; the options are mutually exclusive.
Linux uses the corresponding `--execute-native` and `--inspect-native` options.
Credential prompting is non-echoing, and `--remember-credentials` explicitly
opts into Linux Secret Service storage. The Windows path reuses the existing
DPAPI-protected Stage C fixture vault. No password is generated, reset, printed
or written to evidence.

Focused offline validation now passes:

```text
python3 tests/Phase14CredentialStoreTests.py                 PASS, 8/8
python3 tests/Phase14StageEValidationPackageTests.py         PASS, 9/9
python3 tests/Phase14StageELinuxValidationTests.py           PASS, 2/2
python3 -m py_compile scripts/phase14/WindowsExecution.py scripts/phase14/StageEValidation.py scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14CredentialStoreTests.py tests/Phase14StageEValidationPackageTests.py tests/Phase14StageELinuxValidationTests.py  PASS
bash -n scripts/phase14/stage-e/windows-execution.sh scripts/phase14/stage-e/07-windows-native-fixture.sh  PASS
git diff --check                                            PASS
```

New package tests verify safe pre-write retry retention, refusal of any attempt
that may have written, and inspection routing without launching a database or
mutating its checkpoint. Linux tests verify the explicit native approval guard
and exact row comparison behavior. These remain offline checks only. The
`TaskCompassPhase14LifecycleProbe` target compiled successfully earlier in this
turn; it has not been run. Native Linux/Windows database validation and actual
credential-store access remain pending approval. Accepted Milestone 1.4 progress
remains **35%**; Stage E is not complete or submitted for acceptance.

### 2026-12-09 — Stage E credential-policy and backup-integrity refinement

Applied the permanent no-password-length rule to the credential path. Credential
prompting/storage accepts an owner-chosen empty string, and protected vaults can
round-trip it. The owner must still enter it locally through a TTY prompt when
no saved credential exists; noninteractive prompts fail closed. The Linux
validation adapter and existing Phase 1.4 Linux probe/reset prompts no longer
reject a value based on length. `DatabaseConfig` continues to enforce loopback,
port, schema and approved-account identity, while it no longer imposes a
password length rule. No account or password was changed.

Added immediate nonempty backup checks and row-backup checksums to both native
runners. Checkpoint records bind the pre-write row dump to its SHA-256, and
inspection-only continuation verifies that checksum before any read-only
database access. Expected writes, preservation, and recovery boundaries are
unchanged.

Focused results:

```text
cmake --build build --target StorageSafetyTests TaskCompassPhase14LifecycleProbe -j2  PASS
cmake --build build --target TaskCompass -j2                                      PASS
ctest --test-dir build -R '^StorageSafetyTests$' --output-on-failure             PASS, 1/1
python3 tests/Phase14CredentialStoreTests.py                                  PASS, 11/11
python3 tests/Phase14StageEValidationPackageTests.py                          PASS, 9/9
python3 tests/Phase14StageELinuxValidationTests.py                            PASS, 2/2
python3 -m py_compile scripts/phase13/linux-db-validation.py scripts/phase14/CredentialStore.py scripts/phase14/WindowsSecretVault.py scripts/phase14/WindowsExecution.py scripts/phase14/StageEValidation.py scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14CredentialStoreTests.py tests/Phase14StageEValidationPackageTests.py tests/Phase14StageELinuxValidationTests.py  PASS
bash -n scripts/phase14/stage-e/windows-execution.sh scripts/phase14/stage-e/07-windows-native-fixture.sh  PASS
git diff --check                                                               PASS
```

`StorageSafetyTests` confirms an explicitly selected empty password does not
bypass the allowed loopback/schema/account checks; it performs no connection.
The native lifecycle binary was rebuilt but not run. All database-backed and
native Windows operations remain unapproved and unexecuted. Accepted Milestone
1.4 progress remains **35%**.

### Stage E consolidated native fixture plan — approval pending

The full seven-script Windows package and Linux fixture runner are implemented
and have passed focused offline package/syntax tests on Linux. No Windows
execution, MariaDB connection, credential-store access, database write or
fixture readiness operation has been performed for Stage E.

**Operator sequence:** Run the following Windows scripts in order under native
MSYS2 UCRT64. Stop if any step is not PASS; each later step checks prior
checkpoints.

```bash
./scripts/phase14/stage-e/01-windows-build.sh
./scripts/phase14/stage-e/02-windows-task-calendar.sh
./scripts/phase14/stage-e/03-windows-allocation-lifecycle.sh
./scripts/phase14/stage-e/04-windows-work-completion.sh
./scripts/phase14/stage-e/05-windows-workspace-codecs.sh
./scripts/phase14/stage-e/06-windows-validation-infrastructure.sh
```

After Steps 1–6 are PASS and the native fixture plan below is approved, perform
the single Windows probe:

```bash
./scripts/phase14/stage-e/07-windows-native-fixture.sh --execute-native
```

The Linux companion, also only after approval, is:

```bash
python3 scripts/phase14/linux-stage-e-native-fixture.py --execute-native
```

Optional owner-approved Linux Secret Service storage may be requested with
`--remember-credentials`; omit it to keep prompted credentials in invocation
memory only. Windows uses the existing Stage C user-bound DPAPI vault. Both
scripts stop before a possible write on credential/authentication or fixture
preflight failure.

**Authorized targets/identities proposed for this one probe per platform:**
the existing Linux schema 4 fixture on loopback port 34152 at
`build-phase14-native-resume.H0VIHFwa/r/34152`, using its existing scoped
`taskcompass_phase14_migrate` and `taskcompass_phase14_read` accounts; and the
accepted Windows Stage C schema 4 fixture on loopback port 34142, generation
from its verified Stage C `results.json`, using the same two existing scoped
accounts. Both platforms must verify their saved marker, datadir, server
version, account identity, schema, strict SQL/check settings and exact current
grants before access. The shared readiness adapters may restart only these
already-provisioned, verified fixtures. No fixture replacement, account/grant
change, password change, migration, restore, development/user database access,
or unrelated test is included.

Each runner uses the reader account for a full schema backup and an ordered
row-only backup, recording checksums in private evidence before the durable
possible-write checkpoint. Windows captures `environment-report.sh` in Step 1;
the Linux runner captures a fresh report before fixture readiness and stores it
in each native evidence directory. The compiled `TaskCompassPhase14LifecycleProbe`
connects through the existing scoped migrator account, verifies schema 4,
injects failure immediately after the Task root write, and requires all five
affected table counts to return to their baseline. It then runs one synthetic
successful lifecycle covering consumable and repeatable Tasks, reschedule,
cancellation, Done for Now, completion, reopening and undo/redo. The expected
committed additions are exactly Task=2, Allocation=6, WorkEntry=2,
CommandRecord=16 and LocalChange=16. A read-only post-run dump must show all
pre-existing rows unchanged and exactly those additions. The records remain in
the fixtures; no cleanup or restore follows.

Windows evidence is stored under
`build-phase14-native-windows/stage-e/evidence/07-<run-id>/`, with checkpoint
state in `build-phase14-native-windows/stage-e/results.json`. Linux evidence is
stored under
`build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-<run-id>/`,
with checkpoint state in `step-e-evidence/results.json`. Both retain backups,
checksums, probe output/exit, row comparison and hashed evidence. Preserve all
prior failed/successful evidence and fixture data.

**Stop and recovery:** Stop on any missing/unusable credential, identity or
grant mismatch, unexpected process/listener, absent/changed baseline, empty or
failed backup, rollback mismatch, probe error/exit, prior-row change or
unexpected row delta. A failure before the possible-write checkpoint is a
read-only preflight attempt; its diagnostic evidence is retained and it may be
retried after correcting that preflight issue. After the checkpoint, never
replay or clean up. The only continuation is
`07-windows-native-fixture.sh --inspect-native` or
`python3 scripts/phase14/linux-stage-e-native-fixture.py --inspect-native`;
these use the pre-write checksum and current read-only dump, preserve the
original checkpoint and do not mark it PASS. If evidence is incomplete or
inspection finds a discrepancy, stop for owner review.

**Approval Requested — native database-backed validation:** Approve one
additive lifecycle probe on each of the two existing isolated fixtures listed
above, after Windows Steps 1–6 have PASS checkpoints. Risks are limited to
retaining the declared synthetic rows in those fixtures and possibly leaving a
partial transaction state if the verified atomic rollback itself fails; in
that case the script stops, preserves all evidence and fixture data, and blocks
replay/cleanup. No destructive recovery is proposed. Approval does not cover
fixture replacement, account/grant/password changes, migration, restoration,
development/user database access, Stage F or Stage H. No database operation
will occur without this separate approval.

### Stage E native validation authorization and Linux preflight correction — 2026-12-10

The owner approved the consolidated native Linux and Windows validation plan,
including one additive lifecycle probe on Linux port 34152 and Windows port
34142. Linux may proceed independently of Windows Steps 1–6. The owner will
run Windows Steps 1–7 in native MSYS2 UCRT64; Step 7 remains conditional on
Steps 1–6 passing. All prior restrictions and evidence-preservation conditions
in the approved plan remain in force. No Stage F or Stage H work is authorized.

The owner-reported Linux command
`python3 scripts/phase14/linux-stage-e-native-fixture.py --execute-native`
on 2026-12-10 reached automatic readiness and restarted/reverified the existing
fixture, then stopped during account preflight. MariaDB returned error 1044 for
`taskcompass_phase14_migrate` accessing `taskcompass_phase13_test`. The shared
Phase 1.3 Linux database adapter retains that schema as its default; the Stage E
runner had verified Phase 1.4 marker/grant metadata but failed to override the
adapter's global schema before identity queries. This was a runner targeting
defect, not evidence of a wrong password or fixture grant problem. No database
backup, possible-write checkpoint, lifecycle operation, account/grant change,
or password change occurred. Preserve the failed preflight evidence at
`build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T032029Z-51959/`.

The runner now explicitly pins the shared adapter schema to
`taskcompass_phase14_test` in both execution and read-only inspection paths.
`tests/Phase14StageELinuxValidationTests.py` adds an offline regression for this
schema selection. Focused validation after the correction:

```text
python3 tests/Phase14StageELinuxValidationTests.py                         PASS (3 tests)
python3 -m py_compile scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py  PASS
git diff --check                                                           PASS
```

These checks did not connect to MariaDB. The failed attempt is pre-write, so
the owner may retry the exact Linux command once; it will create a new evidence
directory and leave the failed evidence untouched. The runner will again
preflight both existing accounts, verify current grants, and make checksummed
backups before recording its possible-write checkpoint. If authentication or
identity fails again, stop and preserve evidence; do not change credentials or
grants. Linux native lifecycle validation remains pending. Windows validation
remains owner-run and pending. Accepted Milestone 1.4 progress remains
**35%**.

### Stage E Linux native probe identity-gate failure — 2026-12-10

The owner reran the approved Linux command after the schema-selection fix. Both
existing scoped accounts authenticated and passed identity/grant preflight, and
the runner saved full and row-only backups before starting the native probe.
The probe then exited 1 with the exact diagnostic:

```text
STOP: Explicit isolated fixture port, datadir and server version are required.
```

The compiled probe's identity gate was hardcoded to accept only Windows port
34142. Linux fixture port 34152 therefore failed that gate before its first SQL
identity query and before migration verification or any write. The runner
stopped, but its generic checkpoint was already marked
`possibleWriteStarted: true`, so the checkpoint must be treated as interrupted
until its evidence is reviewed. The saved row-only before and after dumps are
byte-identical (both SHA-256
`ebd549f02ba43a525fc0d1c5b98327441db669e051cf419cc3c8f404466f5062`); the
comparison records `preexistingRowsPreserved: true` and no added rows. Probe
stdout is empty. Preserve the complete evidence at
`build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T032403Z-52234/`
and preserve its `results.json` FAIL checkpoint. No lifecycle probe write was
committed and no account, grant or password was changed.

The native probe identity gate now accepts only the two approved platform
ports, 34142 and 34152, while retaining required datadir and server-version
identity checks. `tests/Phase14StageEValidationPackageTests.py` adds an offline
regression for the accepted ports. Focused checks after this correction:

```text
python3 tests/Phase14StageEValidationPackageTests.py                       PASS (10 tests)
python3 tests/Phase14StageELinuxValidationTests.py                         PASS (3 tests)
cmake --build build --target TaskCompassPhase14LifecycleProbe             PASS
python3 -m py_compile scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py tests/Phase14StageEValidationPackageTests.py  PASS
git diff --check                                                           PASS
```

These checks did not access the database. The prior FAIL checkpoint blocks a
plain second `--execute-native` invocation, and it must remain intact. A
narrowly guarded continuation is needed: it must verify the exact identity-gate
failure, empty probe stdout, checksummed byte-identical pre/post row dumps,
unchanged current fixture rows, and the existing checkpoint before allowing
the approved lifecycle operation to begin. No continuation or native database
operation has been run. Linux native Step 7 remains pending; Windows Steps 1–7
also remain pending. A new approval is required before attempting a checkpoint
continuation. Accepted Milestone 1.4 progress remains **35%**.

### Stage E Linux verified pre-write continuation — 2026-12-10

The owner authorized proceeding with a narrowly guarded continuation of the
same approved Linux lifecycle operation. The original FAIL checkpoint and
evidence remain preserved. The Linux runner now offers
`--resume-after-prewrite-identity-rejection`, which proceeds only when all of
the following are verified offline before fixture access: the exact prior
probe exit/stderr and empty stdout, matching private evidence hashes, the
failed checkpoint identity, row-only backup checksum and byte-identical
before/after dumps, empty added-row delta and unchanged-prior-row result.
After local credentials, identity and grants are checked, it takes a new
checksummed backup and requires the current row snapshot to equal the preserved
baseline before updating the checkpoint. The prior checkpoint is copied into
the new evidence and linked in `priorAttempts`; no old evidence is rewritten.
If any guard fails, it stops. No database continuation has yet been run.

Focused offline validation:

```text
python3 tests/Phase14StageELinuxValidationTests.py       PASS (5 tests)
python3 tests/Phase14StageEValidationPackageTests.py     PASS (10 tests)
python3 -m py_compile scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py  PASS
git diff --check                                         PASS
```

The lifecycle probe target was rebuilt after correcting its allowed-port
identity guard; the build passed. These checks did not access MariaDB. To
continue the single already-approved Linux operation, the owner must run this
exact command locally so the existing credentials are collected only through
the non-echoing prompts:

```bash
python3 scripts/phase14/linux-stage-e-native-fixture.py --resume-after-prewrite-identity-rejection
```

This does not reset credentials, alter grants, restore a backup, or replace the
fixture. The continuation rechecks current fixture rows against the preserved
pre-write baseline before it permits the probe. On any unexpected result,
preserve the newly printed evidence path and stop; do not rerun or clean up.
Linux native Step 7 remains pending until this continuation passes. Windows
Steps 1–7 remain pending owner execution. Accepted Milestone 1.4 progress
remains **35%**.

### Stage E verified continuation checkpoint schema correction — 2026-12-10

The owner invoked the verified continuation, which stopped immediately with
`Resume requires the preserved failed possible-write checkpoint.` No fixture
readiness, credential prompt, database connection or write occurred. The cause
was that the continuation validator expected `port` and `schema` fields in the
Step 7 `results.json` record, while the established checkpoint format stores
those identities in the checksummed `fixture-marker.json` evidence instead.
The validator now checks the historical checkpoint fields as recorded and
validates port 34152/schema `taskcompass_phase14_test` from that checksummed
marker. An offline regression constructs the same checkpoint format and
verifies both valid and tampered evidence handling.

```text
python3 tests/Phase14StageELinuxValidationTests.py  PASS (5 tests)
python3 -m py_compile scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py  PASS
git diff --check                                    PASS
```

The Linux continuation remains authorized but has not yet reached fixture
access. Run the full option spelling exactly:

```bash
python3 scripts/phase14/linux-stage-e-native-fixture.py --resume-after-prewrite-identity-rejection
```

Accepted Milestone 1.4 progress remains **35%**; native Linux and Windows Stage
E validation remain pending.

### Stage E Linux lifecycle probe stale-revision failure — 2026-12-10

The owner ran the authorized verified pre-write continuation. Credential,
fixture identity/grant, evidence-integrity and current-row-baseline checks all
passed. The lifecycle probe then exited 1 with:

```text
STOP: Record changed or is unavailable. Refresh before retrying.
```

Evidence at
`build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T034708Z-53480/`
records the exact error, an empty probe stdout, preserved pre-existing rows, and
these committed additions relative to its pre-write baseline:

```text
Task=1, Allocation=2, CommandRecord=5, LocalChange=5, WorkEntry=0
```

This pinpoints the failure after the consumable Task creation, schedule,
reschedule, and reschedule undo/redo operations. Each command commits
individually, so these rows are persisted and must remain in the fixture. The
probe next attempted cancellation with the allocation revision captured before
undo/redo. Undo/redo advances the current revision; cancellation correctly
rejected the stale expected revision before its own write. No cleanup, restore,
or replay was performed. Preserve this FAIL checkpoint and all earlier
successful and failed evidence. The fixture now contains the partial synthetic
operation above in addition to its original records.

The probe now rereads the rescheduled allocation after redo, verifies it is
still Allocated, and uses its current revision for cancellation. A focused
offline source regression checks this refresh ordering. The Linux runner now
prints the captured redacted probe diagnostic and observed row delta alongside
its STOP line. Focused checks after the correction:

```text
python3 tests/Phase14StageEValidationPackageTests.py       PASS (11 tests)
python3 tests/Phase14StageELinuxValidationTests.py         PASS (5 tests)
cmake --build build --target TaskCompassPhase14LifecycleProbe  PASS
python3 -m py_compile scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py tests/Phase14StageEValidationPackageTests.py  PASS
git diff --check                                           PASS
```

No database operation followed the failed probe. The previous run ID cannot
be replayed: it already has committed rows, and no operation-level continuation
checkpoint was recorded for the remaining lifecycle. To finish Linux Step 7,
an explicit, separately approved fresh additive probe would need a new run ID.
Its pre-write guards would verify this failed attempt's exact error, checksums,
and recorded partial delta, take a fresh backup, and require the live row
snapshot to match the preserved post-attempt dump. It would leave all partial
rows untouched and compare only the new operation's exact expected additions
(Task=2, Allocation=6, WorkEntry=2, CommandRecord=16, LocalChange=16). The
current runner does not yet provide this continuation mode. No additional
native database operation is authorized or has been run. Windows Steps 1–7
remain pending; accepted Milestone 1.4 progress remains **35%**.

### Stage E new-probe continuation after the partial Linux failure — 2026-12-10

The owner authorized one additional fresh additive Linux probe after the
partially committed attempt. The original partial attempt and both earlier
failed attempts remain preserved. The stale-revision correction is in the
probe source and built. The runner adds the explicit mode
`--execute-new-after-verified-partial-failure`; it never reuses the old run ID
or repeats its commands.

Before fixture access, this mode verifies the failed checkpoint, complete
evidence hashes, exact stale-revision diagnostic, empty stdout, checksummed
backups, the recorded partial row delta (Task=1, Allocation=2,
CommandRecord=5, LocalChange=5, WorkEntry=0), and preserved original rows.
After local credential, identity and grant preflight, it makes a fresh
checksummed backup and compares the live row set exactly with the prior
attempt's saved post-run rows. Any mismatch stops before the new possible-write
checkpoint. The old checkpoint is preserved in new evidence and linked through
`priorAttempts`. The new operation uses a new run ID and compares only its own
additions against the existing exact expected delta. No restore or cleanup is
performed.

Focused offline validation after adding this mode:

```text
python3 tests/Phase14StageELinuxValidationTests.py       PASS (6 tests)
python3 tests/Phase14StageEValidationPackageTests.py     PASS (11 tests)
cmake --build build --target TaskCompassPhase14LifecycleProbe  PASS (already up to date)
python3 -m py_compile scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py tests/Phase14StageEValidationPackageTests.py  PASS
git diff --check                                         PASS
```

No native database action was run during this correction. The owner must run
the approved new probe locally to enter existing credentials through the
non-echoing prompts:

```bash
python3 scripts/phase14/linux-stage-e-native-fixture.py --execute-new-after-verified-partial-failure
```

If any preflight or row comparison stops, preserve its evidence and do not
retry automatically. If the new lifecycle probe starts and reports any
unexpected result, preserve the evidence path and stop without replay or
cleanup. Linux Stage E Step 7 remains pending; Windows Steps 1–7 remain pending.
Accepted Milestone 1.4 progress remains **35%**.

### Stage E schema 4 daily-receipt persistence failure — 2026-12-10

The owner ran the approved fresh additive probe. It stopped after committing
the Task creation, schedule/reschedule, undo/redo and cancellation steps. The
captured failure was:

```text
STOP: Daily receipts require a schema-3 task.
```

Evidence at
`build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T040222Z-54190/`
records `Task=1, Allocation=3, CommandRecord=6, LocalChange=6, WorkEntry=0`
relative to this run's pre-write baseline. Original rows remain preserved. The
schema 4 completion receipt was rejected before its database transaction wrote
any records. All committed partial rows and the FAIL checkpoint remain in
place; no cleanup, restore, or replay followed.

Cause: `MariaDbWorkspaceRepository::write` rejected any daily receipt unless
the workspace used schema 3, although schema 4 WorkEntry persistence includes
allocation linkage and is required for completion, undo/redo and Done for Now.
The adapter now permits task daily receipts on schema 3 and schema 4. The native
probe has a guarded continuation that verifies the exact failed evidence and
partial row delta, checks the current fixture still matches the saved
post-attempt rows, validates the existing run's intermediate allocation chain,
and continues only the unexecuted completion/reopen/repeatable steps. It does
not replay earlier operations. It checks remaining additions of Task=1,
Allocation=3, WorkEntry=2, CommandRecord=10 and LocalChange=10, plus the full
operation delta of Task=2, Allocation=6, WorkEntry=2, CommandRecord=16 and
LocalChange=16 from the run's original baseline.

Focused checks after this correction:

```text
python3 tests/Phase14StageELinuxValidationTests.py       PASS (7 tests)
python3 tests/Phase14StageEValidationPackageTests.py     PASS (13 tests)
cmake --build build --target TaskCompassPhase14LifecycleProbe  PASS
python3 -m py_compile scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py tests/Phase14StageEValidationPackageTests.py  PASS
git diff --check                                         PASS
```

No database operation followed the failed probe. The approved additional probe
has stopped with committed partial rows, so another database write needs
specific owner approval.

**Approval Requested — continue the existing Linux run:** Approve one
checkpointed continuation of run `20261210T040222Z-54190` on the existing
isolated fixture at `127.0.0.1:34152`, using only the existing
`taskcompass_phase14_migrate` and `taskcompass_phase14_read` credentials. The
runner will verify the saved failure, checksums, current fixture identity and
exact post-attempt row snapshot before creating a new continuation checkpoint.
It will perform only the remaining lifecycle operations, preserve all current
rows and evidence, and stop on any mismatch. It will not replay earlier
operations, reset accounts, change grants, restore or clean up. Stage E Linux
Step 7 remains pending until a PASS result. Windows Steps 1–7 remain pending;
accepted Milestone 1.4 progress remains **35%**.

### Stage E owner Windows Steps 1–5 passed; Step 6 portability correction — 2026-12-11

The owner reports Windows Stage E Steps 1–5 PASS with preserved checkpoints:

```text
01  build  PASS
02  task/calendar  PASS
03  allocation lifecycle  PASS
04  daily work/completion  PASS
05  workspace codecs  PASS
```

Windows Step 6 stopped during check 3, the offline Linux fixture safety tests.
The exact failure was `OSError: [WinError 1314] A required privilege is not
held by the client` when the test attempted to create a symlink representing
Linux `/proc/<pid>/cwd`. No database readiness or native database operation was
run by the failing test; Step 6 check 4 did not run. The Step 6 failure and
diagnostics are preserved in the owner checkpoint
`build-phase14-native-windows/stage-e/evidence/06-20261211T015351Z-6600/`.
Steps 1–5 remain PASS and are not to be repeated.

The test now represents the kernel `/proc` symlink through a mocked `readlink`
result, so Windows offline validation does not require Developer Mode or
elevated symlink privileges. The production readiness code's exact path
identity check remains intact. A second portability issue surfaced while
rerunning locally: two historic-evidence tests assumed `results.json` would
still point to failed attempt `20261210T175307Z-9432`, although Linux Step 7
has since advanced the active checkpoint to PASS. Those historic failure tests
now run only while that exact failure remains active; otherwise they skip
without altering historical evidence.

Focused checks after both corrections:

```text
python3 -m py_compile scripts/phase14/CredentialStore.py scripts/phase14/StageEValidation.py scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14CredentialStoreTests.py tests/Phase14StageEValidationPackageTests.py tests/Phase14StageELinuxValidationTests.py  PASS
python3 tests/Phase14CredentialStoreTests.py  PASS (12 tests)
python3 tests/Phase14StageEValidationPackageTests.py  PASS (17 tests)
python3 tests/Phase14StageELinuxValidationTests.py  PASS (15 tests, 2 historic-checkpoint tests skipped because the active checkpoint has advanced)
git diff --check  PASS
```

These were local offline checks, not native Windows confirmation. Rerun only
the failed Windows Step 6 to record its corrected native Windows result; do not
repeat Steps 1–5. Keep Steps 1–5 checkpoints and failed Step 6 evidence intact.
After Step 6 passes, Windows Step 7 remains conditional and must be invoked
once with `--execute-native`; the prior review's native identity, credential,
backup and stop conditions still apply. Stage E remains unaccepted and accepted
Milestone 1.4 progress remains **35%**.

### Stage E Windows Step 7 read-only inspection — 2026-12-11

After the evidence-redaction crash, the owner ran only
`./scripts/phase14/stage-e/07-windows-native-fixture.sh --inspect-native`.
Automatic fixture identity and credential preflight passed. The inspection
report states:

```text
checkpointStatusUnchanged: FAIL
observedAddedRows: {}
preexistingRowsPreserved: true
interpretation: Inspection does not mark Step 7 PASS or authorize replay/cleanup.
```

The read-only row comparison therefore observed no committed row additions or
changed pre-existing rows relative to the pre-write backup. This does not make
Step 7 PASS: the native probe result and full lifecycle requirements remain
unverified. The report omitted the stored `probeExit` and lifecycle-progress
tail, which are needed to distinguish a no-write probe failure from a completed
probe with a runner-handling failure. No native execution or database write
occurred during inspection. Preserve the Step 7 FAIL checkpoint, its evidence,
the inspection evidence at
`build-phase14-native-windows/stage-e/evidence/07-inspection-20261211T051604Z-14964/`,
the fixture and prior backups. Do not rerun Step 7 or perform cleanup.

The remaining diagnostic is local file inspection only: read `probeExit`,
`reason`, `evidenceDirectory`, and the `lifecycle-progress.log` from the
original Step 7 record. Do not query the database again for this information.
Until these saved fields are reconciled, no continuation or fresh execution is
proposed. Stage E remains unaccepted and accepted Milestone 1.4 progress remains
**35%**.

### Stage E Windows no-write rollback boundary diagnosed — 2026-12-11

The owner supplied the saved Step 7 record after the read-only inspection:

```text
runId=20261211T020910Z-200
status=FAIL
probeExit=1
possibleWriteStarted=true
reason=module 'phase13_db' has no attribute 'redact_output'
lifecycle-progress.log: injected transaction rollback: begin
inspection: observedAddedRows={}, preexistingRowsPreserved=true
```

The redaction exception hid the child's stderr, so the exact MariaDB diagnostic
cannot be recovered from this evidence. The probe exited during its first
injected rollback test and did not report that test complete. The read-only row
inspection proves the fixture remains identical to the row backup. Review of
the SQL and write sequence found the likely immediate defect: the previous
uniqueness-order correction inserted `CommandRecord` before writing a newly
created Task root, while schema 4 retains the CommandRecord target foreign key
to Task. The existing Linux continuation did not create a Task and could not
exercise that ordering. This source-level cause is established; the Windows
server error text itself was not captured.

The repository writer now preserves both required orderings: release an
existing ongoing Allocation key first when a receipt's root will reactivate a
conflicting allocation; then write the root entity so its target FK exists;
then insert CommandRecord before patches and daily history that reference its
command ID. The injected rollback test now fails after both the Task root and
CommandRecord have been written, so the transaction rollback check covers both
rows. The Windows Step 7 runner now rebuilds the current lifecycle probe before
database access and saves build output in the new attempt evidence. A guarded
`--retry-after-verified-no-write-inspection` path accepts only this exact
failed attempt after verifying its backup hashes, progress boundary, saved
probe exit, inspection evidence hashes and byte-level row equivalence. Any
mismatch stops without a write. This creates a new operation ID and never
replays the failed operation.

Focused offline checks after these corrections:

```text
python3 -m py_compile scripts/phase14/StageEValidation.py tests/Phase14StageEValidationPackageTests.py  PASS
python3 tests/Phase14StageEValidationPackageTests.py  PASS (20 tests; includes root/CommandRecord ordering, rollback injection boundary, redaction and verified no-write retry gate)
cmake --build build --target CommandServiceTests TaskCompassPhase14LifecycleProbe --parallel 2  PASS
build/CommandServiceTests  PASS
git diff --check  PASS
```

No native database execution or fixture change was performed for this
correction. The failed attempt and inspection evidence remain preserved. A
second Windows native execution requires explicit approval because the initial
native invocation failed before the lifecycle operations and the corrected
runner creates a new operation ID. If approved, the exact command is:

```sh
./scripts/phase14/stage-e/07-windows-native-fixture.sh --retry-after-verified-no-write-inspection
```

Because this correction also changed the Step 6 offline package tests and the
Step 7 runner after the owner's Step 6 PASS, rerun only the offline Step 6
script before the approved native retry:

```sh
./scripts/phase14/stage-e/06-windows-validation-infrastructure.sh
```

Steps 1–5 are unchanged and remain PASS; do not repeat them.

**Owner decision — 2026-12-11:** The owner approved one new native Windows
Step 7 lifecycle probe on isolated port 34142 using
`--retry-after-verified-no-write-inspection`, conditional on the updated
Windows Step 6 offline validation passing first. This approval does not
authorize restore, cleanup, account/grant/password changes, migration, or
development/user database access. Await the Step 6 PASS result before invoking
the approved Step 7 command.

### Stage E guarded retry option-forwarding correction — 2026-12-11

The owner ran Step 6 and then the approved guarded Step 7 retry. Step 6 printed
`PASS checkpoint already verified` and did not rerun its checks. Step 7 stopped
before database access with:

```text
Step 7 has a prior RUNNING or possibly written attempt. Inspect its evidence with --inspect-native; do not replay the lifecycle probe.
```

Offline inspection found the verified no-write evidence check had succeeded,
but `stage-e/windows-execution.sh` converted every nonempty native option into
`--execute-native`. Thus `--retry-after-verified-no-write-inspection` never
reached Python and the correct interrupted-attempt guard rejected it. No new
database operation occurred; the prior inspection still reports unchanged
fixture rows.

The launcher now forwards the selected native option unchanged. Step 6 accepts
`--refresh-checkpoint` to rerun its offline checks while preserving the old
PASS evidence in `priorAttempts`; the default remains a verified PASS
short-circuit. Focused tests cover option forwarding and Step 6 refresh
checkpoint preservation. Results:

```text
python3 -m py_compile scripts/phase14/StageEValidation.py tests/Phase14StageEValidationPackageTests.py  PASS
python3 tests/Phase14StageEValidationPackageTests.py  PASS (21 tests)
bash -n scripts/phase14/stage-e/windows-execution.sh scripts/phase14/stage-e/06-windows-validation-infrastructure.sh scripts/phase14/stage-e/07-windows-native-fixture.sh  PASS
git diff --check  PASS
```

The next owner command is the refreshed offline Step 6 only:

```sh
./scripts/phase14/stage-e/06-windows-validation-infrastructure.sh --refresh-checkpoint
```

After it records PASS, the already approved guarded native retry remains:

```sh
./scripts/phase14/stage-e/07-windows-native-fixture.sh --retry-after-verified-no-write-inspection
```

The retry approval is unchanged and conditional on Step 6 PASS. Preserve the
old Step 6 and Step 7 evidence; no Stage F/H work or additional native attempt
is authorized beyond this one guarded retry.

It first validates the preserved no-write evidence, rebuilds the probe, verifies
the existing port 34142 fixture and protected credentials, and saves a fresh
full and row-only backup before its single additive probe. It performs no
restore, cleanup, migration, account/grant/password change or development/user
database access. Any unexpected result stops and preserves the new evidence;
do not automatically replay it. Windows Step 7 remains FAIL until this
approved run and exact row comparison pass. Stage E remains unaccepted and
accepted Milestone 1.4 progress remains **35%**.

### Stage E Windows Step 6 second offline portability failure — 2026-12-11

The owner reran only Windows Step 6 after the `/proc/<pid>/cwd` symlink fix.
The same offline test advanced past symlink creation and failed because its
Linux helper called `os.getuid()`, which native Windows Python does not provide:

```text
AttributeError: module 'os' has no attribute 'getuid'. Did you mean: 'getpid'?
```

Evidence is preserved at
`build-phase14-native-windows/stage-e/evidence/06-20261211T020224Z-5244/`.
No native database operation occurred. The test fixture now mocks the
Linux-only UID primitive consistently with the already mocked `/proc` readlink
and socket type. Production readiness code is unchanged.

Focused local checks after this correction:

```text
python3 -m py_compile scripts/phase14/CredentialStore.py scripts/phase14/StageEValidation.py scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14CredentialStoreTests.py tests/Phase14StageEValidationPackageTests.py tests/Phase14StageELinuxValidationTests.py  PASS
python3 tests/Phase14CredentialStoreTests.py  PASS (12 tests)
python3 tests/Phase14StageEValidationPackageTests.py  PASS (17 tests)
python3 tests/Phase14StageELinuxValidationTests.py  PASS (15 tests, 2 historical-checkpoint tests skipped)
git diff --check  PASS
```

These remain offline Linux results. Rerun only Windows Step 6 to verify the
test fixture on native UCRT64; Steps 1–5 and both failed Step 6 evidence
directories remain preserved. Do not run Step 7 until Step 6 records PASS.
Stage E remains unaccepted; accepted Milestone 1.4 progress remains **35%**.

### Stage E Windows Step 6 passed; Step 7 evidence-redaction crash — 2026-12-11

The owner reports that the corrected Windows Step 6 completed all four checks
and recorded PASS at
`build-phase14-native-windows/stage-e/evidence/06-20261211T020830Z-5640/`.
Windows Step 7 was then explicitly started on the existing isolated fixture
port 34142. Automatic fixture readiness and credential preflight completed;
the native lifecycle child process began and emitted
`Lifecycle: injected transaction rollback: begin`.

The Python runner then crashed while handling the completed child result:

```text
AttributeError: module 'phase13_db' has no attribute 'redact_output'
```

The runner called an output-redaction helper that the shared Phase 13 database
adapter does not provide. Since the C++ probe may have completed writes before
the Python evidence handler crashed, this is a possible-write failure. The
fixture and Step 7 evidence must be preserved. Do not rerun `--execute-native`,
restore, clean up, or otherwise change the fixture. Read-only inspection is
required first. The recorded progress line alone does not establish how far
the child proceeded; use its durable checkpoint and a current row-only dump.

The runner now uses a local byte-safe redaction function consistent with the
existing Windows `redact_bytes` policy. A focused regression covers replacing
owner-selected secrets in captured byte output. Local offline checks:

```text
python3 -m py_compile scripts/phase14/StageEValidation.py tests/Phase14StageEValidationPackageTests.py  PASS
python3 tests/Phase14StageEValidationPackageTests.py  PASS (18 tests)
git diff --check  PASS
```

No database operation was performed for this correction. The Step 7 RUNNING/FAIL
checkpoint is expected to have `possibleWriteStarted=true` and should retain
`probeExit` if the child returned before the evidence-handler exception. Run
only the read-only inspection mode with the corrected runner:

```sh
./scripts/phase14/stage-e/07-windows-native-fixture.sh --inspect-native
```

Inspection requires current Step 1–6 PASS checkpoints and existing protected
credentials, authenticates with the read-only account, captures the current
fixture rows, and leaves the original Step 7 checkpoint and fixture contents
unchanged. It does not mark Step 7 PASS or authorize replay. Preserve its output
and evidence for reconciliation. If the exact expected row additions and
`probeExit=0` are both confirmed, report them for review; if either is missing
or differs, stop and await a scoped recovery decision. Stage E remains
unaccepted and accepted Milestone 1.4 progress remains **35%**.

### Stage E Windows package final readiness review — 2026-12-10

The Windows execution path was reviewed end to end for a **fresh** Stage E
validation, including `StageEValidation.py`, all seven numbered MSYS2 UCRT64
wrappers, the shared Stage C Windows fixture readiness adapter, the lifecycle
probe, and the offline package tests. No Linux continuation mode is used by the
fresh Windows path. It starts a distinct recorded operation ID, verifies the
Stage C checkpoints, authenticates the existing scoped migrator and reader on
the existing schema 4 fixture at port 34142, captures full and row-only
backups, records a durable RUNNING checkpoint before the first possible write,
and makes only a read-only row comparison after the one probe attempt. A
possibly written failure is not replayed; `--inspect-native` is read-only and
does not mark the attempt PASS. A failure that occurs before writes can be
retried while preserving its prior-attempt evidence.

The review confirmed that the fresh probe shares the Linux-validated
schema-4 daily Allocation-root receipt handling, MariaDB uniqueness-safe
transaction ordering, timestamp correction, and revision refresh after
Undo/Redo. The probe's lifecycle sequence includes rollback, consumable
schedule/reschedule/cancel/complete/reopen and their Undo/Redo paths, plus
repeatable Done for Now and its Undo/Redo. It rereads the workspace before
using post-Undo/Redo revisions and keeps task/allocation references tied to
stable snapshots. Original operation identity is included in the generated
marker titles, operation plan, probe environment and record queries. Progress
events are flushed by the C++ probe and printed by the Python runner.

Two Windows package defects were corrected during this readiness review. The
Step 6 source assertion still expected the old Task-only schema-4 daily receipt
guard, so it would fail on the corrected implementation; it now verifies both
schema-4 Task-root and Allocation-root paths and linked-Task resolution. A
focused test also asserts that an ongoing-allocation patch frees a unique slot
before the receipt root is reactivated. The Windows progress poller previously
waited on the child while leaving stdout/stderr pipes undrained, which could
block a verbose child before progress or completion; dedicated reader threads
now drain both streams while progress is polled.

Focused offline validation:

```text
python3 -m py_compile scripts/phase14/StageEValidation.py tests/Phase14StageEValidationPackageTests.py  PASS
python3 tests/Phase14StageEValidationPackageTests.py  PASS (17 tests; includes seven wrapper syntax/number checks, credential preflight/checkpoint guards, schema-4 receipts, uniqueness write order, and progress draining)
git diff --check  PASS
```

The package test suite initially failed one stale schema-4 receipt assertion;
that specific defect was corrected, and the rerun passed. No native Windows or
Linux database operation, fixture change, credential change, or broad
regression suite was run during this review. The exact Windows service/client
behavior and native UCRT64 build remain unverified until the owner runs the
numbered package. If Step 7 fails after the RUNNING checkpoint, stop and
preserve the fixture and evidence; do not rerun it. The read-only inspection
command can document the actual row delta, after which any recovery proposal
requires separate review and approval.

The seven commands, run from the repository root in native MSYS2 UCRT64 and in
order, are:

```sh
bash scripts/phase14/stage-e/01-windows-build.sh
bash scripts/phase14/stage-e/02-windows-task-calendar.sh
bash scripts/phase14/stage-e/03-windows-allocation-lifecycle.sh
bash scripts/phase14/stage-e/04-windows-work-completion.sh
bash scripts/phase14/stage-e/05-windows-workspace-codecs.sh
bash scripts/phase14/stage-e/06-windows-validation-infrastructure.sh
bash scripts/phase14/stage-e/07-windows-native-fixture.sh --execute-native
```

Each command records its checkpoint and evidence. Steps 2–6 require preceding
PASS checkpoints. Step 7 additionally requires all six Stage E checkpoints,
all eight accepted Stage C checkpoints, existing protected Windows credentials,
and successful identity/grant checks for both fixture accounts before it backs
up rows or permits the lifecycle probe. Passwords are neither generated nor
reset. If DPAPI credentials cannot be read or authentication fails, Step 7
stops before writes and identifies the account and port. No GUI test is part of
Stage E; Stage H remains the planned manual GUI checkpoint. No Stage F or
Stage H work was performed. Stage E acceptance and accepted-progress changes
remain pending; accepted Milestone 1.4 progress remains **35%**.

The agent attempted the owner-approved continuation from the restricted
Codex/Linux sandbox. Automatic fixture readiness preserved stale PID/socket
markers and attempted to start the existing fixture, but it timed out after 30
seconds with `Cannot open netlink socket: Operation not permitted`; MariaDB's
saved server log reports an exclusive Aria/InnoDB lock conflict for the shared
datadir. The attempt stopped before credential prompts, SQL, backup creation,
checkpoint replacement or lifecycle writes. Its diagnostic evidence is
`build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T062438Z-2/`.
The existing FAIL checkpoint for run `20261210T040222Z-54190` is unchanged.
The continuation must be invoked from the owner's native Linux shell, where the
approved fixture process and loopback listener are visible; the restricted
agent sandbox cannot safely control this fixture's network namespace.

### Stage E preserved-listener readiness recovery — 2026-12-10

The owner approved read-only inspection of the listener that blocked the next
continuation attempt. Inspection confirmed PID `51975` is owned by the current
Linux user and runs exactly
`/usr/sbin/mariadbd --defaults-file=<isolated port 34152>/server.cnf`; its
working directory is the matching isolated `data` directory and its loopback
listener is on port 34152. The original PID and socket markers are still
preserved as `server.pid.stale-20261210T062438Z-2` and
`server.sock.stale-20261210T062438Z-2`. No marker was restored, renamed,
deleted or rewritten by inspection.

The existing readiness code rejected this process because the active PID
marker had already been preserved as stale evidence. The owner-approved
continuation retried after the read-only identity check, but stopped before SQL
because readiness still expected an active marker. Evidence:
`build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T065359Z-58291/`.
No password prompt, SQL, backup, checkpoint replacement or lifecycle write
occurred. The original FAIL checkpoint and committed partial lifecycle rows
remain unchanged.

The shared Linux readiness adapter now has a narrow adoption path for this
state: it accepts a listener only when a single preserved PID marker contains
the listener PID, its paired preserved socket marker is a socket, and the
process owner, exact server executable/configuration command line, working
directory and loopback listener all match the fixture. It leaves both stale
markers untouched and repeats these checks before database access. Focused
offline coverage verifies acceptance of the exact fixture and rejection of a
PID mismatch or unrelated process:

```text
python3 tests/Phase14StageELinuxValidationTests.py       PASS (8 tests)
python3 tests/Phase14StageEValidationPackageTests.py     PASS (13 tests)
python3 -m py_compile scripts/phase13/linux-db-validation.py scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py  PASS
git diff --check                                         PASS
```

No native database operation has run after the preserved daily-receipt failure.
The owner should now run the already approved continuation from the native
Linux shell so existing credentials can be entered through the secure local
prompts:

```bash
python3 scripts/phase14/linux-stage-e-native-fixture.py --continue-after-verified-daily-receipt-failure
```

This verifies the exact preserved checkpoint and row state before continuing;
it does not replay completed operations. If it reports any mismatch or
unexpected result, preserve the printed evidence path and stop. Linux Stage E
Step 7 remains pending; Windows Steps 1–7 remain pending. Accepted Milestone
1.4 progress remains **35%**.

### Stage E completion/undo/redo continuation crash — 2026-12-10

The owner ran the approved continuation of lifecycle run
`20261210T040222Z-54190`. It committed consumable completion, undo and redo,
then the native probe terminated with signal 11 (`probe.exit` is `-11`). The
preserved after-snapshot delta from this invocation is Task=1, Allocation=1,
WorkEntry=1, CommandRecord=3 and LocalChange=3. The combined snapshot from the
original pre-probe baseline reports Task=1, Allocation=3, WorkEntry=1,
CommandRecord=9 and LocalChange=9, with all original baseline rows preserved.
The completion WorkEntry is linked to the satisfied Allocation and its Task
is completed. No additional operation ran after the signal. All evidence and
the FAIL checkpoint remain preserved at
`build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T070151Z-58711/`.
No restore, cleanup or replay followed.

Cause: the C++ continuation replaced the workspace snapshot vector and then
read the Task ID through an iterator into the invalidated vector. The code now
captures the stable Task ID before refreshing the snapshot. Its guarded
continuation recognizes the exact post-completion/undo/redo state by checking
the completed consumable Task, the three-allocation history and replacement
links, the single active completion receipt linked to its satisfied
Allocation, and the exact command history. It skips those already committed
operations, then continues with reopening and the repeatable Done for Now
checks. A new Python continuation option validates the failed evidence hashes,
the exact observed row delta, the embedded prior daily-receipt checkpoint and
the current before-snapshot before creating a new checkpoint. It will compare
the remaining additions against Task=1, Allocation=3, WorkEntry=1,
CommandRecord=7 and LocalChange=7 and verify the combined final delta against
the original probe baseline. It does not restore, clean up, replay, or alter
accounts/grants.

Focused offline checks and build after the correction:

```text
python3 tests/Phase14StageELinuxValidationTests.py       PASS (9 tests)
python3 tests/Phase14StageEValidationPackageTests.py     PASS (13 tests)
cmake --build build --target TaskCompassPhase14LifecycleProbe  PASS
python3 -m py_compile scripts/phase13/linux-db-validation.py scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py  PASS
git diff --check                                         PASS
```

No native database operation was performed after the signal. Stage E Step 7
remains pending, as do Windows Steps 1–7. Accepted Milestone 1.4 progress
remains **35%**.

**Approval Requested — continue the preserved Linux lifecycle run:** Approve
one continuation on the existing isolated fixture at `127.0.0.1:34152`, using
only the already authorized `taskcompass_phase14_migrate` and
`taskcompass_phase14_read` credentials. The continuation first verifies the
preserved SIGSEGV checkpoint, backup checksums, the exact committed
completion/undo/redo row delta and the current row snapshot against the
original failed run. It then performs only reopening, its undo/redo checks,
and repeatable Done for Now with its undo/redo checks. The expected remaining
delta is Task=1, Allocation=3, WorkEntry=1, CommandRecord=7 and LocalChange=7;
the combined final delta must match the approved full lifecycle expectation
and preserve original rows. No migration, account/grant change, restore,
cleanup, fixture replacement, development/user database access or Windows
test is included. Any identity, evidence or row mismatch stops before writes;
an unexpected result after writing is preserved and not replayed. The owner
must enter existing credentials through the secure local prompts. Stage E
remains incomplete until this continuation and Windows validation pass.

### Stage E pre-write continuation identifier rejection — 2026-12-10

The owner approved and ran the completion/undo/redo continuation command. The
runner passed the fixture and credential checks, then the probe stopped before
writes with:

```text
STOP: Preserved partial lifecycle Task is missing or has an unexpected state.
```

The checkpoint for attempt `20261210T094351Z-62625` records exit 1, an empty
stdout, the diagnostic above, an empty row delta, and identical before/after
row snapshots. `preexistingRowsPreserved` is true. The evidence is preserved
at `build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T094351Z-62625/`.
No lifecycle operation was committed by this attempt.

Cause: the probe searched for Task title
`Stage E lifecycle probe 20261210T070151Z-58711`, which is the intermediate
continuation attempt ID. The persisted Task title uses the original operation
ID `20261210T040222Z-54190`. The runner now passes that original ID, derived
from the verified embedded checkpoint, for all continuations. A new
`--resume-after-verified-missing-task-continuation` mode accepts only this
exact no-write rejection, checks all evidence hashes and backup checksums,
requires byte-identical before/after rows and the exact empty row delta, and
revalidates the previous completion/undo/redo crash checkpoint. It does not
replay any committed operation or bypass the row-baseline check.

Focused validation after the correction:

```text
python3 tests/Phase14StageELinuxValidationTests.py       PASS (10 tests)
python3 tests/Phase14StageEValidationPackageTests.py     PASS (13 tests)
python3 -m py_compile scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py  PASS
Read-only validation of results.json and linked checkpoints PASS
git diff --check                                         PASS
```

The read-only checkpoint validation confirmed that the no-write attempt links
to the verified completion/undo/redo attempt and original Stage E run. No
database connection or write was performed by the agent.

**Approval Requested — resume after the verified no-write stop:** Approve one
continuation on the existing isolated Linux fixture at `127.0.0.1:34152`, using
only the existing `taskcompass_phase14_migrate` and
`taskcompass_phase14_read` credentials. The runner will verify the exact
preserved no-write checkpoint and unchanged rows, then run only the remaining
reopen, undo/redo and repeatable Done for Now operations under original
operation ID `20261210T040222Z-54190`. Expected remaining additions are
Task=1, Allocation=3, WorkEntry=1, CommandRecord=7 and LocalChange=7; the
combined final delta and original-row preservation must match the existing
acceptance plan. Any identity, evidence or row mismatch stops before writes;
an unexpected post-write result is preserved and never replayed. No restore,
cleanup, account/grant change, migration, fixture replacement, development or
user database access, Windows test or Stage F/H implementation is included.
Credentials must be entered through secure local prompts. Stage E remains
incomplete until Linux and Windows validation pass.

### Stage E Linux native failure ledger and current status — 2026-12-10

This entry consolidates the Linux Stage E Step 7 failures recorded above and
sets the current continuation checkpoint. The earlier entries remain the
chronological evidence record; this ledger does not replace or normalize any
failed evidence, fixtures, backups, partial rows or checkpoint IDs.

| Attempt / evidence | Failure and cause | Database effect and recovery state |
| --- | --- | --- |
| `20261210T032029Z-51959` | Initial `--execute-native` preflight attempted the Phase 1.3 schema `taskcompass_phase13_test`; MariaDB returned `ERROR 1044 (42000)` for `taskcompass_phase14_migrate`. The shared adapter schema default had not been pinned to the Phase 1.4 schema. | Pre-write failure; no backup, operation checkpoint, lifecycle write, account/grant change or password change. Fixed by pinning the adapter schema and adding an offline regression. |
| `20261210T032403Z-52234` | Probe identity gate rejected approved Linux port 34152 because the probe accepted only Windows port 34142. | No writes; before/after row dumps were byte-identical. Fixed to accept only approved ports 34142 and 34152 while retaining datadir/version checks. |
| Owner retry of `--resume-after-prewrite-identity-rejection` | Continuation validator expected port/schema fields in `results.json`; established format stores them in the checksummed fixture marker. | Stopped before fixture readiness, credentials or SQL. Fixed the checkpoint parser and added an offline fixture-format regression. |
| `20261210T034708Z-53480` | Cancellation used a pre-undo/redo Allocation revision; undo/redo advanced the current revision, so the operation returned `STOP: Record changed or is unavailable. Refresh before retrying.` | Committed partial additions: Task=1, Allocation=2, CommandRecord=5, LocalChange=5, WorkEntry=0. No cleanup/replay. Fixed the probe to refresh the Allocation after redo. |
| `20261210T040222Z-54190` | Fresh probe then rejected schema 4 completion receipts with `STOP: Daily receipts require a schema-3 task.` The repository adapter incorrectly excluded schema 4. | Committed partial additions: Task=1, Allocation=3, CommandRecord=6, LocalChange=6, WorkEntry=0. Fixed the adapter to support schema 3 and 4 and prepared a continuation of only remaining operations. |
| `20261210T062438Z-2` | Restricted agent sandbox readiness hit `Cannot open netlink socket: Operation not permitted`; its MariaDB startup attempt timed out while the fixture datadir was held by the existing server. Server log recorded Aria/InnoDB lock conflicts. | Stopped before credential prompt, SQL, backup, checkpoint replacement or lifecycle writes. Evidence retained. |
| `20261210T064909Z-58128` and `20261210T065359Z-58291` | Native readiness found port 34152 listening under PID 51975 while the active PID marker was absent. Read-only inspection verified that PID's owner, exact MariaDB executable/configuration, working directory, datadir and loopback listener matched the isolated fixture; the old PID/socket markers were preserved as stale evidence. The adapter still required active markers. | No SQL or lifecycle writes. Fixed with a narrow readiness adoption check requiring the matching preserved PID/socket marker pair and revalidating process/listener identity without altering the preserved markers. |
| `20261210T070151Z-58711` | The continuation committed completion, undo and redo, then exited `-11` (SIGSEGV). The C++ code read a Task iterator after replacing the vector it referenced. | Additional row-snapshot delta: Task=1, Allocation=1, WorkEntry=1, CommandRecord=3, LocalChange=3. Combined from original baseline: Task=1, Allocation=3, WorkEntry=1, CommandRecord=9, LocalChange=9; original rows preserved. Fixed the invalidated-iterator use and prepared exact-state continuation that skips these committed operations. |
| `20261210T094351Z-62625` | Probe looked for the Task title with intermediate continuation ID `20261210T070151Z-58711`; the persisted title uses original operation ID `20261210T040222Z-54190`. It stopped with `STOP: Preserved partial lifecycle Task is missing or has an unexpected state.` | Pre-write failure: row delta empty, before/after dumps byte-identical and `preexistingRowsPreserved=true`. Fixed the runner to derive the original run ID from the verified checkpoint and added a new exact no-write resume validator. |

Focused checks after the last correction:

```text
python3 tests/Phase14StageELinuxValidationTests.py       PASS (10 tests)
python3 tests/Phase14StageEValidationPackageTests.py     PASS (13 tests)
python3 -m py_compile scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py  PASS
Read-only validation of results.json and linked checkpoints PASS
git diff --check                                         PASS
```

No database connection was made by the agent during the last correction or
checkpoint audit. No attempt was replayed or cleaned up. All evidence remains
under `build-phase14-native-resume.H0VIHFwa/step-e-evidence/`; the fixture at
port 34152 retains the partial lifecycle rows documented above. The latest
`results.json` checkpoint is FAIL for `20261210T094351Z-62625`, but its exact
no-write row equality and linked preceding crash checkpoint have been
validated read-only. The prepared continuation option is
`--resume-after-verified-missing-task-continuation`; it has not been executed.

**Current Stage E status:** Steps 1–6 remain implementation-in-progress with
focused Linux validation. Linux Step 7 is not accepted; Windows Steps 1–7 are
pending owner execution. The most recent continuation approval was consumed by
the no-write attempt above; the new no-write resume requires the approval
requested in the immediately preceding entry. Accepted Milestone 1.4 progress
remains **35%**. No Stage F or Stage H implementation has begun.

**Owner decision — 2026-12-10:** Approved. Native execution is pending the
owner running the continuation from the native Linux shell to enter the two
existing passwords through the secure local prompts. No password was
requested through chat or stored in execution evidence.

**Status correction — 2026-12-10:** The approval above applied to the
completion/undo/redo continuation using
`--continue-after-verified-completion-redo-crash`. That command was run and
stopped pre-write at `20261210T094351Z-62625`. It does not approve another
execution. The next command,
`--resume-after-verified-missing-task-continuation`, is awaiting separate owner
approval as stated in the current Stage E approval request above.

### Stage E comprehensive corrective review before further native execution — 2026-12-10

**Current status:** Native execution is paused at the owner's request. No
database connection, fixture readiness call, credential prompt, SQL, restore,
replay, cleanup, or account/grant/password operation was performed during this
review. The isolated Linux fixture, all partial lifecycle records, backups,
checkpoints and evidence remain preserved. Accepted Milestone 1.4 progress is
still **35%**. This section supersedes prior suggested execution instructions
until the owner approves a new native attempt.

#### Reconciliation of the ten recorded failed attempts

The ledger records ten unsuccessful attempts. The two stale-marker readiness
attempts are listed separately here because they occurred in separate
invocations; earlier chronology grouped them.

| Attempt | Failure | Corrective action / current limit |
| --- | --- | --- |
| `20261210T032029Z-51959` | Migrator was directed to Phase 1.3 schema `taskcompass_phase13_test`; MariaDB returned `ERROR 1044 (42000)`. | Linux runner pins `SCHEMA` before using the shared adapter. Offline test covers the selection. |
| `20261210T032403Z-52234` | Native probe rejected approved Linux port 34152. | Probe gate accepts only 34142 or 34152 and still validates server, datadir and enforcement settings. |
| Owner retry after the identity fix | Resume code expected fixture identity fields in the top-level result record, while the preserved format places them in the checksummed marker. | Reader now validates the existing marker/evidence format. Offline tests exercise it. |
| `20261210T034708Z-53480` | Cancellation used an Allocation revision from before undo/redo. MariaDB returned a stale-record rejection. | Probe rereads the repository after redo and uses the persisted current revision. |
| `20261210T040222Z-54190` | Daily receipts were rejected as schema-3-only even though this fixture was schema 4. | Repository writer accepts Task daily receipts for schema 3 and 4. This fix is present; its original partial rows remain. |
| `20261210T062438Z-2` | Restricted execution could not open a netlink socket; startup timed out and logs showed existing server file locks. | No automatic fallback or recovery was added. Native readiness must run in the owner's normal host context; this agent will not restart or inspect the live fixture here. |
| `20261210T064909Z-58128` | Existing verified server listener had no live PID marker pair, so readiness refused adoption. | Later readiness fix narrowly verifies the stale marker pair and the listener process identity without rewriting markers. |
| `20261210T065359Z-58291` | A second invocation encountered the same stale-marker state before that narrow readiness correction was available. | Same correction as above; both attempts and marker evidence remain preserved. |
| `20261210T070151Z-58711` | SIGSEGV after completion undo/redo from use of a Task iterator invalidated by replacing its backing snapshot. | Iterator use was replaced by a copied ID and a repository reread. A focused memory continuation test and Valgrind check now cover related lifecycle behavior. |
| `20261210T094351Z-62625` | Continuation rejected the existing lifecycle Task. Its evidence has byte-identical before/after row dumps and no row additions. The persisted title uses original operation ID `20261210T040222Z-54190`; the attempt ID is `20261210T070151Z-58711`. | Runner now derives and records the original operation ID separately from the continuation attempt ID. A source/binary freshness check prevents the focused Linux runner from starting with a probe older than its C++ source. The exact copied checkpoint chain passes offline validation. Native confirmation remains pending. |

#### Additional defect found by the review

The completed-state continuation queried `CommandRecord` rows filtered by the
Task ID, then expected schedule, reschedule and cancel rows in that result.
Schema 4 records those operations against `allocationId` with `taskId IS NULL`,
so the expected history was impossible even for a correct database state. The
preserved `20261210T070151Z-58711/schema4-rows-after.sql` confirms the
Task-target history for the original Task is exactly `create`, `complete`,
`undo`, and `redo`; allocation-target rows are separate. The probe now asserts
only this Task-target history and documents why allocation rows are excluded.

The previous combined “Task missing or unexpected state” diagnostic hid
whether identity lookup or persisted state was wrong. The probe now reports
Task-not-found, unexpected Task type/status, Task-disappeared, and non-completed
reopen state separately. Each lifecycle operation writes and flushes a
controlled `begin`/`complete` event to `lifecycle-progress.log`; the Linux and
Windows runners print those events while the process is running and preserve
them as evidence. Windows MSYS2 environment conversion excludes the progress
path. An `operation-plan.json` now records both attempt and operation identity,
continuation type and expected row delta, without secrets.

The exact continuation plan is centralized in `lifecycle_plan`. For the
preserved completion/redo checkpoint, it selects original operation ID
`20261210T040222Z-54190`, keeps the new attempt ID separate, expects only the
remaining delta Task=1, Allocation=3, WorkEntry=1, CommandRecord=7 and
LocalChange=7, and requires the combined original-baseline delta to equal
Task=2, Allocation=6, WorkEntry=2, CommandRecord=16 and LocalChange=16. Existing
checkpoint hashes, original-row preservation, current-attempt row delta and
probe exit status remain required for PASS. No possible-write failure is
automatically replayed.

#### Lifecycle, schema and credential review

The C++ probe was reviewed through the full fresh and continuation sequences.
Allocation iterators are consumed before repository snapshots are replaced;
IDs and revisions needed after undo/redo are copied or reread from the current
snapshot. The completed continuation checks the Task-target command history
before reopening. Completion, reopening, repeatable Done for Now and each
undo/redo are now individually visible in the progress stream.

The schema 4 repository writes receipt targets to the matching `taskId` or
`allocationId` column, encodes payload version 4, persists WorkEntry rows after
their CommandRecord and validates allocation state within the transaction.
Migration 4 permits `complete`, `reopen`, `undo`, `redo`, and
`done-for-now` under the schema 4 command-kind constraints; linked work entries
use the allocation/task composite foreign key. `CommandService` supports
schema 4 completion, reopen and Done for Now. Focused memory tests now run the
remaining continuation order in one sequence and assert the final task,
allocation and active linked-work state. This is offline application evidence;
it does not replace native MariaDB validation of these exact remaining writes.

Linux protected credential storage remains optional and owner-controlled via
`--remember-credentials` and Secret Service. The credential helper now saves a
prompted password only after the supplied identity callback succeeds; ordinary
`get(..., remember=True)` refuses to persist a credential before
authentication. Existing protected credentials are reused. Failed
authentication does not cache or change credentials. Windows continues to
reuse the existing owner-bound DPAPI vault loaded by the Stage C adapter; no
password is generated, reset, changed or added. The current host has the
`secret-tool` client installed, but this review deliberately did not query or
alter the owner's keyring; whether Secret Service is available and unlocked at
the next invocation remains unknown.

The Windows package was reviewed against each Linux-discovered C++/runner
defect. The shared probe fixes (schema 4 daily receipts, current revision,
iterator lifetime, original operation identity, Task/allocation command target
distinction and detailed diagnostics) apply to both platforms. Windows Step 1
builds that probe before Step 7; native Windows remains unverified. The Windows
runner keeps fresh attempt/operation identities, exact row comparisons,
protected credential preflight and no automatic retry. A duplicate rewrite of
the read-only inspection report was removed. The operation-plan and flushed
progress-file path are included in Windows evidence.

#### Source changes in this corrective review

- `tests/Phase14LifecycleNativeProbe.cpp`: corrected schema 4 Task-target
  history assertion, distinct persisted-state diagnostics and per-operation
  flushed progress events.
- `scripts/phase14/linux-stage-e-native-fixture.py`: centralized continuation
  identity/delta planning, records `operation-plan.json`, streams progress,
  and refuses a probe binary older than its source.
- `scripts/phase14/StageEValidation.py` and
  `scripts/phase14/stage-e/windows-execution.sh`: streams and preserves the
  same progress protocol, records the Windows operation plan, excludes its
  native path from MSYS2 conversion, and removes duplicate report writing.
- `scripts/phase14/CredentialStore.py`: caches only after successful identity
  verification.
- Focused Linux and Windows offline tests, credential-store tests, and
  `tests/CommandServiceTests.cpp`: actual checkpoint-copy validation, identity
  and delta planning, progress/history checks, failed-authentication caching
  guard, and the complete remaining in-memory lifecycle sequence.

#### Focused review validation

Executed without database access:

```text
cmake --build build --target CommandServiceTests DailyWorkTests WorkspaceCodecTests TaskCompassPhase14LifecycleProbe --parallel 2  PASS
build/CommandServiceTests                                                               PASS
build/DailyWorkTests                                                                   PASS
ctest --test-dir build -R '^WorkspaceCodecTests$' --output-on-failure                  PASS (1/1)
python3 tests/Phase14StageELinuxValidationTests.py                                      PASS (12 tests)
python3 tests/Phase14StageEValidationPackageTests.py                                   PASS (15 tests)
python3 tests/Phase14CredentialStoreTests.py                                            PASS (12 tests)
python3 -m py_compile scripts/phase14/CredentialStore.py scripts/phase14/StageEValidation.py scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14CredentialStoreTests.py tests/Phase14StageELinuxValidationTests.py tests/Phase14StageEValidationPackageTests.py  PASS
git diff --check                                                                        PASS
valgrind --quiet --error-exitcode=99 --track-origins=yes --leak-check=no build/CommandServiceTests  PASS
```

The Linux validation test copies the actual preserved evidence tree into a
temporary directory, verifies the current no-write checkpoint and the nested
SIGSEGV/daily-receipt/original-probe evidence and checksums, then validates the
original operation ID and exact continuation delta. It does not open a
database connection and does not modify the preserved evidence.

ASan and UBSan builds were attempted under `/tmp`; the installed compiler cannot
link their runtimes (`/usr/lib64/libasan.so.6.0.0` and
`/usr/lib64/libubsan.so.1.0.0` are missing). No package installation was
attempted. Valgrind is available and the focused CommandService test completed
with no memory errors. Running the native probe under Valgrind is not possible
without database access and was not attempted.

#### Remaining uncertainty and next approval checkpoint

The old `094351` evidence does not capture the exact runtime environment passed
to the probe or a binary hash, so the earlier lookup rejection cannot be
conclusively attributed after the fact. The preserved SQL dump does show the
expected Task title and completed status. The updated operation plan, original
ID derivation test, binary freshness guard and specific diagnostics address
these gaps prospectively. Only an approved native continuation can establish
that the live repository decodes the saved state and accepts reopen,
undo/redo, repeatable Done for Now and its undo/redo under the actual server.
Native Windows behavior, an unlocked Linux Secret Service session, and
MariaDB-enforced receipt constraints for these remaining operations are also
not established by offline checks.

**Proposed single next command (not executed):**

```sh
cmake --build build --target TaskCompassPhase14LifecycleProbe --parallel 2 && python3 scripts/phase14/linux-stage-e-native-fixture.py --resume-after-verified-missing-task-continuation --remember-credentials
```

The first command component refreshes only the focused native probe. The runner
then verifies the preserved nested checkpoint, authenticates the existing
migrator and reader on isolated port 34152, and saves owner-entered credentials
only after successful fixture identity checks if Linux Secret Service is
available. It performs only the remaining continuation, makes no restore or
cleanup, then inspects and compares rows. An unexpected result is preserved
and is never replayed. No Stage E native execution is authorized by this
review.

**Approval Requested:** Approve or decline this one Linux native continuation
on port 34152 using the exact command above. Until explicit approval, the
command remains unexecuted. Windows Steps 1–7 remain pending owner execution;
Stage E remains unaccepted and accepted Milestone 1.4 progress remains 35%.

### Stage E latest owner-run attempt and corrective review — 2026-12-10

**Status:** The owner ran the previously proposed command before approval was
given. This entry records that result; the run does not authorize another
native execution. The existing Linux fixture and every prior/failed evidence
directory remain preserved. No database recovery, replay, cleanup, restore,
credential change, account/grant change, or additional native operation was
performed during the follow-up review. Accepted Milestone 1.4 progress remains
**35%**.

Owner command:

```sh
cmake --build build --target TaskCompassPhase14LifecycleProbe --parallel 2 && python3 scripts/phase14/linux-stage-e-native-fixture.py --resume-after-verified-missing-task-continuation --remember-credentials
```

The build reported `ninja: no work to do`. The runner resumed original
operation `20261210T040222Z-54190` from the nested continuation checkpoint.
Reopen and its undo/redo completed, then repeatable Task creation completed.
The process stopped at `repeatable Done for Now: begin` with:

```text
STOP: Invalid allocation timestamps or revision.
```

The runner's read-only post-operation inspection recorded exit 1, attempt
`20261210T165505Z-6831`, and evidence at
`build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T165505Z-6831/`.
No Done for Now WorkEntry, successor Allocation, or Done for Now/undo/redo
CommandRecord or LocalChange was present. The DNF operation failed before its
repository transaction committed. The already completed reopen and repeatable
Task creation remain in the fixture and must not be replayed.

The recorded raw diff says `preexistingRowsPreserved: false` and
Task=2/Allocation=2/CommandRecord=4/LocalChange=4. Inspection of the immutable
before/after SQL snapshots explains the comparison: the expected reopen
changed the same consumable Task row from completed/revision 4 to
active/revision 7, and the repeatable Task is a new row. There was no deletion
or loss of any original-baseline row. The runner had counted the updated row
as both a removed old row and a newly inserted Task. The combined diff from the
original probe baseline remains preserved and records Task=2,
Allocation=5, CommandRecord=13, LocalChange=13, WorkEntry=1. The intended final
combined totals remain Task=2, Allocation=6, WorkEntry=2, CommandRecord=16 and
LocalChange=16.

#### Corrected defects

1. `CommandService::receipt` now includes an Allocation's `resolvedAt` when
   choosing `updatedAt`. Done for Now supplies `resolvedAt` from the requested
   work-day issuance time; that timestamp can be ahead of the repository's
   synthetic/current clock. Previously the receipt builder could then lower
   `updatedAt` below `resolvedAt`, which violates `validateAllocation` and
   produced the observed error. The focused memory test now deliberately sets
   `WorkDay.issuedAt` well ahead of that clock and exercises Done for Now,
   undo and redo.
2. The Linux continuation runner now has a distinct
   `--continue-after-verified-done-for-now-timestamp-failure` mode. It accepts
   only the exact latest attempt ID, failure diagnostic, fixture marker,
   evidence hashes, backup hashes, progress boundary, row counts and nested
   checkpoint chain. It derives the original operation ID from that verified
   chain. Its native probe branch verifies the already persisted repeatable
   Task and its single Unallocated allocation, then executes only Done for
   Now and its undo/redo. It does not repeat reopen or create another Task.
3. Semantic row comparison distinguishes expected updates from inserts. It
   permits the exact existing lifecycle Task replacement on the prior
   checkpoint and, for the new Done for Now continuation, exactly one
   same-primary-key Allocation source update. Those updates are reported
   separately from inserted rows. All other removed rows are rejected; the
   inserted-row counts and combined original-baseline totals must still match
   exactly.
4. The native C++ continuation validates the existing repeatable Task by its
   original operation title and type/status and checks its allocation state
   before the next write. The final assertions require one successor
   Allocation, one linked WorkEntry, three CommandRecords and three
   LocalChanges, with no new Task.

#### Focused offline validation after the owner run

The latest actual evidence tree was copied into a temporary directory and
validated offline through its checksums and embedded prior-checkpoint chain.
The offline row-diff test exercises the actual Task replacement and verifies
that its semantic delta is one new repeatable Task plus two Allocations, four
CommandRecords and four LocalChanges, with one existing Task update. A focused
fixture separately exercises the source Allocation update and one inserted
successor. No database client or live fixture was used by these checks.

```text
python3 -m py_compile scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py  PASS
python3 tests/Phase14StageELinuxValidationTests.py  PASS (15 tests)
cmake --build build --target CommandServiceTests TaskCompassPhase14LifecycleProbe --parallel 2  PASS
build/CommandServiceTests  PASS (future-issuedAt Done for Now and undo/redo included)
valgrind --quiet --error-exitcode=99 --track-origins=yes --leak-check=no build/CommandServiceTests  PASS
git diff --check  PASS
```

These checks establish the application timestamp rule, in-memory lifecycle
behavior, continuation checkpoint validation, and semantic comparison logic.
They do not establish MariaDB acceptance of the remaining Done for Now
transaction, final native row totals, or any Windows result. No broad Stage C
or unrelated tests were repeated.

#### Remaining uncertainty and proposed single next command

The latest read-only evidence identifies the failed transaction boundary and
the current partial rows. The focused in-memory test verifies Done for Now,
undo and redo after the timestamp fix. Only a native run can establish that
MariaDB accepts those writes and that the final exact row comparison passes.
The Windows Stage E package has not been run by the owner and remains pending;
the shared C++ correction applies there, but native Windows has not verified
it. Linux Secret Service persistence remains unverified on the next session;
the owner already entered reusable credentials locally with the protected
store opt-in, and no password was observed or recorded here.

**Proposed single next command (not executed):**

```sh
cmake --build build --target TaskCompassPhase14LifecycleProbe --parallel 2 && python3 scripts/phase14/linux-stage-e-native-fixture.py --continue-after-verified-done-for-now-timestamp-failure --remember-credentials
```

The runner must first validate the exact preserved attempt
`20261210T165505Z-6831`, all nested checkpoint/evidence hashes, the original
operation ID, and expected pre-write Task/allocation state. It then uses only
the existing isolated port 34152 and existing owner-chosen migrator/reader
credentials. It will perform only Done for Now and its undo/redo on the
already-created repeatable Task, preserve all evidence and records, and stop
without replay or cleanup if any precondition or result differs. Expected
semantic insertions are Allocation=1, WorkEntry=1, CommandRecord=3 and
LocalChange=3, plus one updated existing Allocation; no Task insertion is
expected. The final combined original-baseline delta must equal the approved
totals stated above. No migration, account/grant/password change, fixture
replacement, restore, development/user database access, Windows execution,
manual GUI check, or Stage F/H implementation is included.

**Approval Requested:** Approve or decline this one Linux native continuation
on port 34152 using the exact command above. The owner-run attempt is recorded
as a possible-write failure even though the evidence shows no DNF commit; the
new mode still verifies that state and never replays any prior lifecycle
operation. Until explicit approval, native execution remains paused. Windows
Steps 1–7 remain pending owner results; Stage E remains unaccepted.

### Stage E host-readiness stop and schema-4 daily receipt correction — 2026-12-10

The owner approved the exact continuation command above. The first execution
was attempted in the restricted shell and stopped during automatic fixture
readiness after 30 seconds. It printed `Cannot open netlink socket: Operation
not permitted`; MariaDB startup logs reported the fixture datadir's Aria and
InnoDB files were locked by another process. No credentials were requested and
no lifecycle SQL was run. Its preserved startup failure evidence is
`build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T171807Z-2/`.
The log inspection did not modify the fixture. The same checkpoint-guarded
command was then run with host-level listener/process visibility. Readiness
verified the existing fixture and the runner authenticated both existing
accounts. This second execution stopped before commit with:

```text
STOP: Daily receipts require a schema-3 or schema-4 task.
Observed row additions: {}
```

Attempt `20261210T173953Z-8781` is preserved at
`build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T173953Z-8781/`.
Its before/after SQL row dumps are byte-identical. No allocation update,
successor, WorkEntry, CommandRecord or LocalChange from Done for Now committed.
The previously completed reopen and repeatable Task creation remain the only
new lifecycle data. The runner had also labeled `preexistingRowsPreserved`
false for this unchanged snapshot because it expected an Allocation update
even when the command failed before writing; this comparison was corrected to
accept identical before/after rows as preserved while still rejecting any
other deletion or mismatched update.

**Cause and correction:** schema 4 Done for Now uses an Allocation as its
receipt root and includes a daily WorkEntry linked to the existing Task. The
MariaDB writer's generic daily-receipt check required the root entity itself
to be a Task, and then unconditionally extracted a Task from the receipt root.
That rejected the valid schema 4 receipt despite the command service having
prepared its daily WorkEntry against the correct Task. The writer now permits
an Allocation-root daily receipt only for schema 4, requires at least one
daily WorkEntry, resolves the Task from that WorkEntry's Task ID in the
transaction snapshot, and applies the validated daily change to that Task.
Schema 3 remains Task-root only. The writer continues to validate the full
next snapshot and persists all receipt patches, work, audit and outbox inside
the existing transaction.

The continuation validator now accepts this exact latest no-write failure
only after checking its evidence hashes, precise diagnostic, marker, unchanged
row snapshots, nested link to timestamp-failure attempt
`20261210T165505Z-6831`, and original operation
`20261210T040222Z-54190`. It then resumes only Done for Now and undo/redo on
the already-created repeatable Task. The timestamp fix remains in place. No
reopen, Task creation, earlier command replay, restore, cleanup or database
repair is part of this continuation.

Focused offline validation after this correction:

```text
python3 -m py_compile scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py  PASS
python3 tests/Phase14StageELinuxValidationTests.py  PASS (15 tests; copies and checks the latest no-write and nested checkpoint evidence)
cmake --build build --target CommandServiceTests TaskCompassPhase14LifecycleProbe --parallel 2  PASS
build/CommandServiceTests  PASS (schema-4 lifecycle, future work-day timestamp, Done for Now and undo/redo)
valgrind --quiet --error-exitcode=99 --track-origins=yes --leak-check=no build/CommandServiceTests  PASS
git diff --check  PASS
```

The schema-4 Allocation-root daily-receipt path is now source-corrected and
compiled, but only the approved native continuation can establish that MariaDB
accepts it. Windows validation remains pending. The earlier sandbox readiness
failure demonstrates that native execution needing listener/process checks
must run in the owner's normal host context; offline tests must never weaken
the production identity checks to accommodate a restricted sandbox.

**Proposed single next command (not executed):**

```sh
cmake --build build --target TaskCompassPhase14LifecycleProbe --parallel 2 && python3 scripts/phase14/linux-stage-e-native-fixture.py --continue-after-verified-done-for-now-timestamp-failure --remember-credentials
```

The runner validates attempt `20261210T173953Z-8781` and its unchanged rows,
confirms the nested timestamp and original checkpoints, then performs only the
remaining Done for Now plus undo/redo on the existing isolated fixture at port
34152. Expected inserted rows are Allocation=1, WorkEntry=1, CommandRecord=3
and LocalChange=3, plus one same-primary-key updated Allocation and no Task
insertion. Combined totals must match the approved Stage E counts. Any
identity, evidence or row mismatch stops the run; an unexpected write result
is preserved without replay or cleanup. No fixture replacement/restoration,
migration, account/grant/password change, development/user database access,
Windows execution, manual GUI testing or Stage F/H implementation is included.

**Approval Requested:** Approve or decline this one Linux native continuation
on port 34152 with the exact command above. The previous authorized run
stopped before writes and its failure evidence is retained; the newly found
MariaDB writer guard is corrected and focused offline checks pass. Further
native execution remains paused until approval. Stage E remains unaccepted and
accepted Milestone 1.4 progress remains **35%**.

### Stage E committed Done for Now and undo uniqueness conflict — 2026-12-10

The owner approved the preceding continuation. The automatic readiness checks
and both existing credential checks passed. The existing repeatable Task's
Done for Now operation completed and committed. Its following Undo failed and
the MariaDB transaction rolled back:

```text
Lifecycle: repeatable Done for Now: begin
Lifecycle: repeatable Done for Now: complete
Lifecycle: Done for Now undo: begin
STOP: Workspace write/revision conflict; transaction rolled back. Reload.
```

The preserved attempt is
`build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T175307Z-9432/`.
The read-only row comparison confirms one newly inserted Allocation,
CommandRecord, LocalChange and WorkEntry, and one update to an existing
Allocation; no Task was added. The Done for Now receipt committed. Undo did not
commit, and redo was never attempted. Do not replay the committed Done for Now
or clean up any of these rows.

**Cause and correction:** Undo reactivates the original ongoing Allocation
while tombstoning its active Unallocated successor. The SQL writer previously
updated the receipt root before its patches, temporarily violating MariaDB's
unique ongoing-allocation constraint even though the final workspace snapshot
is valid. The transaction writer now inserts the audit receipt, writes any
existing ongoing Allocation patch that releases the conflicting key, then
writes the root and remaining patches. Forward operations retain root-first
entity ordering when they do not need to release an existing key. The enclosing
transaction still makes all entity, audit and outbox changes atomic. Writer
diagnostics now include entity kind, ID, expected revision, affected-row count
or MariaDB's redacted driver error. This source correction has not been run
against the native fixture.

The prior undo depended on process-local command history. That history is gone
when the failed probe process exits, so resuming it in another process cannot
redo the same undo safely. A narrowly guarded continuation has been added for a
new Done for Now operation on the existing Unallocated successor of the same
repeatable Task. It verifies the exact committed/rolled-back checkpoint,
original operation identity, evidence hashes, prior nested checkpoints,
current rows and expected allocation/closure state before writing. Within that
single process it performs only the new receipt and its Undo/Redo. It creates
no Task, and does not replay the already committed Done for Now. Expected delta
from attempt `20261210T175307Z-9432`: Task=0, Allocation=1, WorkEntry=3,
CommandRecord=3, LocalChange=3; one existing Allocation is updated. Combined
additions from the original probe baseline must be Task=2, Allocation=7,
WorkEntry=5, CommandRecord=17 and LocalChange=17. Any unexpected state stops
without replay, restore or cleanup.

Focused offline validation after the correction:

```text
python3 -m py_compile scripts/phase14/linux-stage-e-native-fixture.py tests/Phase14StageELinuxValidationTests.py  PASS
python3 tests/Phase14StageELinuxValidationTests.py  PASS (15 tests, including copied latest checkpoint chain)
cmake --build build --target CommandServiceTests TaskCompassPhase14LifecycleProbe --parallel 2  PASS (no work to do; both targets current)
build/CommandServiceTests  PASS
valgrind --quiet --error-exitcode=99 --track-origins=yes --leak-check=no build/CommandServiceTests  PASS
git diff --check  PASS
```

These checks cover offline checkpoint parsing, expected row deltas, lifecycle
service behavior and C++ memory/lifetime errors in the focused test binary.
They do not prove MariaDB's unique-key write ordering, schema checks, or the
new continuation's final native row counts. Windows Steps 1–7 remain pending
owner execution. No account, grant, credential or fixture change was made.

**Proposed single next command (not executed):**

```sh
cmake --build build --target TaskCompassPhase14LifecycleProbe --parallel 2 && python3 scripts/phase14/linux-stage-e-native-fixture.py --continue-after-verified-done-for-now-undo-conflict --remember-credentials
```

This command is a new additive Done for Now operation plus its Undo/Redo on
the existing Linux fixture at port 34152. It is not an automatic retry of the
committed receipt. It uses the existing owner-selected credentials and the
protected local credential store when available; it never generates or resets
passwords. The runner takes a fresh row-only backup and preserves all prior
evidence. If it fails or its outcome is uncertain, stop and retain its
checkpoint; do not replay, restore, clean up, or run Windows validation.

**Approval Requested:** Approve or decline this exact one-time Linux native
continuation command on the existing isolated port 34152 fixture. The previous
native approval was consumed by attempt `20261210T175307Z-9432`; this proposed
new receipt requires separate approval. Stage E remains unaccepted and accepted
Milestone 1.4 progress remains **35%**.

### Stage E Linux uniqueness-order continuation passed — 2026-12-10

The owner approved and ran the proposed one-time continuation. Exact command:

```sh
cmake --build build --target TaskCompassPhase14LifecycleProbe --parallel 2 && python3 scripts/phase14/linux-stage-e-native-fixture.py --continue-after-verified-done-for-now-undo-conflict --remember-credentials
```

The probe verified the existing isolated fixture on port 34152, reused the
existing owner-selected credentials, and continued the preserved operation
`20261210T040222Z-54190` without replaying its earlier commands. All lifecycle
operations completed:

```text
Lifecycle: repeatable Done for Now continuation: begin
Lifecycle: repeatable Done for Now continuation: complete
Lifecycle: Done for Now continuation undo: begin
Lifecycle: Done for Now continuation undo: complete
Lifecycle: Done for Now continuation redo: begin
Lifecycle: Done for Now continuation redo: complete
PASS: Stage E native Linux lifecycle, rollback, exact row additions and prior-row preservation.
```

Saved evidence: `build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T201519Z-13364/`.
The row comparison reports PASS, preserves all original rows, and matches the
exact continuation delta: Task=0, Allocation=1, WorkEntry=3,
CommandRecord=3 and LocalChange=3, with one existing Allocation updated. The
cumulative additions from the original probe baseline match exactly:
Task=2, Allocation=7, WorkEntry=5, CommandRecord=17 and LocalChange=17.
The checkpoint is PASS and records the same original operation identity.

This native result verifies the MariaDB transaction ordering that releases
the existing ongoing-allocation key before reactivating its successor. The
rollback and redo checks completed within the probe, and the final persisted
rows passed the independent comparison. Earlier failures, partial records,
backups, checkpoints and evidence remain preserved. No credential, account,
grant, fixture, migration, restore or cleanup operation was performed.

Stage E Linux native lifecycle validation is now verified. Windows Stage E
Steps 1–7 remain pending owner execution; Stage H remains the scheduled manual
GUI checkpoint. Stage E acceptance and any accepted-progress change remain
pending the required Windows results and formal acceptance. Accepted Milestone
1.4 progress remains **35%**.

### Stage E Windows retry option-forwarding stop and correction — 2026-12-11

The owner ran the approved Windows Step 7 retry command after a read-only
inspection had verified that attempt `20261211T020910Z-200` made no writes.
The command stopped before fixture access with:

```text
Stage E, Step 7 stopped: Step 7 has a prior RUNNING or possibly written attempt. Inspect its evidence with --inspect-native; do not replay the lifecycle probe.
```

This attempt did not connect to the database or execute SQL. The retry evidence
gate had been implemented, but `windows-execution.sh` replaced any supplied
native option with `--execute-native`; therefore the Python runner never
received `--retry-after-verified-no-write-inspection`. The earlier Step 6
invocation also only reported its existing PASS checkpoint and skipped the
updated offline checks.

The launcher now forwards the selected native option unchanged. Offline Step 6
accepts `--refresh-checkpoint`, reruns its checks despite the existing PASS, and
preserves the earlier checkpoint in `priorAttempts`. Step 7 still rebuilds the
native probe before fixture/database access. Its retry gate remains restricted
to the exact inspected no-write failure and checks the original backup,
inspection evidence, row equality, and checkpoint identity before permitting
the one approved retry. All prior Step 7 evidence and fixtures remain intact.

Focused checks after this correction:

```text
python3 -m py_compile scripts/phase14/StageEValidation.py tests/Phase14StageEValidationPackageTests.py  PASS
python3 tests/Phase14StageEValidationPackageTests.py  PASS (21 tests)
cmake --build build --target CommandServiceTests TaskCompassPhase14LifecycleProbe --parallel 2  PASS
build/CommandServiceTests  PASS
bash -n scripts/phase14/stage-e/windows-execution.sh scripts/phase14/stage-e/06-windows-validation-infrastructure.sh scripts/phase14/stage-e/07-windows-native-fixture.sh  PASS
git diff --check  PASS
```

No native Linux or Windows database operation was executed by the agent for
this correction. The next operator command is offline only and must complete
with a newly recorded Step 6 PASS:

```sh
./scripts/phase14/stage-e/06-windows-validation-infrastructure.sh --refresh-checkpoint
```

After that PASS, the already approved one-time Windows retry command is:

```sh
./scripts/phase14/stage-e/07-windows-native-fixture.sh --retry-after-verified-no-write-inspection
```

This authorization covers only the exact isolated Windows fixture and retry
gated by the fresh Step 6 PASS. The retry must stop and preserve evidence on
any identity, backup, row, checkpoint, build or operation mismatch. It must not
replay a prior possibly committed operation or restore, clean up, migrate, or
change accounts, grants or credentials. Stage E remains unaccepted and
accepted Milestone 1.4 progress remains **35%**.

### Stage E Windows retry evidence line-ending stop and correction — 2026-12-11

The owner refreshed the offline Step 6 checkpoint successfully:
`evidence/06-20261211T061316Z-6640/`. All four checks passed; the earlier Step
6 checkpoint remains preserved. The owner then ran the previously approved
guarded Step 7 retry. It stopped before fixture readiness, credentials or SQL:

```text
Stage E, Step 7 stopped: Failed probe boundary or its backup evidence differs; preserve it and stop.
```

The retry gate required the preserved C++ progress marker bytes to end in LF.
That marker is written by `std::ofstream` in text mode, which produces CRLF on
native Windows. The saved owner evidence shows only
`injected transaction rollback: begin`; the pre-write stage is the expected
boundary, but its platform-native line ending did not satisfy the byte check.
No database access or operation occurred in this retry attempt. The failed
attempt, read-only inspection, fixture, backups and prior checkpoints are
unchanged.

The gate now accepts exactly the expected marker with LF or CRLF and does not
rewrite or normalize the evidence. Backup checksums, the exact expected
pre-write boundary, absence of post-write outputs, the read-only inspection
checksums and semantic row equality remain independently required. Stop
messages now identify missing evidence, backup checksum mismatches, unexpected
progress content and post-write artifacts separately.

Focused offline verification after this correction:

```text
python3 -m py_compile scripts/phase14/StageEValidation.py tests/Phase14StageEValidationPackageTests.py  PASS
python3 tests/Phase14StageEValidationPackageTests.py  PASS (21 tests; includes LF and CRLF boundary fixtures and altered-row rejection)
git diff --check  PASS
```

No native database operation was executed by the agent. The exact Step 7
command remains the approved retry on the existing isolated Windows port 34142
fixture. It rebuilds the current probe and must pass the evidence gate before
any database access:

```sh
./scripts/phase14/stage-e/07-windows-native-fixture.sh --retry-after-verified-no-write-inspection
```

If the evidence gate reports another mismatch, stop and preserve its exact
diagnostic and artifacts; do not edit or normalize the existing checkpoint.
Any unexpected outcome after SQL starts must be inspected read-only and must
not be replayed or cleaned up. Stage E remains unaccepted; accepted Milestone
1.4 progress remains **35%**.

### Stage E Windows inspection checksum-format stop and correction — 2026-12-11

The owner reran the guarded Step 7 command after the line-ending correction.
It stopped at the read-only evidence gate, before fixture access or SQL:

```text
Stage E, Step 7 stopped: Read-only inspection checksums differ; preserve evidence and stop.
```

The inspection writer had emitted two valid SHA-256 records followed by an
extra blank line. The verifier converted all lines to a set, so the blank line
was treated as an unexpected checksum record. The verifier now checks the
ordered two-record manifest and accepts either that format or the historical
format with exactly one trailing blank line. New inspection manifests omit
the extra blank line. Existing evidence was not changed. The backup checksums,
inspection content, exact no-write comparison, and all other safeguards remain
in force. No database access or operation occurred in this retry attempt.

Focused offline verification:

```text
python3 -m py_compile scripts/phase14/StageEValidation.py tests/Phase14StageEValidationPackageTests.py  PASS
python3 tests/Phase14StageEValidationPackageTests.py  PASS (21 tests; checks both historical and current checksum manifest formats)
git diff --check  PASS
```

The already authorized single Windows additive lifecycle probe has still not
reached fixture/database access. After updating the Windows checkout with this
verifier correction, the exact command is:

```sh
./scripts/phase14/stage-e/07-windows-native-fixture.sh --retry-after-verified-no-write-inspection
```

The current evidence gate must pass before fixture readiness or credentials
are accessed. On any further mismatch, stop and retain the diagnostic. If the
probe begins, it remains a single additive operation: preserve all existing
rows/fixtures and every outcome; do not automatically replay or clean up.
Stage E remains unaccepted and accepted Milestone 1.4 progress remains **35%**.

### Stage E Windows native probe possible-write count failure — 2026-12-11

The owner ran the guarded Windows Step 7 command after the evidence gate
corrections. The current probe built successfully, fixture readiness checks
passed, and every lifecycle operation through repeatable Done for Now redo
reported `complete`. The probe then stopped at its final aggregate assertion:

```text
STOP: Stage E lifecycle probe created an unexpected WorkEntry/audit/outbox count.
Stage E, Step 7 stopped: Stage E probe exit, preexisting-row preservation or exact added-row counts differ; preserve fixture and evidence; do not replay or clean up.
```

This is a possible-write failure. Do not rerun the probe, restore, clean up or
change fixture state. The runner is designed to persist the probe output and
progress, take a read-only post-run row snapshot, and record the exact delta in
`row-comparison.json`; the owner's console excerpt did not include that JSON or
the resulting attempt ID. Until those saved artifacts are inspected, it is
unknown whether the aggregate expectation is wrong (for example, append-only
undo/redo work history) or actual rows violate the lifecycle invariants.

The owner should inspect only the saved files and state checkpoint, without
connecting to the database. Read these fields from the current Stage E
`results.json`: `status`, `runId`, `probeExit`, `possibleWriteStarted`,
`reason`, and `evidenceDirectory`. Then provide the contents of that evidence
directory's `row-comparison.json`, `lifecycle-progress.log`, `probe.stdout`,
and `probe.stderr`, with any sensitive values omitted. This is needed before
any source correction or continuation can be designed. All database and
evidence artifacts must remain preserved. Stage E remains unaccepted and
accepted Milestone 1.4 progress remains **35%**.

### Stage E Windows WorkEntry expectation reconciliation — 2026-12-11

The owner provided the requested read-only checkpoint and evidence output for
attempt `20261211T172005Z-6652` at
`evidence/07-20261211T172005Z-6652/`. The row comparison establishes:

```text
preexistingRowsPreserved: true
Task=2 Allocation=6 CommandRecord=16 LocalChange=16 WorkEntry=4
```

Every lifecycle operation, including Done for Now undo and redo, reported
`complete`. Probe stderr contains only the final aggregate count assertion.
Thus the fourth WorkEntry is not an unexpected application write: completion
adds one completion receipt; repeatable Done for Now adds one closure receipt;
undo and redo each add a correction receipt (`Voided` and `Restored`) that
references that closure. This matches `DailyWork.cpp::changeVoid` and the
focused `CommandServiceTests` assertion that Done for Now plus undo/redo leaves
three work rows. The Stage E fresh-probe oracle incorrectly expected only two.
Windows also lowercases table identifiers in row-only dumps, while the Python
comparison expected title-case names; the observed counts are otherwise exact.

Corrections made:

- The native probe now expects four WorkEntry rows and verifies one active,
  allocation-linked completion, one active allocation-linked closure, and its
  two linked correction rows.
- The saved-row comparator canonicalizes known table names so Windows dump
  casing does not create a false mismatch.
- Added an offline-only reconciliation mode restricted to this exact failed
  attempt. It checks the pre-probe backup hashes, raw before/after row dumps,
  exact deltas, byte-preservation of prior rows, all lifecycle progress lines,
  the count-only probe diagnostic, and Task/Allocation/WorkEntry linkage and
  states. It creates a separate reconciliation artifact and superseding PASS
  checkpoint while retaining the original FAIL attempt under `priorAttempts`.
  It makes no database connection and does not modify original evidence or
  fixture rows. It is not a replay or cleanup path.

Focused validation after these changes:

```text
python3 -m py_compile scripts/phase14/StageEValidation.py tests/Phase14StageEValidationPackageTests.py  PASS
python3 tests/Phase14StageEValidationPackageTests.py  PASS (25 tests; synthetic copy of the Windows failed-attempt evidence reconciles offline)
cmake --build build --target CommandServiceTests TaskCompassPhase14LifecycleProbe --parallel 2  PASS
build/CommandServiceTests  PASS
bash -n scripts/phase14/stage-e/07-windows-native-fixture.sh  PASS
git diff --check  PASS
```

No native database access or operation was performed by the agent. The owner
does not need to repeat the lifecycle probe. Because the Step 6 package tests
changed, run the following offline refresh first; it preserves all existing
Step 6 checkpoints:

```sh
./scripts/phase14/stage-e/06-windows-validation-infrastructure.sh --refresh-checkpoint
```

After that records PASS, the following command performs saved-file
reconciliation only. It does not call fixture readiness, prompt for a
credential, connect to MariaDB, or execute SQL:

```sh
./scripts/phase14/stage-e/07-windows-native-fixture.sh --reconcile-observed-workentry-correction-count
```

If either command reports a mismatch, preserve its output and artifacts and
stop. The raw Windows attempt remains recorded as FAIL; the new checkpoint
will explicitly identify its PASS as an offline reconciliation of that
attempt. Stage E remains pending formal acceptance; accepted Milestone 1.4
progress remains **35%**.

### Stage E final validation reconciliation — 2026-12-11

**Implementation status:** Steps 1–7 are implemented. No Stage F or Stage H
implementation has begun. Stage H remains the next scheduled manual GUI
acceptance checkpoint; no Stage E interactive test was required or performed.

**Owner-reported Windows checkpoints:**

| Step | Result | Preserved evidence |
| --- | --- | --- |
| 1 — Build and focused test binaries | PASS | `stage-e/evidence/01-20261211T014842Z-13892/` |
| 2 — Task and calendar contracts | PASS | `stage-e/evidence/02-20261211T015137Z-13492/` |
| 3 — Allocation lifecycle and rescheduling | PASS | `stage-e/evidence/03-20261211T015212Z-3592/` |
| 4 — Daily work, completion and reopening | PASS | `stage-e/evidence/04-20261211T015235Z-15228/` |
| 5 — Workspace persistence and schema codecs | PASS | `stage-e/evidence/05-20261211T015312Z-14344/` |
| 6 — Credential and validation infrastructure | PASS, refreshed after final Python/package changes | `stage-e/evidence/06-20261211T180004Z-14144/` |
| 7 — Native schema 4 lifecycle | PASS by offline reconciliation; original probe failure remains preserved | `stage-e/evidence/07-reconciliation-20261211T180026Z-11632/` |

The Windows native attempt `20261211T172005Z-6652` completed every listed
lifecycle operation. Its row comparison reported all pre-existing rows
preserved and additions of Task=2, Allocation=6, CommandRecord=16,
LocalChange=16 and WorkEntry=4. The native probe exited 1 only because its
stale assertion expected WorkEntry=2. The fourth WorkEntry is required:
Done for Now undo and redo each append a correction receipt in addition to the
closure receipt; completion contributes the fourth row. Windows also emitted
lowercase table identifiers, which the old comparator did not canonicalize.
The offline-only reconciler verified raw backup hashes and before/after rows,
all lifecycle progress markers, exact additions, Task/Allocation/WorkEntry
links and states, and the sole expected count assertion diagnostic. It
recorded a separate PASS checkpoint without database access, replay, cleanup,
restore or rewriting the original failed evidence. The new checkpoint retains
the original failed run under `priorAttempts`.

**Linux validation:** Focused lifecycle tests and the schema 4 adapter
implementation were validated on Linux. The owner-approved single native
probe on port 34152 passed with rollback and lifecycle coverage. Its final
continuation evidence is
`build-phase14-native-resume.H0VIHFwa/step-e-evidence/native-lifecycle-20261210T201519Z-13364/`;
the comparison has `probeExit=0`, pre-existing rows preserved, and exact
continuation additions Allocation=1, WorkEntry=3, CommandRecord=3 and
LocalChange=3. Cumulative additions from its original baseline are Task=2,
Allocation=7, WorkEntry=5, CommandRecord=17 and LocalChange=17. The probe was
not repeated.

**Requirements reconciliation:** Implementation and focused tests cover
consumable/repeatable behavior, deterministic Unallocated reuse under D-08,
schedule/reschedule/cancellation, Done for Now and linked closure history,
completion/reopening, Missed transition planning, undo/redo compensation,
stale-revision/conflict rejection, transactional rollback, allocation/audit/
outbox integrity and prior-row preservation. Linux and Windows used the
existing isolated databases and scoped credentials. No development/user
database, migration, restore, fixture replacement, account/grant/password
change or cleanup occurred. All successful and failed evidence, backups,
fixtures, checkpoints and added test rows remain preserved.

**Focused agent-executed verification after the WorkEntry correction:**

```text
python3 -m py_compile scripts/phase14/StageEValidation.py tests/Phase14StageEValidationPackageTests.py  PASS
python3 tests/Phase14StageEValidationPackageTests.py  PASS (25 tests, including copied Windows checkpoint/evidence reconciliation)
cmake --build build --target CommandServiceTests TaskCompassPhase14LifecycleProbe --parallel 2  PASS
build/CommandServiceTests  PASS
bash -n scripts/phase14/stage-e/07-windows-native-fixture.sh  PASS
git diff --check  PASS
```

**Final Windows build verification:** The owner ran the corrected probe build
from the repository root in MSYS2 UCRT64:

```sh
cmake --build build-phase14-native-windows/build --parallel 2 --target TaskCompassPhase14LifecycleProbe
[3/3] Linking CXX executable TaskCompassPhase14LifecycleProbe.exe
```

This closes the remaining platform check. No native database execution or
broad/regression suite was repeated. Stage H desktop integration, production
startup/resume/calendar orchestration for Missed reconciliation, and D-09
historical workload classification remain deferred to their approved later
stages; they are not Stage E blockers.

**Approval Requested — Stage E formal acceptance:** Accept Milestone 1.4 Stage
E Steps 1–7 as complete based on the Linux and Windows evidence reconciled
here. Upon acceptance, record Stage E as COMPLETE / ACCEPTED and update
accepted Milestone 1.4 progress from 35% to 52%. This acceptance does not
authorize Stage F or Stage H implementation.

### Stage E corrected Windows build directory — 2026-12-11

The first focused-build instruction used `build`, which does not exist in the
owner's Windows checkout. The command stopped with CMake's “build is not a
directory” message and made no changes. The Stage E runner and Step 7 build
use `build-phase14-native-windows/build`; the command above has been corrected
to target that directory. No database operation was involved.

### Stage E formal acceptance and closure — 2026-12-11

The owner formally accepted Milestone 1.4, Stage E, Steps 1–7. Stage E is
recorded COMPLETE / ACCEPTED. Accepted Milestone 1.4 progress is **52%**
(Stages A–E). No Stage E tests were repeated for this closure.

| Validation record | Accepted result | Evidence boundary |
| --- | --- | --- |
| Linux Stage E | PASS | Focused Linux validation and the approved native lifecycle probe; prior records and probe continuation evidence are preserved. |
| Windows Stage E | PASS, 7/7 | Owner-reported numbered Steps 1–7; Step 7 PASS is the separate offline reconciliation checkpoint, not a rerun of the native probe. |
| Windows Step 7 original attempt | Historical FAIL retained | `stage-e/evidence/07-20261211T172005Z-6652/`; exact appended WorkEntry history was 4, while the original test oracle expected 2. |
| Windows Step 7 reconciliation | PASS | `stage-e/evidence/07-reconciliation-20261211T180026Z-11632/`; offline row/evidence reconciliation. |
| Corrected Windows probe build | PASS | Owner-reported `cmake --build build-phase14-native-windows/build --parallel 2 --target TaskCompassPhase14LifecycleProbe`; linked successfully. This did not replay the native probe. |

The accepted WorkEntry total of four reflects append-only history: completion,
closure, and correction receipts from Done for Now undo and redo. Existing
database records, fixtures, backups, protected credentials, successful and
failed evidence, checkpoints, and synthetic probe rows remain preserved. No
restore, cleanup, account/grant/password change, or development/user database
operation was authorized or performed for acceptance.

Stage E requirements reconciliation is complete for allocation lifecycle
semantics, D-08 Unallocated reuse, reschedule/cancel, Done for Now, completion
and reopening, undo/redo compensation, transaction rollback, integrity and
receipt persistence, and Linux/Windows automated validation. No interactive
Stage E test was required or performed. The following remain deferred and are
not Stage E blockers:

- Desktop integration and interactive GUI acceptance remain at Stage H.
- Production startup/resume/calendar orchestration for Missed reconciliation
  remains deferred to its later approved stage.
- D-09 historical workload classification remains open; no absent date is to
  be inferred.

### Stage F proposed implementation and validation plan — 2026-12-11

Stage F is **not started**. The following plan is submitted for review and does
not authorize implementation or database operations. Scope remains R07 on the
accepted schema 4 foundation: stable application-user identity and preference
scopes; dataset planning values; typed/versioned preference persistence,
validation and revisions; and explicit authoritative import behavior. It does
not add full authentication, authorization, or user management, and does not
change the accepted Stage E behavior.

1. **Step 1 — Identity and scope contracts:** map R07.1–R07.2 to stable default
   user identity, user/dataset/application scopes, inheritance, defaults and
   separation of dataset planning from personal presentation. Define conflict
   and unknown-value behavior against the schema 4 contract.
2. **Step 2 — Preference repository and codecs:** implement focused
   versioned-key/value codecs and repository operations with validation,
   stable IDs, preservation of compatible unknown values, revision checks and
   no coupling to task undo. Add focused unit tests as each contract lands.
3. **Step 3 — Planning persistence:** implement dataset calendar zone, first
   weekday, working-day mask and optional capacity, plus context capacity,
   enforcing the accepted defaults, null semantics and schema constraints.
4. **Step 4 — Authoritative import and conflict handling:** implement explicit
   opt-in import, preserving local settings and refusing silent second-device
   overwrite; cover unavailable datasets, conflicting values and recovery
   evidence in focused tests.
5. **Step 5 — Focused Linux validation and reconciliation:** run only relevant
   T07 tests and builds during implementation; reconcile R07/T07 coverage and
   document actual results, limits and required protected operations.
6. **Step 6 — Consolidated native validation plan:** prepare automated Linux
   and Windows numbered validation, protected reusable owner-selected
   credentials, readiness checks, backups, checkpoints, recovery and
   evidence-preservation boundaries. Present any database-backed execution
   plan for separate approval before use.

Carry forward the permanent lessons in [AGENTS.md](../../AGENTS.md) and the
Stage E validation procedure in [Verification.md](../phase1.4/Verification.md).
Native database work, account/grant/password changes, migration, fixture
replacement/restoration, desktop GUI work, and Stage H remain outside this
plan unless separately authorized.

**Approval Requested — Stage F implementation:** approve the six proposed
steps above before implementation begins. This request covers source changes
and the stated focused validation only; any native database-backed execution
will have a separate isolated fixture approval checkpoint.

### Stage F owner approval and implementation progress — 2026-12-11

**Authorization:** The owner approved Stage F Steps 1–6 for source
implementation, documentation and focused offline Linux validation. Accepted
Milestone 1.4 progress remains **52%**; Stage F is not accepted and its 8%
weight advances the target to **60%** only upon formal acceptance. No native
database operation, migration, account/grant/password change, fixture change,
Windows native test, GUI test, Stage G or Stage H implementation was performed.
The owner clarified that shared user and application preferences remain
database-backed, while machine-local settings stay separate; no authentication,
authorization, user-management or desktop GUI work is included. Focused Linux
testing is in scope; native Linux database validation needs separate approval.
Windows native validation remains deferred to the later approved checkpoint.

**Step progress:**

| Step | Implementation status | Focused evidence |
| --- | --- | --- |
| 1 — Identity and scope contracts | Implemented | UI-independent user, preference scope/value, planning records and validators; stable default-user UUID centralized with Migration 004. |
| 2 — Preference repository and codecs | Implemented | Revision-aware service, atomic-batch repository contract, schema 4 MariaDB adapter, active-user validation, inheritance resolution, override tombstones, versioned JSON validation and schema 4 Context codec. |
| 3 — Planning persistence | Implemented | Dataset calendar zone, weekday, work mask and optional capacity load/CAS update; Context capacity is a revisioned workspace command and participates in undo/redo. |
| 4 — Authoritative import | Implemented | Explicit target user, fresh row IDs for new imports, preservation of source values, and required per-key conflict choice before overwriting existing shared values. |
| 5 — Focused Linux validation and reconciliation | Implemented; focused checks PASS | Targeted preference, codec, app and schema 3 probe builds pass; offline preference and codec suites pass. R07/T07 reconciliation is recorded below, with database-only assertions pending native validation. |
| 6 — Consolidated native validation plan | Procedure prepared; runner not yet implemented | The isolated Linux probe boundaries and expected net row delta are specified below. The executable runner, its offline checkpoint/recovery tests, and exact operator command must be completed and reviewed before native execution approval is requested. No database-backed execution has occurred. Windows native validation remains deferred to the approved later cross-platform checkpoints. |

Implementation preserves the boundaries between database-backed user and
dataset preferences, application-specific overrides, and existing device-local
QSettings state. It does not add authentication, authorization, user-management
UI or desktop integration. Preference batches and dataset planning writes use
revision checks; imports leave their source values untouched. Context capacity
changes use the workspace receipt path rather than direct SQL, preserving
atomicity and undo/redo semantics.

**Agent-executed focused Linux checks:**

```text
cmake --build build --parallel 2 --target UserPreferencesTests WorkspaceCodecTests TaskCompass TaskCompassSchema3Probe  PASS
build/UserPreferencesTests  PASS (stable identity, two-user isolation, scope precedence/fallback, tombstones, valid/invalid JSON, revision conflicts, planning validation, import conflicts/source preservation, atomic fake-batch rollback, Context capacity commit/undo/redo, task undo independence)
build/WorkspaceCodecTests migrations/mariadb/002_OrganizationalManagement.sql build/TaskCompassMigrate build/OrganizationIntegrationTests  PASS (offline codecs/configuration guards; no live SQL)
git diff --check  PASS
```

An initial focused build exposed ambiguous Qt SQL timestamp binding conversions;
bindings were made explicit and the build passed. Initial preference tests
exposed and corrected scope precedence and a tombstone fixture that had modeled
two active rows. Additional offline coverage verifies JSON scalar/container
parsing, cross-user isolation, service reuse across instances, preserving
unknown compatible keys, fake batch rollback, and independence from task undo.
No broad or unrelated tests were run. The MariaDB adapter compiles but its SQL
behavior and durable cross-connection persistence have not been exercised.

**R07/T07 implementation reconciliation:** implemented in source are stable
database user identity, user/dataset/application scopes, application-over-
dataset-over-user fallback, tombstoned override removal, arbitrary valid JSON
values with positive schema value versions, CAS revisions, dataset calendar
zone/weekday/work mask/capacity, Context capacity, and explicit authoritative
import with per-key conflict choices. Existing device-local settings remain in
QSettings and are not imported. No login, authorization, user administration
or GUI was added. Offline T07 coverage is targeted at service/domain behavior;
schema constraints, exact MariaDB transaction rollback, cross-connection
revision races, persistence after reconnection, unavailable dataset FK behavior,
database backup/restore of the new rows and SQLite/MariaDB wire compatibility
remain for native validation. This is implementation evidence, not Stage F
acceptance.

**Step 6 — isolated Linux native execution procedure (runner work pending; execution approval required):** the
runner will expose one operator command and use the existing identity-verified TaskCompass fixture
on `127.0.0.1:34152`, schema `taskcompass_phase14_test`, and the already
authorized isolated `taskcompass_phase14_migrate` and
`taskcompass_phase14_read` accounts. It will use the existing Stage C
credential namespace and optional owner-approved OS-protected Secret Service
storage; otherwise it prompts locally without echo. It will preflight both
accounts and fixture grants before writes, verify schema/dataset/server identity,
save checksummed full-schema and row-only backups plus a before-state manifest,
and write a checkpoint before each operation. The probe will exercise:

1. A rollback batch submitted directly to the repository with two distinct
   preference IDs but the same user/scope/key. The first insert is valid; the
   second must hit the active-scope uniqueness constraint. The adapter must
   roll back both, and the read account must verify neither row exists.
2. One successful atomic batch containing one new user-wide preference, one
   new dataset-scoped preference and one new application-scoped preference.
   The read account must observe the three exact JSON/version/revision values
   and application > dataset > user resolution after a fresh connection. The
   existing preference table is expected to be empty in the verified Stage C
   schema 4 fixture before this first Stage F probe; if it is not empty, record
   the exact rows and stop before writes rather than adapt the expected delta.
3. A dataset planning CAS update from its captured current revision, then a
   stale-revision attempt using that same old revision. The stale attempt must
   fail without changing the committed planning row.
4. A schema 4 Context capacity command through the workspace repository and
   receipt path: one existing Context row is updated, with exactly one
   CommandRecord and one LocalChange inserted. No Task, Allocation or
   WorkEntry row may be modified. The preference rollback operation above
   exercises the adapter's transaction rollback path.

The final comparison will be semantic and identity-keyed: expected inserted,
updated and history rows are enumerated, every preexisting row outside the
explicitly updated fixture records must compare byte-for-byte equal, and no
cleanup or automatic restore follows. On any unexpected result, retain all
records/evidence and stop without replay. This plan authorizes no migration,
restore, account/grant/password modification, fixture replacement, or access
outside the named isolated schema. **Separate approval checkpoint (not yet
requested):** the eventual request will identify the exact native command and
these four operations after the runner, checkpoints and recovery behavior are
implemented and offline-reviewed.
Expected net delta after successful verification is exactly
three inserted `UserPreference` rows, one updated `DatasetPlanning` row, one
updated `Context` row, one inserted `CommandRecord`, and one inserted
`LocalChange`. The rollback and stale-revision attempts have zero net delta.
Read-only account verification must not change rows. Full schema and row-only
backups, account/fixture identity, grant checks, an operation journal and
before/after semantic comparison are required. On any unexpected result, retain
all records/evidence and stop without replay, cleanup or restore. No Windows or
GUI execution is part of this request.

### Stage F Step 6 runner preparation checkpoint — 2026-12-14

**Current status:** Stage F Steps 1–5 remain implemented with focused Linux
validation recorded above. Step 6's consolidated Linux runner and offline
execution-path tests are now implemented and reviewed. Accepted Milestone 1.4
progress remains **52%**. No live fixture command, database write, migration,
account/grant/password change, restore, cleanup, Windows test or GUI test was
performed for this checkpoint. Native Linux execution is the only outstanding
action in the prepared Step 6 procedure and requires the separate approval
below.

**Worktree reconciliation:** At the start of this checkpoint, the worktree had
one intended CMake target change and the three untracked Step 6 deliverables
listed below; the Stage F progress written previously in this record still
said the runner was pending. That status is superseded by this entry. No other
unpublished implementation or native evidence was found in the Stage F
evidence root. Existing accepted Stage C–E evidence and fixtures were not
opened or changed.

**Step 6 implementation:**

- Added `TaskCompassPhase14PreferencesProbe`, a separately built Linux native
  executable. It verifies the writer and read-only connection identities
  independently, requires schema 4 and the stable default user, stops before
  writing unless the existing preference table is empty, and selects an
  existing active Context with capacity disabled.
- The probe injects a duplicate active-scope preference batch and checks that
  no partial row remains; inserts exactly one preference in each of the three
  scopes; verifies exact values and precedence through a fresh read connection;
  updates DatasetPlanning with its captured revision; rejects a stale planning
  revision without altering the committed planning row; and changes Context
  capacity through the existing command/receipt path. It checks the exact
  persisted Context state and the CommandRecord/LocalChange operation, target,
  version and revision.
- Expected net changes are exactly three inserted UserPreference rows, one
  updated DatasetPlanning row, one updated Context row, one CommandRecord and
  one LocalChange. Rollback and stale-revision attempts must have zero net
  change. Task, Allocation and WorkEntry rows must remain unchanged. Exact
  requested values and unchanged Context fields are checked in C++.
- Added `scripts/phase14/linux-stage-f-native-fixture.py`. It verifies the
  saved port 34152 fixture marker, saved and live server/schema/account/mode
  identity, exact existing grants, readiness and both credentials before the
  write phase. It reuses the protected Stage E credential namespace; the
  optional `--remember-credentials` switch stores only owner-entered values in
  Secret Service after successful authentication. Otherwise credentials
  remain in memory and are requested locally without echo if needed. No account,
  grant or password operation is part of the runner.
- Before the write phase, the runner records the environment report, builds the
  probe, takes full-schema and deterministic row-only backups using the
  read-only account, stores their SHA-256 hashes and verifies there are no
  preference rows. It records a RUNNING checkpoint before launching the probe.
  C++ progress is flushed to the terminal and operation JSONL journal. Database
  helper diagnostics, probe output and semantic comparison are retained with
  secrets redacted.
- Semantic reconciliation compares deterministic row records after
  canonicalizing table-name case, keys changed planning/Context rows by
  primary key, requires exact expected additions and removals, rejects other
  changes, and reports unexpected additions by table. C++ independently checks
  the requested field values, exact preference records and receipt semantics.
- The runner blocks repeats after a possible write. `--inspect-native` validates
  the recorded path and preserved checksums before read-only inspection, writes
  to a separate inspection directory without changing the original checkpoint
  or evidence, and cannot mark an attempt PASS or authorize replay. Pre-write
  credential failures are recorded as PREFLIGHT with a redacted diagnostic;
  they are distinct from possible-write failures. Uncaught errors after the
  RUNNING checkpoint are recorded as non-replayable FAIL diagnostics, redacted
  against both in-memory credentials and printed safely.

**Files added or modified for Step 6:** `CMakeLists.txt`,
`tests/Phase14PreferencesNativeProbe.cpp`,
`scripts/phase14/linux-stage-f-native-fixture.py`,
`tests/Phase14StageFNativeValidationTests.py`, this milestone record,
`docs/phase1.4/Verification.md`, `docs/Requirements.md` and `docs/Roadmap.md`.

**Agent-executed focused checks:**

```text
python3 -m py_compile scripts/phase14/linux-stage-f-native-fixture.py tests/Phase14StageFNativeValidationTests.py  PASS
python3 tests/Phase14StageFNativeValidationTests.py  PASS (6 offline tests: success, unexpected delta/no replay/read-only inspect, credential and grant preflight stops, unsafe checkpoint path rejection, unexpected post-checkpoint diagnostic redaction)
cmake --build build --parallel 2 --target TaskCompassPhase14PreferencesProbe  PASS
git diff --check  PASS (rerun after the final documentation and test edits)
```

The Python runner tests use fake fixtures/subprocesses only and did not connect
to MariaDB. No Stage C–E tests were repeated. The native C++ executable was
compiled but not run against a database. Live duplicate-key rollback, actual
grants and fixture contents, and Secret Service availability remain unverified
until approved native preflight/probe execution.

**Remaining R07/T07 coverage limits:** the proposed probe provides durable
three-scope persistence and resolution, batch rollback, planning CAS/stale
refusal, Context-capacity persistence and a receipt. It does not exercise
T07.02–.03 multi-user/cross-device identity, T07.05 override removal, T07.08
native invalid-value denial, T07.11 task-undo independence, T07.12 missing-
dataset FK denial, T07.13/.14 actual import and second-device conflict, T07.15
device-local setting preservation, T07.18 negative-capacity denial, T07.19
unknown-version/geometry behavior, or T07.20 import conflict evidence. The
already recorded offline checks cover some of these; others are not covered by
this native run. T07.16 backup/restore is deferred: this procedure captures and
checks pre-write backups but does not restore them. No GUI testing is planned;
Stage H remains the later manual GUI acceptance checkpoint.

**Approval Requested — one native Linux Stage F Step 6 execution:** authorize
the owner to run exactly:

```text
python3 scripts/phase14/linux-stage-f-native-fixture.py --execute-native
```

Target: the existing identity-verified Linux fixture at `127.0.0.1:34152`,
schema `taskcompass_phase14_test`, with data directory recorded in
`build-phase14-native-resume.H0VIHFwa/r/phase14-provisioned.json`; existing
accounts `taskcompass_phase14_migrate` and `taskcompass_phase14_read`, using
the protected owner-selected credentials or local non-echoing prompts. The
command does not request credential storage. Expected possible writes are
exactly three UserPreference inserts, one DatasetPlanning update, one Context
update, one CommandRecord insert and one LocalChange insert; rollback and stale
attempts must leave zero delta. Full-schema and row-only backups are captured
and checksummed before the RUNNING/possible-write checkpoint. Any post-checkpoint
failure, identity/grant mismatch, unexpected delta or uncertain commit
preserves the fixture and evidence and blocks replay. Only separate read-only
inspection is available; restore, cleanup, repair, migration, credential or
account/grant change, fixture replacement, development/user DB access, Windows,
GUI, Stage G and Stage H work are outside this approval.

Native execution requires explicit owner approval. This report does not claim
Stage F Step 6 or Stage F acceptance.

### Stage F Step 6 first native execution — 2026-12-14

**Authorization and attempt history:** The owner approved the single additive
Linux execution described above. The exact command was first run in the
restricted environment; readiness attempted to start the existing server but
MariaDB stopped with `Can't create IP socket: Operation not permitted`. This
was before credentials and before database writes. The preflight checkpoint
`native-20261214T163720Z-2` records `PREFLIGHT` and
`possibleWriteStarted=false`, with startup diagnostics retained in the fixture
logs. The same approved command was then invoked with the host permission
needed for loopback binding. The existing fixture restarted and passed its
identity, credential and exact-grant preflight. No account, grant or password
was changed.

**Native attempt:** The probe ran once, using operation `20261214T163839Z96044`.
It completed preference rollback, the three-scope insert, fresh-reader
preference verification, planning update and stale-revision rejection. The
Context capacity command then committed but the executable returned 1 at:

```text
STOP: Context capacity operation did not produce one revisioned receipt patch.
```

The incorrect expectation was `receipt.patches.size() == 1`. In this receipt
model the edited Context is the root entity in `before` / `after`; `patches`
contains only secondary entities and should be empty for this operation. The
probe source was corrected to require a Context root, the `DAILY_CAPACITY`
change mask, and an empty secondary-patch list. The existing focused
`UserPreferencesTests` assertion was strengthened to encode this receipt shape.

**Preserved native evidence and offline review:** The post-run row dump was
captured by the runner before it stopped. Its semantic row comparison records
`preexistingRowsPreservedOutsideExpectedUpdates=true`, exact expected
additions, exact expected in-place updates, and no unexpected additions or
removals:

| Table | Expected/observed inserts | Expected/observed updates |
| --- | ---: | ---: |
| UserPreference | 3 / 3 | 0 / 0 |
| DatasetPlanning | 0 / 0 | 1 / 1 |
| Context | 0 / 0 | 1 / 1 |
| CommandRecord | 1 / 1 | 0 / 0 |
| LocalChange | 1 / 1 | 0 / 0 |
| Task, Allocation, WorkEntry | 0 / 0 | 0 / 0 |

The preserved audit/outbox rows were parsed offline from the row-only after
backup. Their operation IDs and record IDs match; the decoded CommandRecord
`afterSnapshot` equals the LocalChange `immutablePayload`; its Context root has
capacity `7654321`, resulting revision `2`, and zero secondary patches. This
confirms the observed write matches the expected Context receipt semantics.
It does not make the executable exit successful: its later in-process
fresh-reader Context, receipt and final-count assertions did not run after the
bad oracle stopped it. The original attempt therefore remains **FAIL**, not
PASS, and the native probe must not be replayed on this fixture (the new
UserPreference rows also make its first-run precondition false).

Evidence is preserved at
`build-phase14-native-resume.H0VIHFwa/stage-f/evidence/native-20261214T163839Z-96044/`;
the earlier no-write readiness attempt is
`build-phase14-native-resume.H0VIHFwa/stage-f/evidence/native-20261214T163720Z-2/`.
The native attempt's full-schema backup SHA-256 is
`aa34866b5542191aac5ab5041df1c6ca67df797da90f2131ea6fd60067a605b5`; its
row-only before backup SHA-256 is
`805f9a74f74a5238e7f5dd86656ed96c8784cec7b8e27f162bfec97721ca8afd`. No
restore, cleanup, repair, replay or further fixture query was performed.

**Focused source correction checks:** after the stopped native attempt,
`UserPreferencesTests` and the corrected C++ probe target built successfully;
`build/UserPreferencesTests` printed PASS. The six offline tests for the
runner also passed after filtering duplicated progress lines from its terminal
output. `py_compile` and `git diff --check` passed. These are focused source
checks only and do not revise the preserved native exit code or status.

**Current disposition:** Stage F remains unaccepted and accepted Milestone 1.4
progress remains **52%**. The additive native operation and expected persisted
rows are preserved, but the native executable's overall validation result is
FAIL due to the false receipt-shape assertion. The corrected executable has
not been run against a database. The existing fixture contains the preserved
successful probe records; do not replay this probe, restore, clean up, or use a
replacement fixture without separate owner authorization. No Stage G or H
implementation is authorized.

### Stage F Step 6 offline reconciliation of native evidence — 2026-12-14

**Disposition:** The owner requested a full offline reconciliation of the
preserved attempt. The exact original native checkpoint remains **FAIL**, with
`probeExit=1` and `possibleWriteStarted=true`. A separate file-only
reconciliation checkpoint now records **PASS** for the native assertions whose
effects and data are recoverable from sealed evidence. This does not change the
native process exit status or rewrite any original evidence. Accepted Milestone
1.4 progress remains **52%**; Stage F is ready for formal acceptance review,
subject to the explicitly listed R07/T07 coverage limitations below.

**Reconciliation command and result:**

```text
python3 -m py_compile scripts/phase14/reconcile-stage-f-native-evidence.py tests/Phase14StageFNativeReconciliationTests.py  PASS
python3 tests/Phase14StageFNativeReconciliationTests.py  PASS (4 tests using a copy of the actual preserved checkpoint: exact reconciliation, sealed-file tamper rejection, rehashed semantic Context mutation rejection, and wrong-run rejection)
python3 scripts/phase14/reconcile-stage-f-native-evidence.py --run-id 20261214T163839Z-96044  PASS (offline only; no database client or fixture access)
git diff --check  PASS
```

The separate reconciliation PASS is preserved at
`build-phase14-native-resume.H0VIHFwa/stage-f/evidence/reconciliation-20261214T173906Z-5/`.
It contains `reconciliation.json` and its SHA-256 sidecar. It records the
original run ID, original `FAIL`, probe exit 1, all reconciliation checks,
exact row deltas, and explicit `databaseAccessPerformed=false` and
`replayRestoreCleanupPerformed=false`. The original `results.json`, native
evidence directory, pre-write backups, and failed checkpoint were not changed.

**Evidence established offline:**

- Every file in the original evidence inventory matches its checkpoint
  SHA-256. Full backup, before-row snapshot, and after-row snapshot match their
  raw checksum sidecars; backup hashes match the nested and outer checkpoints.
- The fixture marker and operation plan identify only port 34152,
  `taskcompass_phase14_test`, the saved Stage E writer/reader accounts, and the
  recorded isolated datadir. The operation journal and progress log have the
  exact expected boundary: all preference, planning, and stale-revision checks
  completed; the Context command began; its completion and later checks were
  not journaled.
- The probe was built (`probe-build.exit` is `0`). The native process output
  and exit artifact identify exactly the old false receipt-shape assertion.
  The `RUNNING` nested checkpoint, `FAIL` outcome, outer `FAIL`, run ID and
  possible-write boundary agree.
- Recomputed before/after row tuples show exactly 3 UserPreference inserts,
  1 CommandRecord insert and 1 LocalChange insert. DatasetPlanning and Context
  each existed before and have exactly one replaced row image (the runner's
  legacy `actualAddedRows`/`expectedAddedRows` field counts new row images,
  while `actualUpdatedRows` counts the corresponding old images). These are
  two in-place updates, not inserts. The table delta agrees with the preserved
  comparison artifact; there are no unrelated inserted or deleted rows. The
  existing Task, Allocation and WorkEntry records are unchanged.
- The three inserted preferences have the expected run-key, persistent default
  user, values and user/dataset/application scopes. The pre-write preference
  table was empty. The journal records the duplicate-scope rollback check as
  completed; its atomicity assertion precedes that completion marker in the
  probe. The final exact row delta contains none of its attempted rollback
  rows.
- DatasetPlanning is one existing dataset row with only first weekday,
  capacity, update timestamp and revision changed as planned. The revision
  advanced by one, timestamp advanced, and the stale attempt has no additional
  row effect. The journal records its stale-revision rejection and fresh-reader
  equality assertion as completed.
- Context `43140000-0000-4000-8000-000000000002` is one existing row. Its
  capacity changed NULL to 7,654,321, revision advanced from 1 to 2, timestamp
  advanced, and all other stored columns match. The post-run row-only dump was
  produced through the read-only account, so it independently establishes the
  persisted Context state.
- The new CommandRecord and LocalChange share receipt ID
  `ecc895b6-4604-47b9-901c-ec7d57655d9e`, operation ID
  `35d049f3-7cd7-446c-9031-e5d3bf201ecf`, dataset, Context target, edit kind,
  schema version 4 and resulting revision 2. Their decoded after/immutable
  payloads are semantically equal. The root before/after Context snapshots
  encode the old/new capacity and revisions, the changed-field mask is 1024,
  and secondary `patches` is empty. Receipt and stored Context timestamps
  agree. (The C++ command operation UUID is correctly distinct from the
  runner's run-derived preference key and operation-plan identity.)

**Assertions that did not execute in the original process:** the probe stopped
before its `persisted row and history verification` block, so the original
process did not run the final workspace reread, read-account workspace decode,
receipt SQL predicates, and final count assertions. The preserved read-account
after snapshot and raw semantic checks above verify their persisted-state
predicates and receipt contents. The operation itself cannot be retroactively
claimed to have executed those C++ statements; the offline reconciliation is a
separate oracle using the same expected stored values, exact identifiers,
links, revision, payload, timestamps and row deltas. No remaining native
database assertion in the approved probe requires a new query to establish the
persisted result. The C++ in-memory receipt object itself is not preserved; its
root/patch semantics are instead established by the durable v4 receipt payload
and the corrected offline unit assertion.

**R07/T07 coverage reconciliation:** the approved native run now establishes
durable three-scope preferences and precedence on a fresh reader, atomic
duplicate-scope rollback (as recorded by the completed assertion boundary),
planning update and stale CAS rejection, Context capacity persistence and
revisioned audit/outbox contents, and exact preservation of unrelated fixture
rows. Existing focused Linux tests remain the evidence for domain/service
validation, import policy, user isolation, override removal, unknown values,
task-undo independence, and local-setting separation. The native probe does not
establish cross-device synchronization or actual second-device import, native
SQL rejection for invalid values/missing dataset/negative capacity, a
concurrent revision race, preference/database backup restore, or desktop
geometry behavior. These remain explicit coverage gaps or deferred procedures
under T07.02–.03, .08, .11–.16, .18–.20; T07.16 restore is not authorized or
performed. No GUI, Windows, Stage G/H or broader regression validation was
performed. These gaps do not invalidate the bounded native Step 6 probe, but
must remain visible in Stage F acceptance and later planning.

**Files added for reconciliation:**
`scripts/phase14/reconcile-stage-f-native-evidence.py` and
`tests/Phase14StageFNativeReconciliationTests.py`. The reconciler is explicitly
offline-only: it reads the fixed checkpoint/evidence, validates the exact
attempt identity, checksums and semantic contents, and writes only a separate
reconciliation directory. Its tests use a copy of the actual evidence and
prove tampering and mismatched identities fail closed. No native test was
repeated; no database connection, write, restore, cleanup, migration, account
or credential operation was performed.

### Stage F formal acceptance and deferred T07 verification — 2026-12-14

**Owner decision:** Milestone 1.4 Stage F Steps 1–6 are COMPLETE and formally
accepted **with documented validation deferrals**. Focused Linux validation is
PASS. Native Linux validation is accepted by the separate offline evidence
reconciliation PASS; the original native process remains FAIL with exit 1.
Accepted Milestone 1.4 progress advances from 52% to **60%**. This acceptance
does not waive outstanding R07/T07 requirements. No Stage F native write,
restore, cleanup, fixture replacement, migration, account/grant/password
change, or development/user database operation was repeated or performed.

The detailed per-ID status and follow-up map is maintained in
[Verification.md, T07 deferred coverage assignment](../phase1.4/Verification.md#stage-f-acceptance-and-deferred-t07-coverage-assignment).
The assignment is:

- Stage H: desktop preference integration and applicable interaction checks
  for T07.05 and T07.11, plus integration of shared preference values with the
  application. Any interactive verification will be limited to the approved
  Stage H acceptance checklist.
- Stages J/K: T07.15 and T07.19 desktop geometry/local-setting separation,
  with platform coverage at J and consolidated cross-platform verification at
  K. T07.17's separation behavior is exercised with the integrated desktop.
- Stage K: native cross-client persistence for T07.02–.03, .06, .08–.09,
  .12–.14, .16, .18 and .20; this includes actual second-device import,
  native constraint denial, concurrent revision conflict, and isolated
  preference backup/restore. T07.09's sequential stale-revision refusal and
  T07.16's pre-write backup capture are already evidenced; the distinct
  concurrent race and restore remain open.
- Actual bidirectional synchronization service behavior remains outside
  Milestone 1.4 and is deferred to the synchronization milestone (currently
  Milestone 5). Stage K verifies shared database identity/persistence from a
  second client; it must not claim to verify a sync service that does not yet
  exist.

Do not mark any future check PASS until its evidence is recorded. Preserve the
existing owner-approved Linux/Windows schedule: native Windows checks remain at
the previously scheduled later checkpoints, including J and K; Stage F itself
did not add a Windows run.

### Stage G proposed implementation and validation plan — 2026-12-14

**Historical status:** This was the plan awaiting authorization when recorded.
It was superseded by the owner’s subsequent approval of Stage G Steps 1–5;
implementation results and the current acceptance request follow below.

Stage G is the next implementation stage in Milestone 1.4 and carries 5% of
weighted acceptance progress (target 65%). Stage G implements R08.1–R08.2's
shared advisory workload calculation and focused T08 validation. Stage J owns
optional desktop summary integration. This is a proposal only: Stage F
acceptance authorizes **planning only**, not Stage G source changes or tests.

1. **Step 1 — Calculation inputs and day semantics:** review R08 and the data
   model; define a UI-independent request/result contract for dataset, planning
   day and its calendar zone. Confirm Effective Date, frozen planning-date and
   independent actual-work semantics using the approved requirements.
2. **Step 2 — Allocation classification:** implement committed/remaining
   allocation counts, distinct task counts, explicit/implicit source counts,
   satisfied/missed historical date rules, and exclusions for Unallocated,
   earlier unfinished, Cancelled and Rescheduled-away work.
3. **Step 3 — Capacity and advisory calculation:** calculate overall and
   per-Context optional capacities, nonworking-day advisory and independently
   deduplicated overdue task count. Capacity remains advisory and never changes
   status, scheduling, order or confirmation state.
4. **Step 4 — Focused Linux automated validation:** add deterministic synthetic
   workspace tests for all R08.1–R08.2 boundaries and T08.01–T08.16,
   T08.18–T08.19. Include multiple allocations per task, both scheduling
   sources, historical dispositions, actual-work/filter independence, NULL
   capacities and no mutation. Run only relevant builds and focused tests.
5. **Step 5 — Requirements reconciliation and J handoff:** reconcile every
   T08 ID, record focused results/limitations, and define the data contract for
   Stage J's optional status-bar summary and accessible detail. Do not implement
   desktop UI or mark T08.17/T08.20 accepted here.

**Dependencies:** accepted Stage B calendar/date rules, Stage D allocation
identity, Stage E lifecycle and frozen resolution dates, and accepted Stage F
planning preferences. Use existing workspace/read models; no schema migration
is planned unless focused implementation reveals a requirement that cannot be
met without one, in which case stop and submit a separately reviewed scope and
database plan.

**Validation and authorization boundaries:** focused Linux tests only during
implementation, using synthetic data and no live database. No broad Stage C–F
reruns, native fixture access, database writes, migrations, credentials or
Windows tests are included in this proposal. Consolidated platform validation
remains scheduled for the already approved later checkpoints. No desktop UI,
Stage H, Stage I, Stage J or Stage K implementation is included. Stage G
acceptance would require focused T08 results and owner review; progress would
advance from 60% to 65% only after formal acceptance.

**Historical approval request (superseded):** approve Steps 1–5 above for
R08.1–R08.2 shared advisory workload calculation and focused Linux validation.
The owner later approved this scope; see the implementation entry below.

### Stage G Steps 1–5 implementation and focused validation — 2026-12-14

**Authorization and status:** The owner approved Stage G Steps 1–5 for R08.1–
R08.2 shared advisory workload calculation and focused Linux automated
validation, with the explicit allocation-count, deduplication, Effective Date,
historical date/source, exclusion, capacity and nonmutation semantics. At the
time this implementation entry was recorded, Stage G implementation and tests
were complete while formal acceptance was pending and accepted progress was
60%. The subsequent formal acceptance and 65% progress are recorded below. No
native database, Windows, broad regression, GUI or Stage H work was performed.

**D-09 resolution (Steps 1–2):** Existing schema 4 is sufficient. Allocation
persists `scheduledDate`, `resolvedEffectiveDate` and `resolvedDateSource`.
Ongoing Allocated rows with `scheduledDate` are explicit; those without it are
implicit, while existing Effective Date rules determine whether an implicit
row has a selected-day date. Resolved Satisfied/Missed rows use their stored
`resolvedDateSource` and frozen `resolvedEffectiveDate`. `none`/`unknown`
date-less records remain unclassified and excluded. No date/source is
fabricated, and no schema migration is required. This resolves D-09 without
changing approved scope.

**Implementation:** Added `calculateWorkload` in the application layer. It
projects a consistent WorkspaceSnapshot, DatasetPlanning and explicit planning
date into committed/remaining allocation counts, committed/remaining distinct
Task counts, explicit/implicit source counts, overall and per-Context optional
capacity advisories, nonworking-day advisory and deduplicated overdue Task
count. Each eligible Allocation row counts independently. Context summaries
are ordered by stable Context ID. It excludes Unallocated, earlier-day
unfinished, Cancelled and Rescheduled rows; Satisfied/Missed rows count only on
their frozen date. It does not accept WorkEntry or presentation filters and
does not write workspace rows, create receipts or modify priority/order/state.
Current-day selection remains the caller's responsibility using the persisted
dataset calendar zone through the shared calendar path; the calculator takes
an explicit selected date.

**Focused Linux validation:**

```text
cmake --build build --parallel 2 --target WorkloadTests  PASS
./build/WorkloadTests  PASS (committed/remaining, multiple allocations, distinct Task and overdue deduplication, explicit/implicit classification, ongoing Effective Date, historical Satisfied/Missed dates, all specified exclusions, calendar boundary, overall/Context capacities, NULL capacity, nonworking advisory, actual-work independence, read-only snapshot, invalid date/mask rejection)
```

The test uses deterministic synthetic workspaces only. It verifies the
calculation leaves the input snapshot equal to its before-state. The approved
T08.01–T08.16 and T08.18–T08.19 checks pass. T08.17 accessible summary and
T08.20 optional status-bar integration remain deferred to Stage J. Native
Linux/Windows validation remains on the existing later schedule; no Stage C–F
tests or broad suite was repeated.

**Files added or modified:** `src/application/Workload.h`,
`src/application/Workload.cpp`, `tests/WorkloadTests.cpp`, `CMakeLists.txt`,
`docs/phase1.4/Specification.md`, `docs/phase1.4/Verification.md`,
`docs/Requirements.md`, `docs/Roadmap.md`, and this milestone record.

**Remaining work and limitations:** Stage J must connect the projection to an
optional status-bar summary and accessible detail (T08.17, T08.20); Stage G
does not add GUI behavior. Native database-backed validation, Windows
validation and desktop integration have not run. No schema change is included.

**Formal acceptance — 2026-12-14:** The owner accepted Milestone 1.4 Stage G,
Steps 1–5. Stage G is COMPLETE / ACCEPTED. Focused Linux workload validation
is PASS; T08.01–T08.16 and T08.18–T08.19 are PASS; D-09 is RESOLVED using
existing schema 4 fields with no migration. T08.17 and T08.20 are DEFERRED to
Stage J. Accepted Milestone 1.4 progress advances from 60% to **65%**. Preserve
all earlier requirements, architecture and Stage F verification deferrals.
No tests were repeated for this acceptance update.

### Stage H proposed implementation and validation plan — 2026-12-14

**Status and authorization:** Stage G is closed. Stage H is the next proposed
implementation stage, weighted at 10%, with desktop integration scope under
R01–R05, R07 and R09. The owner authorized Stage G closure and Stage H planning
only. Stage H implementation, GUI testing, native database operations, schema
migration, fixture changes and account/grant/password changes are not
authorized. Accepted Milestone 1.4 progress remains **65%**. The plan retains
all Stage F validation deferrals and the approved Windows validation schedule.

**Proposed steps:**

1. **Step 1 — Unified task/allocation desktop model:** replace the deadline-
   derived placeholder with a unified model that presents one Task across its
   stable Allocation rows. Preserve organizational navigation, task-deduplicated
   counts, archive/independent-task/standalone behavior and existing context menus.
2. **Step 2 — Deadline and scheduling editors:** integrate date-only, floating
   and fixed deadline modes, zone lookup and DST feedback with initial
   scheduling, rescheduling, unallocation and additional commitments. Preserve
   multiple allocations per Task and D-08 reuse/conflict behavior.
3. **Step 3 — Allocation lifecycle and history actions:** expose Done for Now,
   consumable completion/reopening and supported allocation actions. Integrate
   linked Work History and commit-gated undo/redo across task and allocation
   changes; preserve receipt/history semantics.
4. **Step 4 — Calendar and shared preferences:** connect dataset calendar and
   scoped shared preference values to desktop controls without conflating
   device-local presentation settings. Preserve Stage F deferrals for native
   second-client import, constraints, concurrent conflicts and backup/restore.
5. **Step 5 — Missed reconciliation orchestration:** invoke the approved
   lifecycle reconciliation on production startup, resume and calendar-boundary
   crossings. Use the dataset calendar zone, persist/recheck the last processed
   boundary, avoid duplicate transitions, respect revisions and do not reverse
   command-induced or newer states. Cover interrupted/resumed application
   execution through focused automated tests; never imply that live database
   recovery or catch-up writes are covered by offline tests.
6. **Step 6 — Focused Linux automated validation:** add targeted tests for model
   identity and refresh, editors and DST feedback, multiple allocations,
   lifecycle/work history/undo-redo, preference/calendar integration, and
   Missed startup/resume/boundary behavior. Run only affected builds and tests;
   do not rerun accepted Stage C–G suites without a demonstrated regression.
7. **Step 7 — Consolidated Linux GUI acceptance and reconciliation:** prepare
   and review the numbered H-01–H-11 interactive checklist in
   [AcceptanceHLinux.md](../phase1.4/AcceptanceHLinux.md), preserving existing
   navigation checks. H-11 is proposed for startup/resume Missed behavior at a
   calendar boundary; it is explicitly part of this plan for owner review.
   Request a separate owner checkpoint before the owner performs interactive
   acceptance. Reconcile each T09/H item and record limitations without
   marking unexecuted checks PASS.

**Dependencies and deferrals:** depends on accepted Stages B–G, especially the
calendar/effective-date contract (B), allocation identity and D-08 (D/E),
receipt-safe lifecycle and work history (E), scoped preference services and
documented deferrals (F), and read-only workload service (G). Stage I filtering
and Stage J workload summary remain outside this plan. T08.17/.20 stay deferred
to J. Cross-device import, native SQL constraint rejection, concurrent
revision-race and preference backup/restore coverage remain assigned to K;
desktop geometry/local-setting separation retains J/K assignments. Native
Windows validation remains deferred to the approved J/K/L checkpoints.

**Validation and protected-operation boundaries:** focused Linux automation and
an eventual Linux interactive checklist are planned. Preserve the existing
CentOS/Linux H checklist as the only H GUI checkpoint; no Windows H validation
is added. Do not add native database validation by default. If source behavior
demonstrates that database-backed verification is necessary, stop and request
separate approval specifying the isolated fixture, existing authorized
accounts, expected writes, backups, checkpoint format and recovery limits.
No development/user database, migration, fixture replacement, restoration,
cleanup or credential/grant modification is included.

**Approval Requested — Stage H implementation:** approve the proposed seven
steps above. This request is limited to source implementation, documentation and
focused Linux automated testing. The consolidated Linux interactive GUI
acceptance and any protected database operation will have their own explicit
review checkpoint. No Stage H work begins until the owner approves this plan.

### Stage H implementation progress — 2026-12-14

**Current status:** The owner approved Stage H Steps 1–7 for implementation,
focused Linux automation and interactive acceptance preparation. Implementation
and focused validation are complete for this authorized checkpoint. H-01–H-11
have not been run; the interactive session and any associated native database
access still require separate approval. Stage H is not accepted. Accepted
Milestone 1.4 progress remains **65%**; Stage H's acceptance target remains 75%.

**Implemented:** The schema 4 persistent desktop now presents allocations as
distinct rows under stable Task identity, restores allocation selection across
refreshes, propagates Task edits across representations and scopes allocation
edits to the selected row. It retains task-deduplicated organizational counts
and the existing organizational navigation/capture behavior. The desktop adds
allocation create/edit, schedule/reschedule, unallocate/cancel, Done for Now,
consumable completion/reopen, Work History, mixed undo/redo, deadline editing,
DatasetPlanning Calendar Preferences and advisory Context capacity. Repeatable
tasks cannot be completed through the consumable action. The deadline editor
provides date-only, floating and fixed modes, filtered IANA zone selection and
DST gap/fold feedback. Existing D-08 allocation reuse semantics are used when
an explicitly requested allocation is added.

Missed reconciliation uses the persisted dataset calendar zone and the
existing authoritative allocation state. It runs at application startup,
resume/reload, user-operation boundaries and calendar-boundary timer events;
the owner-controlled evaluation clock supports deterministic boundary testing.
No last-processed marker, schema field or migration was introduced. Reconciliation
remains automatic and separate from user-command undo/redo.

The final review caught and corrected a boundary-selection defect before any
GUI or database execution: the timer initially used the machine-local display
zone. It now schedules the boundary using `renderedWorkspace.calendarZone`,
which is the persisted dataset zone. The focused desktop test covers controller
reconciliation invocation and zone-save reload behavior, but the timer's actual
cross-zone boundary firing remains NOT RUN and is an outstanding automated
coverage item; the GUI H-11 check alone will not replace it.

**Focused Linux validation performed:**

```text
cmake --build build --parallel 2 --target TaskCompass PersistentDesktopTests AllocationCreateCommandTests
QT_QPA_PLATFORM=offscreen ./build/PersistentDesktopTests
./build/AllocationCreateCommandTests
git diff --check
```

The final focused build compiled and linked the corrected `PersistentTaskWindow`
and reported success. The focused `PersistentDesktopTests` run passed 11/11
tests, including schema 4 allocation
identity/model behavior, repeatable completion gating, deadline/DST behavior,
shared Calendar Preferences, controller reconciliation and selection/actions.
`AllocationCreateCommandTests` passed deterministic reuse, intentional multiple
commitments, unchanged Task identity, receipt and conflict/no-partial-write
checks. `git diff --check` passed. The offscreen Qt plugin emitted its known
`propagateSizeHints()` warnings in the task-actions test; the test passed.
Earlier focused build iterations caught and corrected a chrono conversion,
QtTimeZoneRules link dependency, missing includes and test-oracle expectation
errors. No broad regression suite, native database test, Windows test or GUI
acceptance was run.

**Files changed for Stage H:** `CMakeLists.txt`; `src/application/AllocationCommand.h`,
`CommandService.cpp`, `TaskCommand.h`; `src/desktop/persistent/PersistentMain.cpp`,
`PersistentTaskController.cpp/.h`, `PersistentTaskFilter.cpp`,
`PersistentTaskModel.cpp/.h`, `PersistentTaskSession.h`,
`PersistentTaskWindow.cpp/.h`; new `src/desktop/dialogs/AllocationEditDialog.cpp/.h`,
`CalendarPreferencesDialog.cpp/.h`, `DeadlineEditDialog.cpp/.h`; new
`tests/AllocationCreateCommandTests.cpp`; `tests/PersistentDesktopTests.cpp`;
`docs/Interactions.md`, `docs/Roadmap.md`, `docs/phase1.4/AcceptanceHLinux.md`
and `docs/phase1.4/Verification.md`. No database schema or migration changed.

**T09 and H coverage reconciliation:** The focused automated results above
support portions of T09.01–T09.20, but they do not establish the complete
acceptance of those IDs. In particular, organizational navigation preservation,
task-deduplicated counts under real multi-allocation data, production database
receipt/history display, preferences against persisted data, and all editor/action
flows remain for the GUI checkpoint. H-01–H-11 are all NOT RUN. T04.27/T04.28
and T06.07 still require focused automated confirmation of the complete
production calendar-boundary, interruption, stale-revision and idempotence
path; the controller callback and timer wiring alone do not mark those
requirements PASS. Existing Stage F deferrals remain assigned to their accepted
future checkpoints. T08.17/.20 remain deferred to Stage J. No previously
accepted Stage C–G validation was repeated.

**Interactive acceptance preparation and blocker:** The numbered H-01–H-11
Linux checklist and owner-controlled evaluation clock are prepared in
`docs/phase1.4/AcceptanceHLinux.md`. The complete execution command, deterministic
fixture seeding and GUI run are not ready: the application deliberately accepts
only `taskcompass_app` or `taskcompass_phase13_app`, while the known isolated
Stage E fixture identities are a migrator and reader. The reader is not writable,
and the migrator must not be used as the application runtime. No already
authorized least-privilege runtime identity and reusable protected credential
for the isolated schema 4 fixture has been confirmed. This work did not access
the fixture or change credentials, accounts or grants. Before requesting GUI
execution approval, the owner must identify an existing authorized runtime
identity/credential or separately authorize a concrete least-privilege setup;
the actual credential must stay in the approved local protected store and must
never be sent through conversation. No development/user database is an
acceptable substitute.

**Remaining completion criteria:** Complete focused deterministic automated
coverage for the production Missed reconciliation lifecycle and remaining T09
acceptance gaps; resolve isolated runtime-account readiness without violating
the database credential policy; then present the fully reviewed setup and
request separate approval for one consolidated Linux H-01–H-11 GUI session and
any precisely scoped native database writes it requires. Record every result
as PASS, FAIL, NOT RUN or BLOCKED without upgrading unexecuted checks. Preserve
all existing fixtures, backups, credentials, checkpoints and evidence.

### Stage H implementation and acceptance preparation update — 2026-12-15

This entry supersedes the 2026-12-14 automated-coverage statements above. It
does not authorize or claim interactive acceptance. Stage H remains in progress;
H-01–H-11 remain NOT RUN; accepted Milestone 1.4 progress remains 65%.

**Production Missed-reconciliation coverage completed:** the final focused
review found that the calendar-boundary timer was reading the machine display
zone. `PersistentTaskWindow` now schedules from the persisted
`renderedWorkspace.calendarZone`, and names the timer for test discovery. A
deterministic production-window test chooses a dataset zone whose next
midnight differs from the machine zone, verifies the timer interval, and
exercises startup, reload and application-resume reconciliation hooks using
synthetic repository data and the injected evaluation clock. It also verifies
Task-level edits propagate across allocation rows and the selected Allocation
identity survives refresh. A controlled-clock window instance also waits for
the actual Qt timer to fire after advancing the synthetic instant across the
dataset-zone midnight, then verifies the production reload/reconciliation
callback. The timer scheduler itself computes midnight from
`renderedWorkspace.calendarZone`; review caught that the first date-calculation
correction had left a separate scheduler use of the machine zone.

The new `MissedReconciliationTests` uses an in-memory synthetic schema 4
workspace. It verifies reached-date qualification, preservation of earlier
work until the qualifying later commitment is reached, preservation of future
and unrelated commitments, unchanged Task/work state, transaction interruption
rollback, stale-revision conflict behavior, retry, idempotence, no user-command
undo entry, and no reversal of historical Missed state after later-row removal.
This is focused service/window coverage; it does not establish MariaDB runtime
behavior or replace the H-11 GUI check.

**Focused Linux validation performed on 2026-12-15:**

```text
./scripts/environment-report.sh
cmake --build build --parallel 2 --target TaskCompass PersistentDesktopTests MissedReconciliationTests StorageSafetyTests
QT_QPA_PLATFORM=offscreen ./build/PersistentDesktopTests
./build/MissedReconciliationTests
ctest --test-dir build -R '^StorageSafetyTests$' --output-on-failure
git diff --check
```

The environment report was generated at
`build/validation-notes/environment-2026-12-15T075701.918849_0000-af1b048d.json`
with build notes in `build/validation-notes/BuildNotes.md`; it reports CentOS
Stream 9, Qt 6.10.3 and no database query. The build passed.
`PersistentDesktopTests` passed 12/12, including the new
production-window calendar-zone timer/startup/reload/resume case.
`MissedReconciliationTests` passed. `StorageSafetyTests` passed 1/1. The diff
check passed. The offscreen Qt plugin emitted its known `propagateSizeHints()`
warnings in UI tests; those tests passed. No native database, Windows or GUI
session was run. Previously accepted Stage E reconciliation service tests
were not repeated.

**T04.27, T04.28, T06.07 reconciliation:** focused synthetic automated
coverage is PASS for the behaviors listed above. T04.27's production timer
interval is tested against dataset rather than machine zone, and its actual
timeout/reload is exercised by advancing a synthetic clock across that
dataset boundary; startup, reload and resume hooks are tested. Actual system
wall-clock passage, MariaDB
persistence, process termination at every storage boundary, and recovery from
a real fixture interruption remain unverified until the approved H-11 session
and later applicable native validation. No operating-system clock or zone was
changed. T09 focused Linux coverage remains partial: the 12-case desktop suite
covers allocation identity/model refresh, Task edit propagation, repeatable
completion gating, deadline/DST editing, calendar preferences and controller
reconciliation; remaining production navigation, receipt/history presentation
and integrated editor/action observations are assigned to H-01–H-10 and remain
NOT RUN until interactive acceptance. Automated coverage does not substitute
for those GUI observations.

**Runtime-account review and approval boundary:** offline review of
`docs/phase1.4/NativeRehearsal.md`, the preserved port 34142 fixture marker,
saved grant evidence and `scripts/phase14/ProvisionFixture.py` found no
previously provisioned schema 4 application runtime account. The recorded
identities are `taskcompass_phase14_migrate` and `taskcompass_phase14_read`;
`taskcompass_phase13_app` belongs to a separate schema 3 compatibility
fixture. No live account inspection occurred. The application configuration
now accepts the proposed `taskcompass_phase14_app` identity only for
`taskcompass_phase14_test` on port 34142; focused storage safety tests verify
rejection for other ports and development databases. No account or grant was
created or changed.

The separately requested minimum setup, if approved, is limited to Linux
fixture port 34142, schema `taskcompass_phase14_test`, data directory
`/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/r/34142/data`,
and identity `taskcompass_phase14_app@127.0.0.1`. The exact proposed table
privileges, justifications, secure owner-selected local prompt/optional
Secret Service storage, pre-existing-account stop condition, grant/auth
verification, backup evidence and no-restore/no-cleanup limits are documented
in [Acceptance H Linux](../phase1.4/AcceptanceHLinux.md#runtime-account-proposal--approval-required).
The runtime account must not use the migrator. No password is requested in
conversation. Account setup requires separate explicit approval; GUI writes
and GUI launch require a later separate approval.

**Interactive preparation status:** `AcceptanceHLinux.md` contains the
numbered H-01–H-11 scenario sequence, evaluation-clock mechanism, expected
observations, preservation boundaries and a copyable result summary. It uses
one planned GUI session and creates synthetic scenario records through the
actions under review rather than requiring a separate fixture seeding session.
However, no executable end-to-end setup wrapper has been reviewed or run, and
the runtime account is unprovisioned. Therefore interactive acceptance is not
ready to execute. Before seeking GUI approval, complete and review one
operator-facing setup/launch procedure that performs only approved readiness,
backup, grant verification and credential retrieval; confirm its no-replay
and evidence behavior offline; then present the exact native write set,
pre-session backup/hash requirements, checkpoint paths and recovery limits.
Any account/grant setup remains a separate approval action. No Stage I work
has begun.

**Files changed in this update:** `CMakeLists.txt`,
`src/desktop/persistent/PersistentTaskWindow.cpp`,
`src/desktop/persistent/PersistentMain.cpp`,
`src/infrastructure/storage/DatabaseConfig.cpp`,
`tests/PersistentDesktopTests.cpp`, `tests/StorageSafetyTests.cpp`, new
`tests/MissedReconciliationTests.cpp`,
`docs/phase1.4/AcceptanceHLinux.md`, `docs/phase1.4/Verification.md`,
`docs/Requirements.md` and `docs/Roadmap.md`. No schema, migration, fixture, account,
credential or database record was changed.

### Stage H fixture and runtime-account procedure review — 2026-12-15

**Fixture identity reconciliation:** Port 34142 and port 34152 are separate
Linux MariaDB instances with separate private data directories, not aliases.
The preserved `phase14-provisioned.json` markers identify both as
`taskcompass_phase14_test` on MariaDB 10.5.29 with strict SQL mode and
foreign-key/check enforcement. Native Rehearsal assigns Linux 34142 to the
populated schema 3 migration source, later verified at schema 4; 34152 is the
verified schema 4 clone for constraint probes. Linux Stages D–F then used
34152 and recorded accepted synthetic additions there. Windows also used port
34142 on its own host, which does not identify the Linux 34142 instance.

Stage H retains Linux port 34142. It has the populated source dataset needed
for organizational desktop scenarios; using it leaves the accepted D–F data
and evidence on Linux 34152 untouched. The explicit target is the saved marker
at `/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/r/34142/phase14-provisioned.json`,
schema `taskcompass_phase14_test`, datadir
`/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/r/34142/data`.
No live check of either instance occurred. The runner will verify the existing
marker, process/listener, server version, datadir, schema and enforcement
settings before SQL; it will stop if any identity differs. The existing app
allowlist remains restricted to schema 4 on port 34142, and StorageSafetyTests
cover rejecting that identity on other ports and development databases.

**Production grant-path review:** traced `PersistentMain`,
`PersistentTaskController`, `MariaDbWorkspaceRepository`,
`MariaDbPreferenceRepository` and `MigrationRunner`. Runtime verification
needs SELECT on SchemaMigration, MigrationAttempt and Dataset; workspace
reads/edits need SELECT/INSERT/UPDATE on Task, Pillar, Project, Objective,
Context and Allocation; WorkEntry needs SELECT/INSERT/UPDATE for history and
corrections; CommandRecord and LocalChange need SELECT/INSERT for receipt,
outcome and outbox checks; DatasetPlanning needs SELECT/UPDATE for shared
Calendar Preferences and revision handling. Automatic Missed reconciliation
uses Allocation plus append-only command/outbox writes. `information_schema`
inspection and MariaDB named-lock functions do not require additional table
grants. No runtime path needs DELETE, DDL, grant authority or migration writes.

Stage H constructs a PreferenceService, but the desktop calls only its
DatasetPlanning read/update operations; it does not call ApplicationUser or
UserPreference repository methods. SELECT-only on UserPreference would allow
reads but not preference creation/update/tombstones. Because Stage H exposes
no UserPreference UI, neither UserPreference nor ApplicationUser is included
in the minimum grant set. The consolidated Calendar Preferences feature is
shared through DatasetPlanning. Any later per-user/application preference UI
requires its own implementation and privilege review.

**Account procedure prepared:** new
`scripts/phase14/stage-h/linux-acceptance.py` provides offline plan,
one-shot account setup and later one-session GUI launch modes. Account setup
uses the existing local socket-authenticated fixture administrator and the
existing reader; it verifies saved/live reader grants, captures full-schema
and row-only backups and hashes, detects an existing app account before any
account change, records redacted grants and stops when the account already
exists. If absent, it accepts an owner-entered non-echoed password, issues
CREATE USER and individual table grants with durable start/complete journal
events, then checks exact grants and authenticates the runtime identity.
Optional protected reuse is through Linux Secret Service. No password, SQL
literal containing a password, command argument or plaintext file is recorded.

The journal blocks replay after CREATE USER or any GRANT begins. Only a
read-only preflight checkpoint is eligible to resume, since it proves no
account write was checkpointed. An uncertain/partial DDL attempt is preserved
for review; the runner has no rollback, retry or automatic repair path. The
GUI mode additionally checks the completed account checkpoint, verifies both
accounts/grants, captures/hash-seals before backups, builds, launches one app
session with a controlled clock and captures a read-only post-session row
backup. Possible-write GUI attempts are also one-shot.

The owner-selected clock values are `1797361200000` (2026-12-15 12:00
America/Denver) and `1797447600000` (2026-12-16 12:00 America/Denver). H-11
instructions now use those values for its before/reached later commitment
observations. The session checklist still consists of H-01–H-11 and one
copyable result summary. GUI execution remains a separate approval and is not
ready until account setup has completed.

**Focused offline procedure validation performed:**

```text
./scripts/environment-report.sh
cmake -S . -B build
python3 -m py_compile scripts/phase14/stage-h/linux-acceptance.py tests/StageHLinuxAcceptanceTests.py
python3 tests/StageHLinuxAcceptanceTests.py
ctest --test-dir build -R '^StageHLinuxAcceptanceTests$' --output-on-failure
python3 scripts/phase14/stage-h/linux-acceptance.py --offline-plan
git diff --check
```

Environment report: CentOS Stream 9, Qt 6.10.3, database not queried;
snapshot `build/validation-notes/environment-2026-12-15T082211.725060_0000-0cb849c5.json`.
Python syntax check passed. The nine offline tests passed, covering exact
target and grants, no speculative UserPreference privilege, rejecting extra
privileges, unrestricted owner-selected password length/quoting (excluding
NUL, which cannot be represented in the client protocol), no-password offline
planning, reentry only after proven no-write preflight, and a simulated
interruption during GRANT that blocks replay and leaves the password out of
the journal, password-field redaction and private evidence-root checks. CTest
passed 1/1. `--offline-plan` printed the target and the
exact table grants without connecting. No live database, account, credential
store or GUI was accessed.

**Files changed in this review:** `scripts/phase14/stage-h/linux-acceptance.py`,
`tests/StageHLinuxAcceptanceTests.py`, `CMakeLists.txt`,
`docs/phase1.4/AcceptanceHLinux.md`, `docs/phase1.4/Verification.md`,
`docs/Roadmap.md`, and this milestone record. No application source, schema,
migration, fixture, account, credential or database record was changed.

**Approval Requested — one account setup operation:** authorize running
`python3 scripts/phase14/stage-h/linux-acceptance.py --execute-account-setup --remember-credentials`
against only the existing Linux port 34142 fixture, schema
`taskcompass_phase14_test`, datadir
`/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/r/34142/data`,
for `taskcompass_phase14_app@127.0.0.1`. It will verify exact fixture/read
identity and grants; capture and hash full-schema/row backups; stop with
redacted grant evidence if the account exists; otherwise create only that
account and the 13 table-level grants printed by `--offline-plan`; authenticate
it and verify the complete grant set; and optionally store the owner-chosen
password in Secret Service. Expected persistent changes are MariaDB account
and grant metadata only; the application schema rows are not modified.

Evidence is under
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-<run-id>/`
with append-only journal
`build-phase14-native-resume.H0VIHFwa/stage-h/account-setup.jsonl`. Existing
accounts are not altered. No password is generated/reset. On uncertain or
partial account/grant DDL, execution stops and later runs are blocked; there is
no automatic replay, rollback or cleanup. GUI execution and its application
row writes are excluded from this approval and require a later separate
request. Windows, migration, restore, fixture replacement, cleanup and
development/user database access remain excluded.

### Stage H runtime-account setup approval — 2026-12-15

The owner approved one execution of
`python3 scripts/phase14/stage-h/linux-acceptance.py --execute-account-setup --remember-credentials`
restricted to Linux `127.0.0.1:34142`, schema
`taskcompass_phase14_test`, datadir
`/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/r/34142/data`,
and new identity `taskcompass_phase14_app@127.0.0.1` with only the exact 13
table-level grants in the reviewed offline plan. The approval requires fixture,
schema, reader identity and grant verification before account changes; full
schema and row-only backups with hashes; owner-entered password through a
non-echoing local prompt; optional protected Secret Service storage; exact
grant and runtime authentication verification; and preservation of the
account journal and all evidence. Existing accounts must not be modified. Any
uncertain or partial account/grant outcome must stop without replay, repair,
restore or cleanup. GUI execution, application writes, migration, fixture
replacement, Windows validation and Stage I remain outside this authorization.

The assistant did not execute the command because it requires the owner to
enter passwords locally through secure prompts. The owner subsequently made
the attempts recorded below. Stage H GUI readiness remains pending successful
account setup and its required verification; a separate GUI approval will be
requested afterward. Accepted Milestone 1.4 progress remains 65%.

**Owner-reported no-write attempts:** The owner ran the approved command twice
and entered a password at the non-echoing prompt for the existing
`taskcompass_phase14_read@127.0.0.1` account on fixture
`TaskCompass-Milestone-1.4-Stage-H-port-34142`. Both attempts returned MariaDB
1045 authentication failure. The runner stopped before creating the evidence
backup set, querying whether the app account exists, prompting for the app
password, or executing CREATE USER/GRANT. No account or password was changed.
The exact attempt output is preserved in the conversation; no password was
provided to or recorded by the assistant. The single retry approval is now
consumed. At the time of this failure record, no reader reset was authorized;
the owner later superseded that restriction as recorded below.

### Stage H reader credential reset approval — 2026-12-15

After the two owner-reported reader authentication failures, the owner
authorized changing the password for only the existing
`taskcompass_phase14_read@127.0.0.1` account on Linux fixture port 34142,
schema `taskcompass_phase14_test`, datadir
`/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/r/34142/data`.
The owner will choose and enter the replacement locally through a non-echoing
prompt. The approved one-time procedure verifies fixture identity and exact
saved/live SELECT grants through the local socket administrator; records
redacted identity and grants; issues one ALTER USER; authenticates the new
credential; and verifies grants remain unchanged. It may store the owner-chosen
credential in Linux Secret Service. No application rows, other accounts or
grants will be changed. No schema backup, restore, automatic replay or rollback
is included. The append-only journal is
`build-phase14-native-resume.H0VIHFwa/stage-h/reader-password-reset.jsonl`;
an uncertain reset is a stop condition.

The reset has not been executed. The first owner-run attempt stopped before
the password prompt with `NameError: name 'verify_reader_metadata' is not
defined`. Local inspection confirmed no `reader-password-reset.jsonl` and no
`RESET_STARTED` event; no ALTER USER or password change occurred. The missing
metadata helper was added, and a focused test now verifies that reader
identity/grants are inspected through the guarded local administrator without
reader authentication. The updated offline suite passed 11 tests, targeted
CTest passed 1/1, Python compilation passed and `git diff --check` passed.
The owner may retry the already-authorized one-time reset using this command
locally:

```bash
python3 scripts/phase14/stage-h/linux-acceptance.py --reset-reader-password --remember-credentials
```

The earlier Stage H runtime-account setup authorization covered one attempt and
one explicitly approved retry; both stopped before backups or account changes.
After the reader reset is verified, a fresh one-time approval is required for
the app-account setup operation. GUI launch remains separately gated. Accepted
Milestone 1.4 progress remains 65%.

**Owner-reported reset success:** The owner subsequently ran
`python3 scripts/phase14/stage-h/linux-acceptance.py --reset-reader-password --remember-credentials`.
It completed on the authorized Linux port 34142 fixture. Read-only review of
`stage-h/reader-password-reset.jsonl` confirms `RESET_STARTED`,
`PROTECTED_CREDENTIAL_STORED`, then `COMPLETE` for
`taskcompass_phase14_read@127.0.0.1`; the journal contains no password. The
preserved evidence directory is
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261215T095951Z-64830/`.
It contains fixture identity, redacted reader grants before/after and expected
grants, plus the authenticated reader identity after reset. The before/after
grant files are the same size and the script reported successful
authentication/grant verification. No application data or other account was
changed. `git diff --check` passed after recording this result.

**Approval Requested — one Stage H runtime-account setup execution:** Approve
one run of
`python3 scripts/phase14/stage-h/linux-acceptance.py --execute-account-setup --remember-credentials`
against only Linux `127.0.0.1:34142`, schema `taskcompass_phase14_test`,
datadir `/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/r/34142/data`,
creating only `taskcompass_phase14_app@127.0.0.1` with the exact 13 grants
printed by `--offline-plan`. The runner will use the newly stored reader
credential; reverify fixture/schema/reader/grants; capture and hash full-schema
and row-only backups; stop unchanged with redacted grant evidence if the app
account already exists; otherwise prompt locally for the owner-chosen app
password, create the account and grants once, authenticate it, and verify the
exact grant set. It will preserve its journal/evidence and block replay after
any account DDL begins. Expected application-row changes are none. No GUI
launch, restoration, cleanup, fixture replacement, migration, Windows testing
or Stage I implementation is included. Password entry remains local and
non-echoing; no password should be provided in conversation. Accepted
Milestone 1.4 progress remains 65%.

**Second owner-reported pre-write reset failure and correction:** The retry
passed fixture identity and reader grant checks, created the private evidence
directory
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261215T095545Z-64537`,
then failed with `TypeError: write_text() got an unexpected keyword argument
'newline'` before the password prompt and before `RESET_STARTED`. The reset
journal remains absent. No ALTER USER, password change, credential-store write
or application-row change occurred; preserve the empty evidence directory.
All `Path.write_text(..., newline=...)` uses in the Stage H runner are replaced
with exclusive-create UTF-8/LF evidence writes for compatibility with the
owner's Python version.

The offline suite now passes 13 tests, including UTF-8/LF/exclusive evidence
writing, reader metadata verification, and a mocked complete password-reset
path with the reset journal preceding ALTER USER and no password in evidence.
Python compilation passed, targeted CTest passed 1/1, and `git diff --check`
passed. Because both reset failures occurred before `RESET_STARTED`, the
previously approved one-time reset remains unused and may be attempted once
with the corrected command. At that point, no further runtime-account setup
execution was authorized; it required fresh approval after reset verification.

### Stage H runtime-account setup and preservation checkpoint — 2026-12-15

**Owner-reported runtime-account setup success:** The owner ran
`python3 scripts/phase14/stage-h/linux-acceptance.py --execute-account-setup --remember-credentials`
on the approved Linux fixture. Output reported PASS for
`taskcompass_phase14_app@127.0.0.1` and the exact grants. The preserved
`account-setup.jsonl` confirms `PREFLIGHT_COMPLETE`, CREATE USER completion,
all 13 `GRANT_COMPLETE` events, protected credential storage, and final
`COMPLETE`. It records full-schema and row backup hashes. Those hashes were
recomputed from the preserved files and match their sidecars. Evidence is
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261215T100159Z-65011/`.

**Read-only application-row preservation verification — BLOCKED:** The
approved account setup captured a before-row backup but did not compare rows
afterward. A narrowly scoped read-only comparison was added and offline tested
(14 focused tests and targeted CTest 1/1 PASS before the attempt). Its first
attempt ran inside the restricted execution sandbox; fixture readiness could
not open netlink and misclassified the host-owned live PID/socket markers as
stale. The adapter preserved them as
`server.pid.stale-20261215T100457Z-2` and
`server.sock.stale-20261215T100457Z-2`, then attempted to start another server
on the same data directory. The startup log records Aria/InnoDB exclusive-lock
failures. That attempt did not reach SQL, backups, or application-row writes.
An escalated read-only retry reached the saved fixture identity check but
failed because the configured admin socket pathname was unavailable. The
stale marker files remain preserved; no marker restoration, service stop/start,
repair or cleanup was attempted. The fixture process/socket state and
post-setup application-row equality remain UNVERIFIED. The original pre-setup
backups and verified hashes remain intact.

Do not run the GUI launcher or repeat readiness until the owner reviews the
preserved marker and startup state and authorizes any needed recovery. The
application account and grants are owner-run PASS; application-row preservation
is pending. GUI readiness is BLOCKED on safe fixture process/socket verification.
No GUI approval is requested at this checkpoint. Accepted Milestone 1.4
progress remains 65%.

### Stage H shared-readiness correction and fixture recovery review — 2026-12-15

**Cause and Stage E history:** The Stage E incident on Linux port 34152
already exposed the same class of failure. In restricted execution, `ss`
reported `Cannot open netlink socket: Operation not permitted`; the Stage E
readiness work later added an exact live-listener adoption path for preserved
PID/socket markers, but did not make failed listener/process inspection
indeterminate. The Linux adapter's `listener()` returned captured stdout while
leaving stderr uncaptured. The netlink diagnostic therefore was not included
in the adapter result, and empty stdout was interpreted as no listener. Its
`/proc` scan also skipped `PermissionError`, so an incomplete process inventory
could look like no matching server. The shared coordinator correctly starts
only for an adapter result of `state=stopped`; the Linux adapter supplied that
false result, causing marker archival and a duplicate MariaDB start attempt.

**Shared correction:** `scripts/phase13/linux-db-validation.py` now captures
both `ss` streams and checks the exit status and stderr. Listener failures
raise a dedicated inspection error; `_observe_readiness()` converts those and
unreadable `/proc` state into an explicit `state=indeterminate` result. The
process scan no longer treats permission failures as absent processes. Failure
to verify a preserved stale-listener process also becomes indeterminate.
`DatabaseReadiness.ensure_ready()` already stops on every state other than
`running` or `stopped`, so it cannot archive markers or start a server from an
indeterminate result. The existing exact stale-marker adoption remains
unchanged for a positively identified live fixture. Windows callers were
reviewed: PowerShell uses terminating errors and the Python adapter rejects
nonzero guard results or malformed JSON; an unverified result stops before
startup. Stage H's preservation verifier now validates fixture identity and
the saved reader grant through the approved TCP reader account, avoiding a
dependency on the moved local admin socket pathname. It does not change any
database state or account.

**Focused offline validation:**

- `python3 tests/DatabaseReadinessTests.py` — PASS, 17 tests. Coverage includes
  netlink denial, failed `ss`, indeterminate `/proc`, exact live host-process
  identity, displaced marker adoption, no duplicate startup, verified-stopped
  startup, and preservation of prior fixture evidence.
- `python3 tests/Phase14StageELinuxValidationTests.py` — PASS, 15 tests,
  2 platform skips. The previously accepted exact stale-listener adoption
  behavior remains covered.
- `python3 tests/StageHLinuxAcceptanceTests.py` — PASS, 15 tests, including
  TCP reader identity/grant validation without an admin socket.
- `python3 -m py_compile scripts/phase13/linux-db-validation.py
  scripts/phase14/stage-h/linux-acceptance.py tests/DatabaseReadinessTests.py
  tests/StageHLinuxAcceptanceTests.py` — PASS.
- `git diff --check` — PASS.

No native database, process, listener or socket inspection was performed for
this review. No account operation, marker change, service start/stop, backup
restore or database write was performed. The reader password reset, runtime
account creation, exact grants, protected credential storage, account-setup
journal and backups remain preserved and were not repeated. The full-schema
backup `schema4-before.sql` has SHA-256
`51b568d7ca866aa2f18fbb7b88561fc17b72370e5a619756695f6f9c3e6c6c19`; the
row-only backup `schema4-rows-before.sql` has SHA-256
`7d3b25fe791ec5077ff191836b9671a98e528c78c96dc673d763d8141d94d8d0`.
Their saved checksum sidecars match. The successful setup evidence remains in
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261215T100159Z-65011/`.

**Port 34142 recovery evidence:** The saved fixture marker identifies only
`127.0.0.1:34142`, schema `taskcompass_phase14_test`, MariaDB 10.5.29 and data
directory
`/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/r/34142/data`.
The preserved active PID marker was `41463`; the paired socket marker was
displaced to `server.sock.stale-20261215T100457Z-2` and remains a socket file.
`server.log` records PID 41463 starting and becoming ready at 02:12:46, then a
normal MariaDB shutdown at 03:14:33. `launcher.log` records the later duplicate
PID 18 failing to acquire the same Aria and InnoDB locks. These historical
records do not establish the current process/listener state
or prove that no later server started. The current runtime status is therefore
UNVERIFIED. The moved socket will not be restored: a pathname restoration is
neither needed for the TCP reader verification nor sufficient proof of server
identity or socket health.

**Minimum recovery procedure proposed:** Run the guarded Stage H preservation
verifier once from the owner's unrestricted native Linux session. The corrected
shared readiness path will first compare the exact fixture marker/config/data
identity and inspect listener/process state. If the exact server is already
running, it may adopt it only through the recorded stale PID/socket pair plus
matching PID, owner, executable, config, working directory and listener. The
reader and runtime accounts will then be authenticated over loopback TCP; the
reader grant and live schema/server identity will be checked; a new row-only
snapshot will be written under the existing account-setup evidence directory
and compared byte-for-byte by SHA-256 with the sealed before snapshot. If the
fixture is positively stopped, readiness will preserve any active stale
markers (the displaced pair remains untouched) and start only this same
identity-verified data directory once, then perform those read-only checks.
No migration, CREATE USER, GRANT, password change, restore, cleanup or GUI
launch occurs. If process/listener state is indeterminate or an identity,
credential, grant, or row comparison differs, execution stops and preserves
both prior and new evidence. No controlled restart or process termination is
proposed: the verifier can use the authorized reader over TCP when the exact
server is live, and normal readiness startup is sufficient only when stopped
state is positively established.

**Approval Requested:** Approve or decline one execution of:

```bash
python3 scripts/phase14/stage-h/linux-acceptance.py --verify-account-data-preservation --remember-credentials
```

Target: the existing isolated Linux port 34142 fixture, schema
`taskcompass_phase14_test`, at the exact data directory above. The operation
may perform shared verified readiness (including one start of this existing
fixture only if it is positively stopped), protected credential retrieval,
read-only server/account/grant checks, and one read-only row-only dump and
comparison. It will not restore the moved socket, terminate/restart a running
server, modify accounts/grants/passwords, mutate application rows or run GUI
acceptance. If readiness cannot prove `running` or `stopped`, it must stop
without marker archival or MariaDB startup. Application-row preservation and
H-01–H-11 GUI acceptance remain UNVERIFIED; Stage H is not ready for formal
acceptance. Accepted Milestone 1.4 progress remains 65%.

### Stage H fixture recovery and application-row preservation — 2026-12-15

The owner approved one execution of
`python3 scripts/phase14/stage-h/linux-acceptance.py --verify-account-data-preservation --remember-credentials`.
It ran in the owner's native Linux environment against only the recorded
`127.0.0.1:34142` fixture, schema `taskcompass_phase14_test`, data directory
`/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/r/34142/data`.

The corrected shared readiness path positively classified the existing fixture
as stopped, preserved its existing fixture data and displaced marker evidence,
and started that same data directory once. Startup completed with
`restarted-and-verified`; subsequent calls reported `already-running`. No
socket pathname was restored, and no running MariaDB process was terminated or
restarted. Fixture identity, MariaDB 10.5.29, schema, strict SQL mode, FK/check
settings, reader identity/grants and app runtime identity/grants were verified.
Both accounts authenticated over loopback TCP using the existing protected
credentials. No CREATE USER, GRANT, password reset, migration, restore, cleanup
or application-row write occurred.

**Application-row preservation: PASS.** The read-only after snapshot
`schema4-rows-after-account-setup-20261215T223638Z-355787.sql` has SHA-256
`7d3b25fe791ec5077ff191836b9671a98e528c78c96dc673d763d8141d94d8d0`, exactly
matching the preserved before snapshot. Its sidecar matches. The original
full-schema and row-only backups remain present and their hashes remain
verified. The machine-readable result is
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261215T100159Z-65011/account-data-preservation-20261215T223638Z-355787.json`.
The original failed readiness evidence, account-setup journal, account/grant
evidence, credentials and displaced PID/socket markers were preserved.

The original readiness FAIL remains historical and unchanged. The separate
read-only preservation result is PASS. No GUI was launched. H-01–H-11 remain
NOT RUN and still require their separate interactive execution approval;
Stage H is not formally accepted. The fixture is currently running from its
original data directory as a result of the approved readiness start and has
been left running. Accepted Milestone 1.4 progress remains 65%.

### Stage H final Linux GUI readiness review — 2026-12-15

The owner accepted the shared readiness correction, recovery of the existing
port 34142 fixture, runtime-account verification and read-only preservation
PASS. The initial readiness FAIL and its diagnostics remain preserved beside
the separate successful recovery evidence. The owner directed the work to
continue directly to GUI readiness; account setup, password reset, recovery,
preservation verification and previously accepted automated checks were not
repeated.

The complete H-01–H-11 execution procedure is in
`docs/phase1.4/AcceptanceHLinux.md`. It uses the existing fixture
`127.0.0.1:34142/taskcompass_phase14_test`, its verified data directory, the
existing `taskcompass_phase14_app@127.0.0.1` account and protected owner-selected
credentials. Before the first app launch the command rechecks readiness,
fixture identity and exact app/reader grants, retrieves the saved credentials
(or prompts without echo), captures and hashes full-schema and row-only
backups, records the environment/build, creates a private evaluation-clock
file, and journals the session start. It makes no schema/account changes.

The session is consolidated into one launch for H-01–H-10 and H-11's live
calendar-boundary timer observation, followed by one checkpoint-gated restart
for H-11 startup/idempotence. The clock values are `1797361200000` (2026-12-15
12:00 America/Denver) and `1797447600000` (2026-12-16 12:00 America/Denver).
The new `--resume-gui EVIDENCE_DIRECTORY` path requires a successful first
session, intact backups and checksums, matching application binary, exact
private evidence path, complete post-session row snapshot, the exact boundary
clock and no earlier resume attempt. It saves a pre-resume row snapshot,
journals before launching the same binary, then stores a post-resume snapshot.
An uncertain resume is non-replayable. No GUI process was launched in this
preparation/review.

Focused offline validation after the resume-path change:

```text
python3 tests/StageHLinuxAcceptanceTests.py — PASS, 16 tests
python3 -m py_compile scripts/phase14/stage-h/linux-acceptance.py tests/StageHLinuxAcceptanceTests.py — PASS
git diff --check — PASS
```

The offline tests cover resume rejection for incomplete/uncertain first runs,
prior resume attempts and wrong clock, and acceptance of a complete preserved
checkpoint with intact backup and binary hashes. This does not establish
native GUI behavior; H-01–H-11 remain NOT RUN. No development/user database,
Windows environment, migration, fixture replacement, restore, cleanup or
account operation was accessed or performed during this readiness review.

**Approval Requested:** one consolidated Linux interactive acceptance
checkpoint comprising the exact first command, H-01–H-11 actions, two
evaluation-clock updates and the one-time resume command in
`docs/phase1.4/AcceptanceHLinux.md`. Expected application writes are limited to
synthetic Task/Allocation/WorkEntry/CommandRecord/LocalChange rows and
DatasetPlanning preference updates, including automatic Missed reconciliation.
The pre-session backups and every run journal/snapshot are preserved; there is
no restore, cleanup, migration, account/grant/password change or automatic
replay. If any result is uncertain, the operator stops and preserves the
fixture/evidence for separate review. Stage H remains unaccepted; accepted
Milestone 1.4 progress remains 65% pending this interactive checkpoint and
formal Stage H acceptance.

### Stage H approved GUI launch attempt blocked by restricted netlink — 2026-12-16

The owner approved the consolidated H-01–H-11 interactive checkpoint and the
initial command. Codex invoked the exact command once from its restricted
execution environment:

```text
python3 scripts/phase14/stage-h/linux-acceptance.py --launch-gui --remember-credentials
```

The runner stopped at fixture readiness with exit 1:

```text
Fixture process/listener state is ambiguous; preserve evidence and stop:
Listener state for port 34142 is indeterminate (ss exit 0): Cannot open netlink socket: Operation not permitted
```

This was an execution-environment permission failure, not evidence that the
fixture is stopped or unhealthy. The fail-closed shared guard correctly did
not archive markers or start MariaDB. The command stopped before credential
retrieval, backups, GUI launch, or application writes. No GUI checklist item
was run; H-01–H-11 remain NOT RUN. The original prior readiness, recovery,
account, preservation and offline test evidence is unchanged. The command was
not retried. A new launch attempt requires fresh explicit owner authorization
and an execution environment with permission to inspect the local listener.
Accepted Milestone 1.4 progress remains 65%.

The owner subsequently approved one fresh execution of the initial launch
command from a host-level environment. On 2026-12-17 UTC, readiness for the
same existing port 34142 fixture returned `starting-existing-fixture` and then
`restarted-and-verified`; later readiness checks returned `already-running`.
The existing runtime/reader credentials authenticated, and the runner captured
the pre-session full-schema and row-only backups with hashes. The application
was launched with the controlled Dec 15 evaluation clock. Its private run
directory is
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261217T020652Z-11809`.
At this record update the GUI session remains in progress and no H-item result
has been reported. No H status is claimed PASS. The original restricted
netlink failure remains preserved; no account, grant, password, schema or
fixture replacement operation occurred.

The owner reported that the GUI displayed:

```text
Uninitialized, partial, or unexpected schema. Use the reviewed migration/recovery procedure.
Use View → Reload after resolving the problem.
```

This is a Stage H application startup failure, not an expected GUI result. The
owner dismissed the warning and closed the window normally. The launcher
exited 0 and recorded its post-session snapshot at
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261217T020652Z-11809`.
Application stdout/stderr are empty. The pre-session full-schema backup hash
is `51b568d7ca866aa2f18fbb7b88561fc17b72370e5a619756695f6f9c3e6c6c19`;
the before and after row-only snapshot hashes both equal
`7d3b25fe791ec5077ff191836b9671a98e528c78c96dc673d763d8141d94d8d0`, so the
session made no application-row changes. The backups, grants, binary digest,
identity record, journal and the original netlink failure remain preserved.
H-01 is FAIL/BLOCKED at startup; H-02–H-11 are NOT RUN. No Reload, migration,
recovery, repair or relaunch was attempted. Further diagnosis requiring
fixture access needs separate approval. Accepted Milestone 1.4 progress
remains 65%; Stage H is not accepted.

### Stage H startup failure root cause and grant approval boundary — 2026-12-16

The owner asked for the unexpected startup error to be fixed. Review was
limited to source and preserved artifacts; there was no live fixture query,
GUI relaunch, grant change, password change, migration, restore or cleanup.

The session's pre-session schema dump contains the schema 4 table set, and its
`SchemaMigration` rows record versions 1–4. The app grant evidence contains 13
table grants. The schema 4 migration runner expects 16 tables and, at startup,
queries `information_schema.TABLES`, compares that set to all 16 expected
names, then runs structural queries and `SHOW CREATE TABLE` for each table.
The approved app account has no privilege on `LegacyTaskContext`,
`ApplicationUser`, or `UserPreference`, so MariaDB does not expose these names
in the account's table listing. Its `SHOW CREATE TABLE` requires SELECT.
This explains the UI's `Uninitialized, partial, or unexpected schema` message
under the reviewed 13-grant account; it does not establish that the schema is
partial. The preserved before and after application-row snapshot hashes
match, so this failed session made no application-row changes.

The proposed integrity-preserving correction is to add only table-level
`SELECT` on those three tables to the existing
`taskcompass_phase14_app@127.0.0.1` account on port 34142/schema
`taskcompass_phase14_test`. Those rights allow metadata verification and row
reads; ApplicationUser/UserPreference are also the approved shared preference
storage, while LegacyTaskContext is retained legacy schema. No DML, DDL, global
or grant-option rights are proposed. The concrete SQL statements are recorded
in `docs/phase1.4/AcceptanceHLinux.md`. The prior GUI authorization expressly
excluded account/grant changes. Therefore the statements were not executed;
the owner must explicitly authorize this exact grant update before it can be
applied and verified. A source-only workaround would weaken full-schema drift
verification and is not being substituted silently.

The GUI checkpoint remains failed at startup: H-01 FAIL/BLOCKED; H-02–H-11
NOT RUN. The successful initial-session journal, backups and unchanged row
snapshot are preserved. Do not relaunch the GUI until the grant decision and
resulting verification are resolved. Accepted Milestone 1.4 progress remains
65%.

### Stage H schema-verifier grants applied and verified — 2026-12-17

The owner approved one narrowly scoped correction: three additive table-level
`SELECT` grants for the existing `taskcompass_phase14_app@127.0.0.1` on the
isolated Linux fixture `127.0.0.1:34142`, schema
`taskcompass_phase14_test`, data directory
`/home/justin/repo/TaskCompass/build-phase14-native-resume.H0VIHFwa/r/34142/data`.
The exact operation was:

```text
python3 scripts/phase14/stage-h/linux-acceptance.py --add-schema-inspection-select-grants
```

Before any grant, the runner verified fixture identity, authenticated with the
existing protected runtime credential, required the exact prior 13-grant set,
and required that the account-visible table set match those 13 tables. It
recorded a private operation journal and evidence directory. It then applied
only `SELECT` on `LegacyTaskContext`, `ApplicationUser`, and `UserPreference`.
Postconditions passed: exact 16-grant set; all 16 schema 4 tables visible;
`SHOW CREATE TABLE` succeeded on each of the three newly visible tables. The
preserved evidence is
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/schema-inspection-grants-20261217T031109Z-18794`;
the journal is under the protected Stage H evidence root. This was a grant-only
operation: no application rows, schema, password, existing non-app account,
or fixture data were changed. The earlier 13-grant snapshot and failed GUI
startup evidence remain preserved. Focused offline validation passed:
`python3 -m py_compile scripts/phase14/stage-h/linux-acceptance.py tests/StageHLinuxAcceptanceTests.py`,
`python3 tests/StageHLinuxAcceptanceTests.py` (17 tests), and
`git diff --check`.

This grant correction does not rerun the GUI or change acceptance status. The
prior GUI session remains H-01 FAIL/BLOCKED at startup, H-02–H-11 NOT RUN;
before/after application row snapshots match. A fresh GUI session requires
separate owner approval. No Stage I work is authorized; accepted Milestone 1.4
progress remains 65%.

After the owner approved a fresh GUI session, its first invocation stopped
before fixture access because `launch_gui()` required the account setup event
to be the journal's final event. The journal correctly contains later GUI
events from the preserved failed session, so this was a checkpoint-reader bug,
not a missing setup checkpoint. The runner now uses the same historical
account-checkpoint lookup as the resume path: it requires a verified COMPLETE
event for the exact app identity anywhere in the append-only journal. A focused
offline regression covers later GUI journal events; Python compilation and all
18 `StageHLinuxAcceptanceTests` passed, as did `git diff --check`.

The owner-authorized fresh invocation then passed fixture/runtime/grant checks,
captured fresh full-schema and row-only backups, and launched the application
with the recorded Dec 15 evaluation clock. Current session evidence is
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261217T031343Z-19068`.
The interactive checks are pending owner execution/report. Do not launch another
instance or mark any H item PASS until the runner's post-session evidence and
owner results are reconciled. Stage H remains in progress; accepted Milestone
1.4 progress is 65%.

The owner reports the application opened without the schema error but showed no
existing Pillars. The owner closed it normally before performing H-item
actions. The runner exited 0 and captured its post-session rows. Before and
after row-only SHA-256 values both equal
`7d3b25fe791ec5077ff191836b9671a98e528c78c96dc673d763d8141d94d8d0`; no
application data was changed in this GUI session. The current H-01 status is
BLOCKED because its documented precondition requires existing organizational
entries (Pillar/subpillar, Project and Objective) that are absent. H-02–H-11
were not run. The current GUI evidence directory remains
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261217T031343Z-19068`.
The owner's prior write authorization enumerated Task, Context, Allocation,
WorkEntry, CommandRecord, LocalChange, DatasetPlanning and automatic Missed
transitions; it did not specify creation of Pillar, Project or Objective
fixtures. No such records were created. Separate scope clarification is
required before preparing missing organization data or attempting H-01 again.

The owner then authorized creation of the synthetic H-01 organization entries
and a new GUI session. The owner created the Pillar/Subpillar, Project,
Objective, an Objective-owned task and an independent task. The Project-owned
task did not save; the owner supplied a screenshot showing the New Task dialog
with a stray `2000-01-01` date editor over the Title label. Session evidence is
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261217T032227Z-19447`.
Its pre/post row snapshots show additions: Pillar 2, Project 1, Objective 1,
Task 2, Allocation 2, CommandRecord 6 and LocalChange 6. The Project-owned
task/receipt is absent, while all prior rows are preserved. Do not replay or
remove the saved fixture records.

Root cause was an orphaned schema-3 `QDateEdit`: `editTask()` constructed it
as a visible child of the schema-4 dialog but did not add it to the schema-4
form layout. Qt therefore displayed the default date control at the dialog
origin, overlapping the Title label. Creation of the legacy checkbox/date
editor is now restricted to schema 3. A new focused Qt test verifies the
schema-4 dialog has only the laid-out allocation date editor, no overlap with
the Title field, and successfully persists a Project-owned task with its
initial Allocation. The focused test passed along with the `PersistentDesktopTests`
target build and `git diff --check`. No full regression suite was run.

The GUI session ended before H-01 completion. H-01 remains BLOCKED pending a
new owner-approved GUI launch; H-02–H-11 remain NOT RUN. Stage H remains
unaccepted and accepted Milestone 1.4 progress stays 65%.

### Current GUI terminology correction — 2026-12-17

The owner noted that the old navigation label **Inbox — independent tasks**
made one scope appear to be two different concepts. Current GUI terminology is
now **All tasks** (every Task) and **Independent tasks** (Tasks without a
Project or Objective owner). Independent ownership is not a separate Task
state or entity. The persistent tree and prototype navigation labels, selection
details, sample-task descriptions and relevant tests were updated. Current
acceptance instructions use the same names. Historical evidence and older
accepted milestone records retain their original wording.

Focused validation: `cmake --build build --parallel 2 --target TaskCompass
OrganizationDesktopTests PrototypeTests` passed. Qt test
`QT_QPA_PLATFORM=offscreen ./build/OrganizationDesktopTests
creationMenusAndArchivePreferences` passed, including assertions for both
navigation labels. `QT_QPA_PLATFORM=offscreen ./build/PrototypeTests
organizationalViewsReuseFixtureRows` exercised the view test successfully, but
this QtTest executable ran its full suite; two unrelated diagnostic subprocess
cases timed out (`diagnosticWithoutConnection` and
`diagnosticRejectsIncompleteConfiguration`). The relevant organizational-view
case passed. `git diff --check` passed. No database or GUI session was run for
this label change. Stage H acceptance remains pending; accepted Milestone 1.4
progress remains 65%.

### Owner-reported H-01 PASS and H-04 verification redistribution — 2026-12-17

The owner reports all 17 applicable H-01 Organization and capture checks passed: organizational navigation, owned/independent task creation, ownership defaults, initial Allocations, context menus, view placement, independent-task behavior and organizational counts. “Inbox” in the report refers to the same Independent tasks view, not a distinct concept. The check that multiple Allocations do not inflate organizational Task counts moved to H-04, where the multiple-commitment scenario exists. This is a test-sequence redistribution, not a failure or waiver. H-01 is PASS by owner report; H-02 is next and H-03–H-11 remain NOT RUN. Stage H remains pending and accepted Milestone 1.4 progress remains 65%.

### Owner-reported H-02 Deadline editing — 2026-12-17

The owner reports H-02 PASS for date-only deadlines, timed deadline default
mode (Fixed), saving/reopening midnight (00:00), changing the fixed date while
preserving time, title-only edits preserving deadline date/time/zone, disabling
time while retaining the date, and clearing the date and all deadline fields.
The owner clarified that both midnight (00:00) and the checklist's 09:30 value
were tested; the earlier recorded test-value deviation is superseded. No
corrective work is identified before H-03. H-01 and H-02 are PASS by owner
report; H-03 is next and
H-04–H-11 remain NOT RUN. Stage H remains pending; accepted Milestone 1.4
progress remains 65%.

### H-03 failure review and corrective implementation — 2026-12-17

**Owner report:** H-01 remains PASS and H-02 is PASS for all 16 reported checks. H-03 is FAIL because the deadline editor provided one combined editable time-zone field rather than separate Region and City selectors, offered no filter, and aborted when a key was pressed in the selector. H-04–H-11 were not run. H-03 remains failed pending a new owner-approved native GUI session; accepted Milestone 1.4 progress remains 65%.

**Interrupted-session reconciliation:** Preserved sessions `account-setup-20261217T065739Z-28483`, `...T070101Z-28704`, and `...T070126Z-28844` each have `GUI_SESSION_EXITED` status `-6`. Their stderr records `terminate called after throwing an instance of 'std::invalid_argument'` followed by `The IANA time zone is unavailable on this system.` Their pre/post row-only SHA-256 hashes match (`c018cdb2a932c47871e54a426c72783c9c50d02ccc4a09fcd30566d71cb0d21e`); the recorded crashes made no application-row changes. Preserve those runs unchanged.

The latest complete session, `account-setup-20261217T070242Z-28976`, exited 0, not by crash. Its sealed row-only before/after snapshots differ: semantic line comparison shows one existing Task (`def06736-3a1c-4b03-9bb2-f76484b097d0`) updated from revision 9 to 10 and one corresponding CommandRecord and LocalChange added; all other rows are preserved. The Task after-state has title `H-01 Independent Cute Task`, due date `2026-12-17`, time `03:15`, mode `fixed`, and zone `Asia/Kathmandu`. The audit/outbox operation is `895aca89-e392-4296-842d-59212341211d`. This saved change is preserved; it is not attributed to a specific intended H-03 action without owner confirmation, and it must not be replayed, reverted, or cleaned up. The session was after the three recorded crashes and does not alter their no-write conclusion.

**Crash root cause:** The old editable `QComboBox` exposed its mutable text as a zone identifier and connected `currentTextChanged` directly to `updatePreview()`. That slot performed only syntactic IANA-name validation before calling `resolveLocalTime`; a partially typed but syntactically permitted identifier could be unavailable to Qt's system time-zone database. `QtTimeZoneRules` then threw the exact `std::invalid_argument` recorded above. The exception escaped the synchronous Qt signal handler and terminated the process (`-6`). Thus the crash was an uncaught exception on the key-typing path, not evidence of a stale pointer. The prior implementation's editable combo/completer also failed the approved separate Region/City design and had no explicit filter widget.

**Correction:** `DeadlineEditDialog` now has separate non-editable Region and City controls. City options depend on Region and preserve the full IANA ID in item data. A city filter searches city labels and full identifiers without changing the selected zone or deadline. Selecting a different Region alone does not alter the selected identifier; saving requires a City choice. Existing fixed zones initialize both controls from the saved complete identifier. Date-specific offset, gap and fold feedback continue to use the full identifier. Time-zone rule exceptions in preview are caught and shown in the dialog instead of escaping through Qt signal delivery. The fixed/floating model and persistence semantics are unchanged.

**Focused validation:** Built `TaskCompass` and `PersistentDesktopTests` with `cmake --build build --parallel 2 --target TaskCompass PersistentDesktopTests` (PASS). `QT_QPA_PLATFORM=offscreen ./build/PersistentDesktopTests deadlineEditorExplainsDstGapAndCapturesFloatingTime` passed, preserving focused gap/fold/floating coverage. `QT_QPA_PLATFORM=offscreen ./build/PersistentDesktopTests deadlineZoneSelectorsFilterKeyboardSafelyAndPreserveIdentity` passed, covering non-editable Region/City controls, dependent city choices, keyboard navigation and typing/filtering, saved IANA identity restoration, filter-only deadline preservation, Kathmandu's date-specific UTC+05:45 feedback, and selection of the complete `Asia/Kathmandu` identifier. `git diff --check` passed. No native database access, GUI launch or live write was performed for this correction.

`QT_QPA_PLATFORM=offscreen ./build/PersistentDesktopTests deadlinePreviewContainsUnavailableZoneRuleErrors` also passed. Its injected time-zone-rule exception is contained in the dialog feedback, verifying that rule failures cannot escape the preview signal path and terminate the application.

**Next checkpoint:** H-03 requires a new native GUI launch on the existing authorized port 34142 fixture, after a fresh pre-session backup/checkpoint. Continue only H-03; do not repeat H-01/H-02, do not undo the preserved Task edit, and stop on any unexpected result. The launch can update DatasetPlanning when changing the dataset calendar zone and can write the tested Task deadline through its CommandRecord/LocalChange path. No account, grant, password, migration, restore, fixture replacement, or cleanup operation is included. Separate approval is requested before that GUI launch.

### H-03 corrective findings D04–D07 and offline corrections — 2026-12-17

**Owner-reported result and status:** H-01 remains PASS (17/17) and H-02
remains PASS (16/16). H-03 remains FAIL; the owner intentionally stopped
before floating-time verification because fixed-time behavior was incorrect.
The owner observed (D04) no date-specific DST-state indication and (D05) a
deadline time-zone change that retained the wall-clock values and changed the
fixed instant. The required conversion example is Dec 20, 2026 11:30 PM
`America/Denver` to Dec 21, 2026 1:30 AM `America/New_York`, preserving the
instant. No separate result is recorded for the requested Denver gap/fold,
Kathmandu, 12/24, or minute-storage observations; they remain NOT RECORDED.
All H-04–H-11 remain NOT RUN. H-03 is not accepted and accepted Milestone 1.4
progress remains 65%.

**Preserved latest-session evidence:** The evidence directory
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261217T073231Z-32599`
contains hashed before/after schema and row-only snapshots. The row-only
SHA-256 files match their corresponding SQL snapshots:

- Before rows: `85487e2473a0346e341f5bcef6770f0fde024dfb9ddd53bf8ad66c784420967b`.
- After rows: `9d1396b263f69902313324cac85fc73a1076bc9684405756bd8539e227a4caf9`.
- Semantic line comparison shows four added CommandRecord rows, four added
  LocalChange rows, and one existing Task update (Task
  `def06736-3a1c-4b03-9bb2-f76484b097d0`, revision 10 to 14). No rows were
  added or removed; all other serialized row lines compare unchanged. The
  resulting Task deadline is `2027-11-07 08:30:00.000` fixed in
  `America/Denver`. Preserve this saved user data and its four receipts; do not
  undo, replay or clean it up. This row evidence does not identify which
  individual GUI interaction produced each receipt.

**Architecture review:** R02.1 stores one authoritative fixed UTC date/time
and the original IANA zone; the editor can preserve and convert the displayed
local values without a migration, additional persisted representation or
schema change. Dataset calendar-zone changes are separate: they continue to
change the calendar display only, leaving the stored fixed instant and its own
zone untouched. D06 uses the already implemented per-user
`UserPreference` application scope (`taskcompass`) and does not require a
machine-local setting or migration. The default is 12-hour display; an
application-scoped preference selects 24-hour display across devices sharing
the stable application-user identity. D07 applies minute precision only to
deadline time entry, display, ordering and overdue resolution. Explicitly
entered times are truncated toward the start of the minute. Existing
higher-precision deadline fields remain stored until explicitly edited; their
deadline comparisons resolve to the containing minute. No bulk database write
is performed. Non-deadline system, revision and work-history timestamps are
not passed through deadline precision normalization.

**Root causes:** D04 was a presentation omission: feedback showed only the
total offset and did not expose Qt's date-specific daylight-saving state. D05
was a conversion-state defect: choosing a new City replaced the zone ID, while
Save interpreted the unchanged displayed local date/time in that new zone and
therefore calculated a different instant. D06 was not connected to the
existing shared preference repository; only dataset planning was loaded by
the persistent controller. D07 exposed `HH:mm:ss.zzz` in the editor and
formatted the full stored time, while fixed/floating resolution used hidden
seconds and milliseconds in sorting and overdue comparisons.

**Corrections implemented:**

- Fixed-zone feedback now includes the complete selected IANA identifier,
  date-specific UTC offset and whether DST is in effect. It updates when the
  date, time, zone or fold occurrence changes. Fold feedback identifies the
  selected first/second occurrence and both corresponding offsets/states.
- An established fixed deadline tracks its authoritative instant. Changing
  its selected deadline zone converts the date and time shown by the controls
  from that instant, including midnight rollover, and saves the same instant
  with the new original zone. A new timed deadline continues to use its
  selected local wall time when its initial zone is chosen. Local date/time
  edits resolve a new fixed instant. Existing saved fold occurrence is
  restored on reopen.
- The deadline editor defaults to 12-hour `h:mm AP`; View → Use 24-hour time
  toggles `HH:mm`. The choice is revision-saved and loaded through the existing
  per-user application preference scope and applied to deadline editing,
  summaries and Task deadline displays. It does not change instants.
- Deadline entry/display hides seconds and milliseconds. Explicit fixed or
  floating time edits and newly entered fixed deadlines truncate seconds and
  milliseconds to zero. Untouched legacy fixed deadline instants survive
  opening/saving or zone conversion exactly. Domain deadline resolution uses
  the containing minute for displayed deadline time, sorting, and overdue
  comparison, without rewriting the stored Task. Date-only/no-time remains
  distinct from midnight. General timestamps retain their full precision.
- The prior separate Region/City, dependent City list, filtering and safe
  keyboard-input corrections remain in place. Rule lookup errors are caught
  in the preview and shown rather than escaping a Qt signal handler.

**Focused verification performed (offline):**

`cmake --build build --parallel 2 --target PersistentDesktopTests CalendarTests TaskCompass`
passed. `./build/CalendarTests` passed, including legacy sub-minute stored
deadlines preserving their stored values while resolving to minute-level
comparison values, and explicit fixed deadline construction truncating to
the minute. The following focused QtTest cases each passed with the listed
command pattern `QT_QPA_PLATFORM=offscreen ./build/PersistentDesktopTests
<case>`:

- `fixedDeadlineZoneConversionPreservesInstantAcrossMidnight` — Denver to New
  York date rollover and identical UTC instant.
- `deadlinePreviewReportsDateSpecificDstAndFoldOffsets` — Denver summer DST,
  fixed spring gap rejection, 2027 fold offsets/statuses, saving the second
  occurrence and restoring it on reopen.
- `deadlineUsesSharedDisplayPreferenceAndMinutePrecision` — 12/24 display,
  AM/PM midnight/noon, Kathmandu UTC+05:45, explicit second/millisecond
  truncation, legacy fixed instant preservation, date-only unset time.
- `deadlineEditorExplainsDstGapAndCapturesFloatingTime` — fixed gap/fold and
  floating capture; floating wall-clock date/time stays the same across
  dataset-zone changes, and explicit floating time input truncates.
- `deadlineZoneSelectorsFilterKeyboardSafelyAndPreserveIdentity` — Region and
  City, keyboard/filter behavior and no deadline mutation from filter-only
  edits.
- `deadlinePreviewContainsUnavailableZoneRuleErrors` — rule failure is shown
  safely.
- `timeDisplayPreferencePersistsInSharedApplicationScope` — application-scope
  per-user setting, revision save, and reload.
- `schema4ModelUsesAllocationIdentityAndTaskState` — 12/24 Task deadline
  display and dataset-zone conversion while preserving the stored deadline
  instant and selected IANA zone; non-deadline timestamp milliseconds remain.

`git diff --check` passed. No database access, fixture operation, account
change, native GUI launch, migration or live write was performed during these
corrections.

**Current per-check status:** Offline source tests for Region/City, filtering,
keyboard safety, date-specific offset/DST indication, fixed gap, both fold
occurrences, Kathmandu offset, fixed-zone conversion, dataset-zone conversion,
floating wall-time resolution, 12/24 display, minute precision and shared
preference persistence pass. The owner-reported GUI results D04 and D05 remain
failures from the prior build and require fresh interactive verification after
the correction. No new GUI result is claimed. Floating acceptance remains
unrun until fixed behavior passes. Historical GUI failures and the four
preserved user edits remain intact.

### H-03 next approval checkpoint

**Approval Requested — one fresh Linux GUI session, H-03 only.** Proposed
operator command:

`python3 scripts/phase14/stage-h/linux-acceptance.py --launch-gui --remember-credentials`

The runner will rebuild the current application, verify the already-authorized
isolated Linux fixture on `127.0.0.1:34142` / schema
`taskcompass_phase14_test`, reuse the protected existing credentials, create a
new evidence directory, capture/hash before and after row-only snapshots, set
the H-11 start evaluation clock, and launch one GUI instance. It will not
recreate the fixture, change accounts/grants/passwords, restore, migrate or
clean data. Expected writes are limited to user-performed H-03 Task deadline
edits and their existing CommandRecord/LocalChange records; changing Calendar
Preferences can update DatasetPlanning and trigger the already-authorized
automatic Missed reconciliation. Preserve all resulting records and journals.
Stop and retain evidence on any failed/uncertain check; do not replay or
repair. Test fixed DST/offset/conversion/precision behavior first. Only if all
fixed checks pass, continue with the listed floating behavior. H-04 remains
blocked until H-03 passes and is separately reported.

### H-03 corrective review addendum — 2026-12-17

The final focused review added the R02.3 recent-zone control to the deadline
editor, backed by existing local desktop settings. It is enabled only for
fixed timed deadlines, offers only valid IANA identifiers from the recent
list, and restores the dependent Region and City when selected. The list is
bounded to eight most-recently used zones. The selected complete IANA ID
continues to be saved on the deadline. The shared 12/24-hour setting remains
in the database-backed per-user application preference scope; recent-zone
history is a local convenience and is not synced.

The final precision review also covered an untouched legacy deadline whose
stored time includes seconds and milliseconds. Opening and saving it without
editing its time, changing only its date, and converting its zone preserve the
stored sub-minute components. An explicit time edit or a newly entered time
truncates toward the minute. Sorting, display and overdue comparisons use
minute precision. This avoids bulk rewriting existing deadline values while
keeping the approved minute-level behavior.

After these additions, the focused build
`cmake --build build --parallel 2 --target PersistentDesktopTests CalendarTests QtTimeZoneRulesTests TaskCompass`
passed. `./scripts/environment-report.sh` passed and recorded
`build/validation-notes/environment-2026-12-17T171207.062257_0000-8d309909.json`
(CentOS Stream 9, Qt Widgets 6.10.3; database server not queried). The final
run passed `./build/CalendarTests`, `./build/QtTimeZoneRulesTests`, and these
offscreen Qt tests:

- `deadlineZoneSelectorsFilterKeyboardSafelyAndPreserveIdentity`
- `recentDeadlineZoneRestoresDependentRegionAndCity`
- `deadlinePreviewReportsDateSpecificDstAndFoldOffsets`
- `fixedDeadlineZoneConversionPreservesInstantAcrossMidnight`
- `deadlineUsesSharedDisplayPreferenceAndMinutePrecision`
- `deadlineEditorExplainsDstGapAndCapturesFloatingTime`
- `deadlinePreviewContainsUnavailableZoneRuleErrors`
- `timeDisplayPreferencePersistsInSharedApplicationScope`
- `schema4ModelUsesAllocationIdentityAndTaskState`

Each command returned exit 0; every selected QtTest case passed.
`git diff --check` is part of final package review. The test for selecting a
zone on a new deadline confirms the entered wall time is interpreted in that
zone; changing an established fixed deadline converts from the prior instant.
The date-only edit test confirms legacy sub-minute preservation; an explicit
time edit test confirms truncation.

No GUI was launched and no database, account, credential or fixture operation
was performed. These tests establish correction logic, not owner-visible GUI
acceptance. H-03 remains FAIL pending a separately approved Linux GUI session.
Fixed-time checks must pass before floating checks begin; H-04 remains blocked.

### H-03 GUI approval attempt stopped at readiness — 2026-12-17

The owner approved one fresh H-03 Linux GUI session. The exact approved command
was run once:

`python3 scripts/phase14/stage-h/linux-acceptance.py --launch-gui --remember-credentials`

It exited 1 before launch. The runner reported:

`Stage H acceptance stopped: Fixture process/listener state is ambiguous; preserve evidence and stop: Listener state for port 34142 is indeterminate (ss exit 0): Cannot open netlink socket: Operation not permitted`

This is an environment permission limitation while inspecting listener state,
not evidence that MariaDB is stopped or that the fixture is defective. The
readiness adapter failed closed. No GUI, database client, account/grant/password
operation, application-data write, restart, marker change, restore or cleanup
was performed in this attempt. No new script-generated run directory was
reported. A local record of the exact command and output is preserved at
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/h03-preflight-20261217T231940Z/readiness-failure.txt`.
Earlier account-setup evidence and H-01/H-02 results remain untouched. Do not
rerun the GUI command or infer that readiness permits a second MariaDB start.
Any retry requires a narrowly scoped readiness/recovery review and a new owner
approval if it requires native operations. H-03 remains FAIL; H-04 remains
NOT RUN; accepted Milestone 1.4 progress remains 65%.

### H-03 Calendar Preferences retest and revision-transition defect — 2026-12-18

The prior GUI session was approved and launched after the restricted netlink
preflight was retried with host-level listener access. Its evidence remains at
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261217T232248Z-19064`.
The before/after snapshots show DatasetPlanning remained
`America/Denver`, revision 1. Therefore that run did not test New York
conversion. The task itself held the intended Denver-local Dec 20, 2026
11:30 PM instant (stored as Dec 21 06:30 UTC) with its deadline zone
`America/Denver`.

A focused retest is preserved at
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261218T051337Z-279169`.
The owner selected New York in View → Calendar Preferences, but the dialog
reported: “Planning update has an invalid expected revision transition. Use
View → Reload after resolving the problem.” Per the stop rule, no Reload or
retry was performed. Both row snapshot checksums validated; each had 137 SQL
insert lines and their semantic line sets were identical. DatasetPlanning
remained `America/Denver`, revision 1. Thus the update was rejected before
persistence and no partial update occurred. The runner exited 0 after the
application closed; that is not a PASS for the GUI check. All other records
and the saved deadline remain preserved.

**Root cause:** `CalendarPreferencesDialog::value()` returns edited planning
fields with the original revision. The production window passed that unchanged
revision to `PreferenceService::savePlanning`, whose contract requires
`value.localRevision == expectedRevision + 1`. The service rejected the
invalid transition safely. Existing controller tests advanced the revision
themselves and did not cover the desktop dialog-to-controller path.

**Correction:** `PersistentTaskWindow::editCalendarPreferences()` now advances
the planning revision exactly once from the current value, sets `updatedAt` to
the greater of the prior timestamp and current epoch milliseconds, guards an
invalid or exhausted revision, then submits the update with the captured
expected revision. Repository optimistic revision checks remain authoritative.
No schema, migration, account, grant or credential change is involved.

**Focused validation:** The application and `PersistentDesktopTests` rebuilt
successfully. `QT_QPA_PLATFORM=offscreen
./build/PersistentDesktopTests calendarPreferencesWindowAdvancesPlanningRevision`
passed. It drives the production View → Calendar Preferences action, chooses
`America/New_York`, clicks Save, and verifies the in-memory shared planning
repository contains New York at revision 2. Native verification of corrected
UI persistence and resulting deadline display remains outstanding. The
acceptance checklist now requires choosing the exact zone suggestion and
reopening the dialog to verify persistence before judging the Deadline column.
The previous failed attempt and all evidence remain unchanged.

The owner requested a retest. The next focused GUI run should update only
DatasetPlanning from the current recorded revision and verify the saved zone
plus unchanged fixed deadline instant/display. Do not edit the deadline. If
the dialog reports a revision error or the value does not persist, stop and
preserve the new evidence.

### H-03 focused Calendar Preferences retest and Deadline-column presentation — 2026-12-18

After the revision-transition correction, the owner-requested focused GUI
retest completed in
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261218T053025Z-292198`.
The owner reports that the New York preference persisted and the Deadline
column showed the converted effective time as expected, with one presentation
complaint: the column still appended `America/Denver`, which appeared to
contradict the New York effective time. The row-only snapshots confirm the
dataset-zone change was the only row change: DatasetPlanning advanced from
`America/Denver` revision 1 to `America/New_York` revision 2; 137 SQL row
statements were present before and after, with one removed old planning row
and one inserted new planning row. Before and after snapshot checksums
verified (`cbbc8c65fe9135e66692e8eb5a9be7968ba65d45d661a241ff56a8709775351d`
and `f906e8ffa11b3663c370bddf75583a59e32f5c878f999c3647cb1117cb0040c2`).
The Task row was unchanged. The owner did not report any deadline edit in this
retest. Preserve both earlier rejected-save evidence and this successful
planning-update evidence.

**Presentation correction:** The Task list Deadline column now displays the
effective local date and time in the dataset calendar zone and keeps only the
`(fixed)` mode marker; it no longer appends the deadline's own IANA zone. The
deadline's selected zone remains available in the deadline editor summary and
selector. The mode marker does not change stored semantics or the effective
time. This is a display-only correction.

**Focused validation:** `cmake --build build --parallel 2 --target
PersistentDesktopTests TaskCompass` passed, as did
`QT_QPA_PLATFORM=offscreen ./build/PersistentDesktopTests
schema4ModelUsesAllocationIdentityAndTaskState`. The test now uses a fixed
deadline whose own zone is `America/Denver` while the dataset zone differs,
verifies the table shows the effective time without any IANA suffix in both
12- and 24-hour formats, and confirms the saved instant/zone remain unchanged
when the dataset zone changes. `git diff --check` passed. This is offline
validation only; the corrected no-suffix GUI display has not yet received
owner-visible verification. H-03 remains incomplete until its remaining
interactive checks are reconciled; H-04 remains NOT RUN and accepted Milestone
1.4 progress stays 65%.

`./scripts/environment-report.sh` passed and recorded
`build/validation-notes/environment-2026-12-18T053821.215334_0000-421d3c14.json`
(CentOS Stream 9, Qt Widgets 6.10.3; database server not queried).

**Approval Requested — one fresh Linux GUI check of the display-only fix.**
Use the existing verified fixture, runtime account and protected credentials
through the numbered Stage H runner, with its fresh pre-session backup and
before/after row snapshot. Do not edit the deadline or change Calendar
Preferences; expected database row delta is zero. Verify the effective time
remains **Dec 21, 2026, 1:30 AM** for the New York dataset zone, while the
Deadline column has no `America/Denver` suffix. Close the application to
finalize evidence. On any discrepancy, stop and preserve evidence without
retry, reload, repair or cleanup.

**Approved display-check execution — 2026-12-18:** The owner approved and the
runner completed one session in
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261218T054014Z-299960`.
The runner exited 0 after the application closed. Both before/after row
snapshot checksums validate; each contains 137 row statements and the semantic
row sets are identical (zero added or removed lines). DatasetPlanning remains
`America/New_York`, revision 2. No application-data changes occurred. The
owner reports that the effective time was correct and the zone suffix was
gone. Record the focused no-suffix Deadline-column check as PASS. This does
not mark the remaining H-03 checks PASS.

### H-03 shared 24-hour preference grant correction — 2026-12-18

**Owner report and diagnosis:** During the active approved H-03 GUI session,
the owner selected **View → Use 24-hour time** and received “Atomic preference
write lost its expected revision.” The preserved session evidence is
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261218T054539Z-304112`.
Its verified grant record showed SELECT-only access to `UserPreference`; its
after-snapshot contained no preference row, so this toggle was not saved. The
same session contained other user-performed H-03 Task, CommandRecord,
LocalChange and DatasetPlanning updates; those are preserved and were not
replayed or reverted.

The repository used one condition for both SQL execution failure and a
successful write affecting zero rows. That masked the denied INSERT as a
revision conflict. The SQL failure path now reports a redacted database error
code separately, while the zero-row path retains the stale-revision message.
The Stage H account runner's exact grant plan now includes SELECT, INSERT and
UPDATE on `UserPreference` for the shared time-display preference. Its guarded
grant-only operation checks the exact old grant set, fixture identity and
existing protected app/reader credentials; journals before the single GRANT;
verifies exact resulting grants and runtime authentication; compares row-only
snapshots; and blocks replay after any uncertain write.

**Focused validation:** `python3 tests/StageHLinuxAcceptanceTests.py` passed
(18 tests); Python byte compilation and `git diff --check` passed. The first
native invocation stopped before fixture access because sandbox netlink
inspection was indeterminate. The next invocation stopped before recording
`STARTED` and before executing GRANT because the new evidence writer indexed a
reader identity dictionary as a list. Both failures are preserved; neither
changed grants or application rows. After correcting the pre-write evidence
format, the approved command
`python3 scripts/phase14/stage-h/linux-acceptance.py --add-time-display-preference-write-grants`
completed successfully under host-level readiness inspection. PASS evidence:
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/time-display-preference-grants-20261218T061451Z-326574`.
It verified only the new `INSERT, UPDATE` privileges in addition to the prior
SELECT grant, successful app authentication, and identical before/after row
snapshot hashes
`2e87ef5607639c36cdb0ccf0dd40b8747534338fc9bf3d68d46e69a877f768bf`
(119902 bytes). The first pre-write partial evidence directory and earlier
GUI failure remain preserved. No password, account identity or other grant was
changed.

**Current acceptance:** H-01 PASS and H-02 PASS remain preserved. The
no-suffix Deadline-column display subcheck remains owner-reported PASS. The
24-hour preference write and its 12/24-hour display checks are NOT RUN/PENDING
GUI retest; no preference row was created by the failed attempt. The GUI
session ended after its after-snapshot was captured. Continue H-03 in a fresh
acceptance session on the same port 34142 fixture, using the updated build and
protected credentials. Do not replay any earlier Task or Calendar Preferences
changes, and do not run H-04 until H-03 is accepted. Accepted Milestone 1.4
progress remains 65%.

### H-03 owner-reported corrective acceptance results and H-04 preparation — 2026-12-18

**Superseding current status:** The owner reports the corrective H-03 GUI
session completed **68/68 PASS, 0 FAIL, 0 BLOCKED, 0 NOT RUN**. This
supersedes the preceding note that the 24-hour preference check was pending:
the owner completed the 12/24-hour preference checks after the approved
UserPreference grant correction. H-03 is recorded as owner-reported PASS;
H-01 and H-02 remain previously accepted PASS. H-04–H-11 remain NOT RUN.
Accepted Milestone 1.4 progress remains 65%; Stage H is not formally accepted.

The owner-reported H-03 results cover separate Region/City controls, dependent
city choices, filtering, keyboard safety, zone restoration, date-dependent
offset/DST indication, fixed DST gap/fold handling, Kathmandu's fractional
offset, recent-zone restoration, fixed-instant conversion across deadline
zones and dataset-calendar-zone changes, 12/24-hour preference persistence,
minute precision, noon/midnight, floating wall-clock preservation and
floating gap/fold behavior. No observations or blockers were reported. Do not
repeat the accepted H-01/H-02 or these H-03 checks unless a demonstrated
regression requires targeted verification.

The owner-reported checklist arrived while the application runner session
`account-setup-20261218T061823Z-329428` was still running. The owner then
closed the application normally; its process exited and the runner finalized
the after-snapshot. Preserve the resulting session evidence. The owner report
is not replaced by a claim of agent-observed GUI behavior.

**H-04 prepared, not started:** The acceptance checklist now tests the D-08
user-visible reuse path with an existing Unallocated row: move/reuse it across
Contexts, schedule it, then add a second explicitly requested dated commitment;
verify duplicate rejection, Task-level title propagation, allocation-level
priority isolation, and an unchanged organizational Task count despite two
Allocations. The focused automated `AllocationCreateCommandTests` and
`CommandServiceTests` cover deterministic matching-context, contextless and
other-context selection order, which cannot be freshly constructed as multiple
Unallocated rows through ordinary Add Allocation actions. The revised manual
sequence is in `docs/phase1.4/AcceptanceHLinux.md`. This documentation update
does not mark H-04 PASS or authorize new testing. H-04 may continue in a new
session on the same approved isolated port 34142 fixture. No H-01/H-02 rerun is
needed. The runner exited 0 and finalized its after-snapshot at
`build-phase14-native-resume.H0VIHFwa/stage-h/evidence/account-setup-20261218T061823Z-329428`.
Both raw snapshot hashes validate. There were 103 row statements before and
120 after: 8 CommandRecord inserts, 8 LocalChange inserts, 1 UserPreference
insert, and one changed Task and DatasetPlanning row; no Task was added or
removed. The saved `timeDisplayFormat.v1` value is `12-hour`, revision 8, which
matches the owner's report that the preferred display was restored. The
before/after snapshot SHA-256 values are
`2e87ef5607639c36cdb0ccf0dd40b8747534338fc9bf3d68d46e69a877f768bf` and
`1e3de7f1ff6ed6e45a4d673ae26f80c6df62982f8c91ac9e5310d270ba747476`.

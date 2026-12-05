<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Phase 1.4 — Dates, Scheduling, Filtering and Task Presentation

## Current status

**Stage A formally accepted. Accepted weighted progress is 3%.** Stage B is
implemented and passed its focused Linux verification. Its 9% remains
separate from accepted progress. Stages C–L are NOT RUN. The approved design
is frozen in the [specification](../phase1.4/Specification.md) and
[schema 4 contract](../phase1.4/Migration.md). Authorization covers Stage B
source and offline checks. The [automated matrix](../phase1.4/Verification.md)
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
| B | 9% | R01–R02, R03.3–R03.4. Shared calendar, deadline and effective date/time calculations | Deterministic T01/T02/T03 | Implemented, focused Linux PASS |
| C | 13% | R03, R06.3, R07 persistence, R12. Schema 4, 004, manifests, diagrams and isolated migration fixtures | T03/T12/T13, Linux and Windows native MariaDB, schema acceptance | NOT RUN |
| D | 10% | R03. Allocation domain, persistence, workspace, initial creation and invariants on B/C | Focused T03 | NOT RUN |
| E | 17% | R02.3, R04–R06 on D. E1 management, E2 rescheduling, E3 Done for Now, E4 completion/reopening, E5 Missed, E6 undo/redo, E7 transaction safety | Focused then broad core T02–T06, Linux and Windows, lifecycle acceptance | NOT RUN |
| F | 8% | R07 on C. Users, scopes, repositories, planning, revisions and authoritative import | Focused T07 | NOT RUN |
| G | 5% | R08 on B/D/E/F. Shared workload and capacity service | Focused T08 | NOT RUN |
| H | 10% | R01–R05, R07, R09 on core and preferences. Unified model, editors and actions | Desktop automation, Linux H-01–H-10, core desktop acceptance | NOT RUN |
| I | 8% | R10 on H. Date and other filters, typed/grouped sort and manual movement | Focused T10; manual at J | NOT RUN |
| J | 7% | R07, R08, R11 on G/H/I. Layout, appearance and workload summary | Desktop regression T07–T11 and J-01–J-12 on Linux and Windows, desktop acceptance | NOT RUN |
| K | 7% | All requirements, including native integrated checks, cross-device preferences, isolated migration and recovery | Full applicable native regression, K-01–K-10 both platforms, recovery, formal acceptance | NOT RUN |
| L | 3% | R12.6 and applicable preservation/persistence after K | Per-target protected approvals, verified migration/restore/smoke, L-01–L-06 both platforms, final acceptance | NOT RUN |
| **Total** | **100%** | Accepted stage weights alone advance acceptance progress | | **3% accepted** |

## Decision register

| ID | Repository baseline or open case | Approved direction and next review |
| --- | --- | --- |
| D-01 | Task/TaskContext hold context, priority, manual rank. The desktop derives Allocated from a due date; earlier model/roadmap mention PlanningPeriod and different ordering. | Approved supersession R03/R10. Move authority to Allocation and keep one unified model. No PlanningPeriod dependency. Update schema gates in C/D/H. |
| D-02 | Schema 3 Done for Today clears consumable dates or advances repeatable dates and writes audit only. It can be a no-op. WorkspaceCodec persists scheduledOn date/zone/capturedAt, changed fields, and compensation/reapply links; no disposition table. | R04/R05 supersede ongoing behavior. At C review applicability under undo/redo, subsequent date edits, no-op actions and differing captured/dataset zones. No-op clicks have no durable evidence. If source evidence cannot establish state, request a migration policy rather than infer it from dueDate or synthesize work. |
| D-03 | Calendar zone is device-local QSettings, with system-zone fallback. Schema 3 has no portable authoritative zone, stable user or shared preferences. | Establish approved authoritative zone/input and deterministic migration day for C/L before transformation. Resolve missing/conflicting settings explicitly. F defines scoped preferences and opt-in import. No automatic first-device overwrite. |
| D-04 | Native Qt baseline differs by platform and existing TaskCore has no Qt link. Current CMake requires Qt 6.2, while the build uses newer packages. | B must choose a compatible UI-independent zone boundary and verify DST rules with supported versions. Obtain approval before a material dependency or minimum-version change. |
| D-05 | Current journal/shape logic and workspace codecs are version-specific, and existing 003 execution has isolated-target guards. | C extends reviewed paths for 004 and keeps 001–003 intact. Verify both version refusals and SQL enforcement, design constraint-safe patch sequencing for validated whole-state changes and preserve legacy receipts. Existing guarded operators confer no authority for 004. |
| D-06 | Missed history edge cases lack a schema 3 precedent, including whether previously resolved or later removed commitments qualify during offline catch-up and how command-induced transitions interact with newer automatic revisions. | E5/E6 must review exact historical transition/undo preconditions before coding. Ask for clarification if the approved lifecycle and evidence leave an ambiguous outcome. Never reverse resolved history automatically. |
| D-07 | Existing storage has no completed allocation source or frozen planning dates for legacy rows. The current work model also reserves one live quick marker per task/day. | C must design a deterministic representative using available evidence, allow unknown dates without inventing events and preserve legacy records. E must support work per selected allocation without treating a legacy quick-marker rule as a limit on distinct allocation actions. |
| D-08 | Some approved rules require precise implementation decisions, including how an eligible replacement is distinguished from a duplicate, and how historical explicit/implicit workload classification survives when a planned date is absent. | Resolve against R03–R05/R08 in C/E/G. Keep resolved history, reject conflicting duplicates and record any owner clarification where the source and approved design leave ambiguity. |

These items identify superseded behavior and later-stage decisions. Stage A
makes no schema, lifecycle or architecture deviation. The dated acceptance entry below authorizes Stage B. Unresolved migration policy and lifecycle edges are
review gates for their dependent stages.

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

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Phase 1.3 — Everyday task management

**Current status — Phase 1.3, Stages A–G, was formally accepted by the owner on 2026-12-04 on Linux and native Windows MSYS2 UCRT64.** See the [formal acceptance record](#2026-12-04--formal-phase-13-acceptance).
The owner approved the Stage A recommended defaults and authorized only Stage B
source and database-free validation. See the [Stage B record](#stage-b-contexts-and-shared-persistence).
See the [native Windows result](#2026-11-23-native-windows-stage-b-result).
The owner authorized Stage C source work. See the [Stage C record](#stage-c-task-priorities-and-persistent-order).
See the [Stage C native Windows result](#2026-11-23-native-windows-stage-c-result).
The owner authorized Stage D source work. See the [Stage D review](#stage-d-grouped-task-reordering).
See the [Stage D interactive checkpoints](#stage-d-interactive-checkpoints-linux-and-windows).
The owner authorized Stage E source and offline validation. See the [Stage E record](#stage-e-daily-work-and-disposition).
See the [Stage F record](#stage-f-integration-and-regression-validation). Stage G and every database execution require separate explicit authorization.

## Baseline and authorization

The inspected branch is `jb_20261122_ms1p3`, tracking the same remote branch.
The initial worktree was clean at `7849827ae7f42fa0979364a3619b793f3a346782`.
[Phase 1.1](Phase1.1.md) was accepted on 2026-11-14.
[Phase 1.2](Phase1.2.md) was accepted on Linux and Windows on 2026-11-22
following B7.1–B7.9 and [B7.10 reconciliation](../Phase1.2B710.md).
E1 accepts the protected task's `updatedAt`, `localRevision` and `objectiveId`
variance. The original checkpoint remains **FAILED and unsealed**. E2 accepts
functional Linux restart persistence. The historical before/after byte
comparison remains **NOT CAPTURED**. Preserve both exceptions, existing
databases and accounts, restored databases, backups and all historical artifacts.
The recorded platforms are CentOS Stream 9 with MariaDB 10.5.29 and native
Windows MSYS2 UCRT64 with MariaDB 13.0.2. These are historical owner results.

### Requirements and discrepancies

- [Requirements](../Requirements.md), [Interactions](../Interactions.md),
  [Data model](../DataModel.md) and [Roadmap](../Roadmap.md) establish optional
  primary task context, user-defined context order with No context last,
  positive numeric task priorities defaulting to 5, hidden persistent manual
  ordering, and atomic previewed single-task moves. Contexts do not own tasks.
- Context archive preserves assignments and order. Default grouping treats
  archived assignments as unassigned. Delete requires impact confirmation and
  tombstones context and live assignments together. Safe undo restores the same
  IDs. No seeded contexts, synthetic database context, or arbitrary priority cap.
- Worked Today reflects work history. Done for Today and Resume Today are
  independent daily intent. Completion changes lifecycle and records completion
  history without asserting progress. Daily intent requires no scheduled date.
- Preserve existing organizational ownership, views, task workflows, and the
  in-memory prototype. Defer due and scheduled dates, allocations, calendar
  week-start and planning horizons, recurrence, secondary contexts, per-day
  manual overrides, sync/mobile and durable reconstruction of the undo stack.
- README still describes Phase 1.2 source review and pending platform validation.
  The final milestone and B7.10 acceptance govern. README's “derived context”
  refers to organizational ancestry. A primary user-defined Context is a separate
  relation. Propose clarifying both points in a later authorized README update.
- Interaction examples that close/reopen allocations describe behavior once
  allocations exist. Schema 2 has none, and the data model explicitly defers
  integration to 1.4. Phase 1.1 completion history lives in CommandRecord.
  Propose retaining that evidence and writing completion WorkEntry rows only for
  commands issued in schema 3. Do not invent dates or fabricate legacy sessions.
- Current persistent task table sorts by column 0 (title) on startup and provides
  search, owner, archive and completion filtering. Grouped manual ordering is a
  new approved behavior. Keep title sorting available. No conflict found between
  the requested drag rules and their approved repository counterparts. The
  treatment of hidden rows and collapsed headers needs the explicit policy below.

## Existing architecture and proposed extension

[Architecture](../Architecture.md), [build configuration](../../CMakeLists.txt)
and source separate standard C++20 domain/application from Qt Widgets and Qt SQL.
The persistent executable uses
[CommandService](../../src/application/CommandService.cpp),
[WorkspaceRepository](../../src/application/WorkspaceRepository.h),
[MariaDbWorkspaceRepository](../../src/infrastructure/storage/MariaDbWorkspaceRepository.cpp)
and [WorkspaceCodec](../../src/infrastructure/storage/WorkspaceCodec.cpp).
The legacy TaskService/TaskRepository path supports earlier tests and schema 1.
The production path uses a coherent workspace read, a database-scoped advisory
mutation lease, pure command preparation, one target CAS write and immutable
CommandRecord/LocalChange writes in a transaction. The chronological undo stack is
session-local. Inverse commands validate revisions and write compensating history.
The persistent controller reloads committed data and handles uncertain commits.
The table model and filter proxy currently expose flat task rows alongside a
separate organizational tree.

Extend the existing workspace pipeline and session rather than creating a second
command path. Extend workspace snapshots with context, assignment and current-day
projections. Load work history on demand by task/date with indexed access. Any
split read used to present a consistent view must share a coherent transaction.
Keep rank arithmetic, effective grouping, command and dependency validation in
standard C++. Widgets provide accessible intent and presentation. Qt SQL owns
mapping, locking and atomic persistence. The existing snapshot-wide revisions
are useful for Phase 1.2 commands. Use narrowly scoped topology preconditions for
Phase 1.3 and keep existing safeguards for organizational operations.

## Proposed canonical ranks and context behavior

Use variable-length exact dyadic fractions in (0,1). Encode binary fractional
digits as ASCII `0` and `1`, omitting the decimal point and trailing zero bits.
Nonempty, ends in `1`, at most 128 bytes in stored ranks. Leading zero bits are
significant. Reject malformed external input and persisted corruption. Only
arithmetic results are canonicalized by trimming trailing zero bits. Compare
unsigned bytes lexicographically with a shorter prefix first. A canonical prefix
represents the same prefix padded with zeros and is strictly smaller than any
canonical extension. Therefore numeric order equals byte order. MariaDB stores
VARBINARY and binds bytes through QMYSQL. No floating point or locale collation.

- Represent missing ends by unencodable 0 and 1. Generate the exact midpoint by
  aligning both finite binary fractions, adding with carry and dividing by two.
  Use bounded bit arithmetic with room for carry and a 129th fractional bit.
  Between `01` and `1` produces `011`. Before `01` produces `001`.
  After `1` produces `11`. An empty band gets `1`. Reject reversed bounds.
- Equal-ranked rows use canonical lowercase UUID byte order. A tied anchor pair,
  a midpoint exceeding 128 bytes or a collision with an occupied destination
  token invokes normalization. No token uniqueness constraint on Context or Task.
- Start with immediate affected neighbors in the destination band. Grow a
  contiguous window symmetrically, extending inward when one end is missing, to
  at most 64 existing participants plus the incoming row. Include both neighbors
  of the intended gap when present and keep exterior rows fixed. Find a grid
  `j/2^p` for the smallest precision `p <= 128` with enough interior points.
  For first admissible grid integer L and M available integers, assign slot k
  the integer L + floor(k * (M + 1) / (n + 1)) - 1, with n rows and k from 1
  through n. This is strictly increasing when M >= n. Assign in prior tuple
  order with the moving row inserted at its intended position. Verify strict bounds and adjacency, including exterior
  ranks and IDs, before committing. A degenerate exterior interval or inability
  to find enough grid points grows the window within the bound. If no window
  succeeds, reject without changes and report the affected band. Any wider
  repair would require a separate reviewed procedure.
- Avoid a large initial collision set by seeding legacy ranks in stable UUID
  order per dataset. For N old tasks, choose the smallest precision with
  `2^p > N`. Assign row i the binary fraction `i / 2^p`, i starting at 1,
  and canonicalize. Include all old lifecycle/tombstone rows. Migration uses
  the same encoder and exact integer capacity checks. All legacy priorities are 5.
- Apply identical arithmetic to Context order. Live archived contexts retain
  their ranks and reserved positions. Delete retains historical rank. Restore
  reuses it and resolves any equal rank by UUID. Context creation appends.
  Blank or invalid context names are rejected; proposed duplicate names allowed
  with destination disambiguation by presentation. Direct assignment appends to
  the destination priority band, direct priority edit appends to the new band,
  and new tasks append within their default band.
- Sort by assigned first, Context rank then Context UUID, ascending positive
  priority, task rank and task UUID. Use signed 64-bit priority with a technical
  range of 1–9223372036854775807, exact decimal validation and serialization.
  Use a validated text editor for that range and present input errors.
  Default archive/unarchive/delete recomputes effective group membership without
  rewriting task ranks. Merged equal keys retain deterministic UUID order.
  **Owner decision:** every drop into No context clears the live primary link,
  including an archived assignment and a move within the effective No context
  group. Preview the link being removed, naming the archived context when
  applicable. A same-position drop with such a link is a real command.

## Grouped movement and accessibility

Add group and empty-target presentation to the persistent task pane, retaining
the organizational sidebar and title sort. Prefer a grouped Qt model with
context/child identities and a flat presentation mode for alternate sort, with
the final model choice and native accessibility checked in Stage A. Model roles
and MIME carry validated stable IDs, source revisions and workspace identity.
Resolve proxies to identities. Calculate previews without writes. A line between
rows and status text identify destination, resulting priority and exact neighbor.
Support autoscroll, head/tail/empty groups, and a distinct No context target.
A collapsed header means end of group and previews that meaning. Use accurate
Qt move/layout notifications and preserve selection by ID after refresh.

On drop, remove the moving row conceptually before resolving the visual anchors.
Use successor priority before a successor, predecessor priority at end, and
retain priority for an empty destination. Then resolve the closest actual
neighbors in the destination priority band. If the anchor is visible but rows
are hidden by default lifecycle or organizational archive rules, insert
immediately before the successor or after the predecessor in the full effective
band. An empty visible group with hidden occupants appends in the retained
priority band. The full band includes all non-tombstoned tasks of that effective
group for the current grouping policy. Preview the visible anchor and validate
the actual gap at commit. Default archive policy is the only reorder projection
proposed for 1.3. Disable reorder in alternate sort, search, owner scope,
explicit context/priority filters, archive expansion and completed-history views.
Offer return to manual view and keyboard Move Before/After or Move to Context
with the same preview, eligibility and command. Invalid/stale/canceled drops
and hover perform zero writes. A valid no-op has no history entry.

## Daily work and disposition proposal

Use an injectable UTC clock and calendar resolver. Propose a persisted per-user
desktop setting with a validated IANA zone initialized from the device zone.
Stage A must verify identifier mapping, zone data and DST support on native
Windows and Linux. Surface unavailable zones for correction and use an explicit
zone selection before accepting a date-sensitive command if no valid zone can
be resolved. At command intent start capture one UTC instant, zone ID and
Gregorian local `YYYY-MM-DD` derived from that pair. Store date in SQL DATE and
UTC instants as epoch milliseconds. Read the same capture through preparation and
commit. If a date-sensitive dialog crosses configured-zone midnight or the
configured zone changes, require the operator to confirm the captured date or
start with a fresh capture. Immediate commands keep the issue date even when
commit crosses midnight. Refresh labels at zone midnight, zone changes and
resume, capturing the current day again for new intents. History keeps its
original dates and zones. Undo/redo uses receipt target/date/zone and records a
fresh UTC audit timestamp. Day identity is task plus date, regardless of zone.

| Intent | Proposed transaction and state |
| --- | --- |
| Worked Today on | Insert one live quick marker per task/date when absent. Duplicate quick activation is a no-op. Reject new work on a closed day and offer Resume. Derived indicator is true if any live progress, session or closure marker exists. |
| Worked Today off | Void only the live quick marker and add a correction record. Show remaining work in history if it keeps the indicator on. When there is no quick marker, offer explicit history correction. |
| Record a session | Use a simple Add work entry action in task history, with an optional note. Multiple entries share one date without sharing identity. Timers, editable session intervals, duration and reporting are outside Stage A scope. |
| Correct a session | Void original and add append-only correction plus optional replacement in one transaction. Preserve original payload and its captured date/zone. Inverse operations revise the void projection and append audit, with stale-state guards. Completion entries are owned by lifecycle commands. |
| Done for Today | Require active task. Set day closed with closure command ID. Insert a closure progress marker only if no valid work exists. Duplicate closure is a no-op. Keep task active. |
| Resume Today | Require active task and a closed disposition for captured date. Set open, clear current closure ID, preserve work and closure history. An absent day is implicitly open. |
| Complete | Set lifecycle and completedAt and insert a completion event. Preserve any daily closure or work. The completion event alone cannot check Worked Today. Reject duplicate lifecycle transition under existing semantics. |
| Reopen | Restore active lifecycle, clear current completedAt, preserve completion event and any daily closure. A reopened task still closed on that date requires explicit Resume. Undo of completion restores the lifecycle tuple and compensates its specific completion event. |

Propose one default canonical list with closed badges and a separate
closed-today view. During A settle this choice or adopt closed subsections
within each context with reorder disabled in that projection. Also
settle whether history corrections may leave a closed day with no live work
(recommend yes, since closure and progress are distinct), marker/session controls,
and the display of legacy completion history.

## Multi-record receipts, undo and concurrency

Extend WorkspaceReceipt with one root (Task or Context for this scope) and an
ordered set of typed before/after patches, field masks, expected revisions or
expected absence, and intent metadata. Persist the same patch set and operation
identity in a version-3 audit/outbox envelope. Keep version 1/2 readers and their
original bytes. Encode int64 values as exact decimal strings in JSON, binary
ranks as ASCII strings, local dates as date strings and nullable values explicitly.
Keep a root revision for every committed intent, including work/day commands.
Advance only the root and actual patch participants. Work/day changes may
advance the task revision/timestamp without changing its ownership, lifecycle,
priority or rank. Review that timestamp policy with the owner.

Record source and destination group identity and visibility, prior/new
assignment (including archived link), priority and rank, visible anchors and
actual gaps, anchor revisions, normalization participants and their before/after
ranks, and all date or correction provenance. Dependency guards include
affected Context/TaskContext state and original/target placement boundaries,
plus relevant absence and membership predicates. Empty group and unassigned
targets have no row lock representing the gap. Recompute predicates from
fresh committed state under the existing mutation lease. Check context deletion
impact again under the lease against the approved link set. Generate preview
from a coherent read, revalidate source, destination and adjacency on drop,
then CAS-write touched rows, journal and outbox together. Use bound parameters
and stable write order, inserting the command root before rows referencing its
audit identity. The lease serializes supported writers including competing empty
gap insertions. Restrict runtime grants and treat out-of-band SQL as outside the
supported write protocol.

Undo/redo is one session stack across task, organization, context, move, work
and day changes. Compare current masked state and revisions with the expected
side of the receipt and validate affected membership, actual gaps, marker
uniqueness and archive/lifecycle rules. Track revisions from successful
same-session compensation and update dependencies only when logical state and
topology still match. External changes to touched rows, relevant anchors or
gap membership cause a conflict. A successful inverse restores prior logical
positions exactly, including normalization participants; revisions, timestamps
and audit advance. Undo-created links/contexts keep IDs as tombstones, redo
reactivates them when safe. A disposition first created by a closure can become
explicitly open on undo. Use a new audit record for compensation and the same
captured work date. Re-activate original work identities when redo safely
reapplies them; retain all correction and compensation history. Never erase
history or silently recompute placement on undo. A transaction failure rolls back
all state and leaves history position unchanged. A lost commit acknowledgment
uses existing unknown-outcome handling, checks the operation ID after reconnect
and reloads. Avoid blind replay. Permanent audit and state survive restart;
session undo/redo history resets, as in Phase 1.2.

## Proposed migration 003

Schema 2 from [001](../../migrations/mariadb/001_PersistentTaskFoundation.sql)
and [002](../../migrations/mariadb/002_OrganizationalManagement.sql) is the
authority, with nine tables at the accepted checkpoint. A new migration is
required. Leave 001/002 bytes unchanged. Proposed base tables use InnoDB and
existing UTF-8 defaults. IDs below are canonical lowercase ASCII UUIDs with
binary collation, using dataset-qualified composite FKs and equivalent
referenced unique keys. All columns are required unless marked optional.
Use restrictive FK behavior. Reuse existing checked UTC millisecond and
positive revision conventions. No extra stored code or cross-schema FK.

| Object | Proposed shape and enforcement |
| --- | --- |
| Task | Signed BIGINT priority default 5 with CHECK > 0. VARBINARY(128) manualOrderKey with nonempty, binary alphabet and final byte CHECK. Final rank NOT NULL without a default. Index (datasetId, deletedAt, priority, manualOrderKey, id). Effective group is resolved through link/context state and is never cached on Task. |
| Context | PK id, unique (datasetId,id), FK datasetId → Dataset. Name VARCHAR(1024) with existing nonblank/UTF-8 byte-limit policy. VARBINARY(128) sortKey with rank CHECK. createdAt, updatedAt, optional archivedAt/deletedAt, localRevision as BIGINT with lifecycle time/revision checks. Index (datasetId, deletedAt, sortKey, id). |
| TaskContext | PK id, datasetId, taskId, contextId, createdAt, updatedAt, optional deletedAt, localRevision. Same-dataset FKs to Task and Context. All live links are primary in schema 3. Persistent generated liveTaskId equals taskId when deletedAt IS NULL and otherwise NULL. UNIQUE (datasetId,liveTaskId) enforces one live link across contexts, including archived assignments; multiple tombstones remain possible. Index (datasetId,contextId,deletedAt,taskId) for impact check. App validates live/reference state and restores old link IDs. |
| CommandRecord and LocalChange | Add optional contextId with same-dataset Context FK and history/index coverage analogous to 002. Replace target/version CHECKs to allow exactly one root among Task/Pillar/Project/Objective/Context, retaining version-1/2 legality unchanged and allowing Context only in v3. Extend CommandRecord kinds with delete/assign/reorder/work/correct/day-close/day-resume (fixed strings within existing 16 chars) with version/target checks and preserve complete/reopen task-only. Keep operation IDs, outbox FK and history immutable, and add unique (datasetId,id) to CommandRecord for same-dataset work/day audit FKs. |
| WorkEntry | PK id, datasetId, taskId FK, commandId FK, workDate DATE, timeZone VARCHAR(255) ASCII binary, recordedAt BIGINT, kind (quick/session/closure/completion/correction), optional note MEDIUMTEXT, correctsEntryId, voidedAt BIGINT and voidedByCommandId FK. Unique (datasetId,taskId,id) for a same-task correction FK. CHECK valid kind, positive timestamps, correction link only and always for correction, paired void fields and supported note/date bounds. localRevision BIGINT > 0 supports CAS for void projection. Generate liveQuickTaskId conditional on kind=quick and voidedAt IS NULL. UNIQUE (datasetId,workDate,liveQuickTaskId). Index (datasetId,taskId,workDate,recordedAt,id) for per-task and per-date history access. App validates kind-specific payload, calendar mapping and same-task audit semantics. |
| TaskDayDisposition | PK (datasetId,taskId,workDate), same-dataset Task FK, workDate DATE, timeZone VARCHAR(255) ASCII binary, dayStatus (open/closed), optional closureCommandId and required lastCommandId with same-dataset CommandRecord FKs, updatedAt and localRevision BIGINT > 0. CHECK closure ID exists iff closed. Index (datasetId,workDate,dayStatus,taskId). App validates audit target/date and lifecycle transition. No occurrence, allocation or schedule column or FK. |

Composite FK supporting indexes that are implicit in MariaDB should be included
in the Stage A manifest or declared explicitly where naming/fingerprint
stability requires it. Use indexed generated nullable keys to allow tombstone
history. Probe their exact expression syntax, CHECK evaluation and FK/index
metadata on MariaDB 10.5.29 and 13.0.2 with QMYSQL, including strict mode,
zero-date rejection, binary parameter binding and Windows identifier casing.
Use application validation as well as CHECKs for supported date range and real
calendar dates. No compatibility result for 003 is established.

### Ordering, preconditions and interruption

1. Extend the resource, CLI preview and runner/fingerprint/shape dispatch.
   Reuse existing MigrationAttempt with version 3. The current verifier
   hardcodes a single completed attempt row for 002 and max version 2; revise
   it to validate both attempts on schema 3 and reject any stray or incomplete
   attempt on earlier schemas. Retain old verification paths for test/recovery.
   Runtime verifies the exact supported version and never migrates on startup.
2. Verify named schema/server/account/dataset, narrow grants, CHECK/FK
   enforcement, exact completed schema-2 checksums and fingerprint, completed
   attempt 2, no attempt 3 or unexpected objects, verified sealed backup and
   pre-upgrade exports. Take migration and mutation locks in existing order.
   Quiesce writers and take a canonical digest of all nine original table
   projections, expanded beyond the existing schema-1 digest. Include 002
   ownership, organizational rows, history payloads and original journal rows.
3. Reserve attempt 3 before DDL, using logical milestone 1 for journal
   bootstrap since lastCompletedStep is constrained positive. Execute numbered
   DDL and a separate transactional deterministic rank backfill. Create Context
   and TaskContext, add Task priority and temporarily nullable rank, populate
   and verify ranks, make rank required with CHECK/index, extend audit tables,
   then create WorkEntry and TaskDayDisposition. Record exact statements,
   journal ordinals, expected catalog shape and privileges in A. Never mark a DDL
   acknowledgment as proof that an unacknowledged statement had no effect.
   Existing task metadata, owner/lifecycle values, v1/v2 audit and revisions
   are copied unchanged in original projections. No seeded contexts, work or days.
4. Compare pre/post projections by stable ID and raw history bytes, with
   null-safe encodings and row counts. Validate canonical assigned ranks,
   absence of unwanted data or schema objects, FK/index metadata and expected
   catalog. Write SchemaMigration 3 with checksum and fingerprint and mark
   attempt 3 complete in one metadata transaction. Verify version 3 in a
   fresh connection. Keep runtime credentials constrained by table/operation and
   separately review migration, diagnostic, test and restore accounts.
5. DDL implicitly commits. SQL rollback covers active DML only. On partial
   execution or acknowledgment loss, stop writers, preserve artifacts and
   record identity, checksum, last known step, actual DDL, digest and error.
   Do not replay or patch journal rows automatically. A recovery proposal
   compares actual state to the exact step manifest. Preferred recovery for a
   failed upgrade is validated restore into a new separately approved schema
   from the sealed schema-2 backup, retaining the failed schema. Resume or
   cutover requires specific review. Return to schema 2 after schema-3 writes
   requires a separate reconciliation plan for post-upgrade data. There is no
   automated down migration.

### Example verification queries for the future migration

Run only against the separately approved target. Bind placeholders to known
identities in verification tooling. Compare full catalog and exported
projections to the manifest and pre-upgrade evidence. Empty violation results
alone are insufficient.

```sql
SELECT VERSION(), DATABASE(), CURRENT_USER(),
       @@foreign_key_checks, @@check_constraint_checks;
SELECT version, checksum, schemaFingerprint, appliedAt
  FROM SchemaMigration ORDER BY version;
SELECT version, checksum, baselineFingerprint, startedAt, completedAt,
       lastCompletedStep, attemptState FROM MigrationAttempt ORDER BY version;
SELECT TABLE_NAME, ENGINE FROM information_schema.TABLES
  WHERE TABLE_SCHEMA = DATABASE() ORDER BY TABLE_NAME;
SHOW CREATE TABLE Task;
SHOW CREATE TABLE TaskContext;
SHOW CREATE TABLE WorkEntry;
SHOW CREATE TABLE TaskDayDisposition;
SELECT id FROM Task WHERE datasetId = ? AND
  (priority <> 5 OR manualOrderKey IS NULL OR
   OCTET_LENGTH(manualOrderKey) NOT BETWEEN 1 AND 128 OR
   manualOrderKey REGEXP '[^01]' OR RIGHT(manualOrderKey, 1) <> BINARY '1');
SELECT manualOrderKey, COUNT(*) FROM Task
  WHERE datasetId = ? GROUP BY manualOrderKey HAVING COUNT(*) > 1;
SELECT id, HEX(manualOrderKey) FROM Task
  WHERE datasetId = ? ORDER BY manualOrderKey, id;
SELECT (SELECT COUNT(*) FROM Context) AS contextRows,
       (SELECT COUNT(*) FROM TaskContext) AS assignmentRows,
       (SELECT COUNT(*) FROM WorkEntry) AS workRows,
       (SELECT COUNT(*) FROM TaskDayDisposition) AS dayRows;
```

Those data checks describe the immediate post-upgrade baseline. Runtime
checks additionally verify live-link uniqueness, no live links to tombstoned
contexts or tasks, quick-marker uniqueness, FK integrity, day/closure and
work/correction audit integrity. Stage A must enumerate the exact SQL for
complete inspection and the per-step fault cases. Before shipping include
matching [Mermaid schema](../diagrams/DatabaseSchema.md) and
[standalone SVG](../diagrams/DatabaseSchema.svg), review the generator and
schema tests for their 001/002 assumptions, and inspect diagram renderings.
The existing schema-2 tools and acceptance evidence remain versioned.

## Stage sequence and checkpoints

The proposed A–G sequence stands with one dependency adjustment. The rank
primitive and migration foundation must land with B because context order
already uses it and assignment changes the task's ordering partition. C then
delivers priority editing and completes task-rank behavior. Use one source
migration manifest for the final phase. Incorporate its complete reviewed DDL
before any shared or non-disposable application. B–F may develop against
in-memory fixtures and use separately approved fresh isolated schemas once the
manifest is frozen. If an approved isolated rehearsal exposes a defect, preserve
that attempt and use a new explicitly approved target for a revised candidate.
Never rewrite a migration already applied to a retained deployment.

| Stage | Proposed work and exit evidence |
| --- | --- |
| A — Architecture and migration specification | Resolve product decisions below. Deliver exact SQL, step/shape manifest, permission matrix, token arithmetic vectors and grid pseudocode, receipt and topology preconditions, timezone and Qt model checks, isolated fixture and recovery procedure. No feature implementation or database writes under this plan approval. |
| B — Contexts and shared persistence | After A approval, add shared rank primitive, schema/codec/receipt infrastructure, context CRUD/order/archive/delete/restore, link assignment and unassigned projection. Review rank, command, model and SQL source checks before accepting. |
| C — Task priority and order | Deliver int64 editing, default capture order, deterministic task-band sort and normalization. Require arithmetic extremes, migrated UUID order, conflict and preservation coverage. |
| D — Drag and keyboard | Deliver group targets, anchor resolution, insertion line, priority preview, autoscroll and keyboard path. Require equivalent intent handling, no-write cancellation and atomic move/undo tests. |
| E — Daily work | Deliver date capture, repeatable sessions and corrections, closure/resume and lifecycle integration. Require fake-clock, migration/history compatibility, audit and restart coverage. |
| F — Cross-feature integration | Validate archive, ownership, priority, grouping, completion and daily-state permutations. Inject every persistence-step failure. Review regression coverage, conflict/error recovery and exact relevant-row changes. |
| G — Platform acceptance | Run native CentOS and UCRT64 builds/offline checks. Run approved isolated migration, write and restart/restore validations and manual Qt acceptance. Reconcile evidence with environment and distinct owner/agent provenance. Request formal acceptance. |

Every exit is a stop. Request approval of evidence and explicit authorization
for the next stage. An isolated write, privilege change, restore, migration or
live deployment remains a separate action with its own approval and exact
target. Future files would include migration/runner/codec/schema diagrams,
domain/application/Qt adapters, tests and validation instructions. Exact
inventories and reports belong to their respective stage.

### Owner decisions for A

1. Confirm signed-64-bit priority, binary dyadic tokens, 128-byte ceiling,
   64-existing-row normalization bound, deterministic legacy seeding and
   rejection when bounded normalization cannot produce the exact position.
2. Apply the owner-approved link removal for every drop into No context.
   Confirm archive/restore merging policy, context-name duplication and
   direct assignment defaults. Confirm which hidden rows qualify as gap
   boundaries and what the collapsed and visually empty targets mean.
3. Confirm a device-initialized persisted calendar zone, per-command date
   capture and confirmation policy. Decide closed-today presentation, history
   correction across a closed day, session timing input, reopen on a still
   closed day and whether/how to show legacy completion history alongside new
   completion events.
4. Confirm the multi-record receipt and task root revision/timestamp policy.
   Confirm gaps are revalidated and stale compensations rejected. Approve
   migration 003 architecture for specification only. Later approve the exact
   SQL and isolated schema names, hosts, account grants and test procedures.

## Validation matrix

All proposed tests are pending. Use explicit IDs, deterministic token vectors,
controlled clocks and synchronization barriers for concurrent clients. Keep
ordinary build/CTest database-free with all DB opt-ins disabled and a fresh
build cache. Extend the documented [build procedure](../Building.md) and
[Phase 1.2 testing approach](../TestingPhase1.2.md) with Phase 1.3 commands.
Retain timestamps, source revision, tool versions, checksums and redacted
outputs. Have validation scripts invoke [environment reporting](../../scripts/environment-report.sh)
with saved server metadata provenance. Use UTF-8/LF fixture protocols and cover
native CRLF and inherited MSYS2 state where applicable.

| Test type | Coverage and required observations |
| --- | --- |
| Domain/unit | Alphabet, trailing zeros, prefix ordering, sentinels, exact midpoint vectors, head/middle/tail/empty/equal-priority placement, 128-bit exhaustion, UUID collision ties, bounded window success/refusal, seeded layout and no unrelated reorders. Positive int64 extremes, syntax/overflow errors, default 5. Archive and No context group sort, restoration, owner independence. |
| Application/unit with in-memory workspace | Context CRUD/archive/delete/restore, confirmation and tombstone undo/redo, link replacement, source-anchor removal, successor/predecessor/empty priorities, direct assignment and priority edits; command receipts and dependencies. Work marker idempotence, multiple sessions, void/replacement audit, closure without schedule, resume, legacy completion and reopen, compensation across dates. Controlled instant at midnight, differing zone dates, DST transitions, zone switches and clock rollback. |
| Qt model/controller, offscreen and native | Group/header/row identity, no context last, title alternate sort, names, empty/archived groups, stable selection, completed/closed presentation, day refresh, action states, ID-based proxy mapping, preview/drop revalidation, keyboard parity, no repository call from hover/cancel/invalid drop, post-commit model position, error/undo display. |
| Isolated MariaDB integration | Fresh installation and populated schema-2 upgrade with Unicode, tombstones, both ownership paths and v1/v2 history. Record shape/journal/fingerprint, original projections and restart equivalence, binary rank ordering parity, driver int64 fidelity, generated constraints, cross-dataset rejection, restricted accounts. Inject schema failures before/after each step and lost final acknowledgment. Fail writes between root, participant, audit and outbox steps, compare affected and untouched rows. Test concurrent gap/link/closure writers, lock timeout, stale anchors, stale undo, revision conflicts and restart persistence of work/day/task/context. |
| Manual native Qt acceptance | Visible line, destination/priority and exact-neighbor preview; slow/fast drag and autoscroll; keyboard and accessible focus; empty/collapsed/unassigned targets, archive/delete impact and undo, filter/alternate sort restriction. Work sessions and correction, separate closure/completion/reopen states and midnight refresh. Capture protected fixture evidence and exact pre-restart/post-restart comparisons separately from observed functionality. Recheck Phase 1.2 hierarchy, ownership, archive and legacy history. |

Future CTest runs should include TaskCoreTests, CommandServiceTests,
OrganizationRulesTests, WorkspaceCodecTests, SchemaConstraintsTests,
StorageSafetyTests, PersistentDesktopTests, OrganizationDesktopTests and
DatabaseSchemaTests alongside the new test targets, prototype tests and
offline validation fixtures. Existing integration suites have dedicated
targets and explicit reset permissions. Do not repurpose those database
names for Phase 1.3 or run their reset paths against preserved targets.

### Platform gates and isolation

- Produce clean terminal builds on CentOS Stream 9 and native Windows MSYS2
  UCRT64 using each platform's Qt/QMYSQL and supported connector. Run offline
  unit/model/fixture checks on both. A mocked Windows result is offline evidence.
- For each server family provision only a separately approved fresh, named
  schema on an approved host, with explicitly approved dedicated accounts and
  fixture data. Stage A will define exact target and guard arguments. Fail
  closed on mismatched account, database, server, dataset, grant set, nonempty
  target, migration attempts or foreign objects. Use synthetic fixtures and
  keep any approved restore target separate. No reset or implicit cleanup.
- Run migration, constraints, rolling restart and reconnect, undo/redo within
  a session and audit persistence checks on both platforms. Compare canonical
  data and DDL after restart and approved backup/restore, seal content and
  preserve raw integrity evidence. Record native GUI manual checklist,
  supported SQL behavior and any failure by stage. Establish exact commands
  and provenance before requesting execution approval.

## Risks and recovery dependencies

The largest risks are stale or invisible anchors, archive-to-No-context
membership changes, exhausted dense rank intervals, and revision handling
during multi-entity compensation. Bound normalization, guard gaps and validate
exact logical inverses. The database risks are implicit DDL commits, SQL
dialect differences, incorrect old-history decoding and changed date/rank
bytes across drivers. Rehearse partial states and byte comparisons in isolated
fixtures. The calendar risk is traveling or delayed commands silently moving
work to another day. Keep original date intent in command and audit, and
explicitly test native zone resolution. A deployment or restore requires
verified backup, identity, privileges and documented recovery. A failure
blocks the affected approval gate until disposition is recorded.

## Original planning approval request (approved)

Approve this plan and authorize **Stage A specification work only**, on
`jb_20261122_ms1p3`. Review the owner decisions above and either confirm the
recommended policies or identify revisions for A. Stage A's expected changes
are reviewed specification and verification materials. Revisions are
recoverable through ordinary working-tree edits with the existing history
preserved. Its verification consists of token vectors and manifest/receipt
review, platform prerequisites and an exact isolated test proposal. SQL
execution, production source implementation, grants, database reset, backup
restore, publication and the move to B each require later explicit approval
where applicable. Before any operation requiring a database approval, record
its exact command/SQL, host/schema/account, expected mutations, verification
and partial-failure recovery in this milestone.

## Final acceptance criteria

Deliver all approved phase capabilities and retain existing Phase 1.2
behavior. Demonstrate deterministic persisted groups, exact drop semantics,
accessible alternatives, safe contextual changes and positive priority
editing. Demonstrate independent work/disposition/lifecycle and original-date
compensation. Demonstrate atomic writes, intended-row changes, stale conflict
handling and preservation of legacy rows and history through migration and
restart. Complete Linux and Windows gates, reconcile actual evidence and
limitations, and obtain explicit owner acceptance with the scope/exclusions
and any exceptions recorded. Deployment to an existing database remains
separate from acceptance.

## 2026-11-22 planning evidence and files

Agent inspection covered repository instructions, README, design documents,
Phase 1.1 and Phase 1.2 acceptance and validation records, B7.10, schema SQL,
runner/lease, application receipts, Qt presentation, CMake and test entry
points. Initial `git status --short --branch` was clean on the stated branch.
`git rev-parse HEAD` identified the baseline above.
`git hash-object migrations/mariadb/*.sql` reported
`54abc6aea7933b984883d7472afb873e9e099213` for 001 and
`4c392dc251fa04bfa50e6eb5c2e522c396613bf0` for 002 (Git blob IDs).
Only this milestone was created. No build/CTest was needed for this
documentation-only change. Database migration, tests and writes were not
executed. The dates, versions and acceptance evidence in the baseline are from
the checked-in owner record.

Documentation checks passed using `git diff --check` and a direct
`python3 -` check of the new file for UTF-8/LF, trailing whitespace, balanced
code fences, and resolvable relative Markdown links. Final
`git status --short --branch` shows only this untracked file. The two migration
blob IDs match `git rev-parse HEAD:migrations/mariadb/001_PersistentTaskFoundation.sql HEAD:migrations/mariadb/002_OrganizationalManagement.sql`.

## Stage A specification

The owner approved the A–G structure and authorized Stage A specification
only. The starting tree was clean on `jb_20261122_ms1p3` at
`dedd435d8d2ea45dedc61712ece7cdd4436bddf0`. The owner confirmed that every
drop into No context clears any live assignment and requested a focused daily
workflow. This entry specifies implementation candidates for Stage B review.
The original planning record above remains historical.

### Exact rank contract and proof

For precision p, canonical token b denotes integer b divided by 2^p, where
p is the string length. Canonical strings are exactly `[01]{0,127}1`.
Distinct dyadics have unique canonical encodings because reducing a power-of-two
denominator leaves an odd numerator. The first differing byte orders both
strings numerically, since the sum of any finite suffix is strictly less than
the weight of that differing bit. If one string is a proper prefix, its
implied zero suffix is strictly smaller than the other's nonzero suffix.
UUID byte order completes the order for equal tokens and is never used in the
arithmetic. Treat 0 and 1 as distinct arithmetic sentinels for missing bounds.

For unequal ordered bounds, pad to a common precision q. If the numerators
are a and b, use numerator a+b at q+1 bits and strip trailing zero bits
before checking length. This lies strictly between the bounds. Check
canonical validity and occupancy of the resulting token in the destination
band. Equal bounds, occupied output, or a canonical result longer than 128
bytes require normalization. For arbitrary precision up to 128 and 65 total
participants, use bounded integer arithmetic supporting up to 136 bits
(grid products can approach 66 × 2^128). A fixed array of bits or limbs
suffices, including on UCRT64. Check range before narrowing or indexing.

For normalization remove the moving row, locate the exact gap g, and enumerate
contiguous windows whose gap falls inside or at an end. Start at size 1,
require both immediate neighbors when present, and try up to 64 existing
rows. Among equal lengths try nearest to balanced left/right counts, then
lowest start index. Ignore windows that do not contain required neighbors.
Keep the exterior rows fixed; let a,b be their dyadic tokens or sentinels.
Reject a >= b for that window. For precision p from 1 to 128 let
`L = floor(a × 2^p) + 1`, `H = ceil(b × 2^p) - 1`, and `M = H - L + 1`.
These bounds exclude both exterior ranks even when exactly on-grid. Let n
include the incoming row. Choose the first p with M >= n. For k from 1 to n
assign grid integer `L + floor(k × (M+1)/(n+1)) - 1` at precision p, then
canonicalize. Proof of bounds: floor at k=1 is at least 1, floor at k=n
is at most M, and each successive floor increases by at least one because
(M+1)/(n+1) >= 1. With M=n the formula returns every available integer,
from L through H. The outer order is unchanged because every rewritten rank
is strictly inside the exterior bounds. Preserve the interior neighbors'
original tuple order with the moving task placed at g. A tied run that
straddles the window edge may require expanding the window or using a distinct
exterior interval. Preserve all exterior rows and unrelated priorities.
Order/adjacency is relative to the specified full band. Exhaustion of all
eligible windows rejects the move without writes.

| Case | Input | Expected |
| --- | --- | --- |
| Prefix and significant zero | `001, 01, 011, 1, 101, 11` | Already in byte and numeric order. `1` precedes its proper extensions. |
| Canonicality | Empty, `0`, `10`, `01 `, `12`, byte 0x80, 129 bytes | Reject each. `01` and 127 zeros followed by `1` are valid. |
| Empty, head, middle, tail | 0/1 sentinels, (0,`01`), (`01`,`1`), (`1`,1) | `1`, `001`, `011`, `11` respectively. |
| Carry and reduction | (`011`,`101`) | Numerators 3+5=8 at precision 4, yielding `1`. |
| Equal rank | Rows U1,U2 with rank `1`, U1 < U2, insert between | Normalize 2 existing plus 1, exterior 0/1, p=2, L=1, H=3, ranks `01,1,11` in U1/new/U2 order. |
| Non-grid exterior | a=1/8, b=7/8, n=2 | p=2, L=1, H=3, M=3; k=1→1, k=2→2; `01,1`. |
| Exact grid endpoints | a=1/4, b=3/4, n=3 | p=3, L=3, H=5, M=3; `011,1,101`. |
| Spare grid points | At p=4, L=2, H=10, M=9, n=3 | k=1,2,3 → 3,6,8; `0011,011,1`. This is an assignment-vector check independent of minimal-p selection. |
| Head exhaustion | First rank 127 zeros then `1` | Midpoint from 0 requires 129 bits. With no other row, normalize first and incoming to `01,1` in new/old order. |
| Bounded refusal | 131 existing equal-ranked rows at `1`, insertion between rows 65 and 66 | All 2,016 eligible windows have equal exterior ranks. Refuse without writes. |
| Seed | Four existing tasks in UUID order | p=3, canonical `001,01,011,1`. |

For initial seeding choose the smallest p with 2^p > N. n=0 performs zero
writes. A level-by-level search can compute p without overflowing machine
counts. Check capacity before any schema change if the reviewed source count
cannot fit the encoder. Native tests must compare SQL ORDER BY against
unsigned C++ order, including shorter prefixes, ties and case-sensitive
canonical UUID bytes.

### Migration 003 SQL specification

This is the exact proposed statement sequence for a verified schema 2.
Use UTF-8/LF for the eventual reviewed SQL resource. The DDL markers identify
the runner manifest. The parameterized data and journal statements are runner
operations, outside the DDL resource. Bind parameters in the order displayed.
Keep identity, checksums, source row count, locks and backup checks from the
migration plan above. Never run these statements on the accepted baseline as
part of Stage A.

#### DDL 01–03

```sql
CREATE TABLE Context (
   id CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
   datasetId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   name VARCHAR(1024) NOT NULL,
   sortKey VARBINARY(128) NOT NULL,
   createdAt BIGINT NOT NULL,
   updatedAt BIGINT NOT NULL,
   archivedAt BIGINT NULL,
   deletedAt BIGINT NULL,
   localRevision BIGINT NOT NULL,
   UNIQUE KEY contextIdentity (datasetId, id),
   INDEX contextOrder (datasetId, deletedAt, sortKey, id),
   CONSTRAINT contextDataset FOREIGN KEY (datasetId) REFERENCES Dataset(id),
   CONSTRAINT contextIdFormat CHECK (id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'),
   CONSTRAINT contextName CHECK (OCTET_LENGTH(name) BETWEEN 1 AND 1024 AND CHAR_LENGTH(TRIM(name)) > 0),
   CONSTRAINT contextRank CHECK (HEX(sortKey) REGEXP '^(30|31)*31$'),
   CONSTRAINT contextTimes CHECK (createdAt > 0 AND updatedAt >= createdAt
      AND (archivedAt IS NULL OR archivedAt BETWEEN createdAt AND updatedAt)
      AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt)),
   CONSTRAINT contextRevision CHECK (localRevision > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE TaskContext (
   id CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
   datasetId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   taskId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   contextId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   createdAt BIGINT NOT NULL,
   updatedAt BIGINT NOT NULL,
   deletedAt BIGINT NULL,
   localRevision BIGINT NOT NULL,
   liveTaskId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin
      GENERATED ALWAYS AS (CASE WHEN deletedAt IS NULL THEN RTRIM(taskId) ELSE NULL END) PERSISTENT,
   UNIQUE KEY taskContextOneLive (datasetId, liveTaskId),
   INDEX taskContextByTask (datasetId, taskId, deletedAt),
   INDEX taskContextByContext (datasetId, contextId, deletedAt, taskId),
   CONSTRAINT taskContextTask FOREIGN KEY (datasetId, taskId) REFERENCES Task(datasetId, id),
   CONSTRAINT taskContextContext FOREIGN KEY (datasetId, contextId) REFERENCES Context(datasetId, id),
   CONSTRAINT taskContextIdFormat CHECK (id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'),
   CONSTRAINT taskContextTimes CHECK (createdAt > 0 AND updatedAt >= createdAt
      AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt)),
   CONSTRAINT taskContextRevision CHECK (localRevision > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

ALTER TABLE Task
   ADD COLUMN priority BIGINT NOT NULL DEFAULT 5,
   ADD COLUMN manualOrderKey VARBINARY(128) NULL,
   ADD CONSTRAINT taskPriority CHECK (priority > 0);
```

#### Runner backfill after DDL 03

Execute under both leases and inside one DML transaction. Materialize the
ordered IDs before issuing updates on the same connection. Set only the new
rank column. Require exactly one affected row per ID and verify that the
resulting rank-ordered IDs equal the original sequence; compare all original
task columns, including revision and timestamps, through the preservation
digest. Record backfill completion in the same DML transaction. Rank bindings
use bytes. Only one dataset is supported by the existing verifier.

```sql
SELECT id FROM Task WHERE datasetId = ? ORDER BY CAST(id AS BINARY);
UPDATE Task SET manualOrderKey = ?
  WHERE datasetId = ? AND id = ? AND manualOrderKey IS NULL;
SELECT id, HEX(manualOrderKey) FROM Task
  WHERE datasetId = ? ORDER BY manualOrderKey, CAST(id AS BINARY);
```

#### DDL 04–08

```sql
ALTER TABLE Task
   MODIFY COLUMN manualOrderKey VARBINARY(128) NOT NULL,
   ADD CONSTRAINT taskManualRank CHECK (HEX(manualOrderKey) REGEXP '^(30|31)*31$'),
   ADD INDEX taskBandOrder (datasetId, deletedAt, priority, manualOrderKey, id);

ALTER TABLE CommandRecord
   ADD COLUMN contextId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NULL DEFAULT NULL,
   DROP CONSTRAINT commandTargetV2,
   DROP CONSTRAINT commandPayloadV2,
   DROP CONSTRAINT commandKindV2,
   ADD UNIQUE KEY commandDatasetIdentity (datasetId, id),
   ADD INDEX commandContextHistory (datasetId, contextId, resultingRevision),
   ADD CONSTRAINT commandContextV3 FOREIGN KEY (datasetId, contextId) REFERENCES Context(datasetId, id),
   ADD CONSTRAINT commandTargetV3 CHECK (
      (taskId IS NOT NULL) + (pillarId IS NOT NULL) + (projectId IS NOT NULL)
      + (objectiveId IS NOT NULL) + (contextId IS NOT NULL) = 1
      AND (payloadVersion = 3 OR contextId IS NULL)),
   ADD CONSTRAINT commandPayloadV3 CHECK (
      ((payloadVersion = 1 AND taskId IS NOT NULL) OR payloadVersion IN (2,3))
      AND resultingRevision > 0 AND JSON_VALID(afterSnapshot)
      AND (beforeSnapshot IS NULL OR JSON_VALID(beforeSnapshot))),
   ADD CONSTRAINT commandKindV3 CHECK (
      commandType IN ('create','edit','move','archive','restore','complete','reopen','undo','redo')
      OR (payloadVersion = 3 AND (
         (commandType = 'delete' AND contextId IS NOT NULL)
         OR (commandType = 'reorder' AND (taskId IS NOT NULL OR contextId IS NOT NULL))
         OR (taskId IS NOT NULL AND commandType IN
            ('assign','work','correct','day-close','day-resume')))));

ALTER TABLE LocalChange
   ADD COLUMN contextId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NULL DEFAULT NULL,
   DROP CONSTRAINT changeTargetV2,
   DROP CONSTRAINT changePayloadV2,
   ADD INDEX changeContext (datasetId, contextId),
   ADD CONSTRAINT changeContextV3 FOREIGN KEY (datasetId, contextId) REFERENCES Context(datasetId, id),
   ADD CONSTRAINT changeTargetV3 CHECK (
      (taskId IS NOT NULL) + (pillarId IS NOT NULL) + (projectId IS NOT NULL)
      + (objectiveId IS NOT NULL) + (contextId IS NOT NULL) = 1
      AND (payloadVersion = 3 OR contextId IS NULL)),
   ADD CONSTRAINT changePayloadV3 CHECK (
      ((payloadVersion = 1 AND taskId IS NOT NULL) OR payloadVersion IN (2,3))
      AND localRevision > 0 AND JSON_VALID(immutablePayload));

CREATE TABLE WorkEntry (
   id CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
   datasetId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   taskId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   commandId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   workDate DATE NOT NULL,
   timeZone VARCHAR(255) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   recordedAt BIGINT NOT NULL,
   kind VARCHAR(16) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   note MEDIUMTEXT NULL,
   correctsEntryId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NULL,
   voidedAt BIGINT NULL,
   voidedByCommandId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NULL,
   localRevision BIGINT NOT NULL,
   liveQuickTaskId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin
      GENERATED ALWAYS AS (CASE WHEN kind = 'quick' AND voidedAt IS NULL THEN RTRIM(taskId) ELSE NULL END) PERSISTENT,
   UNIQUE KEY workTaskIdentity (datasetId, taskId, id),
   UNIQUE KEY workOneQuick (datasetId, workDate, liveQuickTaskId),
   INDEX workHistory (datasetId, taskId, workDate, recordedAt, id),
   INDEX workByCommand (datasetId, commandId),
   INDEX workByCorrection (datasetId, taskId, correctsEntryId),
   INDEX workByVoidCommand (datasetId, voidedByCommandId),
   CONSTRAINT workTask FOREIGN KEY (datasetId, taskId) REFERENCES Task(datasetId, id),
   CONSTRAINT workCommand FOREIGN KEY (datasetId, commandId) REFERENCES CommandRecord(datasetId, id),
   CONSTRAINT workCorrection FOREIGN KEY (datasetId, taskId, correctsEntryId) REFERENCES WorkEntry(datasetId, taskId, id),
   CONSTRAINT workVoidCommand FOREIGN KEY (datasetId, voidedByCommandId) REFERENCES CommandRecord(datasetId, id),
   CONSTRAINT workIdFormat CHECK (id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'),
   CONSTRAINT workDateZone CHECK (YEAR(workDate) BETWEEN 1000 AND 9999
      AND MONTH(workDate) BETWEEN 1 AND 12 AND DAYOFMONTH(workDate) BETWEEN 1 AND 31
      AND OCTET_LENGTH(timeZone) > 0),
   CONSTRAINT workKind CHECK (kind IN ('quick','session','closure','completion','correction')
      AND ((kind = 'correction') = (correctsEntryId IS NOT NULL))
      AND (correctsEntryId IS NULL OR correctsEntryId <> id)),
   CONSTRAINT workNote CHECK (note IS NULL OR OCTET_LENGTH(note) <= 65535),
   CONSTRAINT workTimes CHECK (recordedAt > 0
      AND ((voidedAt IS NULL) = (voidedByCommandId IS NULL))
      AND (voidedAt IS NULL OR (kind <> 'correction' AND voidedAt >= recordedAt))),
   CONSTRAINT workRevision CHECK (localRevision > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE TaskDayDisposition (
   datasetId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   taskId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   workDate DATE NOT NULL,
   timeZone VARCHAR(255) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   dayStatus VARCHAR(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   closureCommandId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NULL,
   lastCommandId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   updatedAt BIGINT NOT NULL,
   localRevision BIGINT NOT NULL,
   PRIMARY KEY (datasetId, taskId, workDate),
   INDEX dayByStatus (datasetId, workDate, dayStatus, taskId),
   INDEX dayByClosure (datasetId, closureCommandId),
   INDEX dayByCommand (datasetId, lastCommandId),
   CONSTRAINT dayTask FOREIGN KEY (datasetId, taskId) REFERENCES Task(datasetId, id),
   CONSTRAINT dayClosure FOREIGN KEY (datasetId, closureCommandId) REFERENCES CommandRecord(datasetId, id),
   CONSTRAINT dayCommand FOREIGN KEY (datasetId, lastCommandId) REFERENCES CommandRecord(datasetId, id),
   CONSTRAINT dayDateZone CHECK (YEAR(workDate) BETWEEN 1000 AND 9999
      AND MONTH(workDate) BETWEEN 1 AND 12 AND DAYOFMONTH(workDate) BETWEEN 1 AND 31
      AND OCTET_LENGTH(timeZone) > 0),
   CONSTRAINT dayState CHECK (
      (dayStatus = 'open' AND closureCommandId IS NULL)
      OR (dayStatus = 'closed' AND closureCommandId IS NOT NULL)),
   CONSTRAINT dayRevision CHECK (updatedAt > 0 AND localRevision > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

The existing commandLifecycleTargetV2 CHECK remains. No historical columns
change value. WorkEntry replaces the earlier timing-column proposal.
Use SQL DATE through ISO text binding and verify an exact round trip; reject
invalid Gregorian dates and unresolved zones in the application. Require
strict mode, NO_ZERO_DATE, NO_ZERO_IN_DATE and ALLOW_INVALID_DATES off
for new schema-3 test/runtime/migration connections, without mutating global
server settings. Confirm those mode requirements on both platforms before
adopting the connection gate. Application checks task/root/date agreement
for audit references and historical correction lineage. For wall-clock
regression, clamp projection update timestamps to required monotonic
bounds while preserving raw issue instant in the receipt.

#### Journal and failure manifest

```sql
INSERT INTO MigrationAttempt
   (version, checksum, baselineFingerprint, startedAt, completedAt, lastCompletedStep, attemptState)
   VALUES (3, ?, ?, ?, NULL, 1, 'running');
UPDATE MigrationAttempt SET lastCompletedStep = ?
   WHERE version = 3 AND checksum = ? AND attemptState = 'running' AND lastCompletedStep = ?;
INSERT INTO SchemaMigration (version, checksum, schemaFingerprint, appliedAt)
   VALUES (3, ?, ?, ?);
UPDATE MigrationAttempt SET completedAt = ?, attemptState = 'completed'
   WHERE version = 3 AND checksum = ? AND attemptState = 'running' AND lastCompletedStep = 10;
UPDATE MigrationAttempt SET attemptState = 'failed'
   WHERE version = 3 AND checksum = ? AND attemptState = 'running';
```

Bind step 2/3/4 after DDL 01/02/03, step 5 in the backfill transaction,
and step 6/7/8/9/10 after DDL 04/05/06/07/08. Acknowledgment requires exactly
one row. Check full shape and digest before the final transaction, which
inserts SchemaMigration and commits completion together. If step evidence,
backfill commit or final metadata commit is uncertain, stop and inspect in a
fresh connection. A known failure may mark a confirmed running attempt
failed. Preserve original attempt 2 and compare its complete row. Use the verified schema-2 SchemaMigration.schemaFingerprint as the
baselineFingerprint. Compute the checksum from the 003 resource bytes. An unapproved target cannot be selected via
auto-creation or an automatic upgrade chain. Version 3 on a fresh fixture
requires explicit, reviewed 001→002→003 operations.

Minimum privilege plan for separate approval. Migration requires SELECT
for all preflight and digest reads, schema-scoped CREATE/ALTER/INDEX/REFERENCES
for the manifest as supported by the target and INSERT/UPDATE restricted to
journal/backfill operations as feasible. Grant verification must prove the
exact approved procedure rather than assume privilege names imply scope.
Runtime needs SELECT on the verified workspace, INSERT/UPDATE on mutable
projections, INSERT on CommandRecord and LocalChange, and no schema changes
or physical deletion. Diagnostics remain read-only. Restore/data import
requires separate narrowly authorized identities and targets. The existing
approved schemas/accounts remain outside these requests.

#### Compatibility gates for both accepted server versions

Review the official references for
[generated columns](https://mariadb.com/docs/server/reference/sql-statements/data-definition/create/generated-columns),
[ALTER TABLE](https://mariadb.com/docs/server/reference/sql-statements/data-definition/alter/alter-table)
and [SQL mode](https://mariadb.com/docs/server/server-management/variables-and-modes/sql_mode).
These document SQL features and mode dependencies. Native execution on the
specific server builds remains a pending acceptance gate.

Use independent, owner-approved synthetic fixtures on MariaDB 10.5.29
(CentOS) and 13.0.2 (Windows). Fail closed until host/port, expected
database/dataset and authenticated identities are fixed in a separate
execution approval. Run these read-only diagnostics on that approved target
before and after the approved migration:

```sql
SELECT VERSION(), DATABASE(), CURRENT_USER(), @@SESSION.sql_mode,
       @@SESSION.foreign_key_checks, @@SESSION.check_constraint_checks,
       @@lower_case_table_names, @@SESSION.time_zone;
SELECT TABLE_NAME, COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_DEFAULT,
       EXTRA, GENERATION_EXPRESSION, COLLATION_NAME
  FROM information_schema.COLUMNS
  WHERE TABLE_SCHEMA = DATABASE() ORDER BY TABLE_NAME, ORDINAL_POSITION;
SELECT TABLE_NAME, INDEX_NAME, NON_UNIQUE, SEQ_IN_INDEX, COLUMN_NAME
  FROM information_schema.STATISTICS
  WHERE TABLE_SCHEMA = DATABASE() ORDER BY TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX;
SELECT TABLE_NAME, CONSTRAINT_NAME, COLUMN_NAME, ORDINAL_POSITION,
       REFERENCED_TABLE_SCHEMA, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME
  FROM information_schema.KEY_COLUMN_USAGE
  WHERE CONSTRAINT_SCHEMA = DATABASE()
  ORDER BY TABLE_NAME, CONSTRAINT_NAME, ORDINAL_POSITION;
```

Require 13 tables after upgrade, exact registered columns, defaults, CHECK
bodies, generated expressions and all key parts, and no unexpected stored
code. Verify raw SHOW CREATE output on both builds and normalize only
approved identifier casing for the version fingerprint. Do not require
server-rendered DDL bytes to match across different servers. Verify source
001/002 checksums and preservation of each original projection separately.
Update the verifier for generated expressions and composite PK order, the
diagram generator, Mermaid and SVG under later source authorization.

| Probe | Required outcome on both versions |
| --- | --- |
| SQL and QMYSQL mode | Exact DDL succeeds on verified schema 2 with enforced FK/CHECKs and approved strict session modes. Named CHECK replacement preserves existing v1/v2 rows and rejects invalid target/version/JSON inputs. Confirm CREATE/ALTER grants and SELECT-only catalog visibility with actual role identities. |
| Rank and priorities | Exact QByteArray round trip and DATE/decimal binding through QMYSQL. Test `00`, `1010`, `1 `, NUL, oversized rank, 0 and negative priority, signed maximum and overflow. SQL rank order agrees with C++ order. |
| Generated uniqueness | A second live TaskContext or quick marker for the same key fails; multiple tombstones or voided entries succeed. Replacement and undo restore uniqueness within one transaction. A different date and a different task remain independent. |
| FK and calendar | Reject wrong dataset and wrong-task correction links, nonexistent audit references and inconsistent closure states. Reject zero date, zero month/day, February 30 and a non-leap February 29. Round-trip leap day and local ISO date with different server/session time zones. |
| Fault and preservation | Test empty and populated schema-2 fixtures. Interrupt between each of journal steps 1–10 and after issuing DDL but before its acknowledgment. Probe backfill rollback, failed/unknown final commit, fresh verification and refusal to replay a partial attempt. Compare exact old projections and protected rows. |
| Cross-platform tooling | Exercise native Qt SQL drivers and server identifier casing. Validate LF migration resource checksum, CRLF tool output, UTF-8 notes and Windows paths with spaces. Test separate native backup/restore/restart on approved targets and retain exact commands and artifacts. |

### Receipt and concurrency contract for Stage B review

A version-3 operation uses one root and one operation ID. Store audit and
outbox within the same InnoDB transaction. During the schema-3 cutover,
write new commands in v3 and retain v1/v2 decoding and serialized bytes.
This table defines the logical wire fields. JSON uses explicit null,
canonical UUIDs, decimal strings for all int64 fields, ISO date strings
and ASCII rank strings. Keys and patches are emitted in stable order.

| Section | Required content |
| --- | --- |
| Header | Version, dataset ID, command ID, operation ID, root typed key, kind, UTC issue and recorded instants, resulting root revision, optional prior compensates/reapplies command IDs. The existing typed SQL root columns and revision agree with the payload. |
| Intent | For moves, source/destination effective group (No context tagged), source/resulting priority, old/new live assignment identity and rank, selected visible anchors, preview disposition for a removed link, view eligibility policy, and placement kind. For days/work, original date, zone and capture instant, affected marker/disposition/correction IDs, intent and lifecycle expectations. |
| Patches | A unique typed key for each mutable projection, before/after revision or absence, field mask, and exact logical before/after values. Keys are entity UUIDs for Task, Context, TaskContext and WorkEntry; the disposition key is task/date scoped by the dataset. Include unchanged root logical values when a child-only operation advances the root. Exclude derived generated columns. |
| Guards | Before/after typed row and revision witnesses, positive/negative membership predicates and ordered topology slices. Capture context visibility/revision, link identity/revision, bands, real and visible anchors, normalization participants and exterior boundaries. Record absence of link, marker or disposition where correctness depends on it. |
| Storage | CommandRecord beforeSnapshot stores before-side values/guards and afterSnapshot the full canonical envelope. LocalChange carries the same complete envelope. The adapter rejects mismatch between envelope and SQL metadata. Compensation and reapplication have their own receipts. |

A topology slice identifies a context/priority partition, the ordered IDs and
rank tuples in the guarded interval, and the immediate exterior witnesses.
Mark a missing end explicitly as head/tail, or both for an empty band.
Record source and destination witnesses with the moving row excluded when
resolving anchors, and store the before and after projected slices including
participants for compensation. Overlapping slices are evaluated as one
consistent simulated plan. Validation includes membership projected through
live links and context visibility. An insertion in a guarded gap, a phantom
in a formerly empty partition, and a changed context/link revision invalidate
the witness. Changes outside the guarded regions do not conflict solely
because they happened within the workspace.

1. A view creates a stable-ID intent from one coherent workspace generation.
   Capture source, visible anchor IDs/revisions and full-band gap witnesses.
   Recompute preview after view-mode changes. Dropping into No context
   explicitly previews clearing any assignment, including archived links.
   Pointer and keyboard paths use the same preparation path.
2. Acquire the existing database mutation lease before starting a transaction.
   Reload committed workspace state, revalidate the view predicate against
   fresh state, remove the moving row conceptually and resolve anchors.
   Check the exact previewed neighbor/priority and link removal. Reject stale
   observations rather than moving to a newly inferred gap. Compare context
   deletion's exact confirmed impact set, including link revisions.
3. Prepare and validate all patches as one simulated state. Enforce positive
   revisions and checked increment with no overflow. CAS-update the root,
   insert the immutable CommandRecord, then write child patches in FK-safe
   order. Clear/tombstone a previous live link or void a live quick marker
   before installing its replacement. Insert corrections after the referred
   row exists. For multi-task normalization use deterministic key order and
   retain untouched priorities. Insert LocalChange last and commit once.
4. Undo/redo uses the expected receipt side, normalizes no positions, and
   rechecks the same topology and predicate rules. Compare exact masked
   values and effective membership. Infer expected revisions from the
   original side plus a **verified** session revision chain per key. A chain
   edge is accepted only when the committed receipt's actual before revision
   equals the prior known revision and logical preconditions match. On any
   discontinuity invalidate older dependent history for that key. A later
   successful command that merely observed an external edit must not mask
   it. Validate the hypothetical result against the opposite side's logical
   placement, using new revisions for changed rows. Restore order and links
   atomically, reporting a conflict instead of relocating a stale task.
5. Undo/redo of day/work commands preserves original date and zone.
   Append correction audit for each void or reactivation and keep immutable
   work payloads. A replacement session is another identified row. On inverse
   operations reapply void projections by CAS and preserve correction rows.
   For day redo use the original logical closure identity as provenance and
   the new command as lastCommandId. Compensation restores logical fields
   exactly, with advanced revision, timestamps and audit stamps. The visible
   current day changes only when it matches the affected date or task lifecycle
   changed. Session history moves after a confirmed commit only.
6. Two supported writers serialize under the lease. A second command
   against an old gap, marker or closure fails its guard or returns a
   verified idempotent no-op for the same logical intent, never duplicate
   write. On lost commit acknowledgment clear tentative session state,
   reconnect and check operation ID against both CommandRecord and LocalChange.
   Report observed outcome, refresh authoritative state and require fresh
   intent before retry. Never infer rollback from timeout or connection loss.

Required receipt fixtures include a cross-context move with normalization
and exact inverse; drop into No context while already effectively unassigned
with an archived FK; empty-gap races; a newly completed or archived anchor;
undo with an inserted intervening row; a local revision chain with an
external edit in its middle; correction redo after a different quick marker
asserts uniqueness; and commit loss with the operation observed or absent
after reconnect. Fault injection after each CAS/audit/outbox boundary must
leave the entire pre-state and session cursor intact for known rollback.

### Daily presentation boundary and remaining product decisions

The Stage A design retains Worked Today and Completed controls, Done for Today / Resume
Today actions and a simple task history with Add work entry and Correct entry.
An additional entry has the captured date and optional note. A correction
voids an entry and optionally replaces it on that same date. Correcting a
completion event goes through lifecycle commands. Timers, session intervals,
duration, date editing, reporting and schedule integration are deferred.
A checked indicator with remaining sessions after quick-marker removal points
to history. A closed day requires Resume for adding new work. The existing
permission rules for archived organizational branches keep applying.

| Decision for owner review | Recommended default and reason |
| --- | --- |
| Rank storage and local bound | Adopt the proven dyadic scheme, signed int64 priority, 128 bytes and at most 64 existing rows per repair. Rare dense failures are explicit. Seed old rows by UUID to avoid a giant initial collision set. |
| Archived and hidden targets | Preserve keys on archive/restore and use UUID ties. Include all non-tombstoned tasks in a full effective band, use exact nearest hidden neighbors, and append in the retained priority band for visually empty groups. Collapsed headers mean end. This keeps existing ranks meaningful. Link removal on every No context drop is already approved. |
| Context naming and direct moves | Allow duplicate display names with stable-ID disambiguation in pickers and preview. Append direct context/priority changes to their new band because these commands supply no anchor. |
| Calendar setting | Persist a device-initialized per-user IANA zone, verify Qt mappings on native builds, require a valid explicit choice if unresolved, and confirm original intent for dialogs crossing midnight or changing zones. Day state identities stay task/date. |
| Closed-day presentation and correction | Default to canonical order with a closed badge and optional closed-only view. Reopen preserves day closure; Resume removes it. Permit correcting prior work even if the day is closed, including removing its last live work marker. Disposition and work answer different questions. |
| Legacy completions | Retain and display historical complete/reopen events from CommandRecord when requested, with legacy timestamps and no fabricated local dates. New lifecycle changes use WorkEntry completion events. |
| Receipt root and mode policy | Advance the Task revision/timestamp on child commands to preserve compatibility with the existing audit root model. Require checked session date modes for schema 3, with no global setting changes. Confirm the strategy after isolated native compatibility evidence. |
| Native target and privileges | Use separate fresh fixtures and a separate restore target per server. Exact identities, grant commands, backup procedure and write execution remain later approvals. |

### 2026-11-22 Stage A evidence and limitations

- `git status --short --branch` and `git rev-parse HEAD` verified a clean
  starting tree at the baseline above. `git hash-object migrations/mariadb/*.sql`
  matched the previously recorded 001 and 002 blob IDs.
- An offline `python3 -` check used standard-library Fraction arithmetic.
  It confirmed canonical byte order for all 63 interior 1/64 grid points
  and verified 2,080 midpoint pairs over all 65 grid endpoints. It compared
  16,640 normalization cases (same bound pairs, n=1 through 8, precision
  limit 6) with explicitly enumerated interior points, including minimal
  precision and exact-fill endpoint assertions. Worked vectors covered
  non-grid and exact-grid endpoints, 128/129-bit exhaustion, and all 2,016
  eligible windows in the deterministic refusal fixture.
- A static check found eight DDL statements in the proposed order (four
  CREATE and four ALTER). This establishes statement inventory only.
  The migration SQL, QMYSQL binding, timezone mapping and compatibility
  gate remain unexecuted on both server versions.
- `git diff --check` and a direct `python3 -` UTF-8, LF, code-fence and
  relative-link check passed. Only this milestone changed. No application
  build or CTest was run for documentation-only work.

### Historical approval request — Stage A exit and Stage B entry (approved)

Approve the Stage A specification and record the recommended defaults or
your changes to the remaining product decisions. Separately authorize
Stage B source work on `jb_20261122_ms1p3`. Stage B would add the reviewed
rank primitive, context/assignment commands, schema-3 migration source,
receipt infrastructure, schema diagrams and focused offline tests. Changes
are reviewable in Git and recoverable by ordinary source edits. Verify
against the rank vectors, context and receipt fixtures, immutable migration
checksums, and updated diagrams before the Stage B exit review. Database
execution, fixture provisioning, grants, restore and subsequent stages
remain separate checkpoints. The MariaDB compatibility findings must be
recorded from separately approved isolated runs before relying on 003
for a deployment.

### Final Stage A refinement — rank length boundaries

In these vectors `0^n` means exactly n ASCII zero bytes. The caret, exponent
and concatenation notation are outside the encoding. Validate the original
byte count and alphabet before accepting a persisted or external token.
Only the arithmetic encoder strips trailing zero bits.

| Vector | Bytes | Expected |
| --- | ---: | --- |
| `0^126 + 1` | 127 | Accept. Value 2^-127. Canonical round trip returns the original bytes. |
| `0^127 + 1` | 128 | Accept. Value 2^-128. Canonical round trip returns the original bytes. |
| `0^128 + 1` | 129 | Reject on length. It represents an exact dyadic but exceeds the Phase 1.3 ceiling. |
| `0^126 + 10` | 128 | Reject as noncanonical trailing zero. It represents the same value as the 127-byte token. |
| `0^127 + 10` | 129 | Reject the input. Arithmetic results of this representation reduce to the 128-byte token before their limit is checked. |
| `0^126 + 11` | 128 | Accept. This extension of the 127-byte token sorts after it. |
| `0^127 + 0x80` | 128 | Reject a byte outside the encoding alphabet. |

The three accepted values above sort in the order `0^127 + 1`,
`0^126 + 1`, `0^126 + 11`. The midpoint from head sentinel 0 to the
127-byte token produces the valid 128-byte token. The midpoint from 0 to
the 128-byte token needs 129 bytes and enters bounded normalization. The
midpoint between `0^127 + 1` and `0^126 + 11` has raw numerator 4 at
precision 129 and reduces to the valid 127-byte token. This checks that the
arithmetic length gate runs **after** reduction. With one existing row and
no exterior rows, head normalization assigns `01` to the incoming row and
`1` to the existing row. The C++ and QMYSQL parity fixtures must use the
full bytes, including the leading zeros. SQL must reject oversized values
under the required strict session mode and reject wrong alphabets or
trailing zeros via the rank CHECK.

### WorkEntry correction through undo and redo

Consider a task with session W1 (note “draft”), recordedAt 1000 and
localRevision 1 on the captured date. Correct its note to “review” using
command C at UTC 1100. The annotations below are projection values
`(voidedAt, voidedByCommandId, localRevision)`. Each command is committed
as one transaction with the Task root revision advance, CommandRecord,
WorkEntry patches and LocalChange.

| Committed operation | W1 original session | W2 replacement session | Immutable correction rows appended |
| --- | --- | --- | --- |
| Correct C at 1100 | `(1100,C,2)` | Insert with recordedAt 1100 and `(NULL,NULL,1)` | C1 targets W1. C's receipt records W2 as its replacement. |
| Undo U at 1200 | `(NULL,NULL,3)` | `(1200,U,2)` | U1 targets W1 (reactivation), U2 targets W2 (void). U compensates C. |
| Redo R at 1300 | `(1300,R,4)` | `(NULL,NULL,3)` | R1 targets W1 (void), R2 targets W2 (reactivation). R reapplies C. |

C1, U1/U2 and R1/R2 are separate `kind='correction'` WorkEntry rows,
each with its own ID, recordedAt, the original work date/zone, its
own commandId and a same-task `correctsEntryId` referring to a session.
The receipt names the effect of each correction row. These rows keep
`voidedAt` and `voidedByCommandId` NULL permanently and are excluded from
Worked Today derivation. Undo and redo change the session projections and
append audit. They leave the original session and correction payloads,
recordedAt and commandId intact. The adapter rejects a correction of a
correction row. The same inverse pattern without W2 applies to a void-only
correction. Completion events remain under lifecycle commands.

For `workTimes`, set or clear the two void fields together in one UPDATE.
For a void, use the command's recorded UTC millis floored at the affected
entry's recordedAt, so a backward wall clock cannot violate the CHECK.
Preserve raw command timing in the audit envelope. Every live or correction
row has a NULL pair. Keep the original capture date and zone even when
compensating on a later calendar day. The command FK refers to the new audit
root when setting a void. Verify the expected pair, revisions and marker
uniqueness before any projection changes. If reactivation would conflict
with a newer live quick marker, reject the whole inverse transaction under
the receipt guard. Native tests must reject half-null pairs, void dates
earlier than recordedAt and attempts to void a correction row even with an
otherwise valid timestamp and command FK. Verify the full sequence above
including all five immutable correction rows, revision increments, surviving
work and restart persistence.

### MariaDB compatibility details and fallback gate

Run the exact candidate and the following test cases independently on MariaDB
10.5.29 and 13.0.2, through the native QMYSQL connection used by the adapter.
Future execution requires individually approved fixtures, each with a
synthetic schema-2 baseline, captured original projections, canonical UUIDs
and fresh test data. Keep CHECK/FK enforcement on. Use a new fixture for an
alternate DDL candidate and preserve rejected attempts.

| Version-sensitive area | Exact isolated test and expected result |
| --- | --- |
| CHECK replacement, DDL 05/06 | On a populated schema-2 fixture run the exact ALTERs with `DROP CONSTRAINT name` and named table-level `ADD CONSTRAINT ... CHECK` in the same ALTER. Compare original command/outbox projections byte for byte. Inspect SHOW CREATE TABLE for absence of replaced V2 names, presence of all V3 names, and retained `commandLifecycleTargetV2`. With all other columns and FKs valid, insert a V1 task root, V2 organizational root and V3 Context root (all succeed). Attempt zero/two root IDs, V2 Context root, V2 `day-close`, V3 Context `complete`, payloadVersion 4 and invalid JSON (each fails). For LocalChange use a known existing operationId from a matching test command with no outbox row yet, so the unique/FK constraints cannot explain a failed CHECK. |
| Indexed generated columns, DDL 02/07 | Inspect COLUMN_TYPE, EXTRA, GENERATION_EXPRESSION and index parts. In approved strict sessions with `PAD_CHAR_TO_FULL_LENGTH` off and on, test the same canonical full UUID and conditions used by the `CASE ... RTRIM(taskId) ... END` expressions. The generated value is byte-identical in both modes for a live link/quick marker and NULL for its tombstone/void. With valid other fields, issue a second active link for the same task in a different Context and a second live quick marker for the same task/date. Each fails on its named unique key. Tombstone/void the first, retry the second (succeeds), then attempt reactivation of the first (fails). Repeat a void/replacement and roll back, verifying both rows against pre-state. Two independent history rows with NULL generated key and same unique prefix coexist. A quick marker on another date or task succeeds. |
| Composite FKs, DDL 02/05/06/07/08 | Verify ordered child and parent key parts in KEY_COLUMN_USAGE, explicit parent unique keys and child BTREE left prefixes in STATISTICS, matching ASCII collation/length and InnoDB engine. Verify constraint names remain unique across the schema for 10.5. Using synthetic tasks T1/T2 in dataset D1 and independently seeded dataset D2 in a dedicated constraint-only fixture, attempt (D1,T1, Context from D2), a WorkEntry from D1 referencing a D2 command, a correction for T1 targeting an existing T2 entry, and a disposition referencing a D2 task with D1. Each fails on the intended FK. Repeat with correctly scoped identities (succeeds). The synthetic D2 case tests raw constraints in isolation from the single-dataset application verifier. Verify nullable optional references succeed when their CHECK allows NULL. Verify restrictive delete using an otherwise removable synthetic parent with a referencing child, under separate explicit destructive-test authorization only. |
| Driver and catalog behavior | Bind the exact rank boundary bytes and date values from this specification using prepared parameters. Inspect lengths, HEX and order on successful reads. Reject 129-byte tokens under strict mode. Compare every original projection and the complete structural manifest. Check narrow SELECT-only visibility separately. Record each native diagnostic, vendor code/SQLSTATE when rejected and observed row state. |

Expected failures must identify the named constraint or demonstrate by
controlled single-field substitution that the intended constraint rejects the
row. Roll back probe transactions. For migration tests, preserve the journal
and the actual schema separately because DDL can commit independently.
Reference MariaDB's documentation for
[CHECK syntax](https://mariadb.com/docs/server/reference/sql-statements/data-definition/alter/alter-table),
[indexed generated columns and mode consistency](https://mariadb.com/docs/server/reference/sql-statements/data-definition/create/generated-columns)
and [foreign-key restrictions](https://mariadb.com/docs/server/ha-and-performance/optimization-and-tuning/optimization-and-indexes/foreign-keys).
The proposal uses named table-level FK clauses and ordinary indexed columns
for the FK paths. Generated columns participate in uniqueness only.

There is no evidence yet that either version requires a fallback. If named
CHECK replacement fails, first distinguish a syntax rejection from a
baseline name or grant mismatch. For a confirmed combined-ALTER limitation,
a candidate for review may put ADD COLUMN and its indexes/FK in a preceding
ALTER and keep each table's CHECK drop and add together in a dedicated
ALTER, with a revised step journal and no intermediate schema accepted by
runtime. If neither form preserves enforced CHECK replacement, stop for
migration redesign. If persistent generated-key syntax or index
compatibility fails, first review a portable spelling/type with the same
semantics. A materialized nullable key is a redesign candidate only if a
reviewed null-safe CHECK enforces equality to the same CASE result
(`keyColumn <=> CASE ... END`), the same unique index remains, and every
write and compensation updates the projection atomically. If a composite
FK fails, inspect column types, collations, constraint names and key
ordering, then revise the candidate DDL to match and retest. Do not remove
the FK or substitute a single-column key. Every fallback requires review
and a new candidate checksum and target; none runs automatically or bypasses
constraints.

### Stage B approval boundary

The later owner authorization for Stage B grants **source, documentation and
database-free validation only**. It grants no migration execution,
schema/database provisioning, account or privilege changes, database-backed
tests, fixture restores or writes to preserved databases. Existing and
restored databases and their accounts, backups and evidence are excluded
from the compatibility fixtures. Each future database operation needs
its own explicit approval naming host/port, schema, account, exact SQL or
command, expected state changes, verification and recovery. Any approved
isolated test runner must fail closed before connection or writes if its
explicit authorization and target configuration are absent or mismatched.
Ordinary Stage B CTest must exclude database integration tests regardless
of inherited settings. Stage B cannot start solely from approval of this
refinement.

Refinement verification used an offline `python3 -` check with Fraction
arithmetic for seven boundary vectors and three exact midpoint cases, plus
a direct evaluation of the workTimes predicates for the three projection
states and four invalid states. UTF-8/LF, whitespace, fence and relative
Markdown link checks and `git diff --check` passed. No SQL or build/test
targets were executed. No additional architectural blocker was found in
the documentation review. Native DDL compatibility is still an isolated
execution gate, and Stage B source work still requires owner approval.

## Stage B — Contexts and shared persistence

**2026-11-23 status — Source delivered for owner review.** The owner accepted
Stage A and its recommended defaults and authorized Stage B on
`jb_20261122_ms1p3`. Stage B began from a clean tree at
`af3591e483bd91c4748392f879fbb1b7158c0978`. The original planning and
Stage A records above remain historical. No MariaDB connection, SQL
execution, migration, privilege change, provisioning or database-backed
test was performed. No Git publication was performed.

### Implemented and deferred

- Shared C++ rank encoder, syntax validation, exact midpoint arithmetic and
  deterministic seeding. Bounded window normalization uses byte/limb arithmetic
  and rejects without writes when no valid position exists. The shared code
  serves Context order and destination/initial task ranks required in B.
- Context create, rename, button ordering, archive/restore, confirmed
  deletion, and chronological undo/redo. Archive retains links and keys.
  Deletion's transaction checks the confirmed live link set and tombstones it
  with the context. Undo reactivates the same IDs when guards still match.
- Task primary assignment sets, replaces or clears the link in place within
  the same workspace transaction as the task rank and journal. An explicit
  No context selection can clear an archived assignment. The persistent desktop
  has a Context menu, a task Set Context picker, and a Group by Context view
  using contiguous rows and the Context column. Archived assignments show in
  the tooltip or in the archive-inclusive view. Group order uses rank/UUID,
  task priority/rank/UUID, and No context last. Header rows, insertion feedback
  and drag/keyboard task reorder belong to D. Priority editing belongs to C.
- Workspace command receipts now support a root plus revisioned participant
  patches, assignment provenance, typed dependency witnesses and guarded
  placement intervals. A transaction validates before/after projections,
  persists root and audit, applies prevalidated participant CAS writes with live
  link clearing before activation, and writes the identical audit envelope to
  LocalChange. Revision history does not accept a later observed external
  revision as part of a verified session chain. Known rollback preserves the
  cursor. A schema-3 commit acknowledgment loss clears history and defers
  operation lookup until an explicit Reload makes a fresh connection and
  compares the operation's audit and outbox payloads in the same dataset.
- Source declares all approved 003 DDL, including WorkEntry and
  TaskDayDisposition. Work and day application commands and their Qt controls
  belong to E. Legacy completion/reopen remains functional through the audit
  path at this stage. Schema-2 desktop compatibility is retained for source
  regression and existing installations. It opens without applying 003.
  Schema 3 uses receipt version 3. The v1/v2 audit data and runtime decoding
  paths remain available. Full drag intent and daily receipt fields follow
  their feature stages.
- Ordinary CTest contains no live integration entries, even with either old
  DB-test cache option ON. Existing Phase 1.1/1.2 live test binaries remain
  buildable for their separate historical operator procedures. Offline test
  fixtures exercise rejection paths and mocks only.

### Source schema and migration limits

`003_ContextsAndDailyWork.sql` matches the eight Stage A DDL statements,
with SHA-256
`86e4a84969a6eb36e77682ef2b8410546dbd511607a11840c817568c294abf32`.
The runner includes version-aware catalog and journal validation, the schema-2
projection digest using SQL HEX of each old field, a transactional UUID-ordered
rank backfill and numbered journal transitions. The CLI verifies in a fresh
connection after a confirmed 003 apply. Step failure, incomplete history and
unknown commit stop and leave recovery to review. There is no automatic replay
or down migration. Migration 003 application is restricted in source to the
proposed disposable `taskcompass_phase13_test` loopback target with the same-name
migration principal and explicit expected dataset/fingerprint. An isolated
desktop session has its own proposed principal `taskcompass_phase13_app`.
No account or schema exists by implication. Backup and exact grant preflight
remain operator procedure prerequisites for future isolated approvals.
Deployment to an existing development database is outside the Stage B CLI
application path and requires separate review.

The old migrations and `SchemaManifest.json` are unchanged. Version 3 uses
`Schema3Manifest.json` so the accepted schema-2 artifact retains its checksum.
The cumulative diagram and registry were regenerated from 001–003. The
Markdown includes exact CHECK expressions, generated-column definitions,
composite keys, index order and FK scope. The standalone SVG presents fields,
keys and FK relationships and is intended for zoom in an XHTML-capable browser.
Its 13 tables, 130 columns, 32 FK edges and two logical links match the source.
The first headless render failed under the command sandbox with
`sandbox_host_linux.cc:41 ... Operation not permitted`. It succeeded through
escalated local rendering with the Chromium sandbox enabled. The full and detail
screenshots were inspected. The full diagram fit inside the overview with its
self-edges and right-most tables visible; individual fields are best inspected
at native size. No renderer package was installed.

### Changed-file inventory

- Build registration: `CMakeLists.txt`.
- Domain: new `src/domain/{Context,FractionalRank}.{h,cpp}`; updated
  `src/domain/Task.{h,cpp}`.
- Application: new `src/application/ContextCommand.h` and
  `ContextCommands.cpp`; updated `CommandService.{h,cpp}`,
  `CommitOutcomeUnknown.h`, `OrganizationCommand.h` and `WorkspaceRepository.h`.
- Desktop: `src/desktop/persistent/PersistentMain.cpp`,
  `PersistentTaskController.{h,cpp}`, `PersistentTaskFilter.cpp`,
  `PersistentTaskModel.{h,cpp}` and `PersistentTaskWindow.{h,cpp}`.
- Storage: `src/infrastructure/storage/DatabaseConfig.{h,cpp}`,
  `DatabaseConnection.cpp`, `MariaDbWorkspaceRepository.{h,cpp}`,
  `MigrateMain.cpp`, `MigrationRunner.{h,cpp}`, `Migrations.qrc` and
  `WorkspaceCodec.{h,cpp}`. New migration source and version-3 manifest under
  `migrations/mariadb/`.
- Tests: new `tests/ContextStageTests.cpp`; updated
  `tests/DatabaseSchemaTests.py`, `MemoryWorkspaceRepository.h` and
  `WorkspaceCodecTests.cpp`.
- Documentation: `docs/DataModel.md`,
  `docs/diagrams/{DatabaseSchema.md,DatabaseSchema.svg,GenerateDatabaseSchema.py}`
  and this milestone. Earlier milestones, accepted evidence and scripts are
  unchanged.

### Exact database compatibility work requiring separate approval

On **each** MariaDB 10.5.29 and 13.0.2 native platform, approve the actual
loopback port, proposed fresh `taskcompass_phase13_test` schema, migration
and runtime accounts, exact grants, installation of synthetic schema-2 fixtures,
and a retained pre-operation export. Separately authorize any write or restore
case and its fresh destination. Set only the reviewed per-process
`TASKCOMPASS_PHASE13_TEST_DB_*` identity and use the documented secret
mechanism. Review the environment report before the run. The following are
candidate commands with placeholders, **not executed**:

```bash
TaskCompassMigrate --phase13-test --verify --to-version 2
TaskCompassMigrate --phase13-test --apply --to-version 3 \
   --expected-dataset '<approved-dataset-uuid>' \
   --expected-baseline-fingerprint '<approved-schema-2-fingerprint>'
TaskCompassMigrate --phase13-test --verify --to-version 3
```

1. Use the Stage A compatibility SQL diagnostics to compare SHOW CREATE,
   ordered FK/index parts, generated expressions, CHECK bodies/defaults
   and exact catalog counts. Test SELECT-only visibility, account grants,
   SQL modes and name casing. Verify journal versions 1–3, attempts 2 and 3,
   003 checksum, step 10 completed, exact original projections and default
   priority/rank values in both empty and populated fixture runs.
2. Reproduce the Stage A named CHECK replacement, generated-column
   PAD_CHAR_TO_FULL_LENGTH/NULL uniqueness tests and cross-dataset/wrong-task FK
   probes with otherwise-valid fixture data. For every expected failure,
   verify the named CHECK, key or FK and exact equal before/after projections.
   Bind and read all 127/128/129-byte rank vectors, signed maximum priority,
   zero/invalid dates and valid leap days through native QMYSQL.
3. Inject failures after attempt reservation, after each DDL before
   acknowledgment, within backfill, before final metadata commit and during
   commit acknowledgment. Inspect actual DDL and journal on a fresh connection.
   Verify refusal to resume, and preserve failed fixture and artifacts.
4. Through the isolated runtime principal only, compare context-create/order,
   archived linkage, reassignment, context delete/undo/redo and task ranks
   with expected receipts and unchanged protected rows. Inject participant
   and outbox failures, run concurrent same-gap and conflicting assignments,
   verify commit recovery in both recorded/absent cases, and compare exact
   pre-/post-restart state. Native GUI, restore and end-to-end cross-platform
   acceptance remain later gates. Stage A's fallback controls apply to every
   incompatibility.

Live operation scopes, concrete grant statements and target identities are
pending separate review; these candidate commands are not approval to execute.

### Approval Requested — Stage B exit and Stage C entry

Review the Stage B source and offline evidence, then explicitly approve its
exit and separately authorize Stage C source work if accepted. No Stage C
work or database execution follows from the Stage B authorization. Any
request to run an isolated native case must specify exact host/port, schema,
account, statements, expected modifications, verification and recovery before
execution. Current compatibility risks are the two untested native MariaDB
DDL/driver combinations, the generated expression catalog spelling,
session modes, and real CAS/DDL/acknowledgment fault behavior. Native Windows
build and GUI are pending. The in-memory and offscreen results do not establish
database or Windows behavior.

### 2026-11-23 Stage B database-free validation

Commands used on CentOS Stream 9:

```bash
cmake -S . -B /tmp/taskcompass-stageb-build \
   -DTASKCOMPASS_ENABLE_DB_TESTS=ON -DTASKCOMPASS_ENABLE_PHASE12_DB_TESTS=ON
cmake --build /tmp/taskcompass-stageb-build -j 8
scripts/environment-report.sh --build-dir /tmp/taskcompass-stageb-build \
   --output-dir /tmp/taskcompass-stageb-evidence --context phase1.3-stage-b-offline-final
ctest --test-dir /tmp/taskcompass-stageb-build --show-only=json-v1
ctest --test-dir /tmp/taskcompass-stageb-build --output-on-failure -j 6
python3 docs/diagrams/GenerateDatabaseSchema.py --manifest-only
python3 docs/diagrams/GenerateDatabaseSchema.py
python3 docs/diagrams/GenerateDatabaseSchema.py --check
python3 tests/DatabaseSchemaTests.py
sha256sum migrations/mariadb/00*.sql migrations/mariadb/SchemaManifest.json
git diff --check
git status --short --branch
```

Both legacy cache options were deliberately set ON to verify that they could
not register either live suite. CMake reported them unused. The JSON CTest
inventory had 31 entries and contained neither live integration binary.
The final build succeeded with GCC 11.5.0 and Qt 6.10.3. Final CTest passed
**31/31** in 75.25 seconds, with zero failures or skips, including old
prototype/application/model/codec tests, offline script fixtures, and the
new context/rank/receipt/preview checks. The direct schema verification and
all six diagram tests passed, including the SVG's embedded constraint and
index inventory. The environment reporter preserved
`/tmp/taskcompass-stageb-evidence/environment-2026-11-23T090258.520719_0000-ad794997.json`,
build notes, and no connection-derived server metadata. Final build/CTest logs
and overview/detail screenshots are in the same temporary evidence directory.

An earlier build caught a switch-case initialization issue in the impact
guard, fixed by scoping the deletion case. The first full offline run passed
29/31. The existing codec test expected version 3 to be unsupported, and a
new test used Qt's mutable JSON lookup to check for absence. The tests now
probe unsupported version 4 and use explicit key presence. The corrected
focused run passed 4/4 before the final 31/31 result. No database-backed
suite or native Windows build was run.

Verified SHA-256 values remain
`bb901d7580398893b5c04ee263f813b9d05873eb4bae08e0daf377faf73b0ea0`
for 001,
`7de311935843e4fc04cbca74d025d9f38986a4154d70bdd29b35a2820f87b736`
for 002, and
`9d7328b58902fd135c1433e62695274e677d2e91ad02561a419323f395e76755`
for the accepted v1/v2 schema registry. The working tree contains the Stage B
inventory above. Prior accepted evidence files have no diff.

### 2026-11-23 focused Stage B acceptance review

Reviewed the pushed source at `861f112af786d5cabc5d5dc2e01a0d54f0ad8811`
on `jb_20261122_ms1p3`. The local and remote-tracking refs agreed and
the starting worktree was clean. Stage B acceptance remains pending.

| Area | Review result |
| --- | --- |
| Context atomicity | Repository acquires the mutation lease, loads fresh state in one transaction, compares the expected receipt projection, CAS-writes root and participants, then commits with audit and outbox. Participant writes clear a live link before activating its replacement. A known failure rolls back before the session cursor moves. |
| Delete, restore and assignment | Delete compares the exact confirmed live link set and tombstones context and links. Archive/restore preserves links and sort keys. Undo restores the original identifiers only if the topology and one-primary-link invariant still hold. The new fixture checks a two-link rollback and rejects the entire inverse when another session has already reassigned one task. |
| Rank and receipts | Reviewed unsigned ASCII ordering through canonical validation, head/tail sentinels, strict exterior bounds and the capped normalization window. Endpoint and touched participant guards recheck before and after slices. The existing tests exercise boundary lengths, exhausted ranks, bounded rejection, normalized undo, stale witnesses and independent bands. The unknown-commit recovery path refreshes a verified dataset and compares the correlated audit/outbox envelope. Native InnoDB fault injection remains unexecuted. |
| Schema 2 | Desktop startup and repository operations select the verified schema version. The schema-2 branch uses its existing manifest and column/target shapes, performs no context reads, disables context controls and writes version-2 payloads without priority/rank fields. The review restores the exact schema-2 column metadata query by selecting generated-column metadata only for schema 3. This is source plus database-free legacy regression evidence. Live QMYSQL compatibility was not exercised. |
| Migration 003 | Desktop and repository call read-only verification. The default CLI prints migration 001. Preview of 003 returns embedded bytes with no connection. Apply requires version 3, the explicit Phase 1.3 fixture flag, reviewed UUID/fingerprint and the dedicated fixture realm. The runner rechecks the authenticated identity, schema-2 version and fingerprint before journaling. Added process tests refuse omitted fixture metadata and Phase 1.1/1.2/development targets before opening a connection. |

Corrective source changes are local. The context picker maps the selected
row directly to a context ID rather than resolving the dialog's returned
caption with a text lookup. If a literal context name matches a generated
disambiguation caption, the dialog displays distinct ID-qualified choices.
The offscreen regression selects that literal context and verifies the
resulting assignment. Other changes are the schema-2 catalog query isolation,
migration CLI rejection cases and multi-record deletion/inverse tests.

Changed files for this review are
`src/desktop/persistent/PersistentTaskWindow.cpp`,
`src/infrastructure/storage/MigrationRunner.cpp`,
`tests/ContextStageTests.cpp`, `tests/OrganizationDesktopTests.cpp` and
this milestone. No commit or push was performed.

#### Preservation evidence

```bash
git rev-parse HEAD origin/jb_20261122_ms1p3
git diff --exit-code 7849827 HEAD -- \
   migrations/mariadb/001_PersistentTaskFoundation.sql \
   migrations/mariadb/002_OrganizationalManagement.sql \
   migrations/mariadb/SchemaManifest.json \
   docs/milestones/Phase1.1.md docs/milestones/Phase1.2.md 'docs/Phase1.2*' \
   scripts/phase11 scripts/phase12
sha256sum migrations/mariadb/00{1,2}*.sql migrations/mariadb/SchemaManifest.json
python3 docs/diagrams/GenerateDatabaseSchema.py --check
git diff --check
```

Both refs showed the pushed revision above. The preservation diff was empty.
The SHA-256 values matched the hashes recorded in the Stage B validation above.
The diagram check verified 13 tables, 130 columns, 32 SQL FKs and two logical
references. Affected historical evidence, migrations and registry also have
no working-tree diff. No SQL or database connection was attempted.

#### Windows MSYS2 UCRT64 gate

Native execution is pending access to Windows. `uname -a` identified this
session as CentOS Linux. `vmrun list` showed zero running VMs. A Windows 10
VM is present but powered off. The historical host `feldria-w10` did not
resolve in the current environment and has no configured SSH guest access
here. No VM boot, guest login or network database access was attempted.
Linux and mocked Windows cases are recorded as offline evidence only.

For the native run, use a separate Windows checkout containing the pushed
revision and the same review corrections. The source/test-only review patch
is `/tmp/taskcompass-stageb-review.patch` on the Linux host, SHA-256
`568ae64baa9dea5d4bdba6d72e4c21b8a2010af52b81497a872551fcc86e65cf`. In an isolated
checkout at the exact pushed revision, check and apply that patch if it is
not already present. Do not overwrite an existing checkout. Then run this
block from native UCRT64 Bash:

```bash
set -euo pipefail
test "${MSYSTEM:-}" = UCRT64
git rev-parse HEAD
git status --short --branch
git diff --check
for key in "${!TASKCOMPASS_@}"; do unset "$key"; done
unset MSYS2_ARG_CONV_EXCL MSYS2_ENV_CONV_EXCL
buildDir=$(cygpath -m "$(mktemp -d)")
cmake -S . -B "$buildDir" -G Ninja -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON \
   -DTASKCOMPASS_ENABLE_DB_TESTS=ON -DTASKCOMPASS_ENABLE_PHASE12_DB_TESTS=ON
cmake --build "$buildDir"
bash scripts/environment-report.sh --build-dir "$buildDir" \
   --output-dir "$buildDir/evidence" --context stage-b-native-ucrt64
ctest --test-dir "$buildDir" --show-only=json-v1 > "$buildDir/evidence/ctest-inventory.json"
python - "$buildDir/evidence/ctest-inventory.json" <<'PYTHON'
import json
from pathlib import Path
import sys
names = {item["name"] for item in json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["tests"]}
assert not names.intersection({"MariaDbIntegrationTests", "OrganizationIntegrationTests"})
assert {"ContextStageTests", "OrganizationDesktopTests", "WorkspaceCodecTests"} <= names
PYTHON
ctest --test-dir "$buildDir" --output-on-failure \
   --output-log "$buildDir/evidence/ctest.log"
```

Record the actual source revision or patch checksum, configure/build
results, native test counts, test failure messages, and the environment
report. The old cache opt-ins are intentionally set ON as a guard regression.
The CTest inventory check stops before execution if either database
integration binary appears. No database setup, service or connection is
part of this procedure. MariaDB 003 compatibility and schema-2 live runtime
testing remain separate approvals.

#### Acceptance checkpoint

The existing Stage B approval request remains open. Native UCRT64 evidence
is outstanding, so the focused review cannot establish Stage B acceptance
yet. No Stage C or database work is authorized by this review.

#### Linux rerun for the focused review

```bash
cmake -S . -B /tmp/taskcompass-stageb-review \
   -DTASKCOMPASS_ENABLE_DB_TESTS=ON -DTASKCOMPASS_ENABLE_PHASE12_DB_TESTS=ON
cmake --build /tmp/taskcompass-stageb-review -j 8
ctest --test-dir /tmp/taskcompass-stageb-review --show-only=json-v1
ctest --test-dir /tmp/taskcompass-stageb-review \
   -R 'ContextStageTests|OrganizationDesktopTests|WorkspaceCodecTests' --output-on-failure
scripts/environment-report.sh --build-dir /tmp/taskcompass-stageb-review \
   --output-dir /tmp/taskcompass-stageb-review-evidence --context stage-b-focused-review-final
ctest --test-dir /tmp/taskcompass-stageb-review --output-on-failure -j 6
git apply --reverse --check /tmp/taskcompass-stageb-review.patch
```

The initial focused selection passed 3/3. The subsequent full run before
the added two-link case passed 31/31 in 78.08 seconds. Configure reported
both obsolete DB-test options unused, and the CTest inventory had 31 entries
and neither live integration binary. The final environment report is
`/tmp/taskcompass-stageb-review-evidence/environment-2026-11-23T173207.869743_0000-6181f612.json`.
It records CentOS Stream 9, GCC 11.5.0, Qt 6.10.3 and no server query. The
review patch passes a reverse dry-run against the current working tree.

The final corrected build succeeded. Full database-free CTest passed
**31/31 in 76.02 seconds**, including the two-link checks, the context picker
regression and the pre-connection CLI refusal cases. Build and CTest logs are
`/tmp/taskcompass-stageb-review-final-build.log` and
`/tmp/taskcompass-stageb-review-final-ctest.log`. The final
`git diff --check` passed. The working tree contains only the five review
files listed above.

#### Numbered native Windows validation scripts

The owner requested numbered scripts for the pending Stage B Windows run.
From a clean native MSYS2 UCRT64 checkout that includes these scripts and the
review corrections pushed at `ac2bf59`, run in order:

```bash
bash scripts/phase13/01-build.sh
bash scripts/phase13/02-test.sh
```

Stage 01 configures and builds in a fresh ignored subdirectory under
`build-ucrt64-stage-b/`. It records the source revision, build logs and offline
environment report. Stage 02 selects that successful build automatically and
requires the same clean source revision. It records the exact CTest inventory,
rejects live integration suites by name or executable, checks that the required
offline suites are present, reports the environment, and saves the CTest log.
Both scripts print the evidence directory. Collect its configure/build logs,
environment snapshots, CTest inventory and test results. No database service,
account or credentials are requested.

Added `scripts/phase13/01-build.sh`, `scripts/phase13/02-test.sh` and their
shared preflight `scripts/phase13/stage-b-windows.sh`. Syntax was checked with
`bash -n` on each file. A temporary offline fixture explicitly mocked Windows
UCRT64 and Linux, used a path containing spaces and UTF-8, inherited a database
credential placeholder and MSYS2 path settings, and exercised successful
dispatch, missing build, failed build/stale selector, changed revision, rejected
platform, and a live executable registered under an alias. All case assertions
passed. A trailing workspace diff check in that mock shell was intercepted by
the fake Git command and returned its unsupported-command exit 80. The real
workspace check was rerun separately. Native Windows execution and Stage B
acceptance remain pending. No application code or build registration changed.

#### 2026-11-23 native Windows Stage B result

Owner-reported output from `feldria-w10` closes the outstanding native
Windows database-free validation gate. This supersedes the earlier
native-access and execution-pending notes. The owner ran these commands
from a clean checkout on `jb_20261122_ms1p3` at
`dbf63f47e5bb59283904b1d006c680446e879757`:

```bash
scripts/phase13/01-build.sh
scripts/phase13/02-test.sh
```

- Stage 01 passed. Native Windows 10 build 19045, MSYS2 UCRT64, GCC 16.2.0,
  Qt Widgets 6.12.0 and Ninja. All 96 build steps completed. CMake reported
  both legacy database-test registration options unused, as expected.
- Stage 02 passed. The inventory guard found 33 entries and neither live
  integration suite. **33 passed, zero failed or skipped, in 1653.22 seconds.**
  ContextStageTests, OrganizationDesktopTests, WorkspaceCodecTests and
  DatabaseSchemaTests passed, along with the native ACL test entries and
  Phase 1.1/1.2 offline regression fixtures.
- Both offline environment reports recorded the clean revision above and
  source SHA-256
  `91588ceae3b85d7e0eefc7bd6b2cab49c8d32f46a4d340328aaa701448cb3f3a`.
  Stage 02 reported no environment changes. The reports record that the
  MariaDB server was not queried.
- Owner-side evidence directory:
  `C:/Users/justin/repo/TaskCompass/build-ucrt64-stage-b/run.62wfXI2U/evidence`.
  Reported snapshots are
  `environment-2026-11-23T175635.834818_0000-fdd2e74d.json` and
  `environment-2026-11-23T175715.698014_0000-867abed0.json`.
  This entry records the supplied console output. The saved Windows files
  were not independently read.

Agent documentation checks used `git rev-parse HEAD`, `git diff --check`
and a direct Markdown link and fence check. Only this milestone changed in
this follow-up, so the application build and tests were not rerun.

**Approval Requested — Stage B acceptance.** Linux passed 31/31
database-free tests during the focused review, and native Windows passed
33/33 in this run. The Stage B offline evidence is ready for owner acceptance.
Migration 003 compatibility and live QMYSQL behavior remain unverified on
both MariaDB versions and require separately approved isolated tests.
Please approve Stage B and explicitly authorize Stage C if desired.

### 2026-11-23 Stage B formal owner acceptance

The owner formally accepted Stage B and its required offline evidence. Linux
passed 31/31 and native Windows MSYS2 UCRT64 passed 33/33 database-free tests.
This decision supersedes the Stage B approval request above. The owner
separately authorized Stage C source implementation and database-free tests.
Migration 003 execution, live tests, provisioning, privileges and Stage D
remain separate checkpoints. The Phase 1.1 and 1.2 acceptance records and
their existing databases and backups retain their preservation boundaries.

## Stage C task priorities and persistent order

Stage C adds a Task menu priority editor and a numeric priority column in
schema 3. Priorities are ASCII decimal positive signed 64-bit integers.
New captures retain priority 5 and append to that band. An explicit edit
appends to the end of the destination priority band within the task's current
effective context. It does not alter the primary link, task status, owner
or unrelated priorities. The grouped view keeps the approved
context/priority/rank/UUID tuple. Sorting by the priority column provides a
numeric alternate sort and does not change the persisted order. Schema 2
retains its earlier commands and views.

The command uses the existing workspace lease, snapshots and multi-record
receipt. It validates the task revision and organization state, captures
the primary link and context dependencies, and guards source and destination
bands. The existing fractional-rank planner rekeys only the bounded window
when a destination append exhausts available precision. The task change and
any window patches commit with the audit receipt and outbox entry. Undo/redo
restores the exact priority and rank values of the task and each participant
if revisions and topology still match. An unchanged editor value does not
submit a command. The application rejects no-op, invalid, stale and
schema-2 command attempts. Grouped task drag/drop and its keyboard path
remain Stage D work.

No schema changes were required. Migration 003 already provides the signed
priority and binary rank columns, and the schema-3 codec already carries
both values. Migrations 001–003, both schema registries and diagrams are
unchanged. The database-free fixtures model command persistence, rollback
and reopening a service over stored state. Native QMYSQL binding, migration
backfill on actual MariaDB and restart persistence remain unverified and
require approved isolated validation.

### Stage C files

- Domain and application: `src/domain/Task.{h,cpp}`,
  `src/application/TaskCommand.h`, `WorkspaceRepository.h`,
  `CommandService.{h,cpp}` and `ContextCommands.cpp`.
- Qt adapter: `src/desktop/persistent/PersistentTaskController.{h,cpp}`,
  `PersistentTaskModel.{h,cpp}`, `PersistentTaskFilter.cpp` and
  `PersistentTaskWindow.{h,cpp}`.
- Tests and report: `tests/ContextStageTests.cpp`,
  `tests/OrganizationDesktopTests.cpp` and this milestone.

No application process was pointed at MariaDB. No migration, provisioning,
privilege change, backup operation, live test, commit or push was performed.

### Stage C acceptance evidence and limits

The work began from clean `jb_20261122_ms1p3` at
`4b860e045a55f13fa60409ef4ef722c48f33e3d8`. The database-free tests cover
default capture ordering, the 64-bit endpoints and decimal input rejection,
numeric alternate sorting, context precedence and No context placement,
UUID seeding and tied ranks, a destination-band rekey, unchanged
out-of-band rows, rollback after a rank participant, stale root/anchor
rejection, receipt serialization, in-memory service reopen and exact
compensation. The offscreen Qt fixture tests the priority dialog and undo.

Agent commands on CentOS Stream 9:

```bash
cmake -S . -B /tmp/taskcompass-stagec \
   -DTASKCOMPASS_ENABLE_DB_TESTS=ON -DTASKCOMPASS_ENABLE_PHASE12_DB_TESTS=ON
cmake --build /tmp/taskcompass-stagec -j 8
ctest --test-dir /tmp/taskcompass-stagec \
   -R 'ContextStageTests|OrganizationDesktopTests|WorkspaceCodecTests|PersistentDesktopTests' \
   --output-on-failure
scripts/environment-report.sh --build-dir /tmp/taskcompass-stagec \
   --output-dir /tmp/taskcompass-stagec-evidence --context stage-c-offline
ctest --test-dir /tmp/taskcompass-stagec --show-only=json-v1
ctest --test-dir /tmp/taskcompass-stagec --output-on-failure -j 6
git diff --check
```

The focused tests passed 4/4. CMake reported the legacy live-test cache
options unused. The saved CTest JSON inventory was checked before execution
for the required offline suites and absence of both live database integration
binaries. The environment report
`/tmp/taskcompass-stagec-evidence/environment-2026-11-23T183343.959565_0000-46a92f2d.json`
records the source and build environment and no server query.

Native Windows Stage C was not run. The Stage B result above belongs to
its recorded source revision. The separately approved MariaDB follow-up
must verify UUID-ordered migration ranks, signed 64-bit values and rank
bytes through QMYSQL, conditional root and participant writes, rollback
on a participant or audit/outbox failure, and exact task order after
reconnect/restart. No existing TaskCompass database is a fixture for that
work. Its exact isolated target, commands and credentials procedure must be
reviewed before any execution.

Final CentOS build succeeded with GCC 11.5.0 and Qt 6.10.3. Full offline
CTest passed **31/31 in 79.45 seconds**, with zero failures or skips. The
build and CTest logs are `/tmp/taskcompass-stagec-build.log` and
`/tmp/taskcompass-stagec-evidence/ctest.log`. Markdown links and fences,
`git diff --check`, and the preservation diff against all migration files,
schema diagrams and the Phase 1.1/1.2 acceptance records passed. The working
tree contains the 17 files listed in the Stage C inventory.

**Approval Requested — Stage C review.** Please review and accept the Stage C
source and database-free evidence. Stage D requires separate authorization.
Any separately requested database execution still requires an approved
isolated target, exact scope, verification and recovery plan.

### 2026-11-23 Stage C native Windows gate preparation

Reviewed clean `jb_20261122_ms1p3` at pushed Stage C revision
`314ba7f3bbdc5f272862b09958fc8ed3ced57e6d`. The review found no production
correction necessary. The priority editor validates before submitting and
again after acceptance. The application checks the task revision,
positive range and ownership, keeps the primary link, and uses the default
effective group to place the task after the destination tail. Context and
band guards capture the order affected by the edit. Normalization touches
only ranks in a bounded window and keeps other task priorities unchanged.
The adapter writes the root and participants with the same receipt and
outbox in one transaction. Undo/redo verifies the expected topology and
revisions before restoring exact priority and rank keys. The grouped
comparison retains context precedence, and the priority-column alternate
sort compares signed integers without writing the ordering.

Added two regression cases to `tests/ContextStageTests.cpp`:

- A priority edit on a task with an archived context link appends within its
  effective No context band, preserves the archived link, and leaves the
  matching priority in an active context alone. After undo, another
  session appends to the destination, and redo refuses without changing
  tasks, audit, outbox or redo availability.
- A destination with 65 copies of the maximal 128-byte rank exhausts every
  allowed tail-normalization window. The command rejects with the whole
  snapshot, audit/outbox and history position preserved.

#### Native Windows operator sequence

Once the new files and the review regressions are present in a clean
Windows checkout, run from native MSYS2 UCRT64:

```bash
bash scripts/phase13/03-build.sh
bash scripts/phase13/04-test.sh
```

03 creates a fresh ignored run directory under `build-ucrt64-stage-c/`,
builds with Ninja, writes configure/build logs, records the Git revision
and writes the offline environment report. 04 uses that successful build,
requires the same clean revision, and writes another report, the
CTest inventory and test log in the same evidence directory. Both print
the directory. Share the two stage summaries and the reported environment
snapshot paths. If a stage fails, preserve its printed diagnostics and logs.

The scripts reuse the unchanged Stage B Windows preflight and environment
report. They use an independent build selector. A failed stage 03
invalidates that selector. Stage 04 admits the reviewed 33-suite native
offline inventory only. It refuses live integration names and executables,
live/database labels, unknown or duplicate entries, missing required
entries and missing commands before starting execution. The legacy
live-test CMake opt-ins remain intentionally set ON during configure to
exercise the registration guard. No database setup, credentials or
database service are needed.

Changed files are `tests/ContextStageTests.cpp`,
`scripts/phase13/03-build.sh`, `scripts/phase13/04-test.sh`,
`scripts/phase13/check-stage-c-inventory.py`, and this milestone. Stage B
scripts, production code, migrations, schema manifests and earlier accepted
evidence remain untouched.

#### Agent validation and remaining approval

Syntax checks used `bash -n` on both new shell entry points. A temporary
mock fixture explicitly selected Windows/UCRT64, Linux and the wrong
Windows shell. It used a path with spaces and UTF-8, Windows executable
path syntax, and inherited MSYS2 conversion settings and credential
placeholders. All 13 dispatch/refusal cases passed, covering successful
build and test selection, a stale revision, a failed build with no
reusable selector, a live executable registered under an alias, a live
label, unknown and missing suites, and a missing command. Its only mock
test execution was the reviewed inventory. Native behavior is pending
owner execution.

Linux commands:

```bash
cmake -S . -B /tmp/taskcompass-stagec-review \
   -DTASKCOMPASS_ENABLE_DB_TESTS=ON -DTASKCOMPASS_ENABLE_PHASE12_DB_TESTS=ON
cmake --build /tmp/taskcompass-stagec-review -j 8
scripts/environment-report.sh --build-dir /tmp/taskcompass-stagec-review \
   --output-dir /tmp/taskcompass-stagec-review-evidence --context stage-c-linux-acceptance-review
ctest --test-dir /tmp/taskcompass-stagec-review --show-only=json-v1
ctest --test-dir /tmp/taskcompass-stagec-review \
   -R 'ContextStageTests|OrganizationDesktopTests|WorkspaceCodecTests' --output-on-failure
ctest --test-dir /tmp/taskcompass-stagec-review --output-on-failure -j 6
git diff --check
```

The Linux CTest inventory contains 31 entries and neither integration
binary. CMake reported both legacy options unused. The offline report is
`/tmp/taskcompass-stagec-review-evidence/environment-2026-11-23T183925.793058_0000-d1e74019.json`.
No migration, database connection, provisioning, database-backed test
or Stage D work was performed.

CentOS build passed with GCC 11.5.0 and Qt 6.10.3. Focused CTest passed
3/3 in 1.70 seconds. Full database-free CTest passed **31/31 in 79.08
seconds**, with zero failures or skips. Build log:
`/tmp/taskcompass-stagec-review-build.log`. Inventory and test log:
`/tmp/taskcompass-stagec-review-evidence/`. Script/document UTF-8 and
LF checks, Markdown link/fence checks, the preservation diff and
`git diff --check` passed.

**Approval Requested — Stage C Windows validation procedure.** Review the
regressions and numbered scripts for the native Windows offline gate.
Native evidence and Stage C acceptance are pending. Stage D and all
database execution remain separate approvals.

#### 2026-11-23 native Windows Stage C result

Owner-reported output from `feldria-w10` closes the native Windows
database-free validation gate and supersedes the earlier execution-pending
note. The owner ran both scripts from a clean `jb_20261122_ms1p3` checkout
at `126e2eadc2d9f1a8dbc6ea778d8773ba7673b234`:

```bash
scripts/phase13/03-build.sh
scripts/phase13/04-test.sh
```

- Stage 03 passed on native Windows 10 build 19045, MSYS2 UCRT64, GCC 16.2.0
  and Qt Widgets 6.12.0. All 96 Ninja build steps completed. CMake reported
  both legacy database-test registration options unused.
- Stage 04 admitted the reviewed 33-entry offline inventory. Both live
  integration suites were absent. **33 passed, zero failed or skipped,
  in 1665.16 seconds.** ContextStageTests, OrganizationDesktopTests,
  WorkspaceCodecTests and DatabaseSchemaTests passed.
- Both environment reports recorded the same clean revision and source
  SHA-256 `7ac5572e49c702b32bbaaee2165501fcb399256ee576db69b8f87cbe121a6169`.
  Stage 04 reported no environment changes. Neither report queried MariaDB.
- Owner-side evidence directory is
  `C:/Users/justin/repo/TaskCompass/build-ucrt64-stage-c/run.id5PIGhM/evidence`.
  The reported snapshots are
  `environment-2026-11-23T185036.297989_0000-911fc699.json` and
  `environment-2026-11-23T185152.654906_0000-723700ab.json`.
  This entry records the supplied console output. The saved Windows files
  were not independently read.

Agent checks confirmed the local revision and passed `git diff --check`
and direct Markdown link/fence checks. Only this milestone changed, so
the application build and tests were not rerun.

**Approval Requested — Stage C acceptance.** Linux passed 31/31 in the
focused review's full offline run, and native Windows passed 33/33.
Please review and formally accept Stage C. Stage D requires separate
authorization, as does any database execution. Migration 003 and live
QMYSQL compatibility remain unverified.

### 2026-11-23 Stage C formal owner acceptance

The owner formally accepted Stage C. The Linux review passed **31/31**
database-free tests. The [owner-run Windows gate](#2026-11-23-native-windows-stage-c-result)
passed **33/33** at revision `126e2eadc2d9f1a8dbc6ea778d8773ba7673b234` on
Windows 10 build 19045, UCRT64, GCC 16.2.0 and Qt Widgets 6.12.0. Both live
integration suites were excluded. The Windows evidence is under
`C:/Users/justin/repo/TaskCompass/build-ucrt64-stage-c/run.id5PIGhM/evidence`,
including the snapshots
`environment-2026-11-23T185036.297989_0000-911fc699.json` and
`environment-2026-11-23T185152.654906_0000-723700ab.json`.
The owner separately authorized Stage D. Migration 003, database access,
account and schema provisioning, database-backed tests and Stage E remain
outside that authorization.

## Stage D grouped task reordering

Stage D started with no working-tree edits at
`c846521694d6c664bd787225f144722709c83e8e`. The local branch was one commit
ahead of its upstream tracking ref. The implementation uses the existing
grouped task table and adds a list of context group-end targets beside it.
These targets include active empty contexts and the synthetic No context
target. Header/end semantics are provided by this target list. The table
keeps contiguous groups. Drops use a between-row insertion line and a
preview below the table and in the status bar. The view autoscrolls near
its edges during a drag and clears feedback when the drag ends or leaves.

Task → Move Task (`Ctrl+Alt+M`) offers keyboard selection of a group and
an exact destination, either before a visible task or at the group end.
Both input paths use stable task/context IDs and the same preview and
command. The pointer path accepts an internal drag carrying a task UUID
and revision. It maps the hit through the proxy and checks that the
release still matches the displayed preview. Qt does not optimistically
move storage rows. Commits update source data while same-ID rows retain
identity, allowing the proxy to update its sorted layout. The controller
restores selection by UUID. Failed commands leave the authoritative model
unchanged and offer Reload through the existing error path.

The planning code removes the moving row before resolving the anchor.
It uses successor priority before a visible task, predecessor priority
after the final visible task, and keeps priority for an empty visible group.
Full-band neighbors, including hidden rows, determine the insertion
token. A No context drop clears a live primary link including an archived
link, and shows that removal in preview. The command rechecks source and
destination witnesses, target and anchor revisions, and bounded
normalization participants under the existing transaction lease. An
unchanged placement returns without a write. The move, link patches,
priority and rank patches, journal and outbox commit together. The
version-3 receipt includes the original move witnesses, before/after
snapshots and inverse guards. Undo/redo uses the original exact rank and
assignment values and can refuse stale topology or revisions.

Drag and keyboard moves are enabled only in the default ascending grouped
view with all organizational scopes, empty search, and completed and
archived expansion off. The View menu clears filters and restores this
mode. Context and priority commands from earlier stages remain usable in
their supported views. This stage adds no migration and no Worked Today
or other Stage E functionality.

### Stage D file inventory

- `CMakeLists.txt` registers the new Qt view source.
- Application: `src/application/TaskMove.h`, `CommandService.{h,cpp}`,
  `ContextCommands.cpp` and `WorkspaceRepository.h`.
- Qt: `src/desktop/persistent/PersistentTaskOrderView.{h,cpp}` and
  `PersistentTaskController.{h,cpp}`, `PersistentTaskFilter.{h,cpp}`,
  `PersistentTaskModel.cpp`, and `PersistentTaskWindow.{h,cpp}`.
- Storage codec: `src/infrastructure/storage/WorkspaceCodec.cpp`.
- Tests and manual fixture: `tests/ContextStageTests.cpp`,
  `tests/OrganizationDesktopTests.cpp`.
- Operator entry points: `scripts/phase13/05-build.sh` and
  `scripts/phase13/06-test.sh`. They use the previously reviewed native
  preflight and 33-test allowlist unchanged. This milestone records the result.

### Windows offline execution procedure

After source review, use a clean checkout containing Stage D in a native
MSYS2 UCRT64 shell:

```bash
bash scripts/phase13/05-build.sh
bash scripts/phase13/06-test.sh
```

05 builds in a fresh ignored `build-ucrt64-stage-d/run.*` directory and
records logs, source revision and offline environment evidence. 06 selects
that build, verifies it matches the clean source revision, and checks the
33-suite offline CTest inventory before execution. The inventory, test log
and environment report are in the printed evidence directory. The earlier
Stage B and C scripts and run directories retain their roles.
Report the source revision, native tool versions, final counts and
evidence path. If there is a failure, preserve that run directory.

### Manual interactive GUI checklist for review

The existing Qt test binary includes a memory-only manual fixture. It uses
the normal persistent window and command service with the in-memory
repository and temporary settings. A fresh launch resets the fixture.
On native Windows after stage 05, launch it from UCRT64:

```bash
runName=$(cat build-ucrt64-stage-d/latest)
./build-ucrt64-stage-d/"$runName"/OrganizationDesktopTests.exe --manual-task-order
```

On Linux with the review build:

```bash
/tmp/taskcompass-stage-d/OrganizationDesktopTests --manual-task-order
```

Record revision, platform and pass/fail per row. Restart the fixture between
scenarios where a known initial order is helpful. Preserve screenshots of
the preview, resulting order and undo/redo if a result is unclear.

| Scenario | Review checks |
| --- | --- |
| Initial view | Home precedes Office, then the empty group target and No context last. Home A/B/C all show priority 5 and their initial order. The group-end target list has Home, Office, Empty and No context. The archived link appears under No context and exposes its archived assignment in its context tooltip. |
| Same priority | Drag Home B before Home A, then drag Home B to the Home group-end target. Verify the between-row line, named anchor and priority 5 on preview, post-drop selection retention and unchanged other priorities. Undo and redo both operations and check exact order. |
| Cross-context successor | Drop Home A above Office urgent. Preview Office, before Office urgent, priority 1. Verify the Office position and task priority, then undo and redo. Toggle Show completed after the move to verify the completed anchor still precedes the moved task. |
| Predecessor and boundary | Drop a Home task in the lower half of an Office row with a following visible task and verify it uses the next row's priority. Drop at the Office tail or on the Office group-end target and verify the preview adopts the final visible predecessor's priority and states the end placement. |
| Empty and No context | Drop a Home task on Empty and verify its priority is retained. Drop a Home task or Archived link into No context and verify the preview discloses removal of the old link. Undo restores the link, including an archived link, and redo clears it. |
| Hover and cancellation | Hover without releasing, leave the table and press Escape, release outside the app, and try a self/no-op drop. Verify no saved order, priority, assignment or undo label changes. The line and preview clear. |
| Long drag | Drag toward the top/bottom of the task table with the 36 scroll rows present. Verify continuous autoscroll and that the visible line, anchor and final drop remain aligned. Repeat with a slow drag and a quick release near a group boundary. |
| Keyboard | Select a Home task and invoke Ctrl+Alt+M. Use Tab and arrow keys to select Office and Before Office urgent, and confirm the same preview and result as pointer drop. Repeat with Empty and No context, cancel once, and verify focus/selection and undo behavior. |
| View guards | Try search, an organization selection, title or priority sort, Show Completed, and Show Archived. Confirm dragging and Move Task are disabled, and View → Clear Filters and Enable Task Reordering restores them. Confirm merely changing views creates no history. |

The fixture supports interactive UI validation and session undo/redo.
Cross-client database races, failure injection through QMYSQL and durable
restart comparisons remain execution gates for a separately approved
isolated database. No preserved workspace is a target for this checklist.

### Stage D agent validation

The Linux build used CentOS Stream 9, GCC 11.5.0 and Qt 6.10.3. Commands
and build/test output were captured under `/tmp/taskcompass-stage-d` and
`/tmp/taskcompass-stage-d-evidence`.

```bash
cmake -S . -B /tmp/taskcompass-stage-d \
   -DTASKCOMPASS_ENABLE_DB_TESTS=ON -DTASKCOMPASS_ENABLE_PHASE12_DB_TESTS=ON
cmake --build /tmp/taskcompass-stage-d -j 8
ctest --test-dir /tmp/taskcompass-stage-d \
   -R 'ContextStageTests|OrganizationDesktopTests|PersistentDesktopTests' --output-on-failure
scripts/environment-report.sh --build-dir /tmp/taskcompass-stage-d \
   --output-dir /tmp/taskcompass-stage-d-evidence --context stage-d-linux-offline
ctest --test-dir /tmp/taskcompass-stage-d --show-only=json-v1
ctest --test-dir /tmp/taskcompass-stage-d --output-on-failure -j 6
bash -n scripts/phase13/05-build.sh
bash -n scripts/phase13/06-test.sh
git diff --check
```

- Focused tests passed **3/3 in 2.63 seconds**. Regressions cover same-band
  no-op and real movement, cross-context priority adoption, empty targets,
  archived assignment removal, hidden anchors, receipt serialization,
  stale previews, injected participant rollback, normalization and exact
  undo/redo. Qt tests exercise proxy MIME/drop routing, invalid and stale
  MIME, external-drop refusal, filtered view guards, dialog cancellation,
  keyboard preview and committed selection preservation.
- Full database-free CTest passed **31/31 in 78.16 seconds** with zero
  failures or skips. The JSON inventory was checked before running CTest.
  Both live integration suites were absent and CMake reported both legacy
  live registration options unused. The build log is
  `/tmp/taskcompass-stage-d-build.log`.
- The offline environment snapshot is
  `/tmp/taskcompass-stage-d-evidence/environment-2026-11-23T214119.556067_0000-ed993816.json`.
  It records no server query. Six mocked Windows script cases passed
  with explicit UCRT64 and Linux modes, a path containing spaces and UTF-8,
  inherited credential placeholders and path state, a live executable alias,
  and a stale source revision. The mock ran only the reviewed inventory.
- Markdown links/fences and the preservation diff passed. Earlier migrations,
  diagrams, validation scripts and milestone acceptance records were untouched.
  No database connection, migration, provisioning, live test, commit or push
  was performed in Stage D.
- Automated tests cover intent and proxy behavior. Native pointer interaction,
  autoscroll and visuals remain on the manual checklist. Native Windows
  Stage D and live MariaDB behavior remain pending.

**Approval Requested — Stage D source and validation procedure.** Review the
implementation, Linux offline evidence, numbered Windows steps and manual
checklist. Stage D acceptance remains pending the native Windows and manual
results. Stage E and any database execution require separate explicit approval.

### 2026-11-23 native Windows Stage D automated result

Owner-reported output from `feldria-w10` closes the native Windows
database-free automated gate. The owner ran these commands from a clean
`jb_20261122_ms1p3` checkout at
`73347c319577a6dc55ff4b2fe0f9aefed898c045`:

```bash
bash scripts/phase13/05-build.sh
bash scripts/phase13/06-test.sh
```

Stage 05 completed all 97 Ninja build steps on Windows 10 build 19045,
MSYS2 UCRT64, GCC 16.2.0 and Qt Widgets 6.12.0. Stage 06 admitted the
reviewed 33-test inventory and excluded both live integration suites.
**33 passed, zero failed or skipped, in 1657.52 seconds.** The earlier Linux
agent run passed 31/31. Both Windows environment reports show the verified
revision and source SHA-256
`38e20c32bd903edc175c4b6043504e9c788cf09827d017cd85c51327eaafd3f1`.
Stage 06 reported no environment changes and neither report queried MariaDB.

Owner-side evidence directory:
`C:/Users/justin/repo/TaskCompass/build-ucrt64-stage-d/run.4LfTmlR6/evidence`.
The reported snapshots are
`environment-2026-11-23T215058.065825_0000-4beb2342.json` and
`environment-2026-11-23T215419.914729_0000-b21628e2.json`.
This entry records the supplied console output. The saved Windows files
were not independently read.

### Stage D interactive checkpoints (Linux and Windows)

The Linux and Windows automated runs are complete. The [owner-reported Linux
interactive run](#2026-12-01-linux-stage-d-interactive-result) passed all eight
checkpoints. The [owner-reported Windows run](#2026-12-01-windows-stage-d-interactive-result-and-ui-refinements)
also passed all eight. Record the platform with each result on later runs.

On Linux, launch the memory-only fixture from the existing offline build:

```bash
/tmp/taskcompass-stage-d/OrganizationDesktopTests --manual-task-order
```

If that temporary build is unavailable, rebuild the fixture from the
repository root with the following database-free commands, then launch it
as above:

```bash
cmake -S . -B /tmp/taskcompass-stage-d -DBUILD_TESTING=ON
cmake --build /tmp/taskcompass-stage-d --target OrganizationDesktopTests -j 2
```

On Windows, the original automated run `run.4LfTmlR6` preserves the
baseline evidence at `73347c3`. For the current interactive spot-check,
use a clean UCRT64 checkout containing `ae5cf60` or a descendant and build a
fresh run. The following block launches only the run just built from that
checkout:

```bash
(
   set -euo pipefail
   git merge-base --is-ancestor ae5cf60 HEAD
   bash scripts/phase13/05-build.sh
   runName=$(cat build-ucrt64-stage-d/latest)
   runPath="build-ucrt64-stage-d/$runName"
   test "$(cat "$runPath/source-revision")" = "$(git rev-parse HEAD)"
   "./$runPath/OrganizationDesktopTests.exe" --manual-task-order
)
```

Confirm the window is titled **TaskCompass — Stage D offline fixture**.
The fixture uses memory only and resets when you close and relaunch it.
Start each numbered checkpoint with a fresh launch. For a drop **before**
a task, hover over the **upper half** of its row. For a drop **after**
a row, use its **lower half**. Pause before releasing so you can compare
the insertion line and the preview beneath the table.

1. **D-01 — Baseline.** Expect the group targets **Home**, **Office**,
   **Empty**, **No context**, in that order. The first three task rows
   are **Home A**, **Home B**, **Home C**, all priority 5. **Office urgent**
   has priority 1 and **Office later** has 7. **Archived link** appears
   in No context. Hover in its Context cell to see the archived link
   tooltip. The completed Office anchor is hidden initially. Undo and
   Redo are disabled.
2. **D-02 — Same group and exact undo.** Drag **Home B** to the upper
   half of **Home A**. The line appears above Home A, and the preview says
   **Home · priority 5 · before Home A**. Release. The Home rows are
   **B, A, C**, still priority 5. Home B stays selected. Use Edit → Undo
   to restore **A, B, C**, then Edit → Redo to restore **B, A, C**.
3. **D-03 — Cross-context successor and hidden anchor.** Drop **Home A**
   on the upper half of **Office urgent**. Expect **Office · priority 1
   · before Office urgent** before release. After release, Home A is
   immediately above Office urgent at priority 1. Turn on **Show completed
   tasks**. At the head of Office the sequence is **Office completed
   anchor, Home A, Office urgent**, all priority 1. Turn the checkbox
   back off. Undo returns Home A to the first Home row at priority 5.
   Redo returns it to Office at priority 1.
4. **D-04 — Boundary and end placement.** Drop **Home A** on the lower
   half of **Office urgent**. Preview **before Office later**, priority
   **7**, and verify Home A lands between those rows. Undo. Then drag
   Home A onto the **Office** group target beside the table. Preview
   **after Scroll task 36 · end of group**, priority **9**. Release and
   scroll to the Office end. Home A follows Scroll task 36 at priority 9.
5. **D-05 — Empty group and clearing an archived link.** Drop **Home A**
   onto **Empty**. Preview says **Empty**, priority **5**, and end of
   group. Confirm Home A leaves Home and appears under Empty at 5. Undo.
   Drag **Archived link** onto the **No context** group target. Preview
   must disclose **remove assignment to Archived [archived]**. After
   release, it remains in No context and its archived assignment tooltip
   is gone. Undo restores the tooltip. Redo removes it again.
6. **D-06 — No-write cases.** Drag **Home B** over a valid destination
   and pause. The preview appears and the visible order and Undo remain
   unchanged. Press **Esc** while still dragging. Then repeat and release
   over a non-target such as the menu bar or the Filter tasks box. Finally, drop Home B just
   above **Home C**, its current successor. Expect **A, B, C** at priority
   5, original assignments, Undo still disabled, and no lingering line
   or preview after each attempt.
7. **D-07 — Autoscroll.** Start dragging **Home A** and hold near the
   bottom edge of the visible task table. The table should scroll without
   mouse-wheel input. Move back toward the top edge while still dragging
   and verify reverse scrolling. Pause on a visible Office row and release
   only once the line and named anchor agree. Verify Home A lands at the
   previewed position and priority. Undo restores the Home start order.
8. **D-08 — Keyboard and view guards.** Select **Home A**, press
   **Ctrl+Alt+M** (or Task → Move Task), and use Tab and arrow keys to
   choose **Office** and **Before Office urgent**. Verify priority 1 and
   the named anchor. Cancel first and confirm Undo stays disabled.
   Repeat and confirm. Check the same result as D-03, then undo. Test
   each restriction independently: enter search text, select **Outcome**
   or another organizational scope, sort by **Priority**, turn on
   **Show completed tasks**, and turn on **Show archived organization
   and tasks**. Each should disable dragging and Task → Move Task.
   Between restrictions use **View → Clear Filters and Enable Task
   Reordering** and verify the commands return. View changes should
   leave the task order and undo/redo history intact.

Report **PASS**, **FAIL**, or **NOT RUN** for D-01 through D-08. For a
failure, include the task, target, exact preview text and resulting
order or priority. A screenshot of the line and preview is helpful
for visual discrepancies. These checks do not establish durable
restart behavior or live MariaDB behavior.

Agent documentation checks used `git rev-parse HEAD`,
`git diff --check` and direct Markdown link/fence checks. Only this
milestone changed, so the application build and tests were not rerun.
Stage D acceptance awaits the interactive results and explicit owner
approval. Stage E and database execution retain separate approval gates.

#### 2026-12-01 Linux Stage D interactive result

The owner reported the following results for the memory-only Linux Stage D
interactive checklist:

| Checkpoint | Result |
| --- | --- |
| D-01 — Baseline | PASS |
| D-02 — Same group and exact undo | PASS |
| D-03 — Cross-context successor and hidden anchor | PASS |
| D-04 — Boundary and end placement | PASS |
| D-05 — Empty group and clearing an archived link | PASS |
| D-06 — No-write cases | PASS |
| D-07 — Autoscroll | PASS |
| D-08 — Keyboard and view guards | PASS |

**Linux interactive GUI result: 8/8 passed.** This records the owner’s
reported checkpoint results. The owner did not supply a separate run
revision, fixture command transcript or screenshots. The Linux and Windows
automated results remain as previously recorded. Windows interactive testing
and formal Stage D acceptance are still pending. Stage E and database
execution require separate approval.

Only this milestone changed. The documentation check used
`git diff --check`. No build, test or database operation was needed for
this evidence update.

#### 2026-12-01 Windows Stage D interactive result and UI refinements

The owner reported **PASS for D-01 through D-08 on Windows**, completing
the original interactive checklist at 8/8 on both Linux and Windows.
The supplied results did not include a new revision or screenshots.
The owner also reported that the drag preview appeared twice vertically
on Windows and requested a View option to hide the context pane.

Source review found that the drag handler sent identical text to the
preview label and status bar on both platforms. The refinement keeps the
wrapped preview below the table and the insertion line. The status bar
retains its ordinary status messages. **View → Show Context Pane** is
checked by default and saves its preference on window close. Hiding it
removes only the context group-end targets from the view. Between-row
dragging and Task → Move Task stay available in compatible views.
Showing the pane again restores its targets. Context data and move
semantics are unchanged. This supersedes the earlier dual-display UI
choice.

Changed `src/desktop/persistent/PersistentTaskWindow.{h,cpp}`,
`tests/OrganizationDesktopTests.cpp`, and this milestone. The Qt
regression checks one preview surface, preview cleanup, and the context
toggle while dragging and the keyboard command remain enabled, and checks
that a reopened memory-backed window restores the hidden preference.

Agent verification on CentOS Stream 9 with GCC 11.5.0 and Qt 6.10.3:

```bash
cmake --build /tmp/taskcompass-stage-d -j 8
scripts/environment-report.sh --build-dir /tmp/taskcompass-stage-d \
   --output-dir /tmp/taskcompass-stage-d-polish-evidence --context stage-d-linux-ui-polish-final
ctest --test-dir /tmp/taskcompass-stage-d --show-only=json-v1
ctest --test-dir /tmp/taskcompass-stage-d \
   -R 'OrganizationDesktopTests|PersistentDesktopTests|ContextStageTests' --output-on-failure
git diff --check
```

The initial targeted run passed 3/3 in 2.44 seconds. After adding the
preference-restoration check, the final build and targeted database-free
CTest passed **3/3 in 2.53 seconds**.
The inventory excluded both live integration suites. The environment
snapshot is
`/tmp/taskcompass-stage-d-polish-evidence/environment-2026-12-02T034840.500285_0000-369671ad.json`
and the build log is `/tmp/taskcompass-stage-d-polish-build.log`.
The earlier full suites and original interactive results remain recorded
above. Full CTest and native Windows were not rerun for this UI refinement.

**Windows spot-check before acceptance.** From a clean checkout containing
the refinements, use the revision-checked Windows launch block in the
[interactive checklist](#stage-d-interactive-checkpoints-linux-and-windows). Hover
during D-02 and confirm there is one preview below the table and a visible
insertion line. Toggle **View → Show Context Pane** off, verify an ordinary
between-row move or the keyboard dialog still works, and toggle it back
on. The manual fixture resets its temporary settings across process
launches. The automated Qt test checks preference restoration by reopening
a window within the same memory-backed test session.

Stage D awaits owner acceptance of these refinements. No database
operation, Git publication or Stage E work was performed. Stage E and
database execution require separate authorization.

#### Windows launch-path clarification

The owner reported a repeated preview and no View → Show Context Pane
option on Windows, while the Linux option was present. This matches the
original Windows fixture behavior. The previous checklist still launched
`run.4LfTmlR6` directly. That preserved run was built at `73347c3`, before
`ae5cf60` added the menu item and stopped mirroring the preview in the
status bar. The actual revision of the executable last launched on
Windows was not supplied. The current instructions rebuild and compare
the selected run's source revision to HEAD before launching. The original
run and its evidence remain untouched.

Agent checks used `git log -5 --oneline`, source inspection and
`git diff --check`. This change affects documentation only. No build,
native test or database operation was run.

#### 2026-12-01 Windows Stage D refinement confirmation

The owner confirmed that launching the fresh Windows build resolved the
duplicate drag preview and missing **View → Show Context Pane** option.
This closes the Windows follow-up to the earlier 8/8 interactive pass.
The confirmation did not include a new run ID, revision or CTest transcript.
The previously recorded automated evidence and original Windows run
remain unchanged.

**Approval Requested — Stage D acceptance.** Linux and Windows offline
automation and interactive checks have passed, and the owner confirmed
the two Windows refinements. Please formally accept Stage D. Stage E and
database execution require separate explicit approval.

Only this milestone was updated. `git diff --check` passed. No build,
test or database operation was needed to record the confirmation.

### 2026-12-01 Stage D formal owner acceptance

The owner formally accepted Stage D, superseding its approval request.
The original full database-free CTest runs passed **31/31 on Linux**
and **33/33 on native Windows UCRT64**. The native run was at
`73347c319577a6dc55ff4b2fe0f9aefed898c045`. The owner reported all eight
interactive checkpoints passed on each platform. The subsequent preview and
context-pane refinements passed the **3/3 targeted Linux tests**, and the
owner confirmed the Windows UI spot-check after launching a fresh build.
The refinement spot-check was not another full regression run.
The original test revision, console results and evidence locations remain
in their dated entries above. The owner separately authorized Stage E
source work and offline validation.

## Stage E daily work and disposition

Stage E began on a clean `jb_20261122_ms1p3` at
`82bc85b935afdd758822f895c4fc9210592b471a`.

### Scope interpretation

The approved interaction design distinguishes continuing work, today's
disposition and permanent completion. The Stage E schema has no
repeatable/consumable task-kind field. A task may collect multiple
sessions or be worked on again on a later date while active. It leaves the
default active view only on explicit completion. Done for Today always
closes the captured date and does not complete the task. Reopen restores
active lifecycle and preserves a closed day until Resume Today. Recurrence,
allocation, consumption rules and scheduling remain outside Stage E.
This resolves the task-type wording using the existing approved behaviors
without adding a type or inferring completion from a work entry.

### Implementation and persistence

- Schema 3 exposes a separate **Worked Today** checkbox, a **Today** badge,
  Task → **Done for Today / Resume Today**, **Add Work Session** and
  **Work History**. The existing completion checkbox and Complete/Reopen
  command stay distinct. Schema 2 retains its earlier presentation and
  writes. Completed tasks remain hidden by default. Done-for-today tasks
  remain in canonical order, with an optional closed-only filter. That
  filter disables grouped moves while active.
- Worked Today derives from live quick markers, sessions and closure
  markers. Check adds one quick marker for the day. Uncheck voids only
  the quick marker. Other live entries can keep the box checked. The
  history dialog allows voiding or replacing work with a new session on
  the original day. Correction rows remain immutable and auditable.
  Done for Today creates a closure marker when no live progress exists.
  Resume Today permits new work and preserves history. You can correct
  historical work on a closed day, including its last marker, without
  changing the disposition. Completion adds a separate lifecycle event
  that never counts as work. Reopen preserves that event. Work History
  shows legacy completion/reopen audit events with their UTC timestamp
  and no invented local date.
- The desktop seeds a per-user calendar zone from the device, persists
  a valid zone, and offers View → Calendar Time Zone. It captures IANA
  zone, ISO date and UTC issue time. Midnight and resume refresh the
  display without writing. If the displayed date is stale when a quick
  daily action is invoked, the row is refreshed without submitting it.
  If a new session dialog crosses a date or zone boundary, the user can
  explicitly keep the original date or cancel. A correction remains on
  its selected entry’s date and zone. Undo/redo uses the original date
  even on a later day. The application has a UTC fallback for older
  non-GUI lifecycle callers without an explicit captured day.
- The task CAS is the aggregate revision guard. A schema-3 receipt
  includes captured date/zone/time, original and resulting work/disposition
  patches, the task snapshot and inverse linkage. The MariaDB adapter
  writes the task and audit row, applies daily inserts and CAS projection
  updates, then writes the outbox in the same transaction. It inserts
  the audit before any FK references it and clears old quick-marker
  uniqueness before reactivation. Duplicate intent returns without a
  write or history entry. Out-of-date task revisions fail closed before
  compensation. Undo/redo advances projections and writes correction
  audit for voided and restored progress. Undo of a first closure leaves
  an open projection while preserving its history. Immutable work
  payloads keep their original capture dates. Completion compensation
  changes the completion event’s void state through lifecycle commands.
- No DDL changes. The adapter uses the WorkEntry and TaskDayDisposition
  structures already specified in migration 003. Native QMYSQL DATE and
  FK behavior, runtime grants, transaction-loss recovery and durable
  MariaDB restart are unverified. New storage behavior was tested with
  codec and in-memory command fixtures. The implementation currently
  loads daily history as part of the schema-3 workspace snapshot, as it
  does for other workspace records. No performance claim is made for a
  large live dataset.

### File inventory

- `CMakeLists.txt` adds the DailyWorkTests executable and registration.
- Application and domain: `src/application/DailyWork.{h,cpp}`,
  `CommandService.{h,cpp}`, `TaskCommand.h`, `WorkspaceRepository.h`,
  and `src/domain/Task.{h,cpp}`.
- Qt: `src/desktop/persistent/PersistentTaskController.{h,cpp}`,
  `PersistentTaskFilter.{h,cpp}`, `PersistentTaskModel.{h,cpp}`,
  and `PersistentTaskWindow.{h,cpp}`.
- Storage and codec: `src/infrastructure/storage/MariaDbWorkspaceRepository.cpp`
  and `WorkspaceCodec.{h,cpp}`.
- Tests and memory fixture: `tests/DailyWorkTests.cpp`,
  `tests/MemoryWorkspaceRepository.h`, and `tests/OrganizationDesktopTests.cpp`.
- Operator: `scripts/phase13/07-build.sh`, `08-test.sh`,
  `run-stage-e-offline.py`, and this milestone.

### Database-free test tiers and timing basis

The available Windows timing data is the owner-supplied console output
already shared during Stage D and earlier stage reviews. Raw Windows CTest
XML and native per-test logs were not available in this Linux workspace.
Stage D full native CTest took **1657.52 seconds**. The six largest entries
in its supplied output were:

| Offline suite | Stage D Windows seconds |
| --- | ---: |
| Phase12DevelopmentUpgradeScripts | 462.40 |
| Phase12Schema2BackupScripts | 391.29 |
| Phase12GuiAcceptanceScripts | 195.55 |
| Phase12ReviewedCompletionScripts | 178.90 |
| Phase12RuntimeRehearsalScripts | 167.92 |
| Phase12MigrationRehearsalScripts | 91.83 |

Those six took **1487.89 seconds**, about **89.8%** of the reported wall
time. The earlier Stage B and C Windows full runs took 1653.22 and 1665.16
seconds respectively. The expensive suites validate Phase 1.2 offline
operator and evidence workflows. Stage E changes daily modeling, desktop
behavior and the schema-3 storage adapter. It retains those suites and
all their assertions, and defers their routine execution to the full
Stage F and G offline regressions. The reduced tier does not replace their
distinct backup/restore, ACL, migration rehearsal and evidence coverage.
Run affected infrastructure regressions sooner when source changes
warrant it. Acceptance includes focused tests, so a Windows acceptance
run alone avoids repeating the same four tests in a separate invocation.

| Tier | Selection |
| --- | --- |
| Focused (4) | DailyWorkTests, OrganizationDesktopTests, WorkspaceCodecTests, CommandServiceTests. |
| Acceptance (12) | Focused plus PersistentDesktopTests, ContextStageTests, TaskCoreTests, DatabaseSchemaTests, StorageSafetyTests, GuiStartup, MigrationSqlPreview, SchemaConstraintsTests. |
| Full (32 Linux / 34 Windows) | Existing complete platform offline inventory plus DailyWorkTests. Required in Stage F and final Stage G. |

Every tier checks the complete platform inventory before CTest starts.
Unreviewed, missing or duplicated entries, missing commands, and live or
database-backed names, executables and labels fail the guard. The runner
records the selected and deferred names, revision, actual count,
individual times, wall time, failures and skips in `selection.json` and
saves full inventory JSON, CTest log and JUnit XML. An existing evidence
directory gets a fresh child run so previous results remain available.
The test-runner fixture covers default, focused, full, guard refusals and
skipped-test refusal with no native or database execution.

### Windows and Linux operator instructions

Use a clean Stage E checkout in native Windows MSYS2 UCRT64:

```bash
bash scripts/phase13/07-build.sh
bash scripts/phase13/08-test.sh
```

07 builds a fresh run under `build-ucrt64-stage-e/` and records its source
revision and offline environment. 08 checks that revision, validates the
inventory and defaults to the 12-test acceptance tier. It prints the
evidence directory and stores each tier invocation separately.
For a targeted retry use `bash scripts/phase13/08-test.sh --focused`.
The explicit full option is `bash scripts/phase13/08-test.sh --full`,
reserved for an approved full-regression checkpoint or justified issue.
Earlier Stage B, C and D scripts and evidence remain intact.

Linux offline build and tier commands:

```bash
cmake -S . -B /tmp/taskcompass-stage-e -DBUILD_TESTING=ON
cmake --build /tmp/taskcompass-stage-e -j 8
scripts/environment-report.sh --build-dir /tmp/taskcompass-stage-e \
   --output-dir /tmp/taskcompass-stage-e-review --context stage-e-linux-review
python3 scripts/phase13/run-stage-e-offline.py --platform linux --tier focused \
   --build-dir /tmp/taskcompass-stage-e --evidence-dir /tmp/taskcompass-stage-e-review/focused
python3 scripts/phase13/run-stage-e-offline.py --platform linux --tier acceptance \
   --build-dir /tmp/taskcompass-stage-e --evidence-dir /tmp/taskcompass-stage-e-review/acceptance
```

### Manual Stage E checklist (Linux and Windows)

Launch the memory-only fixture from a normal desktop terminal. On Linux:

```bash
/tmp/taskcompass-stage-e/OrganizationDesktopTests --manual-daily-work
```

On Windows, after stage 07:

```bash
run="build-ucrt64-stage-e/$(cat build-ucrt64-stage-e/latest)"
test "$(cat "$run/source-revision")" = "$(git rev-parse HEAD)" &&
   "./$run/OrganizationDesktopTests.exe" --manual-daily-work
```

The title is **TaskCompass — Stage E offline fixture**. Each launch starts
fresh at **2026-01-15 23:59 UTC** with the same tasks and no database. The
fixture-only **F12** key advances its clock by one day. Relaunch for each
checkpoint. Use **Home A** unless noted. A **work session** is a work history entry recorded with **Task → Add Work Session…**.
In the checklist, `first session`, `draft`, `reviewed`, and `after resume`
are example notes to enter. Scroll horizontally if needed
to see the **Worked Today** and **Today** columns. The completion checkbox
is in the **Status** column. The **Only tasks done for today** checkbox
tooltip displays the current calendar date and zone.

| Checkpoint | Actions and expected result |
| --- | --- |
| E-01 — Baseline | Select Home A. Worked Today and Completed are unchecked and Today is blank. Task → Work History shows a legacy completion timestamp in UTC. The completed Office anchor is hidden. |
| E-02 — Quick work and sessions | Check Worked Today, then use Task → Add Work Session with note `first session`. Uncheck Worked Today. It remains checked because the session is live. Work History shows the voided quick marker, a correction, and the live session. Task remains active. |
| E-03 — Close and resume | Invoke Task → Done for Today before recording work. Expect Done for today, Worked Today checked, and Completed unchecked. Enable Only tasks done for today and verify only Home A is visible. Turn the filter off. While still closed, choose Task → Add Work Session once to verify it is blocked with a Resume Today notice. Dismiss the notice, then choose **Task → Resume Today**. The badge clears and Worked Today stays checked. Now choose Task → Add Work Session, enter `after resume`, and verify it appears in Task → Work History. |
| E-04 — Date boundary and undo | Close today with no prior work. Press F12. Expect the badge and Worked Today to clear on the new date. Undo and redo the closure. The new date stays open and unchecked. Work History shows the closure marker/correction dated January 15 throughout. |
| E-05 — Correction | With Home A selected, choose **Task → Add Work Session…**, type `draft` in the optional note, and click OK. Open **Task → Work History…**, select the Work session row with the note `draft`, then choose **Replace with Session…** and change the note to `reviewed`. Reopen **Task → Work History…**. The work session with note `draft` should be marked Voided, and the one with note `reviewed` should be active. Close Work History and use **Edit → Undo**, then reopen Work History to verify that `draft` is active and `reviewed` is voided. Close Work History and use **Edit → Redo** to restore the replacement. The correction entries remain in Work History. |
| E-06 — Complete and reopen | Close the fixture after E-05 and relaunch it. Select **Home A** and verify that **Worked Today** is unchecked before doing anything else. Click the completion checkbox in **Status**. Home A leaves the default list. Turn on **Show completed tasks** and select Home A. Its completion checkbox is checked, **Worked Today** is still unchecked, and **Task → Work History…** shows a new Completion entry. Close the dialog, choose **Task → Reopen Task**, and turn off **Show completed tasks**. Home A is active and **Worked Today** remains unchecked. If you reuse the E-05 fixture, its existing work session keeps **Worked Today** checked even after completion. |
| E-07 — Independent lifecycle and day | Close today, then permanently complete the task. Show completed tasks and reopen it. Its done-for-today badge remains. Resume Today explicitly. The badge clears while the closure marker still counts as work. |
| E-08 — Zone boundary | Check Worked Today in UTC. Choose Asia/Tokyo under View → Calendar Time Zone. At the fixture instant the local date is January 16, and the box clears. History still shows the original January 15 UTC entry. Return to UTC and the box is checked again. |

Report PASS, FAIL or NOT RUN by checkpoint and platform, the tested
revision, and pertinent preview, badge or history details. The real
midnight dialog confirmation is exercised by the fake-clock Qt test.
The memory fixture tests presentation and session history within a run.

### Stage E evidence and remaining approval

The agent ran the focused and acceptance tiers on CentOS Stream 9 with
GCC 11.5.0 and Qt 6.10.3. No full regression, database connection,
migration, privileges, provisioning or database-backed test was
performed. Earlier migrations, manifests, backups, accepted evidence
and operator scripts were preserved. Native Windows Stage E and manual
runs await review. MariaDB and QMYSQL execution still require separate
isolated approval.

Final Linux results, based on HEAD
`82bc85b935afdd758822f895c4fc9210592b471a` plus this Stage E working tree:

| Tier | Executed | Passed | Failed / skipped | Deferred | Runner wall time |
| --- | ---: | ---: | ---: | ---: | ---: |
| Focused | 4 | 4 | 0 / 0 | 28 | 2.004 s |
| Acceptance | 12 | 12 | 0 / 0 | 20 | 3.624 s |

The previous development runs passed the focused 4/4 and acceptance 12/12
tiers. The final environment report is
`/tmp/taskcompass-stage-e-review/environment-2026-12-02T041759.178883_0000-182188ac.json`
and the build log is `/tmp/taskcompass-stage-e-build.log`. Each tier's
`selection.json`, inventory, CTest log and JUnit XML are under
`/tmp/taskcompass-stage-e-review/{focused,acceptance}/`. The deferred lists
include the expensive Phase 1.2 operator mocks and other offline suites
outside the reviewed Stage E selection on Linux. Windows will defer 22
entries in its acceptance tier, including the two Windows-specific ACL
suites. No assertions or earlier registrations were removed.

DailyWorkTests covers date validation, idempotent quick markers,
multiple sessions, closure/resume/complete/reopen, legacy schema-2
isolation, rollback, stale task/undo conflicts, clock rollback, historical
correction, version-3 codecs and in-memory restart. The Qt regression
exercises the checkbox, disposition badge, filter, rollover, undo on the
original day and the original-date confirmation after a session dialog
crosses midnight, including cancel and keep-date paths.

`bash -n` passed on scripts 07 and 08. A temporary Python mock
(`/tmp/taskcompass-stage-e-mock-8anuma4s`) passed 13 dispatch/refusal
cases with explicitly simulated UCRT64 and Linux, Windows backslash
executable paths, a path with spaces and UTF-8, CRLF inventory output,
and inherited placeholder database and MSYS settings. It exercised tier
selection, missing or unreviewed entries, a live executable alias, stale
revision, skipped cases and a build failure invalidating the selector.
The only full-tier execution in the mock was synthetic CTest output.
`git diff --check`, the preservation diff and Markdown reference/fence
checks passed.

**Approval Requested — Stage E source and validation procedure.** Review
the implementation, reduced offline tiers and manual checklist. Native
Windows and interactive evidence are pending. Stage F and all database
execution require separate explicit approval.

### 2026-12-01 Stage E source and procedure approval

The owner approved the source, offline test tiers and validation
procedure. The owner authorized the remaining native Windows build
and default acceptance tier, the interactive checklist on Linux and
Windows, and targeted follow-up for defects. This supersedes the source
review request above. It does not grant formal Stage E acceptance,
authorize Stage F or permit database access.

The validation handoff checkout was clean at
`21f2b59fe4e27aa147c31d1731b3500eef8561b1` on
`jb_20261122_ms1p3`. This is the operator source revision to verify
before building on Windows. The Linux focused 4/4 and acceptance
12/12 results retain their previously recorded HEAD and working-tree
provenance. Both succeeded and were not rerun for this handoff.
The existing Linux fixture executable is
`/tmp/taskcompass-stage-e/OrganizationDesktopTests`. Its SHA-256 at
handoff is
`d67fff296d82c67b07f76c9606b348a179593b129a03b9475e4112fcd6ac0196`.

`vmrun list` reported zero running VMs and `getent hosts feldria-w10`
did not resolve from this session. Native Windows and owner interactive
results are pending. Use the [numbered Windows commands](#windows-and-linux-operator-instructions)
and the [manual checklist](#manual-stage-e-checklist-linux-and-windows).
Send the two Windows stage summaries with the evidence directory,
`selection.json` summary and environment snapshot paths. Report each
manual platform, revision and checkpoint outcome. Do not rerun a
successful tier solely to collect this evidence. The full suite remains
deferred.

Only this milestone changed. `git status --short --branch`,
`git rev-parse HEAD`, `sha256sum` of the Linux fixture and
`git diff --check` were checked. No native build, interactive test,
database operation or Stage F work was performed in this handoff.

### 2026-12-02 — Stage E owner validation results

The owner ran the following commands on native Windows 10 build 19045 in
MSYS2 UCRT64 with GNU C++ 16.2.0 and Qt Widgets 6.12.0.

```bash
bash scripts/phase13/07-build.sh
bash scripts/phase13/08-test.sh
```

- Both runs reported a clean checkout at
  `21f2b59fe4e27aa147c31d1731b3500eef8561b1` on `jb_20261122_ms1p3`
  and source SHA-256 `11402bfdb31727bc51f2383c14ec04ce2e72900ba5910069f28b75bdb1acb24c`.
- Stage 07 completed all 102 Ninja steps. CMake reported the existing
  unused-variable warnings for `TASKCOMPASS_ENABLE_DB_TESTS` and
  `TASKCOMPASS_ENABLE_PHASE12_DB_TESTS`. Stage 08 validated the offline
  inventory and the default acceptance tier passed 12/12 in 7.65 seconds,
  with 22 tests deferred to the full regression gates in Stages F and G.
  The server was not queried.
- Evidence root on Windows:
  `C:/Users/justin/repo/TaskCompass/build-ucrt64-stage-e/run.0RUu3sUt/evidence`.
  Build notes are in `BuildNotes.md`, acceptance evidence is in
  `acceptance.wuZtp3uY/`, and the environment snapshots are
  `environment-2026-12-02T044142.859034_0000-7b7bbb14.json` (build) and
  `environment-2026-12-02T044311.746252_0000-cf74d667.json` (test).
- The owner reported PASS for each [interactive checkpoint](#manual-stage-e-checklist-linux-and-windows)
  E-01 through E-08 on Linux (8/8) and Windows (8/8). The manual report
  did not include separate revision, elapsed time or artifact paths.

The previously recorded Linux focused (4/4) and acceptance (12/12) results
complete the automated gates together with the Windows result above.
This update changes only the milestone record. Documentation references
and the diff were checked. Application tests were not repeated for this
evidence update. Live MariaDB compatibility remains unverified.

**Approval Requested**

Formally accept Stage E based on the completed offline and interactive
gates. Stage F and database execution remain subject to separate approval.

### 2026-12-02 — Formal Stage E acceptance

The owner formally accepted Stage E. The Linux focused 4/4 and acceptance
12/12 runs, Windows native build and acceptance 12/12 run, and the owner-reported
E-01 through E-08 passes on each platform satisfy the offline acceptance gates.
The owner also approved continued use of the focused, acceptance and full
regression tiers. The preceding reports retain their original run provenance.
Stage E acceptance establishes memory-backed and offline behavior.
It leaves native schema-3 DDL, QMYSQL bindings, SQL privileges, durability,
rollback, concurrency and backup/restore unverified. The owner separately
authorized Stage F offline work and planning.

## Stage F integration and regression validation

### 2026-12-02 — Integration review and coverage change

Reviewed the context and task command services, fractional ranks, task ordering
view/filter/controller, daily work, shared compensating history, schema verifier,
workspace codec and MariaDB transaction adapter against the approved interactions.

| Area | Source and existing offline coverage | Remaining validation |
| --- | --- | --- |
| Contexts and rank | Creation, assignment, archival and deletion share topology and revision checks. Archived links retain identity and default to No context grouping. Order is context, numeric priority, binary rank, UUID. Existing tests cover local normalization, tombstone restore and stale witnesses. | Verify generated live uniqueness, byte order and atomic rank/assignment writes natively. |
| Drag and keyboard | Both paths use the move preview/commit contract. Moving row exclusion, anchor priority, filtered-view restrictions, multi-participant receipts and stale drops have offline coverage. | Verify cross-context movement and anchor rejection against two native clients. |
| Daily work and calendar | The controller captures local date/zone at issue time. Daily receipts retain the original date in compensation. Existing day/location tests cover midnight, closures, resume, completion/reopen and correction history. | Verify QMYSQL date and signed integer bindings, persisted projections, legacy completion projection and restart. |
| Mixed history | The shared history dispatches ordinary, context and daily compensation against current known revisions. Existing tests exercised the paths separately. Added one scenario to `ContextStageTests.cpp` covering a context move that adopts priority 2, Done for Today, then permanent completion. Undo/redo checks original link identity, exact rank, priority, work and disposition on the same task. | Verify audit/outbox pairs, affected-row guards, rollback and commit recovery through native SQL. |
| Compatibility and durability | The desktop verifies schema 2 or 3 without calling apply. Schema 2 retains the legacy projection and payload encoding. Schema 3 writes root, receipt, participants/daily records and outbox in one transaction under the mutation lease. Existing offline tests cover codec, failure injection and CLI rejection. | The memory adapter cannot establish MariaDB atomicity, SQL modes, two-client serialization or on-disk recovery. |

No production defect requiring a source correction was identified in this
offline review. The test-only source change preserves all prior assertions.
Added numbered launchers `scripts/phase13/09-build.sh` and
`scripts/phase13/10-test.sh`. They use Stage F-specific output and the same
reviewed CTest inventory checker as Stage E. Earlier launchers, migration
sources, manifests and historical evidence are preserved.

### Linux offline regression

Built all 102 Ninja steps on CentOS Stream 9 x86-64, kernel
`5.14.0-749.el9.x86_64`, GCC 11.5.0, CMake 3.31.8 and Qt 6.10.3.
The reviewed source was HEAD `c1a57892126b179036f39874d4abd7fcec52b21c`
with the Stage F test and launcher changes in the working tree.
The environment snapshot in `/tmp/taskcompass-stage-f/evidence` is
`environment-2026-12-02T211606.617828_0000-372e0381.json`. Its source hash is
`85b131cc9618decd5379512f0dc6b5eca57e20de68f0881eb86c908af97c2ccf`.

```bash
cmake -S . -B /tmp/taskcompass-stage-f -G Ninja -DBUILD_TESTING=ON
cmake --build /tmp/taskcompass-stage-f --parallel 4
for key in "${!TASKCOMPASS_@}"; do unset "$key"; done
unset MYSQL_PWD
bash scripts/environment-report.sh --build-dir /tmp/taskcompass-stage-f \
   --output-dir /tmp/taskcompass-stage-f/evidence --context stage-f-linux-offline
for tier in focused acceptance full; do
   python3 scripts/phase13/run-stage-e-offline.py --platform linux --tier "$tier" \
      --build-dir /tmp/taskcompass-stage-f --evidence-dir "/tmp/taskcompass-stage-f/evidence/$tier" || break
done
/tmp/taskcompass-stage-f/TaskCompassDbDiagnostic
```

| Tier | Passed | Deferred | CTest time |
| --- | ---: | ---: | ---: |
| Focused | 4/4 | 28 | 2.11 s |
| Acceptance | 12/12 | 20 | 3.65 s |
| Full | 32/32 | 0 | 256.31 s |

The focused tier exercised the shared command service, daily work, workspace
codec and desktop. The acceptance tier also ran the modified context test and
storage/smoke checks. Each tier retains its selected/deferred inventory, test
timings, and results under `/tmp/taskcompass-stage-f/evidence/<tier>/`.
The offline diagnostic found QMYSQL available and loadable on Linux and
skipped the connection. No live suites were selected.
The full suite ran once with zero failures or skips. The three longest
offline fixture suites were Phase12DevelopmentUpgradeScripts (75.93 s),
Phase12Schema2BackupScripts (56.60 s), and Phase12GuiAcceptanceScripts
(30.30 s). Those timings support retaining the focused and acceptance tiers
for intermediate changes.

### Native Windows offline gate

In native MSYS2 UCRT64, use a clean checkout of the reviewed Stage F source.
Run once after the integration changes are stable.

```bash
bash scripts/phase13/09-build.sh
bash scripts/phase13/10-test.sh
```

Expect a fresh `build-ucrt64-stage-f/run.*/evidence` directory, a recorded
clean revision, an offline environment snapshot, and 34 selected tests with
zero deferred, failed or skipped. Review `full.*/selection.json`,
`ctest-inventory.json`, `ctest.xml` and `ctest.log` in that run's evidence.
The validator checks the entire inventory before executing the selected tier
and rejects the database suites. For defect iteration, use
`bash scripts/phase13/10-test.sh --focused` or `--acceptance`. The default
and explicit `--full` run the complete suite. A documentation-only change
does not warrant another full run. See the [owner-reported native result](#native-windows-stage-f-result).

Both launchers passed `bash -n` and refused execution on Linux even with
`MSYSTEM=UCRT64` inherited. A copied offline Windows simulation exercised
paths with spaces and UTF-8 text, scrubbed synthetic inherited credentials
and argument conversion state, and selected 34/4/12 for default/focused/
acceptance. It rejected a live executable alias, missing/unreviewed tests,
a stale build revision and reuse of a previous build after a build failure.
The simulated tools were `uname`, `git`, `cygpath`, CMake, Ninja, CTest and
the environment reporter. Only the mocked CTest executed simulated cases.
Evidence is `/tmp/taskcompass-stage-f/evidence/windows-launcher-mock.log`.

#### Native Windows Stage F result

On 2026-12-02 the owner reported that `bash scripts/phase13/09-build.sh`
completed all 102 Ninja steps and `bash scripts/phase13/10-test.sh` passed
34/34 offline tests in 1682.21 seconds, with zero failures or deferrals.
Both commands reported a clean checkout at
`d8725e529293823f7a23e584e05fdae237bd0290` on `jb_20261122_ms1p3`.
The reported source SHA-256 was
`b7f73461a872dd1852a66f27ad2b413f35c9a7b8aa7b7db1ea9e80f09322fa1f`.
The build used native Windows 10 build 19045, MSYS2 UCRT64, GNU C++ 16.2.0
and Qt Widgets 6.12.0. The scripts reported that MariaDB was not queried.

The reported evidence root is
`C:/Users/justin/repo/TaskCompass/build-ucrt64-stage-f/run.6keG8gWe/evidence`.
It contains `BuildNotes.md` and the environment snapshots
`environment-2026-12-02T220111.698331_0000-cbc18943.json` for the build and
`environment-2026-12-02T220835.349372_0000-dc942e53.json` for the test. The
reported full-tier evidence directory is `full.smPnQ3qS/`.

The slowest suites were Phase12DevelopmentUpgradeScripts (469.30 s),
Phase12Schema2BackupScripts (395.38 s), and Phase12GuiAcceptanceScripts
(194.85 s). Together they accounted for about 63% of the Windows run,
supporting continued use of the reduced tiers during development.

The Windows result and the previously recorded Linux 32/32 result complete
the Stage F offline regression gates. Only the milestone record changed for
this evidence update. References and the diff were checked without rerunning
application tests. The live schema-3 validation plan still requires review
and separate approval.

### Proposed isolated MariaDB 003 validation

**Review only.** Approve a native source/build revision, exact host,
server instance identity, credentials scope and evidence directory for each
operation before running these commands. Run Linux CentOS Stream 9 with
MariaDB 10.5.29 and native Windows MSYS2 UCRT64 with MariaDB 13.0.2. Use a new
disposable loopback-only instance per platform on TCP 3313, with a fresh data
directory and the literal schema `taskcompass_phase13_test`. Use an independent
instance on port 3314 for restore. Ports are proposed and require local
confirmation. Keep synthetic data only. Never use port 3306, a preserved
instance, or a Phase 1.1/1.2 database or dump as the fixture. Empty, populated,
constraint-only and interrupted cases each start from separate fresh fixtures
with reviewed dataset IDs. Archive a failed fixture before selecting another.
Server install and instance initialization commands depend on the native
installation and must be reviewed with the actual data directories first.
The only legacy live check is a schema-2 compatibility smoke test before
003. Do not replay Phase 1.1/1.2 acceptance. Compare old projections only
where the migration changes their tables or uses them as preservation evidence.

**F-DB-01 — Provision and verify isolation.** Approve the service, new schema,
new accounts and grants as a distinct step. On the isolated instance only,
use the administrative account to create the schema and the
`taskcompass_phase13_test@127.0.0.1` migration and
`taskcompass_phase13_app@127.0.0.1` runtime accounts. Obtain distinct passwords
through the approved secret channel. Use a protected provisioning session
with client history disabled. Do not save secret-bearing SQL in evidence.
Assert the endpoint and server data directory before the first CREATE. These
are the proposed statements for the primary fixture. Provision restore
separately only after its data directory and port are reviewed.

```sql
SELECT @@port, @@datadir, VERSION();
SELECT SCHEMA_NAME FROM information_schema.SCHEMATA WHERE SCHEMA_NAME='taskcompass_phase13_test';
CREATE DATABASE taskcompass_phase13_test CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
CREATE USER 'taskcompass_phase13_test'@'127.0.0.1' IDENTIFIED BY '<migration-secret>';
CREATE USER 'taskcompass_phase13_app'@'127.0.0.1' IDENTIFIED BY '<runtime-secret>';
GRANT SELECT, CREATE, ALTER, INDEX, INSERT, UPDATE ON taskcompass_phase13_test.*
   TO 'taskcompass_phase13_test'@'127.0.0.1';
GRANT SELECT ON taskcompass_phase13_test.* TO 'taskcompass_phase13_app'@'127.0.0.1';
```

Apply the runtime grants below after their tables exist. The first six grants cover the schema-2 baseline. Apply the final three
schema-3 grants only after 003 is verified. Schema-wide SELECT allows
journal and catalog verification including SHOW CREATE. Confirm with
`SHOW GRANTS FOR 'taskcompass_phase13_app'@'127.0.0.1'` and the analogous
migration account check. Audit/outbox DML is append-only for runtime. No
DELETE, DDL, account administration, system-table writes or grant option is
required. WorkEntry permits UPDATE only on the void projection and revision.
The privilege list is subject to native verification.

```sql
GRANT INSERT, UPDATE ON taskcompass_phase13_test.Task TO 'taskcompass_phase13_app'@'127.0.0.1';
GRANT INSERT, UPDATE ON taskcompass_phase13_test.Pillar TO 'taskcompass_phase13_app'@'127.0.0.1';
GRANT INSERT, UPDATE ON taskcompass_phase13_test.Project TO 'taskcompass_phase13_app'@'127.0.0.1';
GRANT INSERT, UPDATE ON taskcompass_phase13_test.Objective TO 'taskcompass_phase13_app'@'127.0.0.1';
GRANT INSERT ON taskcompass_phase13_test.CommandRecord TO 'taskcompass_phase13_app'@'127.0.0.1';
GRANT INSERT ON taskcompass_phase13_test.LocalChange TO 'taskcompass_phase13_app'@'127.0.0.1';
GRANT INSERT, UPDATE ON taskcompass_phase13_test.Context TO 'taskcompass_phase13_app'@'127.0.0.1';
GRANT INSERT, UPDATE ON taskcompass_phase13_test.TaskContext TO 'taskcompass_phase13_app'@'127.0.0.1';
GRANT INSERT, UPDATE (voidedAt, voidedByCommandId, localRevision)
   ON taskcompass_phase13_test.WorkEntry TO 'taskcompass_phase13_app'@'127.0.0.1';
```

In addition to the grant inspection, the runtime account must get a
privilege-denied response to each of these zero-row DML probes on schema 3.
Use only the approved fixture and confirm the actual authenticated identity
first. Run one statement at a time, capturing the exit code and diagnostic.
An unexpected success blocks the privilege gate.

```sql
SELECT DATABASE(), CURRENT_USER(), @@port;
DELETE FROM Task WHERE 1=0;
UPDATE SchemaMigration SET appliedAt=appliedAt WHERE 1=0;
UPDATE CommandRecord SET afterSnapshot=afterSnapshot WHERE 1=0;
UPDATE LocalChange SET immutablePayload=immutablePayload WHERE 1=0;
UPDATE WorkEntry SET note=note WHERE 1=0;
```

**F-DB-02 — Bootstrap, seed and baseline.** From a clean native build
directory, run with the migration principal and the tested strict date modes.
On Windows use the corresponding `.exe` binaries. Use a private Bash shell
without trace. Close it after the operation. The password prompt below is
for authentication. Require an empty catalog before bootstrap and exit on
any failed command.

```bash
set -e
export TASKCOMPASS_PHASE13_TEST_DB_ISOLATED=1 TASKCOMPASS_PHASE13_TEST_DB_HOST=127.0.0.1
export TASKCOMPASS_PHASE13_TEST_DB_PORT=3313 TASKCOMPASS_PHASE13_TEST_DB_NAME=taskcompass_phase13_test
export TASKCOMPASS_PHASE13_TEST_DB_USER=taskcompass_phase13_test
read -rsp 'Isolated migration password: ' TASKCOMPASS_PHASE13_TEST_DB_PASSWORD
printf '\n'
export TASKCOMPASS_PHASE13_TEST_DB_PASSWORD
./TaskCompassMigrate --phase13-test --apply --to-version 2
./TaskCompassMigrate --phase13-test --verify --to-version 2
```

Use the runtime shell below for a populated fixture. Create two synthetic
tasks (one independent, one owned by a synthetic project). Complete and
reopen the owned task once. Verify schema-2 legacy controls and matching
command/outbox records, with schema-3 controls absent. Leave the empty
fixture unseeded. Close all runtime clients before migration. Capture a
schema-2 dump, ordered Table/HEX projections of all original rows per the
schema-2 manifest, grants and the following metadata. Save the UUID and
version-2 schema fingerprint for review. Check the actual server modes in
native QMYSQL sessions. Require strict mode, NO_ZERO_DATE, NO_ZERO_IN_DATE,
no ALLOW_INVALID_DATES, and both FK and CHECK enforcement. Any instance
configuration changes require separate review.

```bash
mariadb --no-defaults --protocol=TCP -h 127.0.0.1 -P 3313 -u taskcompass_phase13_test -p \
   taskcompass_phase13_test -e 'SELECT DATABASE(),CURRENT_USER(),@@port,@@datadir,VERSION(),@@SESSION.sql_mode,@@foreign_key_checks,@@check_constraint_checks; SELECT id FROM Dataset; SELECT version,checksum,schemaFingerprint FROM SchemaMigration ORDER BY version; SELECT version,attemptState,lastCompletedStep FROM MigrationAttempt ORDER BY version;'
```

**F-DB-03 — Apply 003 and verify.** Approval must identify the reviewed
dataset UUID, schema-2 fingerprint, migration 003 checksum, pre-migration
backup digest, target and recovery route. Print the embedded SQL offline for
comparison. Run apply once from the migration shell above. Reconnect for
verification. Stop and capture journal/DDL on any error before further writes.

```bash
./TaskCompassMigrate --print-migration 3
./TaskCompassMigrate --phase13-test --apply --to-version 3 \
   --expected-dataset '<reviewed-fixture-uuid>' \
   --expected-baseline-fingerprint '<verified-v2-sha256>'
./TaskCompassMigrate --phase13-test --verify --to-version 3
mariadb --no-defaults --protocol=TCP -h 127.0.0.1 -P 3313 -u taskcompass_phase13_test -p \
   taskcompass_phase13_test -e 'SELECT version,checksum,schemaFingerprint FROM SchemaMigration ORDER BY version; SELECT version,attemptState,lastCompletedStep FROM MigrationAttempt ORDER BY version; SELECT id,priority,HEX(manualOrderKey) FROM Task ORDER BY manualOrderKey,CAST(id AS BINARY);'
```

Expect versions 1–3, completed attempts 2 and 3, attempt 3 step 10, the
approved checksum, unchanged old row projections, default priority 5 and
canonical backfilled ranks in deterministic UUID order. Inspect named
checks, generated keys, composite FK ordering and binary rank bytes per
the [Stage A compatibility cases](#mariadb-compatibility-details-and-fallback-gate). Verify that
the runtime account can run the application verifier and cannot perform the
prohibited operations. Test denied DDL and unauthorized DML only with
separately approved disposable probe objects/transactions and compare state
if a grant unexpectedly permits a statement.

Confirm the observed schema and account against `DATABASE()` and
`CURRENT_USER()` before each probe. For the empty fixture the backfill
query returns zero task rows. For a failed 003 verify that an ordinary
desktop connection refuses unverified catalog/journal state. Capture
`SHOW CREATE TABLE` for affected tables and the actual step reached
before considering any recovery.

**F-DB-04 — Native runtime.** With a verified fixture and approved runtime
grants, open two native QMYSQL sessions from the runtime build. This is
the runtime shell setup for both the schema-2 baseline and schema-3 cases.

```bash
export TASKCOMPASS_DB_ISOLATED=1 TASKCOMPASS_DB_HOST=127.0.0.1 TASKCOMPASS_DB_PORT=3313
export TASKCOMPASS_DB_NAME=taskcompass_phase13_test TASKCOMPASS_DB_USER=taskcompass_phase13_app
read -rsp 'Isolated runtime password: ' TASKCOMPASS_DB_PASSWORD
printf '\n'
export TASKCOMPASS_DB_PASSWORD
./TaskCompass
```

Before the first live launch, run `./TaskCompassDbDiagnostic` without
arguments from the native build directory to check that QMYSQL is available
and loadable. This invocation is offline. The desktop verifies the selected
database and authenticated account at connection time.

| Check | Action and expected result |
| --- | --- |
| Contexts and ordering | Create contexts A and B plus unassigned work. Assign two tasks to A, set one to priority 2 and move it before a priority-5 task in B. Preview and persisted state agree, the moved task adopts 5, and unrelated priorities stay fixed. Use the keyboard path for the reverse direction. Archive a context and verify its links survive and group as No context. Drop a linked task in No context and verify the link is cleared. Delete with confirmation, undo and redo, checking identical restored IDs and no lost tasks. |
| Corrected daily commands | Assign, change and clear a date. Verify Consumable deallocation and completion/reopening with a retained due date. Switch to Repeatable, verify permanent completion rejection, and advance to local tomorrow. Undo and redo dates across an injected midnight. Compare original link/rank and immutable work corrections. |
| Restart | Close both applications, capture a sorted full logical projection including task/type/date/context/link/work rows and receipt/outbox payload HEX, restart the fixture server and reopen the app. Re-export and compare bytewise on the same platform. Verify the GUI state and empty new session undo stack. |
| Concurrent revisions | Prepare a move in session A, update its destination anchor in B, then submit A's old preview. Expect stale rejection without a receipt, outbox or participant change. Repeat with two same-gap requests, a conflicting work correction, and stale undo after another client changes the task. Verify fresh retries are consciously reissued and use fresh revisions. |
| Faults and ambiguous commit | Under the native probe, inject a failure at each `afterWrite` ordinal for a cross-context move, context delete, work replacement, manual date change and Done for Today. Verify complete rollback with a separate connection. Exercise both committed and absent pairs for a lost acknowledgment, plus inconsistent audit/outbox refusal using an approved synthetic probe. No automatic replay. Inject migration journal/DDL/backfill failures on throwaway instances via the existing `afterStep` hook and inspect actual catalog and attempt state before any recovery. |
| Driver and DDL probes | Test prepared QMYSQL parameters for 127/128/129-byte rank boundaries, highest signed priority, NULL projections, non-ASCII text and valid/invalid date boundaries. Check named constraints and verify session modes in each connection. Collect native driver/plugin provenance, SQLSTATE and vendor codes, generated key behavior and composite FK cases. |

For the restart and rollback comparisons, pause writes and use this
data-only export from the reviewed instance. Keep each capture under a new
name in the protected evidence directory. Repeat with `--result-file=after.rows.sql`
and compare `cmp before.rows.sql after.rows.sql`. A rollback or restart
leaves these rows identical. After a successful command use ordered SQL
rows and payload bytes to account for the expected changes. A version
or dataset mismatch, missing audit/outbox row, or payload mismatch blocks
the gate. The join is limited to version-3 audit records.

```bash
mariadb-dump --no-defaults --protocol=TCP -h 127.0.0.1 -P 3313 -u taskcompass_phase13_app -p \
   --single-transaction --skip-lock-tables --skip-add-locks --skip-disable-keys --skip-triggers --no-create-info \
   --skip-extended-insert --skip-comments --skip-dump-date --order-by-primary --hex-blob \
   --result-file=before.rows.sql taskcompass_phase13_test
```

```sql
SELECT id, datasetId, taskType, dueDate, lifecycleStatus, priority, HEX(manualOrderKey), localRevision FROM Task ORDER BY id;
SELECT id, sortKey, archivedAt, deletedAt, localRevision FROM Context ORDER BY id;
SELECT id, taskId, contextId, deletedAt, localRevision FROM TaskContext ORDER BY id;
SELECT id, taskId, workDate, timeZone, kind, HEX(note), correctsEntryId,
       voidedAt, voidedByCommandId, localRevision FROM WorkEntry ORDER BY id;
SELECT a.operationId FROM CommandRecord a LEFT JOIN LocalChange c
  ON c.datasetId=a.datasetId AND c.operationId=a.operationId
  WHERE a.payloadVersion=3 AND (c.id IS NULL OR c.id<>a.id OR c.payloadVersion<>3
     OR c.localRevision<>a.resultingRevision OR BINARY c.immutablePayload<>BINARY a.afterSnapshot);
SELECT c.operationId FROM LocalChange c LEFT JOIN CommandRecord a
  ON a.datasetId=c.datasetId AND a.operationId=c.operationId
  WHERE c.payloadVersion=3 AND (a.id IS NULL OR a.payloadVersion<>3);
```

The ordinary CTest inventory remains offline. Existing integration
executables target earlier schemas and are unsuitable for these new runs.
The exact CLI commands above cover the available migration and GUI paths.
Before approval of automated fault injection, controlled-clock and native
binding probes, implement and review an allowlisted standalone runner and
fixture SQL with pinned IDs, exact invocation, rollback points and projections.
No such runner is claimed ready by this plan. An approval for migration
alone must not authorize these additional writes.

**F-DB-05 — Backup and restoration.** Use the schema-wide SELECT runtime
account for a transactional logical dump with writers paused and confirm
dump privileges on each server. Use unique protected evidence directories
and capture hashes before any restore. Use the fresh port 3314 target
with the same schema name, approved restore principal and sufficient
fixture-only DDL/DML grants. Verify destination identity and empty catalog
before loading. These commands assume the current working directory is that
new protected evidence directory. Use `baseline-v2.sql` for the pre-003
backup and `verified-v3.sql` for the post-runtime backup. Use the matching
native dump and restore tools. Restore provisioning and execution are
separate approvals.

On port 3314 only, provision `taskcompass_phase13_restore@127.0.0.1`
with its own secret and schema-level `SELECT, CREATE, INSERT`. Keep the
same-name migration account on that instance SELECT-only for verification.
Do not grant restore privileges to the application principal.

```sql
CREATE USER 'taskcompass_phase13_restore'@'127.0.0.1' IDENTIFIED BY '<restore-secret>';
GRANT SELECT, CREATE, INSERT ON taskcompass_phase13_test.*
   TO 'taskcompass_phase13_restore'@'127.0.0.1';
```

```bash
set -e
set -o noclobber
dump=verified-v3.sql
mariadb-dump --no-defaults --protocol=TCP -h 127.0.0.1 -P 3313 -u taskcompass_phase13_app -p \
   --single-transaction --skip-lock-tables --skip-add-locks --skip-disable-keys \
   --skip-add-drop-table --skip-triggers --hex-blob \
   --result-file="$dump" taskcompass_phase13_test
sha256sum "$dump" > "$dump.sha256"
sha256sum -c "$dump.sha256"
mariadb --no-defaults --protocol=TCP -h 127.0.0.1 -P 3314 -u taskcompass_phase13_restore -p \
   taskcompass_phase13_test < "$dump"
TASKCOMPASS_PHASE13_TEST_DB_PORT=3314 ./TaskCompassMigrate --phase13-test --verify --to-version 3
```

Use a new output name for every dump because the native dump program
opens `--result-file` itself. The verification command assumes the
port-3314 migration credential is already loaded in the shell. Compare
verified version and dataset, ordered logical rows and rank/payload
bytes, and read the restored state through the runtime GUI on port
3314. On DDL failure or unknown apply result, keep the interrupted 3313
fixture intact and restore the verified schema-2 backup into a separate
approved empty target. Verify with `--to-version 2`. There is no in-place
down migration or automatic replay. Compare same-platform dumps via stable
logical projections where formatting differs, retaining original bytes and
checksums as evidence.

### Historical approval request — Stage F offline review and isolated plan

The Linux and native Windows offline gates have passed. The next decision
is whether to proceed with **F-DB-01 on one isolated fixture**. Linux
(CentOS Stream 9, MariaDB 10.5.29) is the proposed first platform. The
proposed endpoint is `127.0.0.1:3313` and the schema is
`taskcompass_phase13_test`.

To prepare the F-DB-01 execution request, confirm the first platform and
provide or designate:

- The host and dedicated MariaDB instance or service name, its absolute
  data directory, and its loopback port. Indicate whether the instance
  already exists or needs initialization.
- The absolute evidence directory for this run.
- Any changes to the proposed migration and runtime account names or
  initial grants in F-DB-01. Use the approved secret channel for passwords.

The execution request will identify the exact native instance commands
if initialization is needed and the F-DB-01 SQL to create the empty schema
and the two fixture-only accounts with their initial grants. Verification
will confirm the server version, port and data directory before creation,
then check the empty schema and effective grants. If provisioning fails
partway, preserve the fixture and logs, inspect the actual state, and
review recovery before retrying.

F-DB-02 bootstrap, migration 003 apply, runtime write and fault probes,
restore, and Stage G each remain separate approval decisions. A response
with fixture details is enough to prepare the execution request. Live
work starts only after explicit approval of that request.

### 2026-12-02 — Formal Stage F offline acceptance and Linux preparation authorization

The owner formally accepted the Stage F offline integration review and the
Linux 32/32 and native Windows 34/34 full regression results. The owner approved
the isolated validation architecture in principle and authorized preparation
of F-DB-01 through F-DB-05, starting on Linux. Formal Stage F acceptance and
execution of any live checkpoint remain pending. The focused, acceptance and
full offline tiers remain approved. No full suite was repeated for this work.

### Linux fixture selection and read-only discovery

The Linux checkout is on CentOS Stream 9. The operator account is `justin`
(UID 1000). The host has `/usr/sbin/mariadbd` (10.5.29), the packaged
`/usr/bin/mariadb-install-db`, `/usr/bin/mariadb`, `/usr/bin/mariadb-dump`,
and `/usr/sbin/ss`. The initializer's help confirms fresh data-directory
bootstrap and socket authentication options. Reviewed these using `id`,
`cat /etc/os-release`, `command -v`, `mariadbd --no-defaults --version`,
and `mariadb-install-db --no-defaults --help`.

The read-only command
`ss -H -ltn '( sport = :3313 or sport = :3314 or sport = :3306 )'`
showed only `*:3306`. Sandboxed netlink access failed and the authorized
read-only retry succeeded. Recheck at execution because a later process could
occupy either candidate port. `/etc/my.cnf`, `/etc/my.cnf.d`, the
`/var/lib/mysql/mysql.sock` socket and `/run/mariadb/mariadb.pid` exist.
The sandbox could not query the service manager or read the default PID file.
Their contents and process identity are unnecessary for fixture selection.
No default instance command or SQL client connection was used.

Proposed first run uses
`/home/justin/repo/TaskCompass/build-phase13-db/run-linux-01` on this host.
The fixture base was absent at inspection. The script creates private
`3313/data`, `3313/tmp`, `3313/server.cnf`, `3313/server.sock`,
`3313/server.pid`, `3313/server.log` and `3313/launcher.log` paths. The
PID is assigned by the kernel at launch and verified against `/proc` and
the listener owner. The restore checkpoint uses separate `3314/` equivalents.
Evidence goes under the same run root in numbered `*-evidence/` directories.
The initializer runs as the operator with `--no-defaults --basedir=/usr`,
a dedicated `--datadir` and `--tmpdir`, socket authentication for the
operator, `--skip-test-db` and `--skip-name-resolve`. The server starts as a
user-owned standalone process with `--defaults-file=<instance>/server.cnf`.
That file binds 127.0.0.1 only, sets the private paths and strict SQL modes,
and disables local infile. No system service or existing instance is part
of the procedure.

### Numbered operator procedure and approval gates

The numbered scripts print their purpose without an execution option.
Run from the repository root. The reviewed checkout must be clean, with
the explicit revision pinned throughout the fixture lifetime. The following
preparation is offline and writes only the new build directory. The
`<reviewed-revision>` placeholder is the committed revision of this
procedure after review.

```bash
revision='<reviewed-revision>'
fixture='/home/justin/repo/TaskCompass/build-phase13-db/run-linux-01'
build='/home/justin/repo/TaskCompass/build-phase13-db-tools-linux-01'
bash scripts/phase13/11-provisioning.sh --prepare-build --revision "$revision" --build-dir "$build"
```

The build command records revision, binary SHA-256 values and an offline
environment report. Each live stage below requires approval of its specific
operation, and the option `--execute` selects the already approved operation.
The selectors take arguments and do not ask the operator to retype an
approval phrase. Credential prompts require a terminal and use secret input.

| Gate | Proposed invocation and verification |
| --- | --- |
| **F-DB-01 — Provision primary only** | `bash scripts/phase13/11-provisioning.sh --execute --revision "$revision" --fixture "$fixture"`. Rechecks both ports, creates the new instance, confirms PID/config/port/socket/data directory/version/modes, then provisions the empty synthetic schema and two narrowly scoped TCP logins. Confirms authenticated identities, empty catalog and expected schema grants. |
| **F-DB-02 — Bootstrap and seed** | `bash scripts/phase13/12-bootstrap.sh --execute --revision "$revision" --fixture "$fixture" --build-dir "$build"`. Verifies an empty fixture, runs 001/002, grants schema-2 runtime DML and seeds two tasks with an audited complete/reopen round trip. Records the dataset, version-2 fingerprint and SHA-256 of the rollback dump. Use `--empty` only for a separately approved empty-schema migration case. |
| **F-DB-03 — Apply 003** | `bash scripts/phase13/13-migration.sh --execute --revision "$revision" --fixture "$fixture" --build-dir "$build" --baseline-sha256 '<reviewed-sha256>'`. Requires matching baseline evidence, then applies and verifies 003 with the dedicated migrator. For an approved disposable interruption fixture, add `--migration-fault <ordinal>`. Negative ordinals −1 through −8 inject after DDL and before acknowledgment, while positive ordinals 1 through 11 use the existing journal hooks. Expected interruption records catalog and journal summaries and leaves the normal success marker absent. Use a fresh fixture for each interruption. |
| **F-DB-04 — Runtime and restart** | `bash scripts/phase13/14-native-probes.sh --execute --revision "$revision" --fixture "$fixture" --build-dir "$build"`. Grants the schema-3 runtime DML and tests explicit denial of prohibited SQL, strict native bindings, rollback at repository write boundaries, two-connection stale preview, correction history, midnight undo/redo and matched receipt lookup. A separate approved invocation with `--restart` stops and starts only the verified 3313 process and compares ordered row projections before and after. |
| **F-DB-05 — Backup and restore** | `bash scripts/phase13/15-restore.sh --execute --revision "$revision" --fixture "$fixture" --build-dir "$build"` captures and hashes schema 3. A separate approved invocation with `--restore --backup-sha256 '<reviewed-sha256>'` creates only the fresh 3314 fixture, restores the exact dump with a dedicated restorer, verifies schema/dataset through a SELECT-only verifier and compares byte-ordered logical row exports. |

At provisioning the migration account receives schema-scoped SELECT, CREATE,
ALTER, INSERT and UPDATE. This supersedes the earlier candidate INDEX grant.
All index creation in 001–003 appears inside CREATE TABLE or ALTER TABLE.
The runtime account receives schema SELECT at provisioning and only the
table or column DML listed in F-DB-01 at the appropriate later checkpoint.
Audit and outbox writes are INSERT-only. WorkEntry updates are limited to
void fields and revision. The 3314 restorer receives only SELECT, CREATE and
INSERT. These privileges still require native confirmation. SQL for provisioning
and grants is generated in `scripts/phase13/linux-db-validation.py`.
Secrets stay out of command arguments and logs. Provisioning SQL errors
suppress client output that could echo secret-bearing statements.

Checkpoint directories and result files are created exclusively. A lock
excludes concurrent numbered scripts on the same fixture. The scripts compare
the listener PID and loopback address, exact configuration, ownership and
absolute paths before each client invocation, then verify actual SQL identity
before consequential operations. The standalone probe also verifies its
configured dedicated account, port, native server data directory, and dataset.
Keep uncoordinated clients closed during backup, migration and restart.
If a checkpoint fails, preserve its private fixture, checkpoint log and
instance logs. Inspect the real process and database state under a separate
recovery approval before any retry, cleanup, rollback restore or reuse of a port.
No script removes a failed fixture.

### Native probe coverage and offline checks

`TaskCompassSchema3Probe` is an explicit CMake target under
`EXCLUDE_FROM_ALL`, with no CTest registration. Its Linux preparation covers
synthetic schema-2 seeding, QMYSQL rank byte limits, signed priority, valid and
invalid dates, NULL and UTF-8 note data, two connections interleaved to test
stale-anchor rejection, application clock crossing midnight, transaction
failure injection for move/correction/closure, and committed/absent receipt
lookup. The migration hook exercises controlled interruption points.
The suite does not yet simulate loss of a real COMMIT acknowledgment or all
raw composite-key, generated-column and SQL mode permutations listed in the
proposed plan. Those cases, simultaneous lock contention and native Windows
adaptation remain pending. Bytewise restart/restore checks and native grant
compatibility are prepared procedures, with no live result yet.

Preparation started at clean HEAD
`04faad0c61aa9c0191835becd537755902216e38` and was tested with the listed
changes in the working tree. Added the five numbered launchers, the shared
Linux operator driver, `tests/Schema3NativeProbe.cpp`,
`tests/Phase13LinuxValidationMocks.py` and the opt-in CMake target. This
milestone is the only documentation change. Earlier migrations, numbered
scripts and evidence were preserved.

```bash
cmake -S . -B /tmp/taskcompass-stage-f-db-prep -G Ninja -DBUILD_TESTING=ON
cmake --build /tmp/taskcompass-stage-f-db-prep --target TaskCompassSchema3Probe TaskCompassMigrate --parallel 3
python3 tests/Phase13LinuxValidationMocks.py
python3 -m py_compile scripts/phase13/linux-db-validation.py
ctest --test-dir /tmp/taskcompass-stage-f-db-prep -N --show-only=json-v1
cmake --build /tmp/taskcompass-stage-f-db-prep --target StorageSafetyTests --parallel 2
bash scripts/environment-report.sh --build-dir /tmp/taskcompass-stage-f-db-prep \
   --output-dir /tmp/taskcompass-stage-f-db-prep/evidence --context stage-f-linux-isolated-preparation
ctest --test-dir /tmp/taskcompass-stage-f-db-prep \
   -R '^(DatabaseSchemaTests|MigrationSqlPreview|StorageSafetyTests)$' --output-on-failure
git diff --check
```

The explicit build and rebuild passed, the seven mocked guards passed, and
the listed CTest inventory retained 32 offline entries with neither the new
probe nor the earlier live suites. All numbered scripts passed `bash -n`
and purpose-only invocations. The built probe rejected a synthetic configuration
for the development database on port 3306 before creating a connection.
Targeted offline CTest passed 3/3 in 0.16 seconds. The environment snapshot
is `/tmp/taskcompass-stage-f-db-prep/evidence/environment-2026-12-02T231348.277842_0000-6beb3bdf.json`.
The CTest inventory is `/tmp/taskcompass-stage-f-db-prep/ctest-inventory.json`.
No database was contacted, no instance initialized or started, and no live
statement was executed.

### Approval Requested — F-DB-01 Linux provisioning only

Approve the exact Stage 11 execution listed above for this CentOS Stream 9
host, after the reviewed revision is committed. The requested action creates
only `run-linux-01/3313` and evidence in the named repository-local fixture,
starts a user-owned MariaDB 10.5.29 process on `127.0.0.1:3313`, and creates the
empty `taskcompass_phase13_test` schema and the two named fixture accounts and
initial grants. An occupied port, existing run directory, identity mismatch,
unexpected grant or nonempty schema blocks the gate. Preserve any partial
state for review. F-DB-02 bootstrap, migration 003, runtime writes, restart,
restore, and Stage G require separate explicit approval.

### 2026-12-03 — Stage 11 credential rejection and recovery review

The owner approved F-DB-01 for `run-linux-01`. The offline pinned build
passed at `a380eadd4f065a8f0feea8448d707f7ec07d1eca`. The owner ran Stage 11
and reported a stop at the first password prompt because the script required
32 characters. The saved server log shows the isolated 10.5.29 process became
ready on 127.0.0.1:3313. The account-creation path collects all passwords
before issuing schema or account DDL, so the reported stop preceded that
DDL. No connection was made during this follow-up to verify catalog contents.
The run has no completion marker. Preserve
`build-phase13-db/run-linux-01/11-evidence/checkpoint.log` and the instance
files under `run-linux-01/3313/`.

Fixture passwords now accept short, nonempty values using letters, digits
or underscores, with distinct credentials for each account. That alphabet
keeps the values safe for the existing SQL literal construction. Stage 11
and restore now collect and validate credentials before initializing or
starting their instances. The terminal prompt and secret-handling rules
remain in place. The eight mocked checks passed, including the short-password
check. Python compilation and `git diff --check` passed. No live retry or
full regression was run.

**Approval Requested — Stage 11 recovery.** After reviewing and committing
the fix, approve a guarded shutdown of the old fixture on port 3313 if its
verified PID and listener are still active, and approve a fresh Stage 11
run under `build-phase13-db/run-linux-02` on the same port. Verify the old
PID, configuration, socket and data directory before shutdown, verify that
3313 is free before the new run, and preserve the old directory and logs.
A failed identity check or shutdown stops the procedure for inspection.
F-DB-02 remains pending.

### 2026-12-03 — Approved recovery of the interrupted Stage 11 run

The owner approved shutting down the old isolated process and running a fresh
Stage 11 in `run-linux-02`. The guarded shutdown verified the old listener
and PID, exact fixture configuration, loopback port 3313, data directory and
socket under `run-linux-01/3313`, socket principal `justin@localhost`,
MariaDB 10.5.29, and required SQL modes and checks. It issued `SHUTDOWN`
only on that socket. Afterward the old PID file, socket and listener were
gone, and port 3314 had no listener. The old fixture and logs were retained.

The password fix and this record are still working-tree changes. Stage 11
requires a clean, committed revision and secure terminal password entry.
After committing the reviewed changes, use a fresh build directory and
the same clean revision for both commands below. Stop on any failure.

```bash
revision=$(git rev-parse HEAD)
bash scripts/phase13/11-provisioning.sh --prepare-build --revision "$revision" \
   --build-dir /home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02 &&
bash scripts/phase13/11-provisioning.sh --execute --revision "$revision" \
   --fixture /home/justin/repo/TaskCompass/build-phase13-db/run-linux-02
```

Report the final status and evidence directory without credentials.
Provisioning acceptance and F-DB-02 remain pending.

### 2026-12-03 — Linux F-DB-01 provisioning passed

The owner ran the Stage 11 build and provisioning commands recorded above.
The build completed 30/30 steps on native CentOS Stream 9, GCC 11.5.0 and
Qt 6.10.3. The source was clean at
`67a83cc30066292334d475ece2c0e2f5bac5a1c9` with reported source SHA-256
`b590833d2a0f2df5833855ece622a4129ffe4cbec888baae3ccc5fc824e66289`.
The offline build stamp and environment snapshot are under
`build-phase13-db-tools-linux-02/` and its `evidence/` directory, respectively.
The snapshot is `environment-2026-12-03T180202.084945_0000-fd23bb3f.json`.

Stage 11 reported PASS and created `run-linux-02/11.done.json` with
the same revision. The saved identities under
`build-phase13-db/run-linux-02/11-evidence/` confirm MariaDB 10.5.29 on
port 3313, the fixture's private data directory and socket, strict date modes,
enabled CHECK and FK enforcement, and the two expected authenticated accounts.
The saved schema grants show SELECT for runtime and SELECT, CREATE, ALTER,
INSERT and UPDATE for the migrator, all without grant option. Stage 11
writes its completion marker only after its empty-schema check succeeds.
These findings are based on the owner output and saved files. This evidence
review made no database connections and reran no tests.

**Approval Requested — F-DB-02 only.** Review the provisioning result and
authorize schema-2 bootstrap, the reviewed schema-2 runtime grants, synthetic
seed data and the schema-2 rollback dump for `run-linux-02` on port 3313.
The runner currently requires a clean checkout at the exact fixture revision.
This evidence-only edit makes the checkout dirty, and committing it would
advance HEAD. Resolve how to retain the evidence and satisfy the revision
guard before F-DB-02 runs. Migration 003 and subsequent checkpoints remain
separate approval gates.

### 2026-12-03 — Development fixture credential policy

The owner clarified that Linux and Windows development and isolated test
accounts may use simple, user-selected credentials and reuse them across
fixture accounts. No length, complexity, generation or rotation policy is
imposed. This supersedes the earlier Stage 11 credential restrictions.
`AGENTS.md` records the policy for future milestones. Updated current
provisioning instructions in `docs/Building.md`, `docs/Installation.md`
and `docs/WindowsPhase1.1.md`.

Removed password-policy and repeat-entry checks from the development,
integration, Phase 1.1 and Phase 1.2 restore helpers where present. Phase 1.3
accepts shared short credentials and uses per-session SQL literal escaping
for quotes and backslashes with UTF-8 client text. Each account is prompted
once where its credential is needed. Existing account passwords and server
settings were not changed. Historical evidence, fixtures and migrations were
preserved. Isolation, grants, and approval checks continue to apply.

Updated mock cases for short and reused passwords, SQL escaping and secret
redaction. `python3 tests/Phase13LinuxValidationMocks.py` passed 9/9.
The focused offline DevDatabaseScripts, IntegrationDatabaseScripts,
Phase11ValidationScripts and Phase12RestoreScripts passed on Linux.
The first IntegrationDatabaseScripts run exposed a stale mock call log after
the changed prompt, which was corrected before the focused rerun passed.
Native Windows and live validation for these changes remain unexecuted.
F-DB-02 remains a separate approval gate.

### 2026-12-03 — F-DB-01 acceptance and fixture revision transition

The owner formally accepted Linux F-DB-01 for `run-linux-02` and approved the
development credential policy for future Linux and Windows milestones.
Both existing fixture directories and the original Stage 11 completion marker,
provisioning revision and evidence were preserved. The implementation below
supersedes the former requirement to hold the original HEAD indefinitely.

The runner now supports two offline Stage 11 actions for a provisioned
fixture. `--review-transition` shows the current and proposed revisions,
changed paths, exact diff SHA-256, and compatibility checksums.
`--approve-transition` records the transition only with the separately
approved digest and current revision. It appends a numbered JSON record
under the fixture's `revision-transitions/` directory and leaves existing
markers intact. The existing checkpoint lock serializes this with live
work. The runner rejects backward or unapproved transitions, incomplete
checkpoints, changed provisioning records and incompatible schema assets.
It compares committed 001–003, both schema manifests and the Qt resource
manifest against the original provisioning revision. This procedure does
not connect to MariaDB. Stage 12 still verifies the live isolated PID,
listener and both authenticated logins, and requires an empty catalog
before applying migrations.

Only Markdown working-tree edits are eligible to coexist with a reviewed
HEAD. A committed docs-only change can use an approved transition and
reuse the previous approved build if its binary hashes and embedded SQL
match. Changes outside Markdown require a build at the new approved
revision. The runner checks the build stamp, executable SHA-256 values
and embedded migration bytes before a live checkpoint.

The existing committed changes from `67a83cc30066292334d475ece2c0e2f5bac5a1c9`
through `b7c2808841c6870fe0b4227a78838e4391aafb18` cover credential policy,
operator documentation, the provisioning/restore scripts and their offline
fixtures. No migration, schema manifest or resource manifest differs.
The new runner and test changes remain uncommitted. Once committed,
review the full diff from the original provisioning revision before
approving the resulting target.

#### Offline checks

`python3 tests/Phase13LinuxValidationMocks.py` passed 13/13.
The added cases checked review without writes, correct diff approval,
preserved original marker, detection of changed provisioning evidence,
incomplete checkpoint refusal, schema checksum refusal, and build reuse
for unchanged non-documentation inputs. Ran `python3 -m py_compile
scripts/phase13/linux-db-validation.py`, Bash syntax checks for Stage 11
and 12, and `git diff --check`. Also inspected the saved run-linux-02
provisioning evidence, checked the original build stamp and verified that
`TaskCompassMigrate --print-migration` emits byte-identical SQL for 001–003.
No revision record was appended to the real fixture. No database operation,
provisioning rerun, or full regression suite was run.

#### Approval requested — revision transition and F-DB-02 execution

After the owner commits the reviewed source changes, use the committed
revision below. The first command is an offline review. Then approve the
printed source revision and diff SHA-256 explicitly. The second command
records that separate approval. Use a fresh build directory for this
source-changing transition.

```bash
fixture=/home/justin/repo/TaskCompass/build-phase13-db/run-linux-02
build=/home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-schema2
original=67a83cc30066292334d475ece2c0e2f5bac5a1c9
revision=$(git rev-parse HEAD)
git diff "$original" "$revision"
bash scripts/phase13/11-provisioning.sh --review-transition \
   --fixture "$fixture" --from-revision "$original" --revision "$revision"
```

```bash
bash scripts/phase13/11-provisioning.sh --approve-transition \
   --fixture "$fixture" --from-revision "$original" --revision "$revision" \
   --reviewed-diff-sha256 '<explicitly-approved-diff-sha256>' &&
bash scripts/phase13/11-provisioning.sh --prepare-build \
   --revision "$revision" --build-dir "$build"
```

**Await separate F-DB-02 execution approval before running this command.**

```bash
bash scripts/phase13/12-bootstrap.sh --execute \
   --fixture "$fixture" --revision "$revision" --build-dir "$build"
```

The scope is only the existing `run-linux-02` fixture on 127.0.0.1:3313.
Stage 12 prompts once per account, verifies fixture identity and an empty
schema, applies migrations 001 and 002, explicitly verifies schema 2,
grants the reviewed schema-2 runtime DML, and seeds two synthetic tasks with
audited completion and reopening. It saves the baseline dump, checksum,
dataset UUID and schema fingerprint. Expect `12.done.json`,
`12-evidence/baseline-v2.sql` and `baseline.json`. On failure, stop and
preserve the partial fixture and evidence for review. Migration 003,
changes to any existing development database, and Stage G remain outside
this approval.

### 2026-12-03 — Reviewed revision and pinned build for F-DB-02

The owner accepted the transition implementation and authorized offline
preparation. Reviewed the full committed diff on `jb_20261122_ms1p3` from
`67a83cc30066292334d475ece2c0e2f5bac5a1c9` to
`a9b8873423a437f9baebd5fef9dc3d1264119c7b`. The 14 changed paths cover the
credential policy, runbook updates, revision approval guards and offline
fixtures. No production C++ or migration/schema inputs changed.

Stage 11 `--review-transition` confirmed forward ancestry, the saved
fixture allocation and provisioning completion, both saved authenticated
identities and the exact saved server configuration. The SHA-256 values
for migrations 001–003, both schema manifests and the Qt resource manifest
match the provisioning revision. The fixture is eligible for the offline
transition. Stage 12 will verify the running instance and empty schema
again before making changes. The report is in
`build-phase13-db-tools-linux-02-schema2/evidence/fixture-transition-review.txt`.
Its reviewed diff SHA-256 is
`e0fbe1c66000f45e421c4e40fe374076bedc95f35d1ebc4f4779f651383943ee`.

Stage 11 `--prepare-build` passed 30/30 build steps at the proposed
revision on CentOS Stream 9, GCC 11.5.0 and Qt 6.10.3. The build stamp and
executable hashes matched, and `--print-migration` returned byte-identical
SQL for each of 001–003. Build evidence is in
`build-phase13-db-tools-linux-02-schema2/evidence/`, including
`environment-2026-12-03T220248.532093_0000-5725c0c5.json`.
The executable SHA-256 values are:

- `TaskCompassMigrate` `70699a5d7a048d37707eb42c218b2613df54a93dfa2f42de2b970bac1f1c451c`
- `TaskCompassSchema3Probe` `940aa784fa02adfcb10b779353c2c7807ae2d8b89facb3a3ca21fc1198b4b184`

No database was contacted. There is no new transition record or Stage 12
evidence. Previous fixtures and markers were preserved.

#### Exact approval requested — record transition and execute F-DB-02

Approve the transition from `67a83cc30066292334d475ece2c0e2f5bac5a1c9`
to `a9b8873423a437f9baebd5fef9dc3d1264119c7b` at the diff SHA-256 above
and separately approve Stage 12 on the same existing
`run-linux-02` fixture. Keep HEAD at the reviewed revision. This Markdown
evidence update can remain uncommitted under the runner's documented guard.

```bash
fixture=/home/justin/repo/TaskCompass/build-phase13-db/run-linux-02
build=/home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-schema2
original=67a83cc30066292334d475ece2c0e2f5bac5a1c9
revision=a9b8873423a437f9baebd5fef9dc3d1264119c7b
bash scripts/phase13/11-provisioning.sh --approve-transition \
   --fixture "$fixture" --from-revision "$original" --revision "$revision" \
   --reviewed-diff-sha256 e0fbe1c66000f45e421c4e40fe374076bedc95f35d1ebc4f4779f651383943ee &&
bash scripts/phase13/12-bootstrap.sh --execute \
   --fixture "$fixture" --revision "$revision" --build-dir "$build"
```

The first operation appends only the fixture revision record. The second
verifies port 3313, the instance and empty test schema, applies 001/002 and
verifies schema 2, adds reviewed runtime grants, seeds synthetic tasks and
validates completion/reopening, then saves the baseline dump, SHA-256,
dataset UUID and schema fingerprint. Each account credential is prompted
once in the terminal. Existing passwords may be simple or shared across
accounts. If either command fails, preserve the evidence and inspect before
retrying. This request excludes migration 003, other databases and Stage G.

## 2026-12-03 — Daily-task requirements correction

The owner corrected the Stage E interaction contract after interactive testing.
This section supersedes the earlier daily closure and resume requirements and
the pending Stage F execution requests. The original Stage E acceptance and
Stage F offline and provisioning results remain historical evidence. No
corrective application work or database execution is authorized by this review.

### Fixture and migration status

Read-only repository and evidence inspection at
`86caa82` on `jb_20261122_ms1p3` found the retained interrupted
`run-linux-01` and the accepted `run-linux-02/11.done.json` and
`11-evidence/`. The latter still has the Stage 11 allocation record and
server files. There is no `revision-transitions/`, `12-evidence/`,
`12.done.json`, `baseline.json`, migration 003 attempt evidence, or
`upgraded.json` in the visible fixtures. The latest recorded execution is
the owner's successful Stage 11 provisioning. Stage 12 was not run in the
recorded procedure and there is no evidence 003 was applied or attempted
on an inspected live fixture. The review used `git status --short --branch`,
`git log -4 --oneline`, and filesystem inspection of
`build-phase13-db` and repository-local checkpoint markers. No live
catalog was queried. Status of any unreported external fixture requires
owner confirmation before selecting the migration path.

### Requirements and proposed representation

| Owner requirement | Proposed implementation |
| --- | --- |
| Consumable and Repeatable | Store Task.taskType with values `consumable` and `repeatable`. Default new captures and pre-type records to Consumable. Expose the choice in New/Edit Task. Phase 1.3 Repeatable implies Daily, with no separate rule field until another rule is needed. |
| Clear or advance the date | Add nullable Task.dueDate as SQL DATE and a validated date-only value in the domain and codecs. In the active task list NULL means Unallocated and any date means Allocated, including overdue dates. Store no allocation flag, join row, day-closed boolean or new task occurrence for this slice. Future planning may add scheduled commitments independently. |
| Done for Today | Shared active-task command clears the Consumable date or sets the Repeatable date to captured local today plus one calendar day. It preserves UUID, lifecycle, ownership, primary context, priority and rank. Other tasks and their dates remain untouched. A command that would leave the date unchanged is a no-op. |
| Permanent completion | Preserve Consumable completion and explicit reopen, including history. Proposed default is to retain its due date as task metadata during completion and exclude completed tasks from active allocation. Reopening returns the task to active with that same date. Reject completion of a Repeatable task on every service entry path, including compensation validation. Reject changing a completed task to Repeatable until reopened. |
| Daily recurrence | The application captures the current date and configured zone at command issue using the injectable clock. A shared domain recurrence calculation takes a local date and rule and returns tomorrow by calendar arithmetic. Do not derive tomorrow from the old due date or add 24 UTC hours. Reject invalid dates and date overflow before writing. The same task UUID represents the next date, with no backfill, timer-driven rollover or missed instance accumulation. |

Use the existing task-row completion checkbox and add a **Done for Today**
checkbox as a momentary action. For an active Repeatable task Completed is
visibly disabled, including keyboard and menu command paths. Remove the
Worked Today and daily-state columns, End Day/Resume Day/Resume Today
actions, and closed-only filter. Controls refresh from committed state. A
remaining row shows Done for Today unchecked, and feedback identifies its
new date or Unallocated. If a view filters out the changed row, the result
remains discoverable through the existing task views. Leave grouping,
drag preview, keyboard ordering, numeric priorities and context behavior
from Stages B–D intact. The proposed scope adds a type selector and visible
date/allocation feedback. The wizard, advanced recurrence, date grouping
and general date editing/rescheduling remain deferred. Use seeded dates
in the acceptance fixture.

### Command, storage and history impact

- Keep CommandService, workspace transactions, revision checks, task-root
  receipts, LocalChange, task lifecycle and existing context/rank commands.
  Store exact previous and resulting nullable dates in the compensating
  receipt, and record captured local date, zone and issue instant. Give the
  scheduling command a distinct audit kind in the corrected schema. Use
  matching CommandRecord/outbox payloads and an atomic task-date update.
  Guard the task revision and applicable type/lifecycle state. Rejection or
  rollback leaves the row, audit/outbox and undo stack unchanged.
- Undo restores the exact prior date, including NULL. Redo reapplies the
  stored result after an intervening date or zone change. Undo/redo never
  recalculate the date or revive a superseded disposition. Existing task edit
  and mixed-history receipts must preserve type/date when unrelated fields
  change. Date/type are outside the rank tuple and topology.
- Keep WorkEntry records, historical kinds, correction links, and
  completion history. Keep an explicit Work History view as a secondary
  path, with existing entries and corrections available. Proposed default
  is for Done for Today to record the scheduling action in the audit only.
  It creates no inferred work session. Retire new quick-marker
  and daily-disposition command paths from the corrected workflow,
  including its action gating, controller signals and filtering. Preserve
  readers of durable historical payloads where that format exists.
- The present Task C++ struct and migrations 001–003 contain no task type
  or due date. The current Stage E implementation uses WorkEntry,
  TaskDayDisposition and daily receipt patches, with closure and resume in
  the window, controller and filter. Adding the two Task columns affects
  domain validation, workspace codecs/repositories, task editing, receipt
  encoding and compensation. Keep the schema-2 runtime projection and
  legacy commands working with compatible defaults. Expose the corrected
  date mutation only when its storage schema is verified.

### Migration decision and diagram impact

**Recommended if the owner confirms the original 003 was never applied or
attempted on any live fixture:** revise the unaccepted 003 candidate in
place. Preserve its old source revision, checksum and results as historical
evidence. Add compliant Task type/date columns and constraints, including
the Repeatable lifecycle restriction. Keep the approved context, rank,
WorkEntry and audit structures. Omit TaskDayDisposition and its write
paths from the new candidate, since no durable rows would exist to preserve.
Replace the old daily command kind checks with the new scheduling audit
support. Update both relevant schema-verifier and resource inputs, journal
step expectations, original projection preservation checks and the targeted
migration compatibility cases. Leave 001 and 002 immutable.

**If any fixture applied or attempted original 003:** preserve its SQL and
checksum. Use a subsequent migration (004) for the new columns, constraints
and scheduling audit kind. Retain TaskDayDisposition and old daily receipt
formats as historical data. Existing closures are not transformed into
dates, allocation, task type, or completion. Incomplete 003 attempts stay
preserved for separate recovery review. The new application can gate the
corrected workflow on verified revision 004. Any source-transition record
or build pinned to the prior candidate remains historical, with a new
compatibility review needed if the schema inputs change.

No SQL or diagram files changed in this review. During implementation,
regenerate and check `docs/diagrams/DatabaseSchema.md` and its SVG against
the selected cumulative SQL. The proposed conceptual fields in DataModel.md
do not describe deployed columns.

### Proposed implementation and acceptance

1. **Source correction after design approval.** Confirm migration provenance
   and choose 003 revision or 004. Update task types, nullable date, calendar
   calculator, schema/codec and the shared command and history transaction.
   Update editor, task-row controls and secondary history. Keep authorization
   for live execution separate.
2. **Targeted acceptance on Linux and native Windows.** Update
   `DailyWorkTests`, `OrganizationDesktopTests`, `PersistentDesktopTests`,
   `ContextStageTests` mixed history, `WorkspaceCodecTests`,
   `SchemaConstraintsTests` and schema/migration preview checks as affected.
   Replace superseded closure assertions with the approved new contract.
   Retain existing unaffected assertions and useful work-history regression
   coverage. Run focused/stage-acceptance tiers for correction and use
   previously accepted Stage B–D coverage to select ordering smoke cases.
3. **Resume remaining F/G checks on the approved schema.** Reissue the
   transition/build review for the corrected source. The current guard
   deliberately rejects changed schema inputs. If revising unapplied 003,
   review a narrowly scoped successor-candidate transition for the verified
   empty F-DB-01 fixture, retaining original digests and a separate candidate
   digest. If 004 is required, validate original 003 and the upgrade to 004
   without rewriting prior evidence. Reuse Stage 12's isolated schema-2
   baseline, then update native QMYSQL, rollback, conflict, restart and
   backup/restore checks to exercise type/date and history rather than
   new daily-disposition writes. Use the existing numbered procedure and
   probe infrastructure where applicable. Hold pending Stage 12 and every
   later live operation until the corrected plan and live scope are approved.
   Run the full offline suites for final Stage G, with focused reuse during
   development.

On each desktop, verify a dated Consumable becomes Unallocated while active,
a Repeatable becomes due tomorrow while active, and an untouched task keeps
its date. Verify UUID, project/objective, context, priority and rank before
and after. Check disabled Completed for Repeatable and completion/reopen for
Consumable. Exercise keyboard activation, unchecked state after successful
action, hidden controls/filter removal, and history preservation. Undo and
redo both types across a simulated midnight and zone change. Automated cases
cover NULL and non-NULL prior dates, already-tomorrow no-op, local/UTC date
differences, DST and month/leap/year transitions, stale revisions,
non-GUI completion rejection, and full rollback. Later authorized native
database runs must confirm dates and receipts survive restart and restore
on both platforms.

### Approval Requested — correction design only

Review the proposal to derive active allocation from dueDate, reuse the Task
row for daily recurrence, retain the due date across Consumable completion
and keep work history secondary. Confirm whether any approved or external
fixture applied or attempted original migration 003. Approve the corrective
source plan and the corresponding migration path before implementation.
Further live validation stays on hold, including the previously requested
revision transition, F-DB-02 and migration 003.

### Corrective implementation and offline validation

The owner approved the correction and confirmed original migration 003 was
never attempted or applied. The owner also approved direct optional date
editing in New Task and Edit Task. This supersedes the earlier proposal to
defer date entry. The daily planning wizard and advanced recurrence remain
deferred.

The domain, command service, receipts, codecs, MariaDB workspace projection
and Qt UI now carry task type and nullable date. The editor uses a calendar
popup with an explicit **Set due date** checkbox. The task grid shows
**Done for Today**, **Completed**, **Due date**, **Allocation** and
**Task type**. Repeatable completion is disabled both in the grid and the
Task menu and rejected in the service. Completed Consumable tasks keep
their dates. Manual type/date edits and Done for Today are undoable. Date
advance uses captured local date plus one calendar day and redo restores
the recorded result. The Work History dialog retains session entry,
correction and completion history. The primary Worked Today and closure
controls, closed-only filter and disposition transaction paths are retired.

The revised 003 places the task type/date ALTER at the final DDL position,
previously occupied by the disposition CREATE. This retains eight DDL
statements and the existing ten completed journal steps. The revised
schema includes Task type/lifecycle and date checks, the `done-today`
audit kind, and no TaskDayDisposition. The verifier checks old data
preservation and the new legacy defaults. No migration or grant was run.
Original 003 is preserved at revision
`417890b32c98b2a2d863d3771c7831a67c41a93f` with SHA-256
`86e4a84969a6eb36e77682ef2b8410546dbd511607a11840c817568c294abf32`.
Revised 003 SHA-256 is
`b2a5d4921f1a8c670882bc2f97ab36319dd14118884592f7ef17b8a17d2db507`.
Migrations 001/002 and their schema registry are unchanged.

Regenerated the schema-3 manifest and the Mermaid Markdown and SVG using
`python3 docs/diagrams/GenerateDatabaseSchema.py --manifest-only` and
`python3 docs/diagrams/GenerateDatabaseSchema.py`. Chromium required an
escalated local render because its sandbox startup failed inside the
workspace sandbox. `python3 docs/diagrams/GenerateDatabaseSchema.py --check`
verified 12 tables, 123 columns, 29 SQL FKs and two logical references.
Native GUI review of the rendered layout remains pending.

Source changes are in Task, CommandService, the daily-work/receipt types,
persistent Qt window/model/filter, workspace persistence and codec,
migration runner, validation grants/probe, schema artifacts and focused
tests. Windows launchers 16/17 add separate build and evidence selection.
The offline test inventory is unchanged. The credential policy and prior
evidence remain intact.

```bash
cmake -S . -B /tmp/taskcompass-daily-correction -G Ninja -DBUILD_TESTING=ON
cmake --build /tmp/taskcompass-daily-correction --parallel 4
cmake --build /tmp/taskcompass-daily-correction --target TaskCompassSchema3Probe --parallel 4
for key in "${!TASKCOMPASS_@}"; do unset "$key"; done
unset MYSQL_PWD
bash scripts/environment-report.sh --build-dir /tmp/taskcompass-daily-correction \
  --output-dir /tmp/taskcompass-daily-correction/evidence --context phase13-daily-correction-linux
python3 scripts/phase13/run-stage-e-offline.py --platform linux --tier acceptance \
  --build-dir /tmp/taskcompass-daily-correction \
  --evidence-dir /tmp/taskcompass-daily-correction/evidence/acceptance-final
```

CentOS Stream 9 with Qt 6.10.3 passed the 12-test database-free acceptance
tier in 3.90 seconds, with 20 deferred. The first attempt passed 10/12.
It caught an outdated table-count assertion, an omitted disabled flag for
Repeatable completion, and missing navigation signal connections. The
final run exercises those corrections, the manual date editor via Qt tests,
UTC versus Denver midnight, mixed receipts, work corrections and Stage B–D
regressions. The standalone native probe built and was not executed.
Evidence is under `/tmp/taskcompass-daily-correction/evidence/`, including
`acceptance-final/selection.json`,
`acceptance-final/ctest-inventory.json` and
`environment-2026-12-04T001246.757701_0000-f8d21e6b.json`.
The source revision is the original HEAD plus the corrective working-tree
changes. No full suite or live fixture operation ran.

### Corrective native and interactive acceptance

On the reviewed clean source in a native Windows MSYS2 UCRT64 terminal:

```bash
bash scripts/phase13/16-daily-build.sh
bash scripts/phase13/17-daily-test.sh
```

Expect the reviewed offline inventory with 12 executed and 22 deferred
by default. Keep `build-ucrt64-daily-correction/run.*/evidence/`.
The scripts sanitize inherited database configuration and check the entire
inventory before running the selected tier. Report the build revision
and test/evidence summary before manual review. No native Windows result
has been received yet.

Launch the memory-only interactive fixture from the repository root.
On Linux use the corrected build directory:

```bash
/tmp/taskcompass-daily-correction/OrganizationDesktopTests --manual-daily-tasks
```

On Windows use the most recent successful stage 16 build:

```bash
run=$(cat build-ucrt64-daily-correction/latest)
"build-ucrt64-daily-correction/$run/OrganizationDesktopTests.exe" --manual-daily-tasks
```

The starting clock is January 15, 2026 at 23:59 UTC. Home A is Consumable
with due date January 15, Home B is Repeatable with due date January 14,
and Home C is Consumable with due date January 20. Restarting this fixture
resets sample data. Report each checkpoint as PASS or FAIL on each platform.

| Checkpoint | Actions and expected result |
| --- | --- |
| EC-01 | Open New Task. Verify Consumable and Set due date off. Enter a title, select Repeatable, enable Set due date, choose January 19 and save. Verify Repeatable, January 19 and Allocated appear in its row. |
| EC-02 | Edit the new task. Change the date to January 21 and save. Edit again, clear Set due date and change to Consumable. Verify Unallocated and no date. Undo and redo the last edit to verify both type and exact date restore and clear together. |
| EC-03 | On Home A, check Done for Today. Verify the date clears, Allocation becomes Unallocated, and the row is still active with Done for Today unchecked. Undo restores January 15. Redo clears it. |
| EC-04 | On Home B, activate Done for Today with the keyboard (focus the checkbox cell and press Space). Verify January 16, even though the previous date was January 14. Verify Completed is disabled in the grid and Task menu. Press F12 to advance the fixture clock by one day, then undo and redo. Verify January 14 then January 16. |
| EC-05 | Complete Home C. Enable Show completed tasks and verify January 20 is still shown. Reopen via its Completed checkbox or Task menu. It is active and Allocated with January 20. Turn Show completed tasks off. |
| EC-06 | Open Task → Work History for Home A. Verify legacy history is visible. Add a work session, open history again, and replace its note. Verify history records the original and correction. Verify Worked Today, Resume Today and the closed-only filter are absent. |
| EC-07 | Cross-context drag a dated task, then undo, and perform a keyboard reorder. Verify the same task retains its type and date through both. Check another untouched task's date remains unchanged. |

### 2026-12-03 — Corrective Stage E Linux acceptance

The owner formally accepted the corrective Linux automated and interactive
results. The automated evidence remains the previously recorded Linux
12/12 offline acceptance run. The owner reported 7/7 interactive passes:

| Checkpoint | Owner-reported Linux result |
| --- | --- |
| EC-01 — New task creation | PASS |
| EC-02 — Manual editing | PASS |
| EC-03 — Consumable Done for Today | PASS |
| EC-04 — Repeatable Done for Today | PASS |
| EC-05 — Permanent completion | PASS |
| EC-06 — Work history and simplified interface | PASS |
| EC-07 — Ordering regression | PASS |

The owner did not supply a separate manual build revision or evidence
directory. This update changed only the milestone document. The Linux
tests were not repeated.

### Approval Requested — corrective native Windows acceptance

Use a clean native Windows MSYS2 UCRT64 checkout on `jb_20261122_ms1p3`
containing corrective source revision `09aee2234a6ea59963dedcbdce928ff4c009d0be`.
Run the [corrective native procedure](#corrective-native-and-interactive-acceptance)
in order. Stage 16 builds the test fixture, then Stage 17 runs the default
12-test offline acceptance tier. If both pass, launch the memory-only
fixture from that same Stage 16 build and run EC-01 through EC-07 once.
Send the build revision, Stage 17 test summary, evidence directory, and
PASS/FAIL for each checkpoint. Formal corrective Windows acceptance
remains pending.

Stage F live database validation, Stage 12, migration 003, and Stage G
remain on hold. The existing fixture transition guard rejects changed schema
inputs by design. A separately reviewed transition for the accepted empty
fixture is still required before using that fixture for live validation.

### 2026-12-03 — Windows interactive correction and Stage F preparation

The owner reported Windows PASS for **EC-01 New task creation**, **EC-02
Manual editing**, **EC-03 Consumable Done for Today**, **EC-04 Repeatable
Done for Today**, **EC-05 Permanent completion**, **EC-06 Work history and
simplified interface**, and **EC-07 Ordering regression**. The Linux
corrective acceptance remains recorded above.

No Windows Stage 16 or 17 results were present in the supplied output or
the accessible checkout/build artifacts. Corrective Stage E closure remains
pending. To reconcile the existing run, provide the Stage 16 success
summary with source revision and evidence path, plus the Stage 17 summary
or `acceptance.*/selection.json` and `ctest.log` showing the same build,
test count, duration and outcome. The default tier should have 12 tests
executed with zero failures and skips. Include the Windows environment
snapshot if it is available. A rerun is unnecessary if the saved results
are available.

#### Corrected fixture transition

Added an explicit Stage 11 `--successor-candidate` route for the accepted
`run-linux-02` allocation at its original provisioning revision
`67a83cc30066292334d475ece2c0e2f5bac5a1c9`. It applies only to the
reviewed schema-3 correction pair and refuses any Stage 12 or later
evidence, completion marker, baseline, upgraded identity or restore
instance in the fixture. Both old and new schema input hashes are
recorded in an append-only transition record under the existing lock.
After the approved transition, routine future transitions require
identical schema assets to the current approved revision. Recorded
provisioning identity and completion remain immutable. Stage 12 still
checks the actual endpoint, PID, authenticated identities and empty
schema before DDL.

Verified migration 001 and 002, their accepted schema manifest and the Qt
resource manifest are byte-identical to provisioning. Verified the corrected
schema registry against migrations. Old and new 003 and schema-3 manifest
hashes are pinned in the driver:

| Asset | Original SHA-256 | Corrected SHA-256 |
| --- | --- | --- |
| 003 | `86e4a84969a6eb36e77682ef2b8410546dbd511607a11840c817568c294abf32` | `b2a5d4921f1a8c670882bc2f97ab36319dd14118884592f7ef17b8a17d2db507` |
| Schema3Manifest.json | `a2c60f2787bb0aa4de6eb00caa0414a792f5733746e3e9597867b66e719220f5` | `de883c472a66815033a67056e4e9c31d41cfeba943565a2ffc054525f42e399a` |

Reviewed 12–15. Stage 12 prepares only schema 2 and its synthetic baseline.
Stage 13 still checks the reviewed baseline and uses the corrected embedded
003; both candidates use eight DDL statements and finish journal step 10.
Stage 14 now probes manual date assign/change/clear, Consumable deallocation,
date retention through completion/reopen, Repeatable completion rejection
without an audit write, and Repeatable tomorrow with compensating dates
across midnight. A second connection observes persisted rows and detects
rollback of date edits and advancement. Context links, owner, priority, rank
and work corrections are checked alongside task state. Stages 14 restart
and 15 backup/restore compare ordered full row exports including task type
and nullable date, so the existing restart/restore mechanism covers the
corrected fields. The remaining runtime plan no longer expects disposition
rows or closure/resume. Native behavior is still unverified. No new live
infrastructure or application code changed.

Targeted checks ran with
`python3 tests/Phase13LinuxValidationMocks.py` (15/15),
`python3 tests/DatabaseSchemaTests.py` (6/6),
`python3 docs/diagrams/GenerateDatabaseSchema.py --check`, and
`cmake --build /tmp/taskcompass-daily-correction --target TaskCompassSchema3Probe TaskCompassMigrate --parallel 2`.
The executables built and all three offline embedded SQL previews matched.
A read-only check of the saved provisioning evidence and committed
candidate `9de699c` found no incompatibility or Stage 12 artifacts.
The procedure and test edits are uncommitted. No transition record, live
database operation, migration, or full regression run was performed.

#### Approval Requested — revised transition and F-DB-02 execution

Once the successor procedure is committed, obtain the exact revision and
diff digest offline. Keep the reviewed source at that revision for build
and later execution. These commands prepare evidence only:

```bash
fixture=/home/justin/repo/TaskCompass/build-phase13-db/run-linux-02
build=/home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-corrected
original=67a83cc30066292334d475ece2c0e2f5bac5a1c9
revision=$(git rev-parse HEAD)
bash scripts/phase13/11-provisioning.sh --review-transition --successor-candidate \
  --fixture "$fixture" --from-revision "$original" --revision "$revision" &&
bash scripts/phase13/11-provisioning.sh --prepare-build --revision "$revision" --build-dir "$build"
```

After corrective Windows acceptance and explicit approval of the exact
reviewed revision and diff SHA-256, the first command below appends only
the successor record. After explicit F-DB-02 approval, the second command
verifies the existing isolated empty schema at 127.0.0.1:3313, applies 001
and 002, verifies schema 2, grants reviewed runtime DML, seeds the two
synthetic tasks with completion/reopen validation, and captures the schema-2
backup, checksum, dataset UUID and fingerprint. Enter the existing fixture
credentials once per account in the terminal.

```bash
bash scripts/phase13/11-provisioning.sh --approve-transition --successor-candidate \
  --fixture "$fixture" --from-revision "$original" --revision "$revision" \
  --reviewed-diff-sha256 '<explicitly-approved-diff-sha256>'
bash scripts/phase13/12-bootstrap.sh --execute \
  --fixture "$fixture" --revision "$revision" --build-dir "$build"
```

An identity, checksum, permission or schema mismatch stops the checkpoint.
Preserve the partial fixture and logs on error. Migration 003, other
fixtures, further live checkpoints and Stage G remain outside this request.

### Corrective Stage E closure — native Windows evidence received

The owner supplied matching Stage 16 and Stage 17 console results. Stage 16
(`bash scripts/phase13/16-daily-build.sh`) completed 102/102 steps. Stage 17
(`bash scripts/phase13/17-daily-test.sh`) passed 12/12 offline tests in
8.68 seconds with 22 deferred. Both used a clean source revision
`9de699c05add678f21364ac4d807fc5a135ab9c0`, source SHA-256
`e924bde362ecf7da5c6a7730da80fe5ce7d7805bb1ff091c3b57bb5766ee2766`,
Windows 10 build 19045, native MSYS2 UCRT64, GNU C++ 16.2.0, and Qt
Widgets 6.12.0. The scripts reported MariaDB was not queried.

The owner-reported evidence root is
`C:/Users/justin/repo/TaskCompass/build-ucrt64-daily-correction/run.Am6qNzMN/evidence`,
with `BuildNotes.md`, `acceptance.e1m0HZjV/`, and the build and test
snapshots `environment-2026-12-04T004450.756344_0000-7d9ef268.json` and
`environment-2026-12-04T004536.029618_0000-946bc496.json`.
The Windows automated and 7/7 interactive evidence completes corrective
Stage E on both platforms alongside the accepted Linux results. The
post-correction transition tooling was validated separately offline.

### Approval Requested — exact corrected transition and Linux F-DB-02

The offline Stage 11 review and pinned 30/30 build succeeded at
`248df12ae0f21076dfb1b08cce4434780c426087`. The transition digest is
`06cbccc470d9298a29bbdf96babe54c7cea620464d6ed343202b60449654e2d7`.
The review verified provisioning evidence, the original and corrected
schema inputs and the absence of Stage 12 artifacts. The stamped
binary checksums and embedded 001–003 previews verified offline.
See `build-phase13-db-tools-linux-02-corrected/evidence/fixture-transition-review.txt`
and `environment-2026-12-04T010449.082335_0000-597e1bac.json` in the same
evidence directory. Keep HEAD at the reviewed revision for these commands.
This Markdown update can remain uncommitted.

Approve recording the exact successor transition and executing
**F-DB-02 only** on the existing `run-linux-02` fixture. Use the following
commands only after approval:

```bash
fixture=/home/justin/repo/TaskCompass/build-phase13-db/run-linux-02
build=/home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-corrected
original=67a83cc30066292334d475ece2c0e2f5bac5a1c9
revision=248df12ae0f21076dfb1b08cce4434780c426087
bash scripts/phase13/11-provisioning.sh --approve-transition --successor-candidate \
  --fixture "$fixture" --from-revision "$original" --revision "$revision" \
  --reviewed-diff-sha256 06cbccc470d9298a29bbdf96babe54c7cea620464d6ed343202b60449654e2d7 &&
bash scripts/phase13/12-bootstrap.sh --execute \
  --fixture "$fixture" --revision "$revision" --build-dir "$build"
```

Stage 12 will verify the running isolated instance and empty schema,
apply 001/002, verify schema 2, install reviewed runtime grants, seed
synthetic tasks, and capture the backup, checksum, UUID and fingerprint.
A failure requires preserving the fixture and logs for review. No
transition or live operation was executed in this update. Migration 003
and Stage G require separate approval.

### Approved successor transition recorded — Stage 12 terminal handoff

The owner formally accepted corrective Stage E on both platforms and the
corrected Stage F offline transition review and tools build. The owner
approved the exact successor transition and Linux F-DB-02 on `run-linux-02`.

Recorded `revision-transitions/0001.json` at the approved
`248df12ae0f21076dfb1b08cce4434780c426087`, with diff SHA-256
`06cbccc470d9298a29bbdf96babe54c7cea620464d6ed343202b60449654e2d7`.
The branch had advanced to `78ff2111e2a4d6cc3fd6af6142ffb6aa80418918`.
Its only changed path was this milestone Markdown. The ordinary
`--review-transition` and `--approve-transition` actions recorded that
follow-on in `revision-transitions/0002.json`, with diff SHA-256
`06b12973005db1210b0aa1439e195763fcfb53c52ff595a4d6736e346eba2847`.
A temporary checkout of the original approved target was used for the
first record, then the checkout returned to `jb_20261122_ms1p3`.
The original provisioning marker and both fixtures were preserved.
The complete revision chain, existing tools build stamp, binary hashes
and embedded 001–003 previews verified offline against the current
revision. No rebuild or test rerun was needed.

Run the already approved Stage 12 command in the operator terminal from
the repository root. Stage 12 prompts securely for the existing migration
and runtime passwords once each. The current milestone edit is allowed
by the runner. Keep HEAD at the recorded revision through this command.

```bash
bash scripts/phase13/12-bootstrap.sh --execute \
  --fixture /home/justin/repo/TaskCompass/build-phase13-db/run-linux-02 \
  --revision 78ff2111e2a4d6cc3fd6af6142ffb6aa80418918 \
  --build-dir /home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-corrected
```

Stage 12 has not started. It checks the live guard and empty schema before
DDL. On success it writes `12.done.json`, `baseline.json` and the
`12-evidence/baseline-v2.sql` dump. Report the final status and path
without credentials. Preserve any partial evidence on failure. The
Stage 13 approval request will pin the dataset UUID, schema-2 fingerprint
and backup checksum after those files are verified. No database was
contacted in this update. Migration 003 and later gates remain pending.

### 2026-12-03 — Stage 12 stopped before bootstrap

The owner ran the approved Stage 12 command at
`78ff2111e2a4d6cc3fd6af6142ffb6aa80418918`. It stopped with
`Unexpected fixture socket or PID file`. Inspection of
`build-phase13-db/run-linux-02/3313/server.log` shows normal shutdown
completed at 15:40:11 local time, with the initiator recorded as unknown.
Both the fixture socket and PID file were absent. A read-only
`ss -H -ltn '( sport = :3313 )'` returned no listeners. The runner invokes
the instance guard before creating Stage 12 evidence, prompting for
credentials or invoking a database client. The fixture has no
`12-evidence/`, `12.done.json` or `baseline.json`. This invocation
therefore stopped before any schema or data writes.

**Approval Requested — start the existing isolated fixture.** Start only
the previously provisioned MariaDB 10.5.29 process using the existing
`run-linux-02/3313/server.cnf` and data directory. First validate the
saved provisioning identity, revision chain, configuration, private
directory ownership, absent PID/socket, shutdown evidence and free port.
Use the numbered driver's existing `Instance.start()` procedure. Expect
a fresh fixture-owned PID, private socket and listener at
`127.0.0.1:3313`. Verify these with the driver's guard. Preserve the
existing files and appended startup logs. If the process does not start
or its identity differs, stop for review. This operation needs no
reprovisioning or restore. After verified startup, the already approved
Stage 12 terminal command above can run from the same revision. It will
check authenticated identities and the empty schema before any DDL.
Migration 003 remains pending.

The owner approved starting the existing instance. The saved provisioning
identity and revision chain verified, and the guarded startup confirmed the
private socket and loopback listener at `127.0.0.1:3313`, PID `191211`.
The existing fixture and logs were retained. No database client connected
and no migration ran. The operator may now run the approved Stage 12
terminal command at `78ff2111e2a4d6cc3fd6af6142ffb6aa80418918`.

### 2026-12-03 — Linux F-DB-02 passed

The owner reported Stage 12 PASS at
`78ff2111e2a4d6cc3fd6af6142ffb6aa80418918`. Verified the matching
`run-linux-02/12.done.json` and the two schema-2 verifications in
`12-evidence/checkpoint.log`. Stage 12 completion follows runtime grant
setup, synthetic task creation with completion/reopen, and dump capture.
The saved `baseline.json` records the dataset UUID
`5608146a-b8d2-400a-bcbe-3ecb4d451da1` and schema-2 fingerprint
`7141bdf6b9e364bd9717b795c525e7b18a2985df9b682ba5f6ce6c74cd75e132`.
The 24,970-byte `12-evidence/baseline-v2.sql` matches the recorded SHA-256
`9b71045e1420ba5cad6ce92b73c0a8d44eccd8c6583d377953733d9a99629dac`.
No Stage 13 evidence or upgraded marker is present. This review read
only saved files and performed no live database operations.

### Approval Requested — Linux F-DB-03 migration 003 only

Approve applying corrected migration 003, SHA-256
`b2a5d4921f1a8c670882bc2f97ab36319dd14118884592f7ef17b8a17d2db507`,
to the reviewed `run-linux-02` schema `taskcompass_phase13_test`
on `127.0.0.1:3313`, using the existing migrator account and the
baseline UUID, fingerprint and backup digest above.

```bash
bash scripts/phase13/13-migration.sh --execute \
  --fixture /home/justin/repo/TaskCompass/build-phase13-db/run-linux-02 \
  --revision 78ff2111e2a4d6cc3fd6af6142ffb6aa80418918 \
  --build-dir /home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-corrected \
  --baseline-sha256 9b71045e1420ba5cad6ce92b73c0a8d44eccd8c6583d377953733d9a99629dac
```

Stage 13 checks the fixture identity, build and backup before applying.
Expect the completed attempt at step 10, unchanged schema-2 projections,
default Consumable tasks with NULL due dates and seeded ranks, verified
schema 3, `upgraded.json` and `13.done.json`. DDL can persist after a
failure. Preserve the fixture and checkpoint evidence without replay.
Recovery may use the verified baseline backup in a separately approved
empty isolated target. Stage 14, Stage 15 and Stage G remain pending.

### Linux F-DB-02 accepted — approved Stage 13 terminal handoff

The owner formally accepted Linux F-DB-02 and authorized the corrected 003
apply only on the existing run-linux-02 fixture, pinning the UUID,
schema-2 fingerprint, backup and migration hashes above. The branch
advanced to `58d4db8eddbe56203f0a5684373d34e406144130` with only a milestone
Markdown change. The runner reviewed and recorded the documentation-only
transition in `revision-transitions/0003.json` with diff SHA-256
`8f686e672f340149cf037a9700fca4aa7f9c352241e9ae479150873f8bfa3379`.
The original provisioning evidence and previous transition records were
preserved. Verified the full revision chain, tools build hashes, embedded
SQL bytes, and baseline file SHA-256 against the approved values.
The existing build was reused.

The driver's process guard verified the isolated instance and listener
at 127.0.0.1:3313, PID 191211. The saved schema-2 fingerprint matches the
owner-approved value. Stage 13 verifies the live fingerprint, selected
schema and authenticated migration account after secure credential entry
and before applying DDL. Run from the repository root while HEAD remains
at the recorded revision:

```bash
bash scripts/phase13/13-migration.sh --execute \
  --fixture /home/justin/repo/TaskCompass/build-phase13-db/run-linux-02 \
  --revision 58d4db8eddbe56203f0a5684373d34e406144130 \
  --build-dir /home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-corrected \
  --baseline-sha256 9b71045e1420ba5cad6ce92b73c0a8d44eccd8c6583d377953733d9a99629dac
```

Report the result and evidence path without credentials. Preserve any
partial state on failure. No database client connected in this preflight
and 003 has not run. Stage 14 runtime approval follows F-DB-03 evidence
review and acceptance.

### Linux F-DB-03 passed — corrected migration 003

The owner reported Stage 13 PASS on the approved existing `run-linux-02`
fixture at revision `58d4db8eddbe56203f0a5684373d34e406144130`. The saved
`13.done.json` matches that revision, and `13-evidence/checkpoint.log`
contains two successful schema-3 verifications for dataset
`5608146a-b8d2-400a-bcbe-3ecb4d451da1`. The recorded schema-3 fingerprint
in `upgraded.json` is
`a9157dcc7bab088959710127058f5c1fb74cf8faa2382e7e672f388205ef759a`.

The passing migration and verifier require the completed journal at
step 10, original schema-2 projection preservation, legacy Consumable
and NULL due-date defaults, default priority 5 and canonical backfilled
ranks. The corrected manifest verifies the Task constraints and expected
table set without TaskDayDisposition. These findings follow from the
successful guarded procedure and its saved evidence. This evidence
review made no independent live SQL queries. The schema-2 rollback
backup still matches SHA-256
`9b71045e1420ba5cad6ce92b73c0a8d44eccd8c6583d377953733d9a99629dac`.

### Approval Requested — Linux F-DB-04 runtime probes only

Formally accept Linux F-DB-03 and approve Stage 14 on the same
`run-linux-02` fixture at `127.0.0.1:3313`, for the dataset and schema-3
fingerprint above. Stage 14 verifies identity, adds the reviewed schema-3
runtime grants for Context, TaskContext and WorkEntry, checks forbidden
runtime mutations, and runs the synthetic native QMYSQL probes. Expected
results include round-tripping task dates and ranks, enforcing completion
eligibility, exercising both Done for Today behaviors, verifying undo/redo,
rejecting stale edits, and rolling back injected failures. It writes
`14-evidence/` and `14.done.json` on success. The fixture is expected to
retain the successful synthetic runtime changes.

If HEAD stays at the current approved revision, the operator command is:

```bash
bash scripts/phase13/14-native-probes.sh --execute \
  --fixture /home/justin/repo/TaskCompass/build-phase13-db/run-linux-02 \
  --revision 58d4db8eddbe56203f0a5684373d34e406144130 \
  --build-dir /home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-corrected
```

Use the existing runtime password prompt. A later committed Markdown-only
change requires the supported offline revision transition, with build
reuse if the source and embedded migrations match. If runtime validation
fails, preserve the state and checkpoint log for review. Restart,
backup/restore, and Stage G remain separate decisions. Stage 14 was not run.

### Linux F-DB-03 accepted — approved Stage 14 runtime handoff

The owner accepted Linux F-DB-03 and authorized Stage 14 runtime probes
only for the saved run-linux-02 dataset and schema-3 fingerprint above.
The branch advanced to `9a0ff2e5d0b73247f65a7bbbd52fa36bb36c6199` with
only a milestone Markdown change. The supported transition recorded
`revision-transitions/0004.json` with diff SHA-256
`065b432c3c45ea25dc4e945a23cc77e81cda78ed6ff1d367b221855c97fe33d3`.
Verified the full chain, build stamp, binary hashes, embedded migrations
and saved schema-3 identity. The live process guard verified PID 191211
on 127.0.0.1:3313 without a database connection. Stage 14 verifies the
authenticated runtime login and live fingerprint before changing grants.

Run the approved operation from the repository root with the existing
runtime password. This Markdown update can remain uncommitted.

```bash
bash scripts/phase13/14-native-probes.sh --execute \
  --fixture /home/justin/repo/TaskCompass/build-phase13-db/run-linux-02 \
  --revision 9a0ff2e5d0b73247f65a7bbbd52fa36bb36c6199 \
  --build-dir /home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-corrected
```

Stage 14 is awaiting operator execution. Preserve any partial evidence
on failure. Restart approval follows runtime results and acceptance.

### Linux F-DB-04 runtime probes passed

The owner reported Stage 14 PASS using the approved runtime command at
`9a0ff2e5d0b73247f65a7bbbd52fa36bb36c6199`. Verified the matching
`build-phase13-db/run-linux-02/14.done.json` and probe output in
`14-evidence/checkpoint.log`. The native run rejected the 129-byte rank
with MariaDB error 1406 and passed the QMYSQL bindings, stale-anchor,
injected rollback, work correction, task date, completion and midnight
undo/redo assertions. These include the reviewed Consumable and Repeatable
paths, preservation of unrelated task fields, and audit/outbox checks.

The successful checkpoint followed the reviewed runtime grant application.
`14-evidence/runtime-denials.log` records five expected denials. MariaDB
error 1142 denied Task deletion and updates to SchemaMigration,
CommandRecord and LocalChange. Error 1143 denied updates to the WorkEntry
note. The schema-2 backup still matches its pinned SHA-256. This review
used saved files and made no live connection or new test run.

### Approval Requested — Linux F-DB-04 restart only

Formally accept the runtime results and approve the restart comparison on
`run-linux-02`, 127.0.0.1:3313, for dataset
`5608146a-b8d2-400a-bcbe-3ecb4d451da1` and schema-3 fingerprint
`a9157dcc7bab088959710127058f5c1fb74cf8faa2382e7e672f388205ef759a`.
Close other fixture clients before the run. The approved operation would
capture the ordered data-only dump, shut down and start only the
verified existing isolated process, reverify identity and compare the
second dump byte for byte. Expect `14-restart.done.json` and
`14-restart-evidence/before.sql` and `after.sql`.

If HEAD stays at the current approved revision:

```bash
bash scripts/phase13/14-native-probes.sh --execute --restart \
  --fixture /home/justin/repo/TaskCompass/build-phase13-db/run-linux-02 \
  --revision 9a0ff2e5d0b73247f65a7bbbd52fa36bb36c6199 \
  --build-dir /home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-corrected
```

A committed Markdown-only update requires the usual offline transition,
with build reuse if verified. Use the existing runtime password prompt.
If restart or comparison fails, preserve both captures if present and
the process logs, then inspect before retrying. This restart has not run.
Stage 15 backup/restore and Stage G remain separate decisions.

### Linux F-DB-04 runtime accepted — approved restart handoff

The owner formally accepted the runtime probe results and approved the
restart comparison only for the existing run-linux-02 fixture and recorded
schema-3 identity. The branch advanced to
`3f2f8ba1dd0889b8e788ac655e8491f4b2020552` with only a milestone Markdown
change. The supported review and approval recorded
`revision-transitions/0005.json` with diff SHA-256
`8a107190596dd175add0a82a1e6060a3f06d03b01c28e8cef3cf644f55618500`.
Verified the chain, existing tools build, embedded SQL and saved schema-3
identity. The process guard verified the isolated listener and read-only
socket inspection found no established TCP clients for port 3313.
Keep other fixture clients closed through both captures.

Run the approved restart comparison in the operator terminal using
the existing runtime password:

```bash
bash scripts/phase13/14-native-probes.sh --execute --restart \
  --fixture /home/justin/repo/TaskCompass/build-phase13-db/run-linux-02 \
  --revision 3f2f8ba1dd0889b8e788ac655e8491f4b2020552 \
  --build-dir /home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-corrected
```

The script checks the live database identity before and after restart and
requires matching raw dump hashes. Report the final status without
credentials. No restart or live SQL ran in this update. Review the
completion marker and captures before requesting F-DB-05 backup approval.

### Linux F-DB-04 restart and persistence passed

The owner reported Stage 14 restart PASS at
`3f2f8ba1dd0889b8e788ac655e8491f4b2020552`. The saved
`build-phase13-db/run-linux-02/14-restart.done.json` matches that revision.
The guarded procedure verifies the same authenticated schema-3 identity
before and after restart. The approved dataset is
`5608146a-b8d2-400a-bcbe-3ecb4d451da1` and the fingerprint is
`a9157dcc7bab088959710127058f5c1fb74cf8faa2382e7e672f388205ef759a`.

The two ordered data-only dumps under `14-restart-evidence/` are 127,330
bytes each. A local `cmp before.sql after.sql` passed. Both SHA-256 values
are `8b683a8c8b29be322855688a8b7b03974993bce66f70b36405c7125b8b0b8f25`.
This evidence review made no database connection.

### Approval Requested — Linux F-DB-05 backup only

Accept the restart result and approve a schema-3 backup from the existing
`run-linux-02` fixture at `127.0.0.1:3313`. Close other fixture clients
before capture. The backup invocation verifies the authorized identity,
uses the existing runtime login, and writes a new logical dump and hash
under `15-evidence/`. Expect `schema3.sql`, `backup.json` and
`15.done.json`. If the command fails, preserve partial files and logs
for inspection before retrying.

At the currently approved revision, the terminal command is:

```bash
bash scripts/phase13/15-restore.sh --execute \
  --fixture /home/justin/repo/TaskCompass/build-phase13-db/run-linux-02 \
  --revision 3f2f8ba1dd0889b8e788ac655e8491f4b2020552 \
  --build-dir /home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-corrected
```

A committed Markdown-only update requires the supported offline
revision transition, with build reuse if verified. This request covers
backup only. Restore on port 3314 and Stage G require separate approval.

### Linux F-DB-04 fully accepted — approved backup handoff

The owner formally accepted the restart and persistence result, completing
Linux F-DB-04, and approved F-DB-05a backup only. HEAD advanced through
a milestone-only change to `9becf0d7bb629dbd0c3417f908a31704c6aa8573`.
The documentation transition is in `revision-transitions/0006.json`
with diff SHA-256
`bf60f95e812e7069b079f73472fae415f04e63d1ffb4a3816f22f468ffabec67`.
Verified the revision chain, existing tools build and embedded migrations,
the restart marker, and saved approved dataset and schema fingerprint.
Verified the running isolated listener and observed no established TCP
clients on port 3313. Keep other fixture clients closed during capture.
The authenticated account and live schema fingerprint will be verified
by the backup script before capture.

Run from the repository root in the operator terminal:

```bash
bash scripts/phase13/15-restore.sh --execute \
  --fixture /home/justin/repo/TaskCompass/build-phase13-db/run-linux-02 \
  --revision 9becf0d7bb629dbd0c3417f908a31704c6aa8573 \
  --build-dir /home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-corrected
```

The command prompts once for the existing runtime password and creates the
schema-3 dump, checksum record, and backup completion marker. Report
the final status without credentials. This preflight made no database
connection or backup. Restore approval will pin the backup SHA-256
after the dump and marker are verified.

### Linux F-DB-05a schema-3 backup passed

The owner reported Stage 15 backup PASS at
`9becf0d7bb629dbd0c3417f908a31704c6aa8573`. Verified the matching
`build-phase13-db/run-linux-02/15.done.json` and inspected
`15-evidence/backup.json`. The recorded dataset is
`5608146a-b8d2-400a-bcbe-3ecb4d451da1` and the schema-3 fingerprint is
`a9157dcc7bab088959710127058f5c1fb74cf8faa2382e7e672f388205ef759a`.
The `15-evidence/schema3.sql` dump is 150,538 bytes and its recomputed
SHA-256 matches the record:
`19e8135616677346993df9a44399f22aafda37a04233bd51f2a3a26ecae286f2`.
The evidence review made no database connection. No restore directory or
restore evidence exists in the fixture.

### Approval Requested — Linux F-DB-05b restore only

Accept the schema-3 backup result and approve restoring only the exact
dump and SHA-256 above to the new isolated fixture at
`127.0.0.1:3314`, under `build-phase13-db/run-linux-02/3314`, with
schema `taskcompass_phase13_test`. Stage 15 verifies that the restore
directory is fresh and the port is free. It creates the isolated
instance, provisions the reviewed restorer and read-only verifier
accounts, imports the pinned dump, verifies schema 3 and dataset
identity, and compares ordered data exports from ports 3313 and 3314.
Expect `15-restore.done.json` and matching `primary-rows.sql` and
`restored-rows.sql` in `15-restore-evidence/`. Preserve the partial
fixture and logs on failure, pending review.

At the currently approved revision, use the following only after
approval, with other fixture clients closed:

```bash
bash scripts/phase13/15-restore.sh --execute --restore \
  --fixture /home/justin/repo/TaskCompass/build-phase13-db/run-linux-02 \
  --revision 9becf0d7bb629dbd0c3417f908a31704c6aa8573 \
  --build-dir /home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-corrected \
  --backup-sha256 19e8135616677346993df9a44399f22aafda37a04233bd51f2a3a26ecae286f2
```

A committed Markdown-only update requires the supported offline revision
transition. The existing build can be reused after verification. This
request covers only the Linux restore. Windows database validation and
Stage G remain separate decisions.

### Linux F-DB-05a accepted — approved restore handoff

The owner accepted the schema-3 backup and approved restore/verification
only on the new isolated port-3314 instance. HEAD advanced through a
milestone-only commit to `f5612decd90c0f2d228b3cff81d4c7adbf0543ee`.
The supported transition recorded `revision-transitions/0007.json` with
diff SHA-256 `3dd81f7f9ee866252504e580f27215d7bd3f901f756a226f2976cd1d55a25bbb`.
Verified the revision chain, existing tools build and embedded migrations,
and the backup SHA-256 against the approved dataset and fingerprint.
Process preflight verified the source fixture listener and found no
established source TCP sessions. Port 3314 was free and the restore
directory was absent. Keep other source fixture clients closed.

Run the approved restore from the repository root. Use the existing source
runtime password and user-selected restore account credentials at the
secure prompts.

```bash
bash scripts/phase13/15-restore.sh --execute --restore \
  --fixture /home/justin/repo/TaskCompass/build-phase13-db/run-linux-02 \
  --revision f5612decd90c0f2d228b3cff81d4c7adbf0543ee \
  --build-dir /home/justin/repo/TaskCompass/build-phase13-db-tools-linux-02-corrected \
  --backup-sha256 19e8135616677346993df9a44399f22aafda37a04233bd51f2a3a26ecae286f2
```

Preflight did not contact MariaDB or create a restore instance. The
operator should return the final status and preserve all files on
failure. Reconcile the completion marker and both exports after the run.

### Stage F reconciliation and native Windows database plan

| Linux gate | Evidence status |
| --- | --- |
| F-DB-01 and F-DB-02 | Accepted isolated provisioning, schema-2 verification, and synthetic baseline. |
| F-DB-03 | Accepted corrected 003 apply, catalog and journal verification, default/backfill checks and schema-2 preservation. |
| F-DB-04 | Accepted native QMYSQL runtime/rollback and byte-for-byte restart comparison. |
| F-DB-05 | Backup accepted. Restore execution and evidence reconciliation pending. |

The Linux probe exercised interleaved stale commands and checked
committed/absent receipt lookup. Simultaneous lock contention, loss of
an actual COMMIT response, and the full raw generated-column and composite
FK rejection matrix have no direct result in this fixture. The populated
migration passed. Empty and interrupted 003 rehearsals and restoration
of a schema-2 rollback backup remain separate unexecuted cases. Keep these
limitations visible when reconciling Linux Stage F. These cases do not
follow automatically from restore approval.

For native Windows, prepare and review an adapter for the existing
numbered F-DB gates. Use native MSYS2 UCRT64 tools and an explicitly
reviewed MariaDB installation. Map the Linux socket/process guards to
Windows-native listener ownership, exact executable/configuration/PID
checks, separate data directories and per-user ACLs. Use fresh loopback
ports 3313 and 3314 only after native availability checks. Validate the
Windows guard, paths and secret handling with targeted offline mocks
before seeking live approval. The current Linux driver and the Linux
paths in the compiled probe are not the Windows execution procedure.

After separate approvals, provision a fresh native primary fixture,
bootstrap 001/002 and generate its own synthetic baseline. Pin the
corrected 003 and native baseline hash, perform the migration and
verify catalog/journal/defaults, and exercise the same native QMYSQL
runtime and fault checks. Repeat ordered byte comparisons before/after
restart and primary/restore within Windows using the same native
dump tool and mode, preserving raw bytes and hash evidence. Compare
Linux and Windows outcomes semantically for schema shape and values.
Do not import the Linux fixture to substitute for a Windows migration.
No Windows execution or Stage G is authorized by the Linux restore.

### Linux F-DB-05b restore and comparison passed

The owner reported Stage 15 restore PASS at
`f5612decd90c0f2d228b3cff81d4c7adbf0543ee`. Verified the matching
`build-phase13-db/run-linux-02/15-restore.done.json` and the successful
schema-3 verification in `15-restore-evidence/checkpoint.log` for dataset
`5608146a-b8d2-400a-bcbe-3ecb4d451da1`. Completion requires the restored
fingerprint to match
`a9157dcc7bab088959710127058f5c1fb74cf8faa2382e7e672f388205ef759a`.

The ordered logical exports `15-restore-evidence/primary-rows.sql` and
`restored-rows.sql` both contain 127,330 bytes. Local `cmp` passed. Both
SHA-256 values match each other and the accepted restart captures:
`8b683a8c8b29be322855688a8b7b03974993bce66f70b36405c7125b8b0b8f25`.
The full row comparison covers task types, nullable dates, priorities,
ranks, context links, work history, and command/outbox data. The original
schema-2 and schema-3 backup checksums still match the approved values.
This reconciliation read saved evidence without a database connection
or test rerun.

### Approval Requested — Linux Stage F reconciliation and Windows preparation

Review and accept F-DB-05b and the Linux Stage F evidence. F-DB-01 through
F-DB-05 have passing Linux results, with F-DB-05b awaiting formal
acceptance. The reconciliation above lists still-unexercised cases,
including real loss of a COMMIT acknowledgment, simultaneous lock
contention, the full raw constraint rejection matrix, empty/interrupted
003 rehearsals, and schema-2 rollback restoration. A successful Linux
restore does not establish those outcomes or native Windows database
compatibility. Preserve both instances and all evidence.

Separately approve preparation of the native Windows adapter and offline
guard tests described in the Windows plan above. Native Windows live
execution, any additional Linux cases, and Stage G remain separate
approval gates.

### Linux Stage F accepted — native Windows package review

The owner formally accepted Linux F-DB-05b and all seven successful
primary database validation checkpoints. Both Linux instances, backups
and historical evidence remain preserved. The reconciliation above
continues to list cases outside that primary sequence. The owner
authorized Windows package preparation and requested one approval for
the complete ordered Windows sequence.

#### Package and isolation

The Windows adapter reuses the accepted Linux checkpoint operations for
schema setup, migration, QMYSQL runtime, restart, backup, and restore. The
Linux module now guards its Linux-only imports. The shared native probe
selects its platform's fixture path and server version at build time.
The new Windows driver and PowerShell guard handle process owner SID,
canonical executable and exact option-file command line, PID, single
loopback listener, directory ACL and authenticated SQL identity checks.
No service is installed, restarted or queried for a target.

Stage 18 pins the clean checkout revision, all three build tools, the
installed MariaDB executable paths and checksums, and schema-input hashes.
It previews embedded migration SQL and exercises the QMYSQL load-only
diagnostic. Stages 19–26 require that same revision and build. The driver
uses a fresh owner-only `build-ucrt64-stage-f-db/` tree with
`fixture/3313/` and `fixture/3314/` children. The Windows installer
receives an explicit freshly created data directory, fixture-only config
and no service argument. Private startup uses explicit options and no
TCP during bootstrap. The administrator password verifier is set via
offline bootstrap stdin before the instance listens. Installed MariaDB
13.0.2 and QMYSQL behavior for this path remain subject to native
verification. See [MariaDB Windows initializer options](https://mariadb.com/docs/server/server-management/install-and-upgrade-mariadb/installing-mariadb/installing-system-tables-mariadb-install-db/mariadb-install-db-exe).

MSYS2 passes an explicit native script path to UCRT64 Python, which passes
Windows arguments as arrays and uses absolute MariaDB executable paths.
Keep the default native UCRT64 command environment. Use a terminal with
a native Windows console for secure password input. The default server
installation is `%ProgramFiles%\MariaDB 13.0\bin`. If installed elsewhere,
set `TASKCOMPASS_WINDOWS_MARIADB_BIN` to its absolute native bin directory
before Stage 18. Later scripts use the already pinned installation.
Use the existing simple credential policy, including optional reuse.
Passwords are held per invocation and never stored in the state records.
The backup capture and restore comparison require other fixture clients
to remain closed. A stage reservation and exclusive evidence directories
prevent simultaneous execution, replacement of evidence and replay of
an interrupted or completed stage.

#### Operator commands after package approval

From a clean checkout of the single reviewed revision in native MSYS2
UCRT64, run individually in this order. Proceed only after PASS.
A failure ends the sequence and should be reported with its stage,
status and evidence path. No further approvals are needed between
passing steps within this package.

```bash
bash scripts/phase13/18-windows-db-build.sh
bash scripts/phase13/19-windows-db-provision.sh
bash scripts/phase13/20-windows-db-bootstrap.sh
bash scripts/phase13/21-windows-db-migrate.sh
bash scripts/phase13/22-windows-db-runtime.sh
bash scripts/phase13/23-windows-db-restart.sh
bash scripts/phase13/24-windows-db-backup.sh
bash scripts/phase13/25-windows-db-restore.sh
bash scripts/phase13/26-windows-db-summary.sh
```

| Stage | Expected result |
| --- | --- |
| 18 | One build. Offline native QMYSQL check and pinned tools/source stamp. |
| 19 | Fresh private port-3313 fixture with verified initial account grants and empty test schema. |
| 20 | Applied and verified schema 2 with synthetic tasks, baseline UUID, fingerprint and checksummed dump. |
| 21 | Corrected 003 verified on that baseline, preserved schema-2 rows, and recorded schema-3 identity. |
| 22 | Reviewed schema-3 grants, denied prohibited mutations, and passing native runtime and rollback probes. |
| 23 | Restart of the guarded primary only with identical ordered before/after captures. |
| 24 | Checksummed schema-3 logical backup with matching identity. |
| 25 | Fresh private port-3314 restore, matching identity and identical ordered primary/restored captures. |
| 26 | Offline summary of all completion markers, identity, and recomputed backup and row-export hashes. |

The runner carries forward markers, revision, source and restore paths,
dataset UUID, fingerprints and backup hashes automatically. For your
combined result, send the PASS summaries and
`build-ucrt64-stage-f-db/26-evidence/summary.json`. Keep each evidence
directory and both database instances. On failure report the last
console lines and checkpoint log without providing credentials. Leave
partial files in place and retain any active-stage reservation.

#### Targeted review and limits

Changed the nine numbered launchers, Windows launch/validation and
PowerShell guard files, Linux driver imports, native probe platform
preflight, and `tests/Phase13WindowsValidationMocks.py`. The corrected
003 checksum is unchanged. Ran the following offline:

- `python3 tests/Phase13WindowsValidationMocks.py` passed 6/6 guard cases,
  including executable paths with spaces, non-ASCII path text, owner
  and listener mismatches, revision prereqs, native suffix routing,
  and migration preview CRLF handling.
- `python3 tests/Phase13LinuxValidationMocks.py` passed 15/15.
- Bash syntax checks and Linux platform refusals passed for all nine
  Windows launchers. Python compilation and `git diff --check` passed.
- `cmake --build /tmp/taskcompass-daily-correction --target TaskCompassSchema3Probe --parallel 2`
  compiled the shared probe on Linux.

The Windows PowerShell guard, installer and bootstrap authentication,
native process lifetime, ACL inheritance, SQL and QMYSQL are not yet
validated in native execution. A native failure is a stop point for
review. No full suites, database operations or Stage G ran.

### Approval Requested — complete Windows Stage F sequence

Review and approve stages 18–26 as one ordered package at the reviewed
committed source revision. This covers the new repository-local
Windows fixtures on ports 3313 and 3314 only, their dedicated accounts
and grants, synthetic schema 2 and corrected 003, runtime and restart
checks, backup and restore, and offline evidence summary. A failed
stage requires inspection of retained logs and state before any recovery.
Existing development databases and services are outside the execution
scope. Stage G remains separate.

### Native Windows Stage F package execution approved

The owner approved stages 18–26 as one ordered sequence on the new
isolated Windows fixtures on ports 3313 and 3314. The approval includes
provisioning, migrations, runtime probes, restart, backup, restore and
the evidence summary. It requires no additional approvals between
successful stages. The owner will run each script in native MSYS2 UCRT64,
stop and report any failure, or submit the combined evidence after
Stage 26. Keep the guards, development credential policy and failure
preservation rules above.

The verified committed package revision on `jb_20261122_ms1p3` is
`2e732ec905249e32c73bf5583e70276516cc4309`. All nine numbered launchers
and their supporting Windows scripts are present at that revision.
Use that clean revision for the entire Windows run. This approval
entry is a local Markdown update. No tests or live database operations
were run for this handoff. Stage G remains pending.

### Native Windows Stage 18 passed — Stage 19 stopped at data-directory ACL check

The owner reported Stage 18 PASS on clean revision
`22dd518062e674e48c3a90de80b8d214d2ad757d` at source SHA-256
`c26094549ed4130471c12bc4b87d94ce3698dec304f50da1f61aba2fc92b1590`.
The reported environment is Windows 10 build 19045, native UCRT64 and
Qt Widgets 6.12.0. The snapshot is
`build-ucrt64-stage-f-db/18-evidence/environment-2026-12-04T035631.477514_0000-d9258c8e.json`.
Stage 18 reported no database query.

Stage 19 stopped when the Windows ACL helper returned exit 1 for
`build-ucrt64-stage-f-db/fixture/3313/data`. This does not indicate a
password authentication failure. Provisioning checks that ACL both
before and after the initializer. The console summary alone does not
show which check failed or the PowerShell diagnostic. Preserve the
fixture and report the saved log tail:

```bash
tail -n 50 build-ucrt64-stage-f-db/fixture/11-evidence/checkpoint.log
```

No recovery or retry is approved from this report. Do not rerun Stage 18
or 19 or proceed to Stage 20 until the failure state is reviewed.

### Windows Stage 19 post-initializer ACL failure diagnosed

The owner supplied `fixture/11-evidence/checkpoint.log`. It reports
successful creation of the MariaDB system tables, then
`Unexpected fixture ACL` from the PowerShell guard on
`fixture/3313/data`. The initial inherited ACL check therefore passed.
The second check rejected the directory after the Windows initializer
ran, before the script set the fixture administrator credential or
called the server startup routine. The failure was not password entry.
The log does not identify the extra or unexpected access rule.

The Windows provisioning adapter now reapplies owner-only ACLs to the
newly initialized data tree before the private ACL check and server
startup. The guard limits this operation to data directories at the
numbered fixture path and checks the parent, ownership and absence of
reparse points throughout the tree before changing ACLs. It verifies
the resulting ACLs and retains the existing runtime checks. No code
runs this operation as recovery on an existing failed fixture.

`python3 tests/Phase13WindowsValidationMocks.py` passed 7/7, including
the initializer/ACL/bootstrap/start ordering regression. Python
compilation and `git diff --check` passed. This was an offline fix.
The PowerShell ACL correction still requires a native Windows run.
No server or account was changed by this review.

**Approval Requested — Windows Stage 19 recovery planning.** Preserve the
current failed directory and Stage 18/19 evidence. Review the fix before
authorizing a fresh corrected Windows run and an evidence-preserving
disposition of the reserved build root. The current build stamp pins
the failed run's source revision. A corrected handoff must use a
reviewed revision and satisfy the build guard. Do not advance the
failed fixture to Stage 20.

### Corrected Windows Stage F recovery and execution approved

The owner accepted the Stage 19 diagnosis and ACL correction and
authorized evidence-preserving relocation of the inactive failed run,
followed by a fresh corrected Windows sequence through Stage 26.
No separate approval is required between successful stages.

Stage 18 now has a one-time `--recover-stage19` path for the failed
build at `22dd518062e674e48c3a90de80b8d214d2ad757d`. The corrected
checkout must be a committed descendant. Compared with the failed
build, it may change the reviewed Windows recovery scripts, their
offline mocks, and Markdown. The recovery checks the old build stamp,
executable hashes, corrected migration previews, schema assets and
installed MariaDB executable hashes before any relocation. It checks
the old run's owner and config, the exact saved ACL failure, absence
of subsequent evidence, absence of its MariaDB or initializer process,
and availability of ports 3313 and 3314. Any mismatch stops before
relocation.

On success the driver renames the entire failed directory to
`build-ucrt64-stage-f-db-failed-stage19-22dd518`. All original files,
including the inactive data directory, Stage 18 stamp and environment,
and Stage 19 checkpoint log, stay there. It creates a fresh protected
run root, copies the three verified executables, verifies their bytes
again, and records the prior build provenance in
`build-ucrt64-stage-f-db/18-evidence/stage19-recovery.json`. No fixture
directory is created until the fresh Stage 19. No rebuild is needed for
these ACL and recovery changes. Changes to compiled inputs stop the
recovery and require review of the new build request.

The corrective source was prepared on
`75d3b1fa57e12e54394dc3c2e6ac3a5620b29e2b`. The final recovery edits
are still uncommitted. Commit and push the reviewed changes before
switching to a clean checkout of that commit on Windows. Keep the
same resulting committed revision for the entire corrected run.

Run these commands individually in native MSYS2 UCRT64, proceeding
only after PASS:

```bash
bash scripts/phase13/18-windows-db-build.sh --recover-stage19
bash scripts/phase13/19-windows-db-provision.sh
bash scripts/phase13/20-windows-db-bootstrap.sh
bash scripts/phase13/21-windows-db-migrate.sh
bash scripts/phase13/22-windows-db-runtime.sh
bash scripts/phase13/23-windows-db-restart.sh
bash scripts/phase13/24-windows-db-backup.sh
bash scripts/phase13/25-windows-db-restore.sh
bash scripts/phase13/26-windows-db-summary.sh
```

On any failure, preserve both directory trees and logs and report the
stage and evidence path. On success submit the combined evidence after
Stage 26. The original and corrected build stamps can be compared using
the saved recovery record.

`python3 tests/Phase13WindowsValidationMocks.py` passed 9/9. It covers
the post-initializer ACL sequence, rejection of changed compiled input,
refusal to relocate an active fixture, and preservation of the old
stamp and binaries while preparing the fresh run. Python compilation,
launcher syntax and `git diff --check` passed. Native Windows ACL
application and relocation remain unexecuted in this preparation.
No live operations, builds or full regression suites ran. Stage G
remains pending.

### Native Windows Stage 23 interrupted after the first capture

The owner reported that Stage 23 returned to the shell after the runtime
and administrator password prompts without a PASS or FAIL line. The
owner's read-only inspection found a 128,508-byte
`fixture/14-restart-evidence/before.sql`. Both `after.sql` and
`fixture/14-restart.done.json` were absent. The checkpoint log contains
client TLS notices but no explicit shutdown or restart result. The shown
`server.log` entries are the earlier initializer output. The Windows
runner redirects the live server's console output to `3313/launcher.log`.
The supplied evidence does not establish whether shutdown completed or
the server restarted, or whether password authentication failed.

Preserve the capture, logs and fixture. Keep Stage 24 blocked. Request
only read-only diagnostics before proposing a recovery:

```bash
root=build-ucrt64-stage-f-db/fixture
tail -n 50 "$root/3313/launcher.log"
ls -ld build-ucrt64-stage-f-db/active-stage "$root/3313/server.pid"
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass \
  -File "$(cygpath -w scripts/phase13/windows-db-guard.ps1)" -Action listener -Port 3313
```

No restart retry, password change, or other database operation was
performed in response to the report.

### Windows Stage 23 stopped after clean shutdown — recovery proposal

The owner supplied the live `3313/launcher.log`. It records a normal
shutdown initiated by the authenticated local fixture administrator at
21:39:55 and `Shutdown complete` at 21:39:56 on 2026-12-03. The PID
file is gone, the listener query returned `[]`, and the
`active-stage` reservation survives. There is no second startup in the
reported log. The 128,508-byte initial capture survives. The evidence
supports completed shutdown and an interrupted runner before restart.
It does not identify the cause of the runner exit.

Prepared a fixture-specific Stage 23 `--recover-restart` action.
It verifies the original Stage 18 build stamp and executable hashes,
unchanged compiled and schema inputs, Stage 19–22 markers at the
interrupted revision `d5c9d8039746419b9b29fe9eea55252bae6d384b`, the
fixture configuration, saved shutdown log, original capture and stale
reservation. It refuses if the fixture listener, a fixture process,
or an earlier restart worker is active. It preserves the original
reservation in `14-restart-recovery-evidence/` alongside the compatible
revision transition and the original capture hash. It starts only the
existing isolated primary on port 3313, checks the authenticated
schema-3 identity, and captures the missing `after.sql`. Both hash and
raw byte comparison against the original `before.sql` are required
before the completion marker is written. Only after recovery passes can
Stages 24–26 use the checked compatible revision with the same build.
Server launch now detaches from the terminal console and the launcher
reports abnormal child exits. Those changes are precautionary and the
original exit cause remains unverified.

`python3 tests/Phase13WindowsValidationMocks.py` passed 10/10, including
active-worker refusal, preserved first capture and completion without
replaying shutdown. Python compilation, Bash syntax and
`git diff --check` passed. No live operation or rebuild ran in
preparation.

**Approval Requested — finish the interrupted Windows restart.** After
reviewing and committing the correction, approve starting the existing
stopped fixture at 127.0.0.1:3313 and comparing its state with the
preserved first capture. Run from a clean checkout of that corrected
revision on Windows:

```bash
bash scripts/phase13/23-windows-db-restart.sh --recover-restart
```

Enter the existing runtime password once. The recovery has no shutdown,
provisioning, migration, password change or data-write step. Preserve all
evidence if it fails. If it passes, continue the already approved
Stages 24–26. Stage G remains separate.

The owner approved the targeted Stage 23 recovery. The correction is
prepared on `d5c9d8039746419b9b29fe9eea55252bae6d384b` and remains
uncommitted. Use a clean Windows checkout of the committed correction
before invoking `23-windows-db-restart.sh --recover-restart`. The script
verifies the original tools build and the compatible source transition.
No rebuild or new fixture is required. The approval covers recovery of
the existing stopped fixture and the comparison only. No recovery
operation ran during this handoff.

### Native Windows Stage F — owner-reported end-to-end PASS

The owner supplied the complete console history from native Windows 10
build 19045, MSYS2 UCRT64, Qt Widgets 6.12.0 and MariaDB 13.0.2. The
original Stage 18 build at `22dd518062e674e48c3a90de80b8d214d2ad757d`
was reused. The run preserved both interruptions and recovered through
the approved procedures:

| Stage | Owner-reported outcome and evidence |
| --- | --- |
| 18 | Original build PASS. Guarded `--recover-stage19` PASS at `d5c9d8039746419b9b29fe9eea55252bae6d384b`. The old run was relocated to `build-ucrt64-stage-f-db-failed-stage19-22dd518`. The active run records reuse in `18-evidence/stage19-recovery.json`. |
| 19 | Initial post-initializer ACL check failed as recorded above. Fresh provisioning PASS under the corrected ACL procedure. Evidence `fixture/11-evidence/`. |
| 20 | Schema-2 bootstrap and synthetic baseline PASS. Evidence `fixture/12-evidence/`. |
| 21 | Corrected migration 003 and schema-3 verification PASS. Evidence `fixture/13-evidence/`. |
| 22 | Native runtime checks including privilege denial and rollback PASS. Evidence `fixture/14-evidence/`. |
| 23 | First invocation interrupted after clean shutdown. Guarded `--recover-restart` then PASS at `82ec4c1fd079d84b13c64e8b69e14a7159fece1b`. Original first export retained in `fixture/14-restart-evidence/`; recovery evidence in `fixture/14-restart-recovery-evidence/`. PASS requires raw equality with the original capture. The cause of the first runner exit remains unverified. |
| 24 | Schema-3 backup PASS. Evidence `fixture/15-evidence/`. |
| 25 | Isolated port-3314 restore and logical comparison PASS. Evidence `fixture/15-restore-evidence/`. |
| 26 | Offline completion and checksum summary PASS. Evidence `26-evidence/summary.json`. |

Paths above are relative to
`C:/Users/justin/repo/TaskCompass/build-ucrt64-stage-f-db`, except the
preserved failed run, which is a sibling of that directory. This
reconciliation uses owner console evidence. The native Windows summary
file is not available in the Linux checkout. Obtain the exact Windows
dataset UUID, schema fingerprint and dump hashes from the existing
summary without rerunning any checkpoint:

```bash
cat build-ucrt64-stage-f-db/26-evidence/summary.json
```

Linux's seven primary checkpoints are already formally accepted. The
reported Windows passes cover the Windows counterpart of that primary
sequence. The Linux reconciliation's extended scenarios, including
simultaneous lock contention, actual COMMIT response loss and the full
raw constraint rejection matrix, were outside this run. No additional
build, test or live operation was run in this review. Preserve primary,
restore and failed fixtures on both platforms.

**Approval Requested — formal Stage F acceptance.** Reconcile the saved
Windows summary and review the primary results and remaining gaps.
Stage G requires separate authorization.

### Native Windows Stage 26 summary reconciled

The owner supplied the saved `26-evidence/summary.json`. It lists
checkpoints 18–26 at `82ec4c1fd079d84b13c64e8b69e14a7159fece1b`.
The native Windows dataset UUID is
`98a8ba33-87a1-4b89-ad5b-34bc4d4bde88`. Its schema-3 fingerprint is
`a9157dcc7bab088959710127058f5c1fb74cf8faa2382e7e672f388205ef759a`,
which matches the accepted Linux schema-3 fingerprint.

| Windows artifact | SHA-256 |
| --- | --- |
| Restart `before.sql`, `after.sql` and restore `primary-rows.sql`, `restored-rows.sql` | `8f181e11057cc26a8a9e9ccb228a04d41a0f4d664122333c584744f724a2a6c4` |
| `12-evidence/baseline-v2.sql` | `9b8aa5d1870ab228b9455f188f0665c970386a0f89037802d803b7c8662e0a14` |
| `15-evidence/schema3.sql` | `a523f55e3a00d6928c10381581450230f127f7e690f069e81ae44c899dbffc17` |

The owner-reported Stage 26 PASS confirms the script's byte-for-byte
restart and restore comparisons and its verification of the saved backup
hashes. This evidence review compared the supplied summary to the
recorded checkpoint outcomes and Linux fingerprint. It did not rerun
tests, access either database, or independently read the Windows dumps.

**Approval Requested — formal Stage F acceptance.** The primary Windows
and Linux validation records are reconciled. Review the results and the
extended scenario gaps recorded above. Stage G remains a separate decision.

### 2026-12-03 — Formal Stage F acceptance

The owner formally accepted Stage F primary validation on Linux and native
Windows, including the reconciled Stage 26 summary and the successful Stage 19
ACL and Stage 23 restart recoveries. This closes the earlier Stage F approval
requests. Both Windows interruptions remain part of the record. Preserve the
original and corrected fixtures, tools builds and provenance, dumps, logs,
checksums and recovery markers on both platforms. The accepted Linux and Windows
schema-3 fingerprints agree. Stage G uses the accepted native QMYSQL, restart
and restore results from Stage F for durable persistence coverage.

## Stage G final execution runbook

### Scope and preparation

Use the same approved, clean committed revision on both platforms. The owner
will commit and distribute the package after review. Run once from the
repository root on CentOS Stream 9 and in native Windows MSYS2 UCRT64,
respectively. Use the project’s installed Qt, Ninja, CMake and Python
toolchain, including native UCRT64 Python on Windows. Run the GUI from an
interactive desktop. Close the fixture after completing the checklist.

The new scripts use separate fresh `build-phase13-stage-g-linux` and
`build-phase13-stage-g-windows` roots. Stage 27 or 30 records the revision,
environment, build logs and executable hashes. Subsequent scripts verify the
pinned revision and binaries and carry paths forward automatically. The test
script checks the complete CTest inventory before execution and rejects live
database entries, missing tests and unreviewed entries. It then runs the
existing full offline tier once. Focused and acceptance tiers remain available
through the existing development workflow. The GUI launcher uses the existing
memory-only Stage E fixture, with synthetic data and temporary settings. This
package requires no MariaDB credentials or live connections.

The files added are the seven launchers below, `scripts/phase13/stage-g.sh`,
`scripts/phase13/stage-g.py` and the standalone
`tests/Phase13StageGMocks.py`. Application code, schema and migration SQL
are outside the changes. The committed diff from the Windows Stage 26
revision `82ec4c1fd079d84b13c64e8b69e14a7159fece1b` to preparation
baseline `487f9dff7853b2abf50290080ca0639a33e2cd05` contains only this
milestone document. Preparation checks used
`python3 tests/Phase13StageGMocks.py` (PASS on both simulated platform
paths) and `python3 tests/DatabaseSchemaTests.py` (6 passed, 12 tables,
123 columns, 29 SQL FKs and 2 logical references verified). The mocks cover
prerequisite refusal, revision drift, evidence preservation and the successful
build-to-summary sequence. They do not establish native execution results.
Bash syntax checks and `git diff --check` passed.
The [requirements](../Requirements.md), [interactions](../Interactions.md),
[architecture](../Architecture.md), [data model](../DataModel.md) and
[schema diagram](../diagrams/DatabaseSchema.md) define the current review
baseline. The final full inventory includes diagram and migration preview
checks.

### Run in order

Linux, from a native terminal:

```bash
bash scripts/phase13/27-stage-g-linux-build.sh
bash scripts/phase13/28-stage-g-linux-regression.sh
bash scripts/phase13/29-stage-g-linux-gui.sh
bash scripts/phase13/33-stage-g-summary.sh
```

Windows, from a native MSYS2 UCRT64 terminal:

```bash
bash scripts/phase13/30-stage-g-windows-build.sh
bash scripts/phase13/31-stage-g-windows-regression.sh
bash scripts/phase13/32-stage-g-windows-gui.sh
bash scripts/phase13/33-stage-g-summary.sh
```

Run each command individually. Expect build PASS, full offline regression
PASS with **32/32 Linux** or **34/34 Windows**, followed by successful
GUI fixture exit and summary generation. During the GUI stage, perform all
four checkpoints below and record their outcomes before closing the window.
A successful GUI exit and Stage 33 PASS only establish that the session
and artifacts were recorded. If any command fails or any manual checkpoint
fails, stop and report the stage, exact output and evidence path. A missing
PASS after returning to the shell is an interruption. Leave the run
directory intact. The scripts refuse to overwrite stage evidence. Review
the failure before choosing a recovery or deciding which validation to
repeat.

### Integrated GUI checkpoints

Run G-01 through G-04 in order in one session per platform. The fixture
opens as **TaskCompass — Stage E offline fixture**. It starts on January 15,
2026 at 23:59 UTC. Dates below are in 2026. Keep the default grouping and
filters unless the checkpoint says to change them. If needed, use
**View → Clear Filters and Enable Task Reordering**. Use the **Task** menu
on the selected row for context, priority, move and history actions.

1. **G-01 — Context, priority and order.** Verify **Home A** starts in
   **Home**, priority **5**, due **January 15**, and that **No context**
   sorts last. Select Home A and use **Task → Set Context...** to assign
   **Office**, then **Task → Set Priority...** to set **4**. Verify it sits
   between **Office urgent** (1) and **Office later** (7) with its due date
   retained. Type `Home A` in **Filter tasks**. Verify it narrows the task
   list and **Task → Move Task** is disabled. Clear the filter. Drag Home A
   over the upper half of Office urgent. Expect one preview naming Office,
   priority 1 and Office urgent, and a line above the row. Drop and verify
   Home A lands immediately before Office urgent at priority 1. Select
   Home A, open **Task → Move Task** (Ctrl+Alt+M), choose **Home** and
   **Before Home B**, and confirm. Expect Home A before Home B at priority
   5 with January 15 still displayed. Check Office urgent and Office later
   retain their priorities.
2. **G-02 — Dates and daily actions.** **Home A** starts this checkpoint
   active and Consumable. Edit its date to **January 18**, save, then edit
   again and turn off **Set due date**. Verify **Unallocated** and an
   empty date. Edit again and set **January 19**. Verify **Allocated**.
   Click **Done for Today** for Home A. Verify its date clears, the
   checkbox returns to unchecked and the task remains active. Undo once
   to restore January 19 and redo to clear it again. **Home B** is
   Repeatable with **January 14**. Verify its **Completed** checkbox is
   disabled. Click **Done for Today** on Home B and expect **January 16**.
   Press **F12** once and confirm the clock-advance message. Undo and
   redo Home B's action. Verify **January 14** then **January 16**, with
   context, priority and order preserved. **Home C** still shows
   **January 20**.
3. **G-03 — Work correction and completion.** Select **Home A** and open
   **Task → Work History...**. Verify its legacy completion is listed.
   Use **Add Work Session...** and enter the note `Draft`. Reopen Work
   History, select the row containing `Draft`, click
   **Replace with Session...**, replace the note with `Reviewed` and
   confirm. Reopen Work History to verify the replacement is effective
   and the original remains visible as history. Close the dialog and
   complete **Home C**. Verify it disappears under default filters.
   Enable **Show completed tasks**, verify Home C still displays
   **January 20**, and reopen it by clearing its Completed checkbox.
   Verify it returns to active and **Allocated** with January 20.
   Turn **Show completed tasks** off.
4. **G-04 — Mixed undo/redo.** With G-03 complete, use **Edit → Undo**
   three times. Verify in order that Home C is completed again (use
   **Show completed tasks** to inspect), Home C returns to active with
   January 20, then Home A's effective work note returns to `Draft`.
   Redo three times. Verify in order that the work note returns to
   `Reviewed`, Home C completes with its date retained, then Home C
   reopens with January 20. Verify the final ordering from G-01 and dates
   from G-02 persist through these mixed operations. Restore default
   filters and close the window.

For each platform return the four checkpoint outcomes as **PASS**, **FAIL**
or **NOT RUN**, with details for any mismatch. Return
`build-phase13-stage-g-linux/evidence/summary/summary.json` and
`build-phase13-stage-g-windows/evidence/summary/summary.json` with the
consolidated report. Each summary contains the source revision, exact test
inventory and timings, fixture exit and evidence hashes. Keep the timestamped
environment reports and build logs in `evidence/build/`. Keep CTest logs,
inventory and JUnit XML in `evidence/regression/`. If either run fails before
the summary, report the failed checkpoint and its evidence directory.
Stage F's native restart and ordered exports supply the persistence evidence.
A new launch of the memory-only GUI fixture creates fresh synthetic state.

### Remaining database scenarios and proposed disposition

Each item below remains unexecuted or unresolved. Recommend deferring all
seven from the primary Phase 1.3 acceptance package. The accepted production
paths already have native migration, runtime, rollback, stale-revision,
restart and schema-3 restore evidence. The deferred cases narrow those
claims as follows.

| Scenario | Residual risk and minimum future validation |
| --- | --- |
| Actual COMMIT acknowledgment loss | A client may lose the response after the server commits. Existing fault/revision evidence does not establish behavior at that network boundary. Use a disposable fixture and a targeted connection fault at COMMIT, then reconcile the command, outbox and task rows before retrying. |
| Simultaneous lock contention | Sequential stale-revision checks leave lock waits, timeouts and deadlocks under simultaneous writers unverified. Coordinate two native sessions on one isolated conflicting row and verify bounded failure and atomicity. |
| Exhaustive raw constraint rejection matrix | Verified schema metadata and selected runtime failures leave combinations of invalid raw writes uncovered. Use rollback-scoped invalid inserts/updates per constraint on both versions. |
| Empty migration 003 rehearsal | The seeded upgrade passed. An empty schema-2 dataset could expose a distinct migration edge. Run 001–003 on a fresh empty disposable instance before relying on this path. |
| Interrupted migration 003 rehearsals | Recovery from a partial DDL journal remains unverified. Interrupt representative steps, including DDL before progress recording, and verify refusal and the documented recovery on disposable copies. |
| Schema-2 rollback backup restoration | Baseline backups were captured and hashed. Schema-3 restore does not prove schema-2 recovery. Restore the accepted synthetic schema-2 backup to a separate disposable instance, verify schema and ordered data, then check native schema-2 startup. Require this rehearsal before relying on that rollback procedure in a deployment. |
| Original Windows Stage 23 interruption | Root cause remains unconfirmed. The preserved original dump and guarded recovery establish byte equality. Investigate runner exit and process lifetime on a fresh fixture if recurrence or support requirements justify reproducing the failure. |

### Final Phase 1.3 acceptance criteria

- Clean native builds and one complete offline regression run per platform
  pass at the same approved revision, with zero failed, skipped or deferred
  tests and no live tests in either inventory.
- G-01 through G-04 pass on both platforms, with reports supplied by the
  operator. Any defect resolution includes a documented impact review and
  proportionate revalidation.
- Reconcile the Stage G revision against the reviewed Stage F source and
  corrected migration candidate. The Stage F schema-2 and schema-3
  compatibility, migration, durable persistence, backup and restore findings
  remain applicable. If application or schema differences invalidate those
  findings, review the smallest relevant revalidation separately.
- Record schema and design consistency results, all evidence paths,
  outstanding limitations and the owner's explicit disposition of the
  deferred scenarios. Obtain formal final Phase 1.3 acceptance separately
  after reviewing the completed evidence.

**Approval Requested — execute Stage G as one package.** Approve the final
committed package for the exact Linux and Windows commands above and the
memory-only interactive checklist. This covers fresh build/evidence roots and
one full offline suite per platform. It requires no intermediate approvals
between successful checkpoints. Stop on failure and preserve the failed
state for review. All existing databases and historical evidence remain
preserved. No Stage G build, regression suite or GUI acceptance session
was run in preparation. Phase 1.4 remains outside this package.

### 2026-12-03 — Stage G execution approved

The owner approved Stages 27–33 as one package at
`4fc1e51463dc7599bc2df5d38479eb1f444d2fcc` on branch
`jb_20261122_ms1p3`. Use a clean checkout of that exact revision on
both platforms. This approval entry is a documentation change made
after the execution revision and does not change the pin.

The owner will run the applicable numbered scripts individually with
one clean native build, one full offline regression suite and all four
integrated manual GUI checkpoints per platform. No additional approvals
are required between successful checkpoints. Stop and report any failure.
After both sequences pass, submit both summaries and the manual checkpoint
results together for review.

The owner accepted deferral of all seven outstanding database scenarios
listed above, with their documented residual risks and future validation
requirements. Carry each limitation into the final acceptance record.
Complete the applicable interrupted migration 003 and schema-2 rollback
restoration rehearsals on isolated fixtures before relying on those
recovery procedures in a deployment.

Preserve all Stage F databases, backups, fixtures and historical evidence.
No further tests or builds were run during this handoff. Formal Phase 1.3
acceptance remains pending review of the consolidated Stage G results.

### Stage 28 — Linux offline regression stopped

The owner reported 31 PASS and 1 FAIL out of 32 offline tests in
244.82 seconds at `4fc1e51463dc7599bc2df5d38479eb1f444d2fcc`. No tests
were deferred. The failing test was `Phase12ValidationScripts` at line
92. Preserve the original CTest logs, inventory, XML and selection
report in `build-phase13-stage-g-linux/evidence/regression/`. Stage 28
did not write its success marker.

The fake-client test still expected provisioning to reject an
11-character password. Provisioning correctly accepted it under the
owner-approved development credential policy. The correction changes
only that assertion block in `tests/Phase12ValidationScripts.test.sh`.
It checks that single-character and simple lowercase passwords take
the full expected mock provisioning path. Other scope, refusal,
privilege and credential-handling checks remain in place.

The agent ran the targeted test against the corrected test source:

```bash
ctest --test-dir build-phase13-stage-g-linux/build -R '^Phase12ValidationScripts$' --output-on-failure
```

Result: 1/1 PASS in 0.55 seconds. This was a fake-client run. The
numbered evidence directory and failed result were preserved. The full
suite, GUI, and database checks were not rerun.

**Approval Requested — resume Stage G at a corrected committed revision.**
Use the same successor commit on both platforms after the owner commits
the test correction. Preserve the original failed Linux run and use a
fresh Stage G root. One clean build and full offline suite at the new
pin will produce coherent evidence under the existing stage guards.
Continue with the GUI and summary after the full suite passes. The
targeted PASS diagnoses the original failure and does not replace the
required full-suite evidence. No database action is part of recovery.

### Stage 28 — Owner-approved Linux evidence reuse

The owner approved a proportionate recovery. The actual Stage 27 build
and Stage 28 test inventory were recorded at
`e9937049cfbbb1795aca1db2c14ebca1eddee574`, superseding the original
package pin for purposes of identifying the run. The committed correction
`8b10916b1a2dbd658252c9879b456f11106e42c2` changes only the password-policy
assertion in the fake-client test and this milestone. The reviewed diff
contains no application code, compiled inputs, schema, migration SQL or
runtime behavior changes. The follow-up changes only the Stage G Python
driver, shell dispatcher and this milestone.

After the owner commits the transition tooling, use that same clean
commit on both platforms. On Linux, keep the existing Stage G directory
in place and run from the same checkout path:

```bash
bash scripts/phase13/28-stage-g-linux-regression.sh --resume
bash scripts/phase13/29-stage-g-linux-gui.sh
bash scripts/phase13/33-stage-g-summary.sh
```

Run each command individually and stop on failure. Resume verifies the
reviewed commit lineage and file scope, original build hashes, prior
inventory and all 32 original JUnit outcomes, including exactly the
expected failure. It checks the current inventory against the original
before rerunning just `Phase12ValidationScripts`. The correction must pass
before the GUI and summary stages can continue. Look for the combined
32/32 result. This represents 31 retained passes and one targeted pass at
the successor revision. The original failed full run stays intact.
The new record and targeted outputs are written under
`evidence/regression-transition/`. Stage 33 includes both sets of evidence
hashes and labels the regression record `combined`. Windows runs stages
30, 31, 32 and 33 as originally documented, including its complete offline
regression suite at the same successor revision.

Preparation verified the Git diff, ran the existing Stage G runner mocks,
and simulated the transition in a temporary directory using a copy of the
original Linux regression evidence. The simulation verified the combined
count, marker revalidation and rejection of modified evidence. Bash
syntax and `git diff --check` passed. The actual Stage 28 resume, GUI
and summaries remain pending. No builds, full suites, or database
operations ran during this preparation.

### Stage 31 — Windows offline regression failure and same-stage resume

The owner reported 26 PASS and 8 FAIL in 96.44 seconds with all 34 offline
tests selected. The eight failures share a native Python
`FileNotFoundError` reading `preflight.sql`. The shell fixture passed a
POSIX-style `/c/Users/...` path and native Python interpreted it as
`\c\Users\...`. The Stage G launcher exported
`MSYS2_ARG_CONV_EXCL=*` through CTest into fixture shells, disabling their
normal POSIX-to-Windows argument conversion. The launcher already passes
a Windows-native path to the Python driver. It now leaves MSYS2's
default conversion enabled and the driver strips inherited conversion
exclusions from child environments. No Phase 1.2 test assertions, build
inputs, migration files or runtime code changed.

After the owner commits and transfers this correction, keep the Windows
Stage G root and Stage 30 build in place. The revision guard expects the
original build and full regression evidence at
`98b3692fc5f17311f23b51a2f988451b3bde4c67`, the revision also recorded in
the saved Linux Stage G summary. Report a pin mismatch if the Windows
run was built at a different commit. From the clean successor in native
UCRT64, execute each existing numbered script individually:

```bash
bash scripts/phase13/31-stage-g-windows-regression.sh --resume
bash scripts/phase13/32-stage-g-windows-gui.sh
bash scripts/phase13/33-stage-g-summary.sh
```

Stage 31 reuses the verified Stage 30 build. It checks the original full
inventory, the unchanged current inventory, build hashes, revision
lineage, the eight original named failures and their shared path error
before running just those failed suites. The original
`evidence/regression/` is retained, including logs, XML and the original
failure count. The targeted rerun logs progress to
`evidence/regression-transition/ctest.log`. Several of the eight suites
are long-running when they reach all their checks.

If all eight pass, Stage 31 records a combined 34/34 with 26 retained
passes and eight targeted passes, including per-test revision and timing.
Stage 32 and Stage 33 use that evidence. This is a combined regression
result and the original full execution remains failed. Stop and report
any failure with its evidence directory. The saved Linux summary
remains at the earlier revision. Final reconciliation should identify
the Windows validation-only successor and preserve both revision
records. This Windows launcher correction requires no Linux rerun.

Preparation ran `python3 tests/Phase13StageGMocks.py` (2 passed), Bash
syntax checking and `git diff --check`. The new mock checks stripping
inherited conversion exclusions, exact rerun selection, preservation of
the original XML and propagation through Stages 32–33. Native Windows
confirmation remains pending. No application build, live database
operation or full regression ran during this correction.

#### Stage 31 resume — Windows build pin corrected

The first resume attempt at `c2c0d65e5cc1f4765ef1c00fe6ffa0d147eef74e`
stopped at the build guard before running tests. The owner supplied the
Stage 30 completion stamp, Stage 31 selection header and all three
binary SHA-256 values. Both records pin
`8b10916b1a2dbd658252c9879b456f11106e42c2` and all three binary hashes
match the stamp. This supersedes the earlier assumption that Windows
used the Linux summary revision. The Git diff from the observed Windows
pin to the attempted resume contains only the milestone, Stage G
driver and shell dispatcher, and Stage G mock tests. The guard now
expects the observed Windows pin and retains the executable hash,
source-diff, inventory and original result checks.

Reuse the existing Stage 30 build. After committing and transferring
this pin correction, resume from the clean Windows checkout using the
same Stage 31 command above. If it passes, proceed with Stages 32 and
33. The earlier failed regression remains intact. Preparation checks
were the two Stage G mocks and `git diff --check`. Native Windows
resume remains pending.

#### Stage 31 resume — unsealed targeted attempt

The owner reported that the first eligible resume wrote the inventory
and started the eight-test targeted run. Its partial log shows
`Phase12RestoreScripts` PASS in 31.53 seconds, then the start of
`Phase12Schema2BackupScripts`. No CTest process was visible in the
subsequent owner check. No JUnit XML or `complete.json` was written.
The cause of the interruption is unknown. The next invocation stopped
at the existing transition directory before running tests. The partial
text PASS is diagnostic evidence and does not contribute to the
combined result.

From native UCRT64, first inspect for leftover Stage 31 processes.
If the following command prints any matching process, stop and review
its identity before relocating evidence:

```bash
powershell.exe -NoProfile -Command 'Get-CimInstance Win32_Process | Where-Object { $_.Name -match "^(ctest|python|bash)(\.exe)?$" -and $_.CommandLine -match "build-phase13-stage-g-windows|stage-g\.py.*31|Phase12.*Scripts\.test\.sh" } | Select-Object ProcessId, ParentProcessId, Name, CommandLine | Format-List'
```

If the process inspection completed successfully with no matches,
preserve the unsealed attempt at a new path and rerun the existing
Stage 31 command:

```bash
evidence=build-phase13-stage-g-windows/evidence/regression-transition
archive="$evidence-interrupted-$(date +%Y%m%d-%H%M%S)"
[[ -d "$evidence" && ! -e "$evidence/complete.json" && ! -e "$archive" ]] &&
  mv -T -- "$evidence" "$archive" &&
  bash scripts/phase13/31-stage-g-windows-regression.sh --resume
```

This preserves the Stage 30 build, original Stage 31 full failure and
the partial targeted attempt. Only the eight failed suites run again.
Use Stages 32 and 33 after a sealed Stage 31 PASS. Documentation only
changed in this handoff. No tests, builds or database operations ran.

#### Stage 31 resume — owner-reported PASS

The owner preserved the unsealed attempt by relocating its evidence
after checking that no matching process remained. The existing
`31-stage-g-windows-regression.sh --resume` then reported PASS using
the existing Stage 30 build. All eight targeted offline suites passed
in 1556.70 seconds. The sealed Stage 31 result is **34/34 combined**,
made up of 26 passes retained from the original run and eight targeted
passes. The original full run remains recorded as 26 PASS and 8 FAIL.
No results from the interrupted attempt were used for the combined count.

The owner supplied the successful console output and targeted CTest
log. The canonical transition evidence is under
`build-phase13-stage-g-windows/evidence/regression-transition/`.
Preserve the original `evidence/regression/` and the archived
`regression-transition-interrupted-*` directory. The final Stage 33
summary will supply the resumed revision and integrity hashes for
reconciliation. Windows G-01 through G-04 and the Stage 33 summary
remain pending. Continue using the existing Stages 32 and 33 from the
same clean Windows checkout. This update records evidence only.

### 2026-12-04 — Stage G final evidence reconciliation

Both clean native builds completed and all four integrated GUI
checkpoints passed on both platforms. The owner supplied the Windows
Stage 33 JSON and manual GUI outcomes on both platforms. The Linux
Stage 33 summary is locally available. All 11 Linux artifact hashes
listed in that summary were independently verified. The Windows
record was reviewed from the owner-supplied summary. Its artifact
files were not independently read on Linux.

| Platform | Original build and regression pin | Final GUI and summary pin | Offline results |
| --- | --- | --- | --- |
| Linux | `e9937049cfbbb1795aca1db2c14ebca1eddee574` | `98b3692fc5f17311f23b51a2f988451b3bde4c67` | **32/32 combined**. Original full run 31 PASS and 1 FAIL in 244.822 seconds per the runner. Targeted password-policy test PASS in 0.463 seconds. |
| Native Windows MSYS2 UCRT64 | `8b10916b1a2dbd658252c9879b456f11106e42c2` | `1260713492e095657557f175af540a16be3b13fb` | **34/34 combined**. Original full run 26 PASS and 8 FAIL in 96.474 seconds per the runner. Targeted rerun 8/8 PASS in 1556.70 seconds CTest wall time. |

The owner listed Windows Stage 31 as a full regression PASS. The sealed
summary classifies it as **combined**, consistent with the console and
rerun evidence. Both original full runs remain failed. The combined
results cover every reviewed offline test. The Windows summary reports
identical original and targeted inventory hashes. The interrupted
targeted attempt contributes no results.

| Manual checkpoint | Linux Stage 29 | Windows Stage 32 |
| --- | --- | --- |
| G-01 — Context, priority and ordering | PASS | PASS |
| G-02 — Dates and daily actions | PASS | PASS |
| G-03 — Work history and completion | PASS | PASS |
| G-04 — Mixed undo/redo | PASS | PASS |

The evidence roots are `build-phase13-stage-g-linux/evidence/` and
`build-phase13-stage-g-windows/evidence/` on their respective hosts.
Each includes the original build and regression evidence, the targeted
transition, GUI exit record, and `summary/summary.json`. Retain the
archived interrupted Windows attempt. Preserve all Stage F fixtures,
backups and historical evidence.

The application, compiled inputs, schema and migration SQL match the
accepted Stage F baseline. The diff between the Linux and Windows
summary pins contains only Stage G launcher changes, mock tests and this
milestone. Stage F migration, native runtime, restart and restore
evidence therefore remains applicable. The seven deferred scenarios
and their residual risks remain explicit in the Stage G runbook.
Complete the isolated interrupted migration 003 and schema-2 rollback
restoration rehearsals before relying on those recovery procedures in
a deployment.

This reconciliation changed only this milestone. Git diff and saved
evidence integrity checks were run. No builds, application tests,
database operations or GUI sessions were rerun.

**Approval Requested — formal Phase 1.3 acceptance.** Review the combined
offline results, owner-confirmed GUI checkpoints, different
validation-only revision pins and previously approved deferrals.
Phase 1.4 remains outside this acceptance.

### 2026-12-04 — Formal Phase 1.3 acceptance

The owner formally accepted Milestone 1.3 in its entirety, including
Stages A through G on Linux and native Windows MSYS2 UCRT64. Acceptance
covers the reconciled combined offline results of 32/32 on Linux and
34/34 on Windows, all eight manual GUI checkpoint passes, the
validation-only revision differences and the seven previously approved
database deferrals. This closes the formal acceptance request above.
The original failed runs, interrupted attempt and recovery evidence
retain their recorded outcomes.

The [deferred scenarios and residual risks](#remaining-database-scenarios-and-proposed-disposition)
remain part of the acceptance boundary. Complete the applicable isolated
interrupted migration 003 and schema-2 rollback restoration rehearsals
before relying on those recovery procedures in a deployment. Preserve
all fixtures, databases, backups and historical evidence.

The final documentation update records acceptance and reconciles current
status in the roadmap, README, requirements, architecture, data model,
schema reference and development guide. No additional builds, regression
tests, database operations or Phase 1.4 work were performed. The owner
retains the final commit, merge and milestone tag.

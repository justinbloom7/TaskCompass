<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Schema 4 migration and recovery contract

The [cumulative schema diagrams](../diagrams/DatabaseSchema.md) reflect the
migration SQL, including the Stage C schema 4 candidate. This document specifies
migration 004 requirements. The [isolated rehearsal procedure](NativeRehearsal.md)
defines native validation and recovery. The Stage C desktop still requires
schema 2 or 3 pending schema 4 workspace support.

## R12.1 — Physical model and constraints

Introduce Allocation with fields equivalent to id, datasetId, taskId,
contextId, priority, manualOrderKey, scheduledDate, allocationStatus,
resolvedAt, resolvedEffectiveDate, replacesAllocationId, createdAt,
updatedAt, deletedAt and localRevision. Preserve PascalCase tables,
camelCase fields, compatible UUIDs, dataset scope, timestamps, revision
and tombstone conventions. Index task, scheduling, context/order,
replacement and ongoing uniqueness access paths.

Enforce positive priority, valid statuses, NULL scheduledDate for
Unallocated, appropriate resolution metadata by status, valid combinations
in R02.1, valid 24-hour times and dataset-consistent relationships.
WorkEntry's optional allocation and a replacement reference must match
both dataset and task of the referencing row. Historical resolution metadata
must allow an unknown or absent planning date. Enforce uniqueness with
generated keys normalizing NULL context/date, reserving sentinel values,
and excluding resolved/tombstoned rows. Verify generated columns, uniqueness,
foreign keys and CHECK enforcement on both servers. Use SQL row-local
constraints and application transactions for cross-record invariants.
Avoid lifecycle triggers. Stage C/E must support SQL write sequencing for
valid final states even when the unique index rejects intermediate states.

Move authoritative context, priority and manual order from Task/TaskContext
to Allocation, with retirement only after preservation checks. No duplicate
editable authority. Due filter and sort predicates use the appropriate
converted date or resolved instant; raw fixed UTC dates do not describe the
display date. Add R07 identity/planning/presentation persistence. Extend
typed targets and versioned receipts in CommandRecord and LocalChange while
preserving existing records and versions.

## R12.2 — Transformation and evidence

Preserve Task IDs, organization, name/description, type/lifecycle, original
deadline dates, all original timestamps, context/priority/binary order, work
and command/change history and archived/tombstoned data. New timed fields
are NULL. Active dated rows get implicit Allocated; undated rows get
Unallocated. No invented scheduled dates. Legacy Done for Today applicable
to the captured authoritative migration calendar day takes precedence and
initializes Unallocated. Completed tasks get a deterministic historical
representative without invented work, completion events or unknown planning
dates. No synthetic work or completion events in any conversion.

Corrected schema 3 has WorkEntry and TaskContext but no TaskDayDisposition.
The old Done for Today command changes the task due date (clears for
consumable, sets captured today plus one for repeatable). It is audit-only.
See [Phase 1.3 correction](../milestones/Phase1.3.md#2026-12-03--daily-task-requirements-correction).
Stage C must verify the actual stored command/day/compensation encoding and
derive current applicability from valid history (including undo, redo and
subsequent date edits). A due date alone cannot establish current applicability.
Legacy calendar zone comes from per-device QSettings. Establish the authoritative
dataset zone and captured day before transformation. Preserve original local
files and their approved import evidence. Resolve conflicting/absent settings
explicitly as required; never infer the zone from the migration host clock.
See the [decision register](../milestones/Phase1.4.md#decision-register).

## R12.3 — Version and migration boundary

Migrate verified schema 3 to schema 4 with the existing migration architecture.
Keep 001–003 intact, preserving checksums and legacy command records.
Read legacy history; old receipts cannot execute as schema 4 compensation.
Application startup rejects incomplete, ambiguous and unsupported schemas.
The legacy binary must reject schema 4. Test old/new binaries with explicit
version/support expectations and no automatic migration. Update schema manifest,
resource registration, migration docs, diagram generator and Mermaid/SVG from
cumulative SQL together with the schema source.

## R12.4 — Checkpoint and recovery requirements

1. Preflight verified target identity, approved source schema/manifest,
   SQL modes, least privilege, source validity, write exclusion, authoritative
   zone and migration day, and journal state.
2. Capture and verify an attributable, checksummed backup with ordered logical
   comparison and isolated restoration evidence before use.
3. Journal structural expansion step-by-step. MariaDB DDL implicitly commits.
4. Transform with attributable evidence and separately verify uncertain commits.
5. Validate transformed data, constraints and preservation before retirement.
6. Retire superseded structures after verification and validate final shape.
7. Publish manifest fingerprint and completed schema version using journal
   checks and verify application access postconditions.

For each failure stage, capture actual catalog, attempt journal, source and
target fingerprints and evidence before any recovery. Refuse incomplete or
ambiguous state. Never automatically repair/resume blindly or assume DDL
rollback. Preserve failed fixtures, original backups, checksums and diagnostics.
Stage C/K must document and exercise reviewed recovery or isolated restoration
on disposable targets, including DDL before journal acknowledgment,
transformation, validation, finalization and version publication boundaries.

## R12.5 — Platform and isolated acceptance

Run native Linux MariaDB 10.5.29 and native Windows MSYS2 UCRT64 MariaDB
13.0.2 checks, recording actual versions and any differences plus native Qt
behavior. Build/validation procedures collect environment reports without
opening server connections. Cover empty/populated sources, logical preservation,
invalid inputs, constraints, duplicate invocations, crash refusal, successful
backup/restore and least privilege. Stage K includes applicable Phase 1.3
rehearsals in the [decision and recovery record](../milestones/Phase1.4.md#phase-13-recovery-obligations).
No actual database migration until the isolated migration, backup, restoration
and applicable interrupted-migration rehearsals pass and authorization is granted.

## R12.6 — Final execution gates

Stage L sequences final preflight, verified source backup, isolated restoration
verification, explicit migration authorization per target/environment, 004
execution, logical integrity comparison, separately authorized initial preference
import, native GUI startup/restart, evidence reconciliation and final acceptance.
Use no user-data writes during GUI verification unless explicitly authorized
test records are identified. Stage K approval confers no authority to migrate.
Document exact target, privileges, SQL, risk and recovery before requesting
authorization for protected operations.

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# TaskCompass database schema — cumulative migrations 001–004

Authority: [001_PersistentTaskFoundation.sql](../../migrations/mariadb/001_PersistentTaskFoundation.sql)
[002_OrganizationalManagement.sql](../../migrations/mariadb/002_OrganizationalManagement.sql)
[003_ContextsAndDailyWork.sql](../../migrations/mariadb/003_ContextsAndDailyWork.sql)
and [004_AllocationsAndPreferences.sql](../../migrations/mariadb/004_AllocationsAndPreferences.sql).
This is the cumulative source schema. The corrected migration 003 passed primary
isolated MariaDB validation on Linux and native Windows. See the
[Phase 1.3 milestone](../milestones/Phase1.3.md) for acceptance and deferred cases.

[Open the standalone SVG](DatabaseSchema.svg) in Firefox; zoom for individual fields.
This is the proposed schema 4 shape during Stage C. Native validation and
migration authorization are recorded in [Phase 1.4](../milestones/Phase1.4.md).

Solid lines labeled FK represent actual SQL constraints; dashed LOGICAL links are
unenforced references. PK/UK/FK annotate column membership, not individual uniqueness
of composite-key members. NULL/NOT NULL and explicit defaults are included.
Optional FK lines reflect SQL nullability, not permission to violate exclusive
parent/target CHECK constraints. No cascading delete/update actions are declared.
The standalone SVG embeds the structured source constraint and index inventory
as XML metadata alongside the rendered ER diagram.

## Mermaid ER diagram

```mermaid
erDiagram
   direction LR
   Dataset {
      CHAR(36) id PK "NOT NULL"
      VARCHAR(255) name "NOT NULL"
      BIGINT createdAt "NOT NULL"
   }
   Pillar {
      CHAR(36) id PK,UK "NOT NULL"
      CHAR(36) datasetId FK,UK "NOT NULL"
      CHAR(36) parentPillarId FK "NULL"
      VARCHAR(1024) name "NOT NULL"
      MEDIUMTEXT description "NULL"
      BIGINT archivedAt "NULL"
      BIGINT createdAt "NOT NULL"
      BIGINT updatedAt "NOT NULL"
      BIGINT deletedAt "NULL"
      BIGINT localRevision "NOT NULL"
   }
   Project {
      CHAR(36) id PK,UK "NOT NULL"
      CHAR(36) datasetId FK,UK "NOT NULL"
      CHAR(36) pillarId FK "NULL"
      CHAR(36) parentProjectId FK "NULL"
      VARCHAR(1024) title "NOT NULL"
      MEDIUMTEXT description "NULL"
      BIGINT archivedAt "NULL"
      BIGINT createdAt "NOT NULL"
      BIGINT updatedAt "NOT NULL"
      BIGINT deletedAt "NULL"
      BIGINT localRevision "NOT NULL"
   }
   Objective {
      CHAR(36) id PK,UK "NOT NULL"
      CHAR(36) datasetId FK,UK "NOT NULL"
      CHAR(36) pillarId FK "NULL"
      CHAR(36) projectId FK "NULL"
      VARCHAR(1024) title "NOT NULL"
      MEDIUMTEXT description "NULL"
      BIGINT archivedAt "NULL"
      BIGINT createdAt "NOT NULL"
      BIGINT updatedAt "NOT NULL"
      BIGINT deletedAt "NULL"
      BIGINT localRevision "NOT NULL"
   }
   Task {
      CHAR(36) id PK,UK "NOT NULL"
      CHAR(36) datasetId FK,UK "NOT NULL"
      VARCHAR(1024) title "NOT NULL"
      MEDIUMTEXT notes "NULL"
      VARCHAR(16) lifecycleStatus "NOT NULL"
      BIGINT createdAt "NOT NULL"
      BIGINT updatedAt "NOT NULL"
      BIGINT completedAt "NULL"
      BIGINT deletedAt "NULL"
      BIGINT localRevision "NOT NULL"
      CHAR(36) objectiveId FK "NULL; default NULL"
      CHAR(36) directProjectId FK "NULL; default NULL"
      VARCHAR(16) taskType "NOT NULL; default 'consumable'"
      DATE dueDate "NULL; default NULL"
      TIME(3) dueTime "NULL; default NULL"
      VARCHAR(8) dueTimeMode "NULL; default NULL"
      VARCHAR(255) dueTimeZone "NULL; default NULL"
   }
   Context {
      CHAR(36) id PK,UK "NOT NULL"
      CHAR(36) datasetId FK,UK "NOT NULL"
      VARCHAR(1024) name "NOT NULL"
      VARBINARY(128) sortKey "NOT NULL"
      BIGINT createdAt "NOT NULL"
      BIGINT updatedAt "NOT NULL"
      BIGINT archivedAt "NULL"
      BIGINT deletedAt "NULL"
      BIGINT localRevision "NOT NULL"
      BIGINT dailyCapacity "NULL; default NULL"
   }
   Allocation {
      CHAR(36) id PK,UK "NOT NULL"
      CHAR(36) datasetId FK,UK "NOT NULL"
      CHAR(36) taskId FK,UK "NOT NULL"
      CHAR(36) contextId FK,UK "NULL; default NULL"
      BIGINT priority "NOT NULL; default 5"
      VARBINARY(128) manualOrderKey "NOT NULL"
      DATE scheduledDate "NULL; default NULL"
      VARCHAR(16) allocationStatus "NOT NULL"
      BIGINT resolvedAt "NULL; default NULL"
      DATE resolvedEffectiveDate "NULL; default NULL"
      VARCHAR(8) resolvedDateSource "NULL; default NULL"
      CHAR(36) replacesAllocationId FK "NULL; default NULL"
      BIGINT createdAt "NOT NULL"
      BIGINT updatedAt "NOT NULL"
      BIGINT deletedAt "NULL; default NULL"
      BIGINT localRevision "NOT NULL"
      INT ongoingKey UK "NULL; stored generated key"
      INT contextlessOngoingKey UK "NULL; stored generated key"
      BIGINT scheduledDayNumber UK "NULL; stored generated key"
   }
   LegacyTaskContext {
      CHAR(36) id PK "NOT NULL"
      CHAR(36) datasetId FK,UK "NOT NULL"
      CHAR(36) taskId FK "NOT NULL"
      CHAR(36) contextId FK "NOT NULL"
      BIGINT createdAt "NOT NULL"
      BIGINT updatedAt "NOT NULL"
      BIGINT deletedAt "NULL"
      BIGINT localRevision "NOT NULL"
      CHAR(36) liveTaskId UK "NULL; stored generated key"
   }
   DatasetPlanning {
      CHAR(36) datasetId PK,FK "NOT NULL"
      VARCHAR(255) calendarZone "NOT NULL"
      INT firstWeekday "NOT NULL; default 7"
      INT workingDayMask "NOT NULL; default 31"
      BIGINT dailyCapacity "NULL; default NULL"
      BIGINT updatedAt "NOT NULL"
      BIGINT localRevision "NOT NULL"
   }
   ApplicationUser {
      CHAR(36) id PK "NOT NULL"
      VARCHAR(1024) name "NOT NULL"
      BIGINT createdAt "NOT NULL"
      BIGINT updatedAt "NOT NULL"
      BIGINT deletedAt "NULL; default NULL"
      BIGINT localRevision "NOT NULL"
   }
   UserPreference {
      CHAR(36) id PK "NOT NULL"
      CHAR(36) userId FK,UK "NOT NULL"
      CHAR(36) datasetId FK,UK "NULL; default NULL"
      VARCHAR(64) applicationId UK "NULL; default NULL"
      VARCHAR(128) preferenceKey UK "NOT NULL"
      INT valueVersion "NOT NULL"
      MEDIUMTEXT preferenceValue "NOT NULL"
      BIGINT createdAt "NOT NULL"
      BIGINT updatedAt "NOT NULL"
      BIGINT deletedAt "NULL; default NULL"
      BIGINT localRevision "NOT NULL"
      INT activeKey UK "NULL; stored generated key"
      INT activeUserScopeKey UK "NULL; stored generated key"
   }
   WorkEntry {
      CHAR(36) id PK,UK "NOT NULL"
      CHAR(36) datasetId FK,UK "NOT NULL"
      CHAR(36) taskId FK,UK "NOT NULL"
      CHAR(36) commandId FK "NOT NULL"
      DATE workDate UK "NOT NULL"
      VARCHAR(255) timeZone "NOT NULL"
      BIGINT recordedAt "NOT NULL"
      VARCHAR(16) kind "NOT NULL"
      MEDIUMTEXT note "NULL"
      CHAR(36) correctsEntryId FK "NULL"
      BIGINT voidedAt "NULL"
      CHAR(36) voidedByCommandId FK "NULL"
      BIGINT localRevision "NOT NULL"
      CHAR(36) liveQuickTaskId UK "NULL; stored generated key"
      CHAR(36) allocationId FK "NULL; default NULL"
   }
   CommandRecord {
      CHAR(36) id PK,UK "NOT NULL"
      CHAR(36) operationId UK "NOT NULL"
      CHAR(36) datasetId FK,UK "NOT NULL"
      CHAR(36) taskId FK "NULL"
      VARCHAR(16) commandType "NOT NULL"
      INT payloadVersion "NOT NULL"
      BIGINT recordedAt "NOT NULL"
      MEDIUMTEXT beforeSnapshot "NULL"
      MEDIUMTEXT afterSnapshot "NOT NULL"
      BIGINT resultingRevision "NOT NULL"
      CHAR(36) compensatesCommandId "NULL; logical reference only - no FK"
      CHAR(36) reappliesCommandId "NULL; logical reference only - no FK"
      CHAR(36) pillarId FK "NULL; default NULL"
      CHAR(36) projectId FK "NULL; default NULL"
      CHAR(36) objectiveId FK "NULL; default NULL"
      CHAR(36) contextId FK "NULL; default NULL"
      CHAR(36) allocationId FK "NULL; default NULL"
   }
   LocalChange {
      CHAR(36) id PK "NOT NULL"
      CHAR(36) operationId FK,UK "NOT NULL"
      CHAR(36) datasetId FK "NOT NULL"
      CHAR(36) taskId FK "NULL"
      BIGINT localRevision "NOT NULL"
      INT payloadVersion "NOT NULL"
      MEDIUMTEXT immutablePayload "NOT NULL"
      BIGINT createdAt "NOT NULL"
      VARCHAR(16) acknowledgmentState "NOT NULL; default 'pending'"
      CHAR(36) pillarId FK "NULL; default NULL"
      CHAR(36) projectId FK "NULL; default NULL"
      CHAR(36) objectiveId FK "NULL; default NULL"
      CHAR(36) contextId FK "NULL; default NULL"
      CHAR(36) allocationId FK "NULL; default NULL"
   }
   SchemaMigration {
      INT version PK "NOT NULL"
      CHAR(64) checksum "NOT NULL"
      CHAR(64) schemaFingerprint "NOT NULL"
      BIGINT appliedAt "NOT NULL"
   }
   MigrationAttempt {
      INT version PK "NOT NULL"
      CHAR(64) checksum "NOT NULL"
      CHAR(64) baselineFingerprint "NOT NULL"
      BIGINT startedAt "NOT NULL"
      BIGINT completedAt "NULL"
      INT lastCompletedStep "NOT NULL"
      VARCHAR(16) attemptState "NOT NULL"
   }
   Dataset ||--o{ Pillar : "FK pillarDataset"
   Pillar o|--o{ Pillar : "FK pillarParentScope"
   Dataset ||--o{ Project : "FK projectDataset"
   Pillar o|--o{ Project : "FK projectPillarScope"
   Project o|--o{ Project : "FK projectParentScope"
   Dataset ||--o{ Objective : "FK objectiveDataset"
   Pillar o|--o{ Objective : "FK objectivePillarScope"
   Project o|--o{ Objective : "FK objectiveProjectScope"
   Dataset ||--o{ Task : "FK taskDataset"
   Objective o|--o{ Task : "FK taskObjectiveScope"
   Project o|--o{ Task : "FK taskDirectProjectScope"
   Dataset ||--o{ Context : "FK contextDataset"
   Task ||--o{ Allocation : "FK allocationTask"
   Context o|--o{ Allocation : "FK allocationContext"
   Allocation o|--o{ Allocation : "FK allocationReplacement"
   Task ||--o{ LegacyTaskContext : "FK taskContextTask"
   Context ||--o{ LegacyTaskContext : "FK taskContextContext"
   Dataset ||--o| DatasetPlanning : "FK planningDataset"
   ApplicationUser ||--o{ UserPreference : "FK preferenceUser"
   Dataset o|--o{ UserPreference : "FK preferenceDataset"
   Task ||--o{ WorkEntry : "FK workTask"
   CommandRecord ||--o{ WorkEntry : "FK workCommand"
   WorkEntry o|--o{ WorkEntry : "FK workCorrection"
   CommandRecord o|--o{ WorkEntry : "FK workVoidCommand"
   Allocation o|--o{ WorkEntry : "FK workAllocation"
   Task o|--o{ CommandRecord : "FK commandTaskV2"
   Pillar o|--o{ CommandRecord : "FK commandPillarV2"
   Project o|--o{ CommandRecord : "FK commandProjectV2"
   Objective o|--o{ CommandRecord : "FK commandObjectiveV2"
   Context o|--o{ CommandRecord : "FK commandContextV3"
   Allocation o|--o{ CommandRecord : "FK commandAllocationV4"
   CommandRecord ||--o| LocalChange : "FK changeCommand"
   Task o|--o{ LocalChange : "FK changeTaskV2"
   Pillar o|--o{ LocalChange : "FK changePillarV2"
   Project o|--o{ LocalChange : "FK changeProjectV2"
   Objective o|--o{ LocalChange : "FK changeObjectiveV2"
   Context o|--o{ LocalChange : "FK changeContextV3"
   Allocation o|--o{ LocalChange : "FK changeAllocationV4"
   CommandRecord o|..o{ CommandRecord : "LOGICAL compensatesCommandId - no FK"
   CommandRecord o|..o{ CommandRecord : "LOGICAL reappliesCommandId - no FK"
```

## Primary and unique keys

| Table | Primary key | Additional unique keys |
| --- | --- | --- |
| Dataset | `id` | None |
| Pillar | `id` | `pillarDatasetIdentity(datasetId, id)` |
| Project | `id` | `projectDatasetIdentity(datasetId, id)` |
| Objective | `id` | `objectiveDatasetIdentity(datasetId, id)` |
| Task | `id` | `taskDatasetIdentity(datasetId, id)` |
| Context | `id` | `contextIdentity(datasetId, id)` |
| Allocation | `id` | `allocationDatasetIdentity(datasetId, id)`; `allocationTaskIdentity(datasetId, taskId, id)`; `allocationOngoing(datasetId, taskId, contextId, scheduledDayNumber, ongoingKey)`; `allocationContextlessOngoing(datasetId, taskId, scheduledDayNumber, contextlessOngoingKey)` |
| LegacyTaskContext | `id` | `taskContextOneLive(datasetId, liveTaskId)` |
| DatasetPlanning | `datasetId` | None |
| ApplicationUser | `id` | None |
| UserPreference | `id` | `preferenceActiveDataset(userId, datasetId, preferenceKey, activeKey)`; `preferenceActiveApplication(userId, applicationId, preferenceKey, activeKey)`; `preferenceActiveUser(userId, preferenceKey, activeUserScopeKey)` |
| WorkEntry | `id` | `workTaskIdentity(datasetId, taskId, id)`; `workOneQuick(datasetId, workDate, liveQuickTaskId)` |
| CommandRecord | `id` | `operationId(operationId)`; `commandDatasetIdentity(datasetId, id)` |
| LocalChange | `id` | `operationId(operationId)` |
| SchemaMigration | `version` | None |
| MigrationAttempt | `version` | None |

Inline operationId UNIQUE constraints are shown using their column name; no explicit SQL constraint name is invented.

## Enforced SQL foreign keys

| Constraint | Child columns | Referenced columns | Child-to-parent participation |
| --- | --- | --- | --- |
| `pillarDataset` | `Pillar(datasetId)` | `Dataset(id)` | Exactly one |
| `pillarParentScope` | `Pillar(datasetId, parentPillarId)` | `Pillar(datasetId, id)` | Zero or one (nullable FK member) |
| `projectDataset` | `Project(datasetId)` | `Dataset(id)` | Exactly one |
| `projectPillarScope` | `Project(datasetId, pillarId)` | `Pillar(datasetId, id)` | Zero or one (nullable FK member) |
| `projectParentScope` | `Project(datasetId, parentProjectId)` | `Project(datasetId, id)` | Zero or one (nullable FK member) |
| `objectiveDataset` | `Objective(datasetId)` | `Dataset(id)` | Exactly one |
| `objectivePillarScope` | `Objective(datasetId, pillarId)` | `Pillar(datasetId, id)` | Zero or one (nullable FK member) |
| `objectiveProjectScope` | `Objective(datasetId, projectId)` | `Project(datasetId, id)` | Zero or one (nullable FK member) |
| `taskDataset` | `Task(datasetId)` | `Dataset(id)` | Exactly one |
| `taskObjectiveScope` | `Task(datasetId, objectiveId)` | `Objective(datasetId, id)` | Zero or one (nullable FK member) |
| `taskDirectProjectScope` | `Task(datasetId, directProjectId)` | `Project(datasetId, id)` | Zero or one (nullable FK member) |
| `contextDataset` | `Context(datasetId)` | `Dataset(id)` | Exactly one |
| `allocationTask` | `Allocation(datasetId, taskId)` | `Task(datasetId, id)` | Exactly one |
| `allocationContext` | `Allocation(datasetId, contextId)` | `Context(datasetId, id)` | Zero or one (nullable FK member) |
| `allocationReplacement` | `Allocation(datasetId, taskId, replacesAllocationId)` | `Allocation(datasetId, taskId, id)` | Zero or one (nullable FK member) |
| `taskContextTask` | `LegacyTaskContext(datasetId, taskId)` | `Task(datasetId, id)` | Exactly one |
| `taskContextContext` | `LegacyTaskContext(datasetId, contextId)` | `Context(datasetId, id)` | Exactly one |
| `planningDataset` | `DatasetPlanning(datasetId)` | `Dataset(id)` | Exactly one |
| `preferenceUser` | `UserPreference(userId)` | `ApplicationUser(id)` | Exactly one |
| `preferenceDataset` | `UserPreference(datasetId)` | `Dataset(id)` | Zero or one (nullable FK member) |
| `workTask` | `WorkEntry(datasetId, taskId)` | `Task(datasetId, id)` | Exactly one |
| `workCommand` | `WorkEntry(datasetId, commandId)` | `CommandRecord(datasetId, id)` | Exactly one |
| `workCorrection` | `WorkEntry(datasetId, taskId, correctsEntryId)` | `WorkEntry(datasetId, taskId, id)` | Zero or one (nullable FK member) |
| `workVoidCommand` | `WorkEntry(datasetId, voidedByCommandId)` | `CommandRecord(datasetId, id)` | Zero or one (nullable FK member) |
| `workAllocation` | `WorkEntry(datasetId, taskId, allocationId)` | `Allocation(datasetId, taskId, id)` | Zero or one (nullable FK member) |
| `commandTaskV2` | `CommandRecord(datasetId, taskId)` | `Task(datasetId, id)` | Zero or one (nullable FK member) |
| `commandPillarV2` | `CommandRecord(datasetId, pillarId)` | `Pillar(datasetId, id)` | Zero or one (nullable FK member) |
| `commandProjectV2` | `CommandRecord(datasetId, projectId)` | `Project(datasetId, id)` | Zero or one (nullable FK member) |
| `commandObjectiveV2` | `CommandRecord(datasetId, objectiveId)` | `Objective(datasetId, id)` | Zero or one (nullable FK member) |
| `commandContextV3` | `CommandRecord(datasetId, contextId)` | `Context(datasetId, id)` | Zero or one (nullable FK member) |
| `commandAllocationV4` | `CommandRecord(datasetId, allocationId)` | `Allocation(datasetId, id)` | Zero or one (nullable FK member) |
| `changeCommand` | `LocalChange(operationId)` | `CommandRecord(operationId)` | Exactly one |
| `changeTaskV2` | `LocalChange(datasetId, taskId)` | `Task(datasetId, id)` | Zero or one (nullable FK member) |
| `changePillarV2` | `LocalChange(datasetId, pillarId)` | `Pillar(datasetId, id)` | Zero or one (nullable FK member) |
| `changeProjectV2` | `LocalChange(datasetId, projectId)` | `Project(datasetId, id)` | Zero or one (nullable FK member) |
| `changeObjectiveV2` | `LocalChange(datasetId, objectiveId)` | `Objective(datasetId, id)` | Zero or one (nullable FK member) |
| `changeContextV3` | `LocalChange(datasetId, contextId)` | `Context(datasetId, id)` | Zero or one (nullable FK member) |
| `changeAllocationV4` | `LocalChange(datasetId, allocationId)` | `Allocation(datasetId, id)` | Zero or one (nullable FK member) |

A referenced parent may have zero children. Composite (datasetId, id) keys prevent
cross-dataset references. Project/Objective each have exactly one organizational
parent; Task has at most one objective or direct project; CommandRecord/LocalChange
each target exactly one entity; Context is available to versions 3 and 4; Allocation to version 4. Audit target columns identify the
mutated entity, not redundant task ownership. MigrationAttempt and SchemaMigration
are local metadata with no SQL FK between their version columns.

## Logical references and enforcement limits

CommandRecord.compensatesCommandId/reappliesCommandId are nullable logical references
to CommandRecord.id with no FK/uniqueness guarantee. Each may have many referring
receipts; SQL does not ensure existence, dataset, type or chronological validity.
LocalChange.id has no FK: operationId is its enforced command reference.
The separate target and command FKs do not ensure LocalChange and its command
name the same entity/dataset/revision. Application transactions enforce that and
atomic receipt/change insertion. SQL permits a command with no LocalChange.
Ancestor cycles, live-parent availability, inherited archive, singleton dataset,
revision ordering and snapshot shape/equality are application/migration rules.
JSON_VALID alone checks JSON syntax. Version-1 payloads remain task-only; new
version-2 payloads support four targets. Version 3 adds Context. Partial migrations
require explicit review. LegacyTaskContext retains the archived schema 3 link
evidence, including tombstones, and is outside runtime writes. Allocation is the
authority for context, priority and rank. Complementary unique indexes cover contextful and contextless ongoing rows.
Generated numeric flags are NULL for resolved or tombstoned rows. Day number
zero represents an absent explicit date. ResolvedDateSource distinguishes
explicit, implicit, no date, and unknown legacy source. Preference uniqueness uses numeric active flags and separate indexes for
user-wide, dataset and application scopes.

## CHECK constraints

Expressions below come from cumulative SQL (whitespace normalized), with removed
001 constraints omitted and replacements named explicitly.

| Table | Constraint | SQL expression |
| --- | --- | --- |
| Dataset | `datasetIdFormat` | `id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'` |
| Dataset | `datasetCreatedAt` | `createdAt > 0` |
| Pillar | `pillarIdFormat` | `id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'` |
| Pillar | `pillarName` | `OCTET_LENGTH(name) BETWEEN 1 AND 1024 AND CHAR_LENGTH(TRIM(name)) > 0` |
| Pillar | `pillarDescription` | `description IS NULL OR OCTET_LENGTH(description) <= 65535` |
| Pillar | `pillarNotSelf` | `parentPillarId IS NULL OR parentPillarId <> id` |
| Pillar | `pillarTimes` | `createdAt > 0 AND updatedAt >= createdAt AND (archivedAt IS NULL OR archivedAt BETWEEN createdAt AND updatedAt) AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt)` |
| Pillar | `pillarRevision` | `localRevision > 0` |
| Project | `projectParentChoice` | `(pillarId IS NOT NULL) + (parentProjectId IS NOT NULL) = 1` |
| Project | `projectNotSelf` | `parentProjectId IS NULL OR parentProjectId <> id` |
| Project | `projectIdFormat` | `id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'` |
| Project | `projectTitle` | `OCTET_LENGTH(title) BETWEEN 1 AND 1024 AND CHAR_LENGTH(TRIM(title)) > 0` |
| Project | `projectDescription` | `description IS NULL OR OCTET_LENGTH(description) <= 65535` |
| Project | `projectTimes` | `createdAt > 0 AND updatedAt >= createdAt AND (archivedAt IS NULL OR archivedAt BETWEEN createdAt AND updatedAt) AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt)` |
| Project | `projectRevision` | `localRevision > 0` |
| Objective | `objectiveParentChoice` | `(pillarId IS NOT NULL) + (projectId IS NOT NULL) = 1` |
| Objective | `objectiveIdFormat` | `id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'` |
| Objective | `objectiveTitle` | `OCTET_LENGTH(title) BETWEEN 1 AND 1024 AND CHAR_LENGTH(TRIM(title)) > 0` |
| Objective | `objectiveDescription` | `description IS NULL OR OCTET_LENGTH(description) <= 65535` |
| Objective | `objectiveTimes` | `createdAt > 0 AND updatedAt >= createdAt AND (archivedAt IS NULL OR archivedAt BETWEEN createdAt AND updatedAt) AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt)` |
| Objective | `objectiveRevision` | `localRevision > 0` |
| Task | `taskIdFormat` | `id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'` |
| Task | `taskTitle` | `OCTET_LENGTH(title) BETWEEN 1 AND 1024 AND CHAR_LENGTH(TRIM(title)) > 0` |
| Task | `taskNotes` | `notes IS NULL OR OCTET_LENGTH(notes) <= 65535` |
| Task | `taskLifecycle` | `(lifecycleStatus = 'active' AND completedAt IS NULL) OR (lifecycleStatus = 'completed' AND completedAt IS NOT NULL)` |
| Task | `taskTimes` | `createdAt > 0 AND updatedAt >= createdAt AND (completedAt IS NULL OR completedAt BETWEEN createdAt AND updatedAt) AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt)` |
| Task | `taskRevision` | `localRevision > 0` |
| Task | `taskOwnerChoice` | `(objectiveId IS NOT NULL) + (directProjectId IS NOT NULL) <= 1` |
| Task | `taskTypeState` | `taskType = 'consumable' OR (taskType = 'repeatable' AND lifecycleStatus = 'active' AND completedAt IS NULL)` |
| Task | `taskDueDate` | `dueDate IS NULL OR (YEAR(dueDate) BETWEEN 1000 AND 9999 AND MONTH(dueDate) BETWEEN 1 AND 12 AND DAYOFMONTH(dueDate) BETWEEN 1 AND 31)` |
| Task | `taskDeadlineFields` | ` (dueTime IS NULL AND dueTimeMode IS NULL AND dueTimeZone IS NULL) OR (dueDate IS NOT NULL AND dueTime IS NOT NULL AND dueTimeMode IS NOT NULL AND dueTime >= '00:00:00' AND dueTime < '24:00:00' AND ((dueTimeMode = 'floating' AND dueTimeZone IS NULL) OR (dueTimeMode = 'fixed' AND dueTimeZone IS NOT NULL AND dueTimeZone REGEXP '^[A-Za-z0-9_+-]+(/[A-Za-z0-9_+-]+)*$' AND dueTimeZone NOT REGEXP '^UTC[+-]')))` |
| Context | `contextIdFormat` | `id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'` |
| Context | `contextName` | `OCTET_LENGTH(name) BETWEEN 1 AND 1024 AND CHAR_LENGTH(TRIM(name)) > 0` |
| Context | `contextRank` | `HEX(sortKey) REGEXP '^(30\|31)*31$'` |
| Context | `contextTimes` | `createdAt > 0 AND updatedAt >= createdAt AND (archivedAt IS NULL OR archivedAt BETWEEN createdAt AND updatedAt) AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt)` |
| Context | `contextRevision` | `localRevision > 0` |
| Context | `contextDailyCapacity` | `dailyCapacity IS NULL OR dailyCapacity > 0` |
| Allocation | `allocationIdFormat` | `id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'` |
| Allocation | `allocationRank` | `priority > 0 AND HEX(manualOrderKey) REGEXP '^(30\|31)*31$'` |
| Allocation | `allocationDates` | ` (scheduledDate IS NULL OR (YEAR(scheduledDate) BETWEEN 1000 AND 9999 AND MONTH(scheduledDate) BETWEEN 1 AND 12 AND DAYOFMONTH(scheduledDate) BETWEEN 1 AND 31)) AND (resolvedEffectiveDate IS NULL OR (YEAR(resolvedEffectiveDate) BETWEEN 1000 AND 9999 AND MONTH(resolvedEffectiveDate) BETWEEN 1 AND 12 AND DAYOFMONTH(resolvedEffectiveDate) BETWEEN 1 AND 31))` |
| Allocation | `allocationState` | ` ((allocationStatus IN ('unallocated','allocated')) AND resolvedAt IS NULL AND resolvedEffectiveDate IS NULL AND resolvedDateSource IS NULL AND (allocationStatus = 'allocated' OR scheduledDate IS NULL)) OR (allocationStatus IN ('satisfied','missed','cancelled','rescheduled') AND resolvedAt IS NOT NULL AND resolvedDateSource IS NOT NULL AND ((resolvedDateSource = 'explicit' AND scheduledDate IS NOT NULL AND resolvedEffectiveDate IS NOT NULL AND resolvedEffectiveDate = scheduledDate) OR (resolvedDateSource = 'implicit' AND scheduledDate IS NULL AND resolvedEffectiveDate IS NOT NULL) OR (resolvedDateSource IN ('none','unknown') AND scheduledDate IS NULL AND resolvedEffectiveDate IS NULL)))` |
| Allocation | `allocationTimes` | `createdAt > 0 AND updatedAt >= createdAt AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt) AND (resolvedAt IS NULL OR resolvedAt BETWEEN createdAt AND updatedAt)` |
| Allocation | `allocationReplacementSelf` | `replacesAllocationId IS NULL OR replacesAllocationId <> id` |
| Allocation | `allocationRevision` | `localRevision > 0` |
| LegacyTaskContext | `taskContextIdFormat` | `id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'` |
| LegacyTaskContext | `taskContextTimes` | `createdAt > 0 AND updatedAt >= createdAt AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt)` |
| LegacyTaskContext | `taskContextRevision` | `localRevision > 0` |
| DatasetPlanning | `planningZone` | `calendarZone REGEXP '^[A-Za-z0-9_+-]+(/[A-Za-z0-9_+-]+)*$' AND calendarZone NOT REGEXP '^UTC[+-]'` |
| DatasetPlanning | `planningValues` | `firstWeekday BETWEEN 1 AND 7 AND workingDayMask BETWEEN 0 AND 127 AND (dailyCapacity IS NULL OR dailyCapacity > 0)` |
| DatasetPlanning | `planningRevision` | `updatedAt > 0 AND localRevision > 0` |
| ApplicationUser | `appUserIdFormat` | `id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'` |
| ApplicationUser | `appUserName` | `OCTET_LENGTH(name) BETWEEN 1 AND 1024 AND CHAR_LENGTH(TRIM(name)) > 0` |
| ApplicationUser | `appUserRevision` | `createdAt > 0 AND updatedAt >= createdAt AND localRevision > 0 AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt)` |
| UserPreference | `preferenceIdFormat` | `id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'` |
| UserPreference | `preferenceScope` | `(datasetId IS NULL OR applicationId IS NULL) AND (applicationId IS NULL OR applicationId REGEXP '^[a-z0-9][a-z0-9._-]*$')` |
| UserPreference | `preferenceValueShape` | `preferenceKey REGEXP '^[a-z][A-Za-z0-9._-]*$' AND valueVersion > 0 AND JSON_VALID(preferenceValue)` |
| UserPreference | `preferenceRevision` | `createdAt > 0 AND updatedAt >= createdAt AND localRevision > 0 AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt)` |
| WorkEntry | `workIdFormat` | `id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'` |
| WorkEntry | `workDateZone` | `YEAR(workDate) BETWEEN 1000 AND 9999 AND MONTH(workDate) BETWEEN 1 AND 12 AND DAYOFMONTH(workDate) BETWEEN 1 AND 31 AND OCTET_LENGTH(timeZone) > 0` |
| WorkEntry | `workKind` | `kind IN ('quick','session','closure','completion','correction') AND ((kind = 'correction') = (correctsEntryId IS NOT NULL)) AND (correctsEntryId IS NULL OR correctsEntryId <> id)` |
| WorkEntry | `workNote` | `note IS NULL OR OCTET_LENGTH(note) <= 65535` |
| WorkEntry | `workTimes` | `recordedAt > 0 AND ((voidedAt IS NULL) = (voidedByCommandId IS NULL)) AND (voidedAt IS NULL OR (kind <> 'correction' AND voidedAt >= recordedAt))` |
| WorkEntry | `workRevision` | `localRevision > 0` |
| CommandRecord | `commandLifecycleTargetV2` | `commandType NOT IN ('complete', 'reopen') OR taskId IS NOT NULL` |
| CommandRecord | `commandTargetV4` | ` (taskId IS NOT NULL) + (pillarId IS NOT NULL) + (projectId IS NOT NULL) + (objectiveId IS NOT NULL) + (contextId IS NOT NULL) + (allocationId IS NOT NULL) = 1 AND (payloadVersion >= 3 OR contextId IS NULL) AND (payloadVersion = 4 OR allocationId IS NULL)` |
| CommandRecord | `commandPayloadV4` | ` ((payloadVersion = 1 AND taskId IS NOT NULL) OR payloadVersion IN (2,3,4)) AND resultingRevision > 0 AND JSON_VALID(afterSnapshot) AND (beforeSnapshot IS NULL OR JSON_VALID(beforeSnapshot))` |
| CommandRecord | `commandKindV4` | ` commandType IN ('create','edit','move','archive','restore','complete','reopen','undo','redo') OR (payloadVersion = 3 AND ( (commandType = 'delete' AND contextId IS NOT NULL) OR (commandType = 'reorder' AND (taskId IS NOT NULL OR contextId IS NOT NULL)) OR (taskId IS NOT NULL AND commandType IN ('assign','work','correct','done-today')))) OR (payloadVersion = 4 AND ( (commandType IN ('delete','reorder') AND (contextId IS NOT NULL OR allocationId IS NOT NULL)) OR (commandType IN ('work','correct') AND taskId IS NOT NULL) OR (commandType IN ('assign','schedule','reschedule','unallocate','cancel','done-for-now','missed') AND allocationId IS NOT NULL)))` |
| LocalChange | `changeState` | `acknowledgmentState = 'pending'` |
| LocalChange | `changeTargetV4` | ` (taskId IS NOT NULL) + (pillarId IS NOT NULL) + (projectId IS NOT NULL) + (objectiveId IS NOT NULL) + (contextId IS NOT NULL) + (allocationId IS NOT NULL) = 1 AND (payloadVersion >= 3 OR contextId IS NULL) AND (payloadVersion = 4 OR allocationId IS NULL)` |
| LocalChange | `changePayloadV4` | ` ((payloadVersion = 1 AND taskId IS NOT NULL) OR payloadVersion IN (2,3,4)) AND localRevision > 0 AND JSON_VALID(immutablePayload)` |
| MigrationAttempt | `attemptVersion` | `version >= 2` |
| MigrationAttempt | `attemptStep` | `lastCompletedStep >= 1` |
| MigrationAttempt | `attemptStateValue` | `attemptState IN ('running', 'failed', 'completed')` |
| MigrationAttempt | `attemptTimes` | `startedAt > 0 AND ((attemptState = 'completed' AND completedAt IS NOT NULL AND completedAt >= startedAt) OR (attemptState IN ('running', 'failed') AND completedAt IS NULL))` |

## Stored generated columns

| Table.column | SQL modifiers |
| --- | --- |
| Allocation.ongoingKey | `GENERATED ALWAYS AS (CASE WHEN deletedAt IS NULL AND allocationStatus IN ('allocated','unallocated') THEN 1 ELSE NULL END) PERSISTENT` |
| Allocation.contextlessOngoingKey | `GENERATED ALWAYS AS (CASE WHEN contextId IS NULL AND deletedAt IS NULL AND allocationStatus IN ('allocated','unallocated') THEN 1 ELSE NULL END) PERSISTENT` |
| Allocation.scheduledDayNumber | `GENERATED ALWAYS AS (CASE WHEN scheduledDate IS NULL THEN 0 ELSE TO_DAYS(scheduledDate) END) PERSISTENT` |
| LegacyTaskContext.liveTaskId | `CHARACTER SET ascii COLLATE ascii_bin GENERATED ALWAYS AS (CASE WHEN deletedAt IS NULL THEN RTRIM(taskId) ELSE NULL END) PERSISTENT` |
| UserPreference.activeKey | `GENERATED ALWAYS AS (CASE WHEN deletedAt IS NULL THEN 1 ELSE NULL END) PERSISTENT` |
| UserPreference.activeUserScopeKey | `GENERATED ALWAYS AS (CASE WHEN datasetId IS NULL AND applicationId IS NULL AND deletedAt IS NULL THEN 1 ELSE NULL END) PERSISTENT` |
| WorkEntry.liveQuickTaskId | `CHARACTER SET ascii COLLATE ascii_bin GENERATED ALWAYS AS (CASE WHEN kind = 'quick' AND voidedAt IS NULL THEN RTRIM(taskId) ELSE NULL END) PERSISTENT` |

## Declared non-unique indexes

| Table | Index | Ordered columns |
| --- | --- | --- |
| Pillar | `pillarParent` | `datasetId, parentPillarId, deletedAt` |
| Project | `projectPillar` | `datasetId, pillarId, deletedAt` |
| Project | `projectParent` | `datasetId, parentProjectId, deletedAt` |
| Objective | `objectivePillar` | `datasetId, pillarId, deletedAt` |
| Objective | `objectiveProject` | `datasetId, projectId, deletedAt` |
| Task | `taskActive` | `datasetId, deletedAt, lifecycleStatus` |
| Task | `taskObjective` | `datasetId, objectiveId, deletedAt` |
| Task | `taskDirectProject` | `datasetId, directProjectId, deletedAt` |
| Context | `contextOrder` | `datasetId, deletedAt, sortKey, id` |
| Allocation | `allocationByTask` | `datasetId, taskId, deletedAt, allocationStatus` |
| Allocation | `allocationBySchedule` | `datasetId, scheduledDate, allocationStatus, deletedAt` |
| Allocation | `allocationByResolvedDate` | `datasetId, resolvedEffectiveDate, allocationStatus` |
| Allocation | `allocationByContext` | `datasetId, contextId, deletedAt, priority, manualOrderKey, id` |
| Allocation | `allocationByReplacement` | `datasetId, taskId, replacesAllocationId` |
| LegacyTaskContext | `taskContextByTask` | `datasetId, taskId, deletedAt` |
| LegacyTaskContext | `taskContextByContext` | `datasetId, contextId, deletedAt, taskId` |
| UserPreference | `preferenceDataset` | `datasetId, userId` |
| WorkEntry | `workHistory` | `datasetId, taskId, workDate, recordedAt, id` |
| WorkEntry | `workByCommand` | `datasetId, commandId` |
| WorkEntry | `workByCorrection` | `datasetId, taskId, correctsEntryId` |
| WorkEntry | `workByVoidCommand` | `datasetId, voidedByCommandId` |
| WorkEntry | `workByAllocation` | `datasetId, taskId, allocationId` |
| CommandRecord | `commandTaskHistory` | `datasetId, taskId, resultingRevision` |
| CommandRecord | `commandPillarHistory` | `datasetId, pillarId, resultingRevision` |
| CommandRecord | `commandProjectHistory` | `datasetId, projectId, resultingRevision` |
| CommandRecord | `commandObjectiveHistory` | `datasetId, objectiveId, resultingRevision` |
| CommandRecord | `commandContextHistory` | `datasetId, contextId, resultingRevision` |
| CommandRecord | `commandAllocationHistory` | `datasetId, allocationId, resultingRevision` |
| LocalChange | `changePending` | `datasetId, acknowledgmentState, createdAt` |
| LocalChange | `changePillar` | `datasetId, pillarId` |
| LocalChange | `changeProject` | `datasetId, projectId` |
| LocalChange | `changeObjective` | `datasetId, objectiveId` |
| LocalChange | `changeContext` | `datasetId, contextId` |
| LocalChange | `changeAllocation` | `datasetId, allocationId` |

Primary/unique indexes are listed separately. InnoDB can add supporting FK indexes;
engine-generated index names are not asserted as explicit migration declarations.
All tables use InnoDB and default utf8mb4/utf8mb4_unicode_ci. Identity/checksum/
fingerprint and controlled status strings use explicit ascii/ascii_bin as in source.
BIGINT timestamps are UTC epoch milliseconds by application convention. No physical
SQL JSON columns, AUTO_INCREMENT or sync tables are present. archivedAt is explicit; inherited
archive is derived and never stored on descendants as redundant flags.

## Regeneration and validation

[GenerateDatabaseSchema.py](GenerateDatabaseSchema.py) interprets only the reviewed
CREATE/ALTER/RENAME subset from the four exact migration files, and fails on unknown syntax
or an additional migration. Extend/review the reader for every later migration;
never substitute the preliminary logical model or assume all SQL is supported.
No database is accessed. Dependencies remain Python 3.9+ standard library and
installed Mermaid CLI/browser for rendering; --check needs no browser.

```bash
python3 docs/diagrams/GenerateDatabaseSchema.py
python3 docs/diagrams/GenerateDatabaseSchema.py --check
```

The SVG is a native Mermaid export with deterministic IDs/provenance and an outer
80-pixel viewBox margin to avoid clipping self-reference labels. It uses XHTML
foreignObject labels supported by Firefox/Chromium; librsvg does not render those
labels correctly. Do not disable browser sandboxing or install dependencies to
work around renderer restrictions without approval. A source schema change is not
live migration approval. Render and inspection results are in [Phase 1.4](../milestones/Phase1.4.md).

Migration SHA-256 values:

- `001_PersistentTaskFoundation.sql`: `bb901d7580398893b5c04ee263f813b9d05873eb4bae08e0daf377faf73b0ea0`
- `002_OrganizationalManagement.sql`: `7de311935843e4fc04cbca74d025d9f38986a4154d70bdd29b35a2820f87b736`
- `003_ContextsAndDailyWork.sql`: `b2a5d4921f1a8c670882bc2f97ab36319dd14118884592f7ef17b8a17d2db507`
- `004_AllocationsAndPreferences.sql`: `0dc7a20e581e7cc4109c3562d3b06d9e4ceea60fc2b51dbe4d861bcf749fc5d0`

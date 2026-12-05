ALTER TABLE Task
   ADD COLUMN dueTime TIME(3) NULL DEFAULT NULL,
   ADD COLUMN dueTimeMode VARCHAR(8) CHARACTER SET ascii COLLATE ascii_bin NULL DEFAULT NULL,
   ADD COLUMN dueTimeZone VARCHAR(255) CHARACTER SET ascii COLLATE ascii_bin NULL DEFAULT NULL,
   ADD CONSTRAINT taskDeadlineFields CHECK (
      (dueTime IS NULL AND dueTimeMode IS NULL AND dueTimeZone IS NULL)
      OR (dueDate IS NOT NULL AND dueTime IS NOT NULL AND dueTimeMode IS NOT NULL
         AND dueTime >= '00:00:00' AND dueTime < '24:00:00'
         AND ((dueTimeMode = 'floating' AND dueTimeZone IS NULL)
            OR (dueTimeMode = 'fixed' AND dueTimeZone IS NOT NULL
               AND dueTimeZone REGEXP '^[A-Za-z0-9_+-]+(/[A-Za-z0-9_+-]+)*$'
               AND dueTimeZone NOT REGEXP '^UTC[+-]'))));

ALTER TABLE Context
   ADD COLUMN dailyCapacity BIGINT NULL DEFAULT NULL,
   ADD CONSTRAINT contextDailyCapacity CHECK (dailyCapacity IS NULL OR dailyCapacity > 0);

CREATE TABLE Allocation (
   id CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
   datasetId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   taskId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   contextId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NULL DEFAULT NULL,
   priority BIGINT NOT NULL DEFAULT 5,
   manualOrderKey VARBINARY(128) NOT NULL,
   scheduledDate DATE NULL DEFAULT NULL,
   allocationStatus VARCHAR(16) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   resolvedAt BIGINT NULL DEFAULT NULL,
   resolvedEffectiveDate DATE NULL DEFAULT NULL,
   resolvedDateSource VARCHAR(8) CHARACTER SET ascii COLLATE ascii_bin NULL DEFAULT NULL,
   replacesAllocationId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NULL DEFAULT NULL,
   createdAt BIGINT NOT NULL,
   updatedAt BIGINT NOT NULL,
   deletedAt BIGINT NULL DEFAULT NULL,
   localRevision BIGINT NOT NULL,
   ongoingKey INT
      GENERATED ALWAYS AS (CASE WHEN deletedAt IS NULL AND allocationStatus IN ('allocated','unallocated')
         THEN 1 ELSE NULL END) PERSISTENT,
   contextlessOngoingKey INT
      GENERATED ALWAYS AS (CASE WHEN contextId IS NULL AND deletedAt IS NULL
         AND allocationStatus IN ('allocated','unallocated') THEN 1 ELSE NULL END) PERSISTENT,
   scheduledDayNumber BIGINT
      GENERATED ALWAYS AS (CASE WHEN scheduledDate IS NULL THEN 0 ELSE TO_DAYS(scheduledDate) END) PERSISTENT,
   UNIQUE KEY allocationDatasetIdentity (datasetId,id),
   UNIQUE KEY allocationTaskIdentity (datasetId,taskId,id),
   UNIQUE KEY allocationOngoing (datasetId,taskId,contextId,scheduledDayNumber,ongoingKey),
   UNIQUE KEY allocationContextlessOngoing (datasetId,taskId,scheduledDayNumber,contextlessOngoingKey),
   INDEX allocationByTask (datasetId,taskId,deletedAt,allocationStatus),
   INDEX allocationBySchedule (datasetId,scheduledDate,allocationStatus,deletedAt),
   INDEX allocationByResolvedDate (datasetId,resolvedEffectiveDate,allocationStatus),
   INDEX allocationByContext (datasetId,contextId,deletedAt,priority,manualOrderKey,id),
   INDEX allocationByReplacement (datasetId,taskId,replacesAllocationId),
   CONSTRAINT allocationTask FOREIGN KEY (datasetId,taskId) REFERENCES Task(datasetId,id),
   CONSTRAINT allocationContext FOREIGN KEY (datasetId,contextId) REFERENCES Context(datasetId,id),
   CONSTRAINT allocationReplacement FOREIGN KEY (datasetId,taskId,replacesAllocationId) REFERENCES Allocation(datasetId,taskId,id),
   CONSTRAINT allocationIdFormat CHECK (id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'),
   CONSTRAINT allocationRank CHECK (priority > 0 AND HEX(manualOrderKey) REGEXP '^(30|31)*31$'),
   CONSTRAINT allocationDates CHECK (
      (scheduledDate IS NULL OR (YEAR(scheduledDate) BETWEEN 1000 AND 9999
         AND MONTH(scheduledDate) BETWEEN 1 AND 12 AND DAYOFMONTH(scheduledDate) BETWEEN 1 AND 31))
      AND (resolvedEffectiveDate IS NULL OR (YEAR(resolvedEffectiveDate) BETWEEN 1000 AND 9999
         AND MONTH(resolvedEffectiveDate) BETWEEN 1 AND 12 AND DAYOFMONTH(resolvedEffectiveDate) BETWEEN 1 AND 31))),
   CONSTRAINT allocationState CHECK (
      ((allocationStatus IN ('unallocated','allocated')) AND resolvedAt IS NULL
         AND resolvedEffectiveDate IS NULL AND resolvedDateSource IS NULL
         AND (allocationStatus = 'allocated' OR scheduledDate IS NULL))
      OR (allocationStatus IN ('satisfied','missed','cancelled','rescheduled') AND resolvedAt IS NOT NULL
         AND resolvedDateSource IS NOT NULL
         AND ((resolvedDateSource = 'explicit' AND scheduledDate IS NOT NULL
               AND resolvedEffectiveDate IS NOT NULL AND resolvedEffectiveDate = scheduledDate)
            OR (resolvedDateSource = 'implicit' AND scheduledDate IS NULL AND resolvedEffectiveDate IS NOT NULL)
            OR (resolvedDateSource IN ('none','unknown') AND scheduledDate IS NULL AND resolvedEffectiveDate IS NULL)))),
   CONSTRAINT allocationTimes CHECK (createdAt > 0 AND updatedAt >= createdAt
      AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt)
      AND (resolvedAt IS NULL OR resolvedAt BETWEEN createdAt AND updatedAt)),
   CONSTRAINT allocationReplacementSelf CHECK (replacesAllocationId IS NULL OR replacesAllocationId <> id),
   CONSTRAINT allocationRevision CHECK (localRevision > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE DatasetPlanning (
   datasetId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
   calendarZone VARCHAR(255) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   firstWeekday INT NOT NULL DEFAULT 7,
   workingDayMask INT NOT NULL DEFAULT 31,
   dailyCapacity BIGINT NULL DEFAULT NULL,
   updatedAt BIGINT NOT NULL,
   localRevision BIGINT NOT NULL,
   CONSTRAINT planningDataset FOREIGN KEY (datasetId) REFERENCES Dataset(id),
   CONSTRAINT planningZone CHECK (calendarZone REGEXP '^[A-Za-z0-9_+-]+(/[A-Za-z0-9_+-]+)*$' AND calendarZone NOT REGEXP '^UTC[+-]'),
   CONSTRAINT planningValues CHECK (firstWeekday BETWEEN 1 AND 7 AND workingDayMask BETWEEN 0 AND 127
      AND (dailyCapacity IS NULL OR dailyCapacity > 0)),
   CONSTRAINT planningRevision CHECK (updatedAt > 0 AND localRevision > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE ApplicationUser (
   id CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
   name VARCHAR(1024) NOT NULL,
   createdAt BIGINT NOT NULL,
   updatedAt BIGINT NOT NULL,
   deletedAt BIGINT NULL DEFAULT NULL,
   localRevision BIGINT NOT NULL,
   CONSTRAINT appUserIdFormat CHECK (id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'),
   CONSTRAINT appUserName CHECK (OCTET_LENGTH(name) BETWEEN 1 AND 1024 AND CHAR_LENGTH(TRIM(name)) > 0),
   CONSTRAINT appUserRevision CHECK (createdAt > 0 AND updatedAt >= createdAt AND localRevision > 0
      AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE UserPreference (
   id CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
   userId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   datasetId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NULL DEFAULT NULL,
   applicationId VARCHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL DEFAULT NULL,
   preferenceKey VARCHAR(128) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
   valueVersion INT NOT NULL,
   preferenceValue MEDIUMTEXT NOT NULL,
   createdAt BIGINT NOT NULL,
   updatedAt BIGINT NOT NULL,
   deletedAt BIGINT NULL DEFAULT NULL,
   localRevision BIGINT NOT NULL,
   activeKey INT
      GENERATED ALWAYS AS (CASE WHEN deletedAt IS NULL THEN 1 ELSE NULL END) PERSISTENT,
   activeUserScopeKey INT
      GENERATED ALWAYS AS (CASE WHEN datasetId IS NULL AND applicationId IS NULL AND deletedAt IS NULL
         THEN 1 ELSE NULL END) PERSISTENT,
   UNIQUE KEY preferenceActiveDataset (userId,datasetId,preferenceKey,activeKey),
   UNIQUE KEY preferenceActiveApplication (userId,applicationId,preferenceKey,activeKey),
   UNIQUE KEY preferenceActiveUser (userId,preferenceKey,activeUserScopeKey),
   INDEX preferenceDataset (datasetId,userId),
   CONSTRAINT preferenceUser FOREIGN KEY (userId) REFERENCES ApplicationUser(id),
   CONSTRAINT preferenceDataset FOREIGN KEY (datasetId) REFERENCES Dataset(id),
   CONSTRAINT preferenceIdFormat CHECK (id REGEXP '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'),
   CONSTRAINT preferenceScope CHECK ((datasetId IS NULL OR applicationId IS NULL)
      AND (applicationId IS NULL OR applicationId REGEXP '^[a-z0-9][a-z0-9._-]*$')),
   CONSTRAINT preferenceValueShape CHECK (preferenceKey REGEXP '^[a-z][A-Za-z0-9._-]*$'
      AND valueVersion > 0 AND JSON_VALID(preferenceValue)),
   CONSTRAINT preferenceRevision CHECK (createdAt > 0 AND updatedAt >= createdAt AND localRevision > 0
      AND (deletedAt IS NULL OR deletedAt BETWEEN createdAt AND updatedAt))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

ALTER TABLE WorkEntry
   ADD COLUMN allocationId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NULL DEFAULT NULL,
   ADD INDEX workByAllocation (datasetId,taskId,allocationId),
   ADD CONSTRAINT workAllocation FOREIGN KEY (datasetId,taskId,allocationId) REFERENCES Allocation(datasetId,taskId,id);

ALTER TABLE CommandRecord
   ADD COLUMN allocationId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NULL DEFAULT NULL,
   DROP CONSTRAINT commandTargetV3,
   DROP CONSTRAINT commandPayloadV3,
   DROP CONSTRAINT commandKindV3,
   ADD INDEX commandAllocationHistory (datasetId,allocationId,resultingRevision),
   ADD CONSTRAINT commandAllocationV4 FOREIGN KEY (datasetId,allocationId) REFERENCES Allocation(datasetId,id),
   ADD CONSTRAINT commandTargetV4 CHECK (
      (taskId IS NOT NULL) + (pillarId IS NOT NULL) + (projectId IS NOT NULL)
      + (objectiveId IS NOT NULL) + (contextId IS NOT NULL) + (allocationId IS NOT NULL) = 1
      AND (payloadVersion >= 3 OR contextId IS NULL) AND (payloadVersion = 4 OR allocationId IS NULL)),
   ADD CONSTRAINT commandPayloadV4 CHECK (
      ((payloadVersion = 1 AND taskId IS NOT NULL) OR payloadVersion IN (2,3,4))
      AND resultingRevision > 0 AND JSON_VALID(afterSnapshot)
      AND (beforeSnapshot IS NULL OR JSON_VALID(beforeSnapshot))),
   ADD CONSTRAINT commandKindV4 CHECK (
      commandType IN ('create','edit','move','archive','restore','complete','reopen','undo','redo')
      OR (payloadVersion = 3 AND (
         (commandType = 'delete' AND contextId IS NOT NULL)
         OR (commandType = 'reorder' AND (taskId IS NOT NULL OR contextId IS NOT NULL))
         OR (taskId IS NOT NULL AND commandType IN ('assign','work','correct','done-today'))))
      OR (payloadVersion = 4 AND (
         (commandType IN ('delete','reorder') AND (contextId IS NOT NULL OR allocationId IS NOT NULL))
         OR (commandType IN ('work','correct') AND taskId IS NOT NULL)
         OR (commandType IN ('assign','schedule','reschedule','unallocate','cancel','done-for-now','missed')
            AND allocationId IS NOT NULL))));

ALTER TABLE LocalChange
   ADD COLUMN allocationId CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NULL DEFAULT NULL,
   DROP CONSTRAINT changeTargetV3,
   DROP CONSTRAINT changePayloadV3,
   ADD INDEX changeAllocation (datasetId,allocationId),
   ADD CONSTRAINT changeAllocationV4 FOREIGN KEY (datasetId,allocationId) REFERENCES Allocation(datasetId,id),
   ADD CONSTRAINT changeTargetV4 CHECK (
      (taskId IS NOT NULL) + (pillarId IS NOT NULL) + (projectId IS NOT NULL)
      + (objectiveId IS NOT NULL) + (contextId IS NOT NULL) + (allocationId IS NOT NULL) = 1
      AND (payloadVersion >= 3 OR contextId IS NULL) AND (payloadVersion = 4 OR allocationId IS NULL)),
   ADD CONSTRAINT changePayloadV4 CHECK (
      ((payloadVersion = 1 AND taskId IS NOT NULL) OR payloadVersion IN (2,3,4))
      AND localRevision > 0 AND JSON_VALID(immutablePayload));

RENAME TABLE TaskContext TO LegacyTaskContext;

ALTER TABLE Task
   DROP INDEX taskBandOrder,
   DROP CONSTRAINT taskPriority,
   DROP CONSTRAINT taskManualRank,
   DROP COLUMN priority,
   DROP COLUMN manualOrderKey;

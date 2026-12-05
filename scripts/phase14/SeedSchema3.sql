START TRANSACTION;
SET @dataset = (SELECT id FROM Dataset);
SET @initial = 1713730000000;
SET @captured = 1713735000000;
SET @otherZoneAt = 1713736800000;
SET @archived = '43140000-0000-4000-8000-000000000001';
SET @context = '43140000-0000-4000-8000-000000000002';
SET @dated = '43140000-0000-4000-8000-000000000003';
SET @undated = '43140000-0000-4000-8000-000000000004';
SET @repeatable = '43140000-0000-4000-8000-000000000005';
SET @completed = '43140000-0000-4000-8000-000000000006';
SET @deleted = '43140000-0000-4000-8000-000000000007';
SET @zoneMismatch = '43140000-0000-4000-8000-000000000008';
SET @done = '43140000-0000-4000-8000-000000000009';
SET @completion = '43140000-0000-4000-8000-000000000010';
SET @otherDone = '43140000-0000-4000-8000-000000000011';
SET @alreadyTomorrow = '43140000-0000-4000-8000-000000000017';
SET @cleared = '43140000-0000-4000-8000-000000000018';
SET @undatedRepeatable = '43140000-0000-4000-8000-000000000019';
SET @clearDone = '43140000-0000-4000-8000-000000000020';

INSERT INTO Pillar (id,datasetId,name,archivedAt,createdAt,updatedAt,localRevision)
VALUES (@archived,@dataset,'Archived rehearsal pillar',@captured,@initial,@captured,2);
INSERT INTO Objective (id,datasetId,pillarId,title,createdAt,updatedAt,localRevision)
VALUES ('43140000-0000-4000-8000-000000000012',@dataset,@archived,'Historical owner',@initial,@initial,1);
INSERT INTO Context (id,datasetId,name,sortKey,createdAt,updatedAt,localRevision)
VALUES (@context,@dataset,'Fixture context',X'31',@initial,@initial,1);

INSERT INTO Task (id,datasetId,title,notes,lifecycleStatus,createdAt,updatedAt,completedAt,deletedAt,localRevision,
                  objectiveId,priority,manualOrderKey,taskType,dueDate)
VALUES
   (@dated,@dataset,'Dated without action','café','active',@initial,@initial,NULL,NULL,1,NULL,2,X'3031','consumable','2024-04-26'),
   (@undated,@dataset,'Unallocated legacy',NULL,'active',@initial,@initial,NULL,NULL,1,NULL,5,X'31','consumable',NULL),
   (@repeatable,@dataset,'Repeatable with audit',NULL,'active',@initial,@captured,NULL,NULL,2,NULL,3,X'303031','repeatable','2024-04-22'),
   (@completed,@dataset,'Completed archived task',NULL,'completed',@initial,@captured,@captured,NULL,2,
      '43140000-0000-4000-8000-000000000012',7,X'3131','consumable','2024-04-20'),
   (@deleted,@dataset,'Tombstoned task',NULL,'active',@initial,@captured,NULL,@captured,2,NULL,8,X'313031','consumable','2024-04-20'),
   (@zoneMismatch,@dataset,'Legacy day crosses zone boundary',NULL,'active',@initial,@otherZoneAt,NULL,NULL,2,NULL,9,X'313131','repeatable','2024-04-23'),
   (@alreadyTomorrow,@dataset,'Repeatable already dated tomorrow',NULL,'active',@initial,@initial,NULL,NULL,1,NULL,5,X'303131','repeatable','2024-04-22'),
   (@cleared,@dataset,'Consumable date cleared',NULL,'active',@initial,@captured,NULL,NULL,2,NULL,5,X'30303031','consumable',NULL),
   (@undatedRepeatable,@dataset,'Undated repeatable without action',NULL,'active',@initial,@initial,NULL,NULL,1,NULL,5,X'30303131','repeatable',NULL);

INSERT INTO TaskContext (id,datasetId,taskId,contextId,createdAt,updatedAt,deletedAt,localRevision)
VALUES ('43140000-0000-4000-8000-000000000013',@dataset,@dated,@context,@initial,@initial,NULL,1),
       ('43140000-0000-4000-8000-000000000014',@dataset,@completed,@context,@initial,@initial,NULL,1),
       ('43140000-0000-4000-8000-000000000015',@dataset,@deleted,@context,@initial,@captured,@captured,2);

SET @before = JSON_OBJECT('entityType','task','id',@repeatable,'datasetId',@dataset,'dueDate','2024-04-21',
                          'lifecycleStatus','active','taskType','repeatable');
SET @after = JSON_OBJECT('entityType','task','id',@repeatable,'datasetId',@dataset,'dueDate','2024-04-22',
                         'lifecycleStatus','active','taskType','repeatable');
SET @schedule = JSON_OBJECT('version',3,'id',@done,'datasetId',@dataset,'kind','done-today',
                            'resultingRevision','2','changedFields',512,'compensates',NULL,'reapplies',NULL,
                            'rootBefore',JSON_EXTRACT(@before,'$'),'rootAfter',JSON_EXTRACT(@after,'$'),
                            'scheduledOn',JSON_OBJECT('date','2024-04-21','zone','America/Denver','capturedAt','1713735000000'));
SET @otherBefore = JSON_OBJECT('entityType','task','id',@zoneMismatch,'datasetId',@dataset,'dueDate','2024-04-22',
                               'lifecycleStatus','active','taskType','repeatable');
SET @otherAfter = JSON_OBJECT('entityType','task','id',@zoneMismatch,'datasetId',@dataset,'dueDate','2024-04-23',
                              'lifecycleStatus','active','taskType','repeatable');
SET @otherSchedule = JSON_OBJECT('version',3,'id',@otherDone,'datasetId',@dataset,'kind','done-today',
                                 'resultingRevision','2','changedFields',512,'compensates',NULL,'reapplies',NULL,
                                 'rootBefore',JSON_EXTRACT(@otherBefore,'$'),'rootAfter',JSON_EXTRACT(@otherAfter,'$'),
                                 'scheduledOn',JSON_OBJECT('date','2024-04-22','zone','Asia/Kathmandu','capturedAt','1713736800000'));
SET @clearBefore = JSON_OBJECT('entityType','task','id',@cleared,'datasetId',@dataset,'dueDate','2024-04-21',
                               'lifecycleStatus','active','taskType','consumable');
SET @clearAfter = JSON_OBJECT('entityType','task','id',@cleared,'datasetId',@dataset,'dueDate',NULL,
                              'lifecycleStatus','active','taskType','consumable');
SET @clearSchedule = JSON_OBJECT('version',3,'id',@clearDone,'datasetId',@dataset,'kind','done-today',
                                 'resultingRevision','2','changedFields',512,'compensates',NULL,'reapplies',NULL,
                                 'rootBefore',JSON_EXTRACT(@clearBefore,'$'),'rootAfter',JSON_EXTRACT(@clearAfter,'$'),
                                 'scheduledOn',JSON_OBJECT('date','2024-04-21','zone','America/Denver','capturedAt','1713735000000'));

INSERT INTO CommandRecord (id,operationId,datasetId,taskId,commandType,payloadVersion,recordedAt,afterSnapshot,resultingRevision)
VALUES (@done,@done,@dataset,@repeatable,'done-today',3,@captured,@schedule,2),
       (@otherDone,@otherDone,@dataset,@zoneMismatch,'done-today',3,@otherZoneAt,@otherSchedule,2),
       (@clearDone,@clearDone,@dataset,@cleared,'done-today',3,@captured,@clearSchedule,2),
       (@completion,@completion,@dataset,@completed,'complete',2,@captured,'{}',2);
INSERT INTO LocalChange (id,operationId,datasetId,taskId,localRevision,payloadVersion,immutablePayload,createdAt)
VALUES (@done,@done,@dataset,@repeatable,2,3,@schedule,@captured),
       (@otherDone,@otherDone,@dataset,@zoneMismatch,2,3,@otherSchedule,@otherZoneAt),
       (@clearDone,@clearDone,@dataset,@cleared,2,3,@clearSchedule,@captured),
       (@completion,@completion,@dataset,@completed,2,2,'{}',@captured);
INSERT INTO WorkEntry (id,datasetId,taskId,commandId,workDate,timeZone,recordedAt,kind,note,localRevision)
VALUES ('43140000-0000-4000-8000-000000000016',@dataset,@completed,@completion,
        '2024-04-21','America/Denver',@captured,'completion','Actual legacy work',1);
COMMIT;

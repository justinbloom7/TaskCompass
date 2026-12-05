// SPDX-License-Identifier: GPL-3.0-or-later
#include "application/WorkspaceRepository.h"
#include "infrastructure/storage/DatabaseConfig.h"
#include "infrastructure/storage/LegacyScheduleEvidence.h"
#include "infrastructure/storage/MigrationRunner.h"
#include "infrastructure/storage/WorkspaceCodec.h"

#include <QJsonDocument>

#include <iostream>
#include <source_location>
#include <stdexcept>

namespace {
using namespace taskcompass;

const QString DATASET("86061cd6-37ba-4890-b6af-0ea86d53a44c");
const QString TASK_ID("09fa66cb-e47e-4ccf-9ba5-56bddd2b5e63");
const QString DATE("2024-04-21");
const QString NEXT_DATE("2024-04-22");
const QString OTHER_DATE("2024-04-29");
const WorkDay CAPTURE{"2024-04-21", "America/Denver", 1713735000000};

void require(bool valid, std::source_location location = std::source_location::current()) {
   if (!valid) { throw std::runtime_error("Migration 004 expectation failed at line " + std::to_string(location.line())); }
}

Task task(QString dueDate, int revision, TaskType type = TaskType::REPEATABLE) {
   Task value;
   value.id = TASK_ID.toStdString();
   value.datasetId = DATASET.toStdString();
   value.localRevision = revision;
   value.type = type;
   if (!dueDate.isNull()) { value.dueDate = dueDate.toStdString(); }
   return value;
}

LegacyScheduleReceipt receipt(int number, CommandOperation operation, const std::optional<Task> &before,
                              const Task &after, unsigned changedFields, const QString &compensates = {},
                              const QString &reapplies = {}, std::optional<WorkDay> captured = {}) {
   const auto id = QString("48b7a384-069a-4f7c-89c8-") + QString::number(number).rightJustified(12, '0');
   WorkspaceReceipt value;
   value.id = id.toStdString();
   value.operationId = id.toStdString();
   value.operation = operation;
   if (before) { value.before = *before; }
   value.after = after;
   value.changedFields = changedFields;
   if (!compensates.isNull()) { value.compensatesCommandId = compensates.toStdString(); }
   if (!reapplies.isNull()) { value.reappliesCommandId = reapplies.toStdString(); }
   value.scheduledOn = std::move(captured);
   const auto snapshot = QJsonDocument::fromJson(encodeReceiptSnapshot(value, false, 3).toUtf8()).object();
   return {id, commandTypeName(operation), after.localRevision, compensates, reapplies, snapshot};
}

void rejectsEvidence(const QList<LegacyScheduleReceipt> &receipts, const QString &date) {
   try { legacyScheduleEvidence(DATASET, TASK_ID, 9, date, receipts); }
   catch (const std::runtime_error &) { return; }
   require(false);
}

void schedulingEvidence() {
   auto from = task(DATE, 1);
   auto scheduled = task(NEXT_DATE, 2);
   auto original = receipt(1, CommandOperation::DONE_TODAY, from, scheduled, DUE_DATE, {}, {}, CAPTURE);
   auto surviving = legacyScheduleEvidence(DATASET, TASK_ID, 2, NEXT_DATE, {original});
   require(surviving == LegacyScheduleAction{DATE, "America/Denver", 1713735000000});

   auto undo = receipt(2, CommandOperation::UNDO, scheduled, task(DATE, 3), DUE_DATE, original.id, {}, CAPTURE);
   require(!legacyScheduleEvidence(DATASET, TASK_ID, 3, DATE, {original, undo}));
   auto redo = receipt(3, CommandOperation::REDO, task(DATE, 3), task(NEXT_DATE, 4), DUE_DATE, {}, original.id, CAPTURE);
   require(legacyScheduleEvidence(DATASET, TASK_ID, 4, NEXT_DATE, {original, undo, redo}) == surviving);
   auto secondUndo = receipt(4, CommandOperation::UNDO, task(NEXT_DATE, 4), task(DATE, 5), DUE_DATE, redo.id, {}, CAPTURE);
   require(!legacyScheduleEvidence(DATASET, TASK_ID, 5, DATE, {original, undo, redo, secondUndo}));

   auto nameEdit = receipt(5, CommandOperation::EDIT, scheduled, task(NEXT_DATE, 3), TITLE);
   require(legacyScheduleEvidence(DATASET, TASK_ID, 4, NEXT_DATE, {original, nameEdit}) == surviving);
   auto dateEdit = receipt(6, CommandOperation::EDIT, scheduled, task(OTHER_DATE, 3), DUE_DATE);
   require(!legacyScheduleEvidence(DATASET, TASK_ID, 3, OTHER_DATE, {original, dateEdit}));
   auto undoEdit = receipt(7, CommandOperation::UNDO, task(OTHER_DATE, 3), task(NEXT_DATE, 4), DUE_DATE, dateEdit.id);
   require(legacyScheduleEvidence(DATASET, TASK_ID, 4, NEXT_DATE, {original, dateEdit, undoEdit}) == surviving);
   auto redoEdit = receipt(8, CommandOperation::REDO, task(NEXT_DATE, 4), task(OTHER_DATE, 5), DUE_DATE, {}, dateEdit.id);
   require(!legacyScheduleEvidence(DATASET, TASK_ID, 5, OTHER_DATE, {original, dateEdit, undoEdit, redoEdit}));

   auto created = receipt(9, CommandOperation::CREATE, {}, from, DUE_DATE);
   auto undoCreate = receipt(10, CommandOperation::UNDO, from, task(DATE, 2), DUE_DATE, created.id);
   require(!legacyScheduleEvidence(DATASET, TASK_ID, 2, DATE, {created, undoCreate}));
   auto consumable = receipt(11, CommandOperation::DONE_TODAY, task(DATE, 1, TaskType::CONSUMABLE),
                             task({}, 2, TaskType::CONSUMABLE), DUE_DATE, {}, {}, CAPTURE);
   require(legacyScheduleEvidence(DATASET, TASK_ID, 2, {}, {consumable}) == surviving);
   require(!legacyScheduleEvidence(DATASET, TASK_ID, 1, DATE, {}));

   rejectsEvidence({original, original}, NEXT_DATE);
   rejectsEvidence({undo}, DATE);
   rejectsEvidence({original}, OTHER_DATE);
   auto missingCapture = original;
   missingCapture.snapshot.remove("scheduledOn");
   rejectsEvidence({missingCapture}, NEXT_DATE);
   auto wrongTarget = original;
   wrongTarget.snapshot["datasetId"] = TASK_ID;
   rejectsEvidence({wrongTarget}, NEXT_DATE);
   auto alteredDate = original;
   auto capture = alteredDate.snapshot["scheduledOn"].toObject();
   capture["date"] = "2024-04-20";
   alteredDate.snapshot["scheduledOn"] = capture;
   rejectsEvidence({alteredDate}, NEXT_DATE);
}

void guardsAndManifest() {
   const auto statements = MigrationRunner::migrationStatements(4);
   require(statements.size() == 11);
   require(statements[0].startsWith("ALTER TABLE Task\n") && statements[8].startsWith("ALTER TABLE LocalChange"));
   require(statements[9] == "RENAME TABLE TaskContext TO LegacyTaskContext");
   require(statements[10].contains("DROP COLUMN priority") && statements[10].contains("DROP COLUMN manualOrderKey"));
   require(MigrationRunner::tableNamesForVersion(3).contains("TaskContext"));
   require(!MigrationRunner::tableNamesForVersion(4).contains("TaskContext"));
   require(MigrationRunner::tableNamesForVersion(4).contains("LegacyTaskContext"));

   DatabaseConfig config{"127.0.0.1", 34140, "taskcompass_phase14_test", "taskcompass_phase14_migrate", "test"};
   config.validateIdentity("taskcompass_phase14_test", "taskcompass_phase14_migrate@127.0.0.1");
   config.port = 3306;
   try { config.validate(); }
   catch (const std::runtime_error &) { return; }
   require(false);
}

}

int main() {
   try {
      schedulingEvidence();
      guardsAndManifest();
   } catch (const std::exception &error) {
      std::cerr << error.what() << '\n';
      return 1;
   }
}

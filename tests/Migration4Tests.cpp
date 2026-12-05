// SPDX-License-Identifier: GPL-3.0-or-later
#include "application/WorkspaceRepository.h"
#include "infrastructure/storage/DatabaseConfig.h"
#include "infrastructure/storage/Migration4Source.h"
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
const WorkDay CAPTURE{"2024-04-21", "America/Denver", 1713735000000};

void require(bool valid, std::source_location location = std::source_location::current()) {
   if (!valid) { throw std::runtime_error("Migration 004 expectation failed at line " + std::to_string(location.line())); }
}

Task task(std::optional<std::string> dueDate, int revision, TaskType type) {
   Task value;
   value.id = TASK_ID.toStdString();
   value.datasetId = DATASET.toStdString();
   value.localRevision = revision;
   value.type = type;
   value.dueDate = std::move(dueDate);
   return value;
}

Schema3TaskReceipt receipt(const Task &before, const Task &after, std::optional<WorkDay> captured) {
   const QString id("48b7a384-069a-4f7c-89c8-000000000001");
   WorkspaceReceipt value;
   value.id = id.toStdString();
   value.operationId = id.toStdString();
   value.operation = CommandOperation::DONE_TODAY;
   value.before = before;
   value.after = after;
   value.changedFields = DUE_DATE;
   value.scheduledOn = std::move(captured);
   return {id, DATASET, TASK_ID, commandTypeName(value.operation), after.localRevision, {}, {},
           encodeReceiptSnapshot(value, false, 3).toUtf8()};
}

Schema3TaskChange matchingChange(const Schema3TaskReceipt &audit) {
   return {audit.id, audit.datasetId, audit.taskId, audit.revision, 3, audit.payload};
}

void rejectsReceipt(const Schema3TaskReceipt &audit, const Schema3TaskChange &change, qint64 taskRevision) {
   try { validateSchema3TaskReceipt(audit, change, taskRevision); }
   catch (const std::runtime_error &) { return; }
   require(false);
}

void persistedDatePolicy() {
   const auto repeatable = task("2024-04-22", 2, TaskType::REPEATABLE);
   const auto consumable = task({}, 2, TaskType::CONSUMABLE);
   const auto state = [](const Task &source) {
      return initialSchema4AllocationStatus(source.status == TaskStatus::COMPLETED,
                                            source.deletedAt.has_value(), source.dueDate.has_value());
   };
   const auto repeatBefore = task("2024-04-21", 1, TaskType::REPEATABLE);
   for (const auto &capture : {std::optional<WorkDay>{}, std::optional{CAPTURE}}) {
      const auto audit = receipt(repeatBefore, repeatable, capture);
      validateSchema3TaskReceipt(audit, matchingChange(audit), repeatable.localRevision);
      require(state(repeatable) == AllocationStatus::ALLOCATED && repeatable.dueDate == "2024-04-22");
   }
   const auto kathmandu = task("2024-04-23", 2, TaskType::REPEATABLE);
   const auto crossZone = receipt(repeatable, kathmandu, WorkDay{"2024-04-22", "Asia/Kathmandu", 1713736800000});
   validateSchema3TaskReceipt(crossZone, matchingChange(crossZone), kathmandu.localRevision);
   require(state(kathmandu) == AllocationStatus::ALLOCATED && kathmandu.dueDate == "2024-04-23");
   const auto clear = receipt(task("2024-04-21", 1, TaskType::CONSUMABLE), consumable, CAPTURE);
   validateSchema3TaskReceipt(clear, matchingChange(clear), consumable.localRevision);
   require(state(consumable) == AllocationStatus::UNALLOCATED && !consumable.dueDate);
   // A task with no audit history, including a legacy no-op, has the same policy.
   require(state(task("2024-04-22", 1, TaskType::REPEATABLE)) == AllocationStatus::ALLOCATED);
   require(state(task("2024-04-22", 1, TaskType::CONSUMABLE)) == AllocationStatus::ALLOCATED);
   require(state(task({}, 1, TaskType::REPEATABLE)) == AllocationStatus::UNALLOCATED);
   require(state(task({}, 1, TaskType::CONSUMABLE)) == AllocationStatus::UNALLOCATED);
   require(initialSchema4AllocationStatus(false, true, true) == AllocationStatus::UNALLOCATED);
   require(initialSchema4AllocationStatus(true, false, true) == AllocationStatus::SATISFIED);
   require(initialSchema4AllocationStatus(true, true, false) == AllocationStatus::SATISFIED);
}

void receiptIntegrity() {
   const auto audit = receipt(task("2024-04-21", 1, TaskType::REPEATABLE),
                              task("2024-04-22", 2, TaskType::REPEATABLE), CAPTURE);
   // A later edit may retain its own due date. The older receipt remains valid.
   validateSchema3TaskReceipt(audit, matchingChange(audit), 3);
   auto change = matchingChange(audit);
   change.payload = "{}";
   rejectsReceipt(audit, change, 3);
   rejectsReceipt(audit, {}, 3);
   rejectsReceipt(audit, matchingChange(audit), 1);

   auto malformed = audit;
   auto object = QJsonDocument::fromJson(audit.payload).object();
   object["datasetId"] = TASK_ID;
   malformed.payload = QJsonDocument(object).toJson(QJsonDocument::Compact);
   rejectsReceipt(malformed, matchingChange(malformed), 2);
   object = QJsonDocument::fromJson(audit.payload).object();
   object["scheduledOn"] = QJsonObject{{"date", "bad"}};
   malformed.payload = QJsonDocument(object).toJson(QJsonDocument::Compact);
   rejectsReceipt(malformed, matchingChange(malformed), 2);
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
      persistedDatePolicy();
      receiptIntegrity();
      guardsAndManifest();
   } catch (const std::exception &error) {
      std::cerr << error.what() << '\n';
      return 1;
   }
}

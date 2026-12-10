// SPDX-License-Identifier: GPL-3.0-or-later
#include "application/AllocationCommand.h"
#include "application/CommandService.h"
#include "application/TaskCommand.h"
#include "infrastructure/storage/DatabaseConnection.h"
#include "infrastructure/storage/MariaDbWorkspaceRepository.h"
#include "infrastructure/storage/MigrationRunner.h"

#include <QCoreApplication>
#include <QDateTime>
#include <QDir>
#include <QProcessEnvironment>
#include <QSqlQuery>
#include <QUuid>
#include <algorithm>
#include <iostream>
#include <stdexcept>
#include <string_view>

using namespace taskcompass;
namespace {
void require(bool condition, const char *message) {
   if (!condition) { throw std::runtime_error(message); }
}
std::string uuid() { return QUuid::createUuid().toString(QUuid::WithoutBraces).toStdString(); }
int count(QSqlDatabase database, const QString &table) {
   QSqlQuery query(database);
   require(query.exec("SELECT COUNT(*) FROM " + table) && query.next(), "Cannot capture fixture row counts.");
   return query.value(0).toInt();
}
void identity(QSqlDatabase database) {
   const auto environment = QProcessEnvironment::systemEnvironment();
   bool validPort = false;
   const auto expectedPort = environment.value("TASKCOMPASS_PHASE14_EXPECTED_PORT").toInt(&validPort);
   const auto expectedData = QDir::cleanPath(QDir::fromNativeSeparators(
      environment.value("TASKCOMPASS_PHASE14_EXPECTED_DATADIR")));
   const auto versionPrefix = environment.value("TASKCOMPASS_PHASE14_EXPECTED_SERVER_PREFIX");
   require(validPort && (expectedPort == 34142 || expectedPort == 34152)
           && !expectedData.isEmpty() && !versionPrefix.isEmpty(),
           "Explicit isolated fixture port, datadir and server version are required.");
   QSqlQuery query(database);
   require(query.exec("SELECT DATABASE(),CURRENT_USER(),@@port,@@datadir,VERSION(),@@foreign_key_checks,"
                      "@@check_constraint_checks,@@sql_mode") && query.next(),
           "Cannot identify isolated fixture server.");
   const auto actualData = QDir::cleanPath(QDir::fromNativeSeparators(query.value(3).toString()));
   require(query.value(0).toString() == "taskcompass_phase14_test"
           && query.value(1).toString() == "taskcompass_phase14_migrate@127.0.0.1"
           && query.value(2).toInt() == expectedPort && actualData == expectedData
           && query.value(4).toString().startsWith(versionPrefix)
           && query.value(5).toInt() == 1 && query.value(6).toInt() == 1
           && query.value(7).toString().contains("STRICT_ALL_TABLES"),
           "Fixture identity, MariaDB version or enforcement settings differ; stopped before writes.");
}
Allocation allocationFrom(const WorkspaceReceipt &receipt) {
   for (const auto &patch : receipt.patches) {
      if (const auto *allocation = std::get_if<Allocation>(&patch.after)) { return *allocation; }
   }
   throw std::runtime_error("Expected allocation patch is missing.");
}
Task taskFrom(const WorkspaceReceipt &receipt) {
   const auto *task = std::get_if<Task>(&receipt.after);
   require(task != nullptr, "Expected Task receipt is missing.");
   return *task;
}
}

int main(int argc, char **argv) {
   QCoreApplication application(argc, argv);
   try {
      const auto environment = QProcessEnvironment::systemEnvironment();
      const auto runId = environment.value("TASKCOMPASS_PHASE14_STAGE_E_RUN_ID").toStdString();
      require(!runId.empty() && runId.size() <= 64, "A recorded unique Stage E operation identity is required.");
      const auto config = DatabaseConfig::fromPhase14Environment();
      require(config.user == "taskcompass_phase14_migrate", "The existing scoped migrator identity is required.");
      DatabaseConnection connection(config);
      auto &database = connection.database();
      identity(database);
      MigrationRunner migrations(database);
      const auto dataset = migrations.verify(4);
      const auto markerTitle = "Stage E lifecycle probe " + runId;
      QSqlQuery prior(database);
      prior.prepare("SELECT COUNT(*) FROM Task WHERE datasetId=? AND title=?");
      prior.addBindValue(QString::fromStdString(dataset));
      prior.addBindValue(QString::fromStdString(markerTitle));
      require(prior.exec() && prior.next() && prior.value(0).toInt() == 0,
              "This Stage E run marker already exists. Inspect evidence and persisted rows; do not replay.");
      prior.finish();

      const auto tasksBefore = count(database, "Task");
      const auto allocationsBefore = count(database, "Allocation");
      const auto workBefore = count(database, "WorkEntry");
      const auto commandsBefore = count(database, "CommandRecord");
      const auto changesBefore = count(database, "LocalChange");
      Timestamp timestamp = QDateTime::currentMSecsSinceEpoch();
      const auto clock = [&]() { return ++timestamp; };

      bool rollbackCaught = false;
      try {
         MariaDbWorkspaceRepository interrupted(database, dataset, [](int step) {
            if (step == 0) { throw std::runtime_error("Expected Stage E injected interruption after Task write."); }
         });
         CommandService interruptedCommands(interrupted, dataset, clock, uuid);
         interruptedCommands.execute(TaskCommand{TaskOperation::CREATE, {}, 0,
                                                  "Stage E rollback " + runId, {}});
      } catch (const std::runtime_error &error) {
         rollbackCaught = std::string_view(error.what()) ==
            "Expected Stage E injected interruption after Task write.";
      }
      require(rollbackCaught && count(database, "Task") == tasksBefore
              && count(database, "Allocation") == allocationsBefore
              && count(database, "WorkEntry") == workBefore
              && count(database, "CommandRecord") == commandsBefore
              && count(database, "LocalChange") == changesBefore,
              "Injected Task/Allocation/audit/outbox failure did not roll back completely.");

      MariaDbWorkspaceRepository repository(database, dataset);
      CommandService service(repository, dataset, clock, uuid);
      TaskCommand createConsumable{TaskOperation::CREATE, {}, 0, markerTitle, {}};
      createConsumable.typeChange = TaskType::CONSUMABLE;
      const auto createdConsumable = service.execute(createConsumable);
      const auto consumable = taskFrom(createdConsumable);
      auto current = repository.read();
      auto initial = std::ranges::find_if(current.allocations, [&](const Allocation &value) {
         return value.taskId == consumable.id && !value.deletedAt && isOngoing(value);
      });
      require(initial != current.allocations.end(), "New consumable Task has no initial ongoing allocation.");
      const auto today = utcWorkDay(QDateTime::currentMSecsSinceEpoch());
      AllocationCommand schedule;
      schedule.operation = AllocationOperation::SCHEDULE;
      schedule.allocationId = initial->id;
      schedule.expectedRevision = initial->localRevision;
      schedule.scheduledDate = today.date;
      const auto scheduled = service.execute(schedule);
      const auto scheduledAllocation = std::get<Allocation>(scheduled.after);
      AllocationCommand reschedule;
      reschedule.operation = AllocationOperation::RESCHEDULE;
      reschedule.allocationId = scheduledAllocation.id;
      reschedule.expectedRevision = scheduledAllocation.localRevision;
      reschedule.scheduledDate = nextDailyDate(today.date);
      const auto moved = service.execute(reschedule);
      const auto successor = allocationFrom(moved);
      require(std::get<Allocation>(moved.after).status == AllocationStatus::RESCHEDULED
              && successor.status == AllocationStatus::ALLOCATED
              && successor.replacesAllocationId == scheduledAllocation.id,
              "Reschedule did not preserve source history and link its successor.");
      service.undo();
      service.redo();

      AllocationCommand cancel;
      cancel.operation = AllocationOperation::CANCEL;
      cancel.allocationId = successor.id;
      cancel.expectedRevision = successor.localRevision;
      const auto cancelled = service.execute(cancel);
      require(std::get<Allocation>(cancelled.after).status == AllocationStatus::CANCELLED,
              "Cancellation did not preserve a resolved allocation state.");
      const auto cancellationSuccessor = allocationFrom(cancelled);
      require(cancellationSuccessor.status == AllocationStatus::UNALLOCATED,
              "Final cancellation did not preserve an outstanding Unallocated successor.");

      current = repository.read();
      const auto activeConsumable = std::ranges::find(current.tasks, consumable.id, &Task::id);
      require(activeConsumable != current.tasks.end(), "Consumable Task disappeared before completion.");
      TaskCommand complete{TaskOperation::COMPLETE, consumable.id, activeConsumable->localRevision, {}, {}};
      complete.workDay = today;
      complete.allocationId = cancellationSuccessor.id;
      const auto completed = service.execute(complete);
      require(taskFrom(completed).status == TaskStatus::COMPLETED,
              "Consumable completion did not update Task state.");
      service.undo();
      service.redo();
      current = repository.read();
      const auto completedTask = std::ranges::find(current.tasks, consumable.id, &Task::id);
      TaskCommand reopen{TaskOperation::REOPEN, consumable.id, completedTask->localRevision, {}, {}};
      const auto reopened = service.execute(reopen);
      require(taskFrom(reopened).status == TaskStatus::ACTIVE
              && std::ranges::any_of(reopened.patches, [](const WorkspacePatch &patch) {
                 const auto *allocation = std::get_if<Allocation>(&patch.after);
                 return allocation && allocation->status == AllocationStatus::UNALLOCATED;
              }), "Reopen did not create a distinct Unallocated allocation.");
      service.undo();
      service.redo();

      TaskCommand createRepeatable{TaskOperation::CREATE, {}, 0, markerTitle + " repeatable", {}};
      createRepeatable.typeChange = TaskType::REPEATABLE;
      const auto createdRepeatable = service.execute(createRepeatable);
      const auto repeatable = taskFrom(createdRepeatable);
      current = repository.read();
      auto repeatableAllocation = std::ranges::find_if(current.allocations, [&](const Allocation &value) {
         return value.taskId == repeatable.id && !value.deletedAt && isOngoing(value);
      });
      const auto closed = service.execute(DoneForNowCommand{repeatableAllocation->id,
                                                             repeatableAllocation->localRevision, today, {}});
      require(std::get<Allocation>(closed.after).status == AllocationStatus::SATISFIED
              && std::ranges::any_of(closed.patches, [](const WorkspacePatch &patch) {
                 const auto *allocation = std::get_if<Allocation>(&patch.after);
                 return allocation && allocation->status == AllocationStatus::UNALLOCATED;
              }), "Repeatable Done for Now did not retain a new outstanding allocation.");
      service.undo();
      service.redo();

      const auto finalSnapshot = repository.read();
      const auto taskRows = std::ranges::count_if(finalSnapshot.tasks, [&](const Task &task) {
         return task.id == consumable.id || task.id == repeatable.id;
      });
      require(taskRows == 2 && count(database, "Task") == tasksBefore + 2,
              "Stage E lifecycle probe created an unexpected Task count.");
      require(count(database, "Allocation") == allocationsBefore + 6,
              "Stage E lifecycle probe created an unexpected Allocation count.");
      require(count(database, "WorkEntry") == workBefore + 2
              && count(database, "CommandRecord") == commandsBefore + 16
              && count(database, "LocalChange") == changesBefore + 16,
              "Stage E lifecycle probe created an unexpected WorkEntry/audit/outbox count.");
      require(finalSnapshot.workEntries.size() >= static_cast<std::size_t>(workBefore + 2),
              "Done for Now/completion did not persist linked work history.");
      require(std::ranges::any_of(finalSnapshot.workEntries, [&](const WorkEntry &entry) {
         return entry.taskId == repeatable.id && entry.kind == WorkKind::CLOSURE && entry.allocationId.has_value();
      }) && std::ranges::any_of(finalSnapshot.workEntries, [&](const WorkEntry &entry) {
         return entry.taskId == consumable.id && entry.kind == WorkKind::COMPLETION && entry.allocationId.has_value();
      }), "Lifecycle work entries are not linked to their source allocations.");
      std::cout << "PASS: schema 4 lifecycle probe; rollback, repeatable Done for Now, reschedule, "
                   "cancellation, completion, reopen and undo/redo. runId=" << runId
                << " Tasks=2 Allocations=6 WorkEntry=2 CommandRecord=16 LocalChange=16.\n";
      return 0;
   } catch (const std::exception &error) {
      std::cerr << "STOP: " << error.what() << '\n';
      return 1;
   }
}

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
#include <map>
#include <fstream>
#include <stdexcept>
#include <string_view>

using namespace taskcompass;
namespace {
void progress(std::string_view operation, std::string_view state) {
   const auto path = QProcessEnvironment::systemEnvironment().value(
      "TASKCOMPASS_PHASE14_STAGE_E_PROGRESS_FILE");
   if (path.isEmpty()) { return; }
   std::ofstream stream(path.toStdString(), std::ios::app);
   if (!stream) {
      std::cerr << "NOTICE: cannot write Stage E lifecycle progress evidence.\n" << std::flush;
      return;
   }
   stream << operation << ": " << state << '\n';
   stream.flush();
   if (!stream) { std::cerr << "NOTICE: cannot flush Stage E lifecycle progress evidence.\n" << std::flush; }
}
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
void continueAfterDailyReceiptFailure(QSqlDatabase database, const std::string &dataset,
                                      const std::string &runId) {
   const auto markerTitle = "Stage E lifecycle probe " + runId;
   const auto tasksBefore = count(database, "Task");
   const auto allocationsBefore = count(database, "Allocation");
   const auto workBefore = count(database, "WorkEntry");
   const auto commandsBefore = count(database, "CommandRecord");
   const auto changesBefore = count(database, "LocalChange");
   Timestamp timestamp = QDateTime::currentMSecsSinceEpoch();
   const auto clock = [&]() { return ++timestamp; };

   MariaDbWorkspaceRepository repository(database, dataset);
   CommandService service(repository, dataset, clock, uuid);
   auto current = repository.read();
   const auto consumable = std::ranges::find_if(current.tasks, [&](const Task &task) {
      return task.title == markerTitle && !task.deletedAt;
   });
   require(consumable != current.tasks.end(),
           "Preserved lifecycle Task was not found using the original operation identity.");
   require(consumable->type == TaskType::CONSUMABLE
           && (consumable->status == TaskStatus::ACTIVE || consumable->status == TaskStatus::COMPLETED),
           "Preserved lifecycle Task has an unexpected type or status; expected active/completed consumable.");
   const auto consumableId = consumable->id;
   std::vector<const Allocation *> allocations;
   for (const auto &allocation : current.allocations) {
      if (allocation.taskId == consumableId && !allocation.deletedAt) { allocations.push_back(&allocation); }
   }
   require(allocations.size() == 3, "Preserved partial lifecycle allocation history is unexpected.");
   const auto rescheduled = std::ranges::find(allocations, AllocationStatus::RESCHEDULED,
                                               [](const Allocation *value) { return value->status; });
   const auto cancelled = std::ranges::find(allocations, AllocationStatus::CANCELLED,
                                             [](const Allocation *value) { return value->status; });
   require(rescheduled != allocations.end() && cancelled != allocations.end()
           && (*cancelled)->replacesAllocationId == (*rescheduled)->id,
           "Preserved partial lifecycle allocation history is unexpected.");
   const auto unallocated = std::ranges::find(allocations, AllocationStatus::UNALLOCATED,
                                               [](const Allocation *value) { return value->status; });
   if (consumable->status == TaskStatus::ACTIVE) {
      require(unallocated != allocations.end()
              && (*unallocated)->replacesAllocationId == (*cancelled)->id,
              "Preserved active lifecycle allocation chain is unexpected.");
   } else {
      require(unallocated == allocations.end(),
              "Preserved completed lifecycle Task still has an Unallocated row.");
   }

   const auto today = utcWorkDay(QDateTime::currentMSecsSinceEpoch());
   if (consumable->status == TaskStatus::ACTIVE) {
      require(std::ranges::none_of(current.workEntries, [&](const WorkEntry &entry) {
         return entry.taskId == consumableId;
      }), "Preserved partial Task unexpectedly already has daily work entries.");
      TaskCommand complete{TaskOperation::COMPLETE, consumableId, consumable->localRevision, {}, {}};
      complete.workDay = today;
      complete.allocationId = (*unallocated)->id;
      progress("consumable completion", "begin");
      const auto completed = service.execute(complete);
      progress("consumable completion", "complete");
      require(taskFrom(completed).status == TaskStatus::COMPLETED,
              "Consumable completion did not update Task state.");
      progress("completion undo", "begin"); service.undo(); progress("completion undo", "complete");
      progress("completion redo", "begin"); service.redo(); progress("completion redo", "complete");
   } else {
      require(allocations.size() == 3,
              "Preserved post-completion Task or allocation state is unexpected.");
      const auto completion = std::ranges::find(allocations, AllocationStatus::SATISFIED,
                                                  [](const Allocation *value) { return value->status; });
      require(completion != allocations.end() && (*completion)->replacesAllocationId == (*cancelled)->id,
              "Preserved completion allocation link is unexpected.");
      const auto completionEntries = std::ranges::count_if(current.workEntries, [&](const WorkEntry &entry) {
         return entry.taskId == consumableId;
      });
      require(completionEntries == 1 && std::ranges::any_of(current.workEntries, [&](const WorkEntry &entry) {
         return entry.taskId == consumableId && entry.kind == WorkKind::COMPLETION
                && entry.allocationId == (*completion)->id && !entry.voidedAt;
      }), "Preserved completion receipt is missing, voided or linked to a different allocation.");
      QSqlQuery commands(database);
      commands.prepare("SELECT commandType,COUNT(*) FROM CommandRecord WHERE datasetId=? AND taskId=? "
                       "GROUP BY commandType ORDER BY commandType");
      commands.addBindValue(QString::fromStdString(dataset));
      commands.addBindValue(QString::fromStdString(consumableId));
      require(commands.exec(), "Cannot verify preserved completion command history.");
      std::map<std::string, int> commandCounts;
      while (commands.next()) {
         commandCounts.emplace(commands.value(0).toString().toStdString(), commands.value(1).toInt());
      }
      // Allocation-target command rows have taskId=NULL in schema 4; this
      // query counts only Task-target history for this Task.
      require(commandCounts == std::map<std::string, int>{{"complete", 1}, {"create", 1},
                                                          {"redo", 1}, {"undo", 1}},
              "Preserved completion command history is unexpected.");
   }

   current = repository.read();
   const auto completedTask = std::ranges::find(current.tasks, consumableId, &Task::id);
   require(completedTask != current.tasks.end(),
           "Preserved lifecycle Task disappeared before reopening.");
   require(completedTask->status == TaskStatus::COMPLETED,
           "Preserved lifecycle Task status is not completed before reopening.");
   TaskCommand reopen{TaskOperation::REOPEN, consumableId, completedTask->localRevision, {}, {}};
   progress("consumable reopen", "begin");
   const auto reopened = service.execute(reopen);
   progress("consumable reopen", "complete");
   require(taskFrom(reopened).status == TaskStatus::ACTIVE
           && std::ranges::any_of(reopened.patches, [](const WorkspacePatch &patch) {
              const auto *allocation = std::get_if<Allocation>(&patch.after);
              return allocation && allocation->status == AllocationStatus::UNALLOCATED;
           }), "Reopen did not create a distinct Unallocated allocation.");
   progress("reopen undo", "begin"); service.undo(); progress("reopen undo", "complete");
   progress("reopen redo", "begin"); service.redo(); progress("reopen redo", "complete");

   TaskCommand createRepeatable{TaskOperation::CREATE, {}, 0, markerTitle + " repeatable", {}};
   createRepeatable.typeChange = TaskType::REPEATABLE;
   progress("repeatable task creation", "begin");
   const auto createdRepeatable = service.execute(createRepeatable);
   progress("repeatable task creation", "complete");
   const auto repeatable = taskFrom(createdRepeatable);
   current = repository.read();
   const auto repeatableAllocation = std::ranges::find_if(current.allocations, [&](const Allocation &value) {
      return value.taskId == repeatable.id && !value.deletedAt && isOngoing(value);
   });
   require(repeatableAllocation != current.allocations.end(), "Repeatable Task has no outstanding allocation.");
   progress("repeatable Done for Now", "begin");
   const auto closed = service.execute(DoneForNowCommand{repeatableAllocation->id,
                                                          repeatableAllocation->localRevision, today, {}});
   progress("repeatable Done for Now", "complete");
   require(std::get<Allocation>(closed.after).status == AllocationStatus::SATISFIED
           && std::ranges::any_of(closed.patches, [](const WorkspacePatch &patch) {
              const auto *allocation = std::get_if<Allocation>(&patch.after);
              return allocation && allocation->status == AllocationStatus::UNALLOCATED;
           }), "Repeatable Done for Now did not retain a new outstanding allocation.");
   progress("Done for Now undo", "begin"); service.undo(); progress("Done for Now undo", "complete");
   progress("Done for Now redo", "begin"); service.redo(); progress("Done for Now redo", "complete");

   const auto finalSnapshot = repository.read();
   require(count(database, "Task") == tasksBefore + 1
           && count(database, "Allocation") == allocationsBefore + 3
           && count(database, "WorkEntry") == workBefore + 2
           && count(database, "CommandRecord") == commandsBefore + 10
           && count(database, "LocalChange") == changesBefore + 10,
           "Continuation created unexpected Task/Allocation/work/audit/outbox row counts.");
   require(std::ranges::any_of(finalSnapshot.workEntries, [&](const WorkEntry &entry) {
      return entry.taskId == consumableId && entry.kind == WorkKind::COMPLETION && entry.allocationId.has_value();
   }) && std::ranges::any_of(finalSnapshot.workEntries, [&](const WorkEntry &entry) {
      return entry.taskId == repeatable.id && entry.kind == WorkKind::CLOSURE && entry.allocationId.has_value();
   }), "Continuation work entries are not linked to their source allocations.");
}

void continueAfterDoneForNowTimestampFailure(QSqlDatabase database, const std::string &dataset,
                                               const std::string &runId) {
   const auto markerTitle = "Stage E lifecycle probe " + runId;
   const auto tasksBefore = count(database, "Task");
   const auto allocationsBefore = count(database, "Allocation");
   const auto workBefore = count(database, "WorkEntry");
   const auto commandsBefore = count(database, "CommandRecord");
   const auto changesBefore = count(database, "LocalChange");
   Timestamp timestamp = QDateTime::currentMSecsSinceEpoch();
   const auto clock = [&]() { return ++timestamp; };
   MariaDbWorkspaceRepository repository(database, dataset);
   CommandService service(repository, dataset, clock, uuid);
   const auto current = repository.read();
   const auto repeatable = std::ranges::find_if(current.tasks, [&](const Task &task) {
      return task.title == markerTitle + " repeatable" && !task.deletedAt;
   });
   require(repeatable != current.tasks.end() && repeatable->type == TaskType::REPEATABLE
           && repeatable->status == TaskStatus::ACTIVE,
           "Preserved repeatable Task is missing or has an unexpected state.");
   std::vector<const Allocation *> allocations;
   for (const auto &allocation : current.allocations) {
      if (allocation.taskId == repeatable->id && !allocation.deletedAt) { allocations.push_back(&allocation); }
   }
   require(allocations.size() == 1 && allocations.front()->status == AllocationStatus::UNALLOCATED,
           "Preserved repeatable Task allocation state is unexpected.");
   const auto today = utcWorkDay(QDateTime::currentMSecsSinceEpoch());
   progress("repeatable Done for Now", "begin");
   const auto closed = service.execute(DoneForNowCommand{allocations.front()->id,
                                                          allocations.front()->localRevision, today, {}});
   progress("repeatable Done for Now", "complete");
   require(std::get<Allocation>(closed.after).status == AllocationStatus::SATISFIED
           && std::ranges::any_of(closed.patches, [](const WorkspacePatch &patch) {
              const auto *allocation = std::get_if<Allocation>(&patch.after);
              return allocation && allocation->status == AllocationStatus::UNALLOCATED;
           }), "Repeatable Done for Now did not retain its successor allocation.");
   progress("Done for Now undo", "begin"); service.undo(); progress("Done for Now undo", "complete");
   progress("Done for Now redo", "begin"); service.redo(); progress("Done for Now redo", "complete");
   const auto finalSnapshot = repository.read();
   require(count(database, "Task") == tasksBefore
           && count(database, "Allocation") == allocationsBefore + 1
           && count(database, "WorkEntry") == workBefore + 1
           && count(database, "CommandRecord") == commandsBefore + 3
           && count(database, "LocalChange") == changesBefore + 3,
           "Done for Now continuation created unexpected allocation/work/audit/outbox rows.");
   require(std::ranges::any_of(finalSnapshot.workEntries, [&](const WorkEntry &entry) {
      return entry.taskId == repeatable->id && entry.kind == WorkKind::CLOSURE
             && entry.allocationId == allocations.front()->id && !entry.voidedAt;
   }), "Done for Now continuation did not preserve its linked active work entry.");
}

void continueAfterDoneForNowUndoConflict(QSqlDatabase database, const std::string &dataset,
                                          const std::string &runId) {
   const auto markerTitle = "Stage E lifecycle probe " + runId;
   const auto tasksBefore = count(database, "Task");
   const auto allocationsBefore = count(database, "Allocation");
   const auto workBefore = count(database, "WorkEntry");
   const auto commandsBefore = count(database, "CommandRecord");
   const auto changesBefore = count(database, "LocalChange");
   Timestamp timestamp = QDateTime::currentMSecsSinceEpoch();
   const auto clock = [&]() { return ++timestamp; };
   MariaDbWorkspaceRepository repository(database, dataset);
   CommandService service(repository, dataset, clock, uuid);
   const auto current = repository.read();
   const auto repeatable = std::ranges::find_if(current.tasks, [&](const Task &task) {
      return task.title == markerTitle + " repeatable" && !task.deletedAt;
   });
   require(repeatable != current.tasks.end() && repeatable->type == TaskType::REPEATABLE
           && repeatable->status == TaskStatus::ACTIVE,
           "Preserved repeatable Task is missing or has an unexpected state.");
   std::vector<const Allocation *> allocations;
   for (const auto &allocation : current.allocations) {
      if (allocation.taskId == repeatable->id && !allocation.deletedAt) { allocations.push_back(&allocation); }
   }
   const auto satisfied = std::ranges::find(allocations, AllocationStatus::SATISFIED,
                                              [](const Allocation *value) { return value->status; });
   const auto ongoing = std::ranges::find_if(allocations, [](const Allocation *value) {
      return isOngoing(*value);
   });
   require(allocations.size() == 2 && satisfied != allocations.end() && ongoing != allocations.end()
           && (*satisfied)->id != (*ongoing)->id,
           "Preserved Done for Now and Unallocated successor state is unexpected.");
   const auto closures = std::ranges::count_if(current.workEntries, [&](const WorkEntry &entry) {
      return entry.taskId == repeatable->id && entry.kind == WorkKind::CLOSURE && !entry.voidedAt;
   });
   require(closures == 1, "Preserved Done for Now closure receipt state is unexpected.");
   const auto today = utcWorkDay(QDateTime::currentMSecsSinceEpoch());
   progress("repeatable Done for Now continuation", "begin");
   const auto closed = service.execute(DoneForNowCommand{(*ongoing)->id, (*ongoing)->localRevision, today, {}});
   progress("repeatable Done for Now continuation", "complete");
   require(std::get<Allocation>(closed.after).status == AllocationStatus::SATISFIED,
           "Continuation Done for Now did not resolve its existing Unallocated row.");
   progress("Done for Now continuation undo", "begin"); service.undo();
   progress("Done for Now continuation undo", "complete");
   progress("Done for Now continuation redo", "begin"); service.redo();
   progress("Done for Now continuation redo", "complete");
   const auto finalSnapshot = repository.read();
   require(count(database, "Task") == tasksBefore
           && count(database, "Allocation") == allocationsBefore + 1
           && count(database, "WorkEntry") == workBefore + 3
           && count(database, "CommandRecord") == commandsBefore + 3
           && count(database, "LocalChange") == changesBefore + 3,
           "Continuation Done for Now/undo/redo created unexpected rows.");
   require(std::ranges::count_if(finalSnapshot.workEntries, [&](const WorkEntry &entry) {
      return entry.taskId == repeatable->id && entry.kind == WorkKind::CLOSURE && !entry.voidedAt;
   }) == 2, "Continuation redo did not restore both active Done for Now closures.");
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
      if (environment.value("TASKCOMPASS_PHASE14_STAGE_E_CONTINUE_DONE_FOR_NOW_UNDO_CONFLICT") == "1") {
         continueAfterDoneForNowUndoConflict(database, dataset, runId);
         std::cout << "PASS: Stage E continuation verified a new repeatable Done for Now operation and undo/redo.\\n";
         return 0;
      }
      if (environment.value("TASKCOMPASS_PHASE14_STAGE_E_CONTINUE_DONE_FOR_NOW_TIMESTAMP") == "1") {
         continueAfterDoneForNowTimestampFailure(database, dataset, runId);
         std::cout << "PASS: Stage E continuation completed repeatable Done for Now and undo/redo.\\n";
         return 0;
      }
      if (environment.value("TASKCOMPASS_PHASE14_STAGE_E_CONTINUE_DAILY_RECEIPT") == "1"
          || environment.value("TASKCOMPASS_PHASE14_STAGE_E_CONTINUE_COMPLETION_REDO") == "1") {
         continueAfterDailyReceiptFailure(database, dataset,
            environment.value("TASKCOMPASS_PHASE14_STAGE_E_RUN_ID").toStdString());
         std::cout << "PASS: Stage E continuation completed schema 4 completion/reopen and repeatable Done for Now.\n";
         return 0;
      }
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
         progress("injected transaction rollback", "begin");
         MariaDbWorkspaceRepository interrupted(database, dataset, [](int step) {
            if (step == 1) { throw std::runtime_error("Expected Stage E injected interruption after Task and CommandRecord writes."); }
         });
         CommandService interruptedCommands(interrupted, dataset, clock, uuid);
         interruptedCommands.execute(TaskCommand{TaskOperation::CREATE, {}, 0,
                                                  "Stage E rollback " + runId, {}});
      } catch (const std::runtime_error &error) {
         rollbackCaught = std::string_view(error.what()) ==
            "Expected Stage E injected interruption after Task and CommandRecord writes.";
      }
      require(rollbackCaught && count(database, "Task") == tasksBefore
              && count(database, "Allocation") == allocationsBefore
              && count(database, "WorkEntry") == workBefore
              && count(database, "CommandRecord") == commandsBefore
              && count(database, "LocalChange") == changesBefore,
              "Injected Task/Allocation/audit/outbox failure did not roll back completely.");
      progress("injected transaction rollback", "complete");

      MariaDbWorkspaceRepository repository(database, dataset);
      CommandService service(repository, dataset, clock, uuid);
      TaskCommand createConsumable{TaskOperation::CREATE, {}, 0, markerTitle, {}};
      createConsumable.typeChange = TaskType::CONSUMABLE;
      progress("consumable task creation", "begin");
      const auto createdConsumable = service.execute(createConsumable);
      progress("consumable task creation", "complete");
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
      progress("consumable schedule", "begin");
      const auto scheduled = service.execute(schedule);
      progress("consumable schedule", "complete");
      const auto scheduledAllocation = std::get<Allocation>(scheduled.after);
      AllocationCommand reschedule;
      reschedule.operation = AllocationOperation::RESCHEDULE;
      reschedule.allocationId = scheduledAllocation.id;
      reschedule.expectedRevision = scheduledAllocation.localRevision;
      reschedule.scheduledDate = nextDailyDate(today.date);
      progress("consumable reschedule", "begin");
      const auto moved = service.execute(reschedule);
      progress("consumable reschedule", "complete");
      const auto successor = allocationFrom(moved);
      require(std::get<Allocation>(moved.after).status == AllocationStatus::RESCHEDULED
              && successor.status == AllocationStatus::ALLOCATED
              && successor.replacesAllocationId == scheduledAllocation.id,
              "Reschedule did not preserve source history and link its successor.");
      progress("reschedule undo", "begin"); service.undo(); progress("reschedule undo", "complete");
      progress("reschedule redo", "begin"); service.redo(); progress("reschedule redo", "complete");

      current = repository.read();
      const auto currentSuccessor = std::ranges::find(current.allocations, successor.id, &Allocation::id);
      require(currentSuccessor != current.allocations.end()
              && currentSuccessor->status == AllocationStatus::ALLOCATED,
              "Redo did not restore the rescheduled allocation before cancellation.");

      AllocationCommand cancel;
      cancel.operation = AllocationOperation::CANCEL;
      cancel.allocationId = currentSuccessor->id;
      cancel.expectedRevision = currentSuccessor->localRevision;
      progress("consumable cancellation", "begin");
      const auto cancelled = service.execute(cancel);
      progress("consumable cancellation", "complete");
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
      progress("consumable completion", "begin");
      const auto completed = service.execute(complete);
      progress("consumable completion", "complete");
      require(taskFrom(completed).status == TaskStatus::COMPLETED,
              "Consumable completion did not update Task state.");
      progress("completion undo", "begin"); service.undo(); progress("completion undo", "complete");
      progress("completion redo", "begin"); service.redo(); progress("completion redo", "complete");
      current = repository.read();
      const auto completedTask = std::ranges::find(current.tasks, consumable.id, &Task::id);
      TaskCommand reopen{TaskOperation::REOPEN, consumable.id, completedTask->localRevision, {}, {}};
      progress("consumable reopen", "begin");
      const auto reopened = service.execute(reopen);
      progress("consumable reopen", "complete");
      require(taskFrom(reopened).status == TaskStatus::ACTIVE
              && std::ranges::any_of(reopened.patches, [](const WorkspacePatch &patch) {
                 const auto *allocation = std::get_if<Allocation>(&patch.after);
                 return allocation && allocation->status == AllocationStatus::UNALLOCATED;
              }), "Reopen did not create a distinct Unallocated allocation.");
      progress("reopen undo", "begin"); service.undo(); progress("reopen undo", "complete");
      progress("reopen redo", "begin"); service.redo(); progress("reopen redo", "complete");

      TaskCommand createRepeatable{TaskOperation::CREATE, {}, 0, markerTitle + " repeatable", {}};
      createRepeatable.typeChange = TaskType::REPEATABLE;
      progress("repeatable task creation", "begin");
      const auto createdRepeatable = service.execute(createRepeatable);
      progress("repeatable task creation", "complete");
      const auto repeatable = taskFrom(createdRepeatable);
      current = repository.read();
      auto repeatableAllocation = std::ranges::find_if(current.allocations, [&](const Allocation &value) {
         return value.taskId == repeatable.id && !value.deletedAt && isOngoing(value);
      });
      progress("repeatable Done for Now", "begin");
      const auto closed = service.execute(DoneForNowCommand{repeatableAllocation->id,
                                                             repeatableAllocation->localRevision, today, {}});
      progress("repeatable Done for Now", "complete");
      require(std::get<Allocation>(closed.after).status == AllocationStatus::SATISFIED
              && std::ranges::any_of(closed.patches, [](const WorkspacePatch &patch) {
                 const auto *allocation = std::get_if<Allocation>(&patch.after);
                 return allocation && allocation->status == AllocationStatus::UNALLOCATED;
              }), "Repeatable Done for Now did not retain a new outstanding allocation.");
      progress("Done for Now undo", "begin"); service.undo(); progress("Done for Now undo", "complete");
      progress("Done for Now redo", "begin"); service.redo(); progress("Done for Now redo", "complete");

      const auto finalSnapshot = repository.read();
      const auto taskRows = std::ranges::count_if(finalSnapshot.tasks, [&](const Task &task) {
         return task.id == consumable.id || task.id == repeatable.id;
      });
      require(taskRows == 2 && count(database, "Task") == tasksBefore + 2,
              "Stage E lifecycle probe created an unexpected Task count.");
      require(count(database, "Allocation") == allocationsBefore + 6,
              "Stage E lifecycle probe created an unexpected Allocation count.");
      require(count(database, "WorkEntry") == workBefore + 4
              && count(database, "CommandRecord") == commandsBefore + 16
              && count(database, "LocalChange") == changesBefore + 16,
              "Stage E lifecycle probe created an unexpected WorkEntry/audit/outbox count.");
      const auto repeatableClosure = std::ranges::find_if(finalSnapshot.workEntries, [&](const WorkEntry &entry) {
         return entry.taskId == repeatable.id && entry.kind == WorkKind::CLOSURE
                && entry.allocationId.has_value() && !entry.voidedAt;
      });
      require(repeatableClosure != finalSnapshot.workEntries.end()
              && std::ranges::count_if(finalSnapshot.workEntries, [&](const WorkEntry &entry) {
                 return entry.taskId == repeatable.id && entry.kind == WorkKind::CORRECTION
                        && entry.correctsEntryId == repeatableClosure->id;
              }) == 2
              && std::ranges::count_if(finalSnapshot.workEntries, [&](const WorkEntry &entry) {
                 return entry.taskId == repeatable.id && entry.kind == WorkKind::CLOSURE
                        && entry.allocationId.has_value() && !entry.voidedAt;
              }) == 1
              && std::ranges::count_if(finalSnapshot.workEntries, [&](const WorkEntry &entry) {
                 return entry.taskId == consumable.id && entry.kind == WorkKind::COMPLETION
                        && entry.allocationId.has_value() && !entry.voidedAt;
              }) == 1,
              "Lifecycle work/correction rows are missing, duplicated or unlinked after undo/redo.");
      std::cout << "PASS: schema 4 lifecycle probe; rollback, repeatable Done for Now, reschedule, "
                   "cancellation, completion, reopen and undo/redo. runId=" << runId
                << " Tasks=2 Allocations=6 WorkEntry=4 CommandRecord=16 LocalChange=16.\n";
      return 0;
   } catch (const std::exception &error) {
      std::cerr << "STOP: " << error.what() << '\n';
      return 1;
   }
}

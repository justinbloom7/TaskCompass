// SPDX-License-Identifier: GPL-3.0-or-later
#include "application/CommandService.h"
#include "infrastructure/storage/DatabaseConnection.h"
#include "infrastructure/storage/MariaDbWorkspaceRepository.h"
#include "infrastructure/storage/MigrationRunner.h"

#include <QCoreApplication>
#include <QDir>
#include <QRegularExpression>
#include <QSqlError>
#include <QSqlQuery>
#include <QUuid>
#include <algorithm>
#include <iostream>
#include <limits>

using namespace taskcompass;

namespace {

void require(bool condition, const char *message) {
   if (!condition) { throw std::runtime_error(message); }
}

std::string newId() {
   return QUuid::createUuid().toString(QUuid::WithoutBraces).toStdString();
}

constexpr Timestamp MIDNIGHT = 1735689600000LL;
constexpr auto INJECTED = "Injected schema-3 transaction failure";

Task task(const WorkspaceSnapshot &snapshot, const std::string &id) {
   return std::get<Task>(*findEntity(snapshot, {EntityKind::TASK, id}));
}

std::string capture(CommandService &commands, std::string title) {
   return std::get<Task>(commands.execute(TaskCommand{TaskOperation::CREATE, {}, 0, std::move(title), {}}).after).id;
}

#ifdef Q_OS_WIN
constexpr auto SERVER_VERSION = "13.0.2-MariaDB";
constexpr auto FIXTURE_PATH = "^[A-Za-z]:/[^\\r\\n]+/build-ucrt64-stage-f-db/fixture/3313/data$";
#else
constexpr auto SERVER_VERSION = "10.5.29-MariaDB";
constexpr auto FIXTURE_PATH = "^/[a-zA-Z0-9_/.-]+/build-phase13-db/run-[a-z0-9-]+/3313/data$";
#endif

void identify(QSqlDatabase &database, const QString &directory) {
   QSqlQuery query(database);
   require(query.exec("SELECT @@port,@@datadir,@@foreign_key_checks,@@check_constraint_checks,VERSION()")
           && query.next() && query.value(0).toInt() == 3313
           && QDir::cleanPath(QDir::fromNativeSeparators(query.value(1).toString())) == directory
           && query.value(2).toInt() == 1 && query.value(3).toInt() == 1
           && query.value(4).toString().startsWith(SERVER_VERSION),
           "Native connection did not identify the reviewed native fixture.");
}

int auditCount(QSqlDatabase &database) {
   QSqlQuery query(database);
   require(query.exec("SELECT COUNT(*) FROM CommandRecord") && query.next(), "Cannot count audit records.");
   const auto count = query.value(0).toInt();
   require(query.exec("SELECT COUNT(*) FROM LocalChange") && query.next() && query.value(0).toInt() == count,
           "Audit/outbox counts differ.");
   return count;
}

void rankBindings(QSqlDatabase &database, const std::string &id) {
   require(database.transaction(), "Cannot start binding test transaction.");
   try {
      QSqlQuery query(database);
      query.prepare("UPDATE Task SET priority=?,manualOrderKey=? WHERE id=?");
      query.bindValue(0, QVariant::fromValue<qlonglong>(std::numeric_limits<qlonglong>::max()));
      query.bindValue(2, QString::fromStdString(id));
      for (const auto size : {127, 128, 129}) {
         const auto bytes = QByteArray(size - 1, '0') + '1';
         query.bindValue(1, bytes);
         if (!query.exec()) {
            require(size == 129 && query.lastError().nativeErrorCode() == "1406", "Unexpected rank rejection.");
            std::cout << "129-byte rank rejected with MariaDB code 1406\n";
            continue;
         }
         require(size < 129 && query.numRowsAffected() == 1, "Rank write was truncated or affected an unexpected row.");
         QSqlQuery read(database);
         read.prepare("SELECT priority,manualOrderKey FROM Task WHERE id=?");
         read.addBindValue(QString::fromStdString(id));
         require(read.exec() && read.next() && read.value(0).toLongLong() == std::numeric_limits<qlonglong>::max()
                 && read.value(1).toByteArray() == bytes, "Native rank/priority binding changed the stored values.");
      }
      require(database.rollback(), "Cannot roll back native binding test.");
   } catch (...) { database.rollback(); throw; }
}

void dateBindings(QSqlDatabase &database, const WorkEntry &session) {
   require(database.transaction(), "Cannot start native date binding test.");
   try {
      QSqlQuery query(database);
      query.prepare("INSERT INTO WorkEntry(id,datasetId,taskId,commandId,workDate,timeZone,recordedAt,kind,note,localRevision)"
                    " SELECT ?,datasetId,taskId,commandId,?,timeZone,recordedAt,'session',NULL,1 FROM WorkEntry WHERE id=?");
      query.bindValue(2, QString::fromStdString(session.id));
      for (const auto date : {"2024-02-29", "2023-02-29", "0000-00-00", "2024-00-01"}) {
         const auto id = QString::fromStdString(newId());
         query.bindValue(0, id);
         query.bindValue(1, QString::fromLatin1(date));
         if (std::string_view(date) == "2024-02-29") {
            require(query.exec() && query.numRowsAffected() == 1, "Native binding rejected a valid leap day.");
            QSqlQuery read(database);
            read.prepare("SELECT DATE_FORMAT(workDate,'%Y-%m-%d'),note FROM WorkEntry WHERE id=?");
            read.addBindValue(id);
            require(read.exec() && read.next() && read.value(0).toString() == date && read.value(1).isNull(),
                    "Native date or NULL did not round-trip.");
         } else {
            require(!query.exec() && query.lastError().nativeErrorCode() == "1292", "Invalid date was not rejected by strict mode.");
         }
      }
      require(database.rollback(), "Cannot roll back native date binding test.");
   } catch (...) { database.rollback(); throw; }
}

void exercise(const DatabaseConfig &config, const QString &directory, const std::string &dataset,
              QSqlDatabase &database, MariaDbWorkspaceRepository &repository, int &failAfter) {
   DatabaseConnection second(config);
   identify(second.database(), directory);
   require(MigrationRunner(second.database()).verify(3) == dataset, "Second client selected a different fixture.");
   MariaDbWorkspaceRepository observer(second.database(), dataset);
   Timestamp clock = MIDNIGHT - 1;
   CommandService a(repository, dataset, [&] { return clock; }, newId);
   CommandService b(observer, dataset, [&] { return clock; }, newId);
   const auto initial = a.read();
   require(initial.contexts.empty() && initial.workEntries.empty()
           && initial.tasks.size() == 2, "Expected the fresh schema-3 baseline of two synthetic tasks.");
   require(std::ranges::all_of(initial.tasks, [](const Task &entry) {
      return entry.type == TaskType::CONSUMABLE && !entry.dueDate;
   }), "Schema-2 tasks did not receive the reviewed type and date defaults.");
   const auto id = initial.tasks.front().id;
   const auto anchor = initial.tasks.back().id;
   rankBindings(database, id);
   require(a.read() == initial, "Binding test changed the fixture.");

   const auto context = std::get<Context>(a.execute(ContextCommand{ContextOperation::CREATE, {}, 0, "Native probe",
                                                                  {}, {}, {}, {}}).after);
   a.execute(ContextCommand{ContextOperation::ASSIGN, anchor, task(a.read(), anchor).localRevision, {}, context.id, {}, {}, {}});
   const TaskMoveTarget target{id, context.id, TaskMovePosition::BEFORE, anchor};
   auto move = previewTaskMove(a.read(), target);
   b.execute(TaskPriorityCommand{anchor, task(b.read(), anchor).localRevision, 2});
   const auto staleBaseline = b.read();
   const auto staleCount = auditCount(second.database());
   bool staleRejected = false;
   try { a.execute(move); }
   catch (const std::runtime_error &error) {
      if (std::string_view(error.what()) != "Task move preview changed. Reload and choose the destination again.") { throw; }
      staleRejected = true;
   }
   require(staleRejected && b.read() == staleBaseline && auditCount(second.database()) == staleCount,
           "Interleaved stale-anchor command did not leave the state unchanged.");

   move = previewTaskMove(a.read(), target);
   const auto rollback = [&](int last, auto action) {
      const auto before = b.read();
      const int count = auditCount(second.database());
      for (failAfter = 0; failAfter <= last; ++failAfter) {
         bool injected = false;
         try { action(); }
         catch (const std::runtime_error &error) {
            if (std::string_view(error.what()) != INJECTED) { throw; }
            injected = true;
         }
         require(injected && b.read() == before && auditCount(second.database()) == count,
                 "An injected write failure changed workspace or audit state.");
      }
      failAfter = -1;
   };
   rollback(3, [&] { a.execute(move); }); // Root, audit, assignment, outbox.
   a.execute(move);
   const auto moved = b.read();
   const auto assignment = primaryContext(moved, id);
   require(task(moved, id).priority == 2 && assignment && assignment->contextId == context.id,
           "Native cross-context move did not persist.");
   const auto day = utcWorkDay(clock);
   const auto session = a.execute(DailyCommand{DailyOperation::ADD_SESSION, id, task(a.read(), id).localRevision,
                                 day, "UTF-8 \xc3\xa9"}).daily->work.front().after;
   const auto beforeDates = a.read();
   dateBindings(database, session);
   require(a.read() == beforeDates, "Date binding test changed the fixture.");
   const auto correction = [&] {
      a.execute(DailyCommand{DailyOperation::CORRECT, id, task(a.read(), id).localRevision,
                              day, "replacement", session.id, true});
   };
   rollback(5, correction); // Root, audit, void projection, two work rows, outbox.
   correction();
   const auto editTask = [&](TaskType type, std::optional<std::string> date) {
      const auto current = task(a.read(), id);
      TaskCommand edit{TaskOperation::EDIT, id, current.localRevision, current.title, current.notes};
      edit.typeChange = type;
      edit.dueDateChange.emplace(std::move(date));
      a.execute(edit);
   };
   const auto action = [&](TaskOperation operation) {
      TaskCommand command{operation, id, task(a.read(), id).localRevision, {}, {}};
      command.workDay = day;
      return command;
   };
   editTask(TaskType::CONSUMABLE, "2024-12-19");
   require(task(b.read(), id).dueDate == "2024-12-19", "Manual date assignment did not persist.");
   rollback(2, [&] { editTask(TaskType::CONSUMABLE, "2024-12-20"); });
   editTask(TaskType::CONSUMABLE, "2024-12-20");
   editTask(TaskType::CONSUMABLE, {});
   require(!task(b.read(), id).dueDate, "Manual date clearing did not persist.");
   a.undo();
   require(task(b.read(), id).dueDate == "2024-12-20", "Undo did not restore a manually cleared date.");
   a.execute(action(TaskOperation::DONE_TODAY));
   const auto unallocated = task(b.read(), id);
   require(unallocated.status == TaskStatus::ACTIVE && !unallocated.dueDate,
           "Consumable Done for Today did not deallocate the task.");
   a.undo();
   require(task(b.read(), id).dueDate == "2024-12-20", "Consumable undo did not restore allocation.");
   a.redo();
   require(!task(b.read(), id).dueDate, "Consumable redo did not deallocate the task.");
   editTask(TaskType::CONSUMABLE, "2024-12-20");
   a.execute(action(TaskOperation::COMPLETE));
   require(task(b.read(), id).status == TaskStatus::COMPLETED && task(b.read(), id).dueDate == "2024-12-20",
           "Consumable completion did not retain its date.");
   a.execute(action(TaskOperation::REOPEN));
   require(task(b.read(), id).status == TaskStatus::ACTIVE && task(b.read(), id).dueDate == "2024-12-20",
           "Consumable reopening did not restore active allocation.");
   editTask(TaskType::REPEATABLE, "2024-12-20");
   const auto repeatable = b.read();
   const auto repeatableAudit = auditCount(second.database());
   bool completionRejected = false;
   try { a.execute(action(TaskOperation::COMPLETE)); }
   catch (const std::invalid_argument &error) {
      if (std::string_view(error.what()) != "Repeatable tasks cannot be completed.") { throw; }
      completionRejected = true;
   }
   require(completionRejected && b.read() == repeatable && auditCount(second.database()) == repeatableAudit,
           "Repeatable completion changed state or did not reject at the service.");
   const auto done = action(TaskOperation::DONE_TODAY);
   rollback(2, [&] { a.execute(done); });
   const auto advance = a.execute(done);
   ++clock;
   a.undo();
   require(utcWorkDay(clock).date != day.date && task(b.read(), id).dueDate == "2024-12-20",
           "Undo after UTC midnight did not restore the original due date.");
   a.redo();
   const auto observed = b.read();
   const auto original = findWorkEntry(observed, session.id);
   const auto finalTask = task(observed, id);
   const auto finalAssignment = primaryContext(observed, id);
   require(finalTask.dueDate == "2025-01-01" && finalTask.type == TaskType::REPEATABLE
           && finalTask.status == TaskStatus::ACTIVE && finalTask.owner == unallocated.owner
           && finalTask.priority == unallocated.priority && finalTask.manualOrderKey == unallocated.manualOrderKey
           && finalAssignment && finalAssignment->contextId == context.id
           && original && original->voidedAt && original->note == session.note
           && observer.operationCommitted(advance.operationId, dataset)
           && !observer.operationCommitted(newId(), dataset), "Daily projection or commit-resolution lookup differs.");
   std::cout << "Native bindings, stale anchor, rollback, corrections, task dates, completion and midnight undo/redo passed.\n";
}

}

int main(int argc, char **argv) {
   QCoreApplication application(argc, argv);
   const auto args = application.arguments();
   try {
      require(args.size() >= 4, "Use the reviewed numbered scripts to run this standalone probe.");
      const auto operation = args[1];
      const bool fault = operation == "migration-fault";
      require((fault && args.size() == 6) || ((operation == "seed" || operation == "exercise") && args.size() == 4),
              "Invalid standalone operation.");
      const auto dataset = args[2].toStdString();
      const auto directory = args[3];
      require(isUuid(dataset) && QDir::cleanPath(directory) == directory
              && QRegularExpression(FIXTURE_PATH).match(directory).hasMatch(),
              "Invalid isolated fixture identity.");
      const auto config = fault ? DatabaseConfig::fromPhase13Environment() : DatabaseConfig::fromEnvironment();
      require(config.port == 3313 && config.databaseName == "taskcompass_phase13_test"
              && config.user == (fault ? "taskcompass_phase13_test" : "taskcompass_phase13_app"),
              "This probe requires the dedicated loopback fixture and account.");
      DatabaseConnection connection(config);
      auto &database = connection.database();
      identify(database, directory);
      if (fault) {
         bool valid = false;
         const int step = args[5].toInt(&valid);
         require(valid && step >= -8 && step <= 11 && step != 0, "Invalid migration interruption point.");
         MigrationRunner runner(database, [step](int reached) {
            if (step == reached) { throw std::runtime_error(INJECTED); }
         });
         try { runner.applyContexts(dataset, args[4]); }
         catch (const std::runtime_error &error) {
            if (std::string_view(error.what()) == INJECTED) {
               std::cout << "Injected migration interruption reached. Preserve the fixture and inspect its catalog and journal.\n";
               return 0;
            }
            throw;
         }
         throw std::runtime_error("The requested migration interruption did not occur.");
      }

      const int version = operation == "seed" ? 2 : 3;
      require(MigrationRunner(database).verify(version) == dataset, "Dataset differs from reviewed fixture.");
      int failAfter = -1;
      MariaDbWorkspaceRepository repository(database, dataset, [&](int reached) {
         if (reached == failAfter) { throw std::runtime_error(INJECTED); }
      });
      if (version == 2) {
         require(repository.read().tasks.empty(), "Seeding requires an empty schema-2 workspace.");
         CommandService commands(repository, dataset, [] { return MIDNIGHT - 1; }, newId);
         capture(commands, "Schema 3 fixture A");
         const auto id = capture(commands, "Schema 3 fixture B");
         commands.execute(TaskCommand{TaskOperation::COMPLETE, id, task(commands.read(), id).localRevision, {}, {}});
         commands.execute(TaskCommand{TaskOperation::REOPEN, id, task(commands.read(), id).localRevision, {}, {}});
         require(repository.read().tasks.size() == 2 && auditCount(database) == 4, "Schema-2 smoke test did not persist as expected.");
      } else {
         exercise(config, directory, dataset, database, repository, failAfter);
      }
      return 0;
   } catch (const std::exception &error) {
      std::cerr << error.what() << '\n';
      return 1;
   }
}

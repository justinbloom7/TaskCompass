// SPDX-License-Identifier: GPL-3.0-or-later
#include "application/CommandService.h"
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
#include <vector>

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
   const auto expectedData = QDir::cleanPath(QDir::fromNativeSeparators(environment.value("TASKCOMPASS_PHASE14_EXPECTED_DATADIR")));
   require(validPort && expectedPort >= 34140 && expectedPort <= 34159 && !expectedData.isEmpty(),
           "Explicit isolated fixture port/datadir identity is required.");
   QSqlQuery query(database);
   require(query.exec("SELECT DATABASE(),CURRENT_USER(),@@port,@@datadir,VERSION(),@@foreign_key_checks,@@check_constraint_checks,@@sql_mode")
           && query.next(), "Cannot identify isolated fixture server.");
   const auto actualData = QDir::cleanPath(QDir::fromNativeSeparators(query.value(3).toString()));
   require(query.value(0).toString() == "taskcompass_phase14_test"
           && query.value(1).toString() == "taskcompass_phase14_migrate@127.0.0.1"
           && query.value(2).toInt() == expectedPort && actualData == expectedData
           && query.value(4).toString().startsWith("10.5.")
           && query.value(5).toInt() == 1 && query.value(6).toInt() == 1
           && query.value(7).toString().contains("STRICT_ALL_TABLES"),
           "Fixture identity, MariaDB version or enforcement settings differ; stopped before writes.");
}
}
int main(int argc, char **argv) {
   QCoreApplication application(argc, argv);
   try {
      const auto config = DatabaseConfig::fromPhase14Environment();
      require(config.user == "taskcompass_phase14_migrate", "The isolated migration identity is required for this write probe.");
      DatabaseConnection connection(config);
      auto &database = connection.database();
      identity(database);
      MigrationRunner migrations(database);
      const auto dataset = migrations.verify(4);
      QSqlQuery priorProbe(database);
      priorProbe.prepare("SELECT COUNT(*) FROM Task WHERE datasetId=? AND title='Stage D allocation probe'");
      priorProbe.addBindValue(QString::fromStdString(dataset));
      require(priorProbe.exec() && priorProbe.next() && priorProbe.value(0).toInt() == 0,
              "A prior Stage D probe marker exists. Inspect its rows and evidence; do not replay the write probe.");
      priorProbe.finish();
      const auto before = count(database, "Task");
      const auto allocationsBefore = count(database, "Allocation");
      const auto commandsBefore = count(database, "CommandRecord");
      const auto changesBefore = count(database, "LocalChange");

      Timestamp timestamp = QDateTime::currentMSecsSinceEpoch();
      auto clock = [&]() { return ++timestamp; };
      std::vector<std::string> interruptedIds;
      MariaDbWorkspaceRepository interrupted(database, dataset, [&](int step) {
         if (step == 0) { throw std::runtime_error("Expected injected interruption after root Task write."); }
      });
      CommandService interruptedCommands(interrupted, dataset, clock, [&]() {
         auto id = uuid();
         interruptedIds.push_back(id);
         return id;
      });
      bool interruptionCaught = false;
      try { interruptedCommands.execute(TaskCommand{TaskOperation::CREATE, {}, 0, "Stage D rollback probe", {}}); }
      catch (const std::runtime_error &error) {
         interruptionCaught = std::string_view(error.what()) == "Expected injected interruption after root Task write.";
      }
      require(interruptionCaught && count(database, "Task") == before
              && count(database, "Allocation") == allocationsBefore
              && count(database, "CommandRecord") == commandsBefore
              && count(database, "LocalChange") == changesBefore,
              "Injected partial write did not roll back all persisted state.");
      require(!interruptedIds.empty(), "Interrupted Task ID was not captured.");
      QSqlQuery absent(database);
      absent.prepare("SELECT COUNT(*) FROM Task WHERE datasetId=? AND id=?");
      absent.addBindValue(QString::fromStdString(dataset));
      absent.addBindValue(QString::fromStdString(interruptedIds.front()));
      require(absent.exec() && absent.next() && absent.value(0).toInt() == 0, "Interrupted Task row remains persisted.");

      MariaDbWorkspaceRepository repository(database, dataset);
      CommandService commands(repository, dataset, clock, uuid);
      TaskCommand create{TaskOperation::CREATE, {}, 0, "Stage D allocation probe", {}};
      create.dueDateChange = std::optional<std::string>("2098-02-28");
      const auto created = commands.execute(create);
      const auto task = std::get<Task>(created.after);
      require(created.patches.size() == 1 && count(database, "Task") == before + 1
              && count(database, "Allocation") == allocationsBefore + 1
              && count(database, "CommandRecord") == commandsBefore + 1
              && count(database, "LocalChange") == changesBefore + 1,
              "Task, initial allocation, audit and outbox did not commit as one operation.");
      auto snapshot = repository.read();
      const auto allocation = std::ranges::find_if(snapshot.allocations, [&](const auto &entry) {
         return entry.taskId == task.id && !entry.deletedAt;
      });
      require(std::ranges::count_if(snapshot.allocations, [&](const auto &entry) {
                 return entry.taskId == task.id && !entry.deletedAt;
              }) == 1
              && allocation != snapshot.allocations.end() && allocation->id != task.id
              && allocation->status == AllocationStatus::ALLOCATED && !allocation->scheduledDate,
              "Persisted initial allocation identity/state is incorrect.");
      QSqlQuery receipt(database);
      receipt.prepare("SELECT audit.payloadVersion, outbox.payloadVersion, audit.resultingRevision=outbox.localRevision,"
                      " CAST(audit.afterSnapshot AS BINARY)=CAST(outbox.immutablePayload AS BINARY)"
                      " FROM CommandRecord audit JOIN LocalChange outbox ON audit.id=outbox.id"
                      " WHERE audit.datasetId=? AND audit.operationId=?");
      receipt.addBindValue(QString::fromStdString(dataset));
      receipt.addBindValue(QString::fromStdString(created.operationId));
      require(receipt.exec() && receipt.next() && receipt.value(0).toInt() == 4 && receipt.value(1).toInt() == 4
              && receipt.value(2).toBool() && receipt.value(3).toBool(),
              "Schema 4 audit/outbox receipt or commit resolution is inconsistent.");
      receipt.finish();
      require(commands.read().tasks.size() == snapshot.tasks.size()
              && repository.operationCommitted(created.operationId, dataset),
              "Schema 4 workspace read or commit resolution is inconsistent.");
      std::cout << "PASS: schema 4 atomic Task/Allocation write, rollback, audit/outbox and commit resolution. "
                << "Task=" << task.id << " operation=" << created.operationId << ". "
                << "Preserved fixture rows: Task=" << count(database, "Task")
                << " Allocation=" << count(database, "Allocation")
                << " CommandRecord=" << count(database, "CommandRecord")
                << " LocalChange=" << count(database, "LocalChange") << ".\n";
      return 0;
   } catch (const std::exception &error) {
      std::cerr << "STOP: " << error.what() << '\n';
      return 1;
   }
}

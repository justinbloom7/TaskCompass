// SPDX-License-Identifier: GPL-3.0-or-later
#include "application/CommandService.h"
#include "application/PreferenceService.h"
#include "infrastructure/storage/DatabaseConnection.h"
#include "infrastructure/storage/MariaDbPreferenceRepository.h"
#include "infrastructure/storage/MariaDbWorkspaceRepository.h"
#include "infrastructure/storage/MigrationRunner.h"

#include <QCoreApplication>
#include <QDateTime>
#include <QDir>
#include <QJsonDocument>
#include <QProcessEnvironment>
#include <QSqlError>
#include <QSqlQuery>
#include <QUuid>
#include <algorithm>
#include <limits>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string_view>

using namespace taskcompass;
namespace {

void require(bool valid, const char *message) {
   if (!valid) { throw std::runtime_error(message); }
}

std::string uuid() {
   return QUuid::createUuid().toString(QUuid::WithoutBraces).toStdString();
}

void progress(std::string_view name, std::string_view state) {
   const auto environment = QProcessEnvironment::systemEnvironment();
   const auto path = environment.value(
      "TASKCOMPASS_PHASE14_STAGE_F_PROGRESS_FILE");
   if (!path.isEmpty()) {
      std::ofstream stream(path.toStdString(), std::ios::app);
      require(static_cast<bool>(stream), "Cannot open Stage F progress journal.");
      stream << name << ": " << state << '\n';
      stream.flush();
      require(static_cast<bool>(stream), "Cannot flush Stage F progress journal.");
   }
   const auto checkpointPath = environment.value("TASKCOMPASS_PHASE14_STAGE_F_CHECKPOINT_FILE");
   if (!checkpointPath.isEmpty()) {
      std::ofstream checkpoint(checkpointPath.toStdString(), std::ios::app);
      require(static_cast<bool>(checkpoint), "Cannot open Stage F operation checkpoint journal.");
      checkpoint << "{\"operation\":\"" << name << "\",\"state\":\"" << state << "\"}\n";
      checkpoint.flush();
      require(static_cast<bool>(checkpoint), "Cannot flush Stage F operation checkpoint journal.");
   }
   std::cout << "Lifecycle: " << name << ": " << state << '\n' << std::flush;
}

int count(QSqlDatabase database, const QString &table) {
   QSqlQuery query(database);
   require(query.exec("SELECT COUNT(*) FROM " + table) && query.next(),
           "Cannot capture a Stage F fixture row count.");
   const auto result = query.value(0).toInt();
   require(!query.next() && !query.lastError().isValid(), "Stage F row count was ambiguous.");
   return result;
}

void verifyIdentity(QSqlDatabase database, const QProcessEnvironment &environment,
                    const QString &expectedAccount) {
   bool validPort = false;
   const auto expectedPort = environment.value("TASKCOMPASS_PHASE14_EXPECTED_PORT").toInt(&validPort);
   require(validPort && expectedPort == 34152
           && !environment.value("TASKCOMPASS_PHASE14_EXPECTED_DATADIR").isEmpty()
           && !environment.value("TASKCOMPASS_PHASE14_EXPECTED_SERVER_PREFIX").isEmpty(),
           "Explicit isolated Linux fixture identity is required.");
   QSqlQuery query(database);
   require(query.exec("SELECT DATABASE(),CURRENT_USER(),@@port,@@datadir,VERSION(),"
                      "@@foreign_key_checks,@@check_constraint_checks,@@sql_mode") && query.next(),
           "Cannot identify the Stage F fixture.");
   const auto data = QDir::cleanPath(query.value(3).toString());
   const auto expectedData = QDir::cleanPath(environment.value("TASKCOMPASS_PHASE14_EXPECTED_DATADIR"));
   require(query.value(0).toString() == "taskcompass_phase14_test"
           && query.value(1).toString() == expectedAccount + "@127.0.0.1"
           && query.value(2).toInt() == expectedPort && data == expectedData
           && query.value(4).toString().startsWith(environment.value("TASKCOMPASS_PHASE14_EXPECTED_SERVER_PREFIX"))
           && query.value(5).toInt() == 1 && query.value(6).toInt() == 1
           && query.value(7).toString().contains("STRICT_ALL_TABLES"),
           "Fixture server, schema, account or enforcement settings differ; stopped before writes.");
}

UserPreference makePreference(const std::string &id, const std::string &userId,
                              PreferenceScope scope, const std::string &key,
                              const std::string &value, Timestamp now) {
   return {id, userId, std::move(scope), key, 1, "{\"probe\":\"" + value + "\"}",
           now, now, {}, 1};
}

}

int main(int argc, char **argv) {
   QCoreApplication application(argc, argv);
   try {
      const auto environment = QProcessEnvironment::systemEnvironment();
      const auto operationId = environment.value("TASKCOMPASS_PHASE14_STAGE_F_RUN_ID").toStdString();
      require(!operationId.empty() && operationId.size() <= 48,
              "A recorded Stage F operation identity is required.");
      auto writerConfig = DatabaseConfig::fromPhase14Environment();
      require(writerConfig.port == 34152 && writerConfig.user == "taskcompass_phase14_migrate",
              "The approved isolated Stage F writer account and port are required.");
      DatabaseConnection writer(writerConfig);
      auto &database = writer.database();
      verifyIdentity(database, environment, "taskcompass_phase14_migrate");
      MigrationRunner migrations(database);
      const auto dataset = migrations.verify(4);

      auto readerConfig = writerConfig;
      readerConfig.user = "taskcompass_phase14_read";
      readerConfig.password = environment.value("TASKCOMPASS_PHASE14_READ_DB_PASSWORD");
      DatabaseConnection reader(readerConfig);
      auto &readDatabase = reader.database();
      verifyIdentity(readDatabase, environment, "taskcompass_phase14_read");

      MariaDbPreferenceRepository preferences(database, dataset);
      const auto user = preferences.defaultUser();
      require(!user.deletedAt && user.id == DEFAULT_APPLICATION_USER_ID,
              "The persistent default application user differs from the schema 4 contract.");
      require(count(database, "UserPreference") == 0,
              "UserPreference is not empty as expected for the first Stage F native probe; stopped before writes.");

      MariaDbWorkspaceRepository workspace(database, dataset);
      const auto initialWorkspace = workspace.read();
      require(initialWorkspace.schemaVersion == 4, "Workspace did not verify schema 4.");
      const auto context = std::find_if(initialWorkspace.contexts.begin(), initialWorkspace.contexts.end(),
         [](const Context &value) { return !value.deletedAt && !value.archivedAt && !value.dailyCapacity; });
      require(context != initialWorkspace.contexts.end(),
              "No active Context with disabled capacity is available; stopped before writes.");
      const auto contextId = context->id;
      const auto originalContext = *context;
      const auto oldContextRevision = context->localRevision;

      const auto beforePreferenceCount = count(database, "UserPreference");
      const auto beforePlanning = preferences.planning(dataset);
      const auto beforeContextCount = count(database, "Context");
      const auto beforeCommandCount = count(database, "CommandRecord");
      const auto beforeChangeCount = count(database, "LocalChange");
      const auto beforeTaskCount = count(database, "Task");
      const auto beforeAllocationCount = count(database, "Allocation");
      const auto beforeWorkCount = count(database, "WorkEntry");
      const Timestamp now = QDateTime::currentMSecsSinceEpoch();
      const auto key = "stageF.probe." + operationId;

      progress("preference transaction rollback", "begin");
      const auto duplicateScope = PreferenceScope{};
      const auto failedFirst = makePreference(uuid(), user.id, duplicateScope, key, "rollback-first", now);
      const auto failedSecond = makePreference(uuid(), user.id, duplicateScope, key, "rollback-second", now);
      bool rolledBack = false;
      try {
         preferences.writePreferences({{failedFirst, 0}, {failedSecond, 0}});
      } catch (const std::exception &) { rolledBack = true; }
      require(rolledBack && preferences.preferences(user.id).empty(),
              "Duplicate-scope batch did not fail atomically or left a partial preference row.");
      progress("preference transaction rollback", "complete");

      progress("scoped preference batch", "begin");
      const auto userValue = makePreference(uuid(), user.id, {}, key, "user", now + 1);
      const auto datasetValue = makePreference(uuid(), user.id, {dataset, {}}, key, "dataset", now + 1);
      const auto applicationValue = makePreference(uuid(), user.id, {{}, "desktop"}, key, "application", now + 1);
      preferences.writePreferences({{userValue, 0}, {datasetValue, 0}, {applicationValue, 0}});
      progress("scoped preference batch", "complete");

      progress("cross-connection preference verification", "begin");
      MariaDbPreferenceRepository readerPreferences(readDatabase, dataset);
      const auto rows = readerPreferences.preferences(user.id);
      require(rows.size() == 3, "Read account did not observe exactly three committed preference scopes.");
      require(std::find(rows.begin(), rows.end(), userValue) != rows.end()
              && std::find(rows.begin(), rows.end(), datasetValue) != rows.end()
              && std::find(rows.begin(), rows.end(), applicationValue) != rows.end(),
              "Read account observed preference rows with unexpected IDs, scope, JSON, version or revision.");
      require(resolvePreference(rows, user.id, dataset, "desktop", key)->jsonValue == applicationValue.jsonValue
              && resolvePreference(rows, user.id, dataset, {}, key)->jsonValue == datasetValue.jsonValue
              && resolvePreference(rows, user.id, {}, {}, key)->jsonValue == userValue.jsonValue,
              "Persisted preference scope precedence differs after opening a fresh read connection.");
      progress("cross-connection preference verification", "complete");

      progress("dataset planning update", "begin");
      auto planning = beforePlanning;
      planning.firstWeekday = beforePlanning.firstWeekday == 7 ? 1 : 7;
      planning.dailyCapacity = 123456;
      planning.updatedAt = std::max<Timestamp>(now + 2, beforePlanning.updatedAt + 1);
      planning.localRevision = beforePlanning.localRevision + 1;
      const auto committedPlanning = preferences.updatePlanning(planning, beforePlanning.localRevision);
      require(committedPlanning == planning,
              "DatasetPlanning update changed values outside the requested CAS fields.");
      progress("dataset planning update", "complete");

      progress("stale planning revision rejection", "begin");
      bool staleRejected = false;
      try { static_cast<void>(preferences.updatePlanning(planning, beforePlanning.localRevision)); }
      catch (const std::exception &) { staleRejected = true; }
      require(staleRejected && readerPreferences.planning(dataset) == committedPlanning,
              "Stale planning revision was not rejected without changing the committed row.");
      progress("stale planning revision rejection", "complete");

      progress("Context capacity command", "begin");
      Timestamp issuedAt = std::max<Timestamp>(now + 3, context->updatedAt + 1);
      const auto clock = [&issuedAt]() { return ++issuedAt; };
      CommandService commands(workspace, dataset, clock, uuid);
      ContextCommand capacity;
      capacity.operation = ContextOperation::SET_CAPACITY;
      capacity.id = contextId;
      capacity.expectedRevision = oldContextRevision;
      capacity.dailyCapacity = 7654321;
      const auto receipt = commands.execute(capacity);
      require(receipt.changedFields == DAILY_CAPACITY && receipt.before.has_value()
              && std::holds_alternative<Context>(receipt.after) && receipt.patches.empty(),
              "Context capacity operation did not produce the expected revisioned root receipt.");
      progress("Context capacity command", "complete");

      progress("persisted row and history verification", "begin");
      const auto finalWorkspace = workspace.read();
      const auto finalContext = std::find_if(finalWorkspace.contexts.begin(), finalWorkspace.contexts.end(),
         [&](const Context &value) { return value.id == contextId; });
      require(finalContext != finalWorkspace.contexts.end() && finalContext->dailyCapacity == 7654321
              && finalContext->localRevision == oldContextRevision + 1,
              "Context capacity was not committed at the expected revision.");
      auto expectedContext = originalContext;
      expectedContext.dailyCapacity = 7654321;
      expectedContext.updatedAt = finalContext->updatedAt;
      expectedContext.localRevision = oldContextRevision + 1;
      require(*finalContext == expectedContext,
              "Context update changed fields outside capacity, timestamp and revision.");
      MariaDbWorkspaceRepository readerWorkspace(readDatabase, dataset);
      const auto independentlyReadWorkspace = readerWorkspace.read();
      const auto independentlyReadContext = std::find_if(
         independentlyReadWorkspace.contexts.begin(), independentlyReadWorkspace.contexts.end(),
         [&](const Context &value) { return value.id == contextId; });
      require(independentlyReadContext != independentlyReadWorkspace.contexts.end()
              && *independentlyReadContext == expectedContext,
              "Read account did not observe the exact persisted Context update.");
      QSqlQuery commandRow(database);
      commandRow.prepare("SELECT operationId,datasetId,contextId,commandType,payloadVersion,resultingRevision "
                         "FROM CommandRecord WHERE id=?");
      commandRow.addBindValue(QString::fromStdString(receipt.id));
      require(commandRow.exec() && commandRow.next()
              && commandRow.value(0).toString().toStdString() == receipt.operationId
              && commandRow.value(1).toString().toStdString() == dataset
              && commandRow.value(2).toString().toStdString() == contextId
              && commandRow.value(3).toString() == "edit" && commandRow.value(4).toInt() == 4
              && commandRow.value(5).toLongLong() == oldContextRevision + 1
              && !commandRow.next() && !commandRow.lastError().isValid(),
              "Context capacity CommandRecord identity, target, version or revision differs.");
      QSqlQuery payloadRow(database);
      payloadRow.prepare("SELECT CAST(a.afterSnapshot AS BINARY)=CAST(c.immutablePayload AS BINARY),"
                         "a.afterSnapshot FROM CommandRecord a JOIN LocalChange c"
                         " ON a.operationId=c.operationId WHERE a.id=?");
      payloadRow.addBindValue(QString::fromStdString(receipt.id));
      require(payloadRow.exec() && payloadRow.next() && payloadRow.value(0).toInt() == 1,
              "Context capacity audit and outbox payloads differ.");
      const auto payload = QJsonDocument::fromJson(payloadRow.value(1).toByteArray());
      require(payload.isObject()
              && payload.object().value("id").toString().toStdString() == contextId
              && payload.object().value("dailyCapacity").toString() == "7654321"
              && payload.object().value("localRevision").toString()
                    == QString::number(oldContextRevision + 1),
              "Context capacity receipt payload does not contain the exact committed state.");
      QSqlQuery changeRow(database);
      changeRow.prepare("SELECT operationId,datasetId,contextId,localRevision,payloadVersion "
                        "FROM LocalChange WHERE id=?");
      changeRow.addBindValue(QString::fromStdString(receipt.id));
      require(changeRow.exec() && changeRow.next()
              && changeRow.value(0).toString().toStdString() == receipt.operationId
              && changeRow.value(1).toString().toStdString() == dataset
              && changeRow.value(2).toString().toStdString() == contextId
              && changeRow.value(3).toLongLong() == oldContextRevision + 1
              && changeRow.value(4).toInt() == 4
              && !changeRow.next() && !changeRow.lastError().isValid(),
              "Context capacity LocalChange identity, target, version or revision differs.");
      const auto afterPreferenceCount = count(database, "UserPreference");
      const auto afterContextCount = count(database, "Context");
      const auto afterCommandCount = count(database, "CommandRecord");
      const auto afterChangeCount = count(database, "LocalChange");
      require(afterPreferenceCount == beforePreferenceCount + 3
              && afterContextCount == beforeContextCount
              && afterCommandCount == beforeCommandCount + 1
              && afterChangeCount == beforeChangeCount + 1
              && count(database, "Task") == beforeTaskCount
              && count(database, "Allocation") == beforeAllocationCount
              && count(database, "WorkEntry") == beforeWorkCount,
              "Stage F native probe created an unexpected table row delta.");
      progress("persisted row and history verification", "complete");

      std::cout << "PASS: Stage F native preference, planning CAS and Context capacity probe; operation="
                << operationId << " context=" << contextId << " command=" << receipt.id
                << " change=" << receipt.operationId << "\n" << std::flush;
      return 0;
   } catch (const std::exception &error) {
      std::cerr << "STOP: " << error.what() << '\n' << std::flush;
      return 1;
   }
}

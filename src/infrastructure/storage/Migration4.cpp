// SPDX-License-Identifier: GPL-3.0-or-later
#include "MigrationRunner.h"

#include "LegacyScheduleEvidence.h"
#include "MutationLease.h"
#include "domain/FractionalRank.h"
#include "infrastructure/calendar/QtTimeZoneRules.h"

#include <QCryptographicHash>
#include <QDateTime>
#include <QFile>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QRegularExpression>
#include <QSqlError>
#include <QSqlQuery>
#include <QUuid>
#include <QVariant>

#include <algorithm>
#include <stdexcept>

namespace taskcompass {
namespace {

constexpr int EXPANSION_STATEMENTS = 9;
constexpr auto LEGACY_LINK = "LegacyTaskContext";
const QUuid ALLOCATION_NAMESPACE("b3f79b19-338a-4e2b-aae4-37ad2633a7cd");
const QString DEFAULT_USER_ID("bdd1dce9-b6b7-4d56-a8fe-273912d3515c");

struct SeedAllocation {
   QString id;
   QString taskId;
   QVariant contextId;
   QVariant priority;
   QVariant rank;
   QString status;
   QVariant completedAt;
   QVariant createdAt;
   QVariant updatedAt;
   QVariant deletedAt;
};

void require(bool valid, const char *message) {
   if (!valid) { throw std::runtime_error(message); }
}

QByteArray projectionDigest(QSqlDatabase database, bool retired) {
   QFile file(":/migrations/schema3.json");
   require(file.open(QIODevice::ReadOnly), "Missing schema 3 preservation projection.");
   const auto tables = QJsonDocument::fromJson(file.readAll()).object()["3"].toObject();
   require(tables.size() == 12, "Invalid schema 3 preservation projection.");
   QCryptographicHash hash(QCryptographicHash::Sha256);
   for (auto entry = tables.begin(); entry != tables.end(); ++entry) {
      const auto name = entry.key();
      QStringList columns;
      for (const auto &column : entry.value().toObject()["columns"].toArray()) {
         const auto field = column.toObject()["name"].toString();
         const bool transferred = retired && name == "Task" && (field == "priority" || field == "manualOrderKey");
         const auto expression = (transferred ? QString("a.") : QString("s.")) + "`" + field + "`";
         columns.append("HEX(CAST(" + expression + " AS BINARY))");
      }
      require(!columns.isEmpty(), "Missing original column projection.");
      QSqlQuery query(database);
      const auto table = retired && name == "TaskContext" ? QString(LEGACY_LINK) : name;
      const auto join = retired && name == "Task"
         ? QString(" JOIN Allocation a ON a.datasetId=s.datasetId AND a.taskId=s.id") : QString{};
      const auto order = name == "SchemaMigration" || name == "MigrationAttempt"
         ? " WHERE s.version<=3 ORDER BY s.version" : " ORDER BY CAST(s.id AS BINARY)";
      require(query.exec("SELECT " + columns.join(',') + " FROM `" + table + "` s" + join + order),
              "Cannot inspect schema 3 preservation projection.");
      hash.addData(name.toUtf8());
      while (query.next()) {
         for (qsizetype index = 0; index < columns.size(); ++index) {
            const auto item = query.value(index);
            if (item.isNull()) { hash.addData(QByteArray("N;")); }
            else {
               const auto bytes = item.toByteArray();
               hash.addData(QByteArray::number(bytes.size()) + ':' + bytes + ';');
            }
         }
      }
      require(!query.lastError().isValid(), "Schema 3 preservation read was interrupted.");
   }
   return hash.result().toHex();
}

QString dateText(CivilDate date) {
   require(validCivilDate(date), "Migration calendar day is outside the schema date range.");
   return QDate(static_cast<int>(date.year()), static_cast<unsigned>(date.month()),
                static_cast<unsigned>(date.day())).toString(Qt::ISODate);
}

struct PreparedMigration {
   QJsonObject plan;
   QList<SeedAllocation> allocations;
};

PreparedMigration prepareMigration(QSqlDatabase database, const QString &dataset, const QString &fingerprint,
                                   const QString &zone, qint64 evaluationMilliseconds) {
   require(evaluationMilliseconds > 0, "Migration requires an explicit UTC evaluation instant.");
   const QtTimeZoneRules rules;
   const auto instant = CalendarInstant{TimeOfDay{evaluationMilliseconds}};
   const auto day = relativeDays(rules, zone.toStdString(), instant).today;
   const auto migrationDay = dateText(day);
   const auto digest = projectionDigest(database, false);
   PreparedMigration result;
   QHash<QString, QList<LegacyScheduleReceipt>> history;
   QSqlQuery receipts(database);
   require(receipts.exec("SELECT a.taskId,a.id,a.commandType,a.resultingRevision,a.compensatesCommandId,"
                         "a.reappliesCommandId,a.afterSnapshot,c.id,c.datasetId,c.taskId,c.localRevision,"
                         "c.payloadVersion,c.immutablePayload FROM CommandRecord a"
                         " LEFT JOIN LocalChange c ON a.operationId=c.operationId"
                         " WHERE a.taskId IS NOT NULL AND a.payloadVersion=3"
                         " ORDER BY CAST(a.taskId AS BINARY),a.resultingRevision,CAST(a.id AS BINARY)"),
           "Cannot read schema 3 scheduling history.");
   while (receipts.next()) {
      const auto task = receipts.value(0).toString();
      const auto id = receipts.value(1).toString();
      const auto revision = receipts.value(3).toLongLong();
      const auto payload = receipts.value(6).toString();
      require(receipts.value(7).toString() == id && receipts.value(8).toString() == dataset
              && receipts.value(9).toString() == task && receipts.value(10).toLongLong() == revision
              && receipts.value(11).toInt() == 3 && receipts.value(12).toString() == payload,
              "A schema 3 task receipt lacks its matching change record.");
      const auto parsed = QJsonDocument::fromJson(payload.toUtf8());
      require(parsed.isObject(), "Invalid schema 3 task receipt.");
      history[task].append({id, receipts.value(2).toString(), revision, receipts.value(4).toString(),
                             receipts.value(5).toString(), parsed.object()});
   }
   require(!receipts.lastError().isValid(), "Schema 3 scheduling history was interrupted.");
   receipts.finish();

   QJsonArray evidence;
   QSqlQuery tasks(database);
   require(tasks.exec("SELECT t.id,t.datasetId,t.lifecycleStatus,t.completedAt,t.createdAt,t.updatedAt,"
                      "t.deletedAt,t.localRevision,DATE_FORMAT(t.dueDate,'%Y-%m-%d'),t.priority,t.manualOrderKey,"
                      "l.contextId,c.id,c.deletedAt FROM Task t LEFT JOIN TaskContext l"
                      " ON t.datasetId=l.datasetId AND t.id=l.taskId AND l.deletedAt IS NULL"
                      " LEFT JOIN Context c ON l.datasetId=c.datasetId AND l.contextId=c.id"
                      " ORDER BY CAST(t.id AS BINARY)"), "Cannot read schema 3 tasks and primary contexts.");
   while (tasks.next()) {
      const auto task = tasks.value(0).toString();
      require(tasks.value(1).toString() == dataset && isUuid(task.toStdString())
              && (result.allocations.isEmpty() || result.allocations.back().taskId != task),
              "Invalid schema 3 task or duplicate live context.");
      const auto dueDate = tasks.value(8).toString();
      const auto complete = tasks.value(2).toString() == "completed";
      const auto createdAt = tasks.value(4).toLongLong();
      const auto updatedAt = tasks.value(5).toLongLong();
      const auto validEvent = [&](const QVariant &value) {
         return value.isNull() || (value.toLongLong() >= createdAt && value.toLongLong() <= updatedAt);
      };
      require((complete || tasks.value(2).toString() == "active")
              && complete == !tasks.value(3).isNull()
              && createdAt > 0 && updatedAt >= createdAt && tasks.value(7).toLongLong() > 0
              && validEvent(tasks.value(3)) && validEvent(tasks.value(6))
              && (tasks.value(11).isNull()
                  || (!tasks.value(12).isNull() && tasks.value(13).isNull() && tasks.value(6).isNull()))
              && (dueDate.isNull() || validWorkDate(dueDate.toStdString()))
              && validRank(tasks.value(10).toByteArray().toStdString()) && tasks.value(9).toLongLong() > 0,
              "Invalid source task scheduling values.");
      const auto action = legacyScheduleEvidence(dataset, task, tasks.value(7).toLongLong(), dueDate, history.take(task));
      const auto datasetDate = action
         ? dateText(civilAt(rules, zone.toStdString(), CalendarInstant{TimeOfDay{action->capturedAt}}).date) : QString{};
      QString state;
      QString reason;
      if (complete) {
         state = "satisfied";
         reason = "completedRepresentative";
      } else if (!tasks.value(6).isNull()) {
         state = "unallocated";
         reason = "tombstone";
      } else if (dueDate.isNull()) {
         state = "unallocated";
         reason = "undated";
      } else if (action && (action->capturedDate == migrationDay) == (datasetDate == migrationDay)) {
         const bool applicable = datasetDate == migrationDay;
         state = applicable ? "unallocated" : "allocated";
         reason = applicable ? "confirmedDoneForToday" : "confirmedOutsideMigrationDay";
      } else {
         state = "review";
         reason = action ? "recordedActionNeedsDayPolicy" : "noApplicableActionPolicy";
      }
      const auto id = QUuid::createUuidV5(ALLOCATION_NAMESPACE, (dataset + ':' + task).toUtf8()).toString(QUuid::WithoutBraces);
      result.allocations.append({id, task, tasks.value(11), tasks.value(9), tasks.value(10), state,
                                 tasks.value(3), tasks.value(4), tasks.value(5), tasks.value(6)});
      QJsonObject row{{"taskId", task}, {"allocationId", id}, {"status", state}, {"reason", reason}};
      if (action) {
         row["legacyDate"] = action->capturedDate;
         row["legacyZone"] = action->capturedZone;
         row["legacyCapturedAt"] = QString::number(action->capturedAt);
         row["datasetDateAtAction"] = datasetDate;
      }
      evidence.append(row);
   }
   require(!tasks.lastError().isValid() && history.isEmpty(), "Unmatched or interrupted schema 3 source rows.");
   result.plan = {{"format", 1}, {"database", database.databaseName()}, {"port", database.port()},
                  {"datasetId", dataset}, {"baselineFingerprint", fingerprint},
                  {"sourceDigest", QString::fromLatin1(digest)}, {"calendarZone", zone},
                  {"evaluationMilliseconds", QString::number(evaluationMilliseconds)},
                  {"migrationDay", migrationDay}, {"tasks", evidence},
                  {"migrationChecksum", QString::fromLatin1(QCryptographicHash::hash(
                     MigrationRunner::migrationSql(4), QCryptographicHash::Sha256).toHex())}};
   return result;
}

void validateSeeds(QSqlDatabase database, const QList<SeedAllocation> &seeds) {
   QSqlQuery query(database);
   require(query.exec("SELECT id,taskId,contextId,priority,manualOrderKey,allocationStatus,resolvedAt,createdAt,"
                      "updatedAt,deletedAt,scheduledDate,resolvedEffectiveDate,resolvedDateSource,replacesAllocationId,"
                      "localRevision FROM Allocation ORDER BY CAST(taskId AS BINARY)"),
           "Cannot verify migrated allocations.");
   for (const auto &seed : seeds) {
      require(query.next() && query.value(0).toString() == seed.id && query.value(1).toString() == seed.taskId
              && query.value(2).isNull() == seed.contextId.isNull() && query.value(2) == seed.contextId
              && query.value(3).toLongLong() == seed.priority.toLongLong()
              && query.value(4).toByteArray() == seed.rank.toByteArray() && query.value(5).toString() == seed.status
              && query.value(6).isNull() == seed.completedAt.isNull() && query.value(6) == seed.completedAt
              && query.value(7) == seed.createdAt && query.value(8) == seed.updatedAt
              && query.value(9).isNull() == seed.deletedAt.isNull() && query.value(9) == seed.deletedAt
              && query.value(10).isNull() && query.value(11).isNull() && query.value(13).isNull()
              && query.value(14).toInt() == 1
              && (seed.status == "satisfied" ? query.value(12).toString() == "unknown" : query.value(12).isNull()),
              "Migrated allocations differ from the reviewed source projection.");
   }
   require(!query.next() && !query.lastError().isValid(), "Unexpected rows in migrated allocations.");
}

void validateDefaults(QSqlDatabase database, const QString &dataset, const QString &zone, qint64 startedAt) {
   QSqlQuery query(database);
   require(query.exec("SELECT datasetId,calendarZone,firstWeekday,workingDayMask,dailyCapacity,updatedAt,localRevision"
                      " FROM DatasetPlanning") && query.next()
           && query.value(0).toString() == dataset && query.value(1).toString() == zone
           && query.value(2).toInt() == 7 && query.value(3).toInt() == 31 && query.value(4).isNull()
           && query.value(5).toLongLong() == startedAt && query.value(6).toInt() == 1
           && !query.next() && !query.lastError().isValid(), "Migrated planning defaults differ.");
   require(query.exec("SELECT id,name,createdAt,updatedAt,deletedAt,localRevision FROM ApplicationUser")
           && query.next() && query.value(0).toString() == DEFAULT_USER_ID && query.value(1).toString() == "Default"
           && query.value(2).toLongLong() == startedAt && query.value(3).toLongLong() == startedAt
           && query.value(4).isNull() && query.value(5).toInt() == 1 && !query.next()
           && !query.lastError().isValid(), "Migrated default user differs.");
   for (const auto &sql : {
        "SELECT COUNT(*) FROM Task WHERE dueTime IS NOT NULL OR dueTimeMode IS NOT NULL OR dueTimeZone IS NOT NULL",
        "SELECT COUNT(*) FROM Context WHERE dailyCapacity IS NOT NULL",
        "SELECT COUNT(*) FROM WorkEntry WHERE allocationId IS NOT NULL",
        "SELECT COUNT(*) FROM CommandRecord WHERE allocationId IS NOT NULL",
        "SELECT COUNT(*) FROM LocalChange WHERE allocationId IS NOT NULL",
        "SELECT COUNT(*) FROM UserPreference"}) {
      require(query.exec(sql) && query.next() && query.value(0).toLongLong() == 0, "Unexpected new values in legacy rows.");
   }
}

void insertSeeds(QSqlDatabase database, const QList<SeedAllocation> &seeds, const QString &dataset,
                 const QString &zone, qint64 startedAt) {
   QSqlQuery query(database);
   require(query.prepare("INSERT INTO Allocation (id,datasetId,taskId,contextId,priority,manualOrderKey,allocationStatus,"
                         "resolvedAt,resolvedDateSource,createdAt,updatedAt,deletedAt,localRevision)"
                         " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,1)"), "Cannot prepare initial allocations.");
   for (const auto &seed : seeds) {
      query.bindValue(0, seed.id);
      query.bindValue(1, dataset);
      query.bindValue(2, seed.taskId);
      query.bindValue(3, seed.contextId);
      query.bindValue(4, seed.priority);
      query.bindValue(5, seed.rank);
      query.bindValue(6, seed.status);
      query.bindValue(7, seed.completedAt);
      query.bindValue(8, seed.status == "satisfied" ? QString("unknown") : QString{});
      query.bindValue(9, seed.createdAt);
      query.bindValue(10, seed.updatedAt);
      query.bindValue(11, seed.deletedAt);
      require(query.exec() && query.numRowsAffected() == 1, "Initial allocation insert failed.");
   }
   query.prepare("INSERT INTO DatasetPlanning (datasetId,calendarZone,updatedAt,localRevision) VALUES (?,?,?,1)");
   query.addBindValue(dataset);
   query.addBindValue(zone);
   query.addBindValue(startedAt);
   require(query.exec() && query.numRowsAffected() == 1, "Dataset planning insert failed.");
   query.prepare("INSERT INTO ApplicationUser (id,name,createdAt,updatedAt,localRevision) VALUES (?,'Default',?,?,1)");
   query.addBindValue(DEFAULT_USER_ID);
   query.addBindValue(startedAt);
   query.addBindValue(startedAt);
   require(query.exec() && query.numRowsAffected() == 1, "Default user insert failed.");
}

}

QJsonObject MigrationRunner::planSchema4(const QString &calendarZone, qint64 evaluationMilliseconds) {
   require(database.databaseName() == "taskcompass_phase14_test", "004 planning requires the dedicated isolated fixture.");
   MutationLease mutation(database, 0);
   const auto dataset = QString::fromStdString(verify(3));
   return prepareMigration(database, dataset, fingerprint(3), calendarZone, evaluationMilliseconds).plan;
}

void MigrationRunner::applySchema4(const QJsonObject &reviewedPlan, const QString &backupSha256) {
   static const QRegularExpression SHA256("^[0-9a-f]{64}$");
   require(database.databaseName() == "taskcompass_phase14_test"
           && database.userName() == "taskcompass_phase14_migrate" && SHA256.match(backupSha256).hasMatch(),
           "004 requires the dedicated isolated migrator and verified backup evidence.");
   requireIdentity(true);
   QSqlQuery query(database);
   require(query.exec("SELECT GET_LOCK(CONCAT('TaskCompassMigration:',DATABASE()),0)") && query.next()
           && query.value(0).toInt() == 1, "Another migration owns this schema.");
   struct Release {
      QSqlDatabase database;
      ~Release() { QSqlQuery query(database); query.exec("SELECT RELEASE_LOCK(CONCAT('TaskCompassMigration:',DATABASE()))"); }
   } release{database};
   query.finish();
   MutationLease mutation(database, 0);
   const auto dataset = QString::fromStdString(verify(3));
   const auto baselineFingerprint = fingerprint(3);
   const auto zone = reviewedPlan["calendarZone"].toString();
   bool valid = false;
   const auto evaluation = reviewedPlan["evaluationMilliseconds"].toString().toLongLong(&valid);
   require(valid, "004 review plan lacks an evaluation instant.");
   const auto prepared = prepareMigration(database, dataset, baselineFingerprint, zone, evaluation);
   require(prepared.plan == reviewedPlan, "004 plan no longer describes the selected source and migration decisions.");
   require(std::ranges::none_of(prepared.allocations, [](const auto &seed) { return seed.status == "review"; }),
           "004 legacy scheduling policy requires explicit review before any structural change.");
   const auto originalDigest = reviewedPlan["sourceDigest"].toString().toLatin1();
   const auto checksum = reviewedPlan["migrationChecksum"].toString();
   const auto statements = migrationStatements(4);
   require(statements.size() == EXPANSION_STATEMENTS + 2,
           "Unexpected migration 004 statement count.");
   const auto startedAt = QDateTime::currentMSecsSinceEpoch();
   query.prepare("INSERT INTO MigrationAttempt (version,checksum,baselineFingerprint,startedAt,completedAt,lastCompletedStep,"
                 "attemptState) VALUES (4,?,?,?,NULL,1,'running')");
   query.addBindValue(checksum);
   query.addBindValue(baselineFingerprint);
   query.addBindValue(startedAt);
   require(query.exec() && query.numRowsAffected() == 1, "004 journal reservation outcome unknown. Inspect before retry.");
   int step = 1;
   const auto checkpoint = [&] { if (afterStep) { afterStep(step); } };
   const auto advance = [&] {
      query.prepare("UPDATE MigrationAttempt SET lastCompletedStep=? WHERE version=4 AND checksum=?"
                    " AND lastCompletedStep=? AND attemptState='running'");
      query.addBindValue(step + 1);
      query.addBindValue(checksum);
      query.addBindValue(step);
      require(query.exec() && query.numRowsAffected() == 1, "004 journal checkpoint was not acknowledged.");
      ++step;
   };
   const auto ddl = [&](int index) {
      if (!query.exec(statements[index])) {
         const auto code = query.lastError().nativeErrorCode().toInt();
         throw std::runtime_error(QString("004 DDL %1 failed (MariaDB code %2). Preserve and inspect.")
                                  .arg(index + 1).arg(code).toStdString());
      }
      if (afterStep) { afterStep(-(index + 1)); }
      advance();
      checkpoint();
   };
   bool commitUncertain = false;
   try {
      checkpoint();
      for (int index = 0; index < EXPANSION_STATEMENTS; ++index) { ddl(index); }
      require(database.transaction(), "Cannot start 004 data transformation.");
      insertSeeds(database, prepared.allocations, dataset, zone, startedAt);
      if (afterStep) { afterStep(17); }
      advance();
      commitUncertain = true;
      require(database.commit(), "004 transformation outcome unknown. Inspect the journal and rows before recovery.");
      commitUncertain = false;
      checkpoint();
      validateSeeds(database, prepared.allocations);
      validateDefaults(database, dataset, zone, startedAt);
      require(projectionDigest(database, false) == originalDigest, "Original schema 3 data changed during expansion or transformation.");
      advance();
      checkpoint();
      for (int index = EXPANSION_STATEMENTS; index < statements.size(); ++index) { ddl(index); }
      require(step == SCHEMA_4_FINAL_STEP, "004 checkpoint count differs from the reviewed plan.");
      requireShape(4);
      validateSeeds(database, prepared.allocations);
      require(projectionDigest(database, true) == originalDigest, "Original schema 3 projection changed during retirement.");
      const auto finalFingerprint = fingerprint(4);
      require(database.transaction(), "Cannot start 004 version publication.");
      query.prepare("INSERT INTO SchemaMigration (version,checksum,schemaFingerprint,appliedAt) VALUES (4,?,?,?)");
      query.addBindValue(checksum);
      query.addBindValue(finalFingerprint);
      query.addBindValue(startedAt);
      require(query.exec() && query.numRowsAffected() == 1, "Cannot write schema 4 version metadata.");
      query.prepare("UPDATE MigrationAttempt SET completedAt=?,attemptState='completed'"
                    " WHERE version=4 AND checksum=? AND attemptState='running' AND lastCompletedStep=?");
      query.addBindValue(std::max(startedAt, QDateTime::currentMSecsSinceEpoch()));
      query.addBindValue(checksum);
      query.addBindValue(SCHEMA_4_FINAL_STEP);
      require(query.exec() && query.numRowsAffected() == 1, "Cannot complete 004 journal.");
      if (afterStep) { afterStep(15); }
      commitUncertain = true;
      require(database.commit(), "004 version publication outcome unknown. Inspect before attempting recovery.");
      if (afterStep) { afterStep(16); }
      require(QString::fromStdString(verify(4)) == dataset, "Schema 4 postconditions failed.");
   } catch (...) {
      database.rollback();
      if (!commitUncertain && database.isOpen()) {
         query.prepare("UPDATE MigrationAttempt SET attemptState='failed' WHERE version=4 AND checksum=? AND attemptState='running'");
         query.addBindValue(checksum);
         query.exec();
      }
      throw;
   }
}

}

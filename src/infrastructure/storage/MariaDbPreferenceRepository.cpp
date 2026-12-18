// SPDX-License-Identifier: GPL-3.0-or-later
#include "MariaDbPreferenceRepository.h"

#include "MigrationRunner.h"
#include "MutationLease.h"

#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonParseError>
#include <QSqlError>
#include <QSqlQuery>

#include <limits>
#include <stdexcept>

namespace taskcompass {
namespace {

void require(bool valid, const char *message) {
   if (!valid) { throw std::runtime_error(message); }
}

std::optional<Timestamp> optionalTimestamp(const QSqlQuery &query, int column) {
   if (query.value(column).isNull()) { return {}; }
   return query.value(column).toLongLong();
}

UserPreference preferenceFromRow(const QSqlQuery &query) {
   UserPreference value;
   value.id = query.value(0).toString().toStdString();
   value.userId = query.value(1).toString().toStdString();
   if (!query.value(2).isNull()) { value.scope.datasetId = query.value(2).toString().toStdString(); }
   if (!query.value(3).isNull()) { value.scope.applicationId = query.value(3).toString().toStdString(); }
   value.key = query.value(4).toString().toStdString();
   value.valueVersion = query.value(5).toInt();
   value.jsonValue = query.value(6).toString().toStdString();
   value.createdAt = query.value(7).toLongLong();
   value.updatedAt = query.value(8).toLongLong();
   value.deletedAt = optionalTimestamp(query, 9);
   value.localRevision = query.value(10).toLongLong();
   validateUserPreference(value);
   if (!MariaDbPreferenceRepository::isValidJsonValue(value.jsonValue)) {
      throw std::runtime_error("Stored preference contains invalid JSON.");
   }
   return value;
}

QString preferenceSelect() {
   return "SELECT id,userId,datasetId,applicationId,preferenceKey,valueVersion,preferenceValue,"
          "createdAt,updatedAt,deletedAt,localRevision FROM UserPreference";
}

void bindScope(QSqlQuery &query, const UserPreference &value) {
   query.addBindValue(QString::fromStdString(value.userId));
   query.addBindValue(value.scope.datasetId ? QVariant(QString::fromStdString(*value.scope.datasetId))
                                             : QVariant(QMetaType::fromType<QString>()));
   query.addBindValue(value.scope.applicationId ? QVariant(QString::fromStdString(*value.scope.applicationId))
                                                 : QVariant(QMetaType::fromType<QString>()));
   query.addBindValue(QString::fromStdString(value.key));
}

}

bool MariaDbPreferenceRepository::isValidJsonValue(const std::string &value) {
   QJsonParseError error;
   const auto wrapped = QJsonDocument::fromJson(QByteArray("[") + QByteArray::fromStdString(value) + "]", &error);
   return error.error == QJsonParseError::NoError && wrapped.isArray() && wrapped.array().size() == 1;
}

MariaDbPreferenceRepository::MariaDbPreferenceRepository(QSqlDatabase database, std::string datasetId)
   : database(database), datasetId(std::move(datasetId)) {
   require(isUuid(this->datasetId), "Invalid preference repository dataset.");
}

void MariaDbPreferenceRepository::requireSchema4() {
   MigrationRunner runner(database);
   require(runner.verify() == datasetId && runner.verifiedVersion() == 4,
           "Preference repository requires the verified schema 4 dataset.");
}

ApplicationUser MariaDbPreferenceRepository::defaultUser() {
   const auto result = user(DEFAULT_APPLICATION_USER_ID);
   require(result.has_value(), "Persistent default application user is unavailable.");
   return *result;
}

std::optional<ApplicationUser> MariaDbPreferenceRepository::user(const std::string &userId) {
   require(isUuid(userId), "Invalid application user identity.");
   MutationLease lease(database);
   requireSchema4();
   QSqlQuery query(database);
   query.prepare("SELECT id,name,createdAt,updatedAt,deletedAt,localRevision FROM ApplicationUser WHERE id=?");
   query.addBindValue(QString::fromStdString(userId));
   require(query.exec(), "Cannot read application user identity.");
   if (!query.next()) { require(!query.lastError().isValid(), "Application user lookup was interrupted."); return {}; }
   ApplicationUser user{query.value(0).toString().toStdString(), query.value(1).toString().toStdString(),
      query.value(2).toLongLong(), query.value(3).toLongLong(), optionalTimestamp(query, 4), query.value(5).toLongLong()};
   require(!query.next() && !query.lastError().isValid(), "Default application user identity is ambiguous.");
   validateApplicationUser(user);
   return user;
}

std::vector<UserPreference> MariaDbPreferenceRepository::preferences(const std::string &userId) {
   require(isUuid(userId), "Invalid preference user identity.");
   MutationLease lease(database);
   requireSchema4();
   QSqlQuery query(database);
   query.prepare(preferenceSelect() + " WHERE userId=? ORDER BY updatedAt,id");
   query.addBindValue(QString::fromStdString(userId));
   require(query.exec(), "Cannot read scoped preferences.");
   std::vector<UserPreference> result;
   while (query.next()) { result.push_back(preferenceFromRow(query)); }
   require(!query.lastError().isValid(), "Preference read was interrupted.");
   return result;
}

void MariaDbPreferenceRepository::writePreferences(const std::vector<PreferenceMutation> &mutations) {
   if (mutations.empty()) { return; }
   MutationLease lease(database);
   requireSchema4();
   require(database.transaction(), "Cannot start atomic preference update.");
   try {
      for (const auto &mutation : mutations) {
         const auto &value = mutation.value;
         validateUserPreference(value);
         require(mutation.expectedRevision >= 0
                 && mutation.expectedRevision < std::numeric_limits<std::int64_t>::max()
                 && value.localRevision == mutation.expectedRevision + 1,
                 "Preference write has an invalid expected revision transition.");
         require(isValidJsonValue(value.jsonValue), "Preference value is not one valid JSON value.");
         QSqlQuery current(database);
         current.prepare(preferenceSelect() + " WHERE userId=? AND datasetId <=> ? AND applicationId <=> ?"
                         " AND preferenceKey=? AND deletedAt IS NULL FOR UPDATE");
         bindScope(current, value);
         require(current.exec(), "Cannot lock the preference revision.");
         const bool found = current.next();
         const auto row = found ? std::optional<UserPreference>{preferenceFromRow(current)} : std::nullopt;
         require(!current.next() && !current.lastError().isValid(), "Preference scope and key are ambiguous.");
         require((mutation.expectedRevision == 0 && !row)
                 || (row && row->id == value.id && row->localRevision == mutation.expectedRevision),
                 "Preference revision conflict; reload before retrying.");
         if (row) {
            require(value.createdAt == row->createdAt && value.updatedAt >= row->updatedAt,
                    "Preference update changed creation time or moved its modification time backwards.");
         }
         QSqlQuery write(database);
         if (mutation.expectedRevision == 0) {
            write.prepare("INSERT INTO UserPreference (id,userId,datasetId,applicationId,preferenceKey,valueVersion,"
                          "preferenceValue,createdAt,updatedAt,deletedAt,localRevision) VALUES (?,?,?,?,?,?,?,?,?,?,?)");
            write.addBindValue(QString::fromStdString(value.id));
            write.addBindValue(QString::fromStdString(value.userId));
            write.addBindValue(value.scope.datasetId ? QVariant(QString::fromStdString(*value.scope.datasetId))
                                                      : QVariant(QMetaType::fromType<QString>()));
            write.addBindValue(value.scope.applicationId ? QVariant(QString::fromStdString(*value.scope.applicationId))
                                                          : QVariant(QMetaType::fromType<QString>()));
            write.addBindValue(QString::fromStdString(value.key));
            write.addBindValue(value.valueVersion);
            write.addBindValue(QString::fromStdString(value.jsonValue));
            write.addBindValue(QVariant::fromValue<qlonglong>(value.createdAt));
            write.addBindValue(QVariant::fromValue<qlonglong>(value.updatedAt));
            write.addBindValue(value.deletedAt ? QVariant::fromValue<qlonglong>(*value.deletedAt)
                                                : QVariant(QMetaType::fromType<qlonglong>()));
            write.addBindValue(QVariant::fromValue<qlonglong>(value.localRevision));
         } else {
            write.prepare("UPDATE UserPreference SET valueVersion=?,preferenceValue=?,updatedAt=?,deletedAt=?,localRevision=?"
                          " WHERE id=? AND userId=? AND localRevision=? AND deletedAt IS NULL");
            write.addBindValue(value.valueVersion);
            write.addBindValue(QString::fromStdString(value.jsonValue));
            write.addBindValue(QVariant::fromValue<qlonglong>(value.updatedAt));
            write.addBindValue(value.deletedAt ? QVariant::fromValue<qlonglong>(*value.deletedAt)
                                                : QVariant(QMetaType::fromType<qlonglong>()));
            write.addBindValue(QVariant::fromValue<qlonglong>(value.localRevision));
            write.addBindValue(QString::fromStdString(value.id));
            write.addBindValue(QString::fromStdString(value.userId));
            write.addBindValue(QVariant::fromValue<qlonglong>(mutation.expectedRevision));
         }
         if (!write.exec()) {
            const auto error = write.lastError();
            throw std::runtime_error("Preference SQL write failed (database error code "
                                     + error.nativeErrorCode().toStdString()
                                     + "); verify the runtime grant and preserve the current state.");
         }
         require(write.numRowsAffected() == 1,
                 "Atomic preference write affected no row at its expected revision; reload before retrying.");
      }
      require(database.commit(), "Preference commit outcome is unknown; reload values before another write.");
   } catch (...) { database.rollback(); throw; }
}

DatasetPlanning MariaDbPreferenceRepository::planning(const std::string &requestedDataset) {
   require(requestedDataset == datasetId, "Planning request belongs to another configured dataset.");
   MutationLease lease(database);
   requireSchema4();
   QSqlQuery query(database);
   query.prepare("SELECT datasetId,calendarZone,firstWeekday,workingDayMask,dailyCapacity,updatedAt,localRevision"
                 " FROM DatasetPlanning WHERE datasetId=?");
   query.addBindValue(QString::fromStdString(datasetId));
   require(query.exec() && query.next(), "Dataset planning settings are unavailable.");
   DatasetPlanning value{query.value(0).toString().toStdString(), query.value(1).toString().toStdString(),
      query.value(2).toInt(), query.value(3).toUInt(),
      query.value(4).isNull() ? std::optional<std::int64_t>{} : std::optional<std::int64_t>{query.value(4).toLongLong()},
      query.value(5).toLongLong(), query.value(6).toLongLong()};
   require(!query.next() && !query.lastError().isValid(), "Dataset planning identity is ambiguous.");
   validateDatasetPlanning(value);
   return value;
}

DatasetPlanning MariaDbPreferenceRepository::updatePlanning(const DatasetPlanning &value, std::int64_t expectedRevision) {
   validateDatasetPlanning(value);
   require(value.datasetId == datasetId && expectedRevision > 0
           && expectedRevision < std::numeric_limits<std::int64_t>::max()
           && value.localRevision == expectedRevision + 1,
           "Planning update has an invalid target or revision.");
   MutationLease lease(database);
   requireSchema4();
   require(database.transaction(), "Cannot start planning update.");
   try {
      QSqlQuery query(database);
      query.prepare("UPDATE DatasetPlanning SET calendarZone=?,firstWeekday=?,workingDayMask=?,dailyCapacity=?,"
                    "updatedAt=?,localRevision=? WHERE datasetId=? AND localRevision=? AND updatedAt<=?");
      query.addBindValue(QString::fromStdString(value.calendarZone));
      query.addBindValue(value.firstWeekday);
      query.addBindValue(value.workingDayMask);
      query.addBindValue(value.dailyCapacity ? QVariant::fromValue<qlonglong>(*value.dailyCapacity)
                                             : QVariant(QMetaType::fromType<qlonglong>()));
      query.addBindValue(QVariant::fromValue<qlonglong>(value.updatedAt));
      query.addBindValue(QVariant::fromValue<qlonglong>(value.localRevision));
      query.addBindValue(QString::fromStdString(datasetId));
      query.addBindValue(QVariant::fromValue<qlonglong>(expectedRevision));
      query.addBindValue(QVariant::fromValue<qlonglong>(value.updatedAt));
      require(query.exec() && query.numRowsAffected() == 1, "Dataset planning revision conflict.");
      require(database.commit(), "Planning commit outcome is unknown; reload before retrying.");
   } catch (...) { database.rollback(); throw; }
   return value;
}

}

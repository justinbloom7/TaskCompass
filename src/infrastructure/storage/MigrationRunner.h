#pragma once

#include <QByteArray>
#include <QJsonObject>
#include <QSqlDatabase>
#include <QString>
#include <QStringList>
#include <string>
#include <functional>

namespace taskcompass {

class MigrationRunner {
public:
   static constexpr int SCHEMA_4_PLAN_FORMAT = 2;
   explicit MigrationRunner(QSqlDatabase database, std::function<void(int)> afterStep = {});
   // Explicit caller consent is enforced by the separate CLI; never called by GUI.
   void applyInitial();
   void applyToVersion(int version);
   void applyContexts(const std::string &expectedDataset, const QString &expectedFingerprint);
   QJsonObject planSchema4(const QString &calendarZone, qint64 evaluationMilliseconds);
   void applySchema4(const QJsonObject &reviewedPlan, const QString &backupSha256);
   std::string verify(int requiredVersion = 0); // Read-only; returns the singleton dataset UUID.
   static QByteArray migrationSql(int version = 1);
   static QStringList migrationStatements(int version);
   static QStringList tableNamesForVersion(int version);
   int verifiedVersion() const { return currentVersion; }

private:
   static constexpr int SCHEMA_4_FINAL_STEP = 14;
   void requireIdentity(bool writing);
   QString fingerprint(int version = 1);
   void requireShape(int version);
   QByteArray legacyDataDigest();
   QByteArray schema2DataDigest();
   void requireSchema3Modes();
   QSqlDatabase database;
   int currentVersion = 0;
   std::function<void(int)> afterStep;
};

}

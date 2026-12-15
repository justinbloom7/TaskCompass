#include "PersistentTaskWindow.h"
#include "infrastructure/storage/DatabaseConnection.h"
#include "infrastructure/storage/MigrationRunner.h"
#include "infrastructure/storage/MariaDbWorkspaceRepository.h"
#include "infrastructure/storage/MariaDbPreferenceRepository.h"
#include "infrastructure/calendar/QtTimeZoneRules.h"

#include <QApplication>
#include <QCommandLineParser>
#include <QDateTime>
#include <QFile>
#include <QTimeZone>
#include <QUuid>
#include <memory>

int main(int argc, char *argv[]) {
   QApplication application(argc, argv);
   QCoreApplication::setOrganizationName("TaskCompass");
   QCoreApplication::setApplicationName("TaskCompass");
   QCommandLineParser parser;
   parser.setApplicationDescription("Persistent TaskCompass desktop. Requires an explicitly migrated schema 4 database; never runs migrations.");
   parser.addHelpOption();
   QCommandLineOption evaluationInstantOption("evaluation-instant-ms", "Use a fixed UTC evaluation instant for isolated acceptance scenarios.", "epoch-ms");
   QCommandLineOption evaluationClockFileOption("evaluation-clock-file", "Read UTC epoch milliseconds from this owner-controlled local test clock file.", "path");
   parser.addOption(evaluationInstantOption);
   parser.addOption(evaluationClockFileOption);
   parser.process(application);
   if (parser.isSet(evaluationInstantOption) && parser.isSet(evaluationClockFileOption)) {
      qCritical("Choose only one evaluation clock option.");
      return 2;
   }
   bool validEvaluationInstant = false;
   const auto evaluationInstant = parser.value(evaluationInstantOption).toLongLong(&validEvaluationInstant);
   if (parser.isSet(evaluationInstantOption) && (!validEvaluationInstant || evaluationInstant <= 0)) {
      qCritical("--evaluation-instant-ms requires a positive UTC epoch-millisecond value.");
      return 2;
   }
   const auto evaluationClockPath = parser.value(evaluationClockFileOption);
   const taskcompass::CommandService::Clock clock = parser.isSet(evaluationClockFileOption)
      ? taskcompass::CommandService::Clock([evaluationClockPath] {
           QFile file(evaluationClockPath);
           if (!file.open(QIODevice::ReadOnly)) { throw std::runtime_error("Cannot read the owner-controlled evaluation clock file."); }
           bool valid = false;
           const auto value = QString::fromLatin1(file.readAll().trimmed()).toLongLong(&valid);
           if (!valid || value <= 0) { throw std::runtime_error("Evaluation clock file must contain a positive UTC epoch-millisecond integer."); }
           return value;
        })
      : parser.isSet(evaluationInstantOption)
         ? taskcompass::CommandService::Clock([evaluationInstant] { return evaluationInstant; })
         : taskcompass::CommandService::Clock([] { return QDateTime::currentMSecsSinceEpoch(); });
   PersistentTaskWindow window([clock]() {
      auto session = std::make_unique<PersistentTaskSession>();
      const auto config = taskcompass::DatabaseConfig::fromEnvironment();
      const bool approvedRuntime = config.user == "taskcompass_app"
         || config.user == "taskcompass_phase13_app"
         || (config.databaseName == "taskcompass_phase14_test"
             && config.user == "taskcompass_phase14_app");
      if (!approvedRuntime) {
         throw std::runtime_error("The desktop requires the configured TaskCompass runtime account.");
      }
      auto connection = std::make_shared<taskcompass::DatabaseConnection>(config);
      taskcompass::MigrationRunner migration(connection->database());
      const auto datasetId = migration.verify();
      if (migration.verifiedVersion() != 4) {
         throw std::runtime_error("This desktop requires the explicitly migrated schema 4 workspace.");
      }
      session->connectionLifetime = connection;
      session->datasetId = datasetId;
      session->workspaceRepository = std::make_unique<taskcompass::MariaDbWorkspaceRepository>(connection->database(), datasetId);
      session->preferenceRepository = std::make_unique<taskcompass::MariaDbPreferenceRepository>(connection->database(), datasetId);
      session->preferences = std::make_unique<taskcompass::PreferenceService>(*session->preferenceRepository,
         []() { return QUuid::createUuid().toString(QUuid::WithoutBraces).toStdString(); });
      session->timeZoneRules = std::make_shared<taskcompass::QtTimeZoneRules>();
      session->commands = std::make_unique<taskcompass::CommandService>(*session->workspaceRepository, datasetId,
                                                                    clock,
                                                                    []() { return QUuid::createUuid().toString(QUuid::WithoutBraces).toStdString(); }, session->timeZoneRules.get());
      auto *workspaceRepository = session->workspaceRepository.get();
      auto *commands = session->commands.get();
      session->reconcileCurrentDay = [workspaceRepository, commands, clock]() {
         const auto workspace = workspaceRepository->read();
         const auto now = clock();
         const auto zone = QString::fromStdString(workspace.calendarZone);
         const QTimeZone timeZone(zone.toUtf8());
         if (!timeZone.isValid() || now <= 0) {
            throw std::runtime_error("Missed reconciliation requires the persisted dataset calendar zone.");
         }
         const auto date = QDateTime::fromMSecsSinceEpoch(now, timeZone).date().toString(Qt::ISODate).toStdString();
         commands->reconcileMissed({date, workspace.calendarZone, now});
      };
      session->connectionLifetime = std::move(connection);
      return session;
   }, nullptr, clock, parser.isSet(evaluationClockFileOption));
   window.show();
   return application.exec();
}

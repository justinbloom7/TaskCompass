#include "DatabaseConnection.h"
#include "MigrationRunner.h"
#include "domain/Task.h"

#include <QCommandLineParser>
#include <QCoreApplication>
#include <QCryptographicHash>
#include <QFile>
#include <QJsonDocument>
#include <QRegularExpression>
#include <QTextStream>

#include <cstdlib>
#include <exception>
#ifdef Q_OS_WIN
#include <fcntl.h>
#include <io.h>
#endif

namespace {

void require(bool valid, const char *message) {
   if (!valid) { throw std::runtime_error(message); }
}

bool reviewedSha256(const QString &digest) {
   static const QRegularExpression SHA256("^[0-9a-f]{64}$");
   return SHA256.match(digest).hasMatch();
}

QByteArray reviewedFileDigest(const QString &filename) {
   QFile file(filename);
   QCryptographicHash digest(QCryptographicHash::Sha256);
   require(file.open(QIODevice::ReadOnly) && digest.addData(&file), "Cannot hash the reviewed backup file.");
   return digest.result().toHex();
}

QJsonObject readPlan(const QString &filename, const QString &expectedSha) {
   QFile file(filename);
   require(file.open(QIODevice::ReadOnly), "Cannot read the reviewed 004 plan.");
   const auto bytes = file.readAll();
   require(file.error() == QFile::NoError && QCryptographicHash::hash(bytes, QCryptographicHash::Sha256).toHex() == expectedSha.toLatin1(),
           "004 plan SHA-256 differs from reviewed evidence.");
   const auto plan = QJsonDocument::fromJson(bytes);
   require(plan.isObject(), "004 plan is not a valid JSON object.");
   require(plan.object()["format"] == taskcompass::MigrationRunner::SCHEMA_4_PLAN_FORMAT,
           "004 plan format is superseded or unsupported. Regenerate and review the source plan.");
   return plan.object();
}

void writeExact(const QByteArray &bytes) {
#ifdef Q_OS_WIN
   require(_setmode(_fileno(stdout), _O_BINARY) != -1, "Cannot set binary output for canonical evidence.");
#endif
   QFile output;
   require(output.open(stdout, QIODevice::WriteOnly) && output.write(bytes) == bytes.size() && output.flush(),
           "Could not emit canonical bytes.");
}

}

int main(int argc, char *argv[]) {
   QCoreApplication application(argc, argv);
   QCommandLineParser parser;
   parser.setApplicationDescription("Explicit TaskCompass schema tool. Default prints SQL only; never provisions accounts.");
   parser.addHelpOption();
   parser.addOption({"apply", "Apply the explicit target to the configured isolated database (operator approval required)."});
   parser.addOption({"verify", "Read-only schema/version verification."});
   parser.addOption({"integration", "Use TASKCOMPASS_TEST_DB_* and taskcompass_integration, not development configuration."});
   parser.addOption({"phase12-test", "Use only the separately approved taskcompass_phase12_test target."});
   parser.addOption({"phase13-test", "Use only the separately approved taskcompass_phase13_test target."});
   parser.addOption({"phase14-test", "Use only the separately approved taskcompass_phase14_test target."});
   parser.addOption({"expected-dataset", "Reviewed schema-2 dataset UUID for migration 003.", "uuid"});
   parser.addOption({"expected-baseline-fingerprint", "Reviewed schema-2 fingerprint for migration 003.", "sha256"});
   parser.addOption({"to-version", "Explicit migration/verification target 1–4 (apply defaults to 1).", "version"});
   parser.addOption({"print-migration", "Print one embedded migration without connecting.", "version"});
   parser.addOption({"plan-004", "Inspect an isolated schema 3 and emit a reviewable 004 plan."});
   parser.addOption({"calendar-zone", "Explicit authoritative dataset IANA time zone for the 004 plan.", "iana"});
   parser.addOption({"evaluation-ms", "Explicit evaluation instant for the 004 plan, UTC Unix milliseconds.", "milliseconds"});
   parser.addOption({"reviewed-plan", "Exact reviewed 004 plan bytes.", "file"});
   parser.addOption({"expected-plan-sha256", "Reviewed SHA-256 of the exact 004 plan.", "sha256"});
   parser.addOption({"reviewed-backup", "Exact verified schema 3 backup bytes.", "file"});
   parser.addOption({"expected-backup-sha256", "SHA-256 of the backup that passed isolated restoration verification.", "sha256"});
   parser.addOption({"interrupt-004-at", "Isolated fault fixture only. Exit at the selected 004 checkpoint.", "step"});
   parser.process(application);
   try {
      const bool phase13 = parser.isSet("phase13-test");
      const bool phase14 = parser.isSet("phase14-test");
      const bool plan004 = parser.isSet("plan-004");
      const bool apply = parser.isSet("apply");
      const bool verify = parser.isSet("verify");
      require(parser.isSet("integration") + parser.isSet("phase12-test") + phase13 + phase14 <= 1,
              "Choose one explicit test target.");
      require(apply + verify + plan004 <= 1, "Choose one of --apply, --verify or --plan-004.");
      bool validTarget = true;
      const int target = parser.isSet("to-version") ? parser.value("to-version").toInt(&validTarget) : (apply ? 1 : 0);
      require(validTarget && (!parser.isSet("to-version") || target > 0) && target <= 4,
              "Unsupported migration target.");
      const bool apply004 = apply && target == 4;
      const bool inputOptions = parser.isSet("calendar-zone") || parser.isSet("evaluation-ms");
      const bool reviewOptions = parser.isSet("reviewed-plan") || parser.isSet("expected-plan-sha256")
                              || parser.isSet("reviewed-backup") || parser.isSet("expected-backup-sha256")
                              || parser.isSet("interrupt-004-at");
      require((!inputOptions || plan004) && (!reviewOptions || apply004)
              && (!(plan004 || target == 4) || phase14) && (!plan004 || !parser.isSet("to-version")),
              "004 requires the isolated Phase 1.4 target and options for the selected operation.");
      if (parser.isSet("print-migration")) {
         require(!apply && !verify && !plan004 && !parser.isSet("to-version"), "Preview cannot execute or connect.");
         const int printed = parser.value("print-migration").toInt(&validTarget);
         require(validTarget, "Unknown migration version.");
         writeExact(taskcompass::MigrationRunner::migrationSql(printed));
         return 0;
      }
      if (!apply && !verify && !plan004) {
         require(!parser.isSet("to-version"), "Use --apply or --verify with --to-version; use --print-migration for preview.");
         writeExact(taskcompass::MigrationRunner::migrationSql());
         return 0;
      }

      const auto expectedDataset = parser.value("expected-dataset").toStdString();
      const auto expectedFingerprint = parser.value("expected-baseline-fingerprint");
      if (apply && target == 3) {
         require((phase13 || phase14) && taskcompass::isUuid(expectedDataset) && reviewedSha256(expectedFingerprint),
                 "003 requires an isolated fixture and the reviewed dataset and baseline fingerprint.");
      }
      const auto config = phase14 ? taskcompass::DatabaseConfig::fromPhase14Environment()
                                  : phase13 ? taskcompass::DatabaseConfig::fromPhase13Environment()
                                  : parser.isSet("phase12-test") ? taskcompass::DatabaseConfig::fromPhase12Environment()
                                  : taskcompass::DatabaseConfig::fromEnvironment(parser.isSet("integration"));
      require(!apply || config.user == (phase14 ? "taskcompass_phase14_migrate"
                                        : phase13 ? "taskcompass_phase13_test"
                                        : parser.isSet("phase12-test") ? "taskcompass_phase12_test"
                                        : parser.isSet("integration") ? "taskcompass_test" : "taskcompass_migrate"),
              "Migration --apply requires the dedicated migration/test account, never runtime/admin credentials.");

      QJsonObject reviewedPlan;
      QString backupSha;
      std::function<void(int)> fault;
      if (apply004) {
         const auto planSha = parser.value("expected-plan-sha256");
         backupSha = parser.value("expected-backup-sha256");
         require(reviewedSha256(planSha) && reviewedSha256(backupSha), "004 requires reviewed plan and backup digests.");
         reviewedPlan = readPlan(parser.value("reviewed-plan"), planSha);
         require(reviewedFileDigest(parser.value("reviewed-backup")) == backupSha.toLatin1(),
                 "Backup bytes differ from the reviewed SHA-256.");
         if (parser.isSet("interrupt-004-at")) {
            bool validStep = false;
            const int step = parser.value("interrupt-004-at").toInt(&validStep);
            require(validStep && ((step >= 1 && step <= 17) || (step <= -1 && step >= -11))
                    && config.port >= 34145 && config.port <= 34152,
                    "004 interruption injection requires a dedicated fault-fixture port and valid stage.");
            fault = [step](int reached) {
               if (reached != step) { return; }
               QTextStream stream(stderr);
               stream << "Isolated 004 fixture exit at checkpoint " << reached << '\n';
               stream.flush();
               std::_Exit(86);
            };
         }
      }
      if (plan004) {
         bool validInstant = false;
         const auto instant = parser.value("evaluation-ms").toLongLong(&validInstant);
         const auto zone = parser.value("calendar-zone");
         require(validInstant && instant > 0 && !zone.isEmpty(), "004 plan requires an authoritative zone and explicit UTC instant.");
         taskcompass::DatabaseConnection connection(config);
         auto plan = taskcompass::MigrationRunner(connection.database()).planSchema4(zone, instant);
         writeExact(QJsonDocument(plan).toJson(QJsonDocument::Indented));
         return 0;
      }

      const bool applyContexts = apply && target == 3;
      if (applyContexts || apply004) {
         taskcompass::DatabaseConnection migrationConnection(config);
         taskcompass::MigrationRunner runner(migrationConnection.database(), fault);
         if (applyContexts) { runner.applyContexts(expectedDataset, expectedFingerprint); }
         else { runner.applySchema4(reviewedPlan, backupSha); }
      }
      taskcompass::DatabaseConnection connection(config);
      taskcompass::MigrationRunner runner(connection.database());
      if (apply && !applyContexts && !apply004) { runner.applyToVersion(target); }
      const auto datasetId = runner.verify(target);
      QTextStream(stdout) << "Schema " << runner.verifiedVersion() << " verified; dataset " << QString::fromStdString(datasetId) << '\n';
      return 0;
   } catch (const std::exception &error) {
      QTextStream(stderr) << error.what() << '\n';
      return 1;
   }
}

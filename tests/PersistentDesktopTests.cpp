#include "MemoryTaskRepository.h"
#include "desktop/persistent/PersistentTaskWindow.h"
#include "desktop/persistent/PersistentTaskModel.h"
#include "desktop/dialogs/DeadlineEditDialog.h"
#include "desktop/dialogs/CalendarPreferencesDialog.h"
#include "infrastructure/calendar/QtTimeZoneRules.h"
#include "application/PreferenceService.h"

#include <QAbstractItemModelTester>
#include <QAction>
#include <QApplication>
#include <QCheckBox>
#include <QDialog>
#include <QDialogButtonBox>
#include <QLineEdit>
#include <QDateEdit>
#include <QTimeEdit>
#include <QComboBox>
#include <QCompleter>
#include <QLabel>
#include <QPushButton>
#include <QSignalSpy>
#include <QSortFilterProxyModel>
#include <QTableView>
#include <QTemporaryDir>
#include <QTest>
#include <QTimer>
#include <QUuid>
#include <atomic>

namespace {
std::string uuid() { return QUuid::createUuid().toString(QUuid::WithoutBraces).toStdString(); }
PersistentTaskController::SessionFactory factory() {
   return []() {
      auto session = std::make_unique<PersistentTaskSession>();
      session->repository = std::make_unique<MemoryTaskRepository>();
      session->service = std::make_unique<taskcompass::TaskService>(*session->repository, uuid(),
                                                                    []() { return 1000; }, uuid);
      session->service->execute({taskcompass::TaskOperation::CREATE, {}, 0, "Alpha", {}});
      session->service->execute({taskcompass::TaskOperation::CREATE, {}, 0, "Bravo", {}});
      session->service->clearHistory();
      return session;
   };
}
}

class PersistentDesktopTests : public QObject {
   Q_OBJECT
private slots:
   void modelAndCommitGate() {
      PersistentTaskModel model;
      QAbstractItemModelTester tester(&model, QAbstractItemModelTester::FailureReportingMode::QtTest);
      taskcompass::Task task{uuid(), uuid(), "Task", {}, taskcompass::TaskStatus::ACTIVE, 1000, 1000, {}, {}, 1};
      model.replaceTasks({task});
      QSignalSpy requests(&model, &PersistentTaskModel::completionRequested);
      const auto index = model.index(0, PersistentTaskModel::STATUS_COLUMN);
      QVERIFY(!model.setData(index, Qt::Checked, Qt::CheckStateRole));
      model.setWritable(true);
      QVERIFY(model.setData(index, Qt::Checked, Qt::CheckStateRole));
      QCOMPARE(requests.count(), 1);
      QCOMPARE(model.data(index, Qt::CheckStateRole).toInt(), static_cast<int>(Qt::Unchecked));
      QVERIFY(!model.setData(index, Qt::PartiallyChecked, Qt::CheckStateRole));
      task.status = taskcompass::TaskStatus::COMPLETED;
      task.completedAt = 1000;
      model.replaceTasks({task});
      QCOMPARE(model.data(index, Qt::CheckStateRole).toInt(), static_cast<int>(Qt::Checked));
   }

   void schema4ModelUsesAllocationIdentityAndTaskState() {
      PersistentTaskModel model;
      QAbstractItemModelTester tester(&model, QAbstractItemModelTester::FailureReportingMode::QtTest);
      taskcompass::WorkspaceSnapshot workspace;
      workspace.schemaVersion = 4;
      workspace.calendarZone = "America/Los_Angeles";
      taskcompass::Task task;
      task.id = uuid(); task.datasetId = uuid(); task.title = "Shared Task";
      task.status = taskcompass::TaskStatus::ACTIVE; task.type = taskcompass::TaskType::CONSUMABLE;
      task.createdAt = task.updatedAt = 1000; task.localRevision = 1;
      task.dueDate = "2026-01-01"; task.dueTime = "01:00:00.000";
      task.dueTimeMode = taskcompass::DueTimeMode::FIXED; task.dueTimeZone = "America/New_York";
      workspace.tasks.push_back(task);
      taskcompass::Allocation first;
      first.id = uuid(); first.datasetId = task.datasetId; first.taskId = task.id;
      first.status = taskcompass::AllocationStatus::ALLOCATED; first.scheduledDate = "2026-01-02";
      first.createdAt = first.updatedAt = 1000; first.localRevision = 1;
      auto second = first; second.id = uuid(); second.scheduledDate = "2026-01-03";
      workspace.allocations = {first, second};
      model.replaceWorkspace(workspace);
      QCOMPARE(model.rowCount(), 2);
      QCOMPARE(model.data(model.index(0, 0), PersistentTaskModel::TASK_ID_ROLE).toString(), QString::fromStdString(task.id));
      const auto allocationId0 = model.data(model.index(0, 0), PersistentTaskModel::ALLOCATION_ID_ROLE).toString();
      const auto allocationId1 = model.data(model.index(1, 0), PersistentTaskModel::ALLOCATION_ID_ROLE).toString();
      QVERIFY(allocationId0 != allocationId1);
      QCOMPARE(model.data(model.index(0, PersistentTaskModel::DUE_DATE_COLUMN)).toString(), QString("2025-12-31 17:00:00.000 (fixed) · America/New_York"));
      QSignalSpy resets(&model, &QAbstractItemModel::modelAboutToBeReset);
      workspace.tasks.front().title = "Task renamed";
      ++workspace.tasks.front().localRevision;
      model.replaceWorkspace(workspace);
      QCOMPARE(resets.count(), 0);
      QCOMPARE(model.rowCount(), 2);
      QCOMPARE(model.data(model.index(1, 0)).toString(), QString("Task renamed"));
      QCOMPARE(model.data(model.index(0, 0), PersistentTaskModel::ALLOCATION_ID_ROLE).toString(), allocationId0);
      QSignalSpy done(&model, &PersistentTaskModel::doneForNowRequested);
      model.setWritable(true);
      QVERIFY(model.setData(model.index(0, PersistentTaskModel::DONE_FOR_NOW_COLUMN), Qt::Checked, Qt::CheckStateRole));
      QCOMPARE(done.count(), 1);
      QCOMPARE(done.at(0).at(1).toString(), allocationId0);
      workspace.tasks.front().status = taskcompass::TaskStatus::COMPLETED;
      workspace.tasks.front().completedAt = 3000;
      model.replaceWorkspace(workspace);
      QCOMPARE(model.rowCount(), 1);
      QVERIFY(!model.data(model.index(0, 0), PersistentTaskModel::ALLOCATION_ID_ROLE).isValid());
   }

   void repeatableTaskCannotBeCompletedInDesktopModel() {
      PersistentTaskModel model;
      taskcompass::WorkspaceSnapshot workspace;
      workspace.schemaVersion = 4;
      taskcompass::Task task;
      task.id = uuid(); task.datasetId = uuid(); task.title = "Repeatable";
      task.type = taskcompass::TaskType::REPEATABLE; task.createdAt = task.updatedAt = 1000; task.localRevision = 1;
      taskcompass::Allocation allocation;
      allocation.id = uuid(); allocation.datasetId = task.datasetId; allocation.taskId = task.id;
      allocation.createdAt = allocation.updatedAt = 1000; allocation.localRevision = 1;
      workspace.tasks.push_back(task); workspace.allocations.push_back(allocation);
      model.replaceWorkspace(workspace);
      model.setWritable(true);
      QVERIFY(!model.flags(model.index(0, PersistentTaskModel::STATUS_COLUMN)).testFlag(Qt::ItemIsEnabled));
      QVERIFY(!model.setData(model.index(0, PersistentTaskModel::STATUS_COLUMN), Qt::Checked, Qt::CheckStateRole));
   }

   void deadlineEditorExplainsDstGapAndCapturesFloatingTime() {
      auto rules = std::make_shared<taskcompass::QtTimeZoneRules>();
      DeadlineEditDialog gap({}, "America/Los_Angeles", rules);
      auto *date = gap.findChild<QDateEdit *>("deadlineDate");
      auto *timed = gap.findChild<QCheckBox *>("deadlineTimeEnabled");
      auto *clock = gap.findChild<QTimeEdit *>("deadlineTime");
      auto *zone = gap.findChild<QComboBox *>("deadlineTimeZone");
      auto *buttons = gap.findChild<QDialogButtonBox *>();
      date->setDate(QDate(2026, 3, 8));
      gap.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      timed->setChecked(true);
      clock->setTime(QTime(2, 30));
      zone->setCurrentText("America/New_York");
      buttons->button(QDialogButtonBox::Save)->click();
      QVERIFY(!gap.value());
      QVERIFY(gap.findChild<QLabel *>("deadlineZoneFeedback")->text().contains("gap"));

      DeadlineEditDialog foldDialog({}, "America/Los_Angeles", rules);
      foldDialog.findChild<QDateEdit *>("deadlineDate")->setDate(QDate(2026, 11, 1));
      foldDialog.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      foldDialog.findChild<QCheckBox *>("deadlineTimeEnabled")->setChecked(true);
      foldDialog.findChild<QTimeEdit *>("deadlineTime")->setTime(QTime(1, 30));
      auto *fixedZone = foldDialog.findChild<QComboBox *>("deadlineTimeZone");
      fixedZone->setCurrentText("America/New_York");
      QVERIFY(fixedZone->completer());
      QCOMPARE(fixedZone->completer()->filterMode(), Qt::MatchContains);
      QVERIFY(foldDialog.findChild<QLabel *>("deadlineZoneFeedback")->text().contains("Ambiguous"));
      foldDialog.findChild<QComboBox *>("deadlineFoldOccurrence")->setCurrentIndex(1);
      foldDialog.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(foldDialog.value());
      QCOMPARE(foldDialog.value()->dueTimeMode, std::optional(taskcompass::DueTimeMode::FIXED));
      QCOMPARE(foldDialog.value()->dueTimeZone, std::optional<std::string>("America/New_York"));

      DeadlineEditDialog floating({}, "America/Los_Angeles", rules);
      floating.findChild<QDateEdit *>("deadlineDate")->setDate(QDate(2026, 3, 8));
      floating.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      floating.findChild<QCheckBox *>("deadlineTimeEnabled")->setChecked(true);
      floating.findChild<QTimeEdit *>("deadlineTime")->setTime(QTime(9, 15));
      floating.findChild<QComboBox *>("deadlineTimeMode")->setCurrentIndex(1);
      floating.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(floating.value());
      QCOMPARE(floating.value()->dueTimeMode, std::optional(taskcompass::DueTimeMode::FLOATING));
      QCOMPARE(floating.value()->dueTime, std::optional<taskcompass::TimeOfDay>(std::chrono::hours(9) + std::chrono::minutes(15)));
   }

   void calendarPreferencesRemainDatasetScopedAndAdvisory() {
      taskcompass::DatasetPlanning planning;
      planning.datasetId = uuid(); planning.calendarZone = "America/Denver";
      planning.firstWeekday = 7; planning.workingDayMask = 31; planning.updatedAt = 1000; planning.localRevision = 3;
      CalendarPreferencesDialog dialog(planning);
      dialog.findChild<QComboBox *>("calendarPreferencesZone")->setCurrentText("Europe/Paris");
      dialog.findChild<QCheckBox *>("calendarCapacityEnabled")->setChecked(true);
      dialog.findChild<QLineEdit *>("calendarCapacity")->setText("12");
      const auto updated = dialog.value();
      QCOMPARE(QString::fromStdString(updated.calendarZone), QString("Europe/Paris"));
      QCOMPARE(updated.dailyCapacity, std::optional<std::int64_t>(12));
      QCOMPARE(updated.localRevision, planning.localRevision);
      QVERIFY(dialog.findChild<QLabel *>("calendarPreferencesAdvisory")->text().contains("advisory"));
   }

   void controllerRunsReconciliationAndSavesDatasetPlanning() {
      class PlanningRepository : public taskcompass::PreferenceRepository {
      public:
         explicit PlanningRepository(taskcompass::DatasetPlanning value) : stored(std::move(value)) {}
         taskcompass::ApplicationUser defaultUser() override {
            return {taskcompass::DEFAULT_APPLICATION_USER_ID, "Default", 1, 1, {}, 1};
         }
         std::optional<taskcompass::ApplicationUser> user(const std::string &id) override {
            auto value = defaultUser(); return id == value.id ? std::optional(value) : std::nullopt;
         }
         std::vector<taskcompass::UserPreference> preferences(const std::string &) override { return {}; }
         void writePreferences(const std::vector<taskcompass::PreferenceMutation> &) override {}
         taskcompass::DatasetPlanning planning(const std::string &id) override {
            if (id != stored.datasetId) { throw std::runtime_error("planning identity mismatch"); }
            return stored;
         }
         taskcompass::DatasetPlanning updatePlanning(const taskcompass::DatasetPlanning &next,
                                                     std::int64_t expected) override {
            if (stored.localRevision != expected || next.localRevision != expected + 1) {
               throw std::runtime_error("stale planning revision");
            }
            stored = next; return stored;
         }
         taskcompass::DatasetPlanning stored;
      };
      taskcompass::DatasetPlanning planning;
      planning.datasetId = uuid(); planning.calendarZone = "America/Denver";
      planning.firstWeekday = 7; planning.workingDayMask = 31; planning.updatedAt = 1000; planning.localRevision = 1;
      auto reconciliations = std::make_shared<std::atomic<int>>(0);
      PersistentTaskController controller([planning, reconciliations]() {
         auto session = std::make_unique<PersistentTaskSession>();
         session->repository = std::make_unique<MemoryTaskRepository>();
         session->service = std::make_unique<taskcompass::TaskService>(*session->repository, uuid(),
                                                                       []() { return 1000; }, uuid);
         session->datasetId = planning.datasetId;
         auto repository = std::make_unique<PlanningRepository>(planning);
         auto *repositoryPointer = repository.get();
         session->preferenceRepository = std::move(repository);
         session->preferences = std::make_unique<taskcompass::PreferenceService>(*repositoryPointer, uuid);
         session->reconcileCurrentDay = [reconciliations] { ++*reconciliations; };
         return session;
      });
      controller.reload();
      QTRY_VERIFY(controller.isReady() && !controller.isBusy());
      QCOMPARE(controller.planning().localRevision, std::int64_t(1));
      auto next = controller.planning();
      next.calendarZone = "Europe/Paris";
      next.updatedAt = 2000;
      next.localRevision = 2;
      controller.savePlanning(next, 1);
      QTRY_VERIFY(controller.isReady() && !controller.isBusy() && controller.planning().localRevision == 2);
      QCOMPARE(QString::fromStdString(controller.planning().calendarZone), QString("Europe/Paris"));
      QVERIFY(reconciliations->load() >= 2);
   }

   void controllerFailureAndShutdown() {
      PersistentTaskController controller(factory());
      QSignalSpy failures(&controller, &PersistentTaskController::failed);
      controller.reload();
      QTRY_VERIFY(controller.isReady() && !controller.isBusy());
      const auto original = controller.tasks();
      controller.execute({taskcompass::TaskOperation::CREATE, {}, 0, " ", {}});
      QTRY_COMPARE(failures.count(), 1);
      QVERIFY(!controller.isReady());
      QVERIFY(controller.tasks() == original);
      controller.reload();
      QTRY_VERIFY(controller.isReady());
      QVERIFY(!controller.canUndo());
   }

   void uncertainCommitRequiresReloadAndClearsHistory() {
      class UncertainRepository : public MemoryTaskRepository {
      public:
         void commit(const taskcompass::CommandReceipt &receipt) override {
            MemoryTaskRepository::commit(receipt);
            if (receipt.after.title == "Unknown outcome") {
               throw taskcompass::CommitOutcomeUnknown("Injected lost commit acknowledgment");
            }
         }
      };
      PersistentTaskController controller([]() {
         auto session = std::make_unique<PersistentTaskSession>();
         session->repository = std::make_unique<UncertainRepository>();
         session->service = std::make_unique<taskcompass::TaskService>(*session->repository, uuid(),
                                                                       []() { return 1000; }, uuid);
         return session;
      });
      QSignalSpy failures(&controller, &PersistentTaskController::failed);
      controller.reload();
      QTRY_VERIFY(controller.isReady() && !controller.isBusy());
      controller.execute({taskcompass::TaskOperation::CREATE, {}, 0, "Confirmed", {}});
      QTRY_VERIFY(!controller.isBusy());
      QVERIFY(controller.canUndo());
      controller.execute({taskcompass::TaskOperation::CREATE, {}, 0, "Unknown outcome", {}});
      QTRY_COMPARE(failures.count(), 1);
      QVERIFY(!controller.isReady() && !controller.canUndo());
      controller.reload();
      QTRY_VERIFY(controller.isReady() && !controller.isBusy());
      QCOMPARE(controller.tasks().size(), std::size_t(2));
      QVERIFY(!controller.canUndo());
   }

   void taskActionsFilteringAndSelection() {
      PersistentTaskWindow window(factory());
      window.show();
      auto *controller = window.findChild<PersistentTaskController *>();
      auto *table = window.findChild<QTableView *>("persistentTaskTable");
      auto *showCompleted = window.findChild<QCheckBox *>("showCompleted");
      auto *proxy = qobject_cast<QSortFilterProxyModel *>(table->model());
      QAbstractItemModelTester tester(proxy, QAbstractItemModelTester::FailureReportingMode::QtTest);
      QTRY_VERIFY(controller->isReady() && !controller->isBusy());
      QCOMPARE(proxy->rowCount(), 2);
      table->selectRow(0);
      const auto selectedId = proxy->index(0, 0).data(Qt::UserRole).toString();
      auto *edit = window.findChild<QAction *>("editTaskAction");
      QTimer::singleShot(0, []() {
         auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
         QVERIFY(dialog);
         dialog->findChild<QLineEdit *>("titleEdit")->setText("Zulu edited");
         dialog->accept();
      });
      edit->trigger();
      QTRY_VERIFY(!controller->isBusy());
      QCOMPARE(table->currentIndex().data(Qt::UserRole).toString(), selectedId);
      QCOMPARE(table->currentIndex().data().toString(), QString("Zulu edited"));
      auto *complete = window.findChild<QAction *>("completeTaskAction");
      complete->trigger();
      QTRY_VERIFY(!controller->isBusy());
      QCOMPARE(proxy->rowCount(), 1);
      showCompleted->setChecked(true);
      QCOMPARE(proxy->rowCount(), 2);
      for (int row = 0; row < proxy->rowCount(); ++row) {
         if (proxy->index(row, 0).data(Qt::UserRole).toString() == selectedId) {
            table->selectRow(row);
         }
      }
      QCOMPARE(complete->text(), QString("Reopen Task"));
      complete->trigger();
      QTRY_VERIFY(!controller->isBusy());
      showCompleted->setChecked(false);
      QCOMPARE(proxy->rowCount(), 2);
      auto *undo = window.findChild<QAction *>("undoAction");
      auto *redo = window.findChild<QAction *>("redoAction");
      undo->trigger();
      QTRY_VERIFY(!controller->isBusy());
      QCOMPARE(proxy->rowCount(), 1);
      redo->trigger();
      QTRY_VERIFY(!controller->isBusy());
      QCOMPARE(proxy->rowCount(), 2);
      const auto oldCount = controller->tasks().size();
      QTimer::singleShot(0, []() {
         auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
         QVERIFY(dialog);
         QVERIFY(!dialog->findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Ok)->isEnabled());
         dialog->reject();
      });
      window.findChild<QAction *>("newTaskAction")->trigger();
      QCOMPARE(controller->tasks().size(), oldCount);
      QTimer::singleShot(0, []() {
         auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
         QVERIFY(dialog);
         dialog->findChild<QLineEdit *>("titleEdit")->setText("New task");
         dialog->accept();
      });
      window.findChild<QAction *>("newTaskAction")->trigger();
      QTRY_VERIFY(!controller->isBusy());
      QCOMPARE(controller->tasks().size(), oldCount + 1);
      auto *search = window.findChild<QLineEdit *>("searchEdit");
      search->setText("New task");
      QCOMPARE(proxy->rowCount(), 1);
      window.close();
   }
};

int main(int argc, char *argv[]) {
   QApplication application(argc, argv);
   QTemporaryDir settings;
   if (!settings.isValid()) {
      return 1;
   }
   QSettings::setPath(QSettings::IniFormat, QSettings::UserScope, settings.path());
   PersistentDesktopTests tests;
   return QTest::qExec(&tests, argc, argv);
}
#include "PersistentDesktopTests.moc"

#include "MemoryTaskRepository.h"
#include "MemoryWorkspaceRepository.h"
#include "desktop/persistent/PersistentTaskWindow.h"
#include "desktop/persistent/PersistentTaskModel.h"
#include "desktop/models/OrganizationTreeModel.h"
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
#include <QDateTime>
#include <QTreeView>
#include <QTimeZone>
#include <QSettings>
#include <QUuid>
#include <algorithm>
#include <cstdlib>
#include <vector>
#include <atomic>

namespace {
class ThrowingTimeZoneRules final : public taskcompass::TimeZoneRules {
public:
   taskcompass::ZoneOffset offsetAt(std::string_view, taskcompass::CalendarInstant) const override {
      throw std::runtime_error("Synthetic unavailable zone");
   }
   std::vector<taskcompass::ZoneTransition> transitions(std::string_view, taskcompass::CalendarInstant,
                                                        taskcompass::CalendarInstant) const override {
      throw std::runtime_error("Synthetic unavailable zone");
   }
};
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

class MemoryDesktopPreferences final : public taskcompass::PreferenceRepository {
public:
   struct State {
      taskcompass::ApplicationUser identity{taskcompass::DEFAULT_APPLICATION_USER_ID, "Default", 1000, 1000, {}, 1};
      taskcompass::DatasetPlanning settings;
      std::vector<taskcompass::UserPreference> rows;
   };
   std::shared_ptr<State> state;
   MemoryDesktopPreferences() : state(std::make_shared<State>()) {
      state->settings.datasetId = uuid(); state->settings.calendarZone = "America/Denver";
      state->settings.firstWeekday = 7; state->settings.workingDayMask = 31;
      state->settings.updatedAt = 1000; state->settings.localRevision = 1;
   }
   explicit MemoryDesktopPreferences(std::shared_ptr<State> sharedState) : state(std::move(sharedState)) {}
   std::string datasetId() const { return state->settings.datasetId; }
   taskcompass::ApplicationUser defaultUser() override { return state->identity; }
   std::optional<taskcompass::ApplicationUser> user(const std::string &id) override {
      return id == state->identity.id ? std::optional(state->identity) : std::nullopt;
   }
   std::vector<taskcompass::UserPreference> preferences(const std::string &userId) override {
      std::vector<taskcompass::UserPreference> result;
      for (const auto &row : state->rows) { if (row.userId == userId && !row.deletedAt) { result.push_back(row); } }
      return result;
   }
   void writePreferences(const std::vector<taskcompass::PreferenceMutation> &mutations) override {
      for (const auto &mutation : mutations) {
         auto found = std::ranges::find_if(state->rows, [&](const auto &row) {
            return row.userId == mutation.value.userId && row.scope == mutation.value.scope
               && row.key == mutation.value.key && !row.deletedAt;
         });
         if (mutation.expectedRevision == 0) {
            if (found != state->rows.end()) { throw std::runtime_error("Duplicate desktop preference."); }
            state->rows.push_back(mutation.value);
         } else {
            if (found == state->rows.end() || found->localRevision != mutation.expectedRevision) {
               throw std::runtime_error("Stale desktop preference revision.");
            }
            *found = mutation.value;
         }
      }
   }
   taskcompass::DatasetPlanning planning(const std::string &datasetId) override {
      if (datasetId != state->settings.datasetId) { throw std::runtime_error("Wrong dataset preference target."); }
      return state->settings;
   }
   taskcompass::DatasetPlanning updatePlanning(const taskcompass::DatasetPlanning &value,
                                               std::int64_t expectedRevision) override {
      if (state->settings.localRevision != expectedRevision) { throw std::runtime_error("Stale planning revision."); }
      state->settings = value;
      return state->settings;
   }
};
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
      task.dueTimeMode = taskcompass::DueTimeMode::FIXED; task.dueTimeZone = "America/Denver";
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
      QCOMPARE(model.data(model.index(0, PersistentTaskModel::DUE_DATE_COLUMN)).toString(), QString("2025-12-31 5:00 PM (fixed)"));
      QVERIFY(model.data(model.index(0, PersistentTaskModel::CREATED_COLUMN)).toString().endsWith(".000"));
      model.setUse24HourTime(true);
      QCOMPARE(model.data(model.index(0, PersistentTaskModel::DUE_DATE_COLUMN)).toString(), QString("2025-12-31 17:00 (fixed)"));
      model.setUse24HourTime(false);
      const auto persistedInstant = taskcompass::joinUtc({taskcompass::parseWorkDate(*workspace.tasks.front().dueDate),
         taskcompass::parseTimeOfDay(*workspace.tasks.front().dueTime)});
      workspace.calendarZone = "Asia/Tokyo";
      model.replaceWorkspace(workspace);
      QCOMPARE(taskcompass::joinUtc({taskcompass::parseWorkDate(*workspace.tasks.front().dueDate),
         taskcompass::parseTimeOfDay(*workspace.tasks.front().dueTime)}), persistedInstant);
      QCOMPARE(workspace.tasks.front().dueTimeZone, std::optional<std::string>("America/Denver"));
      QCOMPARE(model.data(model.index(0, PersistentTaskModel::DUE_DATE_COLUMN)).toString(), QString("2026-01-01 10:00 AM (fixed)"));
      QVERIFY(!model.data(model.index(0, PersistentTaskModel::DUE_DATE_COLUMN)).toString().contains("America/Denver"));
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
      auto *region = gap.findChild<QComboBox *>("deadlineTimeZoneRegion");
      auto *city = gap.findChild<QComboBox *>("deadlineTimeZoneCity");
      auto *buttons = gap.findChild<QDialogButtonBox *>();
      date->setDate(QDate(2026, 3, 8));
      gap.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      timed->setChecked(true);
      clock->setTime(QTime(2, 30));
      region->setCurrentIndex(region->findData("America"));
      city->setCurrentIndex(city->findData("America/New_York"));
      buttons->button(QDialogButtonBox::Save)->click();
      QVERIFY(!gap.value());
      QVERIFY(gap.findChild<QLabel *>("deadlineZoneFeedback")->text().contains("gap"));

      DeadlineEditDialog foldDialog({}, "America/Los_Angeles", rules);
      foldDialog.findChild<QDateEdit *>("deadlineDate")->setDate(QDate(2026, 11, 1));
      foldDialog.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      foldDialog.findChild<QCheckBox *>("deadlineTimeEnabled")->setChecked(true);
      foldDialog.findChild<QTimeEdit *>("deadlineTime")->setTime(QTime(1, 30));
      auto *fixedRegion = foldDialog.findChild<QComboBox *>("deadlineTimeZoneRegion");
      auto *fixedCity = foldDialog.findChild<QComboBox *>("deadlineTimeZoneCity");
      QCOMPARE(fixedRegion->currentData().toString(), QString("America"));
      QCOMPARE(fixedCity->currentData().toString(), QString("America/Los_Angeles"));
      fixedCity->setCurrentIndex(fixedCity->findData("America/New_York"));
      QVERIFY(foldDialog.findChild<QLabel *>("deadlineZoneFeedback")->text().contains("Ambiguous"));
      foldDialog.findChild<QComboBox *>("deadlineFoldOccurrence")->setCurrentIndex(1);
      foldDialog.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(foldDialog.value());
      QCOMPARE(foldDialog.value()->dueTimeMode, std::optional(taskcompass::DueTimeMode::FIXED));
      QCOMPARE(foldDialog.value()->dueTimeZone, std::optional<std::string>("America/New_York"));
      const auto expectedEnteredLocal = taskcompass::fixedDeadline(*rules, "America/New_York",
         {taskcompass::CivilDate{std::chrono::year{2026}/std::chrono::November/std::chrono::day{1}},
          std::chrono::hours(1) + std::chrono::minutes(30)}, 1);
      QCOMPARE(taskcompass::joinUtc({*foldDialog.value()->dueDate, *foldDialog.value()->dueTime}),
         taskcompass::joinUtc({*expectedEnteredLocal.dueDate, *expectedEnteredLocal.dueTime}));

      DeadlineEditDialog floating({}, "America/Los_Angeles", rules);
      floating.findChild<QDateEdit *>("deadlineDate")->setDate(QDate(2026, 3, 8));
      floating.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      floating.findChild<QCheckBox *>("deadlineTimeEnabled")->setChecked(true);
      floating.findChild<QTimeEdit *>("deadlineTime")->setTime(QTime(9, 15, 47, 612));
      floating.findChild<QComboBox *>("deadlineTimeMode")->setCurrentIndex(1);
      floating.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(floating.value());
      QCOMPARE(floating.value()->dueTimeMode, std::optional(taskcompass::DueTimeMode::FLOATING));
      QCOMPARE(floating.value()->dueTime, std::optional<taskcompass::TimeOfDay>(std::chrono::hours(9) + std::chrono::minutes(15)));
      const auto originalFloatingView = taskcompass::resolveDeadline(*rules, "America/Denver", *floating.value());
      const auto otherCalendarView = taskcompass::resolveDeadline(*rules, "Asia/Tokyo", *floating.value());
      QVERIFY(originalFloatingView && otherCalendarView);
      QCOMPARE(originalFloatingView->displayedDate, otherCalendarView->displayedDate);
      QCOMPARE(originalFloatingView->displayedTime, otherCalendarView->displayedTime);
   }

   void deadlineZoneSelectorsFilterKeyboardSafelyAndPreserveIdentity() {
      const auto dateValue = taskcompass::CivilDate{std::chrono::year{2026}/std::chrono::December/std::chrono::day{18}};
      auto rules = std::make_shared<taskcompass::QtTimeZoneRules>();
      const auto initial = taskcompass::fixedDeadline(*rules, "America/New_York",
         {dateValue, std::chrono::hours(9) + std::chrono::minutes(30)});
      DeadlineEditDialog dialog(initial, "America/Denver", rules);
      auto *region = dialog.findChild<QComboBox *>("deadlineTimeZoneRegion");
      auto *city = dialog.findChild<QComboBox *>("deadlineTimeZoneCity");
      auto *filter = dialog.findChild<QLineEdit *>("deadlineTimeZoneSearch");
      QVERIFY(region && city && filter);
      QVERIFY(!region->isEditable());
      QVERIFY(!city->isEditable());
      QCOMPARE(region->currentData().toString(), QString("America"));
      QCOMPARE(city->currentData().toString(), QString("America/New_York"));
      QVERIFY(city->count() > 1);

      dialog.show();
      region->setFocus();
      QTest::keyClick(region, Qt::Key_End);
      QVERIFY(region->currentData().toString() != QString("America"));
      region->setCurrentIndex(region->findData("America"));
      city->setFocus();
      QTest::keyClick(city, Qt::Key_Down);
      QVERIFY(!city->currentData().toString().isEmpty());
      city->setCurrentIndex(city->findData("America/New_York"));
      filter->setFocus();
      QTest::keyClicks(filter, "los_angeles");
      QVERIFY(city->count() >= 2);
      QCOMPARE(city->itemData(city->currentIndex()).toString(), QString());
      QTest::keyClick(filter, Qt::Key_A);
      QTest::keyClick(filter, Qt::Key_Backspace);
      filter->clear();
      QCOMPARE(region->currentData().toString(), QString("America"));
      QCOMPARE(city->currentData().toString(), QString("America/New_York"));
      QVERIFY(initial.dueTimeZone == std::optional<std::string>("America/New_York"));

      DeadlineEditDialog unchanged(initial, "America/Denver", rules);
      auto *unchangedFilter = unchanged.findChild<QLineEdit *>("deadlineTimeZoneSearch");
      unchangedFilter->setFocus();
      QTest::keyClicks(unchangedFilter, "los_angeles");
      unchanged.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(unchanged.value());
      QCOMPARE(unchanged.value()->dueDate, initial.dueDate);
      QCOMPARE(unchanged.value()->dueTime, initial.dueTime);
      QCOMPARE(unchanged.value()->dueTimeMode, initial.dueTimeMode);
      QCOMPARE(unchanged.value()->dueTimeZone, initial.dueTimeZone);

      region->setCurrentIndex(region->findData("Asia"));
      QVERIFY(dialog.findChild<QLabel *>("deadlineZoneFeedback")->text().contains("Choose a city"));
      filter->setText("Kathmandu");
      const int kathmandu = city->findData("Asia/Kathmandu");
      QVERIFY(kathmandu > 0);
      city->setCurrentIndex(kathmandu);
      QVERIFY(dialog.findChild<QLabel *>("deadlineZoneFeedback")->text().contains("UTC+05:45"));
      dialog.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(dialog.value());
      QCOMPARE(dialog.value()->dueTimeZone, std::optional<std::string>("Asia/Kathmandu"));
   }

   void recentDeadlineZoneRestoresDependentRegionAndCity() {
      auto rules = std::make_shared<taskcompass::QtTimeZoneRules>();
      DeadlineEditDialog dialog({}, "America/Denver", rules, false,
         {"Asia/Kathmandu", "America/New_York"});
      auto *recent = dialog.findChild<QComboBox *>("deadlineRecentTimeZones");
      auto *region = dialog.findChild<QComboBox *>("deadlineTimeZoneRegion");
      auto *city = dialog.findChild<QComboBox *>("deadlineTimeZoneCity");
      QVERIFY(recent && region && city);
      QVERIFY(!recent->isEnabled());
      dialog.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      dialog.findChild<QCheckBox *>("deadlineTimeEnabled")->setChecked(true);
      QVERIFY(recent->isEnabled());
      recent->setCurrentIndex(recent->findData("Asia/Kathmandu"));
      QCOMPARE(region->currentData().toString(), QString("Asia"));
      QCOMPARE(city->currentData().toString(), QString("Asia/Kathmandu"));
      QCOMPARE(dialog.findChild<QLabel *>("deadlineZoneFeedback")->text().contains("UTC+05:45"), true);
   }

   void deadlinePreviewContainsUnavailableZoneRuleErrors() {
      auto rules = std::make_shared<ThrowingTimeZoneRules>();
      DeadlineEditDialog dialog({}, "America/Denver", rules);
      dialog.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      dialog.findChild<QCheckBox *>("deadlineTimeEnabled")->setChecked(true);
      const auto message = dialog.findChild<QLabel *>("deadlineZoneFeedback")->text();
      QVERIFY(message.contains("Time-zone rules are unavailable"));
      QVERIFY(message.contains("Synthetic unavailable zone"));
   }

   void fixedDeadlineZoneConversionPreservesInstantAcrossMidnight() {
      auto rules = std::make_shared<taskcompass::QtTimeZoneRules>();
      const auto date = taskcompass::CivilDate{std::chrono::year{2026}/std::chrono::December/std::chrono::day{20}};
      const auto initial = taskcompass::fixedDeadline(*rules, "America/Denver",
         {date, std::chrono::hours(23) + std::chrono::minutes(30)});
      const auto expectedInstant = taskcompass::joinUtc({*initial.dueDate, *initial.dueTime});
      DeadlineEditDialog dialog(initial, "America/Denver", rules);
      auto *dateEdit = dialog.findChild<QDateEdit *>("deadlineDate");
      auto *timeEdit = dialog.findChild<QTimeEdit *>("deadlineTime");
      auto *city = dialog.findChild<QComboBox *>("deadlineTimeZoneCity");
      auto *feedback = dialog.findChild<QLabel *>("deadlineZoneFeedback");
      city->setCurrentIndex(city->findData("America/New_York"));
      QCOMPARE(dateEdit->date(), QDate(2026, 12, 21));
      QCOMPARE(timeEdit->time().toString("h:mm AP"), QString("1:30 AM"));
      QVERIFY(feedback->text().contains("America/New_York"));
      QVERIFY(feedback->text().contains("UTC−05:00"));
      QVERIFY(feedback->text().contains("not in effect"));
      dialog.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(dialog.value());
      QCOMPARE(taskcompass::joinUtc({*dialog.value()->dueDate, *dialog.value()->dueTime}), expectedInstant);
      QCOMPARE(dialog.value()->dueTimeZone, std::optional<std::string>("America/New_York"));

      DeadlineEditDialog edited(initial, "America/Denver", rules);
      edited.findChild<QDateEdit *>("deadlineDate")->setDate(QDate(2026, 12, 21));
      edited.findChild<QTimeEdit *>("deadlineTime")->setTime(QTime(22, 0));
      const auto editedInstant = taskcompass::fixedDeadline(*rules, "America/Denver",
         {taskcompass::CivilDate{std::chrono::year{2026}/std::chrono::December/std::chrono::day{21}},
          std::chrono::hours(22)});
      auto *editedCity = edited.findChild<QComboBox *>("deadlineTimeZoneCity");
      editedCity->setCurrentIndex(editedCity->findData("America/New_York"));
      QCOMPARE(edited.findChild<QDateEdit *>("deadlineDate")->date(), QDate(2026, 12, 22));
      QCOMPARE(edited.findChild<QTimeEdit *>("deadlineTime")->time().toString("h:mm AP"), QString("12:00 AM"));
      edited.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(edited.value());
      QCOMPARE(taskcompass::joinUtc({*edited.value()->dueDate, *edited.value()->dueTime}),
               taskcompass::joinUtc({*editedInstant.dueDate, *editedInstant.dueTime}));
   }

   void deadlinePreviewReportsDateSpecificDstAndFoldOffsets() {
      auto rules = std::make_shared<taskcompass::QtTimeZoneRules>();
      DeadlineEditDialog summer({}, "America/Denver", rules);
      summer.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      summer.findChild<QCheckBox *>("deadlineTimeEnabled")->setChecked(true);
      summer.findChild<QDateEdit *>("deadlineDate")->setDate(QDate(2027, 3, 14));
      summer.findChild<QTimeEdit *>("deadlineTime")->setTime(QTime(3, 30));
      const auto summerText = summer.findChild<QLabel *>("deadlineZoneFeedback")->text();
      QVERIFY(summerText.contains("America/Denver"));
      QVERIFY(summerText.contains("UTC−06:00"));
      QVERIFY(summerText.contains("in effect"));

      DeadlineEditDialog gap({}, "America/Denver", rules);
      gap.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      gap.findChild<QCheckBox *>("deadlineTimeEnabled")->setChecked(true);
      gap.findChild<QDateEdit *>("deadlineDate")->setDate(QDate(2027, 3, 14));
      gap.findChild<QTimeEdit *>("deadlineTime")->setTime(QTime(2, 30));
      QVERIFY(gap.findChild<QLabel *>("deadlineZoneFeedback")->text().contains("gap"));
      gap.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(!gap.value());

      DeadlineEditDialog foldDialog({}, "America/Denver", rules);
      foldDialog.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      foldDialog.findChild<QCheckBox *>("deadlineTimeEnabled")->setChecked(true);
      foldDialog.findChild<QDateEdit *>("deadlineDate")->setDate(QDate(2027, 11, 7));
      foldDialog.findChild<QTimeEdit *>("deadlineTime")->setTime(QTime(1, 30));
      const auto foldText = foldDialog.findChild<QLabel *>("deadlineZoneFeedback")->text();
      QVERIFY(foldText.contains("UTC−06:00"));
      QVERIFY(foldText.contains("UTC−07:00"));
      QVERIFY(foldText.contains("Daylight saving time is in effect"));
      QVERIFY(foldText.contains("Daylight saving time is not in effect"));
      const auto occurrences = taskcompass::resolveLocalTime(*rules, "America/Denver",
         {taskcompass::CivilDate{std::chrono::year{2027}/std::chrono::November/std::chrono::day{7}},
          std::chrono::hours(1) + std::chrono::minutes(30)}).occurrences;
      foldDialog.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(foldDialog.value());
      QCOMPARE(taskcompass::joinUtc({*foldDialog.value()->dueDate, *foldDialog.value()->dueTime}), occurrences.at(0));
      DeadlineEditDialog reopenedFirst(*foldDialog.value(), "America/Denver", rules);
      QCOMPARE(reopenedFirst.findChild<QComboBox *>("deadlineFoldOccurrence")->currentData().toInt(), 0);
      auto *fold = reopenedFirst.findChild<QComboBox *>("deadlineFoldOccurrence");
      fold->setCurrentIndex(1);
      QVERIFY(reopenedFirst.findChild<QLabel *>("deadlineZoneFeedback")->text().contains("Selected: Second"));
      reopenedFirst.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(reopenedFirst.value());
      QCOMPARE(taskcompass::joinUtc({*reopenedFirst.value()->dueDate, *reopenedFirst.value()->dueTime}), occurrences.at(1));
      DeadlineEditDialog reopenedSecond(*reopenedFirst.value(), "America/Denver", rules);
      QCOMPARE(reopenedSecond.findChild<QComboBox *>("deadlineFoldOccurrence")->currentData().toInt(), 1);
   }

   void deadlineUsesSharedDisplayPreferenceAndMinutePrecision() {
      auto rules = std::make_shared<taskcompass::QtTimeZoneRules>();
      DeadlineEditDialog twelveHour({}, "Asia/Kathmandu", rules);
      auto *clock = twelveHour.findChild<QTimeEdit *>("deadlineTime");
      QCOMPARE(clock->displayFormat(), QString("h:mm AP"));
      twelveHour.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      twelveHour.findChild<QCheckBox *>("deadlineTimeEnabled")->setChecked(true);
      twelveHour.findChild<QDateEdit *>("deadlineDate")->setDate(QDate(2026, 12, 20));
      clock->setTime(QTime(12, 0, 47, 812));
      const auto preview = twelveHour.findChild<QLabel *>("deadlineZoneFeedback")->text();
      QVERIFY(preview.contains("Asia/Kathmandu"));
      QVERIFY(preview.contains("UTC+05:45"));
      QVERIFY(preview.contains("Daylight saving time is not in effect"));
      twelveHour.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(twelveHour.value());
      QCOMPARE(twelveHour.value()->dueTime,
         std::optional<taskcompass::TimeOfDay>(std::chrono::hours(6) + std::chrono::minutes(15)));

      DeadlineEditDialog twentyFour({}, "America/Denver", rules, true);
      auto *twentyFourClock = twentyFour.findChild<QTimeEdit *>("deadlineTime");
      QCOMPARE(twentyFourClock->displayFormat(), QString("HH:mm"));
      QCOMPARE(QTime(0, 0).toString("h:mm AP"), QString("12:00 AM"));
      QCOMPARE(QTime(12, 0).toString("h:mm AP"), QString("12:00 PM"));
      QCOMPARE(QTime(13, 30).toString("HH:mm"), QString("13:30"));

      DeadlineEditDialog midnight({}, "America/Denver", rules);
      midnight.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      midnight.findChild<QCheckBox *>("deadlineTimeEnabled")->setChecked(true);
      midnight.findChild<QDateEdit *>("deadlineDate")->setDate(QDate(2026, 12, 20));
      midnight.findChild<QTimeEdit *>("deadlineTime")->setTime(QTime(0, 0));
      midnight.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(midnight.value() && midnight.value()->dueTime);
      const auto midnightLocal = taskcompass::civilAt(*rules, "America/Denver",
         taskcompass::joinUtc({*midnight.value()->dueDate, *midnight.value()->dueTime}));
      const auto expectedMidnightDate = taskcompass::CivilDate{std::chrono::year{2026}/std::chrono::December/std::chrono::day{20}};
      QCOMPARE(midnightLocal.date, expectedMidnightDate);
      QCOMPARE(midnightLocal.time, taskcompass::TimeOfDay::zero());

      taskcompass::Deadline precise;
      precise.dueDate = taskcompass::CivilDate{std::chrono::year{2026}/std::chrono::December/std::chrono::day{20}};
      precise.dueTime = std::chrono::hours(19) + std::chrono::minutes(5) + std::chrono::seconds(23) + std::chrono::milliseconds(456);
      precise.dueTimeMode = taskcompass::DueTimeMode::FIXED;
      precise.dueTimeZone = "Asia/Kathmandu";
      DeadlineEditDialog unchanged(precise, "America/Denver", rules);
      unchanged.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(unchanged.value());
      QCOMPARE(unchanged.value()->dueTime, precise.dueTime);

      DeadlineEditDialog dateEdited(precise, "America/Denver", rules);
      const auto oldLocalDate = dateEdited.findChild<QDateEdit *>("deadlineDate")->date();
      dateEdited.findChild<QDateEdit *>("deadlineDate")->setDate(oldLocalDate.addDays(1));
      dateEdited.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(dateEdited.value());
      QCOMPARE(dateEdited.value()->dueTime->count() % 60000, precise.dueTime->count() % 60000);

      DeadlineEditDialog timeEdited(precise, "America/Denver", rules);
      auto *timeClock = timeEdited.findChild<QTimeEdit *>("deadlineTime");
      const auto entered = timeClock->time();
      timeClock->setTime(QTime(entered.hour(), entered.minute(), 41, 999));
      timeEdited.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(timeEdited.value());
      QCOMPARE(timeEdited.value()->dueTime->count() % 60000, std::int64_t{0});

      DeadlineEditDialog dateOnly({}, "America/Denver", rules);
      dateOnly.findChild<QCheckBox *>("deadlineDateEnabled")->setChecked(true);
      dateOnly.findChild<QDateEdit *>("deadlineDate")->setDate(QDate(2026, 12, 20));
      dateOnly.findChild<QDialogButtonBox *>()->button(QDialogButtonBox::Save)->click();
      QVERIFY(dateOnly.value());
      QVERIFY(dateOnly.value()->dueDate);
      QVERIFY(!dateOnly.value()->dueTime);
   }

   void timeDisplayPreferencePersistsInSharedApplicationScope() {
      auto preferences = std::make_shared<MemoryDesktopPreferences>();
      PersistentTaskController controller([preferences]() {
         auto session = std::make_unique<PersistentTaskSession>();
         session->repository = std::make_unique<MemoryTaskRepository>();
         session->service = std::make_unique<taskcompass::TaskService>(*session->repository, uuid(),
            []() { return 1000; }, uuid);
         session->preferenceRepository = std::make_unique<MemoryDesktopPreferences>(*preferences);
         auto *repository = session->preferenceRepository.get();
         session->preferences = std::make_unique<taskcompass::PreferenceService>(*repository, uuid);
         session->datasetId = preferences->datasetId();
         return session;
      });
      controller.reload();
      QTRY_VERIFY_WITH_TIMEOUT(controller.isReady(), 2000);
      QVERIFY(!controller.use24HourTime());
      controller.saveTimeDisplayFormat(true);
      QTRY_VERIFY_WITH_TIMEOUT(controller.isReady() && !controller.isBusy() && controller.use24HourTime(), 2000);
      const auto rows = preferences->preferences(taskcompass::DEFAULT_APPLICATION_USER_ID);
      QCOMPARE(rows.size(), std::size_t{1});
      QCOMPARE(rows.front().scope, (taskcompass::PreferenceScope{{}, "taskcompass"}));
      QCOMPARE(rows.front().key, std::string("timeDisplayFormat.v1"));
      QCOMPARE(rows.front().jsonValue, std::string("\"24-hour\""));
      controller.reload();
      QTRY_VERIFY_WITH_TIMEOUT(controller.isReady() && !controller.isBusy() && controller.use24HourTime(), 2000);
      controller.saveTimeDisplayFormat(false);
      QTRY_VERIFY_WITH_TIMEOUT(controller.isReady() && !controller.isBusy() && !controller.use24HourTime(), 2000);
      const auto twelveHourRows = preferences->preferences(taskcompass::DEFAULT_APPLICATION_USER_ID);
      QCOMPARE(twelveHourRows.size(), std::size_t{1});
      QCOMPARE(twelveHourRows.front().jsonValue, std::string("\"12-hour\""));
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

   void calendarPreferencesWindowAdvancesPlanningRevision() {
      const auto datasetId = uuid();
      auto preferences = std::make_shared<MemoryDesktopPreferences>();
      preferences->state->settings.datasetId = datasetId;
      preferences->state->settings.calendarZone = "America/Denver";
      preferences->state->settings.updatedAt = 1000;
      preferences->state->settings.localRevision = 1;
      PersistentTaskWindow window([datasetId, preferences]() {
         auto session = std::make_unique<PersistentTaskSession>();
         auto workspace = std::make_unique<MemoryWorkspaceRepository>();
         workspace->snapshot.schemaVersion = 4;
         workspace->snapshot.calendarZone = "America/Denver";
         auto *workspacePointer = workspace.get();
         session->workspaceRepository = std::move(workspace);
         session->commands = std::make_unique<taskcompass::CommandService>(
            *workspacePointer, datasetId, []() { return 2000; }, uuid);
         session->preferenceRepository = std::make_unique<MemoryDesktopPreferences>(*preferences);
         auto *preferenceRepository = session->preferenceRepository.get();
         session->preferences = std::make_unique<taskcompass::PreferenceService>(*preferenceRepository, uuid);
         session->datasetId = datasetId;
         return session;
      }, nullptr, []() { return 2000; });
      window.show();
      auto *controller = window.findChild<PersistentTaskController *>();
      QVERIFY(controller);
      QTRY_VERIFY(controller->isReady() && !controller->isBusy());
      auto *action = window.findChild<QAction *>("calendarPreferencesAction");
      QVERIFY(action && action->isEnabled());
      QTimer::singleShot(0, []() {
         auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
         QVERIFY(dialog);
         auto *zone = dialog->findChild<QComboBox *>("calendarPreferencesZone");
         QVERIFY(zone);
         zone->setCurrentText("America/New_York");
         dialog->findChild<QDialogButtonBox *>("calendarPreferencesButtons")
            ->button(QDialogButtonBox::Save)->click();
      });
      action->trigger();
      QTRY_VERIFY(controller->isReady() && !controller->isBusy()
                   && controller->planning().localRevision == 2);
      QCOMPARE(QString::fromStdString(controller->planning().calendarZone), QString("America/New_York"));
      QCOMPARE(preferences->planning(datasetId).localRevision, std::int64_t{2});
      QCOMPARE(preferences->planning(datasetId).calendarZone, std::string("America/New_York"));
      window.close();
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

   void productionWindowUsesDatasetBoundaryAndReconcilesOnStartupResumeReload() {
      QTemporaryDir settingsRoot;
      QVERIFY(settingsRoot.isValid());
      QSettings::setPath(QSettings::IniFormat, QSettings::UserScope, settingsRoot.path());

      const auto now = QDateTime(QDate(2026, 12, 15), QTime(7, 30), QTimeZone("UTC")).toMSecsSinceEpoch();
      const auto delayFor = [now](const QTimeZone &zone) {
         const auto nextDate = QDateTime::fromMSecsSinceEpoch(now, zone).date().addDays(1);
         const QDateTime boundary(nextDate, QTime(0, 0), zone);
         return static_cast<int>(std::clamp<qint64>(boundary.toMSecsSinceEpoch() - now + 50,
                                                   1000, 24LL * 60 * 60 * 1000));
      };
      const auto machineZone = QTimeZone::systemTimeZone();
      const std::vector<QByteArray> candidates{"Asia/Tokyo", "America/Denver", "Pacific/Honolulu", "UTC"};
      QByteArray datasetZone;
      int expectedDelay = 0;
      for (const auto &candidate : candidates) {
         const QTimeZone zone(candidate);
         if (zone.isValid() && candidate != machineZone.id()
             && std::abs(delayFor(zone) - delayFor(machineZone)) > 60'000) {
            datasetZone = candidate;
            expectedDelay = delayFor(zone);
            break;
         }
      }
      QVERIFY2(!datasetZone.isEmpty(), "Test requires a valid dataset zone with a distinct boundary from the machine zone.");

      const auto datasetId = uuid();
      auto reconciliationCalls = std::make_shared<std::atomic<int>>(0);
      auto rules = std::make_shared<taskcompass::QtTimeZoneRules>();
      PersistentTaskWindow window([datasetId, datasetZone, now, reconciliationCalls, rules]() {
         auto session = std::make_unique<PersistentTaskSession>();
         auto repository = std::make_unique<MemoryWorkspaceRepository>();
         repository->snapshot.schemaVersion = 4;
         repository->snapshot.calendarZone = datasetZone.toStdString();
         taskcompass::Task sharedTask;
         sharedTask.id = uuid(); sharedTask.datasetId = datasetId; sharedTask.title = "Before edit";
         sharedTask.status = taskcompass::TaskStatus::ACTIVE;
         sharedTask.createdAt = sharedTask.updatedAt = 1000; sharedTask.localRevision = 1;
         repository->snapshot.tasks.push_back(sharedTask);
         taskcompass::Allocation first;
         first.id = uuid(); first.datasetId = datasetId; first.taskId = sharedTask.id;
         first.status = taskcompass::AllocationStatus::ALLOCATED; first.scheduledDate = "2026-12-15";
         first.createdAt = first.updatedAt = 1000; first.localRevision = 1;
         auto second = first; second.id = uuid(); second.scheduledDate = "2026-12-16";
         repository->snapshot.allocations = {first, second};
         auto *repositoryPointer = repository.get();
         session->workspaceRepository = std::move(repository);
         session->timeZoneRules = rules;
         session->commands = std::make_unique<taskcompass::CommandService>(
            *repositoryPointer, datasetId, [now]() { return now; }, uuid, rules.get());
         session->datasetId = datasetId;
         session->reconcileCurrentDay = [reconciliationCalls]() { ++*reconciliationCalls; };
         return session;
      }, nullptr, [now]() { return now; });
      window.show();

      auto *timer = window.findChild<QTimer *>("datasetCalendarBoundaryTimer");
      QVERIFY(timer);
      auto *controller = window.findChild<PersistentTaskController *>();
      QVERIFY(controller);
      QTRY_VERIFY(controller->isReady());
      QTRY_VERIFY(timer->isActive());
      QCOMPARE(timer->interval(), expectedDelay);
      QCOMPARE(reconciliationCalls->load(), 1); // Initial session load/startup.
      auto *table = window.findChild<QTableView *>();
      QVERIFY(table);
      QCOMPARE(table->model()->rowCount(), 2);
      QCOMPARE(controller->tasks().size(), std::size_t(1));
      QString selectedAllocationId;
      for (int row = 0; row < table->model()->rowCount(); ++row) {
         const auto index = table->model()->index(row, 0);
         if (index.data(PersistentTaskModel::ALLOCATION_ID_ROLE).isValid()) {
            selectedAllocationId = index.data(PersistentTaskModel::ALLOCATION_ID_ROLE).toString();
         }
      }
      QVERIFY(!selectedAllocationId.isEmpty());
      for (int row = 0; row < table->model()->rowCount(); ++row) {
         if (table->model()->index(row, 0).data(PersistentTaskModel::ALLOCATION_ID_ROLE).toString() == selectedAllocationId) {
            table->selectRow(row);
            break;
         }
      }
      taskcompass::TaskCommand edit;
      edit.operation = taskcompass::TaskOperation::EDIT;
      edit.taskId = controller->tasks().front().id;
      edit.expectedRevision = controller->tasks().front().localRevision;
      edit.title = "After edit";
      controller->execute(edit);
      QTRY_VERIFY(controller->isReady() && !controller->isBusy()
                  && controller->tasks().front().title == "After edit");
      QCOMPARE(table->model()->rowCount(), 2);
      for (int row = 0; row < table->model()->rowCount(); ++row) {
         QCOMPARE(table->model()->index(row, 0).data().toString(), QString("After edit"));
      }
      QCOMPARE(table->currentIndex().data(PersistentTaskModel::ALLOCATION_ID_ROLE).toString(), selectedAllocationId);

      controller->reload();
      QTRY_COMPARE(reconciliationCalls->load(), 3); // Explicit reload after resume/recovery.
      QTRY_VERIFY(controller->isReady() && !controller->isBusy());
      Q_EMIT qApp->applicationStateChanged(Qt::ApplicationInactive);
      Q_EMIT qApp->applicationStateChanged(Qt::ApplicationActive);
      QTRY_COMPARE(reconciliationCalls->load(), 4); // Platform resume/reactivation hook.
      window.close();

      const QTimeZone zone(datasetZone);
      const auto boundaryDate = QDateTime::fromMSecsSinceEpoch(now, zone).date().addDays(1);
      const QDateTime boundary(boundaryDate, QTime(0, 0), zone);
      QVERIFY(boundary.isValid());
      auto controlledNow = std::make_shared<std::atomic<qint64>>(boundary.toMSecsSinceEpoch() - 1500);
      auto boundaryCalls = std::make_shared<std::atomic<int>>(0);
      PersistentTaskWindow boundaryWindow([datasetId, datasetZone, controlledNow, boundaryCalls, rules]() {
         auto session = std::make_unique<PersistentTaskSession>();
         auto repository = std::make_unique<MemoryWorkspaceRepository>();
         repository->snapshot.schemaVersion = 4;
         repository->snapshot.calendarZone = datasetZone.toStdString();
         auto *repositoryPointer = repository.get();
         session->workspaceRepository = std::move(repository);
         session->timeZoneRules = rules;
         session->commands = std::make_unique<taskcompass::CommandService>(
            *repositoryPointer, datasetId,
            [controlledNow]() { return controlledNow->load(); }, uuid, rules.get());
         session->datasetId = datasetId;
         session->reconcileCurrentDay = [boundaryCalls]() { ++*boundaryCalls; };
         return session;
      }, nullptr, [controlledNow]() { return controlledNow->load(); }, true);
      boundaryWindow.show();
      auto *boundaryController = boundaryWindow.findChild<PersistentTaskController *>();
      auto *boundaryTimer = boundaryWindow.findChild<QTimer *>("datasetCalendarBoundaryTimer");
      QVERIFY(boundaryController);
      QVERIFY(boundaryTimer);
      QTRY_VERIFY(boundaryController->isReady());
      QTRY_COMPARE(boundaryCalls->load(), 1);
      QCOMPARE(boundaryTimer->interval(), 1000);
      controlledNow->store(boundary.toMSecsSinceEpoch() + 1);
      QTRY_COMPARE_WITH_TIMEOUT(boundaryCalls->load(), 2, 2500);
      boundaryWindow.close();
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

   void schema4ProjectTaskDialogDoesNotShowOrphanedDateEditor() {
      const auto datasetId = uuid();
      taskcompass::Pillar pillar;
      pillar.id = uuid(); pillar.datasetId = datasetId; pillar.name = "Acceptance Pillar";
      pillar.createdAt = pillar.updatedAt = 1000; pillar.localRevision = 1;
      taskcompass::Project project;
      static_cast<taskcompass::OrganizationFields &>(project) = pillar;
      project.id = uuid(); project.title = "Acceptance Project"; project.pillarId = pillar.id;
      PersistentTaskWindow window([datasetId, pillar, project]() {
         auto session = std::make_unique<PersistentTaskSession>();
         auto repository = std::make_unique<MemoryWorkspaceRepository>();
         repository->snapshot.schemaVersion = 4;
         repository->snapshot.calendarZone = "UTC";
         repository->snapshot.organizations = {pillar, project};
         auto *repositoryPointer = repository.get();
         session->workspaceRepository = std::move(repository);
         session->commands = std::make_unique<taskcompass::CommandService>(
            *repositoryPointer, datasetId, []() { return 1797361200000LL; }, uuid);
         session->datasetId = datasetId;
         return session;
      }, nullptr, []() { return 1797361200000LL; });
      window.show();
      auto *controller = window.findChild<PersistentTaskController *>();
      auto *tree = window.findChild<QTreeView *>("organizationTree");
      auto *treeModel = qobject_cast<OrganizationTreeModel *>(tree->model());
      QVERIFY(controller && treeModel);
      QTRY_VERIFY(controller->isReady() && !controller->isBusy());
      tree->setCurrentIndex(treeModel->indexFor({taskcompass::OrganizationKind::PROJECT, project.id}));
      auto *create = window.findChild<QAction *>("newOwnedTaskAction");
      QVERIFY(create && create->isEnabled());
      QTimer::singleShot(0, []() {
         auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
         QVERIFY(dialog);
         auto *title = dialog->findChild<QLineEdit *>("titleEdit");
         const auto dateEditors = dialog->findChildren<QDateEdit *>();
         QCOMPARE(dateEditors.size(), 1);
         QVERIFY(title);
         QVERIFY(!dateEditors.front()->geometry().intersects(title->geometry()));
         title->setText("Project-owned task");
         dialog->accept();
      });
      create->trigger();
      QTRY_VERIFY(!controller->isBusy());
      const auto workspace = controller->workspace();
      QCOMPARE(workspace.tasks.size(), std::size_t(1));
      QCOMPARE(workspace.tasks.front().title, std::string("Project-owned task"));
      QCOMPARE(workspace.tasks.front().owner.kind, taskcompass::TaskOwnerKind::PROJECT);
      QCOMPARE(workspace.tasks.front().owner.id, project.id);
      QCOMPARE(workspace.allocations.size(), std::size_t(1));
      window.close();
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

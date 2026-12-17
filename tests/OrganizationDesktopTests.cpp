#include "MemoryWorkspaceRepository.h"
#include "domain/FractionalRank.h"
#include "desktop/models/OrganizationTreeModel.h"
#include "desktop/dialogs/OrganizationMoveDialog.h"
#include "desktop/dialogs/OrganizationEditDialog.h"
#include "desktop/persistent/PersistentTaskWindow.h"
#include "desktop/persistent/PersistentTaskModel.h"
#include "desktop/persistent/PersistentTaskFilter.h"
#include "desktop/persistent/PersistentTaskOrderView.h"
#include <QAbstractItemModelTester>
#include <QApplication>
#include <QAction>
#include <QCheckBox>
#include <QComboBox>
#include <QDateEdit>
#include <QDialogButtonBox>
#include <QLineEdit>
#include <QLabel>
#include <QListWidget>
#include <QDropEvent>
#include <QPushButton>
#include <QMessageBox>
#include <QSignalSpy>
#include <QTableView>
#include <QStatusBar>
#include <QShortcut>
#include <QInputDialog>
#include <QTextEdit>
#include <QTreeView>
#include <QMenu>
#include <QToolButton>
#include <QMimeData>
#include <QIcon>
#include <QPalette>
#include <QToolBar>
#include <QTemporaryDir>
#include <QTest>
#include <QTimer>
#include <QDateTime>
#include <QTimeZone>
#include <QUuid>
#include <limits>

using namespace taskcompass;
namespace {
std::string uuid() { return QUuid::createUuid().toString(QUuid::WithoutBraces).toStdString(); }
const std::string DATASET = "00000000-0000-4000-8000-000000000001";
WorkspaceSnapshot sample() {
   Pillar pillar; pillar.id = uuid(); pillar.datasetId = DATASET; pillar.name = "Home";
   pillar.createdAt = pillar.updatedAt = 1000; pillar.localRevision = 1;
   Project project; static_cast<OrganizationFields &>(project) = pillar; project.id = uuid(); project.title = "Project"; project.pillarId = pillar.id;
   Objective objective; static_cast<OrganizationFields &>(objective) = pillar; objective.id = uuid(); objective.title = "Outcome"; objective.projectId = project.id;
   Task task{uuid(), DATASET, "Task", {}, TaskStatus::ACTIVE, 1000, 1000, {}, {}, 1, {TaskOwnerKind::OBJECTIVE, objective.id}};
   return {{task}, {pillar, project, objective}};
}
class SharedMemory : public WorkspaceRepository {
public:
   explicit SharedMemory(std::shared_ptr<MemoryWorkspaceRepository> store) : store(std::move(store)) {}
   WorkspaceSnapshot read() override { return store->read(); }
   WorkspaceReceipt transact(const Prepare &prepare) override { return store->transact(prepare); }
private:
   std::shared_ptr<MemoryWorkspaceRepository> store;
};
PersistentTaskController::SessionFactory factory(const std::shared_ptr<MemoryWorkspaceRepository> &store) {
   return [store]() {
      auto session = std::make_unique<PersistentTaskSession>();
      session->workspaceRepository = std::make_unique<SharedMemory>(store);
      session->commands = std::make_unique<CommandService>(*session->workspaceRepository, DATASET, []() { return 2000; }, uuid);
      return session;
   };
}
WorkspaceSnapshot taskOrderSample(bool many = false) {
   auto snapshot = sample();
   snapshot.schemaVersion = 3;
   const auto home = uuid();
   const auto office = uuid();
   const auto empty = uuid();
   const auto archived = uuid();
   snapshot.contexts = {
      {home, DATASET, "Home", "001", 1000, 1000, {}, {}, 1},
      {office, DATASET, "Office", "01", 1000, 1000, {}, {}, 1},
      {empty, DATASET, "Empty", "1", 1000, 1000, {}, {}, 1},
      {archived, DATASET, "Archived", "11", 1000, 1000, 1000, {}, 1}
   };
   snapshot.tasks.clear();
   const auto addTask = [&](std::string title, const std::string &context, std::int64_t priority, std::string rank,
                            TaskStatus status = TaskStatus::ACTIVE, TaskOwner owner = {}) {
      const auto id = uuid();
      snapshot.tasks.push_back({id, DATASET, std::move(title), {}, status, 1000, 1000,
                                status == TaskStatus::COMPLETED ? std::optional<Timestamp>(1000) : std::nullopt,
                                {}, 1, std::move(owner), priority, std::move(rank)});
      if (!context.empty()) { snapshot.taskContexts.push_back({uuid(), DATASET, id, context, 1000, 1000, {}, 1}); }
   };
   addTask("Home A", home, 5, "01");
   addTask("Home B", home, 5, "1");
   addTask("Home C", home, 5, "11", TaskStatus::ACTIVE,
           {TaskOwnerKind::OBJECTIVE, organizationFields(snapshot.organizations.back()).id});
   addTask("Office completed anchor", office, 1, "01", TaskStatus::COMPLETED);
   addTask("Office urgent", office, 1, "1");
   addTask("Office later", office, 7, "1");
   addTask("Archived link", archived, 5, "1");
   addTask("Independent task", {}, 5, "11");
   if (many) {
      for (int i = 1; i <= 36; ++i) {
         addTask("Scroll task " + std::to_string(i), office, 9, seedRank(i, 36));
      }
   }
   return snapshot;
}
void confirmMessage() {
   QTimer::singleShot(0, []() {
      auto *message = qobject_cast<QMessageBox *>(QApplication::activeModalWidget());
      QVERIFY(message);
      QVERIFY(message->text().contains("2 descendant organizations and 1 tasks"));
      message->button(QMessageBox::Yes)->click();
   });
}
}

class OrganizationDesktopTests : public QObject {
   Q_OBJECT
private slots:
   void subtreeCountsIconsAndExclusions() {
      auto snapshot = sample();
      const auto root = organizationKey(snapshot.organizations[0]);
      const auto project = organizationKey(snapshot.organizations[1]);
      const auto objective = organizationKey(snapshot.organizations[2]);
      auto subpillar = std::get<Pillar>(snapshot.organizations[0]); subpillar.id = uuid(); subpillar.name = "Sub"; subpillar.parentPillarId = root.id;
      auto branch = std::get<Project>(snapshot.organizations[1]); branch.id = uuid(); branch.pillarId = subpillar.id;
      auto nested = branch; nested.id = uuid(); nested.pillarId.reset(); nested.parentProjectId = project.id;
      auto outcome = std::get<Objective>(snapshot.organizations[2]); outcome.id = uuid(); outcome.projectId.reset(); outcome.pillarId = subpillar.id;
      snapshot.organizations.insert(snapshot.organizations.end(), {subpillar, branch, nested, outcome});
      auto addTask = [&](TaskOwner owner) {
         auto task = snapshot.tasks.front(); task.id = uuid(); task.owner = owner; snapshot.tasks.push_back(task);
      };
      addTask({TaskOwnerKind::PROJECT, project.id}); addTask({TaskOwnerKind::PROJECT, nested.id});
      addTask({TaskOwnerKind::PROJECT, branch.id}); addTask({TaskOwnerKind::OBJECTIVE, outcome.id});
      addTask({});
      auto completed = snapshot.tasks.front(); completed.id = uuid(); completed.status = TaskStatus::COMPLETED; completed.completedAt = 1000;
      snapshot.tasks.push_back(completed);
      auto deleted = snapshot.tasks.front(); deleted.id = uuid(); deleted.deletedAt = 1000; snapshot.tasks.push_back(deleted);
      OrganizationTreeModel model;
      auto count = [&](OrganizationKey key) { return model.indexFor(key).data(OrganizationTreeModel::OPEN_COUNT_ROLE).toULongLong(); };
      model.replace(snapshot, true, false);
      QCOMPARE(count(root), 5ULL); QCOMPARE(count(project), 3ULL); QCOMPARE(count(objective), 1ULL);
      QCOMPARE(count(organizationKey(subpillar)), 2ULL); QCOMPARE(count(organizationKey(nested)), 1ULL);
      QVERIFY(model.index(2, 0).data().toString().contains("Pillars"));
      QVERIFY(!model.index(2, 0).data().toString().contains("Organization"));
      QCOMPARE(model.indexFor(root).data().toString(), QString("Home (5)"));
      for (const auto &index : model.organizationIndexes()) {
         QVERIFY(!index.data().toString().startsWith(index.data(OrganizationTreeModel::TYPE_ROLE).toString() + ":"));
         QVERIFY(index.data(Qt::ToolTipRole).toString().contains(index.data(OrganizationTreeModel::ID_ROLE).toString()));
         QVERIFY(index.data(Qt::AccessibleTextRole).toString().contains(index.data(OrganizationTreeModel::TYPE_ROLE).toString()));
         QVERIFY(index.data(Qt::AccessibleDescriptionRole).toString().contains(index.data(OrganizationTreeModel::PATH_ROLE).toString()));
      }
      const auto oldPalette = QApplication::palette();
      for (const auto foreground : {QColor(Qt::black), QColor(Qt::white)}) {
         QPalette palette = oldPalette; palette.setColor(QPalette::Text, foreground); QApplication::setPalette(palette);
         const auto pillarImage = qvariant_cast<QIcon>(model.indexFor(root).data(Qt::DecorationRole)).pixmap(48, 48).toImage();
         const auto projectImage = qvariant_cast<QIcon>(model.indexFor(project).data(Qt::DecorationRole)).pixmap(48, 48).toImage();
         const auto objectiveImage = qvariant_cast<QIcon>(model.indexFor(objective).data(Qt::DecorationRole)).pixmap(48, 48).toImage();
         QVERIFY(!pillarImage.isNull()); QVERIFY(pillarImage != projectImage); QVERIFY(projectImage != objectiveImage);
         bool visible = false;
         for (int y = 0; y < pillarImage.height(); ++y) {
            for (int x = 0; x < pillarImage.width(); ++x) {
               const auto pixel = pillarImage.pixelColor(x, y);
               if (pixel.alpha() > 128) { visible = true; QCOMPARE(pixel.red(), foreground.red()); }
            }
         }
         QVERIFY(visible);
      }
      QApplication::setPalette(oldPalette);
      std::get<Project>(snapshot.organizations[5]).archivedAt = 1000;
      model.replace(snapshot, true, false); QCOMPARE(count(root), 4ULL); QCOMPARE(count(project), 2ULL);
      std::get<Pillar>(snapshot.organizations[3]).archivedAt = 1000;
      model.replace(snapshot, true, false); QCOMPARE(count(root), 2ULL); QCOMPARE(count(organizationKey(branch)), 0ULL);
      std::get<Pillar>(snapshot.organizations[3]).archivedAt.reset();
      model.replace(snapshot, true, true); QCOMPARE(count(objective), 1ULL); QCOMPARE(count(organizationKey(outcome)), 1ULL);
      // Sorting is by the raw name, independent of count text and UUID order.
      auto alpha = std::get<Pillar>(snapshot.organizations[0]); alpha.id = uuid(); alpha.name = "alpha";
      snapshot.organizations.push_back(alpha);
      model.replace(snapshot, true, false);
      QCOMPARE(model.index(3, 0).data(OrganizationTreeModel::ID_ROLE).toString(), QString::fromStdString(alpha.id));
      QVERIFY(model.index(3, 0).data().toString().endsWith("(0)"));
   }
   void dailyControlsRespectCalendarMidnight() {
      QSettings settings(QSettings::IniFormat, QSettings::UserScope, "TaskCompass", "Desktop");
      const auto previousZone = settings.value("calendarZone");
      settings.setValue("calendarZone", QByteArray("America/Denver"));
      auto store = std::make_shared<MemoryWorkspaceRepository>();
      store->snapshot = taskOrderSample();
      store->snapshot.tasks.front().type = TaskType::REPEATABLE;
      store->snapshot.tasks.front().dueDate = "2026-02-01";
      const auto id = store->snapshot.tasks.front().id;
      auto now = QDateTime::fromString("2026-03-08T06:59:59Z", Qt::ISODate).toMSecsSinceEpoch();
      PersistentTaskWindow window(factory(store), nullptr, [&] { return now; });
      if (previousZone.isValid()) { settings.setValue("calendarZone", previousZone); }
      else { settings.remove("calendarZone"); }
      window.show();
      auto *controller = window.findChild<PersistentTaskController *>();
      QTRY_VERIFY(controller->isReady() && !controller->isBusy());
      auto *table = window.findChild<QTableView *>("persistentTaskTable");
      auto *model = table->model();
      const auto taskIndex = [&](int column) {
         for (int row = 0; row < model->rowCount(); ++row) {
            const auto index = model->index(row, column);
            if (index.data(Qt::UserRole).toString().toStdString() == id) { return index; }
         }
         return QModelIndex{};
      };
      const auto done = [&] { return taskIndex(PersistentTaskModel::DONE_FOR_NOW_COLUMN); };
      QVERIFY(done().flags().testFlag(Qt::ItemIsUserCheckable));
      QVERIFY(!taskIndex(PersistentTaskModel::STATUS_COLUMN).flags().testFlag(Qt::ItemIsEnabled));
      QVERIFY(!model->setData(taskIndex(PersistentTaskModel::STATUS_COLUMN), Qt::Checked, Qt::CheckStateRole));
      QVERIFY(model->setData(done(), Qt::Checked, Qt::CheckStateRole));
      QTRY_COMPARE(taskIndex(PersistentTaskModel::DUE_DATE_COLUMN).data().toString(), QString("2026-03-08"));
      QCOMPARE(done().data(Qt::CheckStateRole).toInt(), int(Qt::Unchecked));
      QCOMPARE(taskIndex(PersistentTaskModel::ALLOCATION_COLUMN).data().toString(), QString("Allocated"));
      QVERIFY(!window.findChild<QCheckBox *>("closedTodayOnly"));
      now += 1000;
      controller->undo();
      QTRY_COMPARE(taskIndex(PersistentTaskModel::DUE_DATE_COLUMN).data().toString(), QString("2026-02-01"));
      controller->redo();
      QTRY_COMPARE(taskIndex(PersistentTaskModel::DUE_DATE_COLUMN).data().toString(), QString("2026-03-08"));
      QVERIFY(controller->workspace().workEntries.empty());
   }

   void dailyTaskEditorSetsAndClearsDueDate() {
      auto store = std::make_shared<MemoryWorkspaceRepository>();
      store->snapshot = taskOrderSample();
      PersistentTaskWindow window(factory(store));
      window.show();
      auto *controller = window.findChild<PersistentTaskController *>();
      QTRY_VERIFY(controller->isReady() && !controller->isBusy());
      const auto edit = [&](const char *actionName, const std::function<void(QDialog *)> &apply) {
         auto *action = window.findChild<QAction *>(actionName);
         QVERIFY(action && action->isEnabled());
         QTimer::singleShot(0, [&] {
            auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
            QVERIFY(dialog);
            apply(dialog);
            dialog->accept();
         });
         action->trigger();
      };
      edit("newTaskAction", [](QDialog *dialog) {
         dialog->findChild<QLineEdit *>("titleEdit")->setText("Dated capture");
         auto *type = dialog->findChild<QComboBox *>("taskType");
         auto *enable = dialog->findChild<QCheckBox *>("hasDueDate");
         auto *date = dialog->findChild<QDateEdit *>("dueDate");
         QCOMPARE(type->currentIndex(), 0);
         QVERIFY(!enable->isChecked() && !date->isEnabled());
         type->setCurrentIndex(1);
         enable->setChecked(true);
         date->setDate(QDate(2026, 4, 15));
      });
      const auto captured = [&] {
         const auto tasks = controller->tasks();
         const auto found = std::ranges::find(tasks, std::string("Dated capture"), &Task::title);
         return found == tasks.end() ? Task{} : *found;
      };
      QTRY_VERIFY(captured().dueDate == "2026-04-15");
      const auto id = captured().id;
      QCOMPARE(captured().type, TaskType::REPEATABLE);
      auto *table = window.findChild<QTableView *>("persistentTaskTable");
      for (int row = 0; row < table->model()->rowCount(); ++row) {
         const auto index = table->model()->index(row, PersistentTaskModel::TITLE_COLUMN);
         if (index.data(Qt::UserRole).toString().toStdString() == id) { table->selectRow(row); break; }
      }
      edit("editTaskAction", [](QDialog *dialog) {
         auto *due = dialog->findChild<QDateEdit *>("dueDate");
         QCOMPARE(due->date(), QDate(2026, 4, 15));
         due->setDate(QDate(2026, 4, 20));
      });
      QTRY_VERIFY(captured().dueDate == "2026-04-20");
      edit("editTaskAction", [](QDialog *dialog) {
         dialog->findChild<QCheckBox *>("hasDueDate")->setChecked(false);
         dialog->findChild<QComboBox *>("taskType")->setCurrentIndex(0);
      });
      QTRY_VERIFY(!captured().dueDate && captured().type == TaskType::CONSUMABLE);
      controller->undo();
      QTRY_VERIFY(captured().dueDate == "2026-04-20" && captured().type == TaskType::REPEATABLE);
      controller->redo();
      QTRY_VERIFY(!captured().dueDate && captured().type == TaskType::CONSUMABLE && captured().id == id);
   }

   void taskMoveKeyboardAndEligibility() {
      auto store = std::make_shared<MemoryWorkspaceRepository>();
      store->snapshot = taskOrderSample();
      PersistentTaskWindow window(factory(store)); window.show();
      auto *controller = window.findChild<PersistentTaskController *>();
      QTRY_VERIFY(controller->isReady() && !controller->isBusy());
      auto *table = window.findChild<QTableView *>("persistentTaskTable");
      auto *groups = window.findChild<QListWidget *>("taskOrderGroups");
      auto *move = window.findChild<QAction *>("moveTaskAction");
      QCOMPARE(groups->count(), 4);
      QCOMPARE(groups->item(2)->text(), QString("Empty"));
      QCOMPARE(groups->item(3)->text(), QString("No context"));
      table->selectRow(0);
      QTRY_VERIFY(move->isEnabled() && table->dragEnabled());

      auto *contextPane = window.findChild<QAction *>("showTaskContextPaneAction");
      QVERIFY(contextPane && contextPane->isChecked() && groups->isVisible());
      contextPane->trigger();
      QVERIFY(groups->isHidden() && move->isEnabled() && table->dragEnabled());
      contextPane->trigger();
      QVERIFY(groups->isVisible());

      auto *orderView = window.findChild<PersistentTaskOrderView *>();
      auto *preview = window.findChild<QLabel *>("taskMovePreview");
      QVERIFY(orderView && preview);
      const QString originalStatus = window.statusBar()->currentMessage();
      const QString description = "Home · priority 5 · before Home A";
      orderView->previewChanged(description);
      QVERIFY(preview->isVisible());
      QCOMPARE(preview->text(), description);
      QCOMPARE(window.statusBar()->currentMessage(), originalStatus);
      orderView->clearPreview();
      QVERIFY(preview->isHidden());
      QCOMPARE(window.statusBar()->currentMessage(), originalStatus);

      auto *search = window.findChild<QLineEdit *>("searchEdit");
      search->setText("Home A");
      QVERIFY(!move->isEnabled() && !table->dragEnabled());
      search->clear();
      table->sortByColumn(PersistentTaskModel::PRIORITY_COLUMN, Qt::AscendingOrder);
      QVERIFY(!move->isEnabled() && !table->dragEnabled());
      table->sortByColumn(PersistentTaskModel::CONTEXT_COLUMN, Qt::AscendingOrder);
      table->selectRow(0);
      QTRY_VERIFY(move->isEnabled());
      auto *completed = window.findChild<QCheckBox *>("showCompleted");
      completed->setChecked(true);
      QVERIFY(!move->isEnabled());
      completed->setChecked(false);
      table->selectRow(0);

      const auto id = controller->workspace().tasks.front().id;
      QTimer::singleShot(0, []() {
         if (auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget())) { dialog->reject(); }
      });
      move->trigger();
      QCOMPARE(store->receipts.size(), std::size_t(0));
      QMimeData external;
      QDropEvent event(QPointF(10, 10), Qt::MoveAction, &external, Qt::LeftButton, Qt::NoModifier);
      QApplication::sendEvent(table->viewport(), &event);
      QVERIFY(!event.isAccepted());
      QCOMPARE(store->receipts.size(), std::size_t(0));

      bool sawPreview = false;
      QTimer::singleShot(0, [&]() {
         auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
         if (!dialog) { return; }
         auto *group = dialog->findChild<QComboBox *>("taskMoveGroup");
         auto *position = dialog->findChild<QComboBox *>("taskMovePosition");
         auto *label = dialog->findChild<QLabel *>("keyboardTaskMovePreview");
         if (!group || !position || !label) { dialog->reject(); return; }
         group->setCurrentIndex(1);
         position->setCurrentIndex(0);
         sawPreview = label->text().contains("Office") && label->text().contains("priority 1")
                   && label->text().contains("before") && label->text().contains("Office urgent");
         dialog->accept();
      });
      move->trigger();
      QTRY_VERIFY(!controller->isBusy());
      QVERIFY(sawPreview);
      QCOMPARE(store->receipts.size(), std::size_t(1));
      const auto *link = primaryContext(controller->workspace(), id);
      QVERIFY(link);
      QCOMPARE(link->contextId, controller->workspace().contexts.at(1).id);
      QCOMPARE(controller->workspace().tasks.front().priority, 1);
      QCOMPARE(table->selectionModel()->selectedRows(0).front().data(Qt::UserRole).toString(), QString::fromStdString(id));
      controller->undo();
      QTRY_VERIFY(!controller->isBusy());
      QCOMPARE(controller->workspace().tasks.front().priority, 5);

      contextPane->setChecked(false);
      QVERIFY(window.close());
      PersistentTaskWindow reopened(factory(store)); reopened.show();
      auto *newController = reopened.findChild<PersistentTaskController *>();
      QTRY_VERIFY(newController->isReady() && !newController->isBusy());
      auto *savedPaneAction = reopened.findChild<QAction *>("showTaskContextPaneAction");
      QVERIFY(savedPaneAction && !savedPaneAction->isChecked());
      QVERIFY(reopened.findChild<QListWidget *>("taskOrderGroups")->isHidden());
      savedPaneAction->setChecked(true);
      QVERIFY(reopened.close());
   }

   void priorityEditorAcceptsFullSignedRange() {
      auto store = std::make_shared<MemoryWorkspaceRepository>();
      store->snapshot = sample();
      store->snapshot.schemaVersion = 3;
      PersistentTaskWindow window(factory(store)); window.show();
      auto *controller = window.findChild<PersistentTaskController *>();
      QTRY_VERIFY(controller->isReady() && !controller->isBusy());
      auto *table = window.findChild<QTableView *>("persistentTaskTable");
      auto *action = window.findChild<QAction *>("taskPriorityAction");
      table->selectRow(0);
      QTRY_VERIFY(action->isEnabled());
      bool constrained = false;
      QTimer::singleShot(0, [&]() {
         auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
         if (!dialog) { return; }
         auto *input = dialog->findChild<QLineEdit *>("taskPriorityInput");
         auto *buttons = dialog->findChild<QDialogButtonBox *>();
         if (!input || !buttons) { dialog->reject(); return; }
         auto *ok = buttons->button(QDialogButtonBox::Ok);
         const bool untouchedDisabled = !ok->isEnabled();
         input->setText("9223372036854775808");
         const bool overflowDisabled = !ok->isEnabled();
         input->setText("9223372036854775807");
         constrained = untouchedDisabled && overflowDisabled && ok->isEnabled();
         ok->click();
         if (!constrained) { dialog->reject(); }
      });
      action->trigger();
      QTRY_VERIFY(!controller->isBusy());
      QVERIFY(constrained);
      QCOMPARE(controller->workspace().tasks.front().priority, std::numeric_limits<std::int64_t>::max());
      controller->undo();
      QTRY_VERIFY(!controller->isBusy());
      QCOMPARE(controller->workspace().tasks.front().priority, 5);
   }

   void contextPickerUsesSelectedIdentityWhenCaptionsCollide() {
      auto store = std::make_shared<MemoryWorkspaceRepository>();
      store->snapshot = sample();
      store->snapshot.schemaVersion = 3;
      const auto first = uuid();
      const auto second = uuid();
      const auto literal = uuid();
      store->snapshot.contexts = {
         {first, DATASET, "Desk", "1", 1000, 1000, {}, {}, 1},
         {second, DATASET, "Desk", "11", 1000, 1000, {}, {}, 1},
         {literal, DATASET, "Desk (" + first + ")", "111", 1000, 1000, {}, {}, 1}
      };
      PersistentTaskWindow window(factory(store)); window.show();
      auto *controller = window.findChild<PersistentTaskController *>();
      QTRY_VERIFY(controller->isReady() && !controller->isBusy());
      auto *table = window.findChild<QTableView *>("persistentTaskTable");
      auto *action = window.findChild<QAction *>("assignContextAction");
      table->selectRow(0);
      QTRY_VERIFY(action->isEnabled());
      bool distinguishable = false;
      QTimer::singleShot(0, [&]() {
         auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
         if (!dialog) { return; }
         auto *picker = dialog->findChild<QComboBox *>("contextPicker");
         if (!picker || picker->count() != 4) { dialog->reject(); return; }
         distinguishable = picker->itemText(1) != picker->itemText(3);
         picker->setCurrentIndex(3);
         dialog->accept();
      });
      action->trigger();
      QTRY_VERIFY(!controller->isBusy());
      QVERIFY(distinguishable);
      const auto &snapshot = controller->workspace();
      const auto *link = primaryContext(snapshot, snapshot.tasks.front().id);
      QVERIFY(link);
      QCOMPARE(link->contextId, literal);
   }

   void countRefreshPreservesNavigationAndSharedHistory() {
      QSettings settings(QSettings::IniFormat, QSettings::UserScope, "TaskCompass", "Desktop"); settings.clear();
      auto store = std::make_shared<MemoryWorkspaceRepository>(); store->snapshot = sample();
      PersistentTaskWindow window(factory(store)); window.show();
      auto *controller = window.findChild<PersistentTaskController *>();
      QTRY_VERIFY(controller->isReady() && !controller->isBusy());
      auto *tree = window.findChild<QTreeView *>("organizationTree");
      auto *model = qobject_cast<OrganizationTreeModel *>(tree->model());
      const auto root = organizationKey(store->snapshot.organizations[0]);
      const auto objective = organizationKey(store->snapshot.organizations[2]);
      tree->setExpanded(model->indexFor(root), true); tree->setCurrentIndex(model->indexFor(objective));
      window.findChild<QLineEdit *>("searchEdit")->setText("no matching tasks");
      auto count = [&]() { return model->indexFor(root).data(OrganizationTreeModel::OPEN_COUNT_ROLE).toULongLong(); };
      QCOMPARE(count(), 1ULL);
      auto task = store->snapshot.tasks.front();
      controller->execute({TaskOperation::COMPLETE, task.id, task.localRevision, {}, {}});
      QTRY_VERIFY(!controller->isBusy()); QCOMPARE(count(), 0ULL);
      QCOMPARE(model->keyAt(tree->currentIndex()), std::optional(objective)); QVERIFY(tree->isExpanded(model->indexFor(root)));
      controller->undo(); QTRY_VERIFY(!controller->isBusy()); QCOMPARE(count(), 1ULL);
      controller->redo(); QTRY_VERIFY(!controller->isBusy()); QCOMPARE(count(), 0ULL);
      task = store->snapshot.tasks.front();
      controller->execute({TaskOperation::REOPEN, task.id, task.localRevision, {}, {}});
      QTRY_VERIFY(!controller->isBusy()); QCOMPARE(count(), 1ULL);
      TaskCommand create; create.title = "Another"; create.ownerChange = task.owner;
      controller->execute(create); QTRY_VERIFY(!controller->isBusy()); QCOMPARE(count(), 2ULL);
      auto created = store->snapshot.tasks.back();
      TaskCommand edit{TaskOperation::EDIT, created.id, created.localRevision, created.title, created.notes}; edit.ownerChange = TaskOwner{};
      controller->execute(edit); QTRY_VERIFY(!controller->isBusy()); QCOMPARE(count(), 1ULL);
      window.close(); settings.clear();
   }
   void usabilityModelTypesSortingAndDropIntent() {
      auto snapshot = sample();
      auto root = std::get<Pillar>(snapshot.organizations[0]);
      auto child = root; child.id = uuid(); child.name = "zebra"; child.parentPillarId = root.id;
      auto sibling = child; sibling.id = uuid(); sibling.name = "Alpha";
      auto other = root; other.id = uuid(); other.name = "Another";
      auto subproject = std::get<Project>(snapshot.organizations[1]);
      subproject.id = uuid(); subproject.pillarId.reset();
      subproject.parentProjectId = organizationFields(snapshot.organizations[1]).id;
      snapshot.organizations.insert(snapshot.organizations.end(), {child, sibling, other, subproject});
      OrganizationTreeModel model; model.replace(snapshot, true, false);
      QAbstractItemModelTester tester(&model, QAbstractItemModelTester::FailureReportingMode::QtTest);
      const auto rootIndex = model.indexFor(organizationKey(root));
      QCOMPARE(rootIndex.data(OrganizationTreeModel::TYPE_ROLE).toString(), QString("Pillar"));
      QCOMPARE(model.indexFor(organizationKey(child)).data(OrganizationTreeModel::TYPE_ROLE).toString(), QString("Subpillar"));
      QCOMPARE(model.indexFor(organizationKey(subproject)).data(OrganizationTreeModel::TYPE_ROLE).toString(), QString("Subproject"));
      QCOMPARE(model.indexFor(organizationKey(snapshot.organizations[1])).data(OrganizationTreeModel::TYPE_ROLE).toString(), QString("Project"));
      QCOMPARE(model.indexFor(organizationKey(snapshot.organizations[2])).data(OrganizationTreeModel::TYPE_ROLE).toString(), QString("Objective"));
      QCOMPARE(model.index(0, 0, rootIndex).data(OrganizationTreeModel::ID_ROLE).toString(), QString::fromStdString(sibling.id));
      QVERIFY(!(model.flags(model.index(2, 0)) & Qt::ItemIsSelectable));
      QVERIFY(!(model.flags(rootIndex) & Qt::ItemIsDragEnabled));
      model.setReparentingEnabled(true);
      std::unique_ptr<QMimeData> drag(model.mimeData({rootIndex}));
      QVERIFY(!model.canDropMimeData(drag.get(), Qt::MoveAction, -1, 0, model.indexFor(organizationKey(child))));
      QVERIFY(!model.canDropMimeData(drag.get(), Qt::MoveAction, -1, 0, model.indexFor(organizationKey(snapshot.organizations[1]))));
      const auto destination = model.indexFor(organizationKey(other));
      QVERIFY(model.canDropMimeData(drag.get(), Qt::MoveAction, -1, 0, destination));
      QVERIFY(!model.canDropMimeData(drag.get(), Qt::CopyAction, -1, 0, destination));
      QVERIFY(!model.canDropMimeData(drag.get(), Qt::MoveAction, 0, 0, destination));
      QSignalSpy intent(&model, &OrganizationTreeModel::reparentRequested);
      QVERIFY(model.dropMimeData(drag.get(), Qt::MoveAction, -1, 0, destination));
      QCOMPARE(intent.count(), 1);
      QCOMPARE(model.parent(rootIndex), QModelIndex()); // Drop never mutates the projection.
      model.replace(snapshot, true, false);
      QVERIFY(!model.canDropMimeData(drag.get(), Qt::MoveAction, -1, 0, model.indexFor(organizationKey(other))));
   }
   void droppedMoveUsesPreviewCommandAndUndo() {
      QSettings settings(QSettings::IniFormat, QSettings::UserScope, "TaskCompass", "Desktop"); settings.clear();
      auto store = std::make_shared<MemoryWorkspaceRepository>(); store->snapshot = sample();
      PersistentTaskWindow window(factory(store)); window.show();
      auto *controller = window.findChild<PersistentTaskController *>();
      QTRY_VERIFY(controller->isReady() && !controller->isBusy());
      auto *tree = window.findChild<QTreeView *>("organizationTree");
      auto *model = qobject_cast<OrganizationTreeModel *>(tree->model());
      const auto objective = organizationKey(store->snapshot.organizations[2]);
      const auto pillar = organizationKey(store->snapshot.organizations[0]);
      const auto original = store->snapshot;
      // First cancel: neither projection nor repository changes.
      QTimer cancel;
      connect(&cancel, &QTimer::timeout, this, []() {
         if (auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget())) { dialog->reject(); }
      });
      cancel.start(10);
      std::unique_ptr<QMimeData> drag(model->mimeData({model->indexFor(objective)}));
      QVERIFY(model->dropMimeData(drag.get(), Qt::MoveAction, -1, 0, model->indexFor(pillar)));
      QTest::qWait(50); cancel.stop(); QCOMPARE(store->snapshot, original);
      // Then accept the existing parent picker and subtree preview.
      int previews = 0;
      QTimer accept;
      connect(&accept, &QTimer::timeout, this, [&]() {
         if (auto *message = qobject_cast<QMessageBox *>(QApplication::activeModalWidget())) {
            QVERIFY(message->text().contains("Subtree:")); ++previews; message->button(QMessageBox::Yes)->click();
         } else if (auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget())) { dialog->accept(); }
      });
      accept.start(10);
      QVERIFY(model->dropMimeData(drag.get(), Qt::MoveAction, -1, 0, model->indexFor(pillar)));
      QTRY_VERIFY(organizationParent(store->snapshot.organizations[2]) == pillar);
      QTRY_VERIFY(!controller->isBusy()); accept.stop(); QCOMPARE(previews, 1);
      QCOMPARE(store->snapshot.tasks, original.tasks);
      QCOMPARE(model->indexFor(organizationKey(original.organizations[1])).data(OrganizationTreeModel::OPEN_COUNT_ROLE).toULongLong(), 0ULL);
      controller->undo(); QTRY_VERIFY(!controller->isBusy());
      QCOMPARE(organizationParent(store->snapshot.organizations[2]), organizationParent(original.organizations[2]));
      controller->redo(); QTRY_VERIFY(!controller->isBusy());
      QVERIFY(organizationParent(store->snapshot.organizations[2]) == pillar);
      window.close(); settings.clear();
   }
   void creationMenusAndArchivePreferences() {
      QSettings settings(QSettings::IniFormat, QSettings::UserScope, "TaskCompass", "Desktop");
      settings.clear(); settings.setValue("showArchived", true);
      auto store = std::make_shared<MemoryWorkspaceRepository>(); store->snapshot = sample();
      auto archived = std::get<Pillar>(store->snapshot.organizations[0]); archived.id = uuid(); archived.name = "Archived"; archived.archivedAt = 1000;
      store->snapshot.organizations.push_back(archived);
      PersistentTaskWindow window(factory(store)); window.show();
      auto *controller = window.findChild<PersistentTaskController *>();
      QTRY_VERIFY(controller->isReady() && !controller->isBusy());
      auto *tree = window.findChild<QTreeView *>("organizationTree");
      auto *model = qobject_cast<OrganizationTreeModel *>(tree->model());
      QCOMPARE(model->index(0, 0).data().toString(), QString("All tasks"));
      QCOMPARE(model->index(1, 0).data().toString(), QString("Independent tasks"));
      QCOMPARE(window.findChild<QLabel *>("selectionDetails")->text(),
               QString("All tasks / Independent tasks"));
      QVERIFY(!window.findChild<QCheckBox *>("showArchived")->isChecked());
      QVERIFY(!model->indexFor(organizationKey(archived)).isValid());
      auto *toolbar = window.findChild<QToolBar *>("persistentToolbar");
      QCOMPARE(toolbar->widgetForAction(toolbar->actions().front()), window.findChild<QToolButton *>("createButton"));
      QVERIFY(!toolbar->actions().contains(window.findChild<QAction *>("newTaskAction")));
      QVERIFY(!toolbar->actions().contains(window.findChild<QAction *>("newPillarAction")));
      auto *menu = window.findChild<QMenu *>("creationMenu");
      auto labels = [&]() {
         QMetaObject::invokeMethod(menu, "aboutToShow");
         QStringList result;
         for (auto *action : menu->actions()) { result << (action->isSeparator() ? "|" : action->text().remove('&')); }
         return result;
      };
      tree->setCurrentIndex(model->index(0, 0));
      QCOMPARE(labels(), QStringList({"New Task...", "|", "New Pillar..."}));
      tree->setCurrentIndex(model->indexFor(organizationKey(store->snapshot.organizations[0])));
      QCOMPARE(labels(), QStringList({"New Task...", "|", "New Subpillar...", "New Project...", "New Objective...", "|", "New Pillar..."}));
      tree->expandAll();
      const auto point = tree->visualRect(tree->currentIndex()).center();
      QTimer::singleShot(0, []() {
         auto *context = qobject_cast<QMenu *>(QApplication::activePopupWidget()); QVERIFY(context);
         QStringList actual;
         for (auto *action : context->actions().mid(0, 7)) { actual << (action->isSeparator() ? "|" : action->text().remove('&')); }
         QCOMPARE(actual, QStringList({"New Task...", "|", "New Subpillar...", "New Project...", "New Objective...", "|", "New Pillar..."}));
         context->close();
      });
      QMetaObject::invokeMethod(tree, "customContextMenuRequested", Q_ARG(QPoint, point));
      tree->setCurrentIndex(model->indexFor(organizationKey(store->snapshot.organizations[1])));
      QCOMPARE(labels(), QStringList({"New Task...", "|", "New Subproject...", "New Objective...", "|", "New Pillar..."}));
      tree->setCurrentIndex(model->indexFor(organizationKey(store->snapshot.organizations[2])));
      QCOMPARE(labels(), QStringList({"New Task...", "|", "New Pillar..."}));
      for (const int selected : {0, 1, 2}) {
         tree->setCurrentIndex(model->indexFor(organizationKey(store->snapshot.organizations[selected])));
         QTimer::singleShot(0, [&]() {
            auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget()); QVERIFY(dialog);
            const auto owner = dialog->findChild<QLineEdit *>("taskOwner")->text();
            if (selected == 0) { QCOMPARE(owner, QString("Independent")); }
            else { QVERIFY(owner.contains(selected == 1 ? "Project" : "Outcome")); }
            dialog->reject();
         });
         window.findChild<QAction *>("newTaskAction")->trigger();
      }
      const auto selected = organizationKey(store->snapshot.organizations[1]);
      tree->setCurrentIndex(model->indexFor(selected));
      tree->setExpanded(model->indexFor(organizationKey(store->snapshot.organizations[0])), true);
      window.findChild<QCheckBox *>("showArchived")->setChecked(true);
      window.findChild<QCheckBox *>("showArchived")->setChecked(false);
      controller->reload(); QTRY_VERIFY(!controller->isBusy());
      QCOMPARE(model->keyAt(tree->currentIndex()), std::optional(selected));
      QVERIFY(tree->isExpanded(model->indexFor(organizationKey(store->snapshot.organizations[0]))));
      window.findChild<QCheckBox *>("showArchived")->setChecked(true); window.close();
      PersistentTaskWindow reopened(factory(store));
      QVERIFY(!reopened.findChild<QCheckBox *>("showArchived")->isChecked());
      QTRY_VERIFY(reopened.findChild<PersistentTaskController *>()->isReady() && !reopened.findChild<PersistentTaskController *>()->isBusy());
      auto *reopenedTree = reopened.findChild<QTreeView *>("organizationTree");
      QVERIFY(!static_cast<OrganizationTreeModel *>(reopenedTree->model())->indexFor(organizationKey(archived)).isValid());
      reopened.close(); settings.clear();
   }
   void modelPathsFiltersAndDeepHierarchy() {
      auto snapshot = sample();
      OrganizationTreeModel model;
      {
         QAbstractItemModelTester tester(&model, QAbstractItemModelTester::FailureReportingMode::QtTest);
         model.replace(snapshot, false, false);
         const auto objective = organizationKey(snapshot.organizations[2]);
         QVERIFY(model.indexFor(objective).isValid());
         QCOMPARE(model.pathFor(objective), QString("Home / Project / Outcome"));
         model.replace(snapshot, false, true);
         QCOMPARE(model.parent(model.indexFor(objective)), QModelIndex());
         QCOMPARE(model.rowCount(), 4);
      }
      PersistentTaskModel tasks;
      PersistentTaskFilter filter; filter.setSourceModel(&tasks);
      tasks.replaceWorkspace(snapshot); QCOMPARE(filter.rowCount(), 1);
      const auto oldTask = snapshot.tasks[0];
      std::get<Pillar>(snapshot.organizations[0]).archivedAt = 1000;
      tasks.replaceWorkspace(snapshot); QCOMPARE(filter.rowCount(), 0);
      filter.setIncludeArchived(true); QCOMPARE(filter.rowCount(), 1);
      QVERIFY(tasks.data(tasks.index(0, PersistentTaskModel::ORGANIZATION_COLUMN)).toString().contains("archived"));
      QCOMPARE(snapshot.tasks[0], oldTask);
      std::get<Pillar>(snapshot.organizations[0]).name = "Renamed";
      tasks.replaceWorkspace(snapshot);
      QVERIFY(tasks.data(tasks.index(0, PersistentTaskModel::ORGANIZATION_COLUMN)).toString().startsWith("Renamed"));
      // Flat storage and iterative index/parent walks, including destruction.
      snapshot = sample();
      auto parent = organizationFields(snapshot.organizations[0]).id;
      for (int depth = 0; depth < 2000; ++depth) {
         Pillar pillar; pillar.id = uuid(); pillar.datasetId = DATASET; pillar.name = "Depth";
         pillar.createdAt = pillar.updatedAt = 1000; pillar.localRevision = 1; pillar.parentPillarId = parent;
         parent = pillar.id; snapshot.organizations.emplace_back(pillar);
      }
      model.replace(snapshot, false, false);
      auto index = model.indexFor({OrganizationKind::PILLAR, parent});
      int depth = 0;
      while (index.isValid()) { ++depth; index = model.parent(index); }
      QCOMPARE(depth, 2001);
   }
   void duplicateNamesRemainDistinct() {
      auto snapshot = sample();
      auto duplicate = std::get<Objective>(snapshot.organizations[2]); duplicate.id = uuid();
      snapshot.organizations.emplace_back(duplicate);
      OrganizationTreeModel model; model.replace(snapshot, false, true);
      const auto first = organizationKey(snapshot.organizations[2]), second = organizationKey(snapshot.organizations[3]);
      QVERIFY(model.pathFor(first) != model.pathFor(second));
      QVERIFY(model.pathFor(second).contains(QString::fromStdString(second.id)));
      OrganizationMoveDialog picker(snapshot, {}, second, {}, false);
      QVERIFY(picker.parentChoice() == second);
   }
   void duplicateNamesAreDisambiguated() {
      auto snapshot = sample();
      auto duplicate = std::get<Objective>(snapshot.organizations.back()); duplicate.id = uuid();
      snapshot.organizations.emplace_back(duplicate);
      OrganizationTreeModel model; model.replace(snapshot, true, true);
      const auto first = organizationKey(snapshot.organizations[2]), second = organizationKey(snapshot.organizations[3]);
      QVERIFY(model.pathFor(first) != model.pathFor(second));
      QVERIFY(model.pathFor(first).contains(QString::fromStdString(first.id)));
      QVERIFY(model.indexFor(second).data().toString().contains("objective"));
   }
   void descriptionEditPreservesNullAndEmpty() {
      auto snapshot = sample();
      const auto original = snapshot.organizations[0];
      OrganizationEditDialog nullNotes(snapshot, OrganizationKind::PILLAR, original, {});
      QVERIFY(!nullNotes.command().description);
      organizationFields(snapshot.organizations[0]).description = "";
      OrganizationEditDialog emptyNotes(snapshot, OrganizationKind::PILLAR, snapshot.organizations[0], {});
      QVERIFY(emptyNotes.command().description.has_value());
      QCOMPARE(*emptyNotes.command().description, std::string());
      emptyNotes.findChild<QTextEdit *>()->setPlainText("Notes");
      QCOMPARE(*emptyNotes.command().description, std::string("Notes"));
   }
   void legalParentPicker() {
      const auto snapshot = sample();
      const auto root = organizationKey(snapshot.organizations[0]);
      const auto project = organizationKey(snapshot.organizations[1]);
      OrganizationMoveDialog move(snapshot, OrganizationKind::PILLAR, {}, root, true);
      auto *tree = move.findChild<QTreeView *>();
      auto *proxy = qobject_cast<QSortFilterProxyModel *>(tree->model());
      auto *model = qobject_cast<OrganizationTreeModel *>(proxy->sourceModel());
      QVERIFY(!proxy->mapFromSource(model->indexFor(root)).isValid());
      QVERIFY(!proxy->mapFromSource(model->indexFor(project)).isValid());
      OrganizationMoveDialog task(snapshot, {}, {}, {}, false);
      tree = task.findChild<QTreeView *>(); proxy = qobject_cast<QSortFilterProxyModel *>(tree->model());
      model = qobject_cast<OrganizationTreeModel *>(proxy->sourceModel());
      QVERIFY(!(proxy->flags(proxy->mapFromSource(model->indexFor(root))) & Qt::ItemIsSelectable));
      QVERIFY(proxy->flags(proxy->mapFromSource(model->indexFor(project))) & Qt::ItemIsSelectable);
   }
   void actionsArchiveRestoreAndRestart() {
      auto store = std::make_shared<MemoryWorkspaceRepository>(); store->snapshot = sample();
      const auto root = organizationKey(store->snapshot.organizations[0]);
      const auto objective = organizationKey(store->snapshot.organizations[2]);
      {
         PersistentTaskWindow window(factory(store)); window.show();
         auto *controller = window.findChild<PersistentTaskController *>();
         auto *tree = window.findChild<QTreeView *>("organizationTree");
         auto *model = qobject_cast<OrganizationTreeModel *>(tree->model());
         QTRY_VERIFY(controller->isReady() && !controller->isBusy());
         tree->setCurrentIndex(model->indexFor(root));
         auto *archive = window.findChild<QAction *>("archiveOrganizationAction");
         QVERIFY(archive->isEnabled()); confirmMessage(); archive->trigger();
         QTRY_VERIFY(!controller->isBusy());
         QVERIFY(!model->indexFor(root).isValid());
         auto *showArchived = window.findChild<QCheckBox *>("showArchived"); showArchived->setChecked(true);
         QVERIFY(model->indexFor(objective).isValid());
         QCOMPARE(model->indexFor(root).data(OrganizationTreeModel::OPEN_COUNT_ROLE).toULongLong(), 0ULL);
         tree->setCurrentIndex(model->indexFor(objective));
         QVERIFY(!window.findChild<QAction *>("restoreOrganizationAction")->isEnabled());
         window.findChild<QAction *>("locateArchivedAncestorAction")->trigger();
         QCOMPARE(tree->currentIndex().data(OrganizationTreeModel::ID_ROLE).toString(), QString::fromStdString(root.id));
         confirmMessage(); window.findChild<QAction *>("restoreOrganizationAction")->trigger();
         QTRY_VERIFY(!controller->isBusy());
         QVERIFY(!organizationFields(store->snapshot.organizations[0]).archivedAt);
         QCOMPARE(model->indexFor(root).data(OrganizationTreeModel::OPEN_COUNT_ROLE).toULongLong(), 1ULL);
         // All new-task entry points default to a valid selected owner.
         tree->setCurrentIndex(model->indexFor(objective));
         QTimer::singleShot(0, []() {
            auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
            QVERIFY(dialog); dialog->findChild<QLineEdit *>("titleEdit")->setText("Independent capture"); dialog->accept();
         });
         window.findChild<QAction *>("newTaskAction")->trigger(); QTRY_VERIFY(!controller->isBusy());
         QCOMPARE(store->snapshot.tasks.back().owner.kind, TaskOwnerKind::OBJECTIVE);
         QVERIFY(controller->canUndo());
         tree->setCurrentIndex(model->indexFor(objective)); window.close();
      }
      PersistentTaskWindow restarted(factory(store)); restarted.show();
      auto *controller = restarted.findChild<PersistentTaskController *>();
      QTRY_VERIFY(controller->isReady() && !controller->isBusy());
      QCOMPARE(controller->tasks().size(), std::size_t(2)); QVERIFY(!controller->canUndo());
      auto *tree = restarted.findChild<QTreeView *>("organizationTree");
      QCOMPARE(tree->currentIndex().data(OrganizationTreeModel::ID_ROLE).toString(), QString::fromStdString(objective.id));
      restarted.close();
   }
};

int main(int argc, char **argv) {
   QApplication application(argc, argv);
   QTemporaryDir settings; if (!settings.isValid()) { return 1; }
   QSettings::setPath(QSettings::IniFormat, QSettings::UserScope, settings.path());
   const auto arguments = application.arguments();
   const bool daily = arguments == QStringList{arguments.front(), "--manual-daily-work"}
                   || arguments == QStringList{arguments.front(), "--manual-daily-tasks"};
   if (daily || arguments == QStringList{arguments.front(), "--manual-task-order"}) {
      auto store = std::make_shared<MemoryWorkspaceRepository>();
      store->snapshot = taskOrderSample(!daily);
      if (daily) {
         QSettings fixtureSettings(QSettings::IniFormat, QSettings::UserScope, "TaskCompass", "Desktop");
         fixtureSettings.setValue("calendarZone", QByteArray("UTC"));
         store->snapshot.tasks[0].dueDate = "2026-01-15";
         store->snapshot.tasks[1].type = TaskType::REPEATABLE;
         store->snapshot.tasks[1].dueDate = "2026-01-14";
         store->snapshot.tasks[2].dueDate = "2026-01-20";
         store->snapshot.legacyCompletions.push_back({store->snapshot.tasks.front().id, 1735689600000LL, true});
      }
      auto fixtureTime = QDateTime::fromString("2026-01-15T23:59:00Z", Qt::ISODate).toMSecsSinceEpoch();
      PersistentTaskWindow window(factory(store), nullptr, daily ? CommandService::Clock([&] { return fixtureTime; }) : CommandService::Clock{});
      if (daily) {
         auto *advance = new QShortcut(QKeySequence("F12"), &window);
         QObject::connect(advance, &QShortcut::activated, &window, [&] {
            fixtureTime += 86400000;
            window.statusBar()->showMessage("Fixture clock advanced one day");
         });
      }
      window.setWindowTitle(daily ? "TaskCompass — Stage E offline fixture" : "TaskCompass — Stage D offline fixture");
      window.resize(1180, 620);
      window.show();
      return application.exec();
   }
   OrganizationDesktopTests tests; return QTest::qExec(&tests, argc, argv);
}
#include "OrganizationDesktopTests.moc"

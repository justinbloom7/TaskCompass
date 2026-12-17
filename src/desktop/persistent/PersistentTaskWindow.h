#pragma once

#include "PersistentTaskController.h"
#include <QMainWindow>
#include <QSettings>
#include <memory>

class PersistentTaskModel;
class QSortFilterProxyModel;
class QTableView;
class QLineEdit;
class QCheckBox;
class QSplitter;
class QTreeView;
class QAction;
class QComboBox;
class QMenu;
class QLabel;
class QTimer;
class QListWidget;
class PersistentTaskOrderView;
class OrganizationTreeModel;

class PersistentTaskWindow : public QMainWindow {
   Q_OBJECT
public:
   explicit PersistentTaskWindow(PersistentTaskController::SessionFactory factory, QWidget *parent = nullptr,
                                 taskcompass::CommandService::Clock clock = {}, bool pollControlledClock = false);

protected:
   void closeEvent(QCloseEvent *event) override;

private:
   void refresh();
   void editTask(bool create, std::optional<taskcompass::TaskOwner> initialOwner = {});
   void editOrganization(std::optional<taskcompass::OrganizationKind> createKind, bool rootPillar = false);
   void moveOrganization(std::optional<taskcompass::OrganizationKey> destination = {});
   void populateCreationMenu(QMenu *menu);
   QLabel *selectionDetails;
   void changeContext(taskcompass::ContextOperation operation);
   void assignContext();
   void editPriority();
   void moveTaskWithKeyboard();
   bool taskOrderingAvailable() const;
   void updateTaskOrdering();
   void rebuildTaskGroups();
   QString taskGroupName(const std::string &id) const;
   QString describeTaskMove(const taskcompass::TaskMovePreview &preview) const;
   void archiveOrganization(bool restore);
   void rebuildNavigation();
   void updateScope();
   QString navigationSelection() const;
   std::optional<taskcompass::OrganizationEntity> selectedOrganization() const;
   std::optional<taskcompass::WorkDay> currentWorkDay() const;
   bool confirmCapturedDay(const taskcompass::WorkDay &day);
   void setDoneForNow(const QString &taskId, const QString &allocationId);
   void addWorkSession();
   void showWorkHistory(const taskcompass::Task &task);
   void setCompleted(const QString &id, bool completed);
   std::optional<taskcompass::Task> selectedTask() const;
   const taskcompass::Allocation *selectedAllocation() const;
   void editSelectedAllocation();
   void createAllocation();
   void scheduleSelectedAllocation();
   void unallocateSelectedAllocation();
   void cancelSelectedAllocation();
   void editCalendarPreferences();
   void scheduleCalendarBoundaryCheck();
   QSettings settings;
   taskcompass::CommandService::Clock workClock;
   bool pollControlledClock = false;
   QByteArray calendarZone;
   QAction *dispositionAction;
   QAction *workHistoryAction;
   QAction *calendarZoneAction;
   QAction *allocationEditAction;
   QAction *allocationCreateAction;
   QAction *allocationScheduleAction;
   QAction *allocationUnallocateAction;
   QAction *allocationCancelAction;
   QAction *doneForNowAction;
   QAction *calendarPreferencesAction;
   QAction *timeDisplayFormatAction = nullptr;
   PersistentTaskController *controller;
   PersistentTaskModel *model;
   QSortFilterProxyModel *proxy;
   QTableView *table;
   PersistentTaskOrderView *taskOrderView;
   QListWidget *taskGroups;
   QLabel *taskMovePreview;
   QAction *taskMoveAction;
   QAction *enableTaskOrderingAction;
   QLineEdit *search;
   QCheckBox *showCompleted;
   QCheckBox *showArchived;
   QComboBox *navigationMode;
   OrganizationTreeModel *organizationModel;
   taskcompass::WorkspaceSnapshot renderedWorkspace;
   bool navigationRestored = false;
   std::vector<QAction *> organizationActions;
   QSplitter *splitter;
   QTreeView *navigation;
   QAction *newAction;
   QAction *editAction;
   QAction *completeAction;
   QAction *undoAction;
   QAction *redoAction;
   QAction *reloadAction;
   QAction *navigationAction;
   QAction *contextPaneAction;
   QAction *contextMenuAction;
   QAction *contextCapacityAction;
   QAction *assignContextAction;
   QAction *priorityAction;
   QAction *groupByContextAction;
   std::shared_ptr<const taskcompass::TimeZoneRules> timeZoneRules;
   QTimer *calendarBoundaryTimer;
};

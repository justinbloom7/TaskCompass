#include "PersistentTaskModel.h"
#include "infrastructure/calendar/QtTimeZoneRules.h"

#include <QDateTime>
#include <QTimeZone>
#include <QStringList>
#include <algorithm>

PersistentTaskModel::PersistentTaskModel(QObject *parent) : QAbstractTableModel(parent) {}
int PersistentTaskModel::rowCount(const QModelIndex &parent) const { return parent.isValid() ? 0 : static_cast<int>(rows.size()); }
int PersistentTaskModel::columnCount(const QModelIndex &parent) const { return parent.isValid() ? 0 : COLUMN_COUNT; }

QVariant PersistentTaskModel::data(const QModelIndex &index, int role) const {
   if (!index.isValid() || index.row() < 0 || index.row() >= rowCount()
       || index.column() < 0 || index.column() >= COLUMN_COUNT) { return {}; }
   const auto &row = rows.at(static_cast<std::size_t>(index.row()));
   const auto &task = row.task;
   if (role == TASK_ID_ROLE) { return QString::fromStdString(task.id); }
   if (role == ALLOCATION_ID_ROLE) {
      return row.allocation ? QVariant(QString::fromStdString(row.allocation->id)) : QVariant();
   }
   if (role == Qt::ToolTipRole) {
      if (index.column() == CONTEXT_COLUMN && row.allocation) {
         const auto found = std::ranges::find(contextSnapshot.contexts, row.allocation->contextId.value_or(""), &taskcompass::Context::id);
         if (row.allocation->contextId && found != contextSnapshot.contexts.end() && found->archivedAt) {
            return "Archived assignment: " + QString::fromStdString(found->name);
         }
      }
      return QString::fromStdString(task.notes.value_or(""));
   }
   if (role == Qt::CheckStateRole && index.column() == STATUS_COLUMN) {
      return task.status == taskcompass::TaskStatus::COMPLETED ? Qt::Checked : Qt::Unchecked;
   }
   if (role != Qt::DisplayRole) { return {}; }
   auto date = [](taskcompass::Timestamp value) {
      return QDateTime::fromMSecsSinceEpoch(value, QTimeZone("UTC")).toLocalTime().toString("yyyy-MM-dd HH:mm:ss.zzz");
   };
   switch (index.column()) {
      case TITLE_COLUMN: return QString::fromStdString(task.title);
      case DUE_DATE_COLUMN: {
         auto dateText = task.dueDate.value_or("");
         auto timeText = task.dueTime.value_or("");
         if (task.dueTime) {
            try {
               const auto milliseconds = std::chrono::duration_cast<std::chrono::milliseconds>(taskcompass::parseTimeOfDay(*task.dueTime)).count();
               timeText = QTime(0, 0).addMSecs(static_cast<int>(milliseconds))
                  .toString(use24HourTime ? QStringLiteral("HH:mm") : QStringLiteral("h:mm AP")).toStdString();
            } catch (const std::exception &) { }
         }
         if (task.dueDate && task.dueTime && task.dueTimeMode == taskcompass::DueTimeMode::FIXED
             && task.dueTimeZone && !contextSnapshot.calendarZone.empty()) {
            try {
               taskcompass::QtTimeZoneRules rules;
               taskcompass::Deadline deadline{taskcompass::parseWorkDate(*task.dueDate),
                  taskcompass::parseTimeOfDay(*task.dueTime), task.dueTimeMode, task.dueTimeZone};
               if (const auto resolved = taskcompass::resolveDeadline(rules, contextSnapshot.calendarZone, deadline)) {
                  dateText = taskcompass::formatWorkDate(resolved->displayedDate);
                  if (resolved->displayedTime) {
                     const auto milliseconds = std::chrono::duration_cast<std::chrono::milliseconds>(*resolved->displayedTime).count();
                     const auto display = QTime(0, 0).addMSecs(static_cast<int>(milliseconds));
                     timeText = display.toString(use24HourTime ? QStringLiteral("HH:mm") : QStringLiteral("h:mm AP")).toStdString();
                  }
               }
            } catch (const std::exception &) { }
         }
         QString value = QString::fromStdString(dateText);
         if (!timeText.empty()) { value += " " + QString::fromStdString(timeText); }
         if (task.dueTimeMode == taskcompass::DueTimeMode::FLOATING) { value += " (floating)"; }
         if (task.dueTimeMode == taskcompass::DueTimeMode::FIXED && task.dueTimeZone) {
            value += " (fixed) · " + QString::fromStdString(*task.dueTimeZone);
         }
         return value;
      }
      case ALLOCATION_COLUMN:
         if (row.allocation) {
            switch (row.allocation->status) {
               case taskcompass::AllocationStatus::UNALLOCATED: return "Unallocated";
               case taskcompass::AllocationStatus::ALLOCATED:
                  return row.allocation->scheduledDate
                     ? QVariant(QString::fromStdString(*row.allocation->scheduledDate)) : QVariant(QString("Allocated"));
               case taskcompass::AllocationStatus::SATISFIED: return "Satisfied";
               case taskcompass::AllocationStatus::MISSED: return "Missed";
               case taskcompass::AllocationStatus::CANCELLED: return "Cancelled";
               case taskcompass::AllocationStatus::RESCHEDULED: return "Rescheduled";
            }
         }
         return task.status == taskcompass::TaskStatus::ACTIVE ? (task.dueDate ? "Allocated" : "Unallocated") : QString();
      case TYPE_COLUMN: return task.type == taskcompass::TaskType::REPEATABLE ? "Repeatable" : "Consumable";
      case STATUS_COLUMN: return task.status == taskcompass::TaskStatus::ACTIVE ? "Active" : "Completed";
      case CREATED_COLUMN: return date(task.createdAt);
      case UPDATED_COLUMN: return date(row.allocation ? row.allocation->updatedAt : task.updatedAt);
      case COMPLETED_COLUMN: return task.completedAt ? date(*task.completedAt) : QString();
      case PRIORITY_COLUMN: return QVariant::fromValue<qlonglong>(priorityAt(index.row()));
      case CONTEXT_COLUMN: {
         if (!row.allocation || !row.allocation->contextId) { return "No context"; }
         const auto found = std::ranges::find(contextSnapshot.contexts, *row.allocation->contextId, &taskcompass::Context::id);
         if (found == contextSnapshot.contexts.end()) { return "No context"; }
         auto label = QString::fromStdString(found->name);
         if (found->archivedAt) { label += " [archived]"; }
         if (found->name == "No context" || std::ranges::count_if(contextSnapshot.contexts, [&](const auto &item) {
            return !item.deletedAt && item.name == found->name;
         }) > 1) { label += " (" + QString::fromStdString(found->id) + ")"; }
         return label;
      }
      case ORGANIZATION_COLUMN: {
         if (!graph || task.owner.kind == taskcompass::TaskOwnerKind::INDEPENDENT) { return "Independent"; }
         const taskcompass::OrganizationKey owner{task.owner.kind == taskcompass::TaskOwnerKind::OBJECTIVE
            ? taskcompass::OrganizationKind::OBJECTIVE : taskcompass::OrganizationKind::PROJECT, task.owner.id};
         QStringList parts;
         for (const auto &key : graph->path(owner)) { parts.append(QString::fromStdString(taskcompass::organizationTitle(graph->find(key)))); }
         return parts.join(" / ") + (graph->taskArchived(task) ? " [archived context]" : "");
      }
      default: return {};
   }
}

QVariant PersistentTaskModel::headerData(int section, Qt::Orientation orientation, int role) const {
   if (role != Qt::DisplayRole) { return {}; }
   if (orientation == Qt::Vertical) { return section + 1; }
   const QStringList headers = {"Task name", "Status", "Created", "Last modified", "Completed at", "Organization", "Context", "Priority", "Done for Now", "Deadline", "Allocation", "Task type"};
   return section >= 0 && section < headers.size() ? QVariant(headers.at(section)) : QVariant();
}

Qt::ItemFlags PersistentTaskModel::flags(const QModelIndex &index) const {
   auto result = QAbstractTableModel::flags(index);
   if (index.isValid() && index.column() == STATUS_COLUMN && taskAt(index.row()).type == taskcompass::TaskType::REPEATABLE) {
      return result & ~Qt::ItemIsEnabled;
   }
   if (index.isValid() && writable && (index.column() == STATUS_COLUMN
       || (index.column() == DONE_FOR_NOW_COLUMN && rows.at(static_cast<std::size_t>(index.row())).allocation
           && taskcompass::isOngoing(*rows.at(static_cast<std::size_t>(index.row())).allocation)
           && !effectivelyArchived(index.row())))) { result |= Qt::ItemIsUserCheckable; }
   return result;
}

bool PersistentTaskModel::setData(const QModelIndex &index, const QVariant &value, int role) {
   if (!writable || !index.isValid() || index.row() < 0 || index.row() >= rowCount()
       || role != Qt::CheckStateRole || !flags(index).testFlag(Qt::ItemIsUserCheckable)
       || (value.toInt() != Qt::Checked && value.toInt() != Qt::Unchecked)) { return false; }
   const auto &row = rows.at(static_cast<std::size_t>(index.row()));
   const bool enabled = value.toInt() == Qt::Checked;
   if (index.column() == DONE_FOR_NOW_COLUMN) {
      if (!enabled || !row.allocation) { return false; }
      emit doneForNowRequested(QString::fromStdString(row.task.id), QString::fromStdString(row.allocation->id));
      return true;
   }
   const bool completed = row.task.status == taskcompass::TaskStatus::COMPLETED;
   if (enabled == completed || (enabled && row.task.type == taskcompass::TaskType::REPEATABLE)) { return false; }
   emit completionRequested(QString::fromStdString(row.task.id), enabled);
   return true;
}

void PersistentTaskModel::replaceTasks(const std::vector<taskcompass::Task> &replacement) {
   taskcompass::WorkspaceSnapshot snapshot;
   snapshot.tasks = replacement;
   replaceWorkspace(snapshot);
}

void PersistentTaskModel::replaceWorkspace(const taskcompass::WorkspaceSnapshot &replacement) {
   std::unique_ptr<taskcompass::OrganizationRules> replacementGraph;
   if (!replacement.organizations.empty()) {
      replacementGraph = std::make_unique<taskcompass::OrganizationRules>(taskcompass::organizationFields(replacement.organizations.front()).datasetId,
                                                                           replacement.organizations);
   }
   std::unordered_map<std::string, const taskcompass::Task *> tasksById;
   for (const auto &task : replacement.tasks) {
      if (!task.deletedAt) { tasksById.emplace(task.id, &task); }
   }
   std::vector<Row> incoming;
   if (replacement.schemaVersion >= 4) {
      for (const auto &allocation : replacement.allocations) {
         if (allocation.deletedAt) { continue; }
         const auto task = tasksById.find(allocation.taskId);
         if (task != tasksById.end() && task->second->status == taskcompass::TaskStatus::ACTIVE) {
            incoming.push_back({*task->second, allocation});
         }
      }
      for (const auto &task : replacement.tasks) {
         if (task.deletedAt || task.status != taskcompass::TaskStatus::COMPLETED) { continue; }
         incoming.push_back({task, {}}); // One deterministic task representative; allocation history remains selectable elsewhere.
      }
   } else {
      for (const auto &task : replacement.tasks) {
         if (!task.deletedAt) { incoming.push_back({task, {}}); }
      }
   }
   auto rowId = [](const Row &row) { return row.allocation ? row.allocation->id : row.task.id; };
   const bool sameRows = replacement.schemaVersion == contextSnapshot.schemaVersion
      && std::ranges::equal(rows, incoming, {}, rowId, rowId);
   if (!sameRows) { beginResetModel(); }
   graph = std::move(replacementGraph);
   contextSnapshot = replacement;
   rows = std::move(incoming);
   if (!sameRows) { endResetModel(); }
   else if (rowCount()) { emit dataChanged(index(0, 0), index(rowCount() - 1, COLUMN_COUNT - 1)); }
}

bool PersistentTaskModel::effectivelyArchived(int row) const { return graph && graph->taskArchived(taskAt(row)); }
bool PersistentTaskModel::matchesScope(int row, const std::optional<taskcompass::OrganizationKey> &scope, bool independentOnly) const {
   const auto &task = taskAt(row);
   if (independentOnly) { return task.owner.kind == taskcompass::TaskOwnerKind::INDEPENDENT; }
   if (!scope) { return true; }
   if (!graph || task.owner.kind == taskcompass::TaskOwnerKind::INDEPENDENT) { return false; }
   const taskcompass::OrganizationKey owner{task.owner.kind == taskcompass::TaskOwnerKind::OBJECTIVE
      ? taskcompass::OrganizationKind::OBJECTIVE : taskcompass::OrganizationKind::PROJECT, task.owner.id};
   const auto ancestors = graph->path(owner);
   return std::find(ancestors.begin(), ancestors.end(), *scope) != ancestors.end();
}
const taskcompass::Task &PersistentTaskModel::taskAt(int row) const { return rows.at(static_cast<std::size_t>(row)).task; }
const taskcompass::Allocation *PersistentTaskModel::allocationAt(int row) const {
   const auto &value = rows.at(static_cast<std::size_t>(row)).allocation;
   return value ? &*value : nullptr;
}
std::int64_t PersistentTaskModel::priorityAt(int row) const {
   const auto *allocation = allocationAt(row);
   return allocation ? allocation->priority : taskAt(row).priority;
}
std::string PersistentTaskModel::contextIdAt(int row) const {
   const auto *allocation = allocationAt(row);
   return allocation && allocation->contextId ? *allocation->contextId : std::string{};
}
const taskcompass::Context *PersistentTaskModel::contextAt(int row, bool includeArchived) const {
   const auto id = contextIdAt(row);
   if (id.empty()) { return nullptr; }
   const auto found = std::ranges::find(contextSnapshot.contexts, id, &taskcompass::Context::id);
   if (found == contextSnapshot.contexts.end() || (!includeArchived && found->archivedAt)) { return nullptr; }
   return &*found;
}
bool PersistentTaskModel::hasContexts() const { return contextSnapshot.schemaVersion >= 3; }
void PersistentTaskModel::setArchivedContextsVisible(bool enabled) {
   if (archivedContextsVisible == enabled) { return; }
   archivedContextsVisible = enabled;
   if (rowCount()) { emit dataChanged(index(0, CONTEXT_COLUMN), index(rowCount() - 1, CONTEXT_COLUMN)); }
}
void PersistentTaskModel::setWritable(bool enabled) { writable = enabled; }
void PersistentTaskModel::setUse24HourTime(bool enabled) {
   if (use24HourTime == enabled) { return; }
   use24HourTime = enabled;
   if (!rows.empty()) { emit dataChanged(index(0, DUE_DATE_COLUMN), index(rowCount() - 1, DUE_DATE_COLUMN), {Qt::DisplayRole}); }
}

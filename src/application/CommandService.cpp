#include "CommandService.h"

#include <algorithm>
#include <limits>
#include <set>
#include <stdexcept>
#include <type_traits>
#include <tuple>

namespace taskcompass {

EntityKey entityKey(const EntitySnapshot &entity) {
   return {static_cast<EntityKind>(entity.index()), std::visit([](const auto &value) { return value.id; }, entity)};
}
OrganizationEntity asOrganization(const EntitySnapshot &entity) {
   return std::visit([](const auto &value) -> OrganizationEntity {
      if constexpr (std::is_constructible_v<OrganizationEntity, decltype(value)>) { return value; }
      else { throw std::invalid_argument("Expected organization."); }
   }, entity);
}
EntitySnapshot asSnapshot(const OrganizationEntity &entity) {
   return std::visit([](const auto &value) -> EntitySnapshot { return value; }, entity);
}
std::int64_t entityRevision(const EntitySnapshot &entity) {
   return std::visit([](const auto &value) { return value.localRevision; }, entity);
}
std::string entityDataset(const EntitySnapshot &entity) {
   return std::visit([](const auto &value) { return value.datasetId; }, entity);
}
std::vector<RevisionCheck> workspaceRevisions(const WorkspaceSnapshot &snapshot) {
   std::vector<RevisionCheck> result;
   for (const auto &task : snapshot.tasks) { result.push_back({entityKey(task), task.localRevision}); }
   for (const auto &entity : snapshot.organizations) { result.push_back({entityKey(asSnapshot(entity)), organizationFields(entity).localRevision}); }
   for (const auto &context : snapshot.contexts) { result.push_back({entityKey(context), context.localRevision}); }
   for (const auto &link : snapshot.taskContexts) { result.push_back({entityKey(link), link.localRevision}); }
   for (const auto &allocation : snapshot.allocations) { result.push_back({entityKey(allocation), allocation.localRevision}); }
   std::sort(result.begin(), result.end(), [](const auto &first, const auto &second) { return first.key < second.key; });
   return result;
}
namespace {
bool removed(const EntitySnapshot &entity) {
   return std::visit([](const auto &value) { return value.deletedAt.has_value(); }, entity);
}
const Allocation *reusableUnallocated(const WorkspaceSnapshot &snapshot, const std::string &taskId,
                                      const std::optional<std::string> &contextId,
                                      const std::string &excludedId = {}) {
   const Allocation *selected = nullptr;
   const auto rank = [&](const Allocation &allocation) {
      if (allocation.contextId == contextId) { return 0; }
      return allocation.contextId ? 2 : 1;
   };
   for (const auto &candidate : snapshot.allocations) {
      if (candidate.id == excludedId || candidate.taskId != taskId || candidate.deletedAt
          || candidate.status != AllocationStatus::UNALLOCATED) { continue; }
      if (!selected || std::tuple{rank(candidate), candidate.id} < std::tuple{rank(*selected), selected->id}) {
         selected = &candidate;
      }
   }
   return selected;
}
std::string operationDescription(CommandOperation operation) {
   switch (operation) {
      case CommandOperation::CREATE: return "Create";
      case CommandOperation::EDIT: return "Edit";
      case CommandOperation::COMPLETE: return "Complete";
      case CommandOperation::REOPEN: return "Reopen";
      case CommandOperation::MOVE: return "Move";
      case CommandOperation::ARCHIVE: return "Archive";
      case CommandOperation::RESTORE: return "Restore";
      case CommandOperation::DELETE_CONTEXT: return "Delete";
      case CommandOperation::ASSIGN: return "Assign context to";
      case CommandOperation::REORDER: return "Reorder";
      case CommandOperation::WORK: return "Record work for";
      case CommandOperation::CORRECT_WORK: return "Correct work for";
      case CommandOperation::DONE_TODAY: return "Done for today:";
      case CommandOperation::SCHEDULE: return "Schedule";
      case CommandOperation::RESCHEDULE: return "Reschedule";
      case CommandOperation::UNALLOCATE: return "Unallocate";
      case CommandOperation::CANCEL: return "Cancel";
      case CommandOperation::DONE_FOR_NOW: return "Done for now";
      case CommandOperation::MISSED: return "Mark missed";
      default: return "";
   }
}
std::string label(const WorkspaceReceipt &receipt) {
   if (receipt.scheduledOn) { return "Done for Today"; }
   if (receipt.move) { return "Move task"; }
   if (receipt.changedFields & PRIORITY) { return "Set task priority"; }
   if (receipt.changedFields & DAILY_CAPACITY) { return "Set context capacity"; }
   static constexpr const char *NAMES[] = {"task", "pillar", "project", "objective", "context", "assignment", "allocation"};
   return operationDescription(receipt.operation) + " " + NAMES[receipt.after.index()];
}
}

CommandService::CommandService(WorkspaceRepository &repository, std::string datasetId,
                               Clock clock, IdGenerator generateId, const TimeZoneRules *timeZoneRules)
   : repository(repository), datasetId(std::move(datasetId)), clock(std::move(clock)),
     generateId(std::move(generateId)), timeZoneRules(timeZoneRules) {
   if (!isUuid(this->datasetId)) { throw std::invalid_argument("Invalid workspace dataset."); }
}
std::optional<std::string> CommandService::effectiveAllocationDate(const WorkspaceSnapshot &snapshot,
   const Allocation &allocation, const Task &task, std::size_t ongoingCount) const {
   const auto date = effectiveDate(allocation, task, ongoingCount);
   if (!date || !task.dueTime) { return date; }
   if (!timeZoneRules || snapshot.calendarZone.empty() || !task.dueTimeMode) {
      throw std::runtime_error("Timed implicit allocation date requires dataset calendar-zone rules.");
   }
   Deadline deadline{parseWorkDate(*task.dueDate), parseTimeOfDay(*task.dueTime), task.dueTimeMode, task.dueTimeZone};
   const auto resolved = resolveDeadline(*timeZoneRules, snapshot.calendarZone, deadline);
   return resolved ? std::optional(formatWorkDate(resolved->displayedDate)) : std::nullopt;
}
WorkspaceSnapshot CommandService::read() { return repository.read(); }
EntitySnapshot CommandService::requireEntity(const WorkspaceSnapshot &snapshot, const EntityKey &key, std::int64_t revision) const {
   const auto found = findEntity(snapshot, key);
   if (!found || entityDataset(*found) != datasetId || entityRevision(*found) != revision) {
      throw std::runtime_error("Record changed or is unavailable. Refresh before retrying.");
   }
   return *found;
}
void CommandService::validateChange(const WorkspaceSnapshot &snapshot, const EntitySnapshot &after, bool allowArchived) const {
   if (entityDataset(after) != datasetId) { throw std::invalid_argument("Cross-dataset mutation."); }
   if (const auto *task = std::get_if<Task>(&after)) {
      validateTask(*task);
      if (!task->deletedAt) { OrganizationRules(datasetId, snapshot.organizations).requireTaskOwner(*task, allowArchived); }
   } else if (const auto *context = std::get_if<Context>(&after)) {
      validateContext(*context);
   } else if (const auto *allocation = std::get_if<Allocation>(&after)) {
      validateAllocation(*allocation);
   } else {
      auto entities = snapshot.organizations;
      const auto value = asOrganization(after);
      const auto key = organizationKey(value);
      auto found = std::find_if(entities.begin(), entities.end(), [&](const auto &entity) { return organizationKey(entity) == key; });
      if (found == entities.end()) { entities.push_back(value); } else { *found = value; }
      OrganizationRules graph(datasetId, entities);
      if (!removed(after)) { graph.requireAvailableParent(value, allowArchived); }
   }
}
WorkspaceReceipt CommandService::receipt(CommandOperation operation, const std::optional<EntitySnapshot> &before,
                                          EntitySnapshot after, unsigned changedFields, const WorkspaceSnapshot &snapshot) {
   std::int64_t previousRevision = 0;
   Timestamp previousTime = 0;
   if (before) {
      previousRevision = entityRevision(*before);
      previousTime = std::visit([](const auto &value) { return value.updatedAt; }, *before);
      if (previousRevision == std::numeric_limits<std::int64_t>::max() || previousTime == std::numeric_limits<Timestamp>::max()) {
         throw std::runtime_error("Record revision or timestamp exhausted.");
      }
   }
   std::visit([&](auto &value) {
      value.localRevision = previousRevision + 1;
      value.updatedAt = std::max({clock(), previousTime + 1, value.createdAt, value.deletedAt.value_or(0)});
      if constexpr (std::is_same_v<std::decay_t<decltype(value)>, Task>) {
         value.updatedAt = std::max(value.updatedAt, value.completedAt.value_or(0));
      } else if constexpr (std::is_same_v<std::decay_t<decltype(value)>, Allocation>) {
         value.updatedAt = std::max(value.updatedAt, value.resolvedAt.value_or(0));
      } else if constexpr (requires { value.archivedAt; }) {
         value.updatedAt = std::max(value.updatedAt, value.archivedAt.value_or(0));
      }
   }, after);
   WorkspaceReceipt result{generateId(), generateId(), operation, before, std::move(after), changedFields, {}, {}, {}, {}, {}, clock()};
   if (!isUuid(result.id) || !isUuid(result.operationId)) { throw std::runtime_error("ID generator returned invalid UUID."); }
   OrganizationRules graph(datasetId, snapshot.organizations);
   std::set<OrganizationKey> parents;
   auto includeParents = [&](const EntitySnapshot &entity) {
      std::optional<OrganizationKey> parent;
      if (const auto *task = std::get_if<Task>(&entity)) {
         if (task->owner.kind != TaskOwnerKind::INDEPENDENT) {
            parent = {task->owner.kind == TaskOwnerKind::OBJECTIVE ? OrganizationKind::OBJECTIVE : OrganizationKind::PROJECT, task->owner.id};
         }
      } else if (entity.index() < static_cast<std::size_t>(EntityKind::CONTEXT)) {
         parent = organizationParent(asOrganization(entity));
      }
      if (parent) {
         for (const auto &ancestor : graph.path(*parent)) { parents.insert(ancestor); }
      }
   };
   if (before) { includeParents(*before); }
   includeParents(result.after);
   for (const auto &key : parents) {
      const auto &entity = graph.find(key);
      result.dependencies.push_back({entityKey(asSnapshot(entity)), organizationFields(entity).localRevision});
   }
   return result;
}
WorkspaceReceipt CommandService::executePrepared(const WorkspaceRepository::Prepare &prepare) {
   WorkspaceReceipt result;
   try { result = repository.transact(prepare); }
   catch (const CommitOutcomeUnknown &) { clearHistory(); throw; }
   const auto mismatched = [&](const EntitySnapshot &record) {
      const auto known = knownRevisions.find(entityKey(record));
      return known != knownRevisions.end() && known->second != entityRevision(record);
   };
   if (result.noChange) { return result; }
   if (result.operation == CommandOperation::MISSED) {
      clearHistory();
      remember(result);
      return result;
   }
   bool external = result.before && mismatched(*result.before);
   for (const auto &patch : result.patches) { external = external || (patch.before && mismatched(*patch.before)); }
   for (const auto &guard : result.contextGuards) {
      external = external || std::ranges::any_of(guard.before, mismatched);
   }
   for (const auto &dependency : result.dependencies) {
      external = external || (knownRevisions.contains(dependency.key) && knownRevisions.at(dependency.key) != dependency.revision);
   }
   if (external) { clearHistory(); }
   history.erase(history.begin() + static_cast<std::ptrdiff_t>(historyIndex), history.end());
   history.push_back({result, result.id});
   if (history.size() > HISTORY_LIMIT) { history.erase(history.begin()); }
   historyIndex = history.size();
   remember(result);
   return result;
}

void CommandService::remember(const WorkspaceReceipt &result) {
   for (const auto &dependency : result.dependencies) { knownRevisions.try_emplace(dependency.key, dependency.revision); }
   for (const auto &guard : result.contextGuards) {
      for (const auto &record : guard.before) { knownRevisions.try_emplace(entityKey(record), entityRevision(record)); }
   }
   knownRevisions[entityKey(result.after)] = entityRevision(result.after);
   for (const auto &patch : result.patches) { knownRevisions[entityKey(patch.after)] = entityRevision(patch.after); }
}

WorkspaceReceipt CommandService::execute(const TaskCommand &command) {
   return executePrepared([&](const WorkspaceSnapshot &snapshot) {
      if (command.expectedWorkspace && *command.expectedWorkspace != workspaceRevisions(snapshot)) {
         throw std::runtime_error("Task owner preview changed. Reload and confirm the current destination.");
      }
      if (command.ownerChange && command.allowArchivedDestination && !command.expectedWorkspace) {
         throw std::invalid_argument("Archived destination confirmation requires a current preview.");
      }
      if ((command.typeChange || command.dueDateChange)
          && snapshot.schemaVersion < 3) {
         throw std::invalid_argument("Task type and due dates require schema 3 or later.");
      }
      if (command.operation == TaskOperation::DONE_TODAY && snapshot.schemaVersion < 3) {
         throw std::invalid_argument("Daily task disposition requires schema 3 or later.");
      }
      if (command.deadlineChange && snapshot.schemaVersion != 4) {
         throw std::invalid_argument("Timed deadlines require schema 4.");
      }
      if (command.deadlineChange && command.dueDateChange) {
         throw std::invalid_argument("Specify either a complete deadline or a date-only change.");
      }
      if (snapshot.schemaVersion == 4 && command.operation == TaskOperation::DONE_TODAY) {
         throw std::invalid_argument("Use Done for Now on a selected allocation in schema 4.");
      }
      std::optional<EntitySnapshot> before;
      Task after;
      unsigned fields = 0;
      if (command.operation == TaskOperation::CREATE) {
         after.id = generateId(); after.datasetId = datasetId; after.createdAt = clock();
         after.title = normalizeTitle(command.title); after.notes = command.notes;
         after.owner = command.ownerChange.value_or(TaskOwner{});
         fields = REMOVAL;
      } else {
         before = requireEntity(snapshot, {EntityKind::TASK, command.taskId}, command.expectedRevision);
         after = std::get<Task>(*before);
         if (after.deletedAt) { throw std::runtime_error("Task is removed."); }
         switch (command.operation) {
            case TaskOperation::EDIT:
               after.title = normalizeTitle(command.title); after.notes = command.notes;
               fields = TITLE | NOTES;
               if (command.ownerChange) { after.owner = *command.ownerChange; fields |= OWNER; }
               break;
            case TaskOperation::DONE_TODAY: {
               if (after.status != TaskStatus::ACTIVE || !command.workDay
                   || !validWorkDate(command.workDay->date) || !validWorkZone(command.workDay->zone)
                   || command.workDay->issuedAt <= 0) {
                  throw std::invalid_argument("Done for Today requires an active task and a captured calendar date.");
               }
               const auto next = after.type == TaskType::REPEATABLE
                  ? std::optional(nextDailyDate(command.workDay->date)) : std::nullopt;
               if (after.dueDate == next) { WorkspaceReceipt result; result.noChange = true; return result; }
               after.dueDate = next;
               fields = DUE_DATE;
               break;
            }
            case TaskOperation::COMPLETE:
               if (after.type == TaskType::REPEATABLE) { throw std::invalid_argument("Repeatable tasks cannot be completed."); }
               if (after.status != TaskStatus::ACTIVE) { throw std::invalid_argument("Only active tasks can be completed."); }
               if (after.updatedAt == std::numeric_limits<Timestamp>::max()) { throw std::runtime_error("Timestamp exhausted."); }
               if (snapshot.schemaVersion == 4 && (!command.workDay || !validWorkDate(command.workDay->date)
                   || !validWorkZone(command.workDay->zone) || command.workDay->issuedAt <= 0)) {
                  throw std::invalid_argument("Schema 4 completion requires a captured work date and zone.");
               }
               after.status = TaskStatus::COMPLETED;
               after.completedAt = std::max(snapshot.schemaVersion == 4 ? command.workDay->issuedAt : clock(), after.updatedAt + 1);
               fields = LIFECYCLE;
               break;
            case TaskOperation::REOPEN:
               if (after.status != TaskStatus::COMPLETED) { throw std::invalid_argument("Only completed tasks can be reopened."); }
               after.status = TaskStatus::ACTIVE; after.completedAt.reset(); fields = LIFECYCLE;
               break;
            default: throw std::invalid_argument("Use session history for undo/redo.");
         }
      }
      if (command.operation == TaskOperation::CREATE || command.operation == TaskOperation::EDIT) {
         if (command.typeChange) { after.type = *command.typeChange; fields |= TASK_TYPE; }
         if (command.deadlineChange) {
            validateDeadline(*command.deadlineChange);
            after.dueDate = command.deadlineChange->dueDate
               ? std::optional(formatWorkDate(*command.deadlineChange->dueDate)) : std::nullopt;
            after.dueTime = command.deadlineChange->dueTime
               ? std::optional(formatTimeOfDay(*command.deadlineChange->dueTime)) : std::nullopt;
            after.dueTimeMode = command.deadlineChange->dueTimeMode;
            after.dueTimeZone = command.deadlineChange->dueTimeZone;
            fields |= DUE_DATE;
         } else if (command.dueDateChange) {
            if (*command.dueDateChange && after.dueTime && *command.dueDateChange != after.dueDate) {
               throw std::invalid_argument("Changing a timed deadline date requires a complete deadline value.");
            }
            after.dueDate = *command.dueDateChange;
            if (!after.dueDate) {
               after.dueTime.reset(); after.dueTimeMode.reset(); after.dueTimeZone.reset();
            }
            fields |= DUE_DATE;
         }
      }
      const bool doneToday = command.operation == TaskOperation::DONE_TODAY;
      auto result = receipt(doneToday ? CommandOperation::DONE_TODAY : static_cast<CommandOperation>(command.operation),
                            before, after, fields, snapshot);
      if (doneToday) { result.scheduledOn = command.workDay; }
      if (command.operation == TaskOperation::CREATE && snapshot.schemaVersion == 3) {
         prepareTaskCaptureRank(result, snapshot);
      }
      if (snapshot.schemaVersion == 4 && command.operation == TaskOperation::CREATE) {
         if (command.initialScheduledDate && !validWorkDate(*command.initialScheduledDate)) {
            throw std::invalid_argument("Initial allocation date is invalid.");
         }
         auto task = std::get<Task>(result.after);
         auto next = snapshot;
         putEntity(next, result.after);
         Allocation allocation;
         allocation.id = generateId();
         allocation.datasetId = datasetId;
         allocation.taskId = task.id;
         allocation.createdAt = task.createdAt;
         allocation.updatedAt = task.createdAt;
         allocation.localRevision = 1;
         if (command.initialContextId) { allocation.contextId = *command.initialContextId; }
         if (command.initialScheduledDate) {
            allocation.scheduledDate = command.initialScheduledDate;
            allocation.status = AllocationStatus::ALLOCATED;
         } else if (task.dueDate) { allocation.status = AllocationStatus::ALLOCATED; }
         WorkspacePatch patch{std::nullopt, allocation, REMOVAL};
         putEntity(next, patch.after);
         result.patches.push_back(std::move(patch));
         validateAllocationState(next, datasetId);
      }
      if (snapshot.schemaVersion == 4 && before && (fields & DUE_DATE)
          && !std::get<Task>(result.after).dueDate) {
         const auto &task = std::get<Task>(result.after);
         const auto implicit = std::ranges::find_if(snapshot.allocations, [&](const Allocation &allocation) {
            return allocation.taskId == task.id && !allocation.deletedAt
                && allocation.status == AllocationStatus::ALLOCATED && !allocation.scheduledDate;
         });
         if (implicit != snapshot.allocations.end()) {
            if (implicit->updatedAt == std::numeric_limits<Timestamp>::max()
                || implicit->localRevision == std::numeric_limits<std::int64_t>::max()) {
               throw std::runtime_error("Allocation revision or timestamp exhausted.");
            }
            auto allocation = *implicit;
            allocation.status = AllocationStatus::UNALLOCATED;
            allocation.updatedAt = std::max(clock(), implicit->updatedAt + 1);
            allocation.localRevision += 1;
            WorkspacePatch patch{EntitySnapshot(*implicit), EntitySnapshot(allocation), LIFECYCLE};
            auto next = snapshot;
            putEntity(next, result.after);
            putEntity(next, patch.after);
            validateAllocationState(next, datasetId);
            result.patches.push_back(std::move(patch));
         }
      }
      if (snapshot.schemaVersion == 4 && before && command.operation == TaskOperation::COMPLETE) {
         auto next = snapshot;
         putEntity(next, result.after);
         std::vector<const Allocation *> ongoing;
         for (const auto &allocation : snapshot.allocations) {
            if (allocation.taskId == std::get<Task>(*before).id && !allocation.deletedAt && isOngoing(allocation)) {
               ongoing.push_back(&allocation);
            }
         }
         if (ongoing.empty()) { throw std::invalid_argument("Completion requires an outstanding allocation."); }
         const auto selected = command.allocationId
            ? std::ranges::find(ongoing, *command.allocationId, [](const Allocation *allocation) { return allocation->id; })
            : std::ranges::min_element(ongoing, [](const Allocation *first, const Allocation *second) {
                 return std::tuple{first->scheduledDate.value_or(""), first->contextId.value_or(""), first->id}
                      < std::tuple{second->scheduledDate.value_or(""), second->contextId.value_or(""), second->id};
              });
         if (selected == ongoing.end()) { throw std::invalid_argument("Selected completion allocation is no longer outstanding."); }
         const auto &day = *command.workDay;
         for (const auto *current : ongoing) {
            if (current->localRevision == std::numeric_limits<std::int64_t>::max()
                || current->updatedAt == std::numeric_limits<Timestamp>::max()) {
               throw std::runtime_error("Allocation revision or timestamp exhausted.");
            }
            auto resolved = *current;
            const auto date = effectiveAllocationDate(snapshot, *current, std::get<Task>(*before), ongoing.size());
            resolved.status = current == *selected ? AllocationStatus::SATISFIED : AllocationStatus::CANCELLED;
            resolved.resolvedAt = std::max(day.issuedAt, resolved.createdAt);
            resolved.resolvedEffectiveDate = date;
            resolved.resolvedDateSource = current->scheduledDate ? ResolvedDateSource::EXPLICIT
               : (date ? ResolvedDateSource::IMPLICIT : ResolvedDateSource::NONE);
            resolved.updatedAt = std::max(day.issuedAt, current->updatedAt + 1);
            ++resolved.localRevision;
            result.patches.push_back({EntitySnapshot(*current), EntitySnapshot(resolved), LIFECYCLE});
            putEntity(next, EntitySnapshot(resolved));
         }
         result.daily.emplace();
         result.daily->day = day;
         result.issuedAt = day.issuedAt;
         result.daily->work.push_back({{}, newWorkEntry(std::get<Task>(result.after), result.id, day,
            generateId(), WorkKind::COMPLETION, {}, {}, (*selected)->id)});
         validateAllocationState(next, datasetId);
         applyDailyChanges(next, *result.daily, std::get<Task>(result.after), result.id);
      }
      if (snapshot.schemaVersion == 4 && before && command.operation == TaskOperation::REOPEN) {
         if (std::get<Task>(*before).status != TaskStatus::COMPLETED) {
            throw std::invalid_argument("Only completed Tasks can be reopened.");
         }
         std::vector<const Allocation *> historyRows;
         for (const auto &allocation : snapshot.allocations) {
            if (allocation.taskId == std::get<Task>(*before).id && !allocation.deletedAt && !isOngoing(allocation)) {
               historyRows.push_back(&allocation);
            }
         }
         std::ranges::sort(historyRows, [](const Allocation *first, const Allocation *second) {
            return std::tuple{first->updatedAt, first->id} > std::tuple{second->updatedAt, second->id};
         });
         Allocation successor;
         successor.id = generateId();
         successor.datasetId = datasetId;
         successor.taskId = std::get<Task>(*before).id;
         successor.createdAt = successor.updatedAt = clock();
         successor.localRevision = 1;
         if (!historyRows.empty()) {
            successor.contextId = historyRows.front()->contextId;
            successor.priority = historyRows.front()->priority;
            successor.manualOrderKey = historyRows.front()->manualOrderKey;
            successor.replacesAllocationId = historyRows.front()->id;
            result.dependencies.push_back({entityKey(*historyRows.front()), historyRows.front()->localRevision});
         }
         auto next = snapshot;
         putEntity(next, result.after);
         putEntity(next, EntitySnapshot(successor));
         result.patches.push_back({{}, EntitySnapshot(successor), REMOVAL});
         validateAllocationState(next, datasetId);
      }
      if (snapshot.schemaVersion == 3 && (fields & LIFECYCLE)) { prepareLifecycleWork(result, command, snapshot); }
      const bool unchangedOwner = before && std::get<Task>(*before).owner == std::get<Task>(result.after).owner;
      validateChange(snapshot, result.after, unchangedOwner || (command.operation != TaskOperation::CREATE && command.allowArchivedDestination));
      return result;
   });
}

WorkspaceReceipt CommandService::execute(const AllocationCommand &command) {
   return executePrepared([&](const WorkspaceSnapshot &snapshot) {
      if (snapshot.schemaVersion != 4) {
         throw std::invalid_argument("Allocation lifecycle commands require schema 4.");
      }
      if (command.operation == AllocationOperation::CREATE) {
         const auto taskSnapshot = requireEntity(snapshot, {EntityKind::TASK, command.taskId}, command.expectedTaskRevision);
         const auto &task = std::get<Task>(taskSnapshot);
         if (task.deletedAt || task.status != TaskStatus::ACTIVE) {
            throw std::invalid_argument("An additional Allocation requires an active Task.");
         }
         if (command.scheduledDate && !validWorkDate(*command.scheduledDate)) {
            throw std::invalid_argument("Scheduled date is invalid.");
         }
         const auto contextId = command.contextChange ? *command.contextChange : std::optional<std::string>{};
         if (contextId && !std::ranges::any_of(snapshot.contexts, [&](const Context &context) {
            return context.id == *contextId && context.datasetId == datasetId && !context.deletedAt;
         })) { throw std::invalid_argument("Allocation context is unavailable."); }
         const auto *reusable = reusableUnallocated(snapshot, task.id, contextId);
         Allocation allocation;
         std::optional<EntitySnapshot> before;
         if (reusable) {
            before = *reusable;
            allocation = *reusable;
         } else {
            allocation.id = generateId();
            allocation.datasetId = datasetId;
            allocation.taskId = task.id;
            allocation.createdAt = std::max(clock(), task.createdAt);
         }
         allocation.contextId = contextId;
         allocation.priority = command.priority.value_or(allocation.priority);
         allocation.manualOrderKey = command.manualOrderKey.value_or(allocation.manualOrderKey);
         allocation.scheduledDate = command.scheduledDate;
         allocation.status = command.scheduledDate ? AllocationStatus::ALLOCATED : AllocationStatus::UNALLOCATED;
         allocation.resolvedAt.reset();
         allocation.resolvedEffectiveDate.reset();
         allocation.resolvedDateSource.reset();
         const auto operation = reusable
            ? (command.scheduledDate ? CommandOperation::SCHEDULE : CommandOperation::EDIT)
            : CommandOperation::CREATE;
         auto result = receipt(operation, before, allocation, reusable ? DUE_DATE | OWNER | PRIORITY | RANK : REMOVAL | DUE_DATE | OWNER,
                               snapshot);
         result.dependencies.push_back({entityKey(task), task.localRevision});
         auto next = snapshot;
         putEntity(next, result.after);
         validateAllocationState(next, datasetId);
         return result;
      }
      const auto before = requireEntity(snapshot, {EntityKind::ALLOCATION, command.allocationId}, command.expectedRevision);
      auto allocation = std::get<Allocation>(before);
      if (allocation.deletedAt) { throw std::runtime_error("Allocation is removed."); }
      const auto task = std::ranges::find(snapshot.tasks, allocation.taskId, &Task::id);
      if (task == snapshot.tasks.end() || task->deletedAt || task->status != TaskStatus::ACTIVE) {
         throw std::invalid_argument("Only an active task allocation can be changed.");
      }
      if (command.scheduledDate && !validWorkDate(*command.scheduledDate)) {
         throw std::invalid_argument("Scheduled date is invalid.");
      }
      if (command.operation == AllocationOperation::RESCHEDULE) {
         if (!allocation.scheduledDate
             || (allocation.status != AllocationStatus::ALLOCATED && allocation.status != AllocationStatus::MISSED)) {
            throw std::invalid_argument("Rescheduling requires an explicitly dated Allocated or Missed source.");
         }
         if (allocation.status == AllocationStatus::ALLOCATED && allocation.scheduledDate == command.scheduledDate
             && (!command.contextChange || *command.contextChange == allocation.contextId)) {
            WorkspaceReceipt noChange;
            noChange.noChange = true;
            return noChange;
         }
         const auto destinationContext = command.contextChange ? *command.contextChange : allocation.contextId;
         if (destinationContext && !std::ranges::any_of(snapshot.contexts, [&](const Context &context) {
            return context.id == *destinationContext && context.datasetId == datasetId && !context.deletedAt;
         })) { throw std::invalid_argument("Reschedule destination context is unavailable."); }
         const Allocation *replacement = reusableUnallocated(snapshot, allocation.taskId,
                                                              destinationContext, allocation.id);
         Allocation successor;
         if (replacement) {
            successor = *replacement;
            if (successor.localRevision == std::numeric_limits<std::int64_t>::max()
                || successor.updatedAt == std::numeric_limits<Timestamp>::max()) {
               throw std::runtime_error("Replacement allocation revision or timestamp exhausted.");
            }
            ++successor.localRevision;
            successor.updatedAt = std::max(clock(), successor.updatedAt + 1);
         } else {
            successor.id = generateId();
            successor.datasetId = datasetId;
            successor.taskId = allocation.taskId;
            successor.priority = allocation.priority;
            successor.manualOrderKey = allocation.manualOrderKey;
            successor.createdAt = clock();
            successor.updatedAt = successor.createdAt;
            successor.localRevision = 1;
         }
         successor.contextId = destinationContext;
         successor.scheduledDate = command.scheduledDate;
         successor.status = command.scheduledDate ? AllocationStatus::ALLOCATED : AllocationStatus::UNALLOCATED;
         successor.resolvedAt.reset();
         successor.resolvedEffectiveDate.reset();
         successor.resolvedDateSource.reset();
         successor.replacesAllocationId = allocation.id;
         if (!isUuid(successor.id)) { throw std::runtime_error("ID generator returned invalid UUID."); }
         auto result = allocation.status == AllocationStatus::MISSED
            ? receipt(CommandOperation::RESCHEDULE, replacement ? std::optional<EntitySnapshot>(*replacement) : std::nullopt,
                      successor, LIFECYCLE | DUE_DATE, snapshot)
            : WorkspaceReceipt{};
         if (allocation.status == AllocationStatus::ALLOCATED) {
            auto source = allocation;
            source.status = AllocationStatus::RESCHEDULED;
            source.resolvedAt = std::max(clock(), source.createdAt);
            source.resolvedEffectiveDate = source.scheduledDate;
            source.resolvedDateSource = ResolvedDateSource::EXPLICIT;
            result = receipt(CommandOperation::RESCHEDULE, before, source, LIFECYCLE, snapshot);
            if (replacement) {
               result.patches.push_back({EntitySnapshot(*replacement), EntitySnapshot(successor), LIFECYCLE | DUE_DATE});
            } else {
               result.patches.push_back({{}, EntitySnapshot(successor), REMOVAL | DUE_DATE});
            }
         }
         const auto currentTaskRevision = task->localRevision;
         result.dependencies.push_back({entityKey(*task), currentTaskRevision});
         if (allocation.status == AllocationStatus::MISSED) {
            result.dependencies.push_back({entityKey(allocation), allocation.localRevision});
         }
         auto next = snapshot;
         putEntity(next, result.after);
         for (const auto &patch : result.patches) { putEntity(next, patch.after); }
         validateAllocationState(next, datasetId);
         return result;
      }
      unsigned editFields = 0;
      if (command.contextChange && *command.contextChange != allocation.contextId) {
         if (*command.contextChange && !std::ranges::any_of(snapshot.contexts, [&](const Context &context) {
            return context.id == **command.contextChange && context.datasetId == datasetId && !context.deletedAt;
         })) { throw std::invalid_argument("Allocation context is unavailable."); }
         allocation.contextId = *command.contextChange;
         editFields |= OWNER;
      }
      if (command.priority && allocation.priority != *command.priority) {
         allocation.priority = *command.priority;
         editFields |= PRIORITY;
      }
      if (command.manualOrderKey && allocation.manualOrderKey != *command.manualOrderKey) {
         allocation.manualOrderKey = *command.manualOrderKey;
         editFields |= RANK;
      }
      CommandOperation operation = CommandOperation::EDIT;
      unsigned fields = 0;
      switch (command.operation) {
         case AllocationOperation::SCHEDULE:
            if (!isOngoing(allocation)) { throw std::invalid_argument("Only an ongoing allocation can be scheduled."); }
            if (!command.scheduledDate) { throw std::invalid_argument("Scheduling requires an explicit date."); }
            if (allocation.status == AllocationStatus::ALLOCATED && allocation.scheduledDate) {
               if (allocation.scheduledDate != command.scheduledDate) {
                  throw std::invalid_argument("Changing an explicit scheduled date requires Reschedule.");
               }
            } else if (command.scheduledDate) {
               allocation.scheduledDate = command.scheduledDate;
               allocation.status = AllocationStatus::ALLOCATED;
            }
            operation = CommandOperation::SCHEDULE;
            fields = DUE_DATE | editFields;
            break;
         case AllocationOperation::CREATE:
            throw std::logic_error("Create allocation command escaped its dedicated path.");
         case AllocationOperation::EDIT:
            if (!isOngoing(allocation)) { throw std::invalid_argument("Resolved allocation history cannot be edited."); }
            if (command.scheduledDate) { throw std::invalid_argument("Initial scheduling uses Schedule; explicit date changes use Reschedule."); }
            operation = CommandOperation::EDIT;
            fields = editFields;
            break;
         case AllocationOperation::UNALLOCATE:
            if (!isOngoing(allocation)) { throw std::invalid_argument("Only an ongoing allocation can be unallocated."); }
            if (allocation.scheduledDate) {
               throw std::invalid_argument("An explicit scheduled commitment must be cancelled or rescheduled, not unallocated in place.");
            }
            allocation.status = AllocationStatus::UNALLOCATED;
            operation = CommandOperation::UNALLOCATE;
            fields = DUE_DATE;
            break;
         case AllocationOperation::CANCEL: {
            if (allocation.status != AllocationStatus::ALLOCATED || !allocation.scheduledDate) {
               throw std::invalid_argument("Only an explicitly scheduled allocation can be cancelled.");
            }
            allocation.status = AllocationStatus::CANCELLED;
            allocation.resolvedAt = std::max(clock(), allocation.createdAt);
            allocation.resolvedDateSource = ResolvedDateSource::EXPLICIT;
            allocation.resolvedEffectiveDate = allocation.scheduledDate;
            operation = CommandOperation::CANCEL;
            fields = LIFECYCLE;
            break;
         }
         case AllocationOperation::RESCHEDULE:
            throw std::logic_error("Reschedule command escaped its dedicated transition path.");
         case AllocationOperation::DONE_FOR_NOW:
            throw std::invalid_argument("Done for Now requires a captured WorkDay.");
      }
      if (allocation == std::get<Allocation>(before)) {
         WorkspaceReceipt noChange;
         noChange.noChange = true;
         return noChange;
      }
      if (allocation.localRevision == std::numeric_limits<std::int64_t>::max()
          || allocation.updatedAt == std::numeric_limits<Timestamp>::max()) {
         throw std::runtime_error("Allocation revision or timestamp exhausted.");
      }
      auto result = receipt(operation, before, allocation, fields, snapshot);
      result.dependencies.push_back({entityKey(*task), task->localRevision});
      auto next = snapshot;
      putEntity(next, result.after);
      if (command.operation == AllocationOperation::CANCEL) {
         const auto ongoingCount = std::ranges::count_if(snapshot.allocations, [&](const Allocation &candidate) {
            return candidate.taskId == allocation.taskId && !candidate.deletedAt && isOngoing(candidate);
         });
         const auto contextless = std::ranges::find_if(snapshot.allocations, [&](const Allocation &candidate) {
            return candidate.taskId == allocation.taskId && !candidate.contextId && !candidate.deletedAt
                && candidate.status == AllocationStatus::UNALLOCATED;
         });
         if (ongoingCount == 1 && contextless == snapshot.allocations.end()) {
            Allocation successor;
            successor.id = generateId();
            successor.datasetId = datasetId;
            successor.taskId = allocation.taskId;
            successor.priority = allocation.priority;
            successor.manualOrderKey = allocation.manualOrderKey;
            successor.replacesAllocationId = allocation.id;
            successor.createdAt = clock();
            successor.updatedAt = successor.createdAt;
            successor.localRevision = 1;
            if (!isUuid(successor.id)) { throw std::runtime_error("ID generator returned invalid UUID."); }
            result.patches.push_back({{}, EntitySnapshot(successor), REMOVAL});
            putEntity(next, EntitySnapshot(successor));
         }
      }
      validateAllocationState(next, datasetId);
      return result;
   });
}

WorkspaceReceipt CommandService::execute(const DoneForNowCommand &command) {
   return executePrepared([&](const WorkspaceSnapshot &snapshot) {
      if (snapshot.schemaVersion != 4) { throw std::invalid_argument("Done for Now requires schema 4."); }
      if (!validWorkDate(command.day.date) || !validWorkZone(command.day.zone) || command.day.issuedAt <= 0) {
         throw std::invalid_argument("The captured work date, zone or UTC time is invalid.");
      }
      validateTaskNote(command.note);
      const auto before = requireEntity(snapshot, {EntityKind::ALLOCATION, command.allocationId}, command.expectedRevision);
      auto source = std::get<Allocation>(before);
      if (source.deletedAt || !isOngoing(source)) { throw std::invalid_argument("Done for Now requires an ongoing allocation."); }
      const auto task = std::ranges::find(snapshot.tasks, source.taskId, &Task::id);
      if (task == snapshot.tasks.end() || task->deletedAt || task->status != TaskStatus::ACTIVE) {
         throw std::invalid_argument("Done for Now requires an active Task.");
      }
      const auto ongoingCount = std::ranges::count_if(snapshot.allocations, [&](const Allocation &candidate) {
         return candidate.taskId == source.taskId && !candidate.deletedAt && isOngoing(candidate);
      });
      const auto frozenDate = effectiveAllocationDate(snapshot, source, *task, static_cast<std::size_t>(ongoingCount));
      source.status = AllocationStatus::SATISFIED;
      source.resolvedAt = std::max(command.day.issuedAt, source.createdAt);
      source.resolvedEffectiveDate = frozenDate;
      source.resolvedDateSource = source.scheduledDate ? ResolvedDateSource::EXPLICIT
         : (frozenDate ? ResolvedDateSource::IMPLICIT : ResolvedDateSource::NONE);
      if (source.localRevision == std::numeric_limits<std::int64_t>::max()
          || source.updatedAt == std::numeric_limits<Timestamp>::max()) {
         throw std::runtime_error("Allocation revision or timestamp exhausted.");
      }
      ++source.localRevision;
      source.updatedAt = std::max(command.day.issuedAt, source.updatedAt + 1);
      auto result = receipt(CommandOperation::DONE_FOR_NOW, before, source, LIFECYCLE, snapshot);
      result.issuedAt = command.day.issuedAt;
      result.dependencies.push_back({entityKey(*task), task->localRevision});

      const bool hasLaterSameContext = task->type == TaskType::CONSUMABLE && std::ranges::any_of(
         snapshot.allocations, [&](const Allocation &candidate) {
            return candidate.id != source.id && candidate.taskId == source.taskId && !candidate.deletedAt
                && candidate.status == AllocationStatus::ALLOCATED && candidate.scheduledDate
                && *candidate.scheduledDate > command.day.date && candidate.contextId == source.contextId;
         });
      if (task->type == TaskType::REPEATABLE || !hasLaterSameContext) {
         const Allocation *candidate = reusableUnallocated(snapshot, source.taskId, source.contextId, source.id);
         Allocation successor;
         std::optional<EntitySnapshot> oldSuccessor;
         if (candidate) {
            oldSuccessor = *candidate;
            successor = *candidate;
            if (successor.localRevision == std::numeric_limits<std::int64_t>::max()
                || successor.updatedAt == std::numeric_limits<Timestamp>::max()) {
               throw std::runtime_error("Successor allocation revision or timestamp exhausted.");
            }
            ++successor.localRevision;
            successor.updatedAt = std::max(command.day.issuedAt, successor.updatedAt + 1);
         } else {
            successor.id = generateId();
            successor.datasetId = source.datasetId;
            successor.taskId = source.taskId;
            successor.priority = source.priority;
            successor.manualOrderKey = source.manualOrderKey;
            successor.createdAt = successor.updatedAt = command.day.issuedAt;
            successor.localRevision = 1;
         }
         successor.contextId = source.contextId;
         successor.scheduledDate.reset();
         successor.status = AllocationStatus::UNALLOCATED;
         successor.resolvedAt.reset();
         successor.resolvedEffectiveDate.reset();
         successor.resolvedDateSource.reset();
         successor.replacesAllocationId = source.id;
         result.patches.push_back({oldSuccessor, EntitySnapshot(successor), oldSuccessor ? DUE_DATE | OWNER : REMOVAL});
      }
      result.daily.emplace();
      result.daily->day = command.day;
      result.daily->work.push_back({{}, newWorkEntry(*task, result.id, command.day, generateId(), WorkKind::CLOSURE,
                                                     command.note, {}, source.id)});
      auto checked = snapshot;
      putEntity(checked, result.after);
      for (const auto &patch : result.patches) { putEntity(checked, patch.after); }
      validateAllocationState(checked, datasetId);
      applyDailyChanges(checked, *result.daily, *task, result.id);
      validateChange(snapshot, result.after, true);
      return result;
   });
}

WorkspaceReceipt CommandService::reconcileMissed(const WorkDay &calendarDay) {
   return executePrepared([&](const WorkspaceSnapshot &snapshot) {
      if (snapshot.schemaVersion != 4) { throw std::invalid_argument("Missed reconciliation requires schema 4."); }
      if (!validWorkDate(calendarDay.date) || !validWorkZone(calendarDay.zone) || calendarDay.issuedAt <= 0) {
         throw std::invalid_argument("Missed reconciliation requires a valid captured calendar date and zone.");
      }
      if (!snapshot.calendarZone.empty() && snapshot.calendarZone != calendarDay.zone) {
         throw std::invalid_argument("Missed reconciliation date was captured in a different dataset calendar zone.");
      }
      std::vector<Allocation> changes;
      std::set<EntityKey> taskDependencies;
      for (const auto &allocation : snapshot.allocations) {
         if (allocation.deletedAt || allocation.status != AllocationStatus::ALLOCATED) { continue; }
         const auto task = std::ranges::find(snapshot.tasks, allocation.taskId, &Task::id);
         if (task == snapshot.tasks.end() || task->deletedAt || task->status != TaskStatus::ACTIVE) { continue; }
         const auto count = std::ranges::count_if(snapshot.allocations, [&](const Allocation &candidate) {
            return candidate.taskId == allocation.taskId && !candidate.deletedAt && isOngoing(candidate);
         });
         const auto date = effectiveAllocationDate(snapshot, allocation, *task, static_cast<std::size_t>(count));
         if (!date || *date >= calendarDay.date) { continue; }
         const bool laterReached = std::ranges::any_of(snapshot.allocations, [&](const Allocation &candidate) {
            if (candidate.id == allocation.id || candidate.taskId != allocation.taskId || candidate.deletedAt
                || !isOngoing(candidate)) { return false; }
            const auto later = effectiveAllocationDate(snapshot, candidate, *task, static_cast<std::size_t>(count));
            return later && *later > *date && *later <= calendarDay.date;
         });
         if (!laterReached) { continue; }
         if (allocation.updatedAt == std::numeric_limits<Timestamp>::max()
             || allocation.localRevision == std::numeric_limits<std::int64_t>::max()) {
            throw std::runtime_error("Allocation revision or timestamp exhausted during Missed reconciliation.");
         }
         auto missed = allocation;
         missed.status = AllocationStatus::MISSED;
         missed.resolvedAt = std::max(calendarDay.issuedAt, allocation.createdAt);
         missed.resolvedEffectiveDate = date;
         missed.resolvedDateSource = allocation.scheduledDate ? ResolvedDateSource::EXPLICIT : ResolvedDateSource::IMPLICIT;
         missed.updatedAt = std::max(calendarDay.issuedAt, allocation.updatedAt + 1);
         ++missed.localRevision;
         changes.push_back(std::move(missed));
         taskDependencies.insert(entityKey(*task));
      }
      std::ranges::sort(changes, {}, &Allocation::id);
      if (changes.empty()) { WorkspaceReceipt noChange; noChange.noChange = true; return noChange; }
      const auto first = changes.front();
      auto result = receipt(CommandOperation::MISSED, EntitySnapshot(*std::ranges::find(snapshot.allocations, first.id, &Allocation::id)),
                            first, LIFECYCLE, snapshot);
      result.issuedAt = calendarDay.issuedAt;
      auto next = snapshot;
      putEntity(next, result.after);
      for (std::size_t index = 1; index < changes.size(); ++index) {
         const auto prior = std::ranges::find(snapshot.allocations, changes[index].id, &Allocation::id);
         result.patches.push_back({EntitySnapshot(*prior), EntitySnapshot(changes[index]), LIFECYCLE});
         putEntity(next, EntitySnapshot(changes[index]));
      }
      for (const auto &key : taskDependencies) {
         const auto task = std::ranges::find(snapshot.tasks, key.id, &Task::id);
         result.dependencies.push_back({key, task->localRevision});
      }
      validateAllocationState(next, datasetId);
      validateChange(snapshot, result.after, true);
      return result;
   });
}

WorkspaceReceipt CommandService::execute(const OrganizationCommand &command) {
   return executePrepared([&](const WorkspaceSnapshot &snapshot) {
      if (command.expectedWorkspace && *command.expectedWorkspace != workspaceRevisions(snapshot)) {
         throw std::runtime_error("Organization preview changed. Reload and confirm the current impact.");
      }
      std::optional<EntitySnapshot> before;
      OrganizationEntity after;
      unsigned fields = 0;
      CommandOperation operation = CommandOperation::CREATE;
      if (command.operation == OrganizationOperation::CREATE) {
         switch (command.kind) {
            case OrganizationKind::PILLAR: after = Pillar{}; break;
            case OrganizationKind::PROJECT: after = Project{}; break;
            case OrganizationKind::OBJECTIVE: after = Objective{}; break;
            default: throw std::invalid_argument("Unknown organization kind.");
         }
         auto &value = organizationFields(after);
         value.id = generateId(); value.datasetId = datasetId; value.createdAt = clock();
         setOrganizationTitle(after, command.title); value.description = command.description;
         setOrganizationParent(after, command.parent); fields = REMOVAL;
      } else {
         before = requireEntity(snapshot, {static_cast<EntityKind>(static_cast<int>(command.kind) + 1), command.id}, command.expectedRevision);
         after = asOrganization(*before);
         auto &value = organizationFields(after);
         if (value.deletedAt) { throw std::runtime_error("Organization is removed."); }
         switch (command.operation) {
            case OrganizationOperation::EDIT:
               setOrganizationTitle(after, command.title); value.description = command.description;
               operation = CommandOperation::EDIT; fields = TITLE | NOTES; break;
            case OrganizationOperation::MOVE:
               setOrganizationParent(after, command.parent); operation = CommandOperation::MOVE; fields = OWNER; break;
            case OrganizationOperation::ARCHIVE:
               if (value.archivedAt) { throw std::invalid_argument("Already explicitly archived."); }
               if (value.updatedAt == std::numeric_limits<Timestamp>::max()) { throw std::runtime_error("Timestamp exhausted."); }
               value.archivedAt = std::max(clock(), value.updatedAt + 1); operation = CommandOperation::ARCHIVE; fields = ARCHIVE; break;
            case OrganizationOperation::RESTORE:
               if (!value.archivedAt) { throw std::invalid_argument("No explicit archive flag; restore the archived ancestor instead."); }
               value.archivedAt.reset(); operation = CommandOperation::RESTORE; fields = ARCHIVE; break;
            default: throw std::invalid_argument("Unknown organization operation.");
         }
      }
      auto result = receipt(operation, before, asSnapshot(after), fields, snapshot);
      const bool move = command.operation == OrganizationOperation::MOVE;
      if (move && command.allowArchivedDestination && !command.expectedWorkspace) {
         throw std::invalid_argument("Archived destination confirmation must include a current preview.");
      }
      validateChange(snapshot, result.after, command.operation != OrganizationOperation::CREATE && (!move || command.allowArchivedDestination));
      return result;
   });
}
WorkspaceReceipt CommandService::compensate(bool forward) {
   if (forward ? !canRedo() : !canUndo()) { throw std::runtime_error("No command available in session history."); }
   auto &entry = history[forward ? historyIndex : historyIndex - 1];
   const auto original = entry.original;
   WorkspaceReceipt result;
   try {
      result = repository.transact([&](const WorkspaceSnapshot &snapshot) {
         if (original.daily && (std::holds_alternative<Allocation>(original.after) || !original.patches.empty())) {
            auto withoutDaily = original;
            withoutDaily.daily.reset();
            auto inverse = compensateContext(withoutDaily, snapshot, forward, entry.lastCommandId);
            const auto taskId = std::holds_alternative<Allocation>(original.after)
               ? std::get<Allocation>(original.after).taskId : std::get<Task>(original.after).id;
            const auto task = std::ranges::find(snapshot.tasks, taskId, &Task::id);
            if (task == snapshot.tasks.end()) { throw std::runtime_error("Work Task is unavailable for allocation history compensation."); }
            attachAllocationDailyCompensation(inverse, original, snapshot, *task, forward, entry.lastCommandId, generateId);
            return inverse;
         }
         if (original.daily) { return compensateDaily(original, snapshot, forward, entry.lastCommandId); }
         if (!original.contextGuards.empty() || !original.patches.empty() || std::holds_alternative<Context>(original.after)
             || std::holds_alternative<Allocation>(original.after)
             || (snapshot.schemaVersion == 4 && std::holds_alternative<Task>(original.after))) {
            return compensateContext(original, snapshot, forward, entry.lastCommandId);
         }
         const auto key = entityKey(original.after);
         const auto current = requireEntity(snapshot, key, knownRevisions.at(key));
         for (const auto &dependency : original.dependencies) {
            const auto revision = knownRevisions.contains(dependency.key) ? knownRevisions.at(dependency.key) : dependency.revision;
            requireEntity(snapshot, dependency.key, revision);
         }
         auto after = current;
         const auto &target = forward ? original.after : original.before.value_or(original.after);
         std::visit([&](auto &value) {
            using Value = std::decay_t<decltype(value)>;
            const auto &desired = std::get<Value>(target);
            if (original.operation == CommandOperation::CREATE) {
               if (!forward && key.kind != EntityKind::TASK) {
                  OrganizationRules(datasetId, snapshot.organizations).requireRemovable(organizationKey(asOrganization(after)), snapshot.tasks);
               }
               if (value.updatedAt == std::numeric_limits<Timestamp>::max()) { throw std::runtime_error("Timestamp exhausted."); }
               value.deletedAt = forward ? std::nullopt : std::optional<Timestamp>(std::max(clock(), value.updatedAt + 1));
            } else if constexpr (std::is_same_v<Value, Task>) {
               if (original.changedFields & TITLE) { value.title = desired.title; }
               if (original.changedFields & NOTES) { value.notes = desired.notes; }
               if (original.changedFields & OWNER) { value.owner = desired.owner; }
               if (original.changedFields & TASK_TYPE) { value.type = desired.type; }
               if (original.changedFields & DUE_DATE) { value.dueDate = desired.dueDate; }
               if (original.changedFields & LIFECYCLE) { value.status = desired.status; value.completedAt = desired.completedAt; }
            } else if constexpr (std::is_constructible_v<OrganizationEntity, Value>) {
               if (original.changedFields & TITLE) {
                  if constexpr (std::is_same_v<Value, Pillar>) { value.name = desired.name; }
                  else { value.title = desired.title; }
               }
               if (original.changedFields & NOTES) { value.description = desired.description; }
               if (original.changedFields & ARCHIVE) { value.archivedAt = desired.archivedAt; }
               if (original.changedFields & OWNER) {
                  OrganizationEntity changed = value;
                  setOrganizationParent(changed, organizationParent(OrganizationEntity(desired)));
                  value = std::get<Value>(changed);
               }
            }
         }, after);
         auto inverse = receipt(forward ? CommandOperation::REDO : CommandOperation::UNDO, current, after, original.changedFields, snapshot);
         inverse.scheduledOn = original.scheduledOn;
         validateChange(snapshot, inverse.after, true);
         if (forward) { inverse.reappliesCommandId = original.id; }
         else { inverse.compensatesCommandId = entry.lastCommandId; }
         return inverse;
      });
   } catch (const CommitOutcomeUnknown &) { clearHistory(); throw; }
   entry.lastCommandId = result.id;
   if (forward) { ++historyIndex; } else { --historyIndex; }
   remember(result);
   return result;
}
WorkspaceReceipt CommandService::undo() { return compensate(false); }
WorkspaceReceipt CommandService::redo() { return compensate(true); }
bool CommandService::canUndo() const { return historyIndex > 0; }
bool CommandService::canRedo() const { return historyIndex < history.size(); }
std::string CommandService::undoDescription() const { return canUndo() ? label(history[historyIndex - 1].original) : ""; }
std::string CommandService::redoDescription() const { return canRedo() ? label(history[historyIndex].original) : ""; }
void CommandService::clearHistory() { history.clear(); knownRevisions.clear(); historyIndex = 0; }

}

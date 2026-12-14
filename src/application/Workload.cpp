// SPDX-License-Identifier: GPL-3.0-or-later
#include "Workload.h"

#include "domain/Allocation.h"
#include "domain/Calendar.h"

#include <algorithm>
#include <map>
#include <set>
#include <stdexcept>
#include <unordered_map>
#include <utility>

namespace taskcompass {
namespace {

using TaskMap = std::unordered_map<std::string, const Task *>;
using ContextMap = std::map<std::string, std::size_t>;

const Task *findTask(const TaskMap &tasks, const std::string &taskId) {
   const auto found = tasks.find(taskId);
   return found == tasks.end() ? nullptr : found->second;
}

void addCommitted(WorkloadCounts &counts, ResolvedDateSource source, bool remaining) {
   ++counts.committedAllocations;
   if (remaining) { ++counts.remainingAllocations; }
   if (source == ResolvedDateSource::EXPLICIT) { ++counts.explicitAllocations; }
   if (source == ResolvedDateSource::IMPLICIT) { ++counts.implicitAllocations; }
}

void finishCounts(WorkloadCounts &counts, const std::set<std::string> &committedTasks,
                  const std::set<std::string> &remainingTasks) {
   counts.committedDistinctTasks = committedTasks.size();
   counts.remainingDistinctTasks = remainingTasks.size();
   counts.overCapacity = counts.capacity && std::cmp_greater(counts.committedAllocations, *counts.capacity);
}

}

WorkloadSummary calculateWorkload(const WorkspaceSnapshot &workspace,
                                  const DatasetPlanning &planning,
                                  const std::string &planningDate) {
   if (!validWorkDate(planningDate)) {
      throw std::invalid_argument("Workload planning date is invalid.");
   }
   validateDatasetPlanning(planning);
   if (planning.datasetId.empty()) {
      throw std::invalid_argument("Workload requires dataset planning settings.");
   }

   TaskMap tasks;
   for (const auto &task : workspace.tasks) {
      if (task.datasetId == planning.datasetId) {
         const auto [entry, inserted] = tasks.emplace(task.id, &task);
         if (!inserted) { throw std::invalid_argument("Workspace has duplicate Task identities."); }
         static_cast<void>(entry);
      }
   }

   std::unordered_map<std::string, std::size_t> ongoingCounts;
   for (const auto &allocation : workspace.allocations) {
      if (allocation.datasetId == planning.datasetId && !allocation.deletedAt && isOngoing(allocation)) {
         ++ongoingCounts[allocation.taskId];
      }
   }

   WorkloadSummary summary;
   summary.planningDate = planningDate;
   summary.capacity = planning.dailyCapacity;
   summary.nonworkingDay = !isWorkingDay(parseWorkDate(planningDate), planning.workingDayMask);

   ContextMap contextIndexes;
   std::vector<const Context *> contexts;
   for (const auto &context : workspace.contexts) {
      if (context.datasetId == planning.datasetId && !context.deletedAt) { contexts.push_back(&context); }
   }
   std::ranges::sort(contexts, {}, [](const Context *value) -> const std::string & { return value->id; });
   for (const auto *context : contexts) {
      validateContext(*context);
      ContextWorkload bucket;
      bucket.contextId = context->id;
      bucket.capacity = context->dailyCapacity;
      contextIndexes.emplace(context->id, summary.contexts.size());
      summary.contexts.push_back(std::move(bucket));
   }

   std::set<std::string> committedTasks;
   std::set<std::string> remainingTasks;
   std::vector<std::set<std::string>> contextCommittedTasks(summary.contexts.size());
   std::vector<std::set<std::string>> contextRemainingTasks(summary.contexts.size());

   for (const auto &allocation : workspace.allocations) {
      if (allocation.datasetId != planning.datasetId || allocation.deletedAt) { continue; }

      const auto *task = findTask(tasks, allocation.taskId);
      if (!task || task->deletedAt) { continue; }

      std::optional<std::string> effective;
      ResolvedDateSource source = ResolvedDateSource::UNKNOWN;
      bool remaining = false;
      if (allocation.status == AllocationStatus::ALLOCATED) {
         if (task->status != TaskStatus::ACTIVE) { continue; }
         effective = effectiveDate(allocation, *task, ongoingCounts[allocation.taskId]);
         source = allocation.scheduledDate ? ResolvedDateSource::EXPLICIT : ResolvedDateSource::IMPLICIT;
         remaining = true;
      } else if (allocation.status == AllocationStatus::SATISFIED
                 || allocation.status == AllocationStatus::MISSED) {
         effective = allocation.resolvedEffectiveDate;
         if (allocation.resolvedDateSource) { source = *allocation.resolvedDateSource; }
      } else {
         // Unallocated, Cancelled and Rescheduled-away commitments do not
         // contribute to selected-day planned workload.
         continue;
      }

      if (!effective || *effective != planningDate) { continue; }
      if (source != ResolvedDateSource::EXPLICIT && source != ResolvedDateSource::IMPLICIT) {
         // Historical rows with no reliable date/source remain unclassified;
         // never infer either value from current Task fields.
         continue;
      }

      addCommitted(summary, source, remaining);
      committedTasks.insert(task->id);
      if (remaining) { remainingTasks.insert(task->id); }

      if (allocation.contextId) {
         const auto context = contextIndexes.find(*allocation.contextId);
         if (context != contextIndexes.end()) {
            auto &bucket = summary.contexts[context->second];
            addCommitted(bucket, source, remaining);
            contextCommittedTasks[context->second].insert(task->id);
            if (remaining) { contextRemainingTasks[context->second].insert(task->id); }
         }
      }
   }

   std::set<std::string> overdueTasks;
   for (const auto &task : workspace.tasks) {
      if (task.datasetId != planning.datasetId || task.deletedAt || task.status != TaskStatus::ACTIVE
          || !task.dueDate || !validWorkDate(*task.dueDate)) {
         continue;
      }
      if (*task.dueDate < planningDate) { overdueTasks.insert(task.id); }
   }

   summary.overdueTaskCount = overdueTasks.size();
   finishCounts(summary, committedTasks, remainingTasks);
   for (std::size_t index = 0; index < summary.contexts.size(); ++index) {
      finishCounts(summary.contexts[index], contextCommittedTasks[index], contextRemainingTasks[index]);
   }
   return summary;
}

}

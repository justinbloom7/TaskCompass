// SPDX-License-Identifier: GPL-3.0-or-later
#include "application/Workload.h"

#include <algorithm>
#include <iostream>
#include <stdexcept>

using namespace taskcompass;

namespace {

void check(bool condition, const char *message) {
   if (!condition) { throw std::runtime_error(message); }
}

const std::string DATASET = "11111111-1111-4111-8111-111111111111";
const std::string CONTEXT_A = "22222222-2222-4222-8222-222222222222";
const std::string CONTEXT_B = "33333333-3333-4333-8333-333333333333";
const std::string DAY = "2024-03-03";

Task task(std::string id, std::optional<std::string> dueDate = {},
          TaskStatus status = TaskStatus::ACTIVE) {
   Task value;
   value.id = std::move(id);
   value.datasetId = DATASET;
   value.title = "Workload test";
   value.status = status;
   value.createdAt = 100;
   value.updatedAt = 100;
   value.localRevision = 1;
   value.dueDate = std::move(dueDate);
   return value;
}

Allocation allocation(std::string id, const std::string &taskId, AllocationStatus status,
                      std::optional<std::string> scheduledDate = {},
                      std::optional<std::string> resolvedDate = {},
                      std::optional<ResolvedDateSource> source = {},
                      std::optional<std::string> contextId = {}) {
   Allocation value;
   value.id = std::move(id);
   value.datasetId = DATASET;
   value.taskId = taskId;
   value.contextId = std::move(contextId);
   value.scheduledDate = std::move(scheduledDate);
   value.status = status;
   value.resolvedEffectiveDate = std::move(resolvedDate);
   value.resolvedDateSource = source;
   if (status != AllocationStatus::ALLOCATED && status != AllocationStatus::UNALLOCATED) {
      value.resolvedAt = 101;
   }
   value.createdAt = 100;
   value.updatedAt = 101;
   value.localRevision = 1;
   return value;
}

Context context(std::string id, std::optional<std::int64_t> capacity) {
   Context value;
   value.id = std::move(id);
   value.datasetId = DATASET;
   value.name = "Workload context";
   value.sortKey = "1";
   value.createdAt = 100;
   value.updatedAt = 100;
   value.localRevision = 1;
   value.dailyCapacity = capacity;
   return value;
}

DatasetPlanning planning(std::optional<std::int64_t> capacity = 4, unsigned mask = 31) {
   return {DATASET, "America/Denver", 7, mask, capacity, 100, 1};
}

WorkspaceSnapshot fixture() {
   WorkspaceSnapshot workspace;
   workspace.schemaVersion = 4;
   workspace.contexts = {context(CONTEXT_A, 2), context(CONTEXT_B, 1)};
   workspace.tasks = {
      task("44444444-4444-4444-8444-444444444444", "2024-02-29"), // Multiple planned rows; one overdue Task.
      task("55555555-5555-4555-8555-555555555555", DAY),          // Implicit live allocation.
      task("66666666-6666-4666-8666-666666666666", {}, TaskStatus::COMPLETED),
      task("77777777-7777-4777-8777-777777777777"),               // Implicit Missed history.
      task("88888888-8888-4888-8888-888888888888", DAY),
      task("99999999-9999-4999-8999-999999999999", DAY),
      task("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa", DAY),
      task("bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb", DAY),
      task("cccccccc-cccc-4ccc-8ccc-cccccccccccc", DAY),
      task("dddddddd-dddd-4ddd-8ddd-dddddddddddd", "2024-02-29"), // Overdue with no Allocation.
      task("eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee", "2024-02-29", TaskStatus::COMPLETED),
   };
   workspace.allocations = {
      allocation("00000000-0000-4000-8000-000000000001", workspace.tasks[0].id,
                 AllocationStatus::ALLOCATED, DAY, {}, {}, CONTEXT_A),
      allocation("00000000-0000-4000-8000-000000000002", workspace.tasks[0].id,
                 AllocationStatus::ALLOCATED, DAY, {}, {}, CONTEXT_B),
      allocation("00000000-0000-4000-8000-000000000003", workspace.tasks[1].id,
                 AllocationStatus::ALLOCATED, {}, {}, {}, CONTEXT_A),
      allocation("00000000-0000-4000-8000-000000000004", workspace.tasks[2].id,
                 AllocationStatus::SATISFIED, DAY, DAY, ResolvedDateSource::EXPLICIT, CONTEXT_A),
      allocation("00000000-0000-4000-8000-000000000005", workspace.tasks[3].id,
                 AllocationStatus::MISSED, {}, DAY, ResolvedDateSource::IMPLICIT),
      allocation("00000000-0000-4000-8000-000000000006", workspace.tasks[4].id,
                 AllocationStatus::ALLOCATED, "2024-03-02"),
      allocation("00000000-0000-4000-8000-000000000007", workspace.tasks[5].id,
                 AllocationStatus::ALLOCATED),
      allocation("00000000-0000-4000-8000-000000000008", workspace.tasks[5].id,
                 AllocationStatus::ALLOCATED, "2024-03-04"),
      allocation("00000000-0000-4000-8000-000000000009", workspace.tasks[6].id,
                 AllocationStatus::CANCELLED, DAY, DAY, ResolvedDateSource::EXPLICIT),
      allocation("00000000-0000-4000-8000-000000000010", workspace.tasks[7].id,
                 AllocationStatus::RESCHEDULED, DAY, DAY, ResolvedDateSource::EXPLICIT),
      allocation("00000000-0000-4000-8000-000000000011", workspace.tasks[8].id,
                 AllocationStatus::UNALLOCATED),
      allocation("00000000-0000-4000-8000-000000000012", workspace.tasks[8].id,
                 AllocationStatus::SATISFIED, "2024-03-02", "2024-03-02", ResolvedDateSource::EXPLICIT),
      allocation("00000000-0000-4000-8000-000000000013", workspace.tasks[8].id,
                 AllocationStatus::MISSED, {}, {}, ResolvedDateSource::UNKNOWN),
   };
   return workspace;
}

const ContextWorkload &contextWorkload(const WorkloadSummary &summary, const std::string &id) {
   const auto found = std::ranges::find(summary.contexts, id, &ContextWorkload::contextId);
   check(found != summary.contexts.end(), "Expected Context workload bucket is absent.");
   return *found;
}

void allocationClassificationAndDeduplication() {
   const auto workspace = fixture();
   const auto before = workspace;
   const auto result = calculateWorkload(workspace, planning(), DAY);
   check(result.committedAllocations == 5 && result.remainingAllocations == 3,
         "Committed and remaining allocation totals are not independently counted.");
   check(result.committedDistinctTasks == 4 && result.remainingDistinctTasks == 2,
         "Task counts did not deduplicate multiple allocations by Task identity.");
   check(result.explicitAllocations == 3 && result.implicitAllocations == 2,
         "Explicit/implicit classifications did not count equally and remain distinguishable.");
   check(result.overdueTaskCount == 2,
         "Overdue tasks did not deduplicate multiple allocations or exclude completed tasks.");
   check(result == calculateWorkload(before, planning(), DAY) && workspace == before,
         "Workload calculation mutated the workspace.");
}

void contextAndOverallAdvisories() {
   const auto result = calculateWorkload(fixture(), planning(4), DAY);
   check(result.overCapacity && result.capacity == 4,
         "Overall capacity did not report an advisory when committed allocations exceed it.");
   check(result.nonworkingDay, "Sunday was not reported against the Monday-Friday working mask.");
   const auto &first = contextWorkload(result, CONTEXT_A);
   const auto &second = contextWorkload(result, CONTEXT_B);
   check(first.committedAllocations == 3 && first.remainingAllocations == 2
         && first.committedDistinctTasks == 3 && first.capacity == 2 && first.overCapacity,
         "Per-Context allocation counts, deduplicated tasks or capacity advisory differ.");
   check(second.committedAllocations == 1 && second.remainingAllocations == 1
         && second.committedDistinctTasks == 1 && second.capacity == 1 && !second.overCapacity,
         "Second Context workload or capacity advisory differs.");
}

void optionalCapacitiesAndNoWorkingDayWarning() {
   auto workspace = fixture();
   workspace.contexts[0].dailyCapacity.reset();
   workspace.contexts[1].dailyCapacity.reset();
   const auto result = calculateWorkload(workspace, planning({}, 127), DAY);
   check(!result.capacity && !result.overCapacity && !result.nonworkingDay,
         "NULL overall capacity or all-days-working mask was not treated as disabled.");
   check(std::ranges::all_of(result.contexts, [](const ContextWorkload &entry) {
      return !entry.capacity && !entry.overCapacity;
   }), "NULL Context capacity was not treated as disabled.");
}

void historicalSourcesAndNoDateD09Rule() {
   auto workspace = fixture();
   auto &unknown = workspace.allocations.back();
   unknown.status = AllocationStatus::MISSED;
   unknown.resolvedDateSource = ResolvedDateSource::UNKNOWN;
   unknown.resolvedEffectiveDate.reset();
   const auto summary = calculateWorkload(workspace, planning(), DAY);
   check(summary.implicitAllocations == 2,
         "Historical implicit Missed source was not retained or unknown source was fabricated as implicit.");

   auto noneWorkspace = fixture();
   auto none = allocation("00000000-0000-4000-8000-000000000014", noneWorkspace.tasks[3].id,
                          AllocationStatus::SATISFIED, {}, {}, ResolvedDateSource::NONE);
   noneWorkspace.allocations.push_back(none);
   const auto withNoDate = calculateWorkload(noneWorkspace, planning(), DAY);
   check(withNoDate.committedAllocations == 5 && withNoDate.implicitAllocations == 2,
         "Date-less NONE history was counted or reclassified into selected-day workload.");
}

void actualWorkAndPresentationStateAreNotInputs() {
   auto workspace = fixture();
   const auto baseline = calculateWorkload(workspace, planning(), DAY);
   WorkEntry entry;
   entry.id = "ffffffff-ffff-4fff-8fff-ffffffffffff";
   entry.datasetId = DATASET;
   entry.taskId = workspace.tasks.front().id;
   entry.commandId = "00000000-0000-4000-8000-000000000099";
   entry.date = "2024-03-02";
   entry.zone = "America/Denver";
   entry.recordedAt = 500;
   entry.kind = WorkKind::SESSION;
   entry.allocationId = workspace.allocations.front().id;
   workspace.workEntries.push_back(entry);
   check(calculateWorkload(workspace, planning(), DAY) == baseline,
         "Actual WorkEntry history altered planned workload.");
   check(workspace.workEntries.size() == 1,
         "Read-only workload calculation changed actual work history.");
}

void rejectsInvalidPlanningInputs() {
   auto invalidPlanning = planning();
   invalidPlanning.workingDayMask = 128;
   bool rejected = false;
   try { static_cast<void>(calculateWorkload(fixture(), invalidPlanning, DAY)); }
   catch (const std::invalid_argument &) { rejected = true; }
   check(rejected, "Invalid planning mask was accepted by workload calculation.");

   rejected = false;
   try { static_cast<void>(calculateWorkload(fixture(), planning(), "2024-02-30")); }
   catch (const std::invalid_argument &) { rejected = true; }
   check(rejected, "Invalid selected planning date was accepted.");
}

}

int main() {
   try {
      allocationClassificationAndDeduplication();
      contextAndOverallAdvisories();
      optionalCapacitiesAndNoWorkingDayWarning();
      historicalSourcesAndNoDateD09Rule();
      actualWorkAndPresentationStateAreNotInputs();
      rejectsInvalidPlanningInputs();
      std::cout << "PASS: R08 workload classification, day boundaries, capacities, deduplication and read-only behavior.\n";
      return 0;
   } catch (const std::exception &error) {
      std::cerr << "FAIL: " << error.what() << '\n';
      return 1;
   }
}

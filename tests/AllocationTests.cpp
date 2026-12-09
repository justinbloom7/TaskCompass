// SPDX-License-Identifier: GPL-3.0-or-later
#include "application/WorkspaceRepository.h"

#include <iostream>
#include <stdexcept>

using namespace taskcompass;
namespace {
void check(bool condition, const char *message) {
   if (!condition) { throw std::runtime_error(message); }
}
template<typename Action> void rejects(Action action) {
   bool rejected = false;
   try { action(); } catch (const std::exception &) { rejected = true; }
   check(rejected, "Expected allocation state rejection");
}
Task task(std::string id, std::string dataset) {
   Task value;
   value.id = std::move(id); value.datasetId = std::move(dataset); value.title = "Task";
   value.createdAt = 100; value.updatedAt = 100; value.localRevision = 1;
   return value;
}
Allocation allocation(std::string id, std::string dataset, std::string taskId) {
   Allocation value;
   value.id = std::move(id); value.datasetId = std::move(dataset); value.taskId = std::move(taskId);
   value.createdAt = 100; value.updatedAt = 100; value.localRevision = 1;
   return value;
}
}
int main() {
   try {
      const std::string dataset = "00000000-0000-4000-8000-000000000001";
      const std::string taskId = "00000000-0000-4000-8000-000000000002";
      const std::string contextId = "00000000-0000-4000-8000-000000000003";
      WorkspaceSnapshot state;
      state.schemaVersion = 4;
      state.tasks.push_back(task(taskId, dataset));
      rejects([&]() { validateAllocationState(state, dataset); });

      auto unallocated = allocation("00000000-0000-4000-8000-000000000004", dataset, taskId);
      state.allocations.push_back(unallocated);
      validateAllocationState(state, dataset);
      auto duplicate = allocation("00000000-0000-4000-8000-000000000005", dataset, taskId);
      state.allocations.push_back(duplicate);
      rejects([&]() { validateAllocationState(state, dataset); });
      state.allocations.pop_back();

      auto context = Context{contextId, dataset, "Context", "1", 100, 100, {}, {}, 1};
      state.contexts.push_back(context);
      auto dated = allocation("00000000-0000-4000-8000-000000000005", dataset, taskId);
      dated.status = AllocationStatus::ALLOCATED;
      dated.scheduledDate = "2026-12-09";
      auto otherDate = allocation("00000000-0000-4000-8000-000000000006", dataset, taskId);
      otherDate.status = AllocationStatus::ALLOCATED;
      otherDate.scheduledDate = "2026-12-10";
      otherDate.contextId = contextId;
      state.allocations = {dated, otherDate};
      validateAllocationState(state, dataset);
      auto duplicateDated = otherDate;
      duplicateDated.id = "00000000-0000-4000-8000-000000000007";
      state.allocations.push_back(duplicateDated);
      rejects([&]() { validateAllocationState(state, dataset); });
      state.allocations.pop_back();

      auto tombstone = dated;
      tombstone.id = "00000000-0000-4000-8000-000000000007";
      tombstone.deletedAt = 110;
      tombstone.updatedAt = 110;
      state.allocations.push_back(tombstone);
      validateAllocationState(state, dataset);

      state.allocations = {unallocated};
      state.tasks.front().status = TaskStatus::COMPLETED;
      state.tasks.front().completedAt = 120;
      state.tasks.front().updatedAt = 120;
      rejects([&]() { validateAllocationState(state, dataset); });
      state.allocations.clear();
      validateAllocationState(state, dataset);

      state.tasks.front().status = TaskStatus::ACTIVE;
      state.tasks.front().completedAt.reset();
      state.tasks.front().dueDate = "2026-12-09";
      auto implicit = allocation("00000000-0000-4000-8000-000000000004", dataset, taskId);
      implicit.status = AllocationStatus::ALLOCATED;
      state.allocations = {implicit};
      validateAllocationState(state, dataset);
      check(effectiveDate(implicit, state.tasks.front(), 1) == state.tasks.front().dueDate,
            "Implicit allocation did not resolve to the task deadline");
      state.tasks.front().dueDate.reset();
      rejects([&]() { validateAllocationState(state, dataset); });

      state.tasks.front().dueDate = "2026-12-09";
      auto secondImplicit = implicit;
      secondImplicit.id = "00000000-0000-4000-8000-000000000005";
      state.allocations.push_back(secondImplicit);
      rejects([&]() { validateAllocationState(state, dataset); });

      auto resolved = allocation("00000000-0000-4000-8000-000000000006", dataset, taskId);
      resolved.status = AllocationStatus::SATISFIED;
      resolved.resolvedAt = 110;
      resolved.resolvedEffectiveDate = "2026-12-09";
      resolved.resolvedDateSource = ResolvedDateSource::EXPLICIT;
      check(effectiveDate(resolved, state.tasks.front(), 2) == resolved.resolvedEffectiveDate,
            "Resolved allocation lost its frozen effective date");

      std::cout << "PASS: allocation identity, final-state uniqueness, tombstones, lifecycle invariants and implicit dates.\n";
      return 0;
   } catch (const std::exception &error) {
      std::cerr << error.what() << '\n';
      return 1;
   }
}

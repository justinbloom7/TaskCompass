// SPDX-License-Identifier: GPL-3.0-or-later
#include "MemoryWorkspaceRepository.h"
#include "application/CommandService.h"

#include <iostream>
#include <cstdio>
#include <algorithm>
#include <ranges>
#include <stdexcept>

namespace {
void require(bool condition, const char *message) {
   if (!condition) { throw std::runtime_error(message); }
}
std::string id(unsigned value) {
   char buffer[37];
   std::snprintf(buffer, sizeof(buffer), "00000000-0000-4000-8000-%012u", value);
   return buffer;
}
}

int main() {
   try {
      using namespace taskcompass;
      const auto dataset = id(1);
      const auto taskId = id(2);
      const auto contextA = id(3);
      const auto contextB = id(4);
      const auto match = id(5);
      const auto contextless = id(6);
      const auto otherContext = id(7);
      MemoryWorkspaceRepository repository;
      repository.snapshot.schemaVersion = 4;
      repository.snapshot.calendarZone = "America/Denver";
      Task task;
      task.id = taskId; task.datasetId = dataset; task.title = "Existing task";
      task.createdAt = task.updatedAt = 1000; task.localRevision = 1;
      repository.snapshot.tasks.push_back(task);
      repository.snapshot.contexts = {
         Context{contextA, dataset, "A", "1", 1000, 1000, {}, {}, {}, 1},
         Context{contextB, dataset, "B", "11", 1000, 1000, {}, {}, {}, 1}
      };
      auto makeUnallocated = [&](const std::string &allocationId, std::optional<std::string> context) {
         Allocation allocation;
         allocation.id = allocationId; allocation.datasetId = dataset; allocation.taskId = taskId;
         allocation.contextId = std::move(context); allocation.createdAt = allocation.updatedAt = 1000;
         allocation.localRevision = 1;
         return allocation;
      };
      repository.snapshot.allocations = {
         makeUnallocated(otherContext, contextA), makeUnallocated(contextless, {}), makeUnallocated(match, contextB)
      };
      validateAllocationState(repository.snapshot, dataset);

      unsigned generated = 100;
      CommandService commands(repository, dataset, [] { return 2000; }, [&] { return id(generated++); });
      auto add = [&](const std::string &date, std::int64_t priority) {
         AllocationCommand command;
         command.operation = AllocationOperation::CREATE;
         command.taskId = taskId;
         command.expectedTaskRevision = 1;
         command.contextChange = std::optional<std::string>(contextB);
         command.scheduledDate = date;
         command.priority = priority;
         commands.execute(command);
      };

      const auto untouchedContextless = repository.snapshot.allocations[1];
      const auto untouchedOther = repository.snapshot.allocations[0];
      add("2026-12-20", 3);
      require(repository.snapshot.allocations.size() == 3, "Expected matching Unallocated row reuse.");
      const auto first = std::ranges::find(repository.snapshot.allocations, match, &Allocation::id);
      require(first != repository.snapshot.allocations.end() && first->status == AllocationStatus::ALLOCATED
              && first->contextId == contextB && first->scheduledDate == "2026-12-20" && first->priority == 3,
              "Matching Unallocated row was not updated to the requested commitment.");
      require(std::ranges::find(repository.snapshot.allocations, contextless, &Allocation::id)
                 != repository.snapshot.allocations.end()
              && std::ranges::find(repository.snapshot.allocations, otherContext, &Allocation::id)
                 != repository.snapshot.allocations.end(),
              "Unselected Unallocated rows changed.");
      require(*std::ranges::find(repository.snapshot.allocations, contextless, &Allocation::id) == untouchedContextless
              && *std::ranges::find(repository.snapshot.allocations, otherContext, &Allocation::id) == untouchedOther,
              "Unselected Unallocated row content changed.");

      add("2026-12-21", 4);
      const auto second = std::ranges::find(repository.snapshot.allocations, contextless, &Allocation::id);
      require(second != repository.snapshot.allocations.end() && second->status == AllocationStatus::ALLOCATED
              && second->scheduledDate == "2026-12-21" && second->contextId == contextB,
              "Deterministic contextless Unallocated fallback was not selected.");
      add("2026-12-22", 5);
      const auto third = std::ranges::find(repository.snapshot.allocations, otherContext, &Allocation::id);
      require(third != repository.snapshot.allocations.end() && third->status == AllocationStatus::ALLOCATED
              && third->scheduledDate == "2026-12-22" && third->contextId == contextB,
              "Another eligible Unallocated row was not reused.");

      add("2026-12-23", 6);
      require(repository.snapshot.allocations.size() == 4,
              "An intentionally requested additional commitment was not created after reusable rows were exhausted.");
      require(std::ranges::count_if(repository.snapshot.allocations, [](const Allocation &allocation) {
         return allocation.status == AllocationStatus::ALLOCATED;
      }) == 4, "Multiple distinct commitments for the Task were not retained.");
      require(repository.snapshot.tasks.front() == task, "Allocation creation modified the Task row.");
      require(repository.receipts.size() == 4, "Expected one auditable receipt for each user allocation action.");
      const auto beforeConflict = repository.snapshot;
      bool rejected = false;
      try { add("2026-12-20", 7); } catch (const std::exception &) { rejected = true; }
      require(rejected && repository.snapshot == beforeConflict && repository.receipts.size() == 4,
              "A duplicate commitment was merged or partially written.");
      std::cout << "PASS: additive allocation creation reuses same-task Unallocated rows deterministically and preserves intentional multiple commitments.\n";
      return 0;
   } catch (const std::exception &error) {
      std::cerr << error.what() << '\n';
      return 1;
   }
}

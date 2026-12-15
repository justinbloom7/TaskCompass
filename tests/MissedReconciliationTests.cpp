// SPDX-License-Identifier: GPL-3.0-or-later
#include "MemoryWorkspaceRepository.h"
#include "application/CommandService.h"

#include <iostream>
#include <cstdio>
#include <stdexcept>

namespace {
using namespace taskcompass;

void require(bool condition, const char *message) {
   if (!condition) { throw std::runtime_error(message); }
}

std::string uuid(unsigned value) {
   char buffer[37];
   std::snprintf(buffer, sizeof(buffer), "00000000-0000-4000-8000-%012x", value);
   return buffer;
}

class StaleRevisionRepository : public MemoryWorkspaceRepository {
public:
   bool rejectNext = false;

   WorkspaceReceipt transact(const Prepare &prepare) override {
      if (rejectNext) {
         const auto candidate = prepare(snapshot);
         rejectNext = false;
         if (!candidate.noChange) {
            const auto *stale = std::get_if<Allocation>(&candidate.after);
            if (!stale) { throw std::runtime_error("Missed conflict did not target an Allocation."); }
            const auto current = std::ranges::find(snapshot.allocations, stale->id, &Allocation::id);
            if (current == snapshot.allocations.end()) { throw std::runtime_error("Concurrent Allocation disappeared."); }
            ++current->updatedAt;
            ++current->localRevision;
            throw std::runtime_error("Simulated allocation revision conflict before write.");
         }
         return candidate;
      }
      return MemoryWorkspaceRepository::transact(prepare);
   }
};

}

int main() {
   using namespace taskcompass;
   try {
      constexpr const char *dataset = "00000000-0000-4000-8000-000000000001";
      constexpr const char *taskId = "00000000-0000-4000-8000-000000000002";
      constexpr const char *unrelatedTaskId = "00000000-0000-4000-8000-000000000003";
      StaleRevisionRepository repository;
      repository.snapshot.schemaVersion = 4;
      repository.snapshot.calendarZone = "America/Denver";
      Task task;
      task.id = taskId; task.datasetId = dataset; task.title = "Historical commitments";
      task.createdAt = task.updatedAt = 1000; task.localRevision = 1;
      Task unrelated = task;
      unrelated.id = unrelatedTaskId; unrelated.title = "Unrelated";
      Allocation dec7;
      dec7.id = uuid(10); dec7.datasetId = dataset; dec7.taskId = taskId;
      dec7.status = AllocationStatus::ALLOCATED; dec7.scheduledDate = "2026-12-07";
      dec7.createdAt = dec7.updatedAt = 1000; dec7.localRevision = 1;
      Allocation dec8 = dec7;
      dec8.id = uuid(11); dec8.scheduledDate = "2026-12-08"; dec8.createdAt = dec8.updatedAt = 1001;
      Allocation dec10 = dec7;
      dec10.id = uuid(12); dec10.scheduledDate = "2026-12-10"; dec10.createdAt = dec10.updatedAt = 1002;
      Allocation unrelatedAllocation = dec7;
      unrelatedAllocation.id = uuid(13); unrelatedAllocation.taskId = unrelatedTaskId;
      repository.snapshot.tasks = {task, unrelated};
      repository.snapshot.allocations = {dec7, dec8, dec10, unrelatedAllocation};

      Timestamp now = 2000;
      CommandService service(repository, dataset, [&]() { return now++; }, []() { return uuid(20); });
      const auto receiptCount = [&]() { return repository.receipts.size(); };
      const auto allocation = [&](const std::string &id) -> const Allocation & {
         const auto found = std::ranges::find(repository.snapshot.allocations, id, &Allocation::id);
         if (found == repository.snapshot.allocations.end()) { throw std::runtime_error("Allocation disappeared."); }
         return *found;
      };
      const auto initialTask = task;

      auto beforeEarlierDate = service.reconcileMissed({"2026-12-07", "America/Denver", now++});
      require(beforeEarlierDate.noChange && receiptCount() == 0,
              "Reconciliation changed a commitment before its scheduled date.");
      const auto firstReached = service.reconcileMissed({"2026-12-08", "America/Denver", now++});
      require(!firstReached.noChange && allocation(dec7.id).status == AllocationStatus::MISSED
              && allocation(dec8.id).status == AllocationStatus::ALLOCATED
              && allocation(dec10.id).status == AllocationStatus::ALLOCATED
              && repository.snapshot.allocations.size() == 4
              && !service.canUndo(),
              "A commitment did not become Missed when its applicable later date was reached.");
      const auto receiptAfterFirstReached = receiptCount();
      auto noLaterReached = service.reconcileMissed({"2026-12-09", "America/Denver", now++});
      require(noLaterReached.noChange && allocation(dec8.id).status == AllocationStatus::ALLOCATED
              && allocation(dec10.id).status == AllocationStatus::ALLOCATED
              && receiptCount() == receiptAfterFirstReached,
              "An earlier commitment became Missed before its later commitment was reached.");

      repository.failAfter = 1;
      const auto beforeInterruptedAttempt = repository.snapshot;
      bool interrupted = false;
      try { static_cast<void>(service.reconcileMissed({"2026-12-10", "America/Denver", now++})); }
      catch (const std::exception &) { interrupted = true; }
      require(interrupted && repository.snapshot == beforeInterruptedAttempt
              && receiptCount() == receiptAfterFirstReached,
              "Interrupted multi-allocation reconciliation left partial state or a receipt.");
      repository.failAfter = -1;

      repository.rejectNext = true;
      bool staleRejected = false;
      const auto beforeStaleAttempt = repository.snapshot;
      try { static_cast<void>(service.reconcileMissed({"2026-12-10", "America/Denver", now++})); }
      catch (const std::exception &) { staleRejected = true; }
      auto expectedConcurrentState = beforeStaleAttempt;
      const auto staleRow = std::ranges::find(expectedConcurrentState.allocations, dec8.id, &Allocation::id);
      ++staleRow->updatedAt;
      ++staleRow->localRevision;
      require(staleRejected && repository.snapshot == expectedConcurrentState
              && allocation(dec8.id).status == AllocationStatus::ALLOCATED
              && receiptCount() == receiptAfterFirstReached
              && !service.canUndo(),
              "A stale allocation revision overwrote the competing update or left partial state/undo history.");

      const auto reached = service.reconcileMissed({"2026-12-10", "America/Denver", now++});
      require(!reached.noChange && reached.operation == CommandOperation::MISSED
              && reached.patches.empty(),
              "The reached later commitment did not resolve exactly the one newly eligible allocation.");
      require(allocation(dec7.id).status == AllocationStatus::MISSED
              && allocation(dec8.id).status == AllocationStatus::MISSED
              && allocation(dec10.id).status == AllocationStatus::ALLOCATED
              && repository.snapshot.allocations.size() == 4
              && allocation(unrelatedAllocation.id) == unrelatedAllocation,
              "Reconciliation changed the later commitment or an unrelated allocation.");
      require(repository.snapshot.tasks[0] == initialTask
              && repository.snapshot.workEntries.empty() && !service.canUndo(),
              "Automatic reconciliation changed Task/work state or entered user undo history.");

      const auto committedCount = receiptCount();
      const auto repeated = service.reconcileMissed({"2026-12-10", "America/Denver", now++});
      require(repeated.noChange && receiptCount() == committedCount,
              "Repeated reconciliation was not idempotent.");

      auto laterRemoved = allocation(dec10.id);
      laterRemoved.deletedAt = now++;
      laterRemoved.updatedAt = *laterRemoved.deletedAt;
      ++laterRemoved.localRevision;
      putEntity(repository.snapshot, EntitySnapshot(laterRemoved));
      const auto afterRemoval = service.reconcileMissed({"2026-12-11", "America/Denver", now++});
      require(afterRemoval.noChange && allocation(dec7.id).status == AllocationStatus::MISSED
              && allocation(dec8.id).status == AllocationStatus::MISSED
              && allocation(dec10.id).deletedAt.has_value()
              && receiptCount() == committedCount,
              "Removing the later commitment reversed or rewrote historical Missed state.");

      std::cout << "PASS: synthetic Missed reconciliation covers reached-date semantics, interruption rollback, stale revisions, unrelated/future preservation, no Task/work changes, no undo, idempotence, and no reversal after later-row removal.\n";
      return 0;
   } catch (const std::exception &error) {
      std::cerr << "FAIL: " << error.what() << '\n';
      return 1;
   }
}

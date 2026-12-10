#include "MemoryWorkspaceRepository.h"
#include "application/CommandService.h"
#include <iomanip>
#include <iostream>
#include <sstream>
#include <source_location>

using namespace taskcompass;
namespace {
void check(bool condition, const char *message, std::source_location here = std::source_location::current()) {
   if (!condition) { throw std::runtime_error(std::string(message) + " at line " + std::to_string(here.line())); }
}
template<typename Action> void rejects(Action action) {
   bool rejected = false;
   try { action(); } catch (const std::exception &) { rejected = true; }
   check(rejected, "Expected rejection");
}
std::string uuid() {
   static int counter = 0;
   std::ostringstream value;
   value << "00000000-0000-4000-8000-" << std::setfill('0') << std::setw(12) << ++counter;
   return value.str();
}
class TestTimeZoneRules final : public TimeZoneRules {
public:
   ZoneOffset offsetAt(std::string_view zone, CalendarInstant) const override {
      return {zone == "Test/West" ? std::chrono::hours{-5} : std::chrono::seconds{0}, std::chrono::seconds{0}};
   }
   std::vector<ZoneTransition> transitions(std::string_view, CalendarInstant, CalendarInstant) const override { return {}; }
};
OrganizationCommand create(OrganizationKind kind, const std::string &title, std::optional<OrganizationKey> parent = {}) {
   OrganizationCommand command;
   command.kind = kind; command.title = title; command.parent = parent;
   return command;
}
OrganizationCommand change(const WorkspaceReceipt &receipt, OrganizationOperation operation) {
   OrganizationCommand command;
   command.kind = organizationKey(asOrganization(receipt.after)).kind;
   command.id = entityKey(receipt.after).id; command.expectedRevision = entityRevision(receipt.after);
   command.operation = operation;
   return command;
}
}
int main() {
   try {
      MemoryWorkspaceRepository repository;
      const auto dataset = uuid();
      Timestamp now = 1000;
      CommandService service(repository, dataset, [&]() { return now++; }, uuid);
      auto pillar = service.execute(create(OrganizationKind::PILLAR, "Responsibility"));
      OrganizationKey pillarKey{OrganizationKind::PILLAR, entityKey(pillar.after).id};
      auto project = service.execute(create(OrganizationKind::PROJECT, "Work", pillarKey));
      OrganizationKey projectKey{OrganizationKind::PROJECT, entityKey(project.after).id};
      auto objective = service.execute(create(OrganizationKind::OBJECTIVE, "Outcome", projectKey));
      TaskCommand capture{TaskOperation::CREATE, {}, 0, "Task", {}};
      capture.ownerChange = {TaskOwnerKind::OBJECTIVE, entityKey(objective.after).id};
      auto task = service.execute(capture);
      check(service.undoDescription() == "Create task", "Wrong global history head");
      auto completed = service.execute(TaskCommand{TaskOperation::COMPLETE, entityKey(task.after).id, 1, {}, {}});
      const auto completedAt = std::get<Task>(completed.after).completedAt;
      service.undo(); service.redo();
      check(repository.snapshot.tasks[0].completedAt == completedAt, "Completion timestamp inverse drift");
      auto archive = change(pillar, OrganizationOperation::ARCHIVE);
      auto archived = service.execute(archive);
      check(OrganizationRules(dataset, service.read().organizations).taskArchived(repository.snapshot.tasks[0]), "Archive not inherited");
      check(!organizationFields(repository.snapshot.organizations[1]).archivedAt, "Archive rewrote child flag");
      auto stale = change(project, OrganizationOperation::MOVE);
      stale.parent = pillarKey; stale.expectedWorkspace = workspaceRevisions(repository.snapshot);
      service.execute(create(OrganizationKind::PILLAR, "Other"));
      rejects([&]() { service.execute(stale); });
      service.undo();
      check(service.canRedo(), "No redo after undo");
      repository.failAfter = 1;
      const auto counts = repository.receipts.size();
      rejects([&]() { service.undo(); });
      check(repository.receipts.size() == counts && service.canRedo(), "Failure changed history");
      repository.failAfter = -1;
      service.undo(); // Undo ancestor archive.
      check(!OrganizationRules(dataset, service.read().organizations).taskArchived(repository.snapshot.tasks[0]), "Undo archive failed");
      service.redo();
      check(OrganizationRules(dataset, service.read().organizations).taskArchived(repository.snapshot.tasks[0]), "Redo archive failed");
      auto restore = change(archived, OrganizationOperation::RESTORE);
      restore.expectedRevision = organizationFields(repository.snapshot.organizations[0]).localRevision;
      service.execute(restore);
      check(!OrganizationRules(dataset, service.read().organizations).taskArchived(repository.snapshot.tasks[0]), "Restore failed");
      // Concurrent unrelated edit on the same task must not be overwritten by undo.
      auto current = repository.snapshot.tasks[0];
      auto edit = service.execute(TaskCommand{TaskOperation::EDIT, current.id, current.localRevision, "Changed", "Notes"});
      repository.snapshot.tasks[0].notes = "External notes";
      ++repository.snapshot.tasks[0].localRevision;
      rejects([&]() { service.undo(); });
      check(repository.snapshot.tasks[0].notes == "External notes", "Stale undo overwrote external fields");
      current = repository.snapshot.tasks[0];
      service.execute(TaskCommand{TaskOperation::EDIT, current.id, current.localRevision, "Reviewed", current.notes});
      service.undo();
      check(!service.canUndo(), "Accepted external revision revived old history");
      (void)edit;
      CommandService restarted(repository, dataset, [&]() { return now++; }, uuid);
      check(!restarted.canUndo() && restarted.read().tasks.size() == 1, "Restart history/state policy");

      MemoryWorkspaceRepository allocationRepository;
      allocationRepository.snapshot.schemaVersion = 4;
      CommandService allocationService(allocationRepository, dataset, [&]() { return now++; }, uuid);
      TaskCommand datedCapture{TaskOperation::CREATE, {}, 0, "Dated", {}};
      datedCapture.dueDateChange = std::optional<std::string>("2026-12-09");
      const auto dated = allocationService.execute(datedCapture);
      check(dated.patches.size() == 1 && allocationRepository.snapshot.allocations.size() == 1,
            "Schema 4 task creation was not atomic with its initial allocation");
      const auto initialAllocation = allocationRepository.snapshot.allocations.front();
      check(initialAllocation.taskId == std::get<Task>(dated.after).id
            && initialAllocation.status == AllocationStatus::ALLOCATED
            && !initialAllocation.scheduledDate,
            "Dated task did not receive an implicit allocation");
      Deadline fixedDeadlineValue{parseWorkDate("2026-12-09"), std::chrono::hours{0} + std::chrono::minutes{30},
                                 DueTimeMode::FIXED, "America/Denver"};
      auto setTime = TaskCommand{TaskOperation::EDIT, std::get<Task>(dated.after).id, 1, "Dated", {}};
      setTime.deadlineChange = fixedDeadlineValue;
      const auto timed = allocationService.execute(setTime);
      check(std::get<Task>(timed.after).dueTime == std::optional<std::string>("00:30:00.000")
            && std::get<Task>(timed.after).dueTimeMode == DueTimeMode::FIXED
            && allocationRepository.snapshot.allocations.front().id == initialAllocation.id
            && allocationRepository.snapshot.allocations.front().status == AllocationStatus::ALLOCATED,
            "Timed deadline edit did not preserve the implicit allocation atomically");
      Deadline dateOnlyDeadline{parseWorkDate("2026-12-09"), {}, {}, {}};
      auto clearTime = TaskCommand{TaskOperation::EDIT, std::get<Task>(timed.after).id, 2, "Dated", {}};
      clearTime.deadlineChange = dateOnlyDeadline;
      const auto dateOnly = allocationService.execute(clearTime);
      check(std::get<Task>(dateOnly.after).dueDate == std::optional<std::string>("2026-12-09")
            && !std::get<Task>(dateOnly.after).dueTime && !std::get<Task>(dateOnly.after).dueTimeMode
            && !std::get<Task>(dateOnly.after).dueTimeZone,
            "Clearing deadline time did not preserve its date and clear its mode/zone");
      auto removeDeadline = TaskCommand{TaskOperation::EDIT, std::get<Task>(dated.after).id, 3, "Dated", {}};
      removeDeadline.dueDateChange = std::optional<std::string>{};
      allocationRepository.failAfter = 1;
      rejects([&]() { allocationService.execute(removeDeadline); });
      check(allocationRepository.snapshot.tasks.front().dueDate == std::optional<std::string>("2026-12-09")
            && allocationRepository.snapshot.allocations.front().status == AllocationStatus::ALLOCATED,
            "Injected deadline transaction failure left partial Task/Allocation state");
      allocationRepository.failAfter = -1;
      const auto undated = allocationService.execute(removeDeadline);
      check(undated.patches.size() == 1
            && allocationRepository.snapshot.allocations.front().status == AllocationStatus::UNALLOCATED,
            "Removing the implicit deadline did not invalidate its allocation");
      rejects([&]() {
         allocationService.execute(TaskCommand{TaskOperation::COMPLETE, std::get<Task>(dated.after).id, 4, {}, {}});
      });
      allocationService.undo();
      check(allocationRepository.snapshot.tasks.front().dueDate == std::optional<std::string>("2026-12-09")
            && allocationRepository.snapshot.allocations.front().status == AllocationStatus::ALLOCATED,
            "Undo did not restore deadline and implicit allocation atomically");
      allocationService.redo();
      allocationService.undo();
      allocationService.undo();
      allocationService.undo();
      allocationService.undo();
      check(allocationRepository.snapshot.tasks.front().deletedAt
            && allocationRepository.snapshot.allocations.front().deletedAt,
            "Undo-create did not tombstone task and initial allocation together");
      allocationService.redo();
      check(!allocationRepository.snapshot.tasks.front().deletedAt
            && !allocationRepository.snapshot.allocations.front().deletedAt,
            "Redo-create did not restore task and initial allocation together");

      MemoryWorkspaceRepository lifecycleRepository;
      lifecycleRepository.snapshot.schemaVersion = 4;
      CommandService lifecycle(lifecycleRepository, dataset, [&]() { return now++; }, uuid);
      const auto lifecycleTask = lifecycle.execute(TaskCommand{TaskOperation::CREATE, {}, 0, "Lifecycle", {}});
      const auto lifecycleId = entityKey(lifecycleRepository.snapshot.allocations.front()).id;
      AllocationCommand schedule;
      schedule.operation = AllocationOperation::SCHEDULE;
      schedule.allocationId = lifecycleId;
      schedule.expectedRevision = 1;
      schedule.scheduledDate = "2026-12-10";
      const auto scheduled = lifecycle.execute(schedule);
      check(std::get<Allocation>(scheduled.after).status == AllocationStatus::ALLOCATED
            && std::get<Allocation>(scheduled.after).scheduledDate == schedule.scheduledDate,
            "Scheduling did not preserve and update the allocation identity");
      lifecycle.undo();
      check(lifecycleRepository.snapshot.allocations.front().status == AllocationStatus::UNALLOCATED,
            "Undo did not restore the unallocated state");
      lifecycle.redo();
      check(lifecycleRepository.snapshot.allocations.front().scheduledDate == schedule.scheduledDate,
            "Redo did not restore the scheduled date");

      auto second = lifecycleRepository.snapshot.allocations.front();
      second.id = uuid(); second.scheduledDate = "2026-12-11"; second.localRevision = 1;
      second.createdAt = now; second.updatedAt = now++;
      lifecycleRepository.snapshot.allocations.push_back(second);
      const auto beforeCancel = lifecycleRepository.snapshot;
      AllocationCommand cancel;
      cancel.operation = AllocationOperation::CANCEL;
      cancel.allocationId = lifecycleId;
      cancel.expectedRevision = lifecycleRepository.snapshot.allocations.front().localRevision;
      const auto cancelled = lifecycle.execute(cancel);
      check(std::get<Allocation>(cancelled.after).status == AllocationStatus::CANCELLED
            && std::get<Allocation>(cancelled.after).resolvedDateSource == ResolvedDateSource::EXPLICIT
            && std::get<Allocation>(cancelled.after).resolvedEffectiveDate == schedule.scheduledDate,
            "Cancellation did not preserve the explicit scheduled date in history");
      lifecycle.undo();
      check(lifecycleRepository.snapshot.allocations.front().status == AllocationStatus::ALLOCATED
            && lifecycleRepository.snapshot.allocations.front().resolvedAt == std::nullopt,
            "Undo did not restore allocation lifecycle fields");
      lifecycle.redo();
      check(lifecycleRepository.snapshot.allocations.front().status == AllocationStatus::CANCELLED,
            "Redo did not reapply allocation cancellation");
      lifecycle.undo();
      lifecycleRepository.failAfter = 0;
      cancel.expectedRevision = lifecycleRepository.snapshot.allocations.front().localRevision;
      rejects([&]() { lifecycle.execute(cancel); });
      check(lifecycleRepository.snapshot.allocations.front().status == AllocationStatus::ALLOCATED
            && lifecycleRepository.snapshot.tasks == beforeCancel.tasks,
            "Failed cancellation changed persisted workspace state");
      lifecycleRepository.failAfter = -1;
      (void)lifecycleTask;

      MemoryWorkspaceRepository finalCancelRepository;
      finalCancelRepository.snapshot.schemaVersion = 4;
      CommandService finalCanceller(finalCancelRepository, dataset, [&]() { return now++; }, uuid);
      finalCanceller.execute(TaskCommand{TaskOperation::CREATE, {}, 0, "Final scheduled commitment", {}});
      auto finalAllocation = finalCancelRepository.snapshot.allocations.front();
      AllocationCommand finalSchedule;
      finalSchedule.operation = AllocationOperation::SCHEDULE;
      finalSchedule.allocationId = finalAllocation.id;
      finalSchedule.expectedRevision = finalAllocation.localRevision;
      finalSchedule.scheduledDate = "2026-12-15";
      const auto finalScheduled = finalCanceller.execute(finalSchedule);
      finalAllocation = std::get<Allocation>(finalScheduled.after);
      AllocationCommand finalCancel;
      finalCancel.operation = AllocationOperation::CANCEL;
      finalCancel.allocationId = finalAllocation.id;
      finalCancel.expectedRevision = finalAllocation.localRevision;
      const auto cancelledFinal = finalCanceller.execute(finalCancel);
      check(std::get<Allocation>(cancelledFinal.after).status == AllocationStatus::CANCELLED
            && cancelledFinal.patches.size() == 1
            && finalCancelRepository.snapshot.allocations.size() == 2
            && std::ranges::count_if(finalCancelRepository.snapshot.allocations, [](const Allocation &value) {
               return !value.deletedAt && value.status == AllocationStatus::UNALLOCATED && !value.contextId;
            }) == 1,
            "Cancelling the final scheduled commitment did not retain one contextless Unallocated successor");
      finalCanceller.undo();
      check(finalCancelRepository.snapshot.allocations.front().status == AllocationStatus::ALLOCATED
            && finalCancelRepository.snapshot.allocations.back().deletedAt,
            "Undo did not restore the cancelled final commitment and tombstone its successor");
      finalCanceller.redo();
      check(finalCancelRepository.snapshot.allocations.front().status == AllocationStatus::CANCELLED
            && !finalCancelRepository.snapshot.allocations.back().deletedAt,
            "Redo did not restore final cancellation and its Unallocated successor");

      WorkspaceSnapshot invalidAllocations;
      invalidAllocations.schemaVersion = 4;
      invalidAllocations.tasks.push_back(std::get<Task>(undated.after));
      invalidAllocations.tasks.front().dueDate.reset();
      invalidAllocations.allocations.push_back(allocationRepository.snapshot.allocations.front());
      invalidAllocations.allocations.front().status = AllocationStatus::UNALLOCATED;
      validateAllocationState(invalidAllocations, dataset);
      auto duplicate = invalidAllocations.allocations.front();
      duplicate.id = uuid();
      invalidAllocations.allocations.push_back(duplicate);
      rejects([&]() { validateAllocationState(invalidAllocations, dataset); });

      MemoryWorkspaceRepository rescheduleRepository;
      rescheduleRepository.snapshot.schemaVersion = 4;
      CommandService rescheduler(rescheduleRepository, dataset, [&]() { return now++; }, uuid);
      Context firstContext{uuid(), dataset, "First", "1", now, now++, {}, {}, 1};
      Context secondContext{uuid(), dataset, "Second", "11", now, now++, {}, {}, 1};
      Context thirdContext{uuid(), dataset, "Third", "111", now, now++, {}, {}, 1};
      Context fourthContext{uuid(), dataset, "Fourth", "1111", now, now++, {}, {}, 1};
      rescheduleRepository.snapshot.contexts = {firstContext, secondContext, thirdContext, fourthContext};
      const auto scheduledTask = rescheduler.execute(TaskCommand{TaskOperation::CREATE, {}, 0, "Repeat planning", {}});
      const auto taskId = entityKey(scheduledTask.after).id;
      auto &rescheduleRows = rescheduleRepository.snapshot.allocations;
      auto contextless = rescheduleRows.front();
      auto firstUnallocated = contextless;
      firstUnallocated.id = uuid(); firstUnallocated.contextId = firstContext.id;
      auto secondUnallocated = contextless;
      secondUnallocated.id = uuid(); secondUnallocated.contextId = secondContext.id;
      auto thirdUnallocated = contextless;
      thirdUnallocated.id = uuid(); thirdUnallocated.contextId = thirdContext.id;
      auto fourthUnallocated = contextless;
      fourthUnallocated.id = uuid(); fourthUnallocated.contextId = fourthContext.id;
      auto blocker = contextless;
      blocker.id = uuid(); blocker.contextId = secondContext.id;
      blocker.status = AllocationStatus::ALLOCATED; blocker.scheduledDate = "2026-12-12";
      rescheduleRows.push_back(firstUnallocated);
      rescheduleRows.push_back(secondUnallocated);
      rescheduleRows.push_back(thirdUnallocated);
      rescheduleRows.push_back(fourthUnallocated);
      rescheduleRows.push_back(blocker);
      const auto initiallyTracked = rescheduleRows.size();
      AllocationCommand firstSchedule;
      firstSchedule.operation = AllocationOperation::SCHEDULE;
      firstSchedule.allocationId = firstUnallocated.id;
      firstSchedule.expectedRevision = 1;
      firstSchedule.scheduledDate = "2026-12-10";
      rescheduler.execute(firstSchedule);
      firstSchedule.expectedRevision = 2;
      const auto receiptCount = rescheduleRepository.receipts.size();
      const auto repeatedPlan = rescheduler.execute(firstSchedule);
      check(repeatedPlan.noChange && rescheduleRepository.receipts.size() == receiptCount
            && rescheduleRows.size() == initiallyTracked,
            "Repeating a plan for the same Task/allocation created extra outstanding work");
      AllocationCommand replan;
      replan.operation = AllocationOperation::RESCHEDULE;
      replan.allocationId = firstUnallocated.id;
      replan.expectedRevision = 2;
      replan.scheduledDate = "2026-12-12";
      replan.contextChange = secondContext.id;
      const auto priorSnapshot = rescheduleRepository.snapshot;
      const auto priorUndo = rescheduler.undoDescription();
      rejects([&]() { rescheduler.execute(replan); });
      check(rescheduleRepository.snapshot == priorSnapshot && rescheduler.undoDescription() == priorUndo,
            "Duplicate replacement rejection partially wrote state or added an undo entry");
      replan.scheduledDate = "2026-12-11";
      const auto moved = rescheduler.execute(replan);
      check(std::get<Allocation>(moved.after).status == AllocationStatus::RESCHEDULED
            && rescheduleRepository.snapshot.allocations.size() == initiallyTracked,
            "Explicit reschedule did not preserve the source while reusing a same-context Unallocated row");
      const auto reusedSecond = std::ranges::find_if(rescheduleRows, [&](const Allocation &value) {
         return value.id == secondUnallocated.id;
      });
      check(reusedSecond != rescheduleRows.end() && reusedSecond->status == AllocationStatus::ALLOCATED
            && reusedSecond->scheduledDate == replan.scheduledDate
            && reusedSecond->replacesAllocationId == firstUnallocated.id,
            "Reschedule did not prefer and update the matching-context Unallocated row");
      replan.allocationId = secondUnallocated.id;
      replan.expectedRevision = std::ranges::find(rescheduleRows, secondUnallocated.id, &Allocation::id)->localRevision;
      replan.scheduledDate = "2026-12-13";
      replan.contextChange = firstContext.id;
      const auto reusedFirst = rescheduler.execute(replan);
      check(std::get<Allocation>(reusedFirst.after).status == AllocationStatus::RESCHEDULED
            && reusedFirst.patches.size() == 1
            && entityKey(reusedFirst.patches.front().after).id == contextless.id
            && rescheduleRepository.snapshot.allocations.size() == initiallyTracked,
            "Repeated rescheduling failed to reuse the matching-context Unallocated row");
      const auto expectedOtherContext = std::min(thirdUnallocated.id, fourthUnallocated.id);
      const auto unusedOtherContext = expectedOtherContext == thirdUnallocated.id
         ? fourthUnallocated.id : thirdUnallocated.id;
      replan.allocationId = contextless.id;
      replan.expectedRevision = std::ranges::find(rescheduleRows, contextless.id, &Allocation::id)->localRevision;
      replan.scheduledDate = "2026-12-14";
      replan.contextChange = secondContext.id;
      const auto reusedDifferentContext = rescheduler.execute(replan);
      check(std::get<Allocation>(reusedDifferentContext.after).status == AllocationStatus::RESCHEDULED
            && reusedDifferentContext.patches.size() == 1
            && entityKey(reusedDifferentContext.patches.front().after).id == expectedOtherContext
            && std::get<Allocation>(reusedDifferentContext.patches.front().after).contextId == secondContext.id
            && rescheduleRepository.snapshot.allocations.size() == initiallyTracked,
            "Reschedule did not reuse another same-Task Unallocated row when no context match remained");
      check(rescheduleRepository.snapshot.tasks.size() == 1
            && std::ranges::count_if(rescheduleRows, [](const Allocation &value) {
               return !value.deletedAt && value.status == AllocationStatus::UNALLOCATED;
            }) == 1
            && std::ranges::count_if(rescheduleRows, [&](const Allocation &value) {
               return !value.deletedAt && value.status == AllocationStatus::UNALLOCATED && value.id == unusedOtherContext;
            }) == 1,
            "Repeated planning created a new Task or phantom Unallocated allocations");
      replan.allocationId = expectedOtherContext;
      replan.expectedRevision = std::ranges::find(rescheduleRows, expectedOtherContext, &Allocation::id)->localRevision;
      replan.scheduledDate.reset();
      replan.contextChange = firstContext.id;
      const auto unscheduled = rescheduler.execute(replan);
      check(std::get<Allocation>(unscheduled.after).status == AllocationStatus::RESCHEDULED
            && unscheduled.patches.size() == 1
            && entityKey(unscheduled.patches.front().after).id == unusedOtherContext
            && std::get<Allocation>(unscheduled.patches.front().after).status == AllocationStatus::UNALLOCATED
            && std::get<Allocation>(unscheduled.patches.front().after).replacesAllocationId == expectedOtherContext
            && rescheduleRows.size() == initiallyTracked,
            "Removing an explicit schedule did not preserve history and reuse an Unallocated successor");
      AllocationCommand scheduleAgain;
      scheduleAgain.operation = AllocationOperation::SCHEDULE;
      scheduleAgain.allocationId = unusedOtherContext;
      scheduleAgain.expectedRevision = std::ranges::find(rescheduleRows, unusedOtherContext, &Allocation::id)->localRevision;
      scheduleAgain.scheduledDate = "2026-12-15";
      scheduleAgain.contextChange = firstContext.id;
      const auto replanned = rescheduler.execute(scheduleAgain);
      check(std::get<Allocation>(replanned.after).id == unusedOtherContext
            && rescheduleRows.size() == initiallyTracked
            && std::ranges::none_of(rescheduleRows, [](const Allocation &value) {
               return !value.deletedAt && value.status == AllocationStatus::UNALLOCATED;
            }),
            "Allocating a retained Unallocated row created an extra allocation");

      MemoryWorkspaceRepository doneRepository;
      doneRepository.snapshot.schemaVersion = 4;
      CommandService doneService(doneRepository, dataset, [&]() { return now++; }, uuid);
      Context doneContext{uuid(), dataset, "Done context", "1", now, now++, {}, {}, 1};
      Context priorContext{uuid(), dataset, "Prior context", "11", now, now++, {}, {}, 1};
      doneRepository.snapshot.contexts = {doneContext, priorContext};
      TaskCommand doneTaskCommand{TaskOperation::CREATE, {}, 0, "Done task", {}};
      doneTaskCommand.typeChange = TaskType::REPEATABLE;
      doneService.execute(doneTaskCommand);
      auto doneSource = doneRepository.snapshot.allocations.front();
      auto reusableDone = doneSource;
      reusableDone.id = uuid();
      reusableDone.contextId = priorContext.id;
      reusableDone.createdAt = reusableDone.updatedAt = now++;
      doneRepository.snapshot.allocations.push_back(reusableDone);
      AllocationCommand allocateDone;
      allocateDone.operation = AllocationOperation::SCHEDULE;
      allocateDone.allocationId = doneSource.id;
      allocateDone.expectedRevision = doneSource.localRevision;
      allocateDone.scheduledDate = "2026-12-10";
      allocateDone.contextChange = doneContext.id;
      doneSource = std::get<Allocation>(doneService.execute(allocateDone).after);
      DoneForNowCommand doneNow{doneSource.id, doneSource.localRevision,
         {"2026-12-10", "UTC", now + 1000000}, "Finished"};
      const auto doneBefore = doneRepository.snapshot;
      doneRepository.failAfter = 1;
      rejects([&]() { doneService.execute(doneNow); });
      check(doneRepository.snapshot == doneBefore, "Done for Now failure left partial Task/Allocation/Work state");
      doneRepository.failAfter = -1;
      const auto doneReceipt = doneService.execute(doneNow);
      check(std::get<Allocation>(doneReceipt.after).status == AllocationStatus::SATISFIED
            && doneReceipt.daily.has_value() && doneReceipt.daily->work.size() == 1
            && doneReceipt.daily->work.front().after.taskId == std::get<Allocation>(doneReceipt.after).taskId
            && doneRepository.snapshot.workEntries.size() == 1
            && doneRepository.snapshot.workEntries.front().allocationId == doneSource.id
            && doneRepository.snapshot.workEntries.front().kind == WorkKind::CLOSURE
            && doneRepository.snapshot.allocations.size() == 2
            && std::ranges::count_if(doneRepository.snapshot.allocations, [&](const Allocation &value) {
               return !value.deletedAt && value.status == AllocationStatus::UNALLOCATED
                   && value.contextId == doneContext.id && value.id == reusableDone.id;
            }) == 1 && doneRepository.snapshot.tasks.size() == 1,
            "Done for Now failed to link work and reuse the existing cross-context successor");
      doneService.undo();
      check(doneRepository.snapshot.workEntries.size() == 2
            && doneRepository.snapshot.workEntries.front().voidedAt.has_value()
            && std::ranges::find(doneRepository.snapshot.allocations, reusableDone.id, &Allocation::id)->contextId == priorContext.id,
            "Undo did not preserve a voided work history and restore the reused successor");
      doneService.redo();
      check(doneRepository.snapshot.workEntries.size() == 3
            && std::ranges::count_if(doneRepository.snapshot.workEntries, [&](const WorkEntry &entry) {
               return entry.kind == WorkKind::CLOSURE && entry.allocationId == doneSource.id && !entry.voidedAt;
            }) == 1,
            "Redo did not restore Done for Now work and allocation state");

      TaskCommand consumableCommand{TaskOperation::CREATE, {}, 0, "Future commitment", {}};
      consumableCommand.dueDateChange = std::optional<std::string>("2026-12-20");
      const auto consumable = doneService.execute(consumableCommand);
      auto consumableAllocation = std::ranges::find(doneRepository.snapshot.allocations,
         std::get<Task>(consumable.after).id, &Allocation::taskId);
      AllocationCommand allocateConsumable;
      allocateConsumable.operation = AllocationOperation::SCHEDULE;
      allocateConsumable.allocationId = consumableAllocation->id;
      allocateConsumable.expectedRevision = consumableAllocation->localRevision;
      allocateConsumable.scheduledDate = "2026-12-10";
      allocateConsumable.contextChange = doneContext.id;
      const auto scheduledConsumable = std::get<Allocation>(doneService.execute(allocateConsumable).after);
      auto futureCommitment = scheduledConsumable;
      futureCommitment.id = uuid();
      futureCommitment.scheduledDate = "2026-12-15";
      futureCommitment.createdAt = futureCommitment.updatedAt = now++;
      futureCommitment.localRevision = 1;
      futureCommitment.resolvedAt.reset();
      futureCommitment.resolvedEffectiveDate.reset();
      futureCommitment.resolvedDateSource.reset();
      futureCommitment.replacesAllocationId.reset();
      doneRepository.snapshot.allocations.push_back(futureCommitment);
      const auto beforeConsumableDone = doneRepository.snapshot.allocations.size();
      const auto consumableDone = doneService.execute(DoneForNowCommand{scheduledConsumable.id,
         scheduledConsumable.localRevision, {"2026-12-10", "UTC", now++}, {}});
      check(std::get<Allocation>(consumableDone.after).status == AllocationStatus::SATISFIED
            && doneRepository.snapshot.allocations.size() == beforeConsumableDone
            && std::ranges::find(doneRepository.snapshot.allocations, futureCommitment.id, &Allocation::id)->status
               == AllocationStatus::ALLOCATED,
            "Consumable Done for Now created a successor despite a later same-context commitment");
      TaskCommand completeConsumable{TaskOperation::COMPLETE, std::get<Task>(consumable.after).id,
         std::ranges::find(doneRepository.snapshot.tasks, std::get<Task>(consumable.after).id, &Task::id)->localRevision, {}, {}};
      completeConsumable.workDay = WorkDay{"2026-12-10", "UTC", now++};
      completeConsumable.allocationId = futureCommitment.id;
      const auto completedConsumable = doneService.execute(completeConsumable);
      check(std::get<Task>(completedConsumable.after).status == TaskStatus::COMPLETED
            && std::get<Task>(completedConsumable.after).dueDate == std::optional<std::string>("2026-12-20")
            && std::ranges::none_of(doneRepository.snapshot.allocations, [&](const Allocation &value) {
               return value.taskId == std::get<Task>(consumable.after).id && !value.deletedAt && isOngoing(value);
            }) && std::ranges::any_of(doneRepository.snapshot.workEntries, [&](const WorkEntry &entry) {
               return entry.kind == WorkKind::COMPLETION && entry.allocationId == futureCommitment.id && !entry.voidedAt;
            }), "Consumable completion did not resolve commitments, record linked work and preserve the deadline");
      doneService.undo();
      check(std::ranges::find(doneRepository.snapshot.tasks, std::get<Task>(consumable.after).id, &Task::id)->status
               == TaskStatus::ACTIVE
            && std::ranges::find(doneRepository.snapshot.allocations, futureCommitment.id, &Allocation::id)->status
               == AllocationStatus::ALLOCATED,
            "Undo did not restore the active task and future commitment");
      doneService.redo();
      auto reopen = TaskCommand{TaskOperation::REOPEN, std::get<Task>(consumable.after).id,
         std::ranges::find(doneRepository.snapshot.tasks, std::get<Task>(consumable.after).id, &Task::id)->localRevision, {}, {}};
      const auto reopened = doneService.execute(reopen);
      check(std::get<Task>(reopened.after).status == TaskStatus::ACTIVE
            && std::get<Task>(reopened.after).dueDate == std::optional<std::string>("2026-12-20")
            && std::ranges::count_if(doneRepository.snapshot.allocations, [&](const Allocation &value) {
               return value.taskId == std::get<Task>(consumable.after).id && !value.deletedAt
                   && value.status == AllocationStatus::UNALLOCATED && !value.scheduledDate;
            }) == 1 && doneRepository.snapshot.tasks.size() == 2,
            "Reopening failed to preserve its deadline and create one fresh Unallocated allocation");
      const auto reopenAllocationId = reopened.patches.front().after.index() == static_cast<std::size_t>(EntityKind::ALLOCATION)
         ? entityKey(reopened.patches.front().after).id : std::string{};
      doneService.undo();
      check(std::ranges::find(doneRepository.snapshot.tasks, std::get<Task>(consumable.after).id, &Task::id)->status
               == TaskStatus::COMPLETED
            && std::ranges::find(doneRepository.snapshot.allocations, reopenAllocationId, &Allocation::id)->deletedAt.has_value(),
            "Undo Reopen did not restore completion and tombstone the new allocation");
      doneService.redo();
      check(std::ranges::find(doneRepository.snapshot.tasks, std::get<Task>(consumable.after).id, &Task::id)->status
               == TaskStatus::ACTIVE
            && std::ranges::find(doneRepository.snapshot.allocations, reopenAllocationId, &Allocation::id)->status
               == AllocationStatus::UNALLOCATED,
            "Redo Reopen did not restore the distinct Unallocated successor");

      MemoryWorkspaceRepository missedRepository;
      missedRepository.snapshot.schemaVersion = 4;
      CommandService missedRescheduler(missedRepository, dataset, [&]() { return now++; }, uuid);
      const auto missedTaskReceipt = missedRescheduler.execute(TaskCommand{TaskOperation::CREATE, {}, 0, "Missed", {}});
      auto &missedRows = missedRepository.snapshot.allocations;
      auto missed = missedRows.front();
      missed.status = AllocationStatus::MISSED;
      missed.scheduledDate = "2026-12-08";
      missed.resolvedAt = missed.createdAt;
      missed.resolvedEffectiveDate = missed.scheduledDate;
      missed.resolvedDateSource = ResolvedDateSource::EXPLICIT;
      missedRows.front() = missed;
      auto missedSuccessor = missed;
      missedSuccessor.id = uuid();
      missedSuccessor.status = AllocationStatus::UNALLOCATED;
      missedSuccessor.scheduledDate.reset();
      missedSuccessor.resolvedAt.reset();
      missedSuccessor.resolvedEffectiveDate.reset();
      missedSuccessor.resolvedDateSource.reset();
      missedSuccessor.createdAt = now;
      missedSuccessor.updatedAt = now++;
      missedSuccessor.localRevision = 1;
      missedSuccessor.replacesAllocationId.reset();
      missedRows.push_back(missedSuccessor);
      AllocationCommand missedReplan;
      missedReplan.operation = AllocationOperation::RESCHEDULE;
      missedReplan.allocationId = missed.id;
      missedReplan.expectedRevision = missed.localRevision;
      missedReplan.scheduledDate = "2026-12-10";
      const auto missedResult = missedRescheduler.execute(missedReplan);
      const auto savedMissed = std::ranges::find(missedRows, missed.id, &Allocation::id);
      check(std::get<Allocation>(missedResult.after).replacesAllocationId == missed.id
            && savedMissed != missedRows.end() && savedMissed->status == AllocationStatus::MISSED
            && missedRows.size() == 2,
            "Rescheduling a Missed source changed its history or accumulated a new Task/allocation row");
      (void)missedTaskReceipt;

      MemoryWorkspaceRepository reconciliationRepository;
      reconciliationRepository.snapshot.schemaVersion = 4;
      CommandService reconciler(reconciliationRepository, dataset, [&]() { return now++; }, uuid);
      Context crossContext{uuid(), dataset, "Cross context", "1", now, now++, {}, {}, 1};
      reconciliationRepository.snapshot.contexts.push_back(crossContext);
      const auto calendarTask = reconciler.execute(TaskCommand{TaskOperation::CREATE, {}, 0, "Reconcile", {}});
      auto oldAllocation = reconciliationRepository.snapshot.allocations.back();
      oldAllocation.status = AllocationStatus::ALLOCATED;
      oldAllocation.scheduledDate = "2026-12-08";
      reconciliationRepository.snapshot.allocations.back() = oldAllocation;
      auto olderCrossContextAllocation = oldAllocation;
      olderCrossContextAllocation.id = uuid();
      olderCrossContextAllocation.contextId = crossContext.id;
      olderCrossContextAllocation.scheduledDate = "2026-12-07";
      olderCrossContextAllocation.createdAt = olderCrossContextAllocation.updatedAt = now++;
      reconciliationRepository.snapshot.allocations.push_back(olderCrossContextAllocation);
      auto sameDayAllocation = oldAllocation;
      sameDayAllocation.id = uuid();
      sameDayAllocation.scheduledDate = "2026-12-09";
      sameDayAllocation.createdAt = sameDayAllocation.updatedAt = now++;
      reconciliationRepository.snapshot.allocations.push_back(sameDayAllocation);
      auto futureAllocation = oldAllocation;
      futureAllocation.id = uuid();
      futureAllocation.scheduledDate = "2026-12-10";
      futureAllocation.createdAt = futureAllocation.updatedAt = now++;
      reconciliationRepository.snapshot.allocations.push_back(futureAllocation);
      TaskCommand implicitTaskCommand{TaskOperation::CREATE, {}, 0, "Implicit missed", {}};
      implicitTaskCommand.dueDateChange = std::optional<std::string>("2026-12-08");
      reconciler.execute(implicitTaskCommand);
      const auto beforeFailedReconciliation = reconciliationRepository.snapshot;
      reconciliationRepository.failAfter = 1;
      rejects([&]() { reconciler.reconcileMissed({"2026-12-09", "America/Denver", now++}); });
      check(reconciliationRepository.snapshot == beforeFailedReconciliation,
            "Failed multi-allocation Missed reconciliation partially changed state");
      reconciliationRepository.failAfter = -1;
      const auto reconciled = reconciler.reconcileMissed({"2026-12-09", "America/Denver", now++});
      const auto reconciledOld = std::ranges::find(reconciliationRepository.snapshot.allocations,
         oldAllocation.id, &Allocation::id);
      const auto reconciledOlderCrossContext = std::ranges::find(reconciliationRepository.snapshot.allocations,
         olderCrossContextAllocation.id, &Allocation::id);
      const auto reconciledSameDay = std::ranges::find(reconciliationRepository.snapshot.allocations,
         sameDayAllocation.id, &Allocation::id);
      const auto reconciledFuture = std::ranges::find(reconciliationRepository.snapshot.allocations,
         futureAllocation.id, &Allocation::id);
      const auto implicitMissedTask = std::ranges::find_if(reconciliationRepository.snapshot.tasks,
         [&](const Task &value) { return value.id != std::get<Task>(calendarTask.after).id; });
      const auto implicitMissed = std::ranges::find_if(reconciliationRepository.snapshot.allocations,
         [&](const Allocation &value) { return value.taskId == implicitMissedTask->id; });
      check(std::get<Allocation>(reconciled.after).status == AllocationStatus::MISSED
            && reconciled.patches.size() == 1
            && reconciledOld->status == AllocationStatus::MISSED
            && reconciledOlderCrossContext->status == AllocationStatus::MISSED
            && reconciledOld->resolvedEffectiveDate == oldAllocation.scheduledDate
            && reconciledOld->resolvedDateSource == ResolvedDateSource::EXPLICIT
            && reconciledSameDay->status == AllocationStatus::ALLOCATED
            && reconciledFuture->status == AllocationStatus::ALLOCATED
            && implicitMissed->status == AllocationStatus::ALLOCATED
            && !implicitMissed->resolvedEffectiveDate
            && !reconciler.canUndo(),
            "Missed reconciliation did not require a later reached commitment or preserve same-day/future work");
      const auto reconciliationCount = reconciliationRepository.receipts.size();
      const auto repeatedReconciliation = reconciler.reconcileMissed({"2026-12-09", "America/Denver", now++});
      check(repeatedReconciliation.noChange && reconciliationRepository.receipts.size() == reconciliationCount,
            "Repeated Missed reconciliation was not idempotent");

      MemoryWorkspaceRepository fixedDateRepository;
      fixedDateRepository.snapshot.schemaVersion = 4;
      fixedDateRepository.snapshot.calendarZone = "Test/West";
      TestTimeZoneRules testTimeZoneRules;
      CommandService fixedDateService(fixedDateRepository, dataset, [&]() { return now++; }, uuid, &testTimeZoneRules);
      TaskCommand fixedTimeTask{TaskOperation::CREATE, {}, 0, "Fixed time", {}};
      fixedTimeTask.deadlineChange = Deadline{parseWorkDate("2026-12-10"), parseTimeOfDay("02:00:00.000"),
         DueTimeMode::FIXED, "UTC"};
      const auto fixedTask = fixedDateService.execute(fixedTimeTask);
      const auto fixedAllocation = fixedDateRepository.snapshot.allocations.front();
      const auto fixedDone = fixedDateService.execute(DoneForNowCommand{fixedAllocation.id,
         fixedAllocation.localRevision, {"2026-12-09", "Test/West", now++}, {}});
      check(std::get<Allocation>(fixedDone.after).resolvedEffectiveDate
               == std::optional<std::string>("2026-12-09")
            && std::get<Allocation>(fixedDone.after).resolvedDateSource == ResolvedDateSource::IMPLICIT
            && std::get<Task>(fixedTask.after).dueDate == std::optional<std::string>("2026-12-10"),
            "Fixed deadline resolution did not use the dataset calendar zone for its displayed allocation date");

      MemoryWorkspaceRepository conflictRepository;
      conflictRepository.snapshot.schemaVersion = 4;
      CommandService conflictService(conflictRepository, dataset, [&]() { return now++; }, uuid);
      const auto conflictTask = conflictService.execute(TaskCommand{TaskOperation::CREATE, {}, 0, "Undo conflict", {}});
      auto conflictSource = conflictRepository.snapshot.allocations.front();
      AllocationCommand conflictSchedule;
      conflictSchedule.operation = AllocationOperation::SCHEDULE;
      conflictSchedule.allocationId = conflictSource.id;
      conflictSchedule.expectedRevision = conflictSource.localRevision;
      conflictSchedule.scheduledDate = "2026-12-10";
      conflictSource = std::get<Allocation>(conflictService.execute(conflictSchedule).after);
      conflictService.execute(DoneForNowCommand{conflictSource.id, conflictSource.localRevision,
         {"2026-12-10", "UTC", now++}, {}});
      auto &externalSuccessor = conflictRepository.snapshot.allocations.back();
      externalSuccessor.priority = 2;
      ++externalSuccessor.localRevision;
      ++externalSuccessor.updatedAt;
      const auto externalState = conflictRepository.snapshot;
      rejects([&]() { conflictService.undo(); });
      check(conflictRepository.snapshot == externalState && conflictService.canUndo()
            && conflictRepository.snapshot.tasks.size() == 1
            && std::get<Task>(conflictTask.after).id == conflictRepository.snapshot.tasks.front().id,
            "Allocation undo overwrote an external successor edit or advanced the undo stack");

      MemoryWorkspaceRepository independent;
      CommandService createUndo(independent, dataset, [&]() { return now++; }, uuid);
      auto parent = createUndo.execute(create(OrganizationKind::PILLAR, "Parent"));
      auto child = createUndo.execute(create(OrganizationKind::PROJECT, "Child", OrganizationKey{OrganizationKind::PILLAR, entityKey(parent.after).id}));
      createUndo.undo(); createUndo.undo(); createUndo.redo(); createUndo.redo();
      check(!organizationFields(independent.snapshot.organizations[1]).deletedAt, "Child/parent inverse sequence failed");
      // An external dependent added after a create must prevent undo-create.
      createUndo.clearHistory();
      auto leaf = createUndo.execute(create(OrganizationKind::OBJECTIVE, "Leaf", OrganizationKey{OrganizationKind::PROJECT, entityKey(child.after).id}));
      Task dependent{uuid(), dataset, "Completed dependent", {}, TaskStatus::COMPLETED, 1000, 2000, 2000, {}, 1,
                     {TaskOwnerKind::OBJECTIVE, entityKey(leaf.after).id}};
      independent.snapshot.tasks.push_back(dependent);
      rejects([&]() { createUndo.undo(); });
      check(createUndo.canUndo(), "Rejected dependency inverse advanced stack");
      independent.snapshot.tasks.clear();
      createUndo.undo();
      independent.uncertain = true;
      rejects([&]() { createUndo.redo(); });
      check(!createUndo.canUndo() && !createUndo.canRedo(), "Unknown commit did not clear history");
      MemoryWorkspaceRepository movedRepository;
      CommandService moves(movedRepository, dataset, [&]() { return now++; }, uuid);
      const auto rootA = moves.execute(create(OrganizationKind::PILLAR, "A"));
      const auto rootB = moves.execute(create(OrganizationKind::PILLAR, "B"));
      const OrganizationKey rootAKey{OrganizationKind::PILLAR, entityKey(rootA.after).id};
      const OrganizationKey rootBKey{OrganizationKind::PILLAR, entityKey(rootB.after).id};
      const auto branch = moves.execute(create(OrganizationKind::PROJECT, "Branch", rootAKey));
      const OrganizationKey branchKey{OrganizationKind::PROJECT, entityKey(branch.after).id};
      const auto nested = moves.execute(create(OrganizationKind::PROJECT, "Nested", branchKey));
      const OrganizationKey nestedKey{OrganizationKind::PROJECT, entityKey(nested.after).id};
      const auto outcome = moves.execute(create(OrganizationKind::OBJECTIVE, "Flat", nestedKey));
      const OrganizationKey outcomeKey{OrganizationKind::OBJECTIVE, entityKey(outcome.after).id};
      TaskCommand ownedCapture{TaskOperation::CREATE, {}, 0, "Owned", {}};
      ownedCapture.ownerChange = {TaskOwnerKind::OBJECTIVE, outcomeKey.id};
      const auto ownedTask = moves.execute(ownedCapture);
      const auto beforeSubtree = movedRepository.snapshot;
      auto moveBranch = change(branch, OrganizationOperation::MOVE); moveBranch.parent = rootBKey;
      moveBranch.expectedWorkspace = workspaceRevisions(beforeSubtree);
      moves.execute(moveBranch);
      check(OrganizationRules(dataset, moves.read().organizations).path(outcomeKey).front() == rootBKey, "Subtree context failed");
      check(movedRepository.snapshot.tasks == beforeSubtree.tasks, "Subtree move rewrote task identity/state");
      check(movedRepository.snapshot.organizations[3] == beforeSubtree.organizations[3]
            && movedRepository.snapshot.organizations[4] == beforeSubtree.organizations[4], "Move rewrote descendant fields/revisions");
      moves.undo();
      check(OrganizationRules(dataset, moves.read().organizations).path(outcomeKey).front() == rootAKey, "Move inverse failed");
      movedRepository.failAfter = 0;
      rejects([&]() { moves.redo(); });
      check(moves.canRedo(), "Failed redo discarded history");
      movedRepository.failAfter = -1; moves.redo();
      const auto explicitArchive = moves.execute(change(outcome, OrganizationOperation::ARCHIVE));
      const auto ancestorArchive = moves.execute(change(rootB, OrganizationOperation::ARCHIVE));
      moves.execute(change(ancestorArchive, OrganizationOperation::RESTORE));
      check(OrganizationRules(dataset, moves.read().organizations).taskArchived(std::get<Task>(ownedTask.after)), "Ancestor restore cleared descendant flag");
      moves.execute(change(explicitArchive, OrganizationOperation::RESTORE));
      check(!OrganizationRules(dataset, moves.read().organizations).taskArchived(std::get<Task>(ownedTask.after)), "Explicit restore failed");
      MemoryWorkspaceRepository continuationRepository;
      continuationRepository.snapshot.schemaVersion = 4;
      CommandService continuation(continuationRepository, dataset, [&]() { return now++; }, uuid);
      TaskCommand continuationTask{TaskOperation::CREATE, {}, 0, "Preserved consumable", {}};
      const auto continuationCreated = continuation.execute(continuationTask);
      const auto continuationTaskId = std::get<Task>(continuationCreated.after).id;
      const auto startingAllocation = continuationRepository.snapshot.allocations.front();
      TaskCommand continuationComplete{TaskOperation::COMPLETE, continuationTaskId,
         std::get<Task>(continuationCreated.after).localRevision, {}, {}};
      continuationComplete.workDay = WorkDay{"2026-12-10", "UTC", now++};
      continuationComplete.allocationId = startingAllocation.id;
      continuation.execute(continuationComplete);
      continuation.undo(); continuation.redo();
      auto continuationSnapshot = continuation.read();
      const auto completedContinuationTask = std::ranges::find(continuationSnapshot.tasks,
         continuationTaskId, &Task::id);
      check(completedContinuationTask != continuationSnapshot.tasks.end()
            && completedContinuationTask->status == TaskStatus::COMPLETED,
            "Completion undo/redo did not establish the continuation checkpoint state");
      const auto reopenedContinuation = continuation.execute(TaskCommand{TaskOperation::REOPEN,
         continuationTaskId, completedContinuationTask->localRevision, {}, {}});
      const auto reopenedAllocation = std::ranges::find_if(continuationRepository.snapshot.allocations,
         [&](const Allocation &value) {
            return value.taskId == continuationTaskId && !value.deletedAt
               && value.status == AllocationStatus::UNALLOCATED;
         });
      check(std::get<Task>(reopenedContinuation.after).status == TaskStatus::ACTIVE
            && reopenedAllocation != continuationRepository.snapshot.allocations.end(),
            "Reopen did not create the active continuation state");
      const auto reopenedAllocationId = reopenedAllocation->id;
      continuation.undo(); continuation.redo();
      TaskCommand continuationRepeatable{TaskOperation::CREATE, {}, 0, "Preserved repeatable", {}};
      continuationRepeatable.typeChange = TaskType::REPEATABLE;
      const auto repeatableCreated = continuation.execute(continuationRepeatable);
      const auto repeatableId = std::get<Task>(repeatableCreated.after).id;
      const auto repeatableOngoing = std::ranges::find_if(continuationRepository.snapshot.allocations,
         [&](const Allocation &value) {
            return value.taskId == repeatableId && !value.deletedAt && isOngoing(value);
         });
      check(repeatableOngoing != continuationRepository.snapshot.allocations.end(),
            "Repeatable continuation Task has no allocation");
      continuation.execute(DoneForNowCommand{repeatableOngoing->id, repeatableOngoing->localRevision,
         {"2026-12-10", "UTC", now++}, {}});
      continuation.undo(); continuation.redo();
      continuationSnapshot = continuation.read();
      check(continuationSnapshot.tasks.size() == 2
            && std::ranges::find(continuationRepository.snapshot.allocations, reopenedAllocationId,
               &Allocation::id)->status == AllocationStatus::UNALLOCATED
            && std::ranges::any_of(continuationSnapshot.workEntries, [&](const WorkEntry &entry) {
               return entry.taskId == continuationTaskId && entry.kind == WorkKind::COMPLETION
                  && entry.allocationId == startingAllocation.id && !entry.voidedAt;
            }) && std::ranges::any_of(continuationSnapshot.workEntries, [&](const WorkEntry &entry) {
               return entry.taskId == repeatableId && entry.kind == WorkKind::CLOSURE
                  && entry.allocationId.has_value() && !entry.voidedAt;
            }), "Remaining completion/reopen/repeatable continuation did not reach its expected final state");

      std::cout << "PASS: shared typed history, lifecycle continuation, archive inheritance, mixed inverses, rollback/redo, external edits and unknown commits.\n";
      return 0;
   } catch (const std::exception &error) { std::cerr << error.what() << '\n'; return 1; }
}

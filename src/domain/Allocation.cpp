#include "Allocation.h"
#include "FractionalRank.h"

#include <stdexcept>

namespace taskcompass {

bool isOngoing(const Allocation &allocation) {
   return allocation.status == AllocationStatus::UNALLOCATED
       || allocation.status == AllocationStatus::ALLOCATED;
}

void validateAllocation(const Allocation &allocation) {
   if (!isUuid(allocation.id) || !isUuid(allocation.datasetId) || !isUuid(allocation.taskId)
       || (allocation.contextId && !isUuid(*allocation.contextId))
       || (allocation.replacesAllocationId
           && (!isUuid(*allocation.replacesAllocationId) || *allocation.replacesAllocationId == allocation.id))) {
      throw std::invalid_argument("Invalid allocation identity or relationship.");
   }
   if (allocation.priority <= 0 || !validRank(allocation.manualOrderKey)) {
      throw std::invalid_argument("Allocation priority or order key is invalid.");
   }
   if ((allocation.scheduledDate && !validWorkDate(*allocation.scheduledDate))
       || (allocation.resolvedEffectiveDate && !validWorkDate(*allocation.resolvedEffectiveDate))) {
      throw std::invalid_argument("Allocation date is invalid.");
   }
   if (allocation.status < AllocationStatus::UNALLOCATED || allocation.status > AllocationStatus::RESCHEDULED) {
      throw std::invalid_argument("Unsupported allocation status.");
   }
   if (allocation.createdAt <= 0 || allocation.updatedAt < allocation.createdAt || allocation.localRevision <= 0
       || (allocation.deletedAt && (*allocation.deletedAt < allocation.createdAt || *allocation.deletedAt > allocation.updatedAt))
       || (allocation.resolvedAt && (*allocation.resolvedAt < allocation.createdAt || *allocation.resolvedAt > allocation.updatedAt))) {
      throw std::invalid_argument("Invalid allocation timestamps or revision.");
   }

   if (isOngoing(allocation)) {
      if (allocation.resolvedAt || allocation.resolvedEffectiveDate || allocation.resolvedDateSource
          || (allocation.status == AllocationStatus::UNALLOCATED && allocation.scheduledDate)) {
         throw std::invalid_argument("Ongoing allocation has resolved fields or an invalid schedule.");
      }
      return;
   }

   if (!allocation.resolvedAt || !allocation.resolvedDateSource) {
      throw std::invalid_argument("Resolved allocation requires resolution time and date source.");
   }
   switch (*allocation.resolvedDateSource) {
      case ResolvedDateSource::EXPLICIT:
         if (!allocation.scheduledDate || allocation.resolvedEffectiveDate != allocation.scheduledDate) {
            throw std::invalid_argument("Explicit resolution must preserve its scheduled date.");
         }
         break;
      case ResolvedDateSource::IMPLICIT:
         if (allocation.scheduledDate || !allocation.resolvedEffectiveDate) {
            throw std::invalid_argument("Implicit resolution requires a frozen effective date only.");
         }
         break;
      case ResolvedDateSource::NONE:
      case ResolvedDateSource::UNKNOWN:
         if (allocation.scheduledDate || allocation.resolvedEffectiveDate) {
            throw std::invalid_argument("Unscheduled resolution cannot carry a date.");
         }
         break;
   }
}

std::optional<std::string> effectiveDate(const Allocation &allocation, const Task &task,
                                         std::size_t ongoingCount) {
   if (allocation.status == AllocationStatus::UNALLOCATED) { return {}; }
   if (allocation.status != AllocationStatus::ALLOCATED) { return allocation.resolvedEffectiveDate; }
   if (allocation.scheduledDate) { return allocation.scheduledDate; }
   if (ongoingCount != 1 || !task.dueDate || !validWorkDate(*task.dueDate)) { return {}; }
   return task.dueDate;
}

}

#pragma once

#include "Task.h"
#include "AllocationDates.h"

namespace taskcompass {

enum class ResolvedDateSource { EXPLICIT, IMPLICIT, NONE, UNKNOWN };

struct Allocation {
   std::string id;
   std::string datasetId;
   std::string taskId;
   std::optional<std::string> contextId;
   std::int64_t priority = 5;
   std::string manualOrderKey = "1";
   std::optional<std::string> scheduledDate;
   AllocationStatus status = AllocationStatus::UNALLOCATED;
   std::optional<Timestamp> resolvedAt;
   std::optional<std::string> resolvedEffectiveDate;
   std::optional<ResolvedDateSource> resolvedDateSource;
   std::optional<std::string> replacesAllocationId;
   Timestamp createdAt = 0;
   Timestamp updatedAt = 0;
   std::optional<Timestamp> deletedAt;
   std::int64_t localRevision = 0;
   bool operator==(const Allocation &) const = default;
};

bool isOngoing(const Allocation &allocation);
void validateAllocation(const Allocation &allocation);
std::optional<std::string> effectiveDate(const Allocation &allocation, const Task &task,
                                         std::size_t ongoingCount);

}

// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "WorkspaceRepository.h"
#include "domain/UserPreferences.h"

#include <cstddef>
#include <optional>
#include <string>
#include <vector>

namespace taskcompass {

struct WorkloadCounts {
   std::size_t committedAllocations = 0;
   std::size_t remainingAllocations = 0;
   std::size_t committedDistinctTasks = 0;
   std::size_t remainingDistinctTasks = 0;
   std::size_t explicitAllocations = 0;
   std::size_t implicitAllocations = 0;
   std::optional<std::int64_t> capacity;
   bool overCapacity = false;
   bool operator==(const WorkloadCounts &) const = default;
};

struct ContextWorkload : WorkloadCounts {
   std::string contextId;
   bool operator==(const ContextWorkload &) const = default;
};

struct WorkloadSummary : WorkloadCounts {
   std::string planningDate;
   bool nonworkingDay = false;
   std::size_t overdueTaskCount = 0;
   std::vector<ContextWorkload> contexts;
   bool operator==(const WorkloadSummary &) const = default;
};

// Calculates a read-only projection from a consistent workspace and its
// persisted planning settings. Presentation filters and actual work history
// are intentionally not inputs to planned workload.
WorkloadSummary calculateWorkload(const WorkspaceSnapshot &workspace,
                                  const DatasetPlanning &planning,
                                  const std::string &planningDate);

}

// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "Deadline.h"

#include <cstddef>

namespace taskcompass {

enum class AllocationStatus { UNALLOCATED, ALLOCATED, SATISFIED, MISSED, CANCELLED, RESCHEDULED };

struct AllocationDates {
   AllocationStatus status;
   std::optional<CivilDate> scheduledDate;
   std::optional<CivilDate> resolvedEffectiveDate;
};

struct EffectiveSchedule {
   std::optional<CivilDate> date;
   std::optional<TimeOfDay> time;
};

EffectiveSchedule effectiveSchedule(const AllocationDates &allocation, std::size_t ongoingCount,
                                    const std::optional<ResolvedDeadline> &deadline);

}

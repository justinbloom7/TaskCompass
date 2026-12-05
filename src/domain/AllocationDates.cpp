// SPDX-License-Identifier: GPL-3.0-or-later
#include "AllocationDates.h"

#include <stdexcept>

namespace taskcompass {

EffectiveSchedule effectiveSchedule(const AllocationDates &allocation, std::size_t ongoingCount,
                                    const std::optional<ResolvedDeadline> &deadline) {
   if ((allocation.scheduledDate && !validCivilDate(*allocation.scheduledDate))
       || (allocation.resolvedEffectiveDate && !validCivilDate(*allocation.resolvedEffectiveDate))) {
      throw std::invalid_argument("Invalid allocation date.");
   }
   auto date = allocation.resolvedEffectiveDate;
   switch (allocation.status) {
      case AllocationStatus::UNALLOCATED:
         if (allocation.scheduledDate || date) {
            throw std::invalid_argument("An Unallocated commitment cannot carry a planning date.");
         }
         break;
      case AllocationStatus::ALLOCATED:
         if (date) {
            throw std::invalid_argument("An ongoing commitment cannot carry a resolved planning date.");
         }
         date = allocation.scheduledDate;
         if (!date) {
            if (ongoingCount != 1 || !deadline) {
               throw std::invalid_argument("Implicit scheduling requires one ongoing commitment and a deadline.");
            }
            date = deadline->displayedDate;
         }
         break;
      case AllocationStatus::SATISFIED:
      case AllocationStatus::MISSED:
      case AllocationStatus::CANCELLED:
      case AllocationStatus::RESCHEDULED:
         break;
      default:
         throw std::invalid_argument("Unknown allocation status.");
   }
   return {date, date && deadline && date == deadline->displayedDate ? deadline->displayedTime : std::nullopt};
}

}

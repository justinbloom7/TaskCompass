// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "domain/Allocation.h"
#include "DailyWork.h"

namespace taskcompass {

enum class AllocationOperation { SCHEDULE, EDIT, UNALLOCATE, CANCEL, RESCHEDULE, DONE_FOR_NOW };

struct AllocationCommand {
   AllocationOperation operation = AllocationOperation::SCHEDULE;
   std::string allocationId;
   std::int64_t expectedRevision = 0;
   std::optional<std::string> scheduledDate;
   std::optional<std::optional<std::string>> contextChange = {};
   std::optional<std::int64_t> priority = {};
   std::optional<std::string> manualOrderKey = {};
};

struct DoneForNowCommand {
   std::string allocationId;
   std::int64_t expectedRevision = 0;
   WorkDay day;
   std::optional<std::string> note = {};
};

}

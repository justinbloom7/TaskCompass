// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "domain/Allocation.h"
#include "DailyWork.h"

namespace taskcompass {

enum class AllocationOperation { CREATE, SCHEDULE, EDIT, UNALLOCATE, CANCEL, RESCHEDULE, DONE_FOR_NOW };

struct AllocationCommand {
   AllocationOperation operation = AllocationOperation::SCHEDULE;
   std::string allocationId;
   std::int64_t expectedRevision = 0;
   std::optional<std::string> scheduledDate;
   std::optional<std::optional<std::string>> contextChange = {};
   std::optional<std::int64_t> priority = {};
   std::optional<std::string> manualOrderKey = {};
   std::string taskId;
   std::int64_t expectedTaskRevision = 0;
};

struct DoneForNowCommand {
   std::string allocationId;
   std::int64_t expectedRevision = 0;
   WorkDay day;
   std::optional<std::string> note = {};
};

}

// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "domain/Allocation.h"

namespace taskcompass {

enum class AllocationOperation { SCHEDULE, EDIT, UNALLOCATE, CANCEL };

struct AllocationCommand {
   AllocationOperation operation = AllocationOperation::SCHEDULE;
   std::string allocationId;
   std::int64_t expectedRevision = 0;
   std::optional<std::string> scheduledDate;
   std::optional<std::optional<std::string>> contextChange = {};
   std::optional<std::int64_t> priority = {};
   std::optional<std::string> manualOrderKey = {};
};

}

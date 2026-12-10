// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "Calendar.h"

#include <cstddef>
#include <string>

namespace taskcompass {

enum class DueTimeMode { FLOATING, FIXED };

struct Deadline {
   std::optional<CivilDate> dueDate;
   std::optional<TimeOfDay> dueTime;
   std::optional<DueTimeMode> dueTimeMode;
   std::optional<std::string> dueTimeZone;
   bool operator==(const Deadline &) const = default;
};

struct ResolvedDeadline {
   CivilDate displayedDate;
   std::optional<TimeOfDay> displayedTime;
   CalendarInstant dueAt;

   bool overdueAt(CalendarInstant instant, bool completed) const;
};

void validateDeadline(const Deadline &deadline);
TimeOfDay parseTimeOfDay(std::string_view value);
std::string formatTimeOfDay(TimeOfDay value);
Deadline fixedDeadline(const TimeZoneRules &rules, std::string_view zone, CivilDateTime local,
                       std::optional<std::size_t> occurrence = {});
std::optional<ResolvedDeadline> resolveDeadline(const TimeZoneRules &rules, std::string_view calendarZone,
                                                const Deadline &deadline);

}

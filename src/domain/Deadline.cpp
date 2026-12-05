// SPDX-License-Identifier: GPL-3.0-or-later
#include "Deadline.h"

#include <stdexcept>

namespace taskcompass {

void validateDeadline(const Deadline &deadline) {
   const auto &[date, time, mode, zone] = deadline;
   const bool timed = time && validTimeOfDay(*time);
   const bool validFields = (!time && !mode && !zone)
      || (timed && date && mode == DueTimeMode::FLOATING && !zone)
      || (timed && date && mode == DueTimeMode::FIXED && zone && validIanaZoneName(*zone));
   if (!validFields || (date && !validCivilDate(*date))) {
      throw std::invalid_argument("Invalid deadline date, time, mode or zone combination.");
   }
}

Deadline fixedDeadline(const TimeZoneRules &rules, std::string_view zone, CivilDateTime local,
                       std::optional<std::size_t> occurrence) {
   if (!validCivilDate(local.date) || !validTimeOfDay(local.time)) {
      throw std::invalid_argument("Invalid local deadline date or time.");
   }
   const auto result = resolveLocalTime(rules, zone, local);
   if (result.occurrences.empty()) {
      throw std::invalid_argument("This local time does not exist in the selected time zone.");
   }
   if (result.occurrences.size() > 1 && !occurrence) {
      throw std::invalid_argument("This local time occurs more than once. Select an occurrence.");
   }
   const auto index = occurrence.value_or(0);
   if (index >= result.occurrences.size()) {
      throw std::invalid_argument("The selected local time occurrence is unavailable.");
   }
   const auto utc = splitUtc(result.occurrences[index]);
   Deadline deadline{utc.date, utc.time, DueTimeMode::FIXED, std::string(zone)};
   validateDeadline(deadline);
   return deadline;
}

std::optional<ResolvedDeadline> resolveDeadline(const TimeZoneRules &rules, std::string_view calendarZone,
                                                const Deadline &deadline) {
   validateDeadline(deadline);
   const auto &[date, time, mode, zone] = deadline;
   if (!date) { return {}; }
   if (!time) {
      const CivilDate next{std::chrono::sys_days{*date} + std::chrono::days{1}};
      return ResolvedDeadline{*date, {}, startOfCalendarDay(rules, calendarZone, next)};
   }
   if (mode == DueTimeMode::FIXED) {
      const auto instant = joinUtc({*date, *time});
      const auto displayed = civilAt(rules, calendarZone, instant);
      return ResolvedDeadline{displayed.date, displayed.time, instant};
   }
   const auto local = resolveLocalTime(rules, calendarZone, {*date, *time});
   const auto instant = local.occurrences.empty() ? *local.firstAfterGap : local.occurrences.front();
   return ResolvedDeadline{*date, *time, instant};
}

bool ResolvedDeadline::overdueAt(CalendarInstant instant, bool completed) const {
   return !completed && instant >= dueAt;
}

}

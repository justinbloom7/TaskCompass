// SPDX-License-Identifier: GPL-3.0-or-later
#include "Deadline.h"

#include <stdexcept>
#include <charconv>

namespace taskcompass {
namespace {
TimeOfDay minutePrecision(TimeOfDay value) {
   return std::chrono::floor<std::chrono::minutes>(value);
}
CalendarInstant minutePrecision(CalendarInstant value) {
   return std::chrono::floor<std::chrono::minutes>(value);
}
}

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

TimeOfDay parseTimeOfDay(std::string_view value) {
   if (value.size() != 8 && (value.size() < 10 || value.size() > 15)) {
      throw std::invalid_argument("Invalid deadline time.");
   }
   if (value[2] != ':' || value[5] != ':' || (value.size() > 8 && value[8] != '.')) {
      throw std::invalid_argument("Invalid deadline time.");
   }
   const auto number = [&](std::size_t offset, std::size_t length) {
      int result = -1;
      const auto parsed = std::from_chars(value.data() + offset, value.data() + offset + length, result);
      if (parsed.ec != std::errc{} || parsed.ptr != value.data() + offset + length || result < 0) {
         throw std::invalid_argument("Invalid deadline time.");
      }
      return result;
   };
   const int hour = number(0, 2), minute = number(3, 2), second = number(6, 2);
   int millis = 0;
   if (value.size() > 8) {
      const auto fraction = value.substr(9);
      if (fraction.empty() || fraction.size() > 6) { throw std::invalid_argument("Invalid deadline fraction."); }
      int parsedFraction = 0;
      const auto parsed = std::from_chars(fraction.data(), fraction.data() + fraction.size(), parsedFraction);
      if (parsed.ec != std::errc{} || parsed.ptr != fraction.data() + fraction.size()) {
         throw std::invalid_argument("Invalid deadline fraction.");
      }
      int scale = 1;
      for (std::size_t index = 3; index < fraction.size(); ++index) { scale *= 10; }
      if (fraction.size() > 3 && parsedFraction % scale != 0) {
         throw std::invalid_argument("Deadline precision exceeds milliseconds.");
      }
      millis = fraction.size() <= 3
         ? parsedFraction * (fraction.size() == 1 ? 100 : fraction.size() == 2 ? 10 : 1)
         : parsedFraction / scale;
   }
   const TimeOfDay result = std::chrono::hours{hour} + std::chrono::minutes{minute}
      + std::chrono::seconds{second} + std::chrono::milliseconds{millis};
   if (hour > 23 || minute > 59 || second > 59 || !validTimeOfDay(result)) {
      throw std::invalid_argument("Deadline time is outside the supported day.");
   }
   return result;
}

std::string formatTimeOfDay(TimeOfDay value) {
   if (!validTimeOfDay(value)) { throw std::invalid_argument("Deadline time is outside the supported day."); }
   const auto total = value.count();
   const auto two = [](long number) { return (number < 10 ? "0" : "") + std::to_string(number); };
   const auto hours = total / 3600000;
   const auto minutes = (total / 60000) % 60;
   const auto seconds = (total / 1000) % 60;
   const auto millis = total % 1000;
   return two(hours) + ":" + two(minutes) + ":" + two(seconds) + "."
      + (millis < 100 ? (millis < 10 ? "00" : "0") : "") + std::to_string(millis);
}

Deadline fixedDeadline(const TimeZoneRules &rules, std::string_view zone, CivilDateTime local,
                       std::optional<std::size_t> occurrence) {
   local.time = minutePrecision(local.time);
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
      auto displayed = civilAt(rules, calendarZone, instant);
      displayed.time = minutePrecision(displayed.time);
      return ResolvedDeadline{displayed.date, displayed.time, minutePrecision(instant)};
   }
   const auto displayedTime = minutePrecision(*time);
   const auto local = resolveLocalTime(rules, calendarZone, {*date, displayedTime});
   const auto instant = local.occurrences.empty() ? *local.firstAfterGap : local.occurrences.front();
   return ResolvedDeadline{*date, displayedTime, minutePrecision(instant)};
}

bool ResolvedDeadline::overdueAt(CalendarInstant instant, bool completed) const {
   return !completed && instant >= dueAt;
}

}

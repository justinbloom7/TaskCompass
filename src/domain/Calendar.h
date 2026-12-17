// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <chrono>
#include <optional>
#include <string_view>
#include <vector>

namespace taskcompass {

using CivilDate = std::chrono::year_month_day;
using TimeOfDay = std::chrono::milliseconds;
using CalendarInstant = std::chrono::sys_time<TimeOfDay>;

struct CivilDateTime {
   CivilDate date;
   TimeOfDay time;
   bool operator==(const CivilDateTime &) const = default;
};

struct DateRange {
   std::chrono::sys_days begin;
   std::chrono::sys_days end;
   bool contains(CivilDate date) const;
   bool operator==(const DateRange &) const = default;
};

struct ZoneOffset {
   std::chrono::seconds total;
   std::chrono::seconds daylight;
   bool daylightSaving = false;
};

struct ZoneTransition {
   CalendarInstant instant;
   ZoneOffset offsetAfter;
};

class TimeZoneRules {
public:
   virtual ~TimeZoneRules() = default;
   virtual ZoneOffset offsetAt(std::string_view zone, CalendarInstant instant) const = 0;
   // Ordered transitions in (from, to]. Offsets take effect at the transition.
   virtual std::vector<ZoneTransition> transitions(std::string_view zone, CalendarInstant from,
                                                   CalendarInstant to) const = 0;
};

struct LocalTimeResolution {
   std::vector<CalendarInstant> occurrences;
   std::optional<CalendarInstant> firstAfterGap;
};

struct RelativeDays {
   CivilDate yesterday;
   CivilDate today;
   CivilDate tomorrow;
};

bool validCivilDate(CivilDate date);
bool validTimeOfDay(TimeOfDay time);
bool validIanaZoneName(std::string_view zone);
CivilDateTime splitUtc(CalendarInstant instant);
CalendarInstant joinUtc(CivilDateTime value);
CivilDateTime civilAt(const TimeZoneRules &rules, std::string_view zone, CalendarInstant instant);
LocalTimeResolution resolveLocalTime(const TimeZoneRules &rules, std::string_view zone, CivilDateTime local);
CalendarInstant startOfCalendarDay(const TimeZoneRules &rules, std::string_view zone, CivilDate date);
RelativeDays relativeDays(const TimeZoneRules &rules, std::string_view zone, CalendarInstant now);
DateRange inclusiveDateRange(CivilDate first, CivilDate last);
DateRange calendarWeek(CivilDate date, std::chrono::weekday firstDay = std::chrono::Sunday);
DateRange calendarMonth(CivilDate date);

inline constexpr unsigned DEFAULT_WORKING_DAYS = 0b0011111;
bool isWorkingDay(CivilDate date, unsigned workingDays = DEFAULT_WORKING_DAYS);
bool isWeekend(CivilDate date);

}

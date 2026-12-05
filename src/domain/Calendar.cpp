// SPDX-License-Identifier: GPL-3.0-or-later
#include "Calendar.h"

#include <algorithm>
#include <stdexcept>

namespace taskcompass {
using namespace std::chrono;

namespace {

// Covers the UTC candidates on both sides of all IANA civil offsets, including
// jumps over an entire date. Also bounds arithmetic on untrusted inputs.
constexpr auto OFFSET_WINDOW = days{2};
constexpr auto FIRST_DATE = sys_days{year{1000}/January/1};
constexpr auto END_DATE = sys_days{year{10000}/January/1};

void requireDate(CivilDate date) {
   if (!validCivilDate(date)) {
      throw std::invalid_argument("Calendar date is outside the supported civil range.");
   }
}

void requireZone(std::string_view zone) {
   if (!validIanaZoneName(zone)) {
      throw std::invalid_argument("Invalid IANA time-zone identifier.");
   }
}

seconds checkedOffset(ZoneOffset offset) {
   if (offset.total <= -OFFSET_WINDOW || offset.total >= OFFSET_WINDOW) {
      throw std::runtime_error("Time-zone offset is outside the supported range.");
   }
   return offset.total;
}

}

bool validCivilDate(CivilDate date) {
   return date.ok() && date.year() >= year{1000} && date.year() <= year{9999};
}

bool validTimeOfDay(TimeOfDay time) {
   return time >= TimeOfDay::zero() && time < days{1};
}

bool validIanaZoneName(std::string_view zone) {
   if (zone.empty() || zone.size() > 255 || zone.starts_with('/') || zone.ends_with('/')
       || zone.starts_with("UTC+") || zone.starts_with("UTC-")
       || zone.find("//") != std::string_view::npos) {
      return false;
   }
   return std::ranges::all_of(zone, [](char character) {
      return (character >= 'a' && character <= 'z') || (character >= 'A' && character <= 'Z')
          || (character >= '0' && character <= '9') || character == '/' || character == '_'
          || character == '+' || character == '-';
   });
}

CivilDateTime splitUtc(CalendarInstant instant) {
   if (instant < FIRST_DATE - OFFSET_WINDOW || instant >= END_DATE + OFFSET_WINDOW) {
      throw std::out_of_range("Calendar instant is outside the supported range.");
   }
   const auto date = floor<days>(instant);
   return {CivilDate{date}, instant - date};
}

CalendarInstant joinUtc(CivilDateTime value) {
   // Allow adjacent years for boundary and zone arithmetic around stored dates.
   if (!value.date.ok() || value.date.year() < year{999} || value.date.year() > year{10000}
       || !validTimeOfDay(value.time)) {
      throw std::invalid_argument("Invalid civil date or time.");
   }
   const CalendarInstant instant = sys_days{value.date} + value.time;
   static_cast<void>(splitUtc(instant));
   return instant;
}

CivilDateTime civilAt(const TimeZoneRules &rules, std::string_view zone, CalendarInstant instant) {
   requireZone(zone);
   static_cast<void>(splitUtc(instant));
   return splitUtc(instant + checkedOffset(rules.offsetAt(zone, instant)));
}

LocalTimeResolution resolveLocalTime(const TimeZoneRules &rules, std::string_view zone, CivilDateTime local) {
   requireZone(zone);
   const auto wall = joinUtc(local);
   const auto from = wall - OFFSET_WINDOW;
   const auto to = wall + OFFSET_WINDOW;
   auto offset = checkedOffset(rules.offsetAt(zone, from));
   auto begin = from;
   LocalTimeResolution result;
   for (const auto &transition : rules.transitions(zone, from, to)) {
      if (transition.instant <= begin || transition.instant > to) {
         throw std::runtime_error("Invalid time-zone transition sequence.");
      }
      const auto candidate = wall - offset;
      if (candidate >= begin && candidate < transition.instant) {
         result.occurrences.push_back(candidate);
      }
      const auto nextOffset = checkedOffset(transition.offsetAfter);
      if (!result.firstAfterGap && wall >= transition.instant + offset
          && wall < transition.instant + nextOffset) {
         result.firstAfterGap = transition.instant;
      }
      begin = transition.instant;
      offset = nextOffset;
   }
   const auto candidate = wall - offset;
   if (candidate >= begin && candidate <= to) {
      result.occurrences.push_back(candidate);
   }
   if (!result.occurrences.empty()) {
      result.firstAfterGap.reset();
   } else if (!result.firstAfterGap) {
      throw std::runtime_error("Time-zone rules cannot resolve the local time.");
   }
   return result;
}

CalendarInstant startOfCalendarDay(const TimeZoneRules &rules, std::string_view zone, CivilDate date) {
   const auto resolution = resolveLocalTime(rules, zone, {date, TimeOfDay::zero()});
   return resolution.occurrences.empty() ? *resolution.firstAfterGap : resolution.occurrences.front();
}

RelativeDays relativeDays(const TimeZoneRules &rules, std::string_view zone, CalendarInstant now) {
   const auto today = civilAt(rules, zone, now).date;
   requireDate(today);
   const auto day = sys_days{today};
   return {CivilDate{day - days{1}}, today, CivilDate{day + days{1}}};
}

bool DateRange::contains(CivilDate date) const {
   if (!validCivilDate(date)) { return false; }
   const auto day = sys_days{date};
   return day >= begin && day < end;
}

DateRange inclusiveDateRange(CivilDate first, CivilDate last) {
   requireDate(first);
   requireDate(last);
   if (first > last) { throw std::invalid_argument("Date range begins after its end."); }
   return {sys_days{first}, sys_days{last} + days{1}};
}

DateRange calendarWeek(CivilDate date, weekday firstDay) {
   requireDate(date);
   if (!firstDay.ok()) { throw std::invalid_argument("Invalid first day of week."); }
   const auto day = sys_days{date};
   const auto first = day - (weekday{day} - firstDay);
   return {first, first + days{7}};
}

DateRange calendarMonth(CivilDate date) {
   requireDate(date);
   const auto month = date.year()/date.month();
   return {sys_days{month/1}, sys_days{(month + months{1})/1}};
}

bool isWorkingDay(CivilDate date, unsigned workingDays) {
   requireDate(date);
   if (workingDays > 0b1111111) { throw std::invalid_argument("Invalid working-day mask."); }
   const auto index = weekday{sys_days{date}} - Monday;
   return (workingDays & (1u << index.count())) != 0;
}

bool isWeekend(CivilDate date) {
   requireDate(date);
   const weekday day{sys_days{date}};
   return day == Saturday || day == Sunday;
}

}

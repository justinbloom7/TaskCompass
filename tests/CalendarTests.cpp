// SPDX-License-Identifier: GPL-3.0-or-later
#include "domain/AllocationDates.h"

#include <iostream>
#include <source_location>
#include <stdexcept>

namespace {
using namespace taskcompass;
using namespace std::chrono;
using namespace std::chrono_literals;

void require(bool valid, std::source_location location = std::source_location::current()) {
   if (!valid) {
      throw std::runtime_error("Calendar expectation failed at line " + std::to_string(location.line()));
   }
}

template<class Action>
void rejects(Action action, std::source_location location = std::source_location::current()) {
   try {
      action();
   } catch (const std::invalid_argument &) {
      return;
   }
   require(false, location);
}

class FixtureRules final : public TimeZoneRules {
public:
   ZoneOffset offsetAt(std::string_view zone, CalendarInstant instant) const override {
      if (zone == "UTC") { return {0s, 0s}; }
      if (zone == "Test/East") { return {5h + 45min, 0s}; }
      if (zone == "Test/West") { return {-5h, 0s}; }
      if (zone == "Test/Seasonal") {
         return instant >= SPRING.instant && instant < FALL.instant ? SPRING.offsetAfter : FALL.offsetAfter;
      }
      throw std::invalid_argument("Unknown fixture zone.");
   }

   std::vector<ZoneTransition> transitions(std::string_view zone, CalendarInstant from,
                                           CalendarInstant to) const override {
      std::vector<ZoneTransition> result;
      if (zone == "Test/Seasonal") {
         for (const auto &transition : {SPRING, FALL}) {
            if (transition.instant > from && transition.instant <= to) { result.push_back(transition); }
         }
      }
      return result;
   }

private:
   const ZoneTransition SPRING{joinUtc({2024y/March/31, 0ms}), {30min, 30min}};
   const ZoneTransition FALL{joinUtc({2024y/October/27, 0ms}), {0s, 0s}};
};

void calendarPeriods(const FixtureRules &rules) {
   const auto now = joinUtc({2024y/February/29, 23h + 30min});
   auto relative = relativeDays(rules, "UTC", now);
   require(relative.yesterday == 2024y/February/28 && relative.today == 2024y/February/29
           && relative.tomorrow == 2024y/March/1);
   relative = relativeDays(rules, "Test/East", now);
   require(relative.yesterday == 2024y/February/29 && relative.today == 2024y/March/1
           && relative.tomorrow == 2024y/March/2);
   const auto resume = joinUtc({2025y/January/1, 0ms});
   require(relativeDays(rules, "UTC", resume - 1ms).today == 2024y/December/31);
   require(relativeDays(rules, "UTC", resume).today == 2025y/January/1);

   const CivilDate monday = 2024y/January/1;
   for (auto index = 0u; index < 7; ++index) {
      const weekday first = Monday + days{index};
      const auto week = calendarWeek(monday, first);
      require(weekday{week.begin} == first && week.end - week.begin == days{7} && week.contains(monday));
      require(isWorkingDay(CivilDate{sys_days{monday} + days{index}}, 1u << index));
      require(!isWorkingDay(CivilDate{sys_days{monday} + days{(index + 1) % 7}}, 1u << index));
   }
   require(calendarWeek(monday).begin == sys_days{2023y/December/31});
   require(isWorkingDay(monday) && !isWorkingDay(2024y/January/6));
   require(isWeekend(2024y/January/6) && isWorkingDay(2024y/January/6, 0b0100000));
   require(!isWeekend(monday) && !isWorkingDay(monday, 0));
   rejects([&] { isWorkingDay(monday, 128); });
   rejects([&] { calendarWeek(monday, weekday{8}); });

   const auto leap = calendarMonth(2024y/February/29);
   require(leap.end - leap.begin == days{29} && !leap.contains(2024y/March/1));
   require(calendarMonth(2023y/February/1).end == sys_days{2023y/March/1});
   require(calendarMonth(2024y/December/1).end == sys_days{2025y/January/1});
   const auto range = inclusiveDateRange(2024y/February/29, 2024y/March/2);
   require(range.contains(2024y/February/29) && range.contains(2024y/March/2)
           && !range.contains(2024y/March/3) && !range.contains(2024y/February/28));
   rejects([] { inclusiveDateRange(2024y/March/2, 2024y/March/1); });
   rejects([] { inclusiveDateRange(2023y/February/29, 2023y/March/1); });
}

void deadlineStates(const FixtureRules &rules) {
   const CivilDate date = 2024y/January/1;
   require(!resolveDeadline(rules, "UTC", {}));
   const Deadline dateOnly{date, {}, {}, {}};
   const auto daily = resolveDeadline(rules, "Test/East", dateOnly).value();
   require(daily.displayedDate == date && !daily.displayedTime);
   require(daily.dueAt == joinUtc({date, 18h + 15min}));
   require(!daily.overdueAt(daily.dueAt - 1ms, false) && daily.overdueAt(daily.dueAt, false)
           && !daily.overdueAt(daily.dueAt + 1ms, true));
   const auto last = resolveDeadline(rules, "UTC", {9999y/December/31, {}, {}, {}}).value();
   require(last.dueAt == joinUtc({10000y/January/1, 0ms}));

   const Deadline floating{date, 0ms, DueTimeMode::FLOATING, {}};
   const auto east = resolveDeadline(rules, "Test/East", floating).value();
   const auto west = resolveDeadline(rules, "Test/West", floating).value();
   require(east.displayedDate == date && west.displayedDate == date);
   require(east.displayedTime == 0ms && west.displayedTime == 0ms);
   require(east.dueAt == joinUtc({2023y/December/31, 18h + 15min}));
   require(west.dueAt == joinUtc({date, 5h}));
   require(!west.overdueAt(west.dueAt - 1ms, false) && west.overdueAt(west.dueAt, false)
           && !west.overdueAt(west.dueAt, true));

   const auto fixed = fixedDeadline(rules, "Test/East", {date, 0ms});
   require(fixed == Deadline{2023y/December/31, 18h + 15min, DueTimeMode::FIXED, "Test/East"});
   const auto displayedEast = resolveDeadline(rules, "Test/East", fixed).value();
   const auto displayedWest = resolveDeadline(rules, "Test/West", fixed).value();
   require(displayedEast.displayedDate == date && displayedEast.displayedTime == 0ms);
   require(displayedWest.displayedDate == 2023y/December/31 && displayedWest.displayedTime == 13h + 15min);
   require(displayedEast.dueAt == displayedWest.dueAt && displayedEast.dueAt < daily.dueAt);
   const Deadline legacyPrecision{date, 14h + 2min + 37s + 812ms, DueTimeMode::FIXED, "UTC"};
   const auto newlyEntered = fixedDeadline(rules, "UTC", {date, 14h + 2min + 37s + 812ms});
   require(newlyEntered.dueTime == 14h + 2min);
   const auto minuteComparison = resolveDeadline(rules, "UTC", legacyPrecision).value();
   require(minuteComparison.displayedTime == 14h + 2min
           && minuteComparison.dueAt == joinUtc({date, 14h + 2min})
           && legacyPrecision.dueTime == 14h + 2min + 37s + 812ms);
   const Deadline legacyFloating{date, 14h + 2min + 37s + 812ms, DueTimeMode::FLOATING, {}};
   const auto floatingComparison = resolveDeadline(rules, "UTC", legacyFloating).value();
   require(floatingComparison.displayedTime == 14h + 2min
           && floatingComparison.dueAt == joinUtc({date, 14h + 2min})
           && legacyFloating.dueTime == 14h + 2min + 37s + 812ms);
   const Deadline imported{date, 0ms, DueTimeMode::FIXED, "Unavailable/Original"};
   require(resolveDeadline(rules, "UTC", imported)->dueAt == joinUtc({date, 0ms}));

   for (const auto &invalid : {
      Deadline{{}, 0ms, DueTimeMode::FLOATING, {}},
      Deadline{date, {}, DueTimeMode::FLOATING, {}},
      Deadline{date, 0ms, {}, {}},
      Deadline{date, 0ms, DueTimeMode::FIXED, {}},
      Deadline{date, 0ms, DueTimeMode::FLOATING, "UTC"},
      Deadline{date, {}, {}, "UTC"},
      Deadline{date, 24h, DueTimeMode::FLOATING, {}},
      Deadline{date, -1ms, DueTimeMode::FLOATING, {}},
      Deadline{date, 0ms, static_cast<DueTimeMode>(-1), {}},
      Deadline{date, 0ms, DueTimeMode::FIXED, "UTC+03"},
      Deadline{date, 0ms, DueTimeMode::FIXED, "Bad//Zone"}}) {
      rejects([&] { validateDeadline(invalid); });
   }
   rejects([&] { fixedDeadline(rules, "Missing/Zone", {date, 0ms}); });
   rejects([&] { fixedDeadline(rules, "Test/East", {1000y/January/1, 0ms}); });
   rejects([&] { resolveDeadline(rules, "Missing/Zone", floating); });
}

void fractionalTransitions(const FixtureRules &rules) {
   constexpr auto ZONE = "Test/Seasonal";
   const CivilDate spring = 2024y/March/31;
   const auto boundary = joinUtc({spring, 0ms});
   require(startOfCalendarDay(rules, ZONE, spring) == boundary);
   const Deadline gap{spring, 15min, DueTimeMode::FLOATING, {}};
   require(resolveDeadline(rules, ZONE, gap)->dueAt == boundary);
   require(resolveDeadline(rules, ZONE, gap)->displayedTime == 15min);
   rejects([&] { fixedDeadline(rules, ZONE, {spring, 15min}); });

   const CivilDate fall = 2024y/October/27;
   const auto first = joinUtc({2024y/October/26, 23h + 45min});
   const auto second = joinUtc({fall, 15min});
   const CivilDateTime wall{fall, 15min};
   const auto fold = resolveLocalTime(rules, ZONE, wall);
   require((fold.occurrences == std::vector{first, second}));
   require(resolveDeadline(rules, ZONE, {fall, wall.time, DueTimeMode::FLOATING, {}})->dueAt == first);
   rejects([&] { fixedDeadline(rules, ZONE, wall); });
}

void planningDates(const FixtureRules &rules) {
   const CivilDate date = 2024y/July/1;
   const Deadline fixed{date, 2h, DueTimeMode::FIXED, "UTC"};
   const auto utc = resolveDeadline(rules, "UTC", fixed);
   const auto west = resolveDeadline(rules, "Test/West", fixed);
   const AllocationDates implicit{AllocationStatus::ALLOCATED, {}, {}};
   require(effectiveSchedule(implicit, 1, utc).date == date);
   require(effectiveSchedule(implicit, 1, utc).time == 2h);
   require(effectiveSchedule(implicit, 1, west).date == 2024y/June/30);
   require(effectiveSchedule(implicit, 1, west).time == 21h);
   rejects([&] { effectiveSchedule(implicit, 2, utc); });
   rejects([&] { effectiveSchedule(implicit, 1, {}); });
   const auto dateOnly = resolveDeadline(rules, "UTC", {date, {}, {}, {}});
   require(effectiveSchedule(implicit, 1, dateOnly).date == date
           && !effectiveSchedule(implicit, 1, dateOnly).time);

   const AllocationDates explicitDate{AllocationStatus::ALLOCATED, date, {}};
   require(effectiveSchedule(explicitDate, 2, utc).time == 2h);
   require(effectiveSchedule(explicitDate, 2, west).date == date);
   require(!effectiveSchedule(explicitDate, 2, west).time);
   require(effectiveSchedule(explicitDate, 2, {}).date == date);

   const AllocationDates unallocated{AllocationStatus::UNALLOCATED, {}, {}};
   require(!effectiveSchedule(unallocated, 1, utc).date && !effectiveSchedule(unallocated, 1, utc).time);
   rejects([&] { effectiveSchedule({AllocationStatus::UNALLOCATED, date, {}}, 1, utc); });

   for (auto status : {AllocationStatus::SATISFIED, AllocationStatus::MISSED,
                       AllocationStatus::CANCELLED, AllocationStatus::RESCHEDULED}) {
      const AllocationDates resolved{status, date, 2024y/June/30};
      require(effectiveSchedule(resolved, 2, utc).date == 2024y/June/30);
      require(!effectiveSchedule(resolved, 2, utc).time);
      require(effectiveSchedule(resolved, 2, west).time == 21h);
      const AllocationDates unknown{status, date, {}};
      require(!effectiveSchedule(unknown, 0, utc).date);
   }
}

}

int main() {
   try {
      const FixtureRules rules;
      calendarPeriods(rules);
      deadlineStates(rules);
      fractionalTransitions(rules);
      planningDates(rules);
   } catch (const std::exception &error) {
      std::cerr << error.what() << '\n';
      return 1;
   }
}

// SPDX-License-Identifier: GPL-3.0-or-later
#include "domain/Deadline.h"
#include "infrastructure/calendar/QtTimeZoneRules.h"

#include <iostream>
#include <source_location>
#include <stdexcept>

namespace {
using namespace taskcompass;
using namespace std::chrono;
using namespace std::chrono_literals;

void require(bool valid, std::source_location location = std::source_location::current()) {
   if (!valid) {
      throw std::runtime_error("Native time-zone expectation failed at line " + std::to_string(location.line()));
   }
}

template<class Action>
void rejects(Action action, std::string_view message) {
   try {
      action();
   } catch (const std::invalid_argument &error) {
      if (std::string_view(error.what()).find(message) != std::string_view::npos) { return; }
      throw;
   }
   throw std::runtime_error("Expected local time rejection: " + std::string(message));
}

void daylightTransitions(const QtTimeZoneRules &rules) {
   constexpr auto ZONE = "America/New_York";
   const CivilDate spring = 2024y/March/10;
   const auto springInstant = joinUtc({spring, 7h});
   auto gap = resolveLocalTime(rules, ZONE, {spring, 2h + 30min});
   require(gap.occurrences.empty() && gap.firstAfterGap == springInstant);
   require(resolveLocalTime(rules, ZONE, {spring, 2h}).firstAfterGap == springInstant);
   require(resolveLocalTime(rules, ZONE, {spring, 3h}).occurrences == std::vector{springInstant});
   require(civilAt(rules, ZONE, springInstant - 1ms) == CivilDateTime{spring, 2h - 1ms});
   require(rules.offsetAt(ZONE, springInstant - 1ms).daylight == 0s);
   require(rules.offsetAt(ZONE, springInstant).daylight == 1h);
   rejects([&] { fixedDeadline(rules, ZONE, {spring, 2h + 30min}); }, "does not exist");
   const Deadline floatingGap{spring, 2h + 30min, DueTimeMode::FLOATING, {}};
   auto floating = resolveDeadline(rules, ZONE, floatingGap).value();
   require(floating.displayedTime == 2h + 30min && floating.dueAt == springInstant);

   const CivilDate fall = 2024y/November/3;
   const CivilDateTime wall{fall, 1h + 30min};
   const auto first = joinUtc({fall, 5h + 30min});
   const auto second = joinUtc({fall, 6h + 30min});
   const auto fold = resolveLocalTime(rules, ZONE, wall);
   require((fold.occurrences == std::vector{first, second}) && !fold.firstAfterGap);
   rejects([&] { fixedDeadline(rules, ZONE, wall); }, "Select an occurrence");
   rejects([&] { fixedDeadline(rules, ZONE, wall, 2); }, "occurrence is unavailable");
   require(resolveDeadline(rules, "UTC", fixedDeadline(rules, ZONE, wall, 0))->dueAt == first);
   require(resolveDeadline(rules, "UTC", fixedDeadline(rules, ZONE, wall, 1))->dueAt == second);
   floating = resolveDeadline(rules, ZONE, {fall, wall.time, DueTimeMode::FLOATING, {}}).value();
   require(floating.displayedTime == wall.time && floating.dueAt == first);

   const auto edited = fixedDeadline(rules, ZONE, {2024y/January/10, 12h});
   const auto summer = fixedDeadline(rules, ZONE, {2024y/July/10, 12h});
   require(edited.dueTime == 17h && summer.dueTime == 16h);
   require(summer.dueTimeZone == ZONE);
}

void unusualBoundaries(const QtTimeZoneRules &rules) {
   const auto kathmandu = fixedDeadline(rules, "Asia/Kathmandu", {2024y/March/1, 0ms});
   require(kathmandu.dueDate == 2024y/February/29 && kathmandu.dueTime == 18h + 15min);
   require(resolveDeadline(rules, "Asia/Kathmandu", kathmandu)->displayedTime == 0ms);

   constexpr auto APIA = "Pacific/Apia";
   const auto afterSkip = joinUtc({2011y/December/30, 10h});
   require(startOfCalendarDay(rules, APIA, 2011y/December/30) == afterSkip);
   require(startOfCalendarDay(rules, APIA, 2011y/December/31) == afterSkip);
   require(civilAt(rules, APIA, afterSkip).date == 2011y/December/31);
   require(resolveDeadline(rules, APIA, {2011y/December/29, {}, {}, {}})->dueAt == afterSkip);
   rejects([&] { fixedDeadline(rules, APIA, {2011y/December/30, 12h}); }, "does not exist");

   constexpr auto HAVANA = "America/Havana";
   const CivilDate gapDate = 2024y/March/10;
   const auto gap = resolveLocalTime(rules, HAVANA, {gapDate, 0ms});
   require(gap.occurrences.empty() && gap.firstAfterGap == joinUtc({gapDate, 5h}));
   require(resolveDeadline(rules, HAVANA, {2024y/March/9, {}, {}, {}})->dueAt == gap.firstAfterGap);
   const CivilDate foldDate = 2024y/November/3;
   const auto fold = resolveLocalTime(rules, HAVANA, {foldDate, 0ms});
   require(fold.occurrences.size() == 2 && fold.occurrences.front() == joinUtc({foldDate, 4h}));
   require(startOfCalendarDay(rules, HAVANA, foldDate) == fold.occurrences.front());

   rejects([&] { fixedDeadline(rules, "Invalid/Zone", {gapDate, 0ms}); }, "unavailable");
   rejects([&] { fixedDeadline(rules, "UTC+03", {gapDate, 0ms}); }, "Invalid IANA");
   require(startOfCalendarDay(rules, "UTC", gapDate) == joinUtc({gapDate, 0ms}));
}

}

int main() {
   try {
      const QtTimeZoneRules rules;
      daylightTransitions(rules);
      unusualBoundaries(rules);
   } catch (const std::exception &error) {
      std::cerr << error.what() << '\n';
      return 1;
   }
}

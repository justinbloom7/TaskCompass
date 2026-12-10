#include "Task.h"
#include "Calendar.h"
#include "FractionalRank.h"

#include <algorithm>
#include <charconv>
#include <chrono>
#include <stdexcept>

namespace taskcompass {
namespace {
bool validUtf8(const std::string &value) {
   std::size_t index = 0;
   while (index < value.size()) {
      const auto first = static_cast<unsigned char>(value[index++]);
      if (first < 0x80) {
         continue;
      }
      int remaining = 0;
      std::uint32_t code = 0;
      std::uint32_t minimum = 0;
      if (first >= 0xc2 && first <= 0xdf) {
         remaining = 1; code = first & 0x1f; minimum = 0x80;
      } else if (first >= 0xe0 && first <= 0xef) {
         remaining = 2; code = first & 0x0f; minimum = 0x800;
      } else if (first >= 0xf0 && first <= 0xf4) {
         remaining = 3; code = first & 0x07; minimum = 0x10000;
      } else {
         return false;
      }
      for (int offset = 0; offset < remaining; ++offset) {
         if (index == value.size()) {
            return false;
         }
         const auto next = static_cast<unsigned char>(value[index++]);
         if ((next & 0xc0) != 0x80) {
            return false;
         }
         code = (code << 6) | (next & 0x3f);
      }
      if (code < minimum || code > 0x10ffff || (code >= 0xd800 && code <= 0xdfff)) {
         return false;
      }
   }
   return true;
}
}

bool isUuid(const std::string &value) {
   if (value.size() != 36) {
      return false;
   }
   for (std::size_t index = 0; index < value.size(); ++index) {
      const char character = value[index];
      if (index == 8 || index == 13 || index == 18 || index == 23) {
         if (character != '-') {
            return false;
         }
      } else if (!(character >= '0' && character <= '9') && !(character >= 'a' && character <= 'f')) {
         return false;
      }
   }
   return true;
}

std::string normalizeTitle(const std::string &title) {
   constexpr auto WHITESPACE = " \t\r\n\f\v";
   const auto first = title.find_first_not_of(WHITESPACE);
   if (first == std::string::npos) {
      throw std::invalid_argument("A task title is required.");
   }
   const auto result = title.substr(first, title.find_last_not_of(WHITESPACE) - first + 1);
   // A byte limit keeps validation portable without a Unicode library in the core.
   if (!validUtf8(result) || result.size() > 1024 || result.find('\0') != std::string::npos) {
      throw std::invalid_argument("Title must contain valid UTF-8, at most 1024 bytes and no NUL characters.");
   }
   return result;
}

std::optional<std::int64_t> parseTaskPriority(std::string_view input) {
   if (input.empty()) { return {}; }
   std::int64_t priority = 0;
   const auto end = input.data() + input.size();
   const auto result = std::from_chars(input.data(), end, priority);
   if (result.ec != std::errc{} || result.ptr != end || priority <= 0) { return {}; }
   return priority;
}

void validateTaskNote(const std::optional<std::string> &note) {
   if (note && (!validUtf8(*note) || note->size() > 65535 || note->find('\0') != std::string::npos)) {
      throw std::invalid_argument("Notes must contain at most 65535 UTF-8 bytes and no NUL characters.");
   }
}

static int digits(std::string_view part) {
   int number = 0;
   const auto parsed = std::from_chars(part.data(), part.data() + part.size(), number);
   return parsed.ec == std::errc{} && parsed.ptr == part.data() + part.size() ? number : -1;
}

bool validWorkDate(std::string_view date) {
   using namespace std::chrono;
   if (date.size() != 10 || date[4] != '-' || date[7] != '-') { return false; }
   for (std::size_t i = 0; i < date.size(); ++i) {
      if (i != 4 && i != 7 && (date[i] < '0' || date[i] > '9')) { return false; }
   }
   const auto yyyy = digits(date.substr(0, 4));
   return validCivilDate(year_month_day(year(yyyy), month(digits(date.substr(5, 2))), day(digits(date.substr(8, 2)))));
}

CivilDate parseWorkDate(std::string_view date) {
   if (!validWorkDate(date)) { throw std::invalid_argument("Invalid task date."); }
   using namespace std::chrono;
   return year(digits(date.substr(0, 4))) / month(digits(date.substr(5, 2))) / day(digits(date.substr(8, 2)));
}

std::string formatWorkDate(CivilDate date) {
   if (!validCivilDate(date)) { throw std::invalid_argument("Invalid task date."); }
   const auto two = [](unsigned value) { return (value < 10 ? "0" : "") + std::to_string(value); };
   const auto yearValue = int(date.year());
   return std::to_string(yearValue) + "-" + two(unsigned(date.month())) + "-" + two(unsigned(date.day()));
}

std::string nextDailyDate(std::string_view date) {
   using namespace std::chrono;
   if (!validWorkDate(date) || date == "9999-12-31") {
      throw std::invalid_argument("No supported next calendar date.");
   }
   const auto current = year(digits(date.substr(0, 4))) / digits(date.substr(5, 2)) / digits(date.substr(8, 2));
   const year_month_day next{sys_days(current) + days(1)};
   const auto two = [](unsigned n) { return (n < 10 ? "0" : "") + std::to_string(n); };
   return std::to_string(int(next.year())) + "-" + two(unsigned(next.month())) + "-" + two(unsigned(next.day()));
}

void validateTask(const Task &task) {
   if ((task.type != TaskType::CONSUMABLE && task.type != TaskType::REPEATABLE)
       || (task.type == TaskType::REPEATABLE && task.status != TaskStatus::ACTIVE)) {
      throw std::invalid_argument("Repeatable tasks must remain active.");
   }
   if (task.dueDate && !validWorkDate(*task.dueDate)) {
      throw std::invalid_argument("Invalid task due date.");
   }
   Deadline deadline;
   if (task.dueDate) { deadline.dueDate = parseWorkDate(*task.dueDate); }
   if (task.dueTime) { deadline.dueTime = parseTimeOfDay(*task.dueTime); }
   deadline.dueTimeMode = task.dueTimeMode;
   deadline.dueTimeZone = task.dueTimeZone;
   validateDeadline(deadline);
   validateTaskOwner(task.owner);
   if (task.priority <= 0 || !validRank(task.manualOrderKey)) { throw std::invalid_argument("Invalid task priority or rank."); }
   if (!isUuid(task.id) || !isUuid(task.datasetId)) {
      throw std::invalid_argument("Invalid canonical task or dataset UUID.");
   }
   if (normalizeTitle(task.title) != task.title) {
      throw std::invalid_argument("Title must be trimmed.");
   }
   validateTaskNote(task.notes);
   if (task.status != TaskStatus::ACTIVE && task.status != TaskStatus::COMPLETED) {
      throw std::invalid_argument("Unsupported task status.");
   }
   if ((task.status == TaskStatus::COMPLETED) != task.completedAt.has_value()) {
      throw std::invalid_argument("Completion timestamp must agree with task status.");
   }
   if (task.createdAt <= 0 || task.updatedAt < task.createdAt || task.localRevision < 1
       || (task.completedAt && (*task.completedAt < task.createdAt || *task.completedAt > task.updatedAt))
       || (task.deletedAt && (*task.deletedAt < task.createdAt || *task.deletedAt > task.updatedAt))) {
      throw std::invalid_argument("Invalid task timestamps or revision.");
   }
}

void validateTaskOwner(const TaskOwner &owner) {
   if (owner.kind == TaskOwnerKind::INDEPENDENT) {
      if (!owner.id.empty()) { throw std::invalid_argument("Independent tasks have no owner ID."); }
   } else if ((owner.kind != TaskOwnerKind::OBJECTIVE && owner.kind != TaskOwnerKind::PROJECT) || !isUuid(owner.id)) {
      throw std::invalid_argument("Task owner must be an objective or project UUID.");
   }
}

}

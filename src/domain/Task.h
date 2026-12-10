#pragma once

#include "TaskOwner.h"
#include "Deadline.h"

#include <cstdint>
#include <optional>
#include <string>
#include <string_view>

namespace taskcompass {

using Timestamp = std::int64_t; // UTC milliseconds since Unix epoch.

enum class TaskType { CONSUMABLE, REPEATABLE };

enum class TaskStatus { ACTIVE, COMPLETED };

struct Task {
   std::string id;
   std::string datasetId;
   std::string title;
   std::optional<std::string> notes;
   TaskStatus status = TaskStatus::ACTIVE;
   Timestamp createdAt = 0;
   Timestamp updatedAt = 0;
   std::optional<Timestamp> completedAt;
   std::optional<Timestamp> deletedAt;
   std::int64_t localRevision = 0;
   TaskOwner owner = {};
   std::int64_t priority = 5;
   std::string manualOrderKey = "1";
   TaskType type = TaskType::CONSUMABLE;
   std::optional<std::string> dueDate = {};
   std::optional<std::string> dueTime = {};
   std::optional<DueTimeMode> dueTimeMode = {};
   std::optional<std::string> dueTimeZone = {};
   bool operator==(const Task &) const = default;
};

bool validWorkDate(std::string_view date);
CivilDate parseWorkDate(std::string_view date);
std::string formatWorkDate(CivilDate date);
std::string nextDailyDate(std::string_view date);
bool isUuid(const std::string &value);
std::string normalizeTitle(const std::string &title);
std::optional<std::int64_t> parseTaskPriority(std::string_view input);
void validateTaskNote(const std::optional<std::string> &note);
void validateTask(const Task &task);

}

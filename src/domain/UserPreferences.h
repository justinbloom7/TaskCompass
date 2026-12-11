// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "Task.h"

#include <optional>
#include <string>
#include <vector>

namespace taskcompass {

inline constexpr const char *DEFAULT_APPLICATION_USER_ID = "bdd1dce9-b6b7-4d56-a8fe-273912d3515c";

struct ApplicationUser {
   std::string id;
   std::string name;
   Timestamp createdAt = 0;
   Timestamp updatedAt = 0;
   std::optional<Timestamp> deletedAt;
   std::int64_t localRevision = 0;
   bool operator==(const ApplicationUser &) const = default;
};

struct PreferenceScope {
   std::optional<std::string> datasetId;
   std::optional<std::string> applicationId;
   bool operator==(const PreferenceScope &) const = default;
};

struct UserPreference {
   std::string id;
   std::string userId;
   PreferenceScope scope;
   std::string key;
   int valueVersion = 1;
   std::string jsonValue;
   Timestamp createdAt = 0;
   Timestamp updatedAt = 0;
   std::optional<Timestamp> deletedAt;
   std::int64_t localRevision = 0;
   bool operator==(const UserPreference &) const = default;
};

struct DatasetPlanning {
   std::string datasetId;
   std::string calendarZone;
   int firstWeekday = 7;
   unsigned workingDayMask = 31;
   std::optional<std::int64_t> dailyCapacity;
   Timestamp updatedAt = 0;
   std::int64_t localRevision = 0;
   bool operator==(const DatasetPlanning &) const = default;
};

void validateApplicationUser(const ApplicationUser &user);
void validatePreferenceScope(const PreferenceScope &scope);
void validateUserPreference(const UserPreference &preference);
void validateDatasetPlanning(const DatasetPlanning &planning);
std::optional<UserPreference> resolvePreference(
   const std::vector<UserPreference> &preferences, const std::string &userId,
   const std::optional<std::string> &datasetId, const std::optional<std::string> &applicationId,
   const std::string &key);

}

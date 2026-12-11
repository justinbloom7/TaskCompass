// SPDX-License-Identifier: GPL-3.0-or-later
#include "UserPreferences.h"

#include "Calendar.h"

#include <regex>
#include <stdexcept>

namespace taskcompass {
namespace {

void validateTimes(Timestamp createdAt, Timestamp updatedAt, const std::optional<Timestamp> &deletedAt,
                   std::int64_t revision) {
   if (createdAt <= 0 || updatedAt < createdAt || revision <= 0
       || (deletedAt && (*deletedAt < createdAt || *deletedAt > updatedAt))) {
      throw std::invalid_argument("Invalid preference identity, timestamps or revision.");
   }
}

bool validApplicationId(const std::string &value) {
   static const std::regex pattern("^[a-z0-9][a-z0-9._-]*$");
   return value.size() <= 64 && std::regex_match(value, pattern);
}

bool validPreferenceKey(const std::string &value) {
   static const std::regex pattern("^[a-z][A-Za-z0-9._-]*$");
   return value.size() <= 128 && std::regex_match(value, pattern);
}

}

void validateApplicationUser(const ApplicationUser &user) {
   validateTimes(user.createdAt, user.updatedAt, user.deletedAt, user.localRevision);
   if (!isUuid(user.id) || user.name.empty() || user.name.size() > 1024
       || normalizeTitle(user.name) != user.name) {
      throw std::invalid_argument("Invalid application user identity or name.");
   }
}

void validatePreferenceScope(const PreferenceScope &scope) {
   if (scope.datasetId && (!isUuid(*scope.datasetId) || scope.applicationId)) {
      throw std::invalid_argument("Preference scope must identify either a dataset or an application.");
   }
   if (scope.applicationId && !validApplicationId(*scope.applicationId)) {
      throw std::invalid_argument("Invalid preference application identifier.");
   }
}

void validateUserPreference(const UserPreference &preference) {
   validateTimes(preference.createdAt, preference.updatedAt, preference.deletedAt, preference.localRevision);
   validatePreferenceScope(preference.scope);
   if (!isUuid(preference.id) || !isUuid(preference.userId) || !validPreferenceKey(preference.key)
       || preference.valueVersion <= 0 || preference.jsonValue.empty()) {
      throw std::invalid_argument("Invalid user preference identity, key or versioned value.");
   }
}

void validateDatasetPlanning(const DatasetPlanning &planning) {
   if (!isUuid(planning.datasetId) || !validIanaZoneName(planning.calendarZone)
       || planning.firstWeekday < 1 || planning.firstWeekday > 7 || planning.workingDayMask > 127
       || (planning.dailyCapacity && *planning.dailyCapacity <= 0)
       || planning.updatedAt <= 0 || planning.localRevision <= 0) {
      throw std::invalid_argument("Invalid dataset planning values or revision.");
   }
}

std::optional<UserPreference> resolvePreference(
   const std::vector<UserPreference> &preferences, const std::string &userId,
   const std::optional<std::string> &datasetId, const std::optional<std::string> &applicationId,
   const std::string &key) {
   if (!isUuid(userId) || (datasetId && !isUuid(*datasetId))
       || (applicationId && !validApplicationId(*applicationId)) || !validPreferenceKey(key)) {
      throw std::invalid_argument("Invalid preference lookup scope.");
   }
   std::vector<PreferenceScope> scopes;
   if (applicationId) { scopes.push_back({{}, applicationId}); }
   if (datasetId) { scopes.push_back({datasetId, {}}); }
   scopes.emplace_back();
   for (const auto &scope : scopes) {
      for (auto preference = preferences.rbegin(); preference != preferences.rend(); ++preference) {
         if (preference->userId == userId && preference->scope == scope && preference->key == key
             && !preference->deletedAt) {
            validateUserPreference(*preference);
            return *preference;
         }
      }
   }
   return {};
}

}

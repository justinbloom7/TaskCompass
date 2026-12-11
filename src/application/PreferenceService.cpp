// SPDX-License-Identifier: GPL-3.0-or-later
#include "PreferenceService.h"

#include <algorithm>
#include <limits>
#include <stdexcept>
#include <tuple>

namespace taskcompass {

PreferenceService::PreferenceService(PreferenceRepository &repository, IdFactory newId)
   : repository(repository), newId(std::move(newId)) {
   if (!this->newId) { throw std::invalid_argument("Preference service requires an identity factory."); }
}

ApplicationUser PreferenceService::defaultUser() {
   auto user = repository.defaultUser();
   validateApplicationUser(user);
   if (user.id != DEFAULT_APPLICATION_USER_ID || user.deletedAt) {
      throw std::runtime_error("The persistent default application user is unavailable.");
   }
   return user;
}

std::optional<UserPreference> PreferenceService::resolve(
   const std::string &userId, const std::optional<std::string> &datasetId,
   const std::optional<std::string> &applicationId, const std::string &key) {
   const auto identity = repository.user(userId);
   if (!identity || identity->deletedAt) { throw std::runtime_error("Application user is unavailable."); }
   validateApplicationUser(*identity);
   return resolvePreference(repository.preferences(userId), userId, datasetId, applicationId, key);
}

void PreferenceService::save(std::vector<PreferenceMutation> mutations) {
   if (mutations.empty()) { return; }
   std::vector<std::tuple<std::string, PreferenceScope, std::string>> identities;
   for (auto &mutation : mutations) {
      validateUserPreference(mutation.value);
      if (mutation.expectedRevision < 0
          || mutation.expectedRevision == std::numeric_limits<std::int64_t>::max()
          || mutation.value.localRevision != mutation.expectedRevision + 1
          || (mutation.expectedRevision == 0 && mutation.value.deletedAt)) {
         throw std::invalid_argument("Preference write has an invalid expected revision transition.");
      }
      const auto identity = std::tuple{mutation.value.userId, mutation.value.scope, mutation.value.key};
      if (std::find(identities.begin(), identities.end(), identity) != identities.end()) {
         throw std::invalid_argument("Preference batch contains a duplicate scope and key.");
      }
      identities.push_back(identity);
   }
   repository.writePreferences(mutations);
}

void PreferenceService::removeOverride(UserPreference preference, std::int64_t expectedRevision,
                                       Timestamp deletedAt) {
   if (expectedRevision <= 0 || expectedRevision == std::numeric_limits<std::int64_t>::max()
       || deletedAt < preference.createdAt || deletedAt < preference.updatedAt) {
      throw std::invalid_argument("Preference removal requires its current revision and valid timestamp.");
   }
   preference.deletedAt = deletedAt;
   preference.updatedAt = deletedAt;
   preference.localRevision = expectedRevision + 1;
   save({PreferenceMutation{std::move(preference), expectedRevision}});
}

DatasetPlanning PreferenceService::planning(const std::string &datasetId) {
   auto value = repository.planning(datasetId);
   validateDatasetPlanning(value);
   if (value.datasetId != datasetId) { throw std::runtime_error("Planning dataset identity changed."); }
   return value;
}

DatasetPlanning PreferenceService::savePlanning(DatasetPlanning value, std::int64_t expectedRevision) {
   validateDatasetPlanning(value);
   if (expectedRevision <= 0 || expectedRevision == std::numeric_limits<std::int64_t>::max()
       || value.localRevision != expectedRevision + 1) {
      throw std::invalid_argument("Planning update has an invalid expected revision transition.");
   }
   auto result = repository.updatePlanning(value, expectedRevision);
   validateDatasetPlanning(result);
   return result;
}

void PreferenceService::importAuthoritative(
   const std::string &targetUserId, const std::vector<UserPreference> &source,
   const std::vector<PreferenceImportConflict> &conflicts) {
   if (source.empty()) { return; }
   std::vector<PreferenceMutation> writes;
   const auto targetIdentity = repository.user(targetUserId);
   if (!targetIdentity || targetIdentity->deletedAt) {
      throw std::runtime_error("Authoritative import target application user is unavailable.");
   }
   const auto current = repository.preferences(targetUserId);
   std::vector<std::tuple<PreferenceScope, std::string>> conflictKeys;
   for (const auto &conflict : conflicts) {
      validatePreferenceScope(conflict.scope);
      if (conflict.key.empty() || std::find(conflictKeys.begin(), conflictKeys.end(),
          std::tuple{conflict.scope, conflict.key}) != conflictKeys.end()) {
         throw std::invalid_argument("Preference import has an invalid or duplicate conflict decision.");
      }
      conflictKeys.emplace_back(conflict.scope, conflict.key);
   }
   std::vector<std::tuple<PreferenceScope, std::string>> sourceKeys;
   for (auto imported : source) {
      validateUserPreference(imported);
      if (imported.deletedAt) {
         throw std::invalid_argument("Authoritative import contains a deleted source value.");
      }
      const auto sourceKey = std::tuple{imported.scope, imported.key};
      if (std::find(sourceKeys.begin(), sourceKeys.end(), sourceKey) != sourceKeys.end()) {
         throw std::invalid_argument("Authoritative import contains duplicate scope and key values.");
      }
      sourceKeys.push_back(sourceKey);
      imported.userId = targetUserId;
      const auto existing = std::find_if(current.begin(), current.end(), [&](const auto &row) {
         return row.userId == imported.userId && row.scope == imported.scope && row.key == imported.key
            && !row.deletedAt;
      });
      if (existing != current.end()) {
         const auto choice = std::find_if(conflicts.begin(), conflicts.end(), [&](const auto &candidate) {
            return candidate.scope == imported.scope && candidate.key == imported.key;
         });
         if (choice == conflicts.end()) {
            throw std::runtime_error("Authoritative preference import has an unresolved existing-value conflict.");
         }
         if (choice->choice == ImportConflictChoice::KEEP_EXISTING) { continue; }
         if (existing->localRevision == std::numeric_limits<std::int64_t>::max()) {
            throw std::runtime_error("Preference revision is exhausted.");
         }
         imported.id = existing->id;
         imported.userId = targetUserId;
         imported.createdAt = existing->createdAt;
         imported.localRevision = existing->localRevision + 1;
         imported.updatedAt = std::max(imported.updatedAt, existing->updatedAt);
         writes.push_back({std::move(imported), existing->localRevision});
      } else {
         imported.id = newId();
         if (!isUuid(imported.id)) { throw std::runtime_error("Preference identity factory returned an invalid UUID."); }
         imported.userId = targetUserId;
         imported.localRevision = 1;
         writes.push_back({std::move(imported), 0});
      }
   }
   for (const auto &conflict : conflictKeys) {
      if (std::find(sourceKeys.begin(), sourceKeys.end(), conflict) == sourceKeys.end()) {
         throw std::invalid_argument("Preference import contains a conflict decision for an absent source value.");
      }
   }
   if (!writes.empty()) { save(std::move(writes)); }
}

}

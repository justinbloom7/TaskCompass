// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "PreferenceRepository.h"

#include <functional>

namespace taskcompass {

enum class ImportConflictChoice { KEEP_EXISTING, USE_IMPORTED };

struct PreferenceImportConflict {
   PreferenceScope scope;
   std::string key;
   ImportConflictChoice choice;
};

class PreferenceService {
public:
   using IdFactory = std::function<std::string()>;
   PreferenceService(PreferenceRepository &repository, IdFactory newId);
   ApplicationUser defaultUser();
   std::optional<UserPreference> resolve(const std::string &userId,
                                         const std::optional<std::string> &datasetId,
                                         const std::optional<std::string> &applicationId,
                                         const std::string &key);
   void save(std::vector<PreferenceMutation> mutations);
   void removeOverride(UserPreference preference, std::int64_t expectedRevision, Timestamp deletedAt);
   DatasetPlanning planning(const std::string &datasetId);
   DatasetPlanning savePlanning(DatasetPlanning value, std::int64_t expectedRevision);
   void importAuthoritative(const std::string &targetUserId, const std::vector<UserPreference> &source,
                            const std::vector<PreferenceImportConflict> &conflicts);
private:
   PreferenceRepository &repository;
   IdFactory newId;
};

}

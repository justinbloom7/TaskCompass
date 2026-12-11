// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "domain/UserPreferences.h"

#include <vector>

namespace taskcompass {

struct PreferenceMutation {
   UserPreference value;
   std::int64_t expectedRevision = 0; // Zero means no active row is expected.
};

class PreferenceRepository {
public:
   virtual ~PreferenceRepository() = default;
   virtual ApplicationUser defaultUser() = 0;
   virtual std::optional<ApplicationUser> user(const std::string &userId) = 0;
   virtual std::vector<UserPreference> preferences(const std::string &userId) = 0;
   virtual void writePreferences(const std::vector<PreferenceMutation> &mutations) = 0;
   virtual DatasetPlanning planning(const std::string &datasetId) = 0;
   virtual DatasetPlanning updatePlanning(const DatasetPlanning &value, std::int64_t expectedRevision) = 0;
};

}

// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "application/PreferenceRepository.h"

#include <QSqlDatabase>

namespace taskcompass {

class MariaDbPreferenceRepository final : public PreferenceRepository {
public:
   MariaDbPreferenceRepository(QSqlDatabase database, std::string datasetId);
   ApplicationUser defaultUser() override;
   std::optional<ApplicationUser> user(const std::string &userId) override;
   std::vector<UserPreference> preferences(const std::string &userId) override;
   void writePreferences(const std::vector<PreferenceMutation> &mutations) override;
   DatasetPlanning planning(const std::string &datasetId) override;
   DatasetPlanning updatePlanning(const DatasetPlanning &value, std::int64_t expectedRevision) override;
   static bool isValidJsonValue(const std::string &value);
private:
   void requireSchema4();
   QSqlDatabase database;
   std::string datasetId;
};

}

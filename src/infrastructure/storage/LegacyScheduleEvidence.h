// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "domain/Task.h"

#include <QJsonObject>
#include <QList>
#include <QString>

namespace taskcompass {

struct LegacyScheduleAction {
   QString capturedDate;
   QString capturedZone;
   Timestamp capturedAt;
   bool operator==(const LegacyScheduleAction &) const = default;
};

struct LegacyScheduleReceipt {
   QString id;
   QString kind;
   std::int64_t revision;
   QString compensates;
   QString reapplies;
   QJsonObject snapshot;
};

// Reduces only schema 3 task-root history. An empty result proves no surviving
// recorded action. It cannot distinguish an unrecorded no-op from no action.
std::optional<LegacyScheduleAction> legacyScheduleEvidence(const QString &datasetId, const QString &taskId,
                                                          std::int64_t taskRevision, const QString &dueDate,
                                                          const QList<LegacyScheduleReceipt> &receipts);

}

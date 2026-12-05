// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "domain/AllocationDates.h"

#include <QByteArray>
#include <QString>

namespace taskcompass {

struct Schema3TaskReceipt {
   QString id;
   QString datasetId;
   QString taskId;
   QString kind;
   qint64 revision;
   QString compensates;
   QString reapplies;
   QByteArray payload;
};

struct Schema3TaskChange {
   QString id;
   QString datasetId;
   QString taskId;
   qint64 revision;
   int version;
   QByteArray payload;
};

void validateSchema3TaskReceipt(const Schema3TaskReceipt &receipt, const Schema3TaskChange &change,
                                qint64 taskRevision);
AllocationStatus initialSchema4AllocationStatus(bool completed, bool tombstoned, bool hasDueDate);

}

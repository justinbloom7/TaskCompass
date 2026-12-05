// SPDX-License-Identifier: GPL-3.0-or-later
#include "Migration4Source.h"

#include "application/DailyWork.h"
#include "domain/Task.h"

#include <QJsonDocument>
#include <QJsonObject>
#include <stdexcept>

namespace taskcompass {
namespace {

bool matchesNullableText(const QJsonValue &value, const QString &expected) {
   return expected.isNull() ? value.isNull() : value.isString() && value.toString() == expected;
}

bool validTaskSnapshot(const QJsonObject &object, const Schema3TaskReceipt &receipt) {
   const auto dueDate = object["dueDate"];
   return object["entityType"] == "task" && object["datasetId"] == receipt.datasetId
       && object["id"] == receipt.taskId
       && (dueDate.isNull() || (dueDate.isString() && validWorkDate(dueDate.toString().toStdString())));
}

bool validCapturedFields(const QJsonValue &value) {
   if (value.isUndefined()) { return true; }
   const auto captured = value.toObject();
   bool validInstant = false;
   const auto instant = captured["capturedAt"].toString().toLongLong(&validInstant);
   return value.isObject() && validInstant && instant > 0
       && validWorkDate(captured["date"].toString().toStdString())
       && validWorkZone(captured["zone"].toString().toStdString());
}

}

void validateSchema3TaskReceipt(const Schema3TaskReceipt &receipt, const Schema3TaskChange &change,
                                qint64 taskRevision) {
   if (!isUuid(receipt.id.toStdString()) || receipt.revision <= 0 || receipt.revision > taskRevision
       || change.id != receipt.id || change.taskId != receipt.taskId || change.datasetId != receipt.datasetId
       || change.revision != receipt.revision || change.version != 3 || change.payload != receipt.payload) {
      throw std::runtime_error("A schema 3 task receipt is invalid or lacks its matching change record.");
   }
   const auto document = QJsonDocument::fromJson(receipt.payload);
   const auto object = document.object();
   const auto prior = object["rootBefore"];
   if (!document.isObject() || object["version"] != 3 || object["id"] != receipt.id
       || object["datasetId"] != receipt.datasetId || object["kind"] != receipt.kind
       || object["resultingRevision"] != QString::number(receipt.revision)
       || object["changedFields"].toInt(-1) < 0
       || !matchesNullableText(object["compensates"], receipt.compensates)
       || !matchesNullableText(object["reapplies"], receipt.reapplies)
       || !validCapturedFields(object["scheduledOn"])
       || !validTaskSnapshot(object["rootAfter"].toObject(), receipt)
       || !(prior.isNull() ? receipt.kind == "create" : validTaskSnapshot(prior.toObject(), receipt))) {
      throw std::runtime_error("Malformed schema 3 task receipt. Preserve source evidence for review.");
   }
}

AllocationStatus initialSchema4AllocationStatus(bool completed, bool tombstoned, bool hasDueDate) {
   if (completed) { return AllocationStatus::SATISFIED; }
   return !tombstoned && hasDueDate ? AllocationStatus::ALLOCATED : AllocationStatus::UNALLOCATED;
}

}

// SPDX-License-Identifier: GPL-3.0-or-later
#include "LegacyScheduleEvidence.h"

#include "application/WorkspaceRepository.h"
#include "domain/Calendar.h"

#include <QHash>
#include <stdexcept>

namespace taskcompass {
namespace {

void requireEvidence(bool valid) {
   if (!valid) {
      throw std::runtime_error("Contradictory or malformed schema 3 scheduling history. Preserve evidence for review.");
   }
}

QString nullableText(const QJsonValue &value) {
   requireEvidence(value.isString() || value.isNull());
   return value.toString();
}

QString deadline(const QJsonObject &root, const QString &datasetId, const QString &taskId) {
   requireEvidence(root["entityType"] == "task" && root["datasetId"] == datasetId && root["id"] == taskId);
   const auto date = nullableText(root["dueDate"]);
   requireEvidence(date.isNull() || validWorkDate(date.toStdString()));
   return date;
}

struct EvidenceTransition {
   QString originalId;
   bool creation;
   QString beforeDate;
   QString afterDate;
   std::optional<LegacyScheduleAction> before;
   std::optional<LegacyScheduleAction> after;
};

}

std::optional<LegacyScheduleAction> legacyScheduleEvidence(const QString &datasetId, const QString &taskId,
                                                          std::int64_t taskRevision, const QString &dueDate,
                                                          const QList<LegacyScheduleReceipt> &receipts) {
   QHash<QString, EvidenceTransition> transitions;
   std::optional<LegacyScheduleAction> effective;
   QString previousDate;
   std::int64_t previousRevision = 0;
   for (const auto &receipt : receipts) {
      const auto &snapshot = receipt.snapshot;
      requireEvidence(isUuid(receipt.id.toStdString()) && receipt.revision > previousRevision
                      && receipt.revision <= taskRevision && snapshot["version"] == 3
                      && snapshot["id"] == receipt.id && snapshot["datasetId"] == datasetId
                      && snapshot["kind"] == receipt.kind
                      && snapshot["resultingRevision"] == QString::number(receipt.revision)
                      && nullableText(snapshot["compensates"]) == receipt.compensates
                      && nullableText(snapshot["reapplies"]) == receipt.reapplies);
      const auto root = snapshot["rootAfter"].toObject();
      const auto afterDate = deadline(root, datasetId, taskId);
      const auto prior = snapshot["rootBefore"];
      requireEvidence(prior.isObject() || (prior.isNull() && receipt.kind == "create"));
      const auto beforeDate = prior.isObject() ? deadline(prior.toObject(), datasetId, taskId) : QString{};
      requireEvidence(!previousRevision || beforeDate == previousDate);
      const auto changed = snapshot["changedFields"].toInt(-1);
      requireEvidence(changed >= 0);
      const bool dateEdit = (static_cast<unsigned>(changed) & DUE_DATE) != 0;
      requireEvidence(dateEdit || beforeDate == afterDate);
      const auto scheduled = snapshot["scheduledOn"];
      std::optional<LegacyScheduleAction> action;
      if (!scheduled.isUndefined()) {
         bool validTime = false;
         const auto fields = scheduled.toObject();
         const auto at = fields["capturedAt"].toString().toLongLong(&validTime);
         action = LegacyScheduleAction{fields["date"].toString(), fields["zone"].toString(), at};
         requireEvidence(scheduled.isObject() && validTime && at > 0
                         && validWorkDate(action->capturedDate.toStdString())
                         && validIanaZoneName(action->capturedZone.toStdString()));
      }
      if (dateEdit) {
         EvidenceTransition transition{receipt.id, receipt.kind == "create", beforeDate, afterDate, effective, {}};
         if (receipt.kind == "done-today") {
            requireEvidence(action && receipt.compensates.isEmpty() && receipt.reapplies.isEmpty()
                            && beforeDate != afterDate && root["lifecycleStatus"] == "active");
            if (root["taskType"] == "repeatable") {
               requireEvidence(afterDate.toStdString() == nextDailyDate(action->capturedDate.toStdString()));
            } else {
               requireEvidence(root["taskType"] == "consumable" && afterDate.isNull());
            }
            transition.after = action;
         } else if (receipt.kind == "undo" || receipt.kind == "redo") {
            const bool redo = receipt.kind == "redo";
            const auto reference = transitions.constFind(redo ? receipt.reapplies : receipt.compensates);
            requireEvidence(reference != transitions.cend()
                            && (redo ? receipt.compensates.isEmpty() : receipt.reapplies.isEmpty()));
            const auto original = transitions.constFind(reference->originalId);
            requireEvidence(original != transitions.cend());
            if (original->creation) {
               requireEvidence(beforeDate == original->afterDate && afterDate == original->afterDate && !effective);
            } else {
               requireEvidence(beforeDate == (redo ? original->beforeDate : original->afterDate)
                               && afterDate == (redo ? original->afterDate : original->beforeDate)
                               && effective == (redo ? original->before : original->after));
            }
            const auto originalAction = original->after;
            requireEvidence(action == originalAction);
            transition.originalId = original->originalId;
            transition.after = redo ? original->after : original->before;
         } else {
            requireEvidence(!action && (receipt.kind == "edit" || receipt.kind == "create"));
         }
         effective = transition.after;
         transitions.insert(receipt.id, std::move(transition));
      } else {
         requireEvidence(!action && receipt.kind != "done-today");
      }
      previousRevision = receipt.revision;
      previousDate = afterDate;
   }
   requireEvidence(!previousRevision || previousDate == dueDate);
   return effective;
}

}

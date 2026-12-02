#include "WorkspaceCodec.h"
#include <QJsonArray>
#include <QJsonDocument>
#include <stdexcept>
#include <type_traits>

namespace taskcompass {
QString entityTypeName(EntityKind kind) {
   switch (kind) {
      case EntityKind::TASK: return "task";
      case EntityKind::PILLAR: return "pillar";
      case EntityKind::PROJECT: return "project";
      case EntityKind::OBJECTIVE: return "objective";
      case EntityKind::CONTEXT: return "context";
      case EntityKind::TASK_CONTEXT: return "taskContext";
   }
   throw std::invalid_argument("Unknown entity type.");
}
QString commandTypeName(CommandOperation operation) {
   switch (operation) {
      case CommandOperation::CREATE: return "create";
      case CommandOperation::EDIT: return "edit";
      case CommandOperation::COMPLETE: return "complete";
      case CommandOperation::REOPEN: return "reopen";
      case CommandOperation::MOVE: return "move";
      case CommandOperation::ARCHIVE: return "archive";
      case CommandOperation::RESTORE: return "restore";
      case CommandOperation::UNDO: return "undo";
      case CommandOperation::REDO: return "redo";
      case CommandOperation::DELETE_CONTEXT: return "delete";
      case CommandOperation::ASSIGN: return "assign";
      case CommandOperation::REORDER: return "reorder";
      case CommandOperation::WORK: return "work";
      case CommandOperation::CORRECT_WORK: return "correct";
      case CommandOperation::DAY_CLOSE: return "day-close";
      case CommandOperation::DAY_RESUME: return "day-resume";
   }
   throw std::invalid_argument("Unknown command type.");
}
namespace {
QJsonValue optionalString(const std::optional<std::string> &value) {
   return value ? QJsonValue(QString::fromStdString(*value)) : QJsonValue(QJsonValue::Null);
}
QJsonValue optionalTime(const std::optional<Timestamp> &value) {
   return value ? QJsonValue(QString::number(*value)) : QJsonValue(QJsonValue::Null);
}
std::string text(const QJsonObject &object, const char *key) {
   if (!object[key].isString()) { throw std::invalid_argument("Missing/invalid snapshot text field."); }
   return object[key].toString().toStdString();
}
std::optional<std::string> optionalText(const QJsonObject &object, const char *key) {
   if (object[key].isNull() || object[key].isUndefined()) { return {}; }
   return text(object, key);
}
Timestamp number(const QJsonObject &object, const char *key) {
   bool valid = false;
   const auto value = object[key].toString().toLongLong(&valid);
   if (!object[key].isString() || !valid || QString::number(value) != object[key].toString()) {
      throw std::invalid_argument("Invalid decimal-string snapshot integer.");
   }
   return value;
}
std::optional<Timestamp> optionalNumber(const QJsonObject &object, const char *key) {
   if (object[key].isNull() || object[key].isUndefined()) { return {}; }
   return number(object, key);
}
}
QJsonObject encodeEntity(const EntitySnapshot &entity) {
   QJsonObject result;
   result["entityType"] = entityTypeName(entityKey(entity).kind);
   std::visit([&](const auto &value) {
      result["id"] = QString::fromStdString(value.id); result["datasetId"] = QString::fromStdString(value.datasetId);
      result["createdAt"] = QString::number(value.createdAt); result["updatedAt"] = QString::number(value.updatedAt);
      result["localRevision"] = QString::number(value.localRevision); result["deletedAt"] = optionalTime(value.deletedAt);
      if constexpr (std::is_same_v<std::decay_t<decltype(value)>, Task>) {
         result["title"] = QString::fromStdString(value.title); result["notes"] = optionalString(value.notes);
         result["lifecycleStatus"] = value.status == TaskStatus::ACTIVE ? "active" : "completed";
         result["completedAt"] = optionalTime(value.completedAt);
         result["priority"] = QString::number(value.priority);
         result["manualOrderKey"] = QString::fromStdString(value.manualOrderKey);
         result["objectiveId"] = value.owner.kind == TaskOwnerKind::OBJECTIVE ? QJsonValue(QString::fromStdString(value.owner.id)) : QJsonValue(QJsonValue::Null);
         result["directProjectId"] = value.owner.kind == TaskOwnerKind::PROJECT ? QJsonValue(QString::fromStdString(value.owner.id)) : QJsonValue(QJsonValue::Null);
      } else if constexpr (std::is_same_v<std::decay_t<decltype(value)>, Context>) {
         result["name"] = QString::fromStdString(value.name);
         result["sortKey"] = QString::fromStdString(value.sortKey);
         result["archivedAt"] = optionalTime(value.archivedAt);
      } else if constexpr (std::is_same_v<std::decay_t<decltype(value)>, TaskContext>) {
         result["taskId"] = QString::fromStdString(value.taskId);
         result["contextId"] = QString::fromStdString(value.contextId);
      } else {
         result["description"] = optionalString(value.description); result["archivedAt"] = optionalTime(value.archivedAt);
         if constexpr (std::is_same_v<std::decay_t<decltype(value)>, Pillar>) {
            result["name"] = QString::fromStdString(value.name); result["parentPillarId"] = optionalString(value.parentPillarId);
         } else {
            result["title"] = QString::fromStdString(value.title); result["pillarId"] = optionalString(value.pillarId);
            if constexpr (std::is_same_v<std::decay_t<decltype(value)>, Project>) { result["parentProjectId"] = optionalString(value.parentProjectId); }
            else { result["projectId"] = optionalString(value.projectId); }
         }
      }
   }, entity);
   return result;
}
EntitySnapshot decodeEntity(const QJsonObject &object, int payloadVersion) {
   if (payloadVersion != 1 && payloadVersion != 2 && payloadVersion != 3) { throw std::invalid_argument("Unsupported snapshot payload version."); }
   const auto kind = payloadVersion == 1 ? QString("task") : object["entityType"].toString();
   EntitySnapshot result;
   if (kind == "pillar") { result = Pillar{}; }
   else if (kind == "project") { result = Project{}; }
   else if (kind == "objective") { result = Objective{}; }
   else if (payloadVersion == 3 && kind == "context") { result = Context{}; }
   else if (payloadVersion == 3 && kind == "taskContext") { result = TaskContext{}; }
   else if (kind != "task") { throw std::invalid_argument("Unknown snapshot entity type."); }
   std::visit([&](auto &value) {
      value.id = text(object, "id"); value.datasetId = text(object, "datasetId");
      value.createdAt = number(object, "createdAt"); value.updatedAt = number(object, "updatedAt");
      value.localRevision = number(object, "localRevision"); value.deletedAt = optionalNumber(object, "deletedAt");
      if constexpr (std::is_same_v<std::decay_t<decltype(value)>, Task>) {
         value.title = text(object, "title"); value.notes = optionalText(object, "notes");
         const auto status = text(object, "lifecycleStatus");
         if (status != "active" && status != "completed") { throw std::invalid_argument("Unsupported task status."); }
         value.status = status == "active" ? TaskStatus::ACTIVE : TaskStatus::COMPLETED;
         value.completedAt = optionalNumber(object, "completedAt");
         if (payloadVersion >= 2) {
            const auto objective = optionalText(object, "objectiveId"), project = optionalText(object, "directProjectId");
            if (objective && project) { throw std::invalid_argument("Task has contradictory owners."); }
            if (objective) { value.owner = {TaskOwnerKind::OBJECTIVE, *objective}; }
            if (project) { value.owner = {TaskOwnerKind::PROJECT, *project}; }
         }
         if (payloadVersion == 3) {
            value.priority = number(object, "priority");
            value.manualOrderKey = text(object, "manualOrderKey");
         }
         validateTask(value);
      } else if constexpr (std::is_same_v<std::decay_t<decltype(value)>, Context>) {
         value.name = text(object, "name");
         value.sortKey = text(object, "sortKey");
         value.archivedAt = optionalNumber(object, "archivedAt");
         validateContext(value);
      } else if constexpr (std::is_same_v<std::decay_t<decltype(value)>, TaskContext>) {
         value.taskId = text(object, "taskId");
         value.contextId = text(object, "contextId");
         validateTaskContext(value);
      } else {
         value.description = optionalText(object, "description"); value.archivedAt = optionalNumber(object, "archivedAt");
         if constexpr (std::is_same_v<std::decay_t<decltype(value)>, Pillar>) {
            value.name = text(object, "name"); value.parentPillarId = optionalText(object, "parentPillarId");
         } else {
            value.title = text(object, "title"); value.pillarId = optionalText(object, "pillarId");
            if constexpr (std::is_same_v<std::decay_t<decltype(value)>, Project>) { value.parentProjectId = optionalText(object, "parentProjectId"); }
            else { value.projectId = optionalText(object, "projectId"); }
         }
         validateOrganization(OrganizationEntity(value));
      }
   }, result);
   return result;
}
namespace {
const QStringList WORK_KINDS{"quick", "session", "closure", "completion", "correction"};
}

QJsonObject encodeWorkEntry(const WorkEntry &entry) {
   return {{"id", QString::fromStdString(entry.id)}, {"datasetId", QString::fromStdString(entry.datasetId)},
           {"taskId", QString::fromStdString(entry.taskId)}, {"commandId", QString::fromStdString(entry.commandId)},
           {"workDate", QString::fromStdString(entry.date)}, {"timeZone", QString::fromStdString(entry.zone)},
           {"recordedAt", QString::number(entry.recordedAt)}, {"kind", WORK_KINDS.at(static_cast<int>(entry.kind))},
           {"note", optionalString(entry.note)}, {"correctsEntryId", optionalString(entry.correctsEntryId)},
           {"voidedAt", optionalTime(entry.voidedAt)}, {"voidedByCommandId", optionalString(entry.voidedByCommandId)},
           {"localRevision", QString::number(entry.localRevision)}};
}

WorkEntry decodeWorkEntry(const QJsonObject &object) {
   const auto kind = WORK_KINDS.indexOf(QString::fromStdString(text(object, "kind")));
   if (kind < 0) { throw std::invalid_argument("Unknown work kind."); }
   WorkEntry entry{text(object, "id"), text(object, "datasetId"), text(object, "taskId"), text(object, "commandId"),
      text(object, "workDate"), text(object, "timeZone"), number(object, "recordedAt"),
      static_cast<WorkKind>(kind), optionalText(object, "note"), optionalText(object, "correctsEntryId"),
      optionalNumber(object, "voidedAt"), optionalText(object, "voidedByCommandId"), number(object, "localRevision")};
   validateTaskNote(entry.note);
   if (!validWorkDate(entry.date) || !validWorkZone(entry.zone) || entry.recordedAt <= 0 || entry.localRevision <= 0
       || !isUuid(entry.id) || !isUuid(entry.taskId) || !isUuid(entry.datasetId) || !isUuid(entry.commandId)
       || entry.voidedAt.has_value() != entry.voidedByCommandId.has_value()
       || (entry.voidedAt && (*entry.voidedAt < entry.recordedAt || !isUuid(*entry.voidedByCommandId)
                              || entry.kind == WorkKind::CORRECTION))
       || (entry.kind == WorkKind::CORRECTION) != entry.correctsEntryId.has_value()
       || (entry.correctsEntryId && (!isUuid(*entry.correctsEntryId) || *entry.correctsEntryId == entry.id))) {
      throw std::invalid_argument("Invalid work history record.");
   }
   return entry;
}

QJsonObject encodeDayDisposition(const DayDisposition &day) {
   return {{"datasetId", QString::fromStdString(day.datasetId)}, {"taskId", QString::fromStdString(day.taskId)},
           {"workDate", QString::fromStdString(day.date)}, {"timeZone", QString::fromStdString(day.zone)},
           {"dayStatus", day.closureCommandId ? "closed" : "open"}, {"closureCommandId", optionalString(day.closureCommandId)},
           {"lastCommandId", QString::fromStdString(day.lastCommandId)}, {"updatedAt", QString::number(day.updatedAt)},
           {"localRevision", QString::number(day.localRevision)}};
}

DayDisposition decodeDayDisposition(const QJsonObject &object) {
   DayDisposition day{text(object, "datasetId"), text(object, "taskId"), text(object, "workDate"), text(object, "timeZone"),
      optionalText(object, "closureCommandId"), text(object, "lastCommandId"), number(object, "updatedAt"), number(object, "localRevision")};
   if (!validWorkDate(day.date) || !validWorkZone(day.zone) || day.updatedAt <= 0 || day.localRevision <= 0
       || !isUuid(day.datasetId) || !isUuid(day.taskId) || !isUuid(day.lastCommandId)
       || (day.closureCommandId && !isUuid(*day.closureCommandId))
       || text(object, "dayStatus") != (day.closureCommandId ? "closed" : "open")) {
      throw std::invalid_argument("Invalid day disposition record.");
   }
   return day;
}

QString encodeReceiptSnapshot(const WorkspaceReceipt &receipt, bool before, int version) {
   auto object = encodeEntity(before ? *receipt.before : receipt.after);
   if (version == 2) {
      object.remove("priority");
      object.remove("manualOrderKey");
   }
   object["changedFields"] = static_cast<int>(receipt.changedFields);
   QJsonArray dependencies;
   for (const auto &item : receipt.dependencies) {
      dependencies.append(QJsonObject{{"entityType", entityTypeName(item.key.kind)}, {"id", QString::fromStdString(item.key.id)},
                                     {"revision", QString::number(item.revision)}});
   }
   object["dependencies"] = dependencies;
   if (version == 3) {
      const auto snapshot = [](const std::optional<EntitySnapshot> &entity) -> QJsonValue {
         return entity ? QJsonValue(encodeEntity(*entity)) : QJsonValue(QJsonValue::Null);
      };
      QJsonArray patches;
      for (const auto &patch : receipt.patches) {
         QJsonObject item{{"before", snapshot(patch.before)}, {"changedFields", static_cast<int>(patch.changedFields)},
                          {"entityType", entityTypeName(entityKey(patch.after).kind)},
                          {"id", QString::fromStdString(entityKey(patch.after).id)}};
         if (!before) { item["after"] = encodeEntity(patch.after); }
         patches.append(item);
      }
      QJsonArray guards;
      for (const auto &guard : receipt.contextGuards) {
         QJsonArray beforeRows;
         QJsonArray afterRows;
         for (const auto &row : guard.before) { beforeRows.append(encodeEntity(row)); }
         for (const auto &row : guard.after) { afterRows.append(encodeEntity(row)); }
         static constexpr const char *KINDS[] = {"order", "links", "band", "taskLink"};
         const auto boundary = [](const std::optional<EntityKey> &key) {
            return key ? QJsonValue(QString::fromStdString(key->id)) : QJsonValue(QJsonValue::Null);
         };
         QJsonObject item{{"kind", KINDS[static_cast<int>(guard.kind)]}, {"id", QString::fromStdString(guard.id)},
                          {"left", boundary(guard.left)}, {"right", boundary(guard.right)},
                          {"priority", QString::number(guard.priority)}, {"before", beforeRows}};
         if (!before) { item["after"] = afterRows; }
         guards.append(item);
      }
      object = {{"version", 3}, {"id", QString::fromStdString(receipt.id)},
                {"operationId", QString::fromStdString(receipt.operationId)},
                {"datasetId", QString::fromStdString(entityDataset(receipt.after))},
                {"kind", commandTypeName(receipt.operation)}, {"issuedAt", QString::number(receipt.issuedAt)},
                {"recordedAt", encodeEntity(receipt.after)["updatedAt"]}, {"rootBefore", snapshot(receipt.before)},
                {"rootAfter", encodeEntity(receipt.after)}, {"resultingRevision", QString::number(entityRevision(receipt.after))},
                {"changedFields", static_cast<int>(receipt.changedFields)}, {"dependencies", dependencies},
                {"patches", patches}, {"guards", guards}, {"compensates", optionalString(receipt.compensatesCommandId)},
                {"reapplies", optionalString(receipt.reappliesCommandId)}};
      if (receipt.assignment) {
         const auto &assignment = *receipt.assignment;
         object["assignment"] = QJsonObject{{"sourceLinkId", optionalString(assignment.sourceLinkId)},
             {"destinationLinkId", optionalString(assignment.destinationLinkId)},
             {"sourceContextId", optionalString(assignment.sourceContextId)},
             {"destinationContextId", optionalString(assignment.destinationContextId)},
             {"effectiveSourceId", optionalString(assignment.effectiveSourceId)},
             {"effectiveDestinationId", optionalString(assignment.effectiveDestinationId)}};
      }
      if (receipt.move) {
         const auto &move = *receipt.move;
         const auto witness = [](const std::optional<RevisionCheck> &anchor) -> QJsonValue {
            if (!anchor) { return QJsonValue::Null; }
            return QJsonObject{{"id", QString::fromStdString(anchor->key.id)},
                               {"revision", QString::number(anchor->revision)}};
         };
         const char *position = move.target.position == TaskMovePosition::BEFORE ? "before"
            : move.target.position == TaskMovePosition::AFTER ? "after" : "groupEnd";
         object["movePreview"] = QJsonObject{{"sourceGroup", QString::fromStdString(move.sourceContextId)},
             {"destinationGroup", QString::fromStdString(move.target.contextId)}, {"position", position},
             {"priority", QString::number(move.priority)}, {"visibleAnchor", witness(move.visibleAnchor)},
             {"bandPredecessor", witness(move.bandPredecessor)}, {"bandSuccessor", witness(move.bandSuccessor)},
             {"clearedContextId", optionalString(move.clearedContextId)}};
      }
      if (receipt.daily) {
         const auto &daily = *receipt.daily;
         QJsonArray work;
         for (const auto &patch : daily.work) {
            QJsonObject item{{"id", QString::fromStdString(patch.after.id)},
               {"before", patch.before ? QJsonValue(encodeWorkEntry(*patch.before)) : QJsonValue(QJsonValue::Null)}};
            if (!before) { item["after"] = encodeWorkEntry(patch.after); }
            work.append(item);
         }
         QJsonObject changes{{"date", QString::fromStdString(daily.day.date)}, {"zone", QString::fromStdString(daily.day.zone)},
            {"capturedAt", QString::number(daily.day.issuedAt)}, {"work", work},
            {"beforeDay", daily.beforeDay ? QJsonValue(encodeDayDisposition(*daily.beforeDay)) : QJsonValue(QJsonValue::Null)}};
         if (!before) { changes["afterDay"] = daily.afterDay ? QJsonValue(encodeDayDisposition(*daily.afterDay)) : QJsonValue(QJsonValue::Null); }
         object["daily"] = changes;
      }
      if (before) { object.remove("rootAfter"); }
   }
   return QString::fromUtf8(QJsonDocument(object).toJson(QJsonDocument::Compact));
}

}

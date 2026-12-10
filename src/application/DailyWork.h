// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "domain/Task.h"
#include <functional>
#include <vector>

namespace taskcompass {

struct WorkspaceSnapshot;
struct WorkspaceReceipt;

struct WorkDay {
   std::string date;
   std::string zone;
   Timestamp issuedAt = 0;
   bool operator==(const WorkDay &) const = default;
};

enum class WorkKind { QUICK, SESSION, CLOSURE, COMPLETION, CORRECTION };
struct WorkEntry {
   std::string id, datasetId, taskId, commandId;
   std::string date, zone;
   Timestamp recordedAt = 0;
   WorkKind kind = WorkKind::QUICK;
   std::optional<std::string> note, correctsEntryId;
   std::optional<Timestamp> voidedAt;
   std::optional<std::string> voidedByCommandId;
   std::int64_t localRevision = 1;
   std::optional<std::string> allocationId;
   bool operator==(const WorkEntry &) const = default;
};

struct LegacyCompletion {
   std::string taskId;
   Timestamp recordedAt;
   bool completed;
   bool operator==(const LegacyCompletion &) const = default;
};

enum class DailyOperation { ADD_SESSION, CORRECT };
struct DailyCommand {
   DailyOperation operation;
   std::string taskId;
   std::int64_t expectedRevision;
   WorkDay day;
   std::optional<std::string> note = {};
   std::optional<std::string> entryId = {};
   bool replace = false;
};

struct WorkPatch {
   std::optional<WorkEntry> before;
   WorkEntry after;
};

struct DailyChanges {
   WorkDay day;
   std::vector<WorkPatch> work;
};

bool validWorkZone(std::string_view zone);
WorkDay utcWorkDay(Timestamp timestamp);
const WorkEntry *findWorkEntry(const WorkspaceSnapshot &snapshot, const std::string &id);
WorkEntry newWorkEntry(const Task &task, const std::string &commandId, const WorkDay &day,
                       std::string id, WorkKind kind, std::optional<std::string> note = {},
                       std::optional<std::string> correctsEntryId = {},
                       std::optional<std::string> allocationId = {});
bool workedOn(const WorkspaceSnapshot &snapshot, const std::string &task, const std::string &date);
void applyDailyChanges(WorkspaceSnapshot &snapshot, const DailyChanges &changes, const Task &task, const std::string &commandId);
void attachAllocationDailyCompensation(WorkspaceReceipt &result, const WorkspaceReceipt &original,
                                       const WorkspaceSnapshot &snapshot, const Task &task,
                                       bool forward, const std::string &lastCommandId,
                                       const std::function<std::string()> &generateId);

}

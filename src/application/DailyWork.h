// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "domain/Task.h"
#include <vector>

namespace taskcompass {

struct WorkspaceSnapshot;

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
   bool operator==(const WorkEntry &) const = default;
};

struct DayDisposition {
   std::string datasetId, taskId, date, zone;
   std::optional<std::string> closureCommandId;
   std::string lastCommandId;
   Timestamp updatedAt = 0;
   std::int64_t localRevision = 1;
   bool operator==(const DayDisposition &) const = default;
};

struct LegacyCompletion {
   std::string taskId;
   Timestamp recordedAt;
   bool completed;
   bool operator==(const LegacyCompletion &) const = default;
};

enum class DailyOperation { MARK, UNMARK, ADD_SESSION, CORRECT, DONE_TODAY, RESUME_TODAY };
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
   std::optional<DayDisposition> beforeDay, afterDay;
};

bool validWorkDate(std::string_view date);
bool validWorkZone(std::string_view zone);
WorkDay utcWorkDay(Timestamp timestamp);
const WorkEntry *findWorkEntry(const WorkspaceSnapshot &snapshot, const std::string &id);
const DayDisposition *findDayDisposition(const WorkspaceSnapshot &snapshot, const std::string &task, const std::string &date);
bool workedOn(const WorkspaceSnapshot &snapshot, const std::string &task, const std::string &date);
void applyDailyChanges(WorkspaceSnapshot &snapshot, const DailyChanges &changes, const Task &task, const std::string &commandId);

}

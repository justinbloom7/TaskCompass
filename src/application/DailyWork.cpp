// SPDX-License-Identifier: GPL-3.0-or-later
#include "CommandService.h"

#include <algorithm>
#include <charconv>
#include <chrono>
#include <limits>
#include <set>
#include <stdexcept>

namespace taskcompass {
namespace {

void require(bool valid, const char *message) {
   if (!valid) { throw std::runtime_error(message); }
}

int digits(std::string_view part) {
   int number = 0;
   const auto parsed = std::from_chars(part.data(), part.data() + part.size(), number);
   return parsed.ec == std::errc{} && parsed.ptr == part.data() + part.size() ? number : -1;
}

void validateDay(const WorkDay &day) {
   require(validWorkDate(day.date) && validWorkZone(day.zone) && day.issuedAt > 0,
           "The captured work date, zone or UTC time is invalid.");
}

bool progress(WorkKind kind) {
   return kind == WorkKind::QUICK || kind == WorkKind::SESSION || kind == WorkKind::CLOSURE;
}

std::int64_t nextRevision(std::int64_t revision) {
   require(revision < std::numeric_limits<std::int64_t>::max(), "Daily record revision exhausted.");
   return revision + 1;
}

WorkEntry newEntry(const WorkspaceReceipt &receipt, const WorkDay &day, std::string id, WorkKind kind,
                   std::optional<std::string> note = {}, std::optional<std::string> target = {}) {
   const auto &task = std::get<Task>(receipt.after);
   return {std::move(id), task.datasetId, task.id, receipt.id, day.date, day.zone,
           std::max(day.issuedAt, task.updatedAt), kind, std::move(note), std::move(target), {}, {}, 1};
}

void changeVoid(WorkspaceReceipt &receipt, const WorkEntry &entry, bool makeVoid, std::string correctionId) {
   auto replacement = entry;
   replacement.localRevision = nextRevision(entry.localRevision);
   if (makeVoid) {
      replacement.voidedAt = std::max(entry.recordedAt, std::get<Task>(receipt.after).updatedAt);
      replacement.voidedByCommandId = receipt.id;
   } else {
      replacement.voidedAt.reset();
      replacement.voidedByCommandId.reset();
   }
   receipt.daily->work.push_back({entry, replacement});
   if (progress(entry.kind)) {
      receipt.daily->work.push_back({{}, newEntry(receipt, {entry.date, entry.zone, receipt.issuedAt},
         std::move(correctionId), WorkKind::CORRECTION, makeVoid ? "Voided" : "Restored", entry.id)});
   }
}

}

bool validWorkDate(std::string_view date) {
   using namespace std::chrono;
   if (date.size() != 10 || date[4] != '-' || date[7] != '-') { return false; }
   for (std::size_t i = 0; i < date.size(); ++i) {
      if (i != 4 && i != 7 && (date[i] < '0' || date[i] > '9')) { return false; }
   }
   const auto yyyy = digits(date.substr(0, 4));
   return yyyy >= 1000 && year_month_day(year(yyyy), month(digits(date.substr(5, 2))), day(digits(date.substr(8, 2)))).ok();
}

bool validWorkZone(std::string_view zone) {
   return !zone.empty() && zone.size() <= 255 && std::ranges::all_of(zone, [](char c) {
      return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9')
          || c == '/' || c == '_' || c == '-' || c == '+';
   });
}

WorkDay utcWorkDay(Timestamp timestamp) {
   using namespace std::chrono;
   const auto elapsed = floor<days>(milliseconds(timestamp));
   require(elapsed >= sys_days(year(1000)/1/1).time_since_epoch()
           && elapsed <= sys_days(year(9999)/12/31).time_since_epoch(), "UTC date outside the supported range.");
   const year_month_day calendar{sys_days(elapsed)};
   const auto two = [](unsigned value) { return (value < 10 ? "0" : "") + std::to_string(value); };
   return {std::to_string(int(calendar.year())) + "-" + two(unsigned(calendar.month())) + "-" + two(unsigned(calendar.day())),
           "UTC", timestamp};
}

const WorkEntry *findWorkEntry(const WorkspaceSnapshot &snapshot, const std::string &id) {
   const auto found = std::ranges::find(snapshot.workEntries, id, &WorkEntry::id);
   return found == snapshot.workEntries.end() ? nullptr : &*found;
}

const DayDisposition *findDayDisposition(const WorkspaceSnapshot &snapshot, const std::string &task, const std::string &date) {
   const auto found = std::ranges::find_if(snapshot.dispositions, [&](const auto &item) {
      return item.taskId == task && item.date == date;
   });
   return found == snapshot.dispositions.end() ? nullptr : &*found;
}

bool workedOn(const WorkspaceSnapshot &snapshot, const std::string &task, const std::string &date) {
   return std::ranges::any_of(snapshot.workEntries, [&](const auto &entry) {
      return entry.taskId == task && entry.date == date && progress(entry.kind) && !entry.voidedAt;
   });
}

void applyDailyChanges(WorkspaceSnapshot &snapshot, const DailyChanges &changes, const Task &task,
                       const std::string &commandId) {
   validateDay(changes.day);
   std::set<std::string> seen;
   for (const auto &patch : changes.work) {
      const auto &after = patch.after;
      const auto found = std::ranges::find(snapshot.workEntries, after.id, &WorkEntry::id);
      const auto prior = found == snapshot.workEntries.end() ? std::nullopt : std::optional(*found);
      require(after.taskId == task.id && after.datasetId == task.datasetId && isUuid(after.id)
              && seen.insert(after.id).second && prior == patch.before
              && validWorkDate(after.date) && validWorkZone(after.zone)
              && after.recordedAt > 0 && isUuid(after.commandId), "Invalid or stale work patch.");
      validateTaskNote(after.note);
      require(after.voidedAt.has_value() == after.voidedByCommandId.has_value()
              && (!after.voidedAt || (*after.voidedAt >= after.recordedAt && *after.voidedByCommandId == commandId)),
              "Invalid work void state.");
      if (prior) {
         auto expected = *prior;
         expected.voidedAt = after.voidedAt;
         expected.voidedByCommandId = after.voidedByCommandId;
         expected.localRevision = nextRevision(prior->localRevision);
         require(expected == after && prior->kind != WorkKind::CORRECTION, "Work history payload is immutable.");
         *found = after;
      } else {
         require(after.localRevision == 1 && after.commandId == commandId && !after.voidedAt
                 && (after.kind == WorkKind::CORRECTION) == after.correctsEntryId.has_value(), "Invalid new work record.");
         if (after.correctsEntryId) {
            const auto *target = findWorkEntry(snapshot, *after.correctsEntryId);
            require(target && target->taskId == task.id && target->date == after.date && progress(target->kind),
                    "Work correction target is unavailable.");
         }
         snapshot.workEntries.push_back(after);
      }
   }
   std::set<std::string> quickDays;
   for (const auto &entry : snapshot.workEntries) {
      if (entry.taskId == task.id && entry.kind == WorkKind::QUICK && !entry.voidedAt) {
         require(quickDays.insert(entry.date).second, "A live quick marker already exists for the work date.");
      }
   }
   if (changes.afterDay) {
      const auto &day = *changes.afterDay;
      const auto found = std::ranges::find_if(snapshot.dispositions, [&](const auto &item) {
         return item.taskId == task.id && item.date == day.date;
      });
      const auto prior = found == snapshot.dispositions.end() ? std::nullopt : std::optional(*found);
      require(day.taskId == task.id && day.datasetId == task.datasetId && prior == changes.beforeDay
              && day.date == changes.day.date && validWorkZone(day.zone) && day.lastCommandId == commandId
              && day.updatedAt > 0 && day.localRevision == (prior ? nextRevision(prior->localRevision) : 1)
              && (!day.closureCommandId || isUuid(*day.closureCommandId)), "Invalid or stale day disposition.");
      if (prior) { *found = day; }
      else { snapshot.dispositions.push_back(day); }
   }
}

WorkspaceReceipt CommandService::execute(const DailyCommand &command) {
   return executePrepared([&](const WorkspaceSnapshot &snapshot) {
      require(snapshot.schemaVersion == 3, "Daily tracking requires schema 3.");
      validateDay(command.day);
      const auto before = requireEntity(snapshot, {EntityKind::TASK, command.taskId}, command.expectedRevision);
      const auto &task = std::get<Task>(before);
      require(!task.deletedAt, "Task is removed.");
      validateChange(snapshot, before, false);
      const auto *prior = findDayDisposition(snapshot, task.id, command.day.date);
      const bool closed = prior && prior->closureCommandId;
      const auto quick = std::ranges::find_if(snapshot.workEntries, [&](const auto &entry) {
         return entry.taskId == task.id && entry.date == command.day.date
             && entry.kind == WorkKind::QUICK && !entry.voidedAt;
      });
      const bool editHistory = command.operation == DailyOperation::CORRECT || command.operation == DailyOperation::UNMARK;
      require(editHistory || task.status == TaskStatus::ACTIVE, "Reopen the task before recording new work.");
      const auto empty = [&]() { WorkspaceReceipt result; result.noChange = true; return result; };
      if (command.operation == DailyOperation::MARK && quick != snapshot.workEntries.end()) { return empty(); }
      if (command.operation == DailyOperation::DONE_TODAY && closed) { return empty(); }
      if (command.operation == DailyOperation::RESUME_TODAY && !closed) { return empty(); }
      if (command.operation == DailyOperation::UNMARK && quick == snapshot.workEntries.end()) { return empty(); }
      if (command.operation == DailyOperation::MARK || command.operation == DailyOperation::ADD_SESSION) {
         require(!closed, "Resume Today before recording new work.");
      }
      const auto operation = editHistory ? CommandOperation::CORRECT_WORK
         : command.operation == DailyOperation::DONE_TODAY ? CommandOperation::DAY_CLOSE
         : command.operation == DailyOperation::RESUME_TODAY ? CommandOperation::DAY_RESUME : CommandOperation::WORK;
      auto result = receipt(operation, before, task, 0, snapshot);
      result.issuedAt = command.day.issuedAt;
      auto &updatedTask = std::get<Task>(result.after);
      updatedTask.updatedAt = std::max(updatedTask.updatedAt, result.issuedAt);
      result.daily.emplace();
      result.daily->day = command.day;
      const auto add = [&](WorkKind kind, const WorkDay &day, std::optional<std::string> note = {}) {
         result.daily->work.push_back({{}, newEntry(result, day, generateId(), kind, std::move(note))});
      };
      switch (command.operation) {
         case DailyOperation::MARK: add(WorkKind::QUICK, command.day); break;
         case DailyOperation::ADD_SESSION: add(WorkKind::SESSION, command.day, command.note); break;
         case DailyOperation::UNMARK: changeVoid(result, *quick, true, generateId()); break;
         case DailyOperation::CORRECT: {
            const auto *target = command.entryId ? findWorkEntry(snapshot, *command.entryId) : nullptr;
            require(target && target->taskId == task.id && progress(target->kind) && !target->voidedAt,
                    "The work entry is no longer correctable.");
            const WorkDay original{target->date, target->zone, command.day.issuedAt};
            result.daily->day = original;
            changeVoid(result, *target, true, generateId());
            if (command.replace) { add(WorkKind::SESSION, original, command.note); }
            break;
         }
         case DailyOperation::DONE_TODAY:
         case DailyOperation::RESUME_TODAY: {
            const bool close = command.operation == DailyOperation::DONE_TODAY;
            if (close && !workedOn(snapshot, task.id, command.day.date)) { add(WorkKind::CLOSURE, command.day); }
            if (prior) { result.daily->beforeDay = *prior; }
            result.daily->afterDay = DayDisposition{task.datasetId, task.id, command.day.date, command.day.zone,
               close ? std::optional(result.id) : std::nullopt, result.id, std::get<Task>(result.after).updatedAt,
               prior ? nextRevision(prior->localRevision) : 1};
            break;
         }
         default: throw std::invalid_argument("Unknown daily work command.");
      }
      auto checked = snapshot;
      applyDailyChanges(checked, *result.daily, std::get<Task>(result.after), result.id);
      return result;
   });
}

void CommandService::prepareLifecycleWork(WorkspaceReceipt &result, const TaskCommand &command,
                                          const WorkspaceSnapshot &snapshot) {
   const auto day = command.workDay ? *command.workDay : utcWorkDay(result.issuedAt);
   validateDay(day);
   result.issuedAt = day.issuedAt;
   auto &task = std::get<Task>(result.after);
   task.updatedAt = std::max(task.updatedAt, day.issuedAt);
   result.daily.emplace();
   result.daily->day = day;
   if (command.operation == TaskOperation::COMPLETE) {
      task.completedAt = std::max(*task.completedAt, day.issuedAt);
      result.daily->work.push_back({{}, newEntry(result, day, generateId(), WorkKind::COMPLETION)});
   }
   auto checked = snapshot;
   applyDailyChanges(checked, *result.daily, std::get<Task>(result.after), result.id);
}

WorkspaceReceipt CommandService::compensateDaily(const WorkspaceReceipt &original, const WorkspaceSnapshot &snapshot,
                                                  bool forward, const std::string &lastCommandId) {
   const auto key = entityKey(original.after);
   const auto current = requireEntity(snapshot, key, knownRevisions.at(key));
   for (const auto &dependency : original.dependencies) {
      const auto known = knownRevisions.find(dependency.key);
      requireEntity(snapshot, dependency.key, known == knownRevisions.end() ? dependency.revision : known->second);
   }
   auto task = std::get<Task>(current);
   if (original.changedFields & LIFECYCLE) {
      const auto &target = std::get<Task>(forward ? original.after : *original.before);
      task.status = target.status;
      task.completedAt = target.completedAt;
   }
   auto result = receipt(forward ? CommandOperation::REDO : CommandOperation::UNDO, current,
                         task, original.changedFields, snapshot);
   validateChange(snapshot, result.after, true);
   result.daily.emplace();
   result.daily->day = original.daily->day;
   if (forward) { result.reappliesCommandId = original.id; }
   else { result.compensatesCommandId = lastCommandId; }

   for (const auto &patch : original.daily->work) {
      if (patch.after.kind == WorkKind::CORRECTION) { continue; }
      const auto *entry = findWorkEntry(snapshot, patch.after.id);
      const bool initiallyVoided = !patch.before || patch.before->voidedAt.has_value();
      const bool finallyVoided = patch.after.voidedAt.has_value();
      require(entry && entry->taskId == task.id && entry->voidedAt.has_value() == (forward ? initiallyVoided : finallyVoided),
              "Work history changed. Reload before retrying compensation.");
      changeVoid(result, *entry, forward ? finallyVoided : initiallyVoided, generateId());
   }
   if (original.daily->afterDay) {
      const auto *day = findDayDisposition(snapshot, task.id, result.daily->day.date);
      const auto &expected = forward ? original.daily->beforeDay : original.daily->afterDay;
      const auto &target = forward ? original.daily->afterDay : original.daily->beforeDay;
      require(day && day->closureCommandId == (expected ? expected->closureCommandId : std::nullopt),
              "Day disposition changed. Reload before retrying compensation.");
      result.daily->beforeDay = *day;
      result.daily->afterDay = DayDisposition{task.datasetId, task.id, day->date,
         target ? target->zone : result.daily->day.zone, target ? target->closureCommandId : std::nullopt,
         result.id, std::get<Task>(result.after).updatedAt, nextRevision(day->localRevision)};
   }
   auto checked = snapshot;
   applyDailyChanges(checked, *result.daily, std::get<Task>(result.after), result.id);
   return result;
}

}

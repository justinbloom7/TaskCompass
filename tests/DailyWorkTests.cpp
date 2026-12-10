// SPDX-License-Identifier: GPL-3.0-or-later
#include "MemoryWorkspaceRepository.h"
#include "application/CommandService.h"
#include "infrastructure/storage/WorkspaceCodec.h"

#include <QJsonDocument>
#include <iostream>
#include <source_location>

using namespace taskcompass;

namespace {

void check(bool value, std::source_location here = std::source_location::current()) {
   if (!value) { throw std::runtime_error("Daily work assertion failed at line " + std::to_string(here.line())); }
}

template<typename Run>
void rejects(Run run, std::source_location here = std::source_location::current()) {
   try { run(); }
   catch (const std::exception &) { return; }
   throw std::runtime_error("Expected a daily work rejection at line " + std::to_string(here.line()));
}

std::string id(int n) {
   std::string number = std::to_string(n);
   return "a0000000-0000-4000-8000-" + std::string(12 - number.size(), '0') + number;
}

struct Fixture {
   MemoryWorkspaceRepository repo;
   Timestamp clock = 1735689600000LL;
   int nextId = 20;
   WorkDay day{"2024-12-31", "America/Denver", clock};
   CommandService service{repo, id(1), [&] { return clock; }, [&] { return id(++nextId); }};

   Fixture() {
      repo.snapshot.schemaVersion = 3;
      Task task;
      task.id = id(2);
      task.datasetId = id(1);
      task.title = "Task";
      task.createdAt = task.updatedAt = 1000;
      task.localRevision = 1;
      repo.snapshot.tasks.push_back(task);
   }
   const Task &task() const { return repo.snapshot.tasks.front(); }
   bool worked() const { return workedOn(repo.snapshot, task().id, day.date); }
   WorkspaceReceipt execute(DailyOperation operation, std::optional<std::string> note = {},
                            std::optional<std::string> entry = {}, bool replace = false) {
      return service.execute(DailyCommand{operation, task().id, task().localRevision, day, note, entry, replace});
   }
   void lifecycle(TaskOperation operation) {
      TaskCommand command{operation, task().id, task().localRevision, {}, {}};
      command.workDay = day;
      service.execute(command);
   }
};

void workAndCorrections() {
   Fixture f;
   check(validWorkDate("2024-02-29") && !validWorkDate("2023-02-29") && !validWorkDate("2024-+2-01"));
   check(!validWorkDate("0999-01-01") && !validWorkDate("2024-04-31") && utcWorkDay(f.clock).date == "2025-01-01");
   const auto session = f.execute(DailyOperation::ADD_SESSION, "α first").daily->work.front().after.id;
   f.execute(DailyOperation::ADD_SESSION, "second");
   const auto change = f.execute(DailyOperation::CORRECT, "updated", session, true);
   check(change.daily->work.size() == 3);
   check(findWorkEntry(f.repo.snapshot, session)->note == "α first");
   const auto replacement = change.daily->work.back().after;
   check(replacement.date == f.day.date && replacement.zone == f.day.zone && replacement.note == "updated");
   check(decodeWorkEntry(encodeWorkEntry(replacement)) == replacement);
   auto allocationLinked = replacement;
   allocationLinked.allocationId = id(19);
   check(decodeWorkEntry(encodeWorkEntry(allocationLinked)) == allocationLinked);
   auto invalid = encodeWorkEntry(replacement);
   invalid["voidedAt"] = "1735689600000";
   rejects([&] { decodeWorkEntry(invalid); });
   invalid = encodeWorkEntry(allocationLinked);
   invalid["allocationId"] = "not-a-uuid";
   rejects([&] { decodeWorkEntry(invalid); });

   const auto oldDate = f.day.date;
   f.day = {"2025-01-01", "Asia/Tokyo", f.clock + 1000};
   check(!f.worked());
   f.service.undo();
   check(!findWorkEntry(f.repo.snapshot, session)->voidedAt && findWorkEntry(f.repo.snapshot, replacement.id)->voidedAt);
   const auto undone = f.repo.receipts.back();
   check(undone.daily->day.date == oldDate && undone.daily->work.size() == 4);
   f.service.redo();
   check(findWorkEntry(f.repo.snapshot, session)->voidedAt && !findWorkEntry(f.repo.snapshot, replacement.id)->voidedAt);
   const auto redo = f.repo.receipts.back();
   const auto json = QJsonDocument::fromJson(encodeReceiptSnapshot(redo, false, 3).toUtf8()).object();
   check(json["daily"].toObject()["date"].toString() == QString::fromStdString(oldDate));
   check(f.repo.snapshot.workEntries.size() == 8);
}

void taskDatesAndLifecycle() {
   Fixture f;
   const auto edit = [&](TaskType type, std::optional<std::string> date) {
      TaskCommand command{TaskOperation::EDIT, f.task().id, f.task().localRevision, f.task().title, {}};
      command.typeChange = type;
      command.dueDateChange.emplace(date);
      return f.service.execute(command);
   };
   check(f.task().type == TaskType::CONSUMABLE && !f.task().dueDate);
   edit(TaskType::CONSUMABLE, "2024-12-20");
   const auto before = f.repo.snapshot;
   f.repo.failAfter = 0;
   rejects([&] { f.lifecycle(TaskOperation::DONE_TODAY); });
   check(f.repo.snapshot == before);
   f.repo.failAfter = -1;
   f.lifecycle(TaskOperation::DONE_TODAY);
   check(!f.task().dueDate && f.task().status == TaskStatus::ACTIVE && f.repo.snapshot.workEntries.empty());
   check(f.repo.receipts.back().scheduledOn == f.day);
   const auto count = f.repo.receipts.size();
   f.lifecycle(TaskOperation::DONE_TODAY);
   check(f.repo.receipts.size() == count);
   f.service.undo();
   check(f.task().dueDate == "2024-12-20");
   f.lifecycle(TaskOperation::COMPLETE);
   check(f.task().dueDate == "2024-12-20" && f.task().status == TaskStatus::COMPLETED && !f.worked());
   rejects([&] { edit(TaskType::REPEATABLE, {}); });
   f.lifecycle(TaskOperation::REOPEN);
   check(f.task().dueDate == "2024-12-20" && f.task().status == TaskStatus::ACTIVE);
   edit(TaskType::REPEATABLE, "2024-12-20");
   rejects([&] { f.lifecycle(TaskOperation::COMPLETE); });
   f.lifecycle(TaskOperation::DONE_TODAY);
   check(f.task().dueDate == "2025-01-01");
   const auto repeatableCount = f.repo.receipts.size();
   f.lifecycle(TaskOperation::DONE_TODAY);
   check(f.task().dueDate == "2025-01-01" && f.repo.receipts.size() == repeatableCount);
   f.day = {"2025-01-02", "Asia/Tokyo", f.clock + 1000};
   f.service.undo();
   check(f.task().dueDate == "2024-12-20");
   f.service.redo();
   check(f.task().dueDate == "2025-01-01");
   check(nextDailyDate("2024-02-28") == "2024-02-29" && nextDailyDate("2024-02-29") == "2024-03-01");
   rejects([&] { nextDailyDate("9999-12-31"); });
   rejects([&] { edit(TaskType::REPEATABLE, "2025-02-29"); });
   edit(TaskType::CONSUMABLE, {});
   check(!f.task().dueDate);
   f.service.undo();
   check(f.task().type == TaskType::REPEATABLE && f.task().dueDate == "2025-01-01");
   check(std::get<Task>(decodeEntity(encodeEntity(f.task()), 3)) == f.task());
   CommandService reopened(f.repo, id(1), [&] { return f.clock; }, [&] { return id(++f.nextId); });
   check(reopened.read().tasks.front().dueDate == f.task().dueDate && !reopened.canUndo());

   Fixture legacy;
   legacy.repo.snapshot.schemaVersion = 2;
   rejects([&] { legacy.lifecycle(TaskOperation::DONE_TODAY); });
   legacy.lifecycle(TaskOperation::COMPLETE);
   check(legacy.repo.snapshot.workEntries.empty() && !legacy.repo.receipts.back().daily);
}

void historicalCorrection() {
   Fixture f;
   const auto marker = f.execute(DailyOperation::ADD_SESSION).daily->work.front().after;
   f.day = {"2025-01-01", "Asia/Tokyo", f.clock + 1000};
   f.clock -= 100;
   const auto correction = f.execute(DailyOperation::CORRECT, {}, marker.id);
   const auto *saved = findWorkEntry(f.repo.snapshot, marker.id);
   check(saved && saved->voidedAt && *saved->voidedAt >= saved->recordedAt);
   check(correction.daily->day.date == marker.date && correction.daily->day.zone == marker.zone);
   check(!workedOn(f.repo.snapshot, f.task().id, marker.date));
   f.service.undo();
   check(workedOn(f.repo.snapshot, f.task().id, marker.date));
   f.service.redo();
   check(!workedOn(f.repo.snapshot, f.task().id, marker.date));
}

void conflicts() {
   Fixture f;
   const auto stale = f.task().localRevision;
   f.execute(DailyOperation::ADD_SESSION);
   const auto before = f.repo.snapshot;
   rejects([&] { f.service.execute(DailyCommand{DailyOperation::ADD_SESSION, f.task().id, stale, f.day}); });
   check(f.repo.snapshot == before);
   CommandService concurrent(f.repo, id(1), [&] { return f.clock; }, [&] { return id(++f.nextId); });
   concurrent.execute(DailyCommand{DailyOperation::ADD_SESSION, f.task().id, f.task().localRevision, f.day});
   const auto changed = f.repo.snapshot;
   rejects([&] { f.service.undo(); });
   check(f.repo.snapshot == changed && f.service.canUndo());
}

}

int main() {
   try {
      workAndCorrections();
      taskDatesAndLifecycle();
      historicalCorrection();
      conflicts();
      return 0;
   } catch (const std::exception &error) {
      std::cerr << error.what() << '\n';
      return 1;
   }
}

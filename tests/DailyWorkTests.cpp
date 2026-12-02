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
void rejects(Run run) {
   try { run(); }
   catch (const std::exception &) { return; }
   throw std::runtime_error("Expected a daily work rejection.");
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
   bool closed() const {
      const auto *record = findDayDisposition(repo.snapshot, task().id, day.date);
      return record && record->closureCommandId;
   }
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
   const auto mark = f.execute(DailyOperation::MARK);
   const auto quick = mark.daily->work.front().after.id;
   check(f.worked() && f.task().status == TaskStatus::ACTIVE);
   check(f.execute(DailyOperation::MARK).noChange && f.repo.receipts.size() == 1);
   const auto session = f.execute(DailyOperation::ADD_SESSION, "α first").daily->work.front().after.id;
   f.execute(DailyOperation::ADD_SESSION, "second");
   f.execute(DailyOperation::UNMARK);
   check(f.worked() && findWorkEntry(f.repo.snapshot, quick)->voidedAt);
   check(f.execute(DailyOperation::UNMARK).noChange);
   f.execute(DailyOperation::DONE_TODAY);
   check(f.closed() && f.worked());
   rejects([&] { f.execute(DailyOperation::ADD_SESSION); });
   const auto change = f.execute(DailyOperation::CORRECT, "updated", session, true);
   check(f.closed() && change.daily->work.size() == 3);
   check(findWorkEntry(f.repo.snapshot, session)->note == "α first");
   const auto replacement = change.daily->work.back().after;
   check(replacement.date == f.day.date && replacement.zone == f.day.zone && replacement.note == "updated");
   check(decodeWorkEntry(encodeWorkEntry(replacement)) == replacement);
   auto invalid = encodeWorkEntry(replacement);
   invalid["voidedAt"] = "1735689600000";
   rejects([&] { decodeWorkEntry(invalid); });

   const auto oldDate = f.day.date;
   f.day = {"2025-01-01", "Asia/Tokyo", f.clock + 1000};
   check(!f.worked() && !f.closed());
   f.service.undo();
   check(!findWorkEntry(f.repo.snapshot, session)->voidedAt && findWorkEntry(f.repo.snapshot, replacement.id)->voidedAt);
   const auto undone = f.repo.receipts.back();
   check(undone.daily->day.date == oldDate && undone.daily->work.size() == 4);
   f.service.redo();
   check(findWorkEntry(f.repo.snapshot, session)->voidedAt && !findWorkEntry(f.repo.snapshot, replacement.id)->voidedAt);
   const auto redo = f.repo.receipts.back();
   const auto json = QJsonDocument::fromJson(encodeReceiptSnapshot(redo, false, 3).toUtf8()).object();
   check(json["daily"].toObject()["date"].toString() == QString::fromStdString(oldDate));
   check(f.repo.snapshot.workEntries.size() == 10);
}

void dispositionAndLifecycle() {
   Fixture f;
   const auto before = f.repo.snapshot;
   f.repo.failAfter = 0;
   rejects([&] { f.execute(DailyOperation::DONE_TODAY); });
   check(f.repo.snapshot == before && f.repo.receipts.empty());
   f.repo.failAfter = -1;
   const auto done = f.execute(DailyOperation::DONE_TODAY);
   check(f.closed() && f.worked() && done.daily->work.front().after.kind == WorkKind::CLOSURE);
   check(decodeDayDisposition(encodeDayDisposition(*done.daily->afterDay)) == *done.daily->afterDay);
   check(f.execute(DailyOperation::DONE_TODAY).noChange);
   f.service.undo();
   check(!f.closed() && !f.worked());
   f.service.redo();
   check(f.closed() && f.worked());
   f.execute(DailyOperation::RESUME_TODAY);
   check(!f.closed() && f.worked() && f.execute(DailyOperation::RESUME_TODAY).noChange);
   f.service.undo();
   check(f.closed() && f.worked());

   f.lifecycle(TaskOperation::COMPLETE);
   check(f.task().status == TaskStatus::COMPLETED && f.closed());
   const auto event = f.repo.receipts.back().daily->work.front().after;
   check(event.kind == WorkKind::COMPLETION);
   f.lifecycle(TaskOperation::REOPEN);
   check(f.task().status == TaskStatus::ACTIVE && f.closed() && !findWorkEntry(f.repo.snapshot, event.id)->voidedAt);
   f.service.undo();
   check(f.task().status == TaskStatus::COMPLETED);
   f.service.undo();
   check(f.task().status == TaskStatus::ACTIVE && findWorkEntry(f.repo.snapshot, event.id)->voidedAt && f.closed());
   f.service.redo();
   check(f.task().status == TaskStatus::COMPLETED && !findWorkEntry(f.repo.snapshot, event.id)->voidedAt);

   Fixture completionOnly;
   completionOnly.lifecycle(TaskOperation::COMPLETE);
   check(!completionOnly.worked());
   CommandService reopened(completionOnly.repo, id(1), [&] { return completionOnly.clock; }, [&] { return id(++completionOnly.nextId); });
   check(reopened.read().workEntries.size() == 1 && !reopened.canUndo());

   Fixture legacy;
   legacy.repo.snapshot.schemaVersion = 2;
   legacy.lifecycle(TaskOperation::COMPLETE);
   check(legacy.repo.snapshot.workEntries.empty() && !legacy.repo.receipts.back().daily);
}

void historicalCorrection() {
   Fixture f;
   const auto closed = f.execute(DailyOperation::DONE_TODAY);
   const auto marker = closed.daily->work.front().after;
   f.day = {"2025-01-01", "Asia/Tokyo", f.clock + 1000};
   f.clock -= 100;
   const auto correction = f.execute(DailyOperation::CORRECT, {}, marker.id);
   const auto *saved = findWorkEntry(f.repo.snapshot, marker.id);
   check(saved && saved->voidedAt && *saved->voidedAt >= saved->recordedAt);
   check(correction.daily->day.date == marker.date && correction.daily->day.zone == marker.zone);
   check(findDayDisposition(f.repo.snapshot, f.task().id, marker.date)->closureCommandId.has_value());
   check(!workedOn(f.repo.snapshot, f.task().id, marker.date));
   f.service.undo();
   check(workedOn(f.repo.snapshot, f.task().id, marker.date));
   f.service.redo();
   check(!workedOn(f.repo.snapshot, f.task().id, marker.date));
}

void conflicts() {
   Fixture f;
   const auto stale = f.task().localRevision;
   f.execute(DailyOperation::MARK);
   const auto before = f.repo.snapshot;
   rejects([&] { f.service.execute(DailyCommand{DailyOperation::DONE_TODAY, f.task().id, stale, f.day}); });
   check(f.repo.snapshot == before);
   CommandService concurrent(f.repo, id(1), [&] { return f.clock; }, [&] { return id(++f.nextId); });
   concurrent.execute(DailyCommand{DailyOperation::DONE_TODAY, f.task().id, f.task().localRevision, f.day});
   const auto changed = f.repo.snapshot;
   rejects([&] { f.service.undo(); });
   check(f.repo.snapshot == changed && f.service.canUndo());
}

}

int main() {
   try {
      workAndCorrections();
      dispositionAndLifecycle();
      historicalCorrection();
      conflicts();
      return 0;
   } catch (const std::exception &error) {
      std::cerr << error.what() << '\n';
      return 1;
   }
}

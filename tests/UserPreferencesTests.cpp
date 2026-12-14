// SPDX-License-Identifier: GPL-3.0-or-later
#include "application/PreferenceService.h"
#include "application/CommandService.h"
#include "MemoryWorkspaceRepository.h"
#include "infrastructure/storage/MariaDbPreferenceRepository.h"

#include <algorithm>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>

using namespace taskcompass;

namespace {

void check(bool condition, const char *message) {
   if (!condition) { throw std::runtime_error(message); }
}

template<typename Operation>
void rejects(Operation operation) {
   bool rejected = false;
   try { operation(); } catch (const std::exception &) { rejected = true; }
   check(rejected, "Expected preference operation to reject invalid input or conflict.");
}

class MemoryPreferences final : public PreferenceRepository {
public:
   ApplicationUser defaultIdentity{DEFAULT_APPLICATION_USER_ID, "Default", 100, 100, {}, 1};
   ApplicationUser secondIdentity{"00000000-0000-4000-8000-000000000040", "Second", 100, 100, {}, 1};
   DatasetPlanning settings{"86061cd6-37ba-4890-b6af-0ea86d53a44c", "America/Denver", 7, 31, {}, 100, 1};
   std::vector<UserPreference> rows;
   bool failPreferenceCommit = false;

   ApplicationUser defaultUser() override { return defaultIdentity; }
   std::optional<ApplicationUser> user(const std::string &userId) override {
      if (userId == defaultIdentity.id) { return defaultIdentity; }
      if (userId == secondIdentity.id) { return secondIdentity; }
      return {};
   }
   std::vector<UserPreference> preferences(const std::string &userId) override {
      std::vector<UserPreference> result;
      for (const auto &row : rows) { if (row.userId == userId) { result.push_back(row); } }
      return result;
   }
   void writePreferences(const std::vector<PreferenceMutation> &mutations) override {
      auto next = rows;
      for (const auto &mutation : mutations) {
         auto found = std::find_if(next.begin(), next.end(), [&](const auto &row) {
            return row.id == mutation.value.id && !row.deletedAt;
         });
         if (mutation.expectedRevision == 0) {
            check(found == next.end(), "Insert unexpectedly replaced an existing row.");
            next.push_back(mutation.value);
         } else {
            check(found != next.end() && found->localRevision == mutation.expectedRevision,
                  "Expected revision conflict in memory repository.");
            *found = mutation.value;
         }
      }
      if (failPreferenceCommit) { throw std::runtime_error("Injected atomic preference batch failure."); }
      rows = std::move(next);
   }
   DatasetPlanning planning(const std::string &datasetId) override {
      check(datasetId == settings.datasetId, "Wrong dataset planning target.");
      return settings;
   }
   DatasetPlanning updatePlanning(const DatasetPlanning &value, std::int64_t expectedRevision) override {
      check(settings.localRevision == expectedRevision, "Planning revision conflict.");
      settings = value;
      return settings;
   }
};

UserPreference pref(std::string id, PreferenceScope scope, std::string json, std::int64_t revision = 1) {
   return {std::move(id), DEFAULT_APPLICATION_USER_ID, std::move(scope), "taskList.columns.v1", 1,
           std::move(json), 100, 100, {}, revision};
}

void validationAndResolution() {
   const std::string dataset = "86061cd6-37ba-4890-b6af-0ea86d53a44c";
   auto user = ApplicationUser{DEFAULT_APPLICATION_USER_ID, "Default", 100, 100, {}, 1};
   validateApplicationUser(user);
   rejects([&] { auto invalid = user; invalid.localRevision = 0; validateApplicationUser(invalid); });
   validatePreferenceScope({});
   validatePreferenceScope({dataset, {}});
   validatePreferenceScope({{}, "desktop"});
   rejects([&] { validatePreferenceScope({dataset, "desktop"}); });
   rejects([&] { validatePreferenceScope({{}, "Desktop"}); });
   for (const auto &valid : {"null", "true", "42", "\"text\"", "[]", "{}", "[1,{\"x\":false}]"}) {
      check(MariaDbPreferenceRepository::isValidJsonValue(valid), "Valid typed JSON preference was rejected.");
   }
   for (const auto &invalid : {"", "{broken}", "1,2", "true false", "["}) {
      check(!MariaDbPreferenceRepository::isValidJsonValue(invalid), "Malformed or multiple JSON preference values were accepted.");
   }

   const auto global = pref("00000000-0000-4000-8000-000000000001", {}, "{\"columns\":[\"title\"]}");
   const auto datasetValue = pref("00000000-0000-4000-8000-000000000002", {dataset, {}}, "{\"columns\":[\"due\"]}");
   const auto appValue = pref("00000000-0000-4000-8000-000000000003", {{}, "desktop"}, "{\"columns\":[\"priority\"]}");
   std::vector<UserPreference> rows{global, datasetValue, appValue};
   check(resolvePreference(rows, DEFAULT_APPLICATION_USER_ID, dataset, "desktop", global.key) == appValue,
         "Application-specific preference did not override broader values.");
   check(resolvePreference(rows, DEFAULT_APPLICATION_USER_ID, dataset, {}, global.key) == datasetValue,
         "Dataset preference did not override user-wide value.");
   check(resolvePreference(rows, DEFAULT_APPLICATION_USER_ID, {}, {}, global.key) == global,
         "User-wide preference did not resolve without narrower scopes.");
   auto removed = datasetValue;
   removed.deletedAt = 110;
   removed.updatedAt = 110;
   removed.localRevision = 2;
   rows[1] = removed;
   check(resolvePreference(rows, DEFAULT_APPLICATION_USER_ID, dataset, {}, global.key) == global,
         "Removed override did not fall through to the broader user preference.");
}

void planningValidation() {
   DatasetPlanning planning{"86061cd6-37ba-4890-b6af-0ea86d53a44c", "America/Denver", 7, 31, {}, 100, 1};
   validateDatasetPlanning(planning);
   planning.dailyCapacity = 5;
   validateDatasetPlanning(planning);
   planning.dailyCapacity = 0;
   rejects([&] { validateDatasetPlanning(planning); });
   planning.dailyCapacity = {};
   planning.workingDayMask = 128;
   rejects([&] { validateDatasetPlanning(planning); });
   planning.workingDayMask = 31;
   planning.calendarZone = "UTC+05:00";
   rejects([&] { validateDatasetPlanning(planning); });
}

void serviceAndImportConflicts() {
   MemoryPreferences repository;
   unsigned nextIdentity = 100;
   PreferenceService service(repository, [&] {
      std::ostringstream id;
      id << "00000000-0000-4000-8000-" << std::setfill('0') << std::setw(12) << nextIdentity++;
      return id.str();
   });
   check(service.defaultUser().id == DEFAULT_APPLICATION_USER_ID, "Default user identity changed.");
   const std::string dataset = repository.settings.datasetId;
   auto initial = pref("00000000-0000-4000-8000-000000000010", {}, "{\"density\":\"compact\"}");
   service.save({{initial, 0}});
   auto imported = pref("00000000-0000-4000-8000-000000000011", {}, "{\"density\":\"comfortable\"}");
   imported.userId = "00000000-0000-4000-8000-000000000020";
   const auto sourceIdentity = imported.id;
   rejects([&] { service.importAuthoritative(DEFAULT_APPLICATION_USER_ID, {imported}, {}); });
   service.importAuthoritative(DEFAULT_APPLICATION_USER_ID, {imported},
      {{{}, imported.key, ImportConflictChoice::KEEP_EXISTING}});
   check(service.resolve(DEFAULT_APPLICATION_USER_ID, {}, {}, imported.key)->jsonValue == initial.jsonValue,
         "Keep-existing import decision overwrote shared preference.");
   service.importAuthoritative(DEFAULT_APPLICATION_USER_ID, {imported},
      {{{}, imported.key, ImportConflictChoice::USE_IMPORTED}});
   check(imported.id == sourceIdentity && imported.userId == "00000000-0000-4000-8000-000000000020",
         "Authoritative import modified the preserved source record.");
   const auto updated = service.resolve(DEFAULT_APPLICATION_USER_ID, {}, {}, imported.key);
   check(updated && updated->jsonValue == imported.jsonValue && updated->localRevision == 2,
         "Explicit authoritative import did not revision the target value.");
   auto localOnly = pref("00000000-0000-4000-8000-000000000012", {dataset, {}}, "[\"column-a\",\"column-b\"]");
   localOnly.userId = "00000000-0000-4000-8000-000000000020";
   service.importAuthoritative(DEFAULT_APPLICATION_USER_ID, {localOnly}, {});
   const auto localImported = service.resolve(DEFAULT_APPLICATION_USER_ID, dataset, {}, localOnly.key);
   check(localImported && localImported->userId == DEFAULT_APPLICATION_USER_ID
         && localImported->id != localOnly.id && localImported->jsonValue == localOnly.jsonValue,
         "New authoritative import did not map to target identity with a fresh row ID.");

   auto secondUserValue = pref("00000000-0000-4000-8000-000000000013", {}, "{\"density\":\"second-user\"}");
   secondUserValue.userId = repository.secondIdentity.id;
   service.save({{secondUserValue, 0}});
   check(service.resolve(repository.secondIdentity.id, {}, {}, secondUserValue.key)->jsonValue == secondUserValue.jsonValue
         && service.resolve(DEFAULT_APPLICATION_USER_ID, {}, {}, secondUserValue.key)->jsonValue == updated->jsonValue,
         "User-wide preferences leaked across stable user identities.");
   PreferenceService restartedService(repository, [] { return "00000000-0000-4000-8000-000000000099"; });
   check(restartedService.resolve(DEFAULT_APPLICATION_USER_ID, {}, {}, initial.key)->jsonValue == updated->jsonValue,
         "Shared repository preference did not persist across service instances.");

   auto unknownCompatible = pref("00000000-0000-4000-8000-000000000014", {dataset, {}}, "[\"future-value\",4]");
   unknownCompatible.key = "extensionFuture.v9";
   unknownCompatible.valueVersion = 7;
   service.save({{unknownCompatible, 0}});
   check(service.resolve(DEFAULT_APPLICATION_USER_ID, dataset, {}, unknownCompatible.key)->jsonValue == unknownCompatible.jsonValue,
         "Unknown compatible preference value was not preserved verbatim.");

   const auto beforeAtomicFailure = repository.rows;
   auto revisioned = *service.resolve(DEFAULT_APPLICATION_USER_ID, {}, {}, initial.key);
   const auto expectedRevision = revisioned.localRevision;
   revisioned.jsonValue = "{\"density\":\"updated\"}";
   revisioned.updatedAt = 130;
   revisioned.localRevision += 1;
   auto additional = pref("00000000-0000-4000-8000-000000000015", {}, "true");
   repository.failPreferenceCommit = true;
   rejects([&] { service.save({{revisioned, expectedRevision}, {additional, 0}}); });
   repository.failPreferenceCommit = false;
   check(repository.rows == beforeAtomicFailure,
         "Failed compound preference update left a partial write.");
   auto stale = revisioned;
   stale.localRevision = expectedRevision;
   rejects([&] { service.save({{stale, expectedRevision - 1}}); });
   service.removeOverride(*updated, 2, 120);
   check(!service.resolve(DEFAULT_APPLICATION_USER_ID, {}, {}, imported.key),
         "Removed sole override remained active.");

   auto settings = service.planning(dataset);
   settings.calendarZone = "Europe/Paris";
   settings.dailyCapacity = 8;
   settings.updatedAt = 200;
   settings.localRevision = 2;
   check(service.savePlanning(settings, 1).localRevision == 2, "Dataset planning revision did not advance.");
   rejects([&] { service.savePlanning(settings, 1); });
   rejects([&] { service.planning("00000000-0000-4000-8000-000000000041"); });
}

void contextCapacityIsRevisionedAndUndoable() {
   const std::string dataset = "86061cd6-37ba-4890-b6af-0ea86d53a44c";
   MemoryPreferences preferenceRepository;
   PreferenceService preferences(preferenceRepository, [] { return "00000000-0000-4000-8000-000000000050"; });
   auto presentation = pref("00000000-0000-4000-8000-000000000051", {}, "{\"sort\":\"title\"}");
   preferences.save({{presentation, 0}});
   const std::string contextId = "00000000-0000-4000-8000-000000000030";
   MemoryWorkspaceRepository repository;
   repository.snapshot.schemaVersion = 4;
   Context context{contextId, dataset, "Focus", "1", 100, 100, {}, {}, {}, 1};
   repository.snapshot.contexts.push_back(context);
   Timestamp now = 200;
   unsigned nextId = 200;
   CommandService commands(repository, dataset, [&] { return now++; }, [&] {
      std::ostringstream id;
      id << "00000000-0000-4000-8000-" << std::setfill('0') << std::setw(12) << nextId++;
      return id.str();
   });
   TaskCommand createTask;
   createTask.operation = TaskOperation::CREATE;
   createTask.title = "Preference independence";
   commands.execute(createTask);
   commands.undo();
   check(preferences.resolve(DEFAULT_APPLICATION_USER_ID, {}, {}, presentation.key)->jsonValue == presentation.jsonValue,
         "Task undo changed preference state outside task command history.");
   ContextCommand set;
   set.operation = ContextOperation::SET_CAPACITY;
   set.id = contextId;
   set.expectedRevision = 1;
   set.dailyCapacity = 8;
   const auto saved = commands.execute(set);
   check(saved.changedFields == DAILY_CAPACITY && saved.before.has_value()
         && std::get_if<Context>(&saved.after) && saved.patches.empty()
         && repository.snapshot.contexts.front().dailyCapacity == 8
         && repository.snapshot.contexts.front().localRevision == 2, "Context capacity was not committed as a revisioned change.");
   commands.undo();
   check(!repository.snapshot.contexts.front().dailyCapacity && repository.snapshot.contexts.front().localRevision == 3,
         "Undo did not restore the disabled context capacity.");
   commands.redo();
   check(repository.snapshot.contexts.front().dailyCapacity == 8 && repository.snapshot.contexts.front().localRevision == 4,
         "Redo did not reapply context capacity.");
   set.expectedRevision = 4;
   set.dailyCapacity = 0;
   rejects([&] { commands.execute(set); });
}

}

int main() {
   try {
      validationAndResolution();
      planningValidation();
      serviceAndImportConflicts();
      contextCapacityIsRevisionedAndUndoable();
      std::cout << "PASS: preference scopes, fallback, revision checks, planning validation, import decisions and context capacity undo/redo.\n";
      return 0;
   } catch (const std::exception &error) {
      std::cerr << "FAIL: " << error.what() << '\n';
      return 1;
   }
}

#pragma once

#include "application/TaskService.h"
#include "application/CommandService.h"
#include "application/PreferenceService.h"
#include <functional>
#include <memory>
#include <string>

// Composition owned entirely by the database worker. The opaque connection owner
// keeps Qt SQL types out of the application API and lets desktop tests use a fake.
struct PersistentTaskSession {
   std::shared_ptr<void> connectionLifetime;
   std::unique_ptr<taskcompass::TaskRepository> repository;
   std::unique_ptr<taskcompass::TaskService> service;
   std::unique_ptr<taskcompass::WorkspaceRepository> workspaceRepository;
   std::shared_ptr<const taskcompass::TimeZoneRules> timeZoneRules;
   std::unique_ptr<taskcompass::CommandService> commands;
   std::unique_ptr<taskcompass::PreferenceRepository> preferenceRepository;
   std::unique_ptr<taskcompass::PreferenceService> preferences;
   std::string datasetId;
   // Called before UI commands, startup reload and resume. The implementation
   // derives the current WorkDay from the freshly loaded persisted calendar zone.
   std::function<void()> reconcileCurrentDay;
};


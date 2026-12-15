#pragma once

#include "domain/Task.h"
#include "OrganizationCommand.h"
#include "DailyWork.h"

namespace taskcompass {

struct TaskPriorityCommand {
   std::string taskId;
   std::int64_t expectedRevision;
   std::int64_t priority;
};

enum class TaskOperation { CREATE, EDIT, COMPLETE, REOPEN, UNDO, REDO, DONE_TODAY };

struct TaskCommand {
   TaskOperation operation = TaskOperation::CREATE;
   std::string taskId;
   std::int64_t expectedRevision = 0;
   std::string title;
   std::optional<std::string> notes;
   std::optional<TaskOwner> ownerChange = {};
   bool allowArchivedDestination = false;
   std::optional<std::vector<RevisionCheck>> expectedWorkspace = {};
   std::optional<WorkDay> workDay = {};
   std::optional<TaskType> typeChange = {};
   std::optional<std::optional<std::string>> dueDateChange = {};
   std::optional<Deadline> deadlineChange = {};
   std::optional<std::string> allocationId = {};
   std::optional<std::string> initialScheduledDate = {};
   std::optional<std::optional<std::string>> initialContextId = {};
};

}

cmake_minimum_required(VERSION 3.21)
project(TaskCompassPrototype VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_AUTOMOC ON)

if(MSVC)
   add_compile_options(/utf-8 /W4)
else()
   add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(Qt6 6.2 REQUIRED COMPONENTS Widgets Sql)

add_library(PrototypeDesktop STATIC
            src/desktop/MainWindow.cpp
            src/desktop/MainWindow.h
            src/desktop/models/SampleTask.h
            src/desktop/models/TaskTableModel.cpp
            src/desktop/models/TaskTableModel.h
            src/desktop/models/TaskFilterModel.cpp
            src/desktop/models/TaskFilterModel.h
            src/desktop/dialogs/TaskEditDialog.cpp
            src/desktop/dialogs/TaskEditDialog.h)
target_include_directories(PrototypeDesktop PUBLIC src)
target_link_libraries(PrototypeDesktop PUBLIC Qt6::Widgets)

add_executable(TaskCompassPrototype src/desktop/Main.cpp)
target_link_libraries(TaskCompassPrototype PRIVATE PrototypeDesktop)

include(CTest)
if(BUILD_TESTING)
   find_package(Python3 QUIET COMPONENTS Interpreter)
   if(Python3_Interpreter_FOUND)
      add_test(NAME DatabaseSchemaTests COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/DatabaseSchemaTests.py")
      add_test(NAME ReviewBackupTests COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/ReviewBackupTests.py")
      add_test(NAME Phase14RehearsalChecks COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase14RehearsalChecks.py")
      add_test(NAME StageHLinuxAcceptanceTests COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/StageHLinuxAcceptanceTests.py")
   endif()
endif()

add_executable(TaskCompassDbDiagnostic src/infrastructure/storage/MariaDbDiagnostic.cpp)
target_link_libraries(TaskCompassDbDiagnostic PRIVATE Qt6::Sql)

if(BUILD_TESTING)
   find_package(Qt6 6.2 REQUIRED COMPONENTS Test)
   add_executable(PrototypeTests tests/PrototypeTests.cpp)
   target_link_libraries(PrototypeTests PRIVATE PrototypeDesktop Qt6::Test)
   add_dependencies(PrototypeTests TaskCompassDbDiagnostic)
   add_test(NAME PrototypeTests
            COMMAND PrototypeTests $<TARGET_FILE:TaskCompassDbDiagnostic>)
   add_test(NAME GuiStartup COMMAND TaskCompassPrototype --smoke-test)
   find_program(TASKCOMPASS_BASH_EXECUTABLE NAMES bash)
   if(TASKCOMPASS_BASH_EXECUTABLE)
      # MSYS2 mock suites launch many short-lived shell processes; Windows startup
      # overhead is substantially higher than Linux. Keep finite, platform-sized limits.
      if(WIN32)
         set(TASKCOMPASS_SHELL_TEST_TIMEOUT 180)
         set(TASKCOMPASS_PHASE11_SCRIPT_TIMEOUT 180)
      else()
         set(TASKCOMPASS_SHELL_TEST_TIMEOUT 30)
         set(TASKCOMPASS_PHASE11_SCRIPT_TIMEOUT 60)
      endif()
      add_test(NAME DevDatabaseScripts
               COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/DevDatabaseScripts.test.sh")
      set_tests_properties(DevDatabaseScripts PROPERTIES TIMEOUT ${TASKCOMPASS_SHELL_TEST_TIMEOUT})
      add_test(NAME IntegrationDatabaseScripts
               COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/IntegrationDatabaseScripts.test.sh")
      set_tests_properties(IntegrationDatabaseScripts PROPERTIES TIMEOUT ${TASKCOMPASS_SHELL_TEST_TIMEOUT})
      add_test(NAME Phase12ValidationScripts COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12ValidationScripts.test.sh")
      set_tests_properties(Phase12ValidationScripts PROPERTIES TIMEOUT ${TASKCOMPASS_PHASE11_SCRIPT_TIMEOUT})
      add_test(NAME Phase12BackupScripts COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12BackupScripts.test.sh")
      set_tests_properties(Phase12BackupScripts PROPERTIES TIMEOUT ${TASKCOMPASS_PHASE11_SCRIPT_TIMEOUT})
      if(Python3_Interpreter_FOUND)
         add_test(NAME Phase12RestoreScripts COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12RestoreScripts.test.sh")
         set_tests_properties(Phase12RestoreScripts PROPERTIES TIMEOUT ${TASKCOMPASS_PHASE11_SCRIPT_TIMEOUT}
                              ENVIRONMENT "TASKCOMPASS_TEST_PYTHON=${Python3_EXECUTABLE}")
         if(WIN32)
            find_program(TASKCOMPASS_POWERSHELL_EXECUTABLE NAMES powershell.exe powershell REQUIRED)
            add_test(NAME Phase12BackupAclPolicyTests COMMAND "${TASKCOMPASS_POWERSHELL_EXECUTABLE}" -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12BackupAclPolicyTests.ps1")
            set_tests_properties(Phase12BackupAclPolicyTests PROPERTIES TIMEOUT 30)
            add_test(NAME Phase12RestoreAclTests COMMAND "${TASKCOMPASS_POWERSHELL_EXECUTABLE}" -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12RestoreAclTests.ps1")
            set_tests_properties(Phase12RestoreAclTests PROPERTIES TIMEOUT 30)
         endif()
         add_test(NAME Phase12Schema2RestoreTests COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12Schema2RestoreTests.py")
         set_tests_properties(Phase12Schema2RestoreTests PROPERTIES TIMEOUT 90)
         add_test(NAME Phase12Schema2BackupTests COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12Schema2BackupTests.py")
         set_tests_properties(Phase12Schema2BackupTests PROPERTIES TIMEOUT 30)
         add_test(NAME Phase12Schema2BackupScripts COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12Schema2BackupScripts.test.sh")
         set_tests_properties(Phase12Schema2BackupScripts PROPERTIES TIMEOUT 600
                              ENVIRONMENT "TASKCOMPASS_TEST_PYTHON=${Python3_EXECUTABLE}")
         add_test(NAME EnvironmentReportTests COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/EnvironmentReportTests.py")
         set_tests_properties(EnvironmentReportTests PROPERTIES TIMEOUT 30)
         add_test(NAME GuiAcceptanceEvidenceTests COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/GuiAcceptanceEvidenceTests.py")
         set_tests_properties(GuiAcceptanceEvidenceTests PROPERTIES TIMEOUT 30)
         add_test(NAME Phase12GuiAcceptanceScripts COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12GuiAcceptanceScripts.test.sh")
         set_tests_properties(Phase12GuiAcceptanceScripts PROPERTIES TIMEOUT 360
                              ENVIRONMENT "TASKCOMPASS_TEST_PYTHON=${Python3_EXECUTABLE}")
         add_test(NAME Schema2DdlComparison COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Schema2DdlComparison.test.sh")
         set_tests_properties(Schema2DdlComparison PROPERTIES TIMEOUT 30)
         add_test(NAME Phase12ReviewedCompletionScripts COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12ReviewedCompletionScripts.test.sh")
         set_tests_properties(Phase12ReviewedCompletionScripts PROPERTIES TIMEOUT 360
                              ENVIRONMENT "TASKCOMPASS_TEST_PYTHON=${Python3_EXECUTABLE}")
         add_test(NAME Phase12UpgradeInspectionScripts COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12UpgradeInspectionScripts.test.sh")
         set_tests_properties(Phase12UpgradeInspectionScripts PROPERTIES TIMEOUT 180
                              ENVIRONMENT "TASKCOMPASS_TEST_PYTHON=${Python3_EXECUTABLE}")
         add_test(NAME Phase12DevelopmentUpgradeScripts COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12DevelopmentUpgradeScripts.test.sh")
         set_tests_properties(Phase12DevelopmentUpgradeScripts PROPERTIES TIMEOUT 600
                              ENVIRONMENT "TASKCOMPASS_TEST_PYTHON=${Python3_EXECUTABLE}")
         add_test(NAME Phase12RuntimeRehearsalScripts COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12RuntimeRehearsalScripts.test.sh")
         set_tests_properties(Phase12RuntimeRehearsalScripts PROPERTIES TIMEOUT 360
                              ENVIRONMENT "TASKCOMPASS_TEST_PYTHON=${Python3_EXECUTABLE}")
         add_test(NAME Phase12MigrationRehearsalScripts COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase12MigrationRehearsalScripts.test.sh")
         # Many one-shot positive/negative stages, including streamed admin sessions.
         if(WIN32)
            set(TASKCOMPASS_REHEARSAL_SCRIPT_TIMEOUT 360)
         else()
            set(TASKCOMPASS_REHEARSAL_SCRIPT_TIMEOUT 120)
         endif()
         set_tests_properties(Phase12MigrationRehearsalScripts PROPERTIES TIMEOUT ${TASKCOMPASS_REHEARSAL_SCRIPT_TIMEOUT}
                              ENVIRONMENT "TASKCOMPASS_TEST_PYTHON=${Python3_EXECUTABLE}")
      endif()
      add_test(NAME Phase11ValidationScripts
               COMMAND "${TASKCOMPASS_BASH_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/Phase11ValidationScripts.test.sh")
      set_tests_properties(Phase11ValidationScripts PROPERTIES TIMEOUT ${TASKCOMPASS_PHASE11_SCRIPT_TIMEOUT})
   else()
      message(STATUS "Bash unavailable: skipping database helper mock tests")
   endif()
   set_tests_properties(PrototypeTests GuiStartup PROPERTIES
                        ENVIRONMENT "QT_QPA_PLATFORM=offscreen"
                        TIMEOUT 30)
endif()

# Phase 1.1: standard-C++ core, Qt SQL adapter and separate persistent desktop.
add_library(TaskCore STATIC src/domain/Task.cpp src/domain/Allocation.cpp src/domain/OrganizationRules.cpp src/domain/FractionalRank.cpp src/domain/Context.cpp
            src/domain/Calendar.cpp src/domain/Deadline.cpp src/domain/AllocationDates.cpp src/domain/UserPreferences.cpp
            src/application/CommandService.cpp src/application/ContextCommands.cpp src/application/DailyWork.cpp src/application/TaskService.cpp
            src/application/PreferenceService.cpp src/application/Workload.cpp)
set_target_properties(TaskCore PROPERTIES AUTOMOC OFF)
target_include_directories(TaskCore PUBLIC src)

add_library(TaskCalendarQt STATIC src/infrastructure/calendar/QtTimeZoneRules.cpp)
set_target_properties(TaskCalendarQt PROPERTIES AUTOMOC OFF)
target_link_libraries(TaskCalendarQt PUBLIC TaskCore PRIVATE Qt6::Core)

set(CMAKE_AUTORCC ON)
add_library(TaskStorage STATIC
            src/infrastructure/storage/DatabaseConnection.cpp
            src/infrastructure/storage/DatabaseConfig.cpp
            src/infrastructure/storage/MigrationRunner.cpp
            src/infrastructure/storage/Migration4.cpp
            src/infrastructure/storage/Migration4Source.cpp
            src/infrastructure/storage/SchemaConstraints.cpp
            src/infrastructure/storage/MutationLease.cpp
            src/infrastructure/storage/MariaDbTaskRepository.cpp
            src/infrastructure/storage/MariaDbPreferenceRepository.cpp
            src/infrastructure/storage/MariaDbWorkspaceRepository.cpp
            src/infrastructure/storage/WorkspaceCodec.cpp
            src/infrastructure/storage/Migrations.qrc)
target_link_libraries(TaskStorage PUBLIC TaskCore Qt6::Sql PRIVATE TaskCalendarQt)
add_executable(TaskCompassMigrate src/infrastructure/storage/MigrateMain.cpp)
target_link_libraries(TaskCompassMigrate PRIVATE TaskStorage)

# Explicit isolated-fixture operator build. Never registered with CTest.
add_executable(TaskCompassSchema3Probe EXCLUDE_FROM_ALL tests/Schema3NativeProbe.cpp)
target_link_libraries(TaskCompassSchema3Probe PRIVATE TaskStorage)
add_executable(TaskCompassPhase14AllocationProbe EXCLUDE_FROM_ALL tests/Phase14AllocationNativeProbe.cpp)
target_link_libraries(TaskCompassPhase14AllocationProbe PRIVATE TaskStorage)
add_executable(TaskCompassPhase14LifecycleProbe EXCLUDE_FROM_ALL tests/Phase14LifecycleNativeProbe.cpp)
target_link_libraries(TaskCompassPhase14LifecycleProbe PRIVATE TaskStorage)
add_executable(TaskCompassPhase14PreferencesProbe EXCLUDE_FROM_ALL tests/Phase14PreferencesNativeProbe.cpp)
target_link_libraries(TaskCompassPhase14PreferencesProbe PRIVATE TaskStorage)

if(BUILD_TESTING)
   add_executable(Migration4Tests tests/Migration4Tests.cpp)
   target_link_libraries(Migration4Tests PRIVATE TaskStorage)
   add_test(NAME Migration4Tests COMMAND Migration4Tests)
   add_executable(CalendarTests tests/CalendarTests.cpp)
   set_target_properties(CalendarTests PROPERTIES AUTOMOC OFF)
   target_link_libraries(CalendarTests PRIVATE TaskCore)
   add_test(NAME CalendarTests COMMAND CalendarTests)
   add_executable(QtTimeZoneRulesTests tests/QtTimeZoneRulesTests.cpp)
   set_target_properties(QtTimeZoneRulesTests PROPERTIES AUTOMOC OFF)
   target_link_libraries(QtTimeZoneRulesTests PRIVATE TaskCalendarQt)
   add_test(NAME QtTimeZoneRulesTests COMMAND QtTimeZoneRulesTests)
   add_executable(TaskCoreTests tests/TaskCoreTests.cpp)
   set_target_properties(TaskCoreTests PROPERTIES AUTOMOC OFF)
   target_link_libraries(TaskCoreTests PRIVATE TaskCore)
   add_test(NAME TaskCoreTests COMMAND TaskCoreTests)
   add_executable(AllocationTests tests/AllocationTests.cpp)
   set_target_properties(AllocationTests PROPERTIES AUTOMOC OFF)
   target_link_libraries(AllocationTests PRIVATE TaskCore)
   add_test(NAME AllocationTests COMMAND AllocationTests)
   add_executable(UserPreferencesTests tests/UserPreferencesTests.cpp)
   set_target_properties(UserPreferencesTests PROPERTIES AUTOMOC OFF)
   target_link_libraries(UserPreferencesTests PRIVATE TaskStorage)
   add_test(NAME UserPreferencesTests COMMAND UserPreferencesTests)
   add_executable(WorkloadTests tests/WorkloadTests.cpp)
   set_target_properties(WorkloadTests PROPERTIES AUTOMOC OFF)
   target_link_libraries(WorkloadTests PRIVATE TaskCore)
   add_test(NAME WorkloadTests COMMAND WorkloadTests)
   add_executable(OrganizationRulesTests tests/OrganizationRulesTests.cpp)
   set_target_properties(OrganizationRulesTests PROPERTIES AUTOMOC OFF)
   target_link_libraries(OrganizationRulesTests PRIVATE TaskCore)
   add_test(NAME OrganizationRulesTests COMMAND OrganizationRulesTests)
   add_executable(CommandServiceTests tests/CommandServiceTests.cpp)
   set_target_properties(CommandServiceTests PROPERTIES AUTOMOC OFF)
   target_link_libraries(CommandServiceTests PRIVATE TaskCore)
   add_test(NAME CommandServiceTests COMMAND CommandServiceTests)
   add_test(NAME MigrationSqlPreview COMMAND TaskCompassMigrate)
endif()

add_library(PersistentDesktop STATIC
            src/desktop/dialogs/OrganizationEditDialog.cpp
            src/desktop/dialogs/OrganizationMoveDialog.cpp
            src/desktop/dialogs/DeadlineEditDialog.cpp
            src/desktop/dialogs/CalendarPreferencesDialog.cpp
            src/desktop/dialogs/AllocationEditDialog.cpp
            src/desktop/models/OrganizationTreeModel.cpp
            src/desktop/persistent/PersistentTaskController.cpp
            src/desktop/persistent/PersistentTaskModel.cpp
            src/desktop/persistent/PersistentTaskFilter.cpp
            src/desktop/persistent/PersistentTaskOrderView.cpp
            src/desktop/persistent/PersistentTaskWindow.cpp)
target_link_libraries(PersistentDesktop PUBLIC TaskCore TaskCalendarQt Qt6::Widgets)
add_executable(TaskCompass src/desktop/persistent/PersistentMain.cpp)
target_link_libraries(TaskCompass PRIVATE PersistentDesktop TaskStorage)

if(BUILD_TESTING)
   add_executable(AllocationCreateCommandTests tests/AllocationCreateCommandTests.cpp)
   target_include_directories(AllocationCreateCommandTests PRIVATE tests)
   target_link_libraries(AllocationCreateCommandTests PRIVATE TaskCore)
   add_test(NAME AllocationCreateCommandTests COMMAND AllocationCreateCommandTests)
   add_executable(MissedReconciliationTests tests/MissedReconciliationTests.cpp)
   target_include_directories(MissedReconciliationTests PRIVATE tests)
   target_link_libraries(MissedReconciliationTests PRIVATE TaskCore)
   add_test(NAME MissedReconciliationTests COMMAND MissedReconciliationTests)
   add_executable(PersistentDesktopTests tests/PersistentDesktopTests.cpp)
   target_link_libraries(PersistentDesktopTests PRIVATE PersistentDesktop Qt6::Test)
   add_test(NAME PersistentDesktopTests COMMAND PersistentDesktopTests)
   set_tests_properties(PersistentDesktopTests PROPERTIES ENVIRONMENT "QT_QPA_PLATFORM=offscreen" TIMEOUT 30)
   add_executable(OrganizationDesktopTests tests/OrganizationDesktopTests.cpp)
   target_link_libraries(OrganizationDesktopTests PRIVATE PersistentDesktop Qt6::Test)
   add_test(NAME OrganizationDesktopTests COMMAND OrganizationDesktopTests)
   set_tests_properties(OrganizationDesktopTests PROPERTIES ENVIRONMENT "QT_QPA_PLATFORM=offscreen" TIMEOUT 90)
endif()

if(BUILD_TESTING)
   # Live suites are explicit operator-run binaries, never CTest entries.
   add_executable(MariaDbIntegrationTests tests/MariaDbIntegrationTests.cpp)
   target_link_libraries(MariaDbIntegrationTests PRIVATE TaskStorage)
   find_package(Threads REQUIRED)
   add_executable(OrganizationIntegrationTests tests/OrganizationIntegrationTests.cpp)
   target_link_libraries(OrganizationIntegrationTests PRIVATE TaskStorage Threads::Threads)
endif()

if(BUILD_TESTING)
   add_executable(SchemaConstraintsTests tests/SchemaConstraintsTests.cpp)
   target_link_libraries(SchemaConstraintsTests PRIVATE TaskStorage)
   add_test(NAME SchemaConstraintsTests COMMAND SchemaConstraintsTests)
   add_executable(StorageSafetyTests tests/StorageSafetyTests.cpp)
   add_executable(WorkspaceCodecTests tests/WorkspaceCodecTests.cpp)
   target_link_libraries(WorkspaceCodecTests PRIVATE TaskStorage)
   add_dependencies(WorkspaceCodecTests TaskCompassMigrate OrganizationIntegrationTests)
   add_test(NAME WorkspaceCodecTests COMMAND WorkspaceCodecTests
            "${CMAKE_CURRENT_SOURCE_DIR}/migrations/mariadb/002_OrganizationalManagement.sql"
            $<TARGET_FILE:TaskCompassMigrate> $<TARGET_FILE:OrganizationIntegrationTests>)
   target_link_libraries(StorageSafetyTests PRIVATE TaskStorage)
   add_dependencies(StorageSafetyTests MariaDbIntegrationTests)
   add_test(NAME StorageSafetyTests COMMAND StorageSafetyTests
            "${CMAKE_CURRENT_SOURCE_DIR}/migrations/mariadb/001_PersistentTaskFoundation.sql"
            $<TARGET_FILE:MariaDbIntegrationTests>)
   set_tests_properties(MigrationSqlPreview PROPERTIES PASS_REGULAR_EXPRESSION "CREATE TABLE Task")
endif()

if(BUILD_TESTING)
   add_executable(ContextStageTests tests/ContextStageTests.cpp)
   target_link_libraries(ContextStageTests PRIVATE PersistentDesktop TaskStorage)
   add_dependencies(ContextStageTests TaskCompassMigrate)
   add_test(NAME ContextStageTests COMMAND ContextStageTests
            "${CMAKE_CURRENT_SOURCE_DIR}/migrations/mariadb/003_ContextsAndDailyWork.sql" $<TARGET_FILE:TaskCompassMigrate>)
   set_tests_properties(ContextStageTests PROPERTIES ENVIRONMENT "QT_QPA_PLATFORM=offscreen" TIMEOUT 30)
endif()

if(BUILD_TESTING)
   add_executable(DailyWorkTests tests/DailyWorkTests.cpp)
   target_link_libraries(DailyWorkTests PRIVATE TaskStorage)
   add_test(NAME DailyWorkTests COMMAND DailyWorkTests)
   set_tests_properties(DailyWorkTests PROPERTIES TIMEOUT 30)
endif()

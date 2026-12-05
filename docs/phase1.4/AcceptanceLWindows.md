<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Stage L manual acceptance — Windows

Run on native Windows MSYS2 UCRT64. Use the explicitly authorized migrated database. Verify read-only unless a named test record and write procedure were explicitly approved.
Record revision, timestamps, environment report and evidence paths. Preserve failed
evidence. Use PASS, FAIL, NOT RUN, BLOCKED, NOT APPLICABLE or DEFERRED;
record approval and impact for any deferral.

## L-01 — Open approved database

**Precondition.** Authorized target, verified migration and postcondition evidence.

1. Start native GUI against the approved target and inspect identity/version.

**Expected.** Application opens the intended verified schema 4 without an incomplete-state warning.

**Observations.** ____________________

## L-02 — Organization and task preservation

**Precondition.** Reviewed pre-migration comparison manifest.

1. Browse sample owned, standalone, archived and completed records; compare names and metadata.

**Expected.** Data and navigation match preflight evidence.

**Observations.** ____________________

## L-03 — Allocation transformation

**Precondition.** Preflight samples include active dated and undated tasks of both types and the persisted dates after legacy Done for Today.

1. Show relevant allocation statuses and historical representatives.

**Expected.** Dated active tasks, including advanced repeatables, are implicitly Allocated. Undated active tasks are Unallocated. Their due dates and the completed representatives match preflight, and explicit scheduled dates remain absent.

**Observations.** ____________________

## L-04 — Work and completion history

**Precondition.** Known legacy work and completed records.

1. Open work and completion history for approved samples.

**Expected.** Original entries remain readable with actual dates and valid associations.

**Observations.** ____________________

## L-05 — Preference import

**Precondition.** Explicitly approved source/device and captured local settings; recorded conflict disposition.

1. Inspect imported values, defaults and evidence; verify preserved local source.

**Expected.** Only authorized values imported; no competing store or silent second-device overwrite.

**Observations.** ____________________

## L-06 — Restart persistence

**Precondition.** Same authorized target and identity; no user-data writes needed.

1. Restart, re-open same views and compare post-migration data and settings.

**Expected.** Durable data and preferences remain correct; verification uses writes only for separately authorized records.

**Observations.** ____________________

## Copyable result summary

```text
Stage L | Windows
Revision / environment report =
Fixture and user / timestamp =
Evidence paths =
L-01 = NOT RUN
L-02 = NOT RUN
L-03 = NOT RUN
L-04 = NOT RUN
L-05 = NOT RUN
L-06 = NOT RUN
Failures, observations or approved deferrals =
```

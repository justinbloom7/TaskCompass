<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Milestone 1.4 manual acceptance

## Stage G acceptance record — 2026-12-14

Stage G Steps 1–5 are COMPLETE and ACCEPTED. Focused Linux workload
validation passed: T08.01–T08.16 and T08.18–T08.19 are PASS. D-09 is
RESOLVED using existing schema 4 scheduling source and frozen-date fields;
no schema migration was needed. T08.17 and T08.20 are DEFERRED to Stage J.
Accepted Milestone 1.4 progress is 65%. This record does not establish native
database, Windows or GUI results. Stage F's accepted validation deferrals
remain in force.

## Stage H checkpoint status

Stage H implementation awaits separate owner approval. Its proposed Linux
interactive checklist is the existing numbered [H-01–H-10 checklist](AcceptanceHLinux.md),
with H-11 proposed for startup/resume Missed reconciliation at a calendar
boundary. H-11 is not an accepted criterion yet. Do not treat this plan or
checklist as authorization to begin implementation, access a fixture, or run
protected database operations. Windows validation remains on the approved
J/K/L schedule.

## Stage F acceptance record — 2026-12-14

Stage F Steps 1–6 are COMPLETE and ACCEPTED WITH DOCUMENTED VALIDATION
DEFERRALS. Focused Linux validation passed. Native Linux validation was
accepted by separate offline reconciliation of the preserved database evidence;
the original native process FAIL and exit code remain unchanged. Accepted
Milestone 1.4 progress is 60%. This acceptance does not waive R07/T07. The
exact open IDs, present evidence, remaining gaps and future checkpoint
assignments are recorded in the [verification matrix](Verification.md#stage-f-acceptance-and-deferred-t07-coverage-assignment).

Stage H remains the next manual GUI acceptance checkpoint for desktop
preference integration and applicable interactions. Desktop geometry and
local-setting separation remain scheduled for Stages J/K. Native Windows
validation remains on its previously approved later schedule. Do not interpret
this Stage F acceptance as permission to access, restore or alter any database.

Use the checklist for the named native platform. Each is self-contained and includes
a copyable report. All checkpoints are **NOT RUN** at Stage A.

| Stage | Linux | Windows MSYS2 UCRT64 |
| --- | --- | --- |
| H | [Linux](AcceptanceHLinux.md) | NOT APPLICABLE |
| J | [Linux](AcceptanceJLinux.md) | [Windows](AcceptanceJWindows.md) |
| K | [Linux](AcceptanceKLinux.md) | [Windows](AcceptanceKWindows.md) |
| L | [Linux](AcceptanceLLinux.md) | [Windows](AcceptanceLWindows.md) |

## Requirements exercised

| Checkpoints | Requirement IDs |
| --- | --- |
| H-01, H-04, H-05 | R03, R04, R09 |
| H-02, H-03, H-10 | R01, R02, R07.2, R09.2 |
| H-06 through H-09 | R05, R06, R09.2 |
| J-01 through J-06 | R10 |
| J-07 through J-10 | R11, R07.3 |
| J-11, J-12 | R08, R07.3, R11.4 |
| K-01 through K-05 | R01–R06, R09, R12.2–R12.5 |
| K-06 through K-08 | R07, R11.2, R12.5 |
| K-09, K-10 | R08–R11 |
| L-01 through L-06 | R03, R05.3–R05.4, R07.4, R09, R12 |

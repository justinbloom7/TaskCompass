<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Stage K manual acceptance — Windows

Run on native Windows MSYS2 UCRT64. Use an isolated authorized fixture and injected evaluation instants.
Record revision, timestamps, environment report and evidence paths. Preserve failed
evidence. Use PASS, FAIL, NOT RUN, BLOCKED, NOT APPLICABLE or DEFERRED;
record approval and impact for any deferral.

## K-01 — Organizations

**Precondition.** Native isolated fixture with archived, owned and standalone tasks.

1. Navigate and create synthetic tasks; exercise archive/restore and ordering safeguards.

**Expected.** Accepted organization behavior, counts, archive gating and ownership survive.

**Observations.** ____________________

## K-02 — Integrated workflow

**Precondition.** Same task can be scheduled in multiple contexts.

1. Capture, allocate twice, reschedule, Done for Now, complete and reopen a consumable.

**Expected.** Each step exposes correct identities, state, successors and history.

**Observations.** ____________________

## K-03 — Deadline and scheduling boundaries

**Precondition.** Controllable clock, fixed/floating cases, same-day and later reached commitments.

1. Cross a deadline instant and calendar rollover; simulate resume after missed days.
2. Change dataset zone with history present.

**Expected.** Correct urgency and idempotent reconciliation; same-day rows survive; historical dates and fixed instants stay stable.

**Observations.** ____________________

## K-04 — Work history and undo

**Precondition.** Multiple scheduled rows, actual and planned dates differ.

1. Record/correct work and apply Done for Now; undo and redo mixed operations across a date change.

**Expected.** History is readable and accurate, absolute choices replay, and unaffected rows stay unchanged.

**Observations.** ____________________

## K-05 — Migrated data

**Precondition.** Verified seeded schema 3 clone migrated to 4 with comparison evidence.

1. Inspect dated and undated task states, including advanced repeatable and cleared consumable deadlines, then review completed, archived and historical records.

**Expected.** Expected allocation states and old data are present; legacy undo cannot execute.

**Observations.** ____________________

## K-06 — Cross-device preferences

**Precondition.** Linux and Windows both use the same isolated database and same user; record fixture and user IDs.

1. Change shared layout/filter on Linux and verify on Windows.
2. Change sort/appearance on Windows and verify on Linux; compare distinct window geometries.

**Expected.** Shared preferences propagate in both directions; window geometry remains local.

**Observations.** ____________________

## K-07 — User isolation

**Precondition.** Two application identities on the same isolated dataset.

1. Change personal settings as A, then inspect as B; inspect shared Calendar Preferences.

**Expected.** B keeps its preferences and both see shared planning settings.

**Observations.** ____________________

## K-08 — Restart

**Precondition.** Isolated fixture with changed preferences, work and allocation history.

1. Restart and inspect state and geometry; check current calendar state.

**Expected.** Durable records and preferences survive and startup reconciliation is correct.

**Observations.** ____________________

## K-09 — Accessibility and themes

**Precondition.** Light/dark/high-contrast options and keyboard access.

1. Navigate rows, filters and editors using keyboard; inspect selected and disabled states.

**Expected.** Readable contrast, meaningful noncolor status, accessible names and tooltips.

**Observations.** ____________________

## K-10 — Usability

**Precondition.** Representative isolated planning fixture.

1. Plan and work through a day using filters, layout and summary; locate history and explain urgency.

**Expected.** Primary actions are discoverable and messages explain invalid moves and capacity advisories.

**Observations.** ____________________

## Copyable result summary

```text
Stage K | Windows
Revision / environment report =
Fixture and user / timestamp =
Evidence paths =
K-01 = NOT RUN
K-02 = NOT RUN
K-03 = NOT RUN
K-04 = NOT RUN
K-05 = NOT RUN
K-06 = NOT RUN
K-07 = NOT RUN
K-08 = NOT RUN
K-09 = NOT RUN
K-10 = NOT RUN
Failures, observations or approved deferrals =
```

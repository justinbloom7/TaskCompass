<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Stage J manual acceptance — Windows

Run on native Windows MSYS2 UCRT64. Use an isolated authorized fixture and injected evaluation instants.
Record revision, timestamps, environment report and evidence paths. Preserve failed
evidence. Use PASS, FAIL, NOT RUN, BLOCKED, NOT APPLICABLE or DEFERRED;
record approval and impact for any deferral.

## J-01 — Date fields

**Precondition.** Use rows with distinct Effective, Due and Scheduled dates including a fixed deadline that crosses midnight.

1. Apply each field to the same date, then test No date, Future and Due Overdue.

**Expected.** Results follow the selected date source; Overdue uses the deadline instant.

**Observations.** ____________________

## J-02 — Cumulative filters

**Precondition.** Fixture has past and boundary dates and a valid custom range.

1. Toggle Include previous dates for each field; compare week/month wording and rows.
2. Hide and restore range start; enter an invalid range.

**Expected.** Per-field setting and period persist, start returns unchanged, and invalid range requires correction.

**Observations.** ____________________

## J-03 — Visibility and combined filters

**Precondition.** Seed Unallocated, Allocated, history and completed rows across contexts.

1. Check defaults; apply explicit Due Date and then explicit allocation status.
2. Combine contexts, priority, type and text, then clear filters in a selected organization.

**Expected.** Default shows ongoing Allocated; deadline filter can reveal matching Unallocated; explicit status governs its category, categories combine correctly and navigation remains.

**Observations.** ____________________

## J-04 — Chronological grouped order

**Precondition.** Seed same-day rows with differing times, context, priority and key plus missing dates/times.

1. Show the fixture with default Sort; compare each tie level and hidden fields.

**Expected.** Dates/times sort first, missing values last, then context, priority, manual order and stable ID.

**Observations.** ____________________

## J-05 — Context-first and typed sorts

**Precondition.** Seed numeric priority 2 and 10 plus a date-only and timed deadline.

1. Switch grouped mode; sort priority and actual deadline both ways, including hidden fields.

**Expected.** Context-first uses context/priority/order; typed comparison and date-only boundary are correct; missing values stay last.

**Observations.** ____________________

## J-06 — Manual ordering

**Precondition.** Eligible unfiltered owner view with valid and duplicate-producing destinations.

1. Drag within one chronological date/time band then try across date and time.
2. Repeat in context-first; try restrictive filter, duplicate destination and keyboard equivalent.

**Expected.** Eligible changes persist with one shared order; blocked movements explain why and leave deadlines, schedules and invalid destinations unchanged.

**Observations.** ____________________

## J-07 — Configure Columns

**Precondition.** Use the default layout and a field with editable data.

1. Open both entry points; hide, drag, use Up/Down, Apply and Cancel.
2. Try hiding Task name and Restore Defaults after resizing.

**Expected.** Required name stays visible; hidden fields remain accessible; defaults affect only layout.

**Observations.** ____________________

## J-08 — Lock and header sorting

**Precondition.** Existing sort indicator and eligible row drag.

1. Lock and try header movement, resize and dialog reorder.
2. Disable header-click sorting, click header, use Sort dialog and drag a row.

**Expected.** Lock affects only header movement; resize/dialog work; sort indicator persists, Sort and eligible row drag work.

**Observations.** ____________________

## J-09 — Urgency and indicators

**Precondition.** Seed overdue deadlines, past unfinished, today, tomorrow, later, implicit/explicit and Missed rows.

1. Compare Date, Due Date/Time, Scheduled Date and status using colors, tooltips and noncolor clues.

**Expected.** Deadline/schedule channels are distinct, overdue takes precedence and Missed has no active scheduling urgency.

**Observations.** ____________________

## J-10 — Appearance

**Precondition.** Fixture has completed, selected and urgent rows and controllable time.

1. Try all Task name modes, independent colors and completed strikethrough.
2. Try light, dark and high contrast; advance fixture past a deadline and midnight.

**Expected.** Semantic roles remain readable, status is still discernible and time refresh leaves audit and modification metadata intact.

**Observations.** ____________________

## J-11 — Workload and capacity

**Precondition.** Day with Satisfied/Missed, ongoing, Cancelled, and multiple same-task rows.

1. Enable summary and inspect total/context, planned and overdue details.
2. Change task filters and schedule over capacity on a nonworking day.

**Expected.** Counts and overdue deduplication stay correct and filter-independent; neither cap nor workday blocks actions.

**Observations.** ____________________

## J-12 — Preference persistence

**Precondition.** Same user/dataset on restart with hidden columns and changed widths.

1. Save sort/filter, widths/order, urgency and summary; set transient search and inspect history.
2. Restart and compare, including fit/scroll at available DPI.

**Expected.** Shared settings persist; transient state stays out of startup, sizing is usable including hidden widths.

**Observations.** ____________________

## Copyable result summary

```text
Stage J | Windows
Revision / environment report =
Fixture and user / timestamp =
Evidence paths =
J-01 = NOT RUN
J-02 = NOT RUN
J-03 = NOT RUN
J-04 = NOT RUN
J-05 = NOT RUN
J-06 = NOT RUN
J-07 = NOT RUN
J-08 = NOT RUN
J-09 = NOT RUN
J-10 = NOT RUN
J-11 = NOT RUN
J-12 = NOT RUN
Failures, observations or approved deferrals =
```

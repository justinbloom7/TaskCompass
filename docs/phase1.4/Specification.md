<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Milestone 1.4 approved specification

This is the frozen design for schema 4 and the Milestone 1.4 desktop. The
[implementation record](../milestones/Phase1.4.md) distinguishes this design
from delivered behavior. Requirement IDs identify the contracts below and
remain stable. The [verification matrix](Verification.md) assigns stable
coverage IDs to individual behaviors.

## R01 — Shared calendar (B)

- **R01.1** Use the dataset IANA calendar zone for today, yesterday, tomorrow,
  relative filters, week/month boundaries, date-only expiration, floating
  deadlines, scheduling, workload and daily actions. Share the service outside
  Widgets and inject the clock or pass an explicit evaluation instant.
- **R01.2** Support all seven first weekdays (Sunday default) independently of
  the regular working-day mask (Monday–Friday default, Monday is bit zero).
  Saturday/Sunday keep ordinary weekend meaning. Date controls are inclusive.
  Use half-open intervals internally where applicable.
- **R01.3** Nonworking days are advisory. Allow deadlines, scheduling, work and
  completion on any day without moving dates. Changing the zone leaves
  historical work/allocation dates, explicit scheduled dates and date-only
  deadlines intact. Replace Calendar Time Zone with Calendar Preferences (H).

## R02 — Deadlines (B, E, H, I)

- **R02.1** Task owns four valid states using nullable values:

  | State | dueDate | dueTime | dueTimeMode | dueTimeZone |
  | --- | --- | --- | --- | --- |
  | None | NULL | NULL | NULL | NULL |
  | Date-only | Calendar date | NULL | NULL | NULL |
  | Floating timed | Local date | Local time | Floating | NULL |
  | Fixed timed | UTC date | UTC time | Fixed | Original IANA ID |

  Midnight is valid. Fixed UTC components together are authoritative, without
  a second timestamp or original wall-clock representation. Convert together
  across calendar-zone and midnight boundaries. Floating wall time is retained
  and interpreted in the dataset zone. Deadline entry is minute-precision:
  explicitly entered fixed or floating times store zero seconds and
  milliseconds. Existing higher-precision values are not bulk rewritten;
  deadline resolution, sorting and overdue comparisons use the containing
  minute so hidden seconds do not affect visible ordering or comparisons.
- **R02.2** Use date-specific zone rules. Reject nonexistent fixed local times
  with feedback and require explicit occurrence for fixed folds. Resolve
  floating gaps to the first valid instant after the gap and folds to the
  first occurrence. Handle fractional offsets, skipped civil dates and invalid
  zones safely. Validate native Qt on Linux and Windows. Date-only deadlines
  expire at the next valid calendar-day boundary. Timed deadlines become overdue
  at their instant. Completed tasks are excluded. Actual deadline sort uses this
  instant calculation for date-only deadlines as well.
- **R02.3** Editor offers optional date and time, fixed (default on enabling
  time) and floating modes, separate dependent Region and City IANA selectors,
  city search/filtering and recent zones (recent choices are machine-local;
  the selected full IANA identifier remains stored on the deadline),
  date-specific offset/DST details, “Same in any time zone” for floating, and
  original fixed-zone details in the editor summary or equivalent. The task
  list's Deadline column displays the effective date/time in the dataset
  calendar zone and does not append the deadline's own zone. The deadline time
  editor and task deadline display use a configurable 12-hour/24-hour format;
  default to 12-hour and save the choice in the shared per-user application
  preference scope. Display deadline times to the minute. Explicit time entry
  truncates seconds and milliseconds toward the start of the minute; midnight
  remains distinct from an unset time. Existing untouched higher-precision
  values remain stored until explicitly edited.

  For a new timed deadline, choose the fixed zone before interpreting local
  input. Editing its date or time resolves the entered local date/time in the
  selected zone. Changing the zone of an established fixed deadline preserves
  its stored instant and converts the displayed local date and time, including
  across midnight. Changing the dataset calendar zone preserves both that
  fixed instant and its selected deadline zone. Floating deadlines retain
  their wall-clock date/time when the dataset zone changes. Clearing time
  preserves date and clears mode/zone. Clearing date clears all fields.
  Preserve deadlines during unrelated edits. Deadline edits and consequential
  allocations are atomic and undoable.

## R03 — Unified task and allocation integrity (C, D)

- **R03.1** Task owns name, description, organization, deadline, type, active/
  completed state, completion time and task creation/modification metadata.
  Allocation owns task relation, optional context and explicit scheduled date,
  priority, binary-safe manual ordering key, lifecycle, resolution, frozen
  historical effective date, replacement and independent identity/revision/
  timestamps. Task edits address Task ID and allocation actions Allocation ID.
- **R03.2** Every active task has ongoing allocations and every new task gets
  its initial allocation in the creation transaction. Completed tasks have none.
  Multiple contexts and dates are permitted, including different contexts on
  one date. Reject duplicate live ongoing (task, optional context, optional explicit
  date) combinations, with NULL matching NULL. Exclude history and tombstones.
  Validate the complete proposed transaction before cross-record or duplicate
  checks. Priority is positive, 1 highest and 5 default.
- **R03.3** Ongoing states are Unallocated and Allocated. Resolved states are
  Satisfied, Missed, Cancelled and Rescheduled. Unfinished, Today, Tomorrow
  and Upcoming are derived. Unallocated has neither scheduled nor Effective
  Date. Allocated uses its explicit scheduled date or, only with exactly one
  ongoing allocation and a valid deadline, the displayed deadline date.
  Allocate implicitly without populating scheduledDate. Additional ongoing
  allocations or deadline removal invalidate an implicit allocation and convert
  it to Unallocated atomically. Removing the additional commitment does not
  reactivate it. Resolved dates retain their planning date at resolution.
- **R03.4** Calculate Effective Time only when a timed deadline's displayed date
  equals Effective Date. No independent time field or Scheduled Time.

## R04 — Scheduling and reconciliation (Stage E, Steps 1, 2 and 5)

- **R04.1** New tasks default to implicit Allocated when dated unless overridden.
  Explicit initial dates are Allocated and undated tasks default Unallocated.
  Adding a deadline to an existing Unallocated task does not allocate it.
  Initial explicit scheduling updates an Unallocated or implicit row in place.
  Implicit unallocation may also update in place. Context, priority and order
  changes alone produce no scheduling history.
- **R04.2** Changing or removing an explicit date resolves the original as
  Rescheduled, freezes its planned date and creates/reuses an eligible
  replacement atomically. A Missed source stays Missed when rescheduled.
  Reject duplicates with explanatory feedback, no partial writes or undo entry.
  Owner clarification (2026-12-09): reuse any live Unallocated allocation for
  the same Task, regardless of its current Context, and update that row to the
  requested Context and scheduled date (or keep it Unallocated when the
  explicit date is removed). Prefer an exact Context match, then a contextless
  row, then another eligible row ordered by allocation ID. Preserve other
  allocations; a conflicting target rejects the whole command. A Missed source
  remains Missed and the reused or new successor points back to it. Repeated
  planning reuses available Unallocated rows and never creates a Task.
- **R04.3** Removing a scheduled commitment resolves it as Cancelled. Redundant
  Unallocated rows may be tombstoned. Removal of the final ongoing commitment
  retains or creates an eligible contextless Unallocated row. Preserve
  historical references and organization archive/deletion semantics. Scheduling
  actions never delete ordinary history.
- **R04.4** Earlier unfinished scheduled commitments remain outstanding until
  a later qualifying date for the same task is reached, across contexts.
  Same-day commitments do not supersede one another. Reconcile deterministically
  at startup, rollover, resume, relevant zone changes and before commands
  needing current state. Catch up after offline periods and make repeat runs
  idempotent. No separate daemon. Freeze the planning date and record audit
  and revisions. Automatic transitions add no work, replacement, deadline edit
  or ordinary undo entry and never spontaneously reverse with clock rollback
  or removal of a later commitment. Command-induced transitions belong to
  that command receipt. Presentation refresh stays read-only. Detect revision
  conflicts with earlier commands. Seek clarification on ambiguous historical
  transition edges before coding them.

## R05 — Done for Now, completion and work (Stage E, Steps 3–4; Stage H UI)

- **R05.1** Replace Done for Today with Done for Now; remove Worked on Today
  from the primary list. On selected ongoing allocation validate eligibility,
  freeze planning date and resolution metadata, resolve Satisfied, add work
  and apply successor rules in one undoable command. Preserve other allocations.
- **R05.2** Repeatable stays active and retains/gets an Unallocated commitment
  in the selected context, reusing an eligible row. Keep other scheduled
  commitments visible under their own date, urgency, sort and normal filters.
  Consumable retains/gets an Unallocated successor unless a same-context
  scheduled commitment exists strictly after the current calendar day. New
  successors inherit source priority. No recurrence generation, daily task
  suppression or midnight reactivation. A retained deadline leaves a successor
  Unallocated until explicitly allocated.
- **R05.3** Preserve independent Record Work, inspection and corrections.
  WorkEntry can reference an allocation (legacy entries may be NULL). Actual
  date and zone are captured independently of planning dates.
- **R05.4** Completing an eligible consumable resolves source as Satisfied,
  cancels other ongoing rows, records work and task completion timestamp,
  leaves no ongoing commitments and preserves resolved history. Repeatable
  remains active under 1.3 type semantics. Reopening is a new command that
  preserves deadline, creates Unallocated without restoring old dates, using
  source context and priority where available or no context/priority 5 otherwise.
  Normal completed view shows one deterministic representative per task;
  history can expose all allocations.

## R06 — Transactions and command history (Stage E, Steps 6–7)

- **R06.1** One logical action produces one atomic transaction and, where
  applicable, one ordinary undo entry. Receipts capture identities,
  before/after logical states, revision dependencies, created/resolved and
  consequential allocations/tasks and work entries.
- **R06.2** Undo restores full logical state with audit and revision semantics.
  Redo uses recorded absolute decisions, independent of current day. Reject
  entire operation on conflicting revisions. Maintain lease/concurrency
  safeguards. On uncertain commit reload and reconcile command identity before
  retry. Report GUI success only after commit established.
- **R06.3** Task and allocation modification times are independent. Last
  modified is task metadata. Preserve legacy command/change records and
  compatible reads. Do not run legacy receipts against schema 4; no persistent
  cross-session undo or synchronization.

## R07 — Identity and preferences (C, F, J)

- **R07.1** Stable application user (including persistent default identity),
  shared across devices with the same database/user. Separate users and scopes
  (user-wide, user+dataset, user+application), inheritance, defaults and
  appropriate application overrides. No full authentication, authorization or user
  management. Dataset planning fields are separate from personal presentation.
- **R07.2** Store dataset calendar zone, first weekday, seven-bit working mask
  (Monday bit zero) and optional positive overall daily capacity; Context has
  optional positive daily capacity. NULL disables capacity. Apply R01 defaults.
- **R07.3** Persist columns (visibility, order, logical widths, locking),
  header-click sorting, sort mode/field/direction, date definitions and
  independent cumulative settings, context/priority filters, approved
  appearance/urgency, workload summary and approved persistent task-list
  settings. Stable versioned preference/column IDs, safe value validation and
  fallback, preserve compatible unknowns. Revision-aware and atomic compound
  updates, outside task undo. QSettings retains device-only state such as geometry.
- **R07.4** Explicitly authorize the authoritative initial legacy import.
  Preserve source local settings and evidence, handle existing conflicts
  explicitly, prevent later devices silently overwriting shared values.
  Backup, restore and integrity checks include user and planning preferences.

## R08 — Advisory workload (G, J)

- **R08.1** Shared calculation for a selected planning day provides committed
  and remaining allocations, distinct tasks, explicit/implicit counts, overall
  and per-context capacity, nonworking-day advisory and independent deduplicated
  overdue task count. Ongoing use Effective Date; Unallocated and earlier
  unfinished work outside the selected day do not contribute.
- **R08.2** Satisfied and Missed count as committed only on their frozen
  planning dates. Cancelled and Rescheduled-away never count. Actual work dates
  and filters do not affect planned counts. Both scheduling sources count
  equally but are distinguishable. Capacity is optional allocation counts and
  never blocks, confirms, reprioritizes, redistributes or removes. Optional
  status-bar summary with accessible detail, no required permanent pane.

Stage G workload calculation rules: each eligible Allocation row counts
independently toward allocation totals and capacity, even when several rows
share one Task. Distinct Task and overdue Task totals deduplicate by Task ID.
Ongoing Allocated rows use Effective Date; explicit/implicit classification is
retained separately. Satisfied/Missed rows use their frozen
`resolvedEffectiveDate` and persisted `resolvedDateSource`. Rows with no
reliable date/source (`none`/`unknown`) do not enter selected-day workload and
are never reclassified from current Task fields. Unallocated, earlier-day
unfinished, Cancelled and Rescheduled-away rows do not contribute. Overdue
means an active, nondeleted Task with a valid due date earlier than the
selected planning date; it is counted once regardless of allocations. The
calculation is a read-only projection and accepts neither actual-work nor
presentation-filter state.

## R09 — Unified desktop (H)

- **R09.1** One traditional Qt task/allocation model with repeated Task IDs
  and stable Allocation IDs, with no separate lists or UNION of representations.
  Propagate task edits to all its rows. Allocation edits touch the selected
  commitment. Preserve organizational navigation, counts, pillar/subpillar,
  project, objective, independent-task behavior and context-menu conventions.
- **R09.2** Integrate the deadline and allocation editors, initial scheduling,
  rescheduling, unallocation, additional commitments, Done for Now, Completed,
  work history and Calendar Preferences. Update schema gates deliberately.
  Replace the deadline-derived allocation placeholder with actual allocation data.

## R10 — Filters, sort and row movement (I)

- **R10.1** Compact quick date filter, advanced Filters and Sort interfaces and
  visible active-filter indication. Effective Date is the default. Due Date
  uses displayed (including converted fixed) date; Scheduled Date uses actual
  explicit date. Independent Include previous dates defaults on for each field.
  On uses By yesterday/today/tomorrow/end of this or next week/end of this or
  next month/specific date/end of range. Off uses corresponding bounded periods.
  Toggling retains period and range start (hidden when cumulative). Invalid
  ranges require correction. All dates, No date, Future dates and time-aware
  Due Date-only Overdue also supported; disable cumulative controls for
  nonapplicable filters without forgetting values. Ordinary dated predicates
  exclude undated entries. Persist definitions and refresh relative periods.
- **R10.2** Allocation status, task active/completed, multiple contexts
  including none, priority values or ranges, type, organization and text.
  AND between categories, OR within each; no nested expressions. Default shows
  ongoing Allocated across all dates, including unfinished; hides Unallocated,
  history and completed. Explicit deadline filters may reveal matching
  Unallocated tasks. Explicit allocation-status selection overrides default
  visibility and combines with other categories. Clear Filters preserves
  organizational navigation. Transient text and history/completed inspection
  do not become startup defaults.
- **R10.3** Chronological default groups by Effective Date, Effective Time,
  context order (none last), numeric priority, binary-safe manual key, stable
  Allocation ID. Alternate context-first uses existing context/priority/manual
  hierarchy. Typed sorts include task name, effective date/time, due date and
  actual deadline, due time, scheduled date, context, numeric priority,
  created/modified/completed timestamps, type, allocation status and
  organization. Missing dates/times last in both directions; stable ties.
  Hidden fields stay sortable.
- **R10.4** Retain appropriate reordering controls and organizational
  eligibility guards. Manual movement only in eligible grouped and appropriate
  unfiltered views with understandable disabled reason. Chronological mode
  restricts movement to same Effective Date AND Time groups, permitting approved
  context/priority changes. Context-first preserves approved context/priority
  movement without changing dates/times. Neither changes deadlines or schedules.
  Both use the same manual key and atomic normalization. Reject duplicates
  without partial updates and explain the conflict.

## R11 — Columns, appearance and summary (J)

- **R11.1** View → Configure Columns and header equivalent; check visibility,
  drag or keyboard Up/Down, Apply, Cancel, Restore Defaults. Task name stays
  visible; hidden fields stay editable, filterable and sortable. Initial order
  Task name, Done for Now, Completed, Date (Effective Date), Context, Priority,
  Organization, Allocation status, Task type. Review status visibility during
  acceptance. Due Date, Due Time, Scheduled Date, Created, Last modified,
  Completed at initially hidden. Expose calculated Effective Time through sorting
  and presentation without Scheduled Time.
- **R11.2** Header movement, resize, double-click fit, horizontal scrolling,
  logical widths including hidden columns, DPI-safe, no continuous autofit.
  Independent position lock (off, header movement only) and header-click
  sorting (on, disabling preserves sort/indicator and Sort interface).
  Neither affects row drag. Dialog reorder and resizing still work under lock.
  Defaults reset only visibility/order/width. Persist layouts; safely handle
  unknown/new columns, bad layouts, invalid widths and unavailable fields.
- **R11.3** Central semantic roles for independent deadline and scheduling
  urgency, both on by default and individually customizable. Red (overdue or
  past unfinished), orange (today), blue (tomorrow), neutral (later/absent).
  Task name uses both (most urgent), deadline only, scheduling only or neither.
  Date uses scheduling; Due Date/Time use deadline; Scheduled Date uses
  explicit scheduling. Overdue takes precedence over today. Identify deadline
  urgency, explicit/implicit dates and status without relying on color. Use
  accessible text/tooltips. Completed muted without active urgency, optional
  strikethrough defaults off. Resolved rows have no active scheduling urgency;
  Missed remains identifiable.
- **R11.4** Readable light/dark/high-contrast and selected rows. Refresh at
  midnight, relevant deadline instants, zone changes, resume, clock changes,
  task/allocation or theme changes. Presentation neither mutates data or
  timestamps nor creates undo entries. Persist appearance and optional
  accessible workload summary.

## R12 — Migration, compatibility and recovery (C, K, L)

The [schema and migration contract](Migration.md) defines **R12.1–R12.6**.

## Scope deferred from Milestone 1.4

Automatic recurrence rules/generation and repeatable termination; task
dependencies, related tasks and next actions; planning periods/sprints/quarters;
custom fields; planning wizards; automated workload balancing; duration-based
capacity; holidays, vacations and date-specific calendar exceptions; named
layouts or saved named filters; arbitrary custom visual rules; mobile and
synchronization implementation; full authentication and authorization. New
deferrals of approved work require explicit approval, impact and follow-up.

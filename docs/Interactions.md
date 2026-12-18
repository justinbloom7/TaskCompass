# Desktop interaction design — Phase 0.2

## Phase 1.4 approved desktop behavior

The [Phase 1.4 specification](phase1.4/Specification.md) governs new interaction
work. Its unified allocation rows, Done for Now, deadline and allocation editors,
Calendar Preferences, filtering, sorting and configurable presentation supersede
the corresponding earlier proposals below. Organizational navigation continues
from the accepted desktop. Planning periods and wizard interactions remain future.

Requirements explicitly requested by the owner are confirmed. Policies labeled
**recommendation** are reviewable design choices. Stage H implementation status
and validation evidence are recorded in the [Milestone 1.4 record](milestones/Phase1.4.md).
The Phase 0.1 sample status combo, text priorities, fixture tags and table
sorting do not implement these rules.

## Organization, menus and editors

Retain project-, objective- and sprint-oriented presentations of the same records.
Organizational context (pillar/project ancestry) is different from a user-defined
Context such as a work location or time block. Contexts never own tasks.

| Surface | Intended actions |
| --- | --- |
| File | New Task/quick capture, database selection/configuration later, Exit. No requirement to organize before capture. |
| Edit | Undo/Redo with descriptive labels (Ctrl+Z/Ctrl+Shift+Z), task editing, context management. Persistent commands commit immediately; no global Save required. |
| Organize menu / navigation context menu | New Pillar/Subpillar/Project/Subproject/Objective where legal; Edit/Rename; Move; Archive; Restore; Show Archived. Disable illegal parent types. |
| Task menu / toolbar / row context menu | New Task, Edit, Done for Now on the selected allocation, Add/Edit Allocation, Schedule/Reschedule, Unallocate, Cancel, Complete/Reopen for consumables, Work History and mixed Undo/Redo. Selected-objective/project creation supplies that owner; global quick capture stays independent. |
| View / filter bar | Group by Context, context/priority/date/status/owner filters, sort mode, Show Completed, Show Archived, clear filters. Controls expose the active mode and date reference. |
| Planning | Select objectives for a period and inspect allocations; wizard workflows arrive in Phase 4. |
| Preferences / Help | Calendar zone/week start, context ordering, configurable visual rules; About/license notices. |

Use modal editors for title/description and relevant parent/lifecycle fields; a
Move dialog presents a legal destination tree with a full path. Preserve existing
UUIDs when renaming or moving. Objective editors offer pillar **or** project,
never another objective. Task editors choose independent, objective, or direct
project ownership; changing that choice clears incompatible parent references in
one command. Inline renames and priority edits use the same application commands.

**Recommended move/archive policy:** validate same dataset, parent availability,
exclusive parent fields, self-parenting and ancestor cycles inside the transaction.
A project/pillar cannot move below any descendant. Moving an ancestor moves its
whole subtree by changing its parent reference; preview affected descendants and
revalidate before commit. Moving an objective changes all its tasks' derived path.
Do not rewrite schedules, sprint selections, context assignments or work history.

Archive marks only the selected entity; descendants are *effectively archived*
while any owning ancestor is archived. Default active views exclude them, including
flat lists. Keep descendant lifecycle and explicit archive flags, allocations and
sprint selections intact. Show an impact summary including unfinished commitments;
never complete or reschedule them automatically. Restore removes the entity's
explicit archive flag; independently archived descendants stay archived. If an
ancestor remains archived, explain that the entity is still effectively archived
and offer restoring the ancestor or an explicit valid move. Do not restore others
silently. Moves into archived owners require an explicit warning/confirmation.
Deletion of organizational parents is deferred; reject removal with live children
until explicit reassignment. Archive/restore/move are undoable atomic commands.

## Legacy Done for Today (schema 3) and Completed behavior

The Phase 1.3 correction specifies two primary task-row checkboxes. Types are
**Consumable** (default for new and legacy tasks) and **Repeatable** (daily only).
New Task and Edit Task include a type selector and an optional calendar date
field. Clear Set due date to return an active task to Unallocated. The editor
commits type and date together as an undoable task edit. The daily planning
wizard remains deferred.

| Control | Expected behavior |
| --- | --- |
| Done for Today on Consumable | Clear its due date, returning the active task to the unallocated list. |
| Done for Today on Repeatable | Set its due date to tomorrow relative to the configured local calendar date at activation. The same active task represents the next daily occurrence. |
| Completed on Consumable | Perform permanent completion and retain lifecycle history and explicit reopen. |
| Completed on Repeatable | Show the control greyed out and disabled. The command service also rejects completion. |

Done for Today is a momentary action. A retained row displays an unchecked
control after processing. Refresh from committed state and show the resulting
date or Unallocated through the existing view. Keep both controls accessible by
keyboard. Retire Worked Today, End Day, Resume Day/Resume Today and the
closed-only filter. Keep useful history through a secondary **Work History**
entry point, with existing dated entries and corrections preserved.

Done for Today preserves task identity, project/objective, context, priority,
rank and history. Unchanged tasks keep their due dates. Undo/redo restores the
exact stored before/after date and allocation. Capture the calendar date and
zone at issue time. Redo uses the captured result after midnight or a zone
change. Existing ordering remains based on context, priority and rank.

The future template/occurrence model supports independent instance completion,
missed occurrence policies and advanced recurrence. Phase 1.3 advances one
task row per action.

## Schema 4 desktop allocation workflow — approved Stage H behavior

The Task remains the stable task-level identity; each Allocation has its own
stable row identity, schedule, context, priority and lifecycle. Task edits update
every allocation representation. Allocation edits affect only the selected
allocation. Completed Tasks use one representative row; organizational task
counts continue to count distinct Tasks.

The Add Allocation action is an explicit request for another commitment. It
first reuses an eligible same-Task Unallocated row: matching context, then
contextless, then another context, with allocation ID as the deterministic tie
breaker. If none exists, it creates one new Allocation. It never creates a
Task, silently merges a conflicting scheduled commitment, or changes another
Allocation. Date-only, floating and fixed deadlines use the separate deadline
editor; fixed time is the default when adding a time. Fixed DST gaps are
rejected, folds require an occurrence choice, and floating time is interpreted
in the dataset calendar zone. Fixed-zone editing uses separate dependent Region
and City selectors with city filtering; the full IANA identifier remains the
stored value, and offset/DST feedback is calculated for the selected date.
The task list Deadline column shows the effective date and time in the dataset
calendar zone without repeating the deadline's own zone; the editor summary
retains that selected IANA zone.

Dataset Calendar Preferences are stored in DatasetPlanning. Working days,
dataset capacity and Context capacity are advisory only. The 12-hour/24-hour
deadline display choice is an application-scoped per-user preference shared
across devices; unrelated machine-specific presentation settings remain local.
Recent deadline-zone choices are retained in local desktop settings only and
do not replace the shared full IANA zone stored with a deadline.
Startup, resume and calendar-boundary handling
call the Missed reconciliation service using the persisted dataset zone. An
earlier unfinished allocation becomes Missed only when its applicable later
commitment is reached; midnight alone is insufficient. Reconciliation remains
automatic and outside user-command undo/redo. No separate last-processed
boundary marker is introduced.

## Contexts and ordering

Users define contexts; do not seed required Morning/Computer/etc. groups. **Approved:**
at most one live TaskContext assignment per task initially, always primary. Keep
the link-table shape for future secondary contexts, but do not expose multiple
assignment now. Context is optional and independent of organizational ownership.

Context management supports create/rename, archive/restore, delete and drag/button
reorder. Contexts have a persistent fractional sort key. Archive preserves links
and order; in default grouping, tasks whose primary context is archived are treated
as unassigned and still usable. Show the archived assignment in details; explicit
archive-inclusive views can show its group. Deleting a context tombstones it and
its assignments atomically after an impact confirmation; undo restores the same
IDs when safe. Tasks and ownership are never deleted. The final **No context**
group is synthetic, cannot be renamed/reordered/deleted, and always sorts last,
regardless of its tasks' numeric priorities. Empty groups may be hidden; drag mode
can reveal empty context targets. Restore resolves ordering collisions by stable ID.

**Approved numeric priority:** every new task defaults to **5**, leaving 1–4 for more urgent work
without labeling every capture highest priority. Only positive integers; no
arbitrary product maximum. A proposed signed 64-bit representation has a documented
technical range (1..9223372036854775807), matching SQLite/MariaDB integer and
cross-platform serialization capabilities, with no silent clamping. Priority is a
Task property, independent of context order, due date, lifecycle and PeriodObjective
ranking. Recurring instances may override priority/order once Phase 2 exists.

Approved default context-grouped daily sort tuple (manual keys are hidden, never
a visible subpriority field):

1. Context assignment visibility: assigned groups first, No context last.
2. User-defined context sort key, then context UUID for equal keys.
3. Numeric task/occurrence priority ascending (1 highest).
4. Manual fractional ordering key **within that context/priority band**.
5. Stable task UUID; occurrence UUID is an additional final tie-break when several
   instances of the same task are displayed.

Context order wins even when Evening has priority 1 and Morning has priority 5.
The same base task order is used across dates/views, not an undocumented per-day
order override. An instance inherits the template's priority/key unless explicitly
overridden; several inherited instances are ordered deterministically by identity.

**Approved drag policy: numeric priority plus a separate hidden manual position.** Choose the
immediate successor at the insertion line: adopt its numeric priority and insert
before it within that band. At the end use the predecessor's priority and insert
after it. At an empty destination retain the dragged task's priority. Remove the
moving row(s) before choosing anchors. Equal-priority drops change only manual
position; crossing priority bands **may change the dragged task's numeric priority**.
Never renumber unrelated priorities. Preview the exact context, resulting priority
and before/after neighbor; commit only on drop. Initially support single-row moves.

Keep the recommendation for variable-length fractional rank tokens, not floating
point or timestamps. Tokens are not shown/editable as subpriority. Comparison must
be unsigned bytewise lexicographic on a canonical ASCII token encoding, case-
sensitive, with no locale collation, case folding, whitespace trimming or numeric
conversion. The token generator must admit valid keys between its canonical keys;
do not assume arbitrary string midpoints form a correct fractional-index algorithm.
C++, MariaDB and SQLite must use the same byte order; stable canonical UUID order
breaks equal-key ties after reloads. Context tokens use the same comparison contract.

For a drop, remove the moved target before resolving anchors. In its destination
context/priority band, generate between immediate predecessor/successor keys, before
the first key at the beginning, or after the last at the end. An empty band gets
an initial canonical key. Cross-band/context moves generate a *destination* key,
not a reused source key. Preserve all unrelated priorities and relative ordering.
Only the moved row normally changes; normalization may change nearby tokens but
must preserve their relative order.

Freeze/test the token alphabet, canonical format and end/between generators before
Phase 1.3. Choose a documented length threshold and bounded local normalization
window then; no specific encoding, threshold or ordering implementation is added
now. When tokens grow too long or collided keys leave no insertion space, normalize
the affected local window/band transactionally, expand within that band only if
necessary, or reject/retry rather than silently reorder unrelated tasks. Do not
routinely renumber a whole dataset or change unrelated numeric priorities.

A move receipt captures source/destination context, numeric priority, old/new key,
anchor IDs/revisions, and before/after keys for every normalization participant.
Undo/redo restores those previous positions as one logical operation when revision
preconditions still hold. If anchors or participants changed, revalidate and report
a conflict rather than overwrite them; immediate undo with unchanged data restores
the prior tuple exactly. Direct numeric-priority editing inserts at the end of the
new priority band. No user-visible subpriority editor is introduced.

Future synchronization carries stable IDs, rank tokens and atomic move/normalization
receipts under the existing revisioned command protocol. Concurrent insertions can
produce equal tokens: UUID ties make reloads deterministic, but do not resolve
conflicting moves. Validate anchors/revisions on the server; apply the existing
conflict policy and normalize deliberately if needed. Never use client clock order.

Context/priority assignment is task-level initially. A recurring-instance reorder
uses its priority/order override; changing its context affects the template and
all occurrences and must be presented as a series-wide context change, with an
explicit scope confirmation. Per-occurrence context overrides are deferred.

## Drag feedback and sorted/filtered views

Use Qt model/view flags, MIME data with stable IDs, supportedDropActions,
canDropMimeData/dropMimeData and move-row notifications. A proxy maps presentation
positions to source identities; row numbers are never domain IDs. Use the normal
view/delegate drop indicator or a small presentation override to draw an insertion
line **between** rows, not merely a highlighted destination. Show the destination
context in both the indicator label and status bar; support head/tail/empty groups
and a clear No context drop target. Dropping there removes the primary assignment.
No database mutation occurs during hover, autoscroll or drag initiation; Escape,
outside/invalid drops and cancelled drags leave every property unchanged.

Recommendation: enable reorder drops only in the default context/priority/manual
mode, with no row-hiding filters/search/owner scope or completed-history expansion.
A daily view is inherently date-scoped: anchors refer to its visible work targets,
while hidden targets retain keys; insert immediately before the visible successor
in the full band (or after the predecessor at the end). Preview names of those
anchors, not an absolute position in unseen dates. This is a deliberate ordering
operation, unlike merely applying a filter. Group collapse is allowed; header drops
mean end-of-group, explicitly previewed. Reject an ambiguous/changed anchor at commit.

For title/due-date sorts, narrowed filters or history views, explain why dropping
is disabled and offer “Switch to manual order / clear filters.” Selection/filtering
and header sorting alone never change saved priority/order. The task editor still
offers explicit context/priority commands in every valid view. Mobile may later
support equivalent intents without requiring desktop gestures.

## Date highlighting

Presentation preferences hold separate light/dark palette defaults, user overrides
and enabled rules. Proposed roles: overdue = dark red/light theme, light red/dark;
due today = dark amber/light, pale amber/dark; tomorrow = dark blue/light, light
blue/dark; later/no date = palette foreground; completed = muted palette foreground
with “Completed” text/check state. Validate contrast in the actual chosen palettes,
including selected rows and high-contrast modes; do not hardcode these as the only
colors users can choose. Due text/date badges also say Overdue/Today/Tomorrow;
completion may add strikeout. Color is never the sole signal.

Precedence: completed presentation suppresses urgency color; otherwise overdue,
today, tomorrow, later/no-date, in that mutually exclusive order. Work-progress and
Done for Today badges remain separate. Selection/focus contrast takes precedence
over custom colors while text/badges preserve meaning. Dates are dueDate (or an
occurrence override), not allocation dates. Future user highlighting rules can use
an ordered rule list after built-in lifecycle handling; no rule editor now.

## Filters and date boundaries

Let D be today's date in configured calendarTimeZone, tomorrow=D+1 calendar day,
and W the start of the week containing D according to weekStartsOn. Date-only
ranges are **[startDate, endDateExclusive)**; add calendar days, not fixed UTC
24-hour intervals. UI end dates are inclusive and convert to the following date
on save. Tasks without dueDate are excluded from every due-range filter.

| Filter | Due-date predicate |
| --- | --- |
| Overdue | dueDate < D |
| Due today | D <= dueDate < D+1 |
| Due by today | dueDate < D+1, including all overdue dates |
| Due tomorrow | D+1 <= dueDate < D+2 |
| Due by tomorrow | dueDate < D+2, including all overdue dates |
| Due by end of current week | dueDate < W+7, including overdue and earlier-week dates |
| Due during current sprint | selected current sprint start <= dueDate < endDateExclusive; excludes older overdue dates outside that range |
| Due during current quarter | current quarter start <= dueDate < endDateExclusive; same range rule |
| Without due dates | dueDate is null |

Default status scope is lifecycleStatus=active, excluding effective archive and
someday where appropriate. Phase 1.1 uses active/completed; later onHold/cancelled
require explicit additional status choices. “Show Completed” adds completed rows to
the current result; “Completed only” selects just them. It does not remove date,
context or ownership predicates. Explicit completed-only filtering replaces the
default active status predicate rather than ANDing an impossible combination.

Support primary context(s) including No context, numeric priority equality/range,
and pillar/project/objective filters. Recommendation: pillar and project selection
include descendants by default, with a direct-only toggle; objective selects its
tasks. Context filters consider the effective primary context as for grouping and
can explicitly include archived assignments. Retain a typed FilterSpec containing
status set, optional date criterion, context IDs, priority range, owner scope,
allocation period and sort/group modes. AND different criteria; OR values within
one selector. Keep due criteria single-choice initially. Future saved filters store
a versioned FilterSpec, not SQL text or a new query language.

“Scheduled this sprint” uses live allocations with status planned or doneForPeriod
to that sprint, or daily allocations whose dates fall within its interval,
deduplicated by task/occurrence. A broader quarter allocation alone is not a
sprint allocation. Do not
infer it from dueDate or objective selection. Broad sprint commitments do not
imply daily dates. Date changes recompute visible results; no task is moved merely
because a filter or period boundary changes. All date logic is shared/testable and
refreshes at zone midnight, preference changes and resume from suspension.

## Quarters and sprints

PlanningPeriod retains UUID, label, horizon, startDate and endDateExclusive.
Default quarters are Jan 1–Apr 1, Apr 1–Jul 1, Jul 1–Oct 1, Oct 1–Jan 1 of the
next year. Fiscal-quarter generation is deferred. Default sprints are calendar
months, e.g. November 2026 is [2026-11-01, 2026-12-01). Users may instead enter
custom inclusive start/end dates, converted to half-open storage bounds.

Recommendation: identify the current period by containing D; never silently generate
persisted periods as a side effect of filtering. With none, show “No current sprint/
quarter” and offer creation/selection. Permit overlapping custom periods, but when
more than one contains D require an explicit active-period selection and show its
label/bounds; do not choose arbitrarily. A remembered selection is valid as “current”
only while it contains D and is live. Outside that interval it is an explicitly
selected historical/future period, not current. Defaults for generated quarters
remain non-overlapping. Week/sprint/quarter boundaries need not form a strict tree.

Period-range edits preview affected filters and commitments, validate start<end,
and update the same UUID. Objective selections and direct period allocations remain
linked; dated allocations do not move, and out-of-range dated work is flagged for
review. Do not rewrite daily work history or automatically roll unfinished work.
Undo restores bounds when revision checks permit. A planning-period change and a
scheduling change are separate commands unless the user explicitly confirms a
single combined operation. Day bounds remain exactly one calendar day.

## Phase 1.2 source implementation — 2026-11-16

The organization policy above is approved by D1–D7 in
[Phase1.2.md](milestones/Phase1.2.md). Source now provides Organize and tree context
menu actions for creation, Edit/Rename, Move, Archive and Restore, plus New Task
under a selected project/objective. Global New Task stays independent. Task dialogs
choose one objective or direct project, or Independent, atomically with edits.

Show Archived reveals explicit and inherited indicators. Restore clears only the
selected explicit flag; Locate Archived Ancestor navigates to an ancestor that
must be restored separately. Editing existing archived work does not unarchive it;
creation under archived owners is blocked. Moves into archived owners warn and
bind confirmation to the preview revisions. Move/archive impact summaries include
all descendant organizations and tasks, including completed/archived work omitted
by filters. Tombstones are not counted as live descendants. Project/objective
completion and user deletion remain deferred. Duplicate names are allowed; tree
and picker labels add type/UUID when names repeat, with full paths/UUID tooltips.

Project/objective navigation mode, selected/expanded UUIDs and archive visibility
use local QSettings. Organization records and task ownership persist through the
repository. Live restart/GUI validation has not occurred for this source increment;
offline fake-session tests are not a substitute. Contexts, drag ordering, progress,
dates, planning and sync described elsewhere remain later-phase designs.


## Phase 1.2 usability refinement — 2026-11-18

The owner's focused refinement request supersedes the earlier independent-global
New Task behavior above. All New Task entry points now default to the selected
active objective/project; pillar, archived and global selections default to
Independent. Choose Owner retains Independent and never permits direct pillar
ownership. Existing task editing preserves its actual owner.

The toolbar + menu and tree context menu share creation generation: New Task,
separator, legal child actions, separator when needed, New Pillar. Pillars offer
Subpillar/Project/Objective; projects offer Subproject/Objective; objectives and
archived/global selections offer no organizational children. New Pillar means a
root pillar; creation dialogs still allow choosing another valid parent. Context
edit/move/archive/restore actions follow the creation section.

All tasks and Independent tasks precede a nonselectable Organization separator. Every entity
has a persistent visible Pillar/Subpillar/Project/Subproject/Objective type prefix,
type/path/UUID tooltip and selected-type/path details. Siblings group pillars,
projects and objectives, then sort raw titles case-insensitively with typed UUID
as deterministic tie-breaker. Selection/expansion remain UUID-based across refresh;
no stored manual position exists. Show Archived defaults off only when no saved
preference exists; explicit saved values survive.

Project-oriented tree drag-and-drop supports dropping one organization **onto**
a legal pillar/project parent. It opens the existing Move parent picker with the
destination selected, then the existing subtree/archive preview. Cancellation,
invalid/unchanged parents, cycles, stale model drags, foreign-model payloads and
between-row drops do not move records. Busy/unavailable and objective-oriented
views disable dragging. Root-pillar promotion remains available through Move's
No parent choice. Qt drag events emit intent only; the existing application move
command revalidates workspace/revisions and commits transactionally with shared
undo/redo. No task dragging, priority changes or manual ordering is introduced.


## Phase 1.2 tree counts and presentation — 2026-11-18

This owner-approved refinement supersedes the earlier type-prefix and saved-archive
presentation above. The separator is **Pillars**. Show Archived is session-only:
every application start unchecks it and hides effectively archived entities,
ignoring any historical QSettings value. Other settings retain existing behavior;
a saved selection hidden by the active filter falls back to All Tasks.

Every organization label shows its name followed by its open-task count, including
(0), without a full type prefix. Existing duplicate-name disambiguation remains.
Pillars/subpillars include their entire subtree, projects/subprojects include
direct tasks and descendant objective/project tasks, and objectives include their
direct tasks. Count each active, non-tombstoned task once at its owner and propagate
upward; exclude effective archive, completed tasks and independent tasks from all
organization counts. Counts do not depend on search, selection or task filters.
They are derived in memory from the loaded workspace, with iterative inheritance
and bottom-up aggregation; no SQL-per-item or persisted count state exists.

Qt palette-aware vector icons replace type prefixes: columns for pillars, a folder
for projects, and a target for objectives, with a small corner mark for nested
pillars/projects. Names/counts remain text; type, path, UUID, count and archive
status are exposed in tooltips and accessible roles. Icons use palette text and
highlighted-text colors and scale through QIconEngine, without emoji, theme icon
packages, bitmap assets or a new SVG dependency. Native light/dark/HiDPI appearance
on both platforms still needs owner observation.

Alphabetical grouping sorts raw names, never rendered counts. Workspace refreshes
following tasks, moves, archive/restore and shared undo/redo recalculate counts;
UUID-based selection/expansion remains intact. Creation remains exclusively the
+ toolbar button and contextual menus (New Task first, New Pillar last in creation
sections); Task-menu/keyboard actions remain available without separate creation
buttons. Ownership and organizational reparenting rules are unchanged.

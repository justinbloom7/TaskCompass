# Requirements and review decisions

**Confirmed** means requested by the user. **Proposed** means a recommendation for
review, not a settled product or technology decision. Deferred features still
influence the design; they need not ship in the first usable release.

## Confirmed scope

The [Milestone 1.4 specification](phase1.4/Specification.md) governs the approved
changes to calendar, deadlines, allocations, workflow, preferences and desktop
presentation. The [Milestone 1.4 record](milestones/Phase1.4.md) records delivery
and acceptance: Stages A–G are accepted at 65%; Stage F Steps 1–6 are
accepted with documented validation deferrals. Stage G Steps 1–5 are accepted;
focused Linux T08.01–T08.16 and T08.18–T08.19 passed, with T08.17 and T08.20
deferred to Stage J. D-09 is resolved using existing schema 4 source/date
fields without migration. Stage H implementation is authorized and in progress;
focused Linux desktop and synthetic Missed-reconciliation tests pass. H-01–H-11
remain unrun pending runtime-account setup and separate GUI approval. Schema 4 is implemented for
the accepted Stage C–E scope; R07 implementation has focused offline Linux
coverage. The approved Stage F native attempt remains an original FAIL after
writes due to an incorrect Context receipt-shape assertion; a separate offline
reconciliation PASS was accepted for persisted-state evidence. The remaining
R07/T07 requirements are not waived: their exact current coverage, remaining
gaps and assigned Stage H/J/K or Milestone 5 follow-up are listed in the
[verification matrix](phase1.4/Verification.md#stage-f-acceptance-and-deferred-t07-coverage-assignment).
Historical proposals
and ordering decisions below describe their original phases. Sprint/quarter
filters and guided planning remain future work.

| Area | Requirement |
| --- | --- |
| Product | Traditional desktop task manager with sophisticated guided planning; desktop is primary and eventually provides the complete feature set. Not a general life-management suite. |
| Desktop UI | C++20 with Qt 6 Widgets; CMake CLI/VIM workflow. Menus, toolbars, shortcuts, pillar/project trees, sortable/filterable task tables/lists and manual ordering, splitters/resizable panels, editors/dialogs, and guided planning. |
| Shared core | Shared C++ domain rules and application use cases independent of Widgets and QML; separate presentations, persistence, and future sync infrastructure. No generic UI abstraction framework. |
| Platforms | Offline desktop first on CentOS Stream 9; Windows executable builds on Windows/VM are acceptable; native iPhone app later, possible Android. |
| Storage/deployment | MariaDB on Linux, like eEnvelopes; local database operation with a path to self-hosted or managed online storage. Mobile must still work offline. |
| Internet service and sync | Native phone connects over the internet to a TaskCompass service hosted on Linux or Windows. Phone-local and service-side databases synchronize changes in both directions, including offline edits after reconnection. |
| Pillars | Editable/reorganizable, relatively permanent responsibilities; arbitrarily nested subpillars; directly contain projects and objectives. A task's organizational placement follows its objective or direct project. Context is independent of organizational ownership. |
| Objectives | Flat outcomes/milestones, lasting weeks to years; exactly one pillar/subpillar or project parent; may contain tasks and span multiple sprints. Lifecycle and parent are independent of sprint selection. |
| Projects | Bodies of related work, possibly long-running; exactly one pillar/subpillar or parent-project owner; may contain subprojects, objectives and direct tasks without objectives. |
| Tasks | Tasks support Consumable and Repeatable types and optional organizational ownership. Phase 1.4 keeps repeatable tasks active without recurrence generation. Context belongs to each allocation. |
| Sprint objectives | Objectives and sprints are many-to-many selections. Removing a selection never deletes the objective/tasks or changes its parent. Selection, task scheduling and actual work/completion are separate; no automatic rollover. |
| Navigation views | Project-oriented pillar/subpillar/project/objective tree with direct-project and objective tasks; objective-oriented view with ownership context; sprint-oriented view of selected objectives/tasks. All reference the same records. |
| Planning | Quarterly, sprint, weekly, daily; configurable sprint duration initially one month; eventual wizard sessions. |
| Reviews | Objectives, commitments, unallocated tasks, unfinished scheduled work, rescheduling, period selection, workload, and priorities. |
| Unfinished work | Phase 1.4 keeps earlier commitments outstanding until a later qualifying scheduled date for the same task is reached or the user resolves them. No automatic date movement. |
| Capacity | Advisory warnings if implemented; never a hard scheduling restriction. |
| Protected days | Configurable preferences, including Sunday family/council/planning emphasis; manual scheduling always possible. |
| Organizational management | Create/edit/rename/move/archive/restore pillars and nested subpillars; projects/subprojects; flat objectives. Create tasks under objectives, directly under projects, or independently. Validate cycles and parent constraints. |
| Daily use | In schema 3 Done for Today clears a consumable due date or advances a repeatable due date. Phase 1.4 Done for Now resolves the selected commitment, records work and applies successor rules while preserving the task deadline. Completed is a consumable task action. |
| Progress/completion | Work against current local calendar date without completing; undo with history preserved; additional work on later days. Completion updates lifecycle/completedAt, hides by default, supports show filters, undo and explicit reopen; recurring operations target instances. No unrelated Task booleans. |
| Undo/redo | Shared typed commands, transactional inverse/redo receipts and persistent history from Phase 1.1. Desktop session history across views; failures do not move history index; sync compensation is a new revisioned operation. |
| Contexts | User-defined optional contexts retain their own order. Schema 3 provides one primary assignment; Phase 1.4 assigns context per allocation and permits multiple commitments. |
| Numeric priority | Positive integers, 1 highest; every capture defaults to 5; explicitly editable; no arbitrary product maximum. Independent of context order, objective sprint rank, due dates and lifecycle. |
| Hidden manual order | Phase 1.4 defaults to chronological allocation grouping with a context-first alternative. Both use the same binary-safe allocation key within eligible groups. |
| Drag/drop | Phase 1.4 eligible grouped views support atomic context, priority and manual order movement. Chronological movement stays within matching effective date/time groups. |
| Dates/presentation | Phase 1.4 separates deadline and scheduling urgency, with customizable, theme-aware color and noncolor cues. Task deadlines support date-only, floating and fixed times. |
| Filters | Phase 1.4 distinguishes effective, due and scheduled dates with cumulative and bounded filters, organizational and allocation visibility, and ordinary category conjunction. Sprint/quarter predicates are deferred. |
| Periods | UUID/label/horizon/start/end for quarters and sprints; half-open stored bounds, calendar quarters/month sprints by default, custom sprint dates; disambiguate overlapping current periods. Objective selection never schedules tasks automatically. |
| Custom fields | Future task-first typed definitions/options/values for text/integer/decimal/date/boolean/single/multichoice; optional editors/columns/sort/filter; no physical Task column per user field. |
| License | GPL-3.0-or-later for project-owned work; dependency notices and release obligations retained; future iOS distribution needs specific review. |
| Separation | Task lifecycle, allocation status, deadline, schedule, actual work and completion are distinct. Unallocated is an ongoing allocation status in Phase 1.4. |
| Capture | Fast independent-task entry; future mobile voice capture independent of speech provider. |
| Long term | Someday/long-term work stays available without cluttering daily planning. |
| Current iteration | Phase 1.3 was formally accepted on 2026-12-04 on Linux and native Windows. Phase 1.4 implementation and acceptance are tracked in the [milestone](milestones/Phase1.4.md). |

## Proposed behavior needing review

| Decision | Alternatives | Recommendation and reason |
| --- | --- | --- |
| Desktop toolchain versions | Compatible Qt 6/compiler/CMake and connector versions | C++20/Qt 6 Widgets is decided; validate exact versions and MariaDB driver on CentOS and Windows. See Architecture.md. |
| Mobile strategy | Qt Quick/QML or another native-compatible presentation | Separate, potentially reduced mobile UI using shared C++ use cases; Qt Quick/QML remains provisional. Candidate features: capture, today, completion, Done for Today and basic task editing; scope undecided. Evaluate native iOS suitability, licensing, macOS/Xcode tooling and core integration when mobile work begins. Android optional. |
| Lifecycle vocabulary | Simple active/completed; add hold/cancel/archive | Propose active, onHold, completed, cancelled; archive separately. Final labels and reopen semantics need review. |
| Work history | Retain stored work and correction history | Keep Work History outside the primary task controls. The proposed Done for Today command records the scheduling decision in command history. |
| Recurrence | Reopen same task; independent occurrences; cloned tasks | Template plus stable occurrences with independent completion and allocation; preserve history. Start with fixed calendar dates; completion-relative repetition later. |
| Missed recurring work (future occurrence model) | Accumulate; skip; coalesce | Retain generated unfinished occurrences; never silently move/complete them. Review UI needs a backlog summary. Decide generation window and optional explicit skip policy. |
| Scheduling granularity | Dates only; timed appointments | Date and period allocations first; distinguish due date from planned date. Time-of-day sessions deferred. |
| Current sprint/quarter | Reject overlap; allow overlap with explicit selection | Recommend permit overlapping custom periods, require explicit current choice when ambiguous, and show bounds. Defaults are calendar month/quarter. Range edits keep IDs and flag commitments for review without moving dated work. |
| Period relationships | Strict quarter→sprint→week→day tree; independent intervals | Independent date intervals because weeks/sprints cross quarter boundaries. Associations derived by overlap; no forced parent. |
| Session undo | QUndoStack as domain engine; receipt adapter; custom controller | Recommend shared CommandService + commit-gated desktop history adapter; evaluate QUndoStack bookkeeping only. Session stack default 100 commands, durable audit retained separately. |
| Archive/move with children | Mutate every descendant; inherited effective archive | Recommend parent-reference moves and effective descendant archive; preserve descendant explicit flags/history. Restore never silently unarchives ancestors/children. |
| Independent tasks/someday | Lifecycle status; organizational ownership | Independent tasks have no Project or Objective owner and are not a separate task state. Someday is planning visibility, independent of active/completed status and allocation. |
| Dependencies | Hard blocking; warning; general relation graph | Completion dependencies block suggested “next actions”; explicit manual scheduling still allowed with a warning. Non-blocking related links separate. |
| Wizard persistence | Ephemeral pages; saved draft | Saved resumable draft; explicit confirmation applies changes atomically, and revalidates changed tasks. |
| Hosting | Managed provider; user-operated endpoint; local network | MariaDB default; configurable HTTPS endpoint with self-hosted/managed server storage. Alternative service adapters remain possible; no sync service now. |
| Conflicts | Last writer wins; CRDT; explicit conflicts | Optimistic revisions with explicit review for competing edits; avoid silent data loss and premature CRDT complexity. |

## Decisions to settle before the first application slice

1. Select compatible C++20/Qt 6 Widgets, CMake, compiler and MariaDB connector
   versions and a distribution approach; the desktop language/framework is decided.
   Decide whether shared value types use only standard C++ or allow Qt Core, while
   keeping Widgets and QML out of domain/application interfaces.
2. Implement the confirmed exclusive parent rules in DataModel.md when Phase 1.2
   is authorized; review archive/move policy and physical constraints first.
   Flat objectives and single-parent membership are settled, not open alternatives.
3. Approve the proposed CommandService/desktop history failure policy before
   Phase 1.1; introduce it with the first persistent edits, not retroactively.
4. Phase 1.3 accepted context, priority, hidden order, fractional-token normalization
   and the configured calendar zone for Done for Today. Calendar and interaction
   decisions for future planning remain in their respective milestones.
5. Resolve MariaDB physical naming/collation and migration portability before
   persistence implementation. Desktop/service MariaDB, mobile SQLite, and Windows
   builds on Windows remain the storage/platform direction. Mobile UI scope, toolkit
   and macOS/Xcode build access are later decisions, not desktop-prototype gates.

Later review gates: recurrence rules (month-end, DST, missed occurrences, edits to a
series); canonical rank encoding/rebalance; hard versus advisory dependency
behavior; optional Android; hosting/authentication; privacy/encryption; deletion
retention and maximum offline interval. None is silently treated as finalized.

## Resolved relationships and remaining choices

The prior many-to-many project/objective, task/objective and explicit pillar links
were proposals, not requirements that demand retention. They are replaced by the
confirmed single-parent hierarchy. No remaining confirmed requirement conflicts
with these cardinalities; context is inherited through organizational ownership.
Direct task-to-pillar ownership is excluded by the specified task parent choices.

Physical constraint/index choices and historical path snapshots remain open. The
recommended parent move/archive/restore UX is now detailed in Interactions.md;
retain current-context queries and reject deletion with live children until reassignment.
These details do not block Phase 0.1 fixture/technology validation. Organizational
membership is settled; sprint selection never becomes ownership or task scheduling.

## Phase 0.2 specification references

[Interactions.md](Interactions.md) defines menus/editors, daily state transitions,
context ordering, drop priority changes/feedback, precise date predicates and period
selection. [Architecture.md](Architecture.md) specifies commit-gated undo/redo and
shared boundaries. [DataModel.md](DataModel.md) proposes persistence additions;
[Roadmap.md](Roadmap.md) orders their delivery and validation. These documents
distinguish confirmed capabilities from recommended policies awaiting review.
[Licensing.md](Licensing.md) records the license grant, dependency evidence and
unresolved native-iOS release concerns. No Phase 0.2 behavior is implied to exist
in the Phase 0.1 prototype.

## Approved ordering behavior — 2026-11-11

Context position takes precedence over numeric priority; No context is always last.
New tasks default to 5; 1 is highest. Manual positions are hidden and persistent
within context/priority bands. Same-priority drags never change numeric priority;
cross-priority drags adopt the existing successor/predecessor anchor policy with
an explicit resulting-priority preview. Cross-context moves update assignment and
destination order together, including removal of assignment for No context, as one
undoable transaction. Never renumber unrelated priorities or reorder unrelated work.

Variable-length fractional tokens remain the recommended physical rank family,
with binary deterministic comparison. Token alphabet/encoding, length threshold,
normalization window/algorithm, and physical indexes remain implementation choices;
the user-visible behavior is settled. See Interactions.md and DataModel.md. This
approval does not authorize implementing ordering or starting Phase 1.1.

## Phase 1.2 approved refinements — 2026-11-16

D1–D7 in [Phase1.2.md](milestones/Phase1.2.md) supersede earlier archive/move
recommendations for this milestone. Archive/restore changes only the selected
explicit flag; inherited archive is derived. Archived work must be discoverable
and explicitly restorable. Moves preserve descendant IDs/flags/history; prevent
cycles and cross-dataset ownership under a shared mutation lease and transaction.
No project/objective completion fields or user deletion in Phase 1.2. Undo-create
uses dependency-safe tombstones. One chronological command engine serves all four
entity types, with revision checks and touched-field compensation. The shared core
uses standard C++ only. Source implementation is not evidence of live validation.

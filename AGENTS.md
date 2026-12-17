<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# TaskCompass repository instructions

These are permanent project-wide development and reporting instructions. Read
them before working in this repository. Keep milestone-specific scope, decisions,
approvals and results in the applicable milestone document, not in this file.
Explicit owner instructions take precedence; identify design conflicts rather
than silently introducing architectural or scope changes.

## Design baseline and conventions

### Progression terminology

Use this hierarchy in plans, progress reports, approvals, tests, documentation,
and operator-facing output:

- **Milestone** is the highest level and is identified numerically, for example
  Milestone 1.4. Prefer “Milestone” over “Phase”. Existing filenames and
  identifiers containing `Phase` remain unchanged when they are interfaces or
  historical references.
- **Stage** is the next level and is identified alphabetically, for example
  Stage C.
- **Step** is a numbered subdivision of a stage, for example Step 7. The eight
  numbered validation operations within Milestone 1.4 Stage C are Steps 1–8,
  not Stages 1–8.
- Further subdivisions use hierarchical decimal numbering, such as Step 7.1 or
  Step 7.1.1. Add decimal subdivisions as needed without introducing another
  named progression level.

### Task navigation terminology

Use **All tasks** for the view containing every task and **Independent tasks**
for tasks without a Project or Objective owner. Do not label that view or its
tasks with a separate entity or task state; it is the independent-task scope.
Use these terms in current GUI labels, documentation, tests and operator
instructions. Preserve old labels only when accurately quoting historical
UI/evidence or a machine-readable legacy identifier.

When recording earlier material that used different labels, identify those
labels as historical terminology and map them to this hierarchy. Preserve
historical evidence and machine-readable names, requirement identifiers,
filenames, paths, checkpoint identifiers, command-line options, and serialized
status fields when renaming could break compatibility or invalidate evidence.
Do not change milestone scope, stage weights, acceptance criteria, or behavior
as part of terminology corrections.

Review the relevant authoritative design documents before changes:

- [Requirements](docs/Requirements.md).
- [Architecture](docs/Architecture.md).
- [Data model](docs/DataModel.md).
- [Interactions](docs/Interactions.md).
- [Roadmap](docs/Roadmap.md).

Use [Building](docs/Building.md), [Installation](docs/Installation.md) and the
applicable milestone for commands and actual validation evidence. Distinguish
confirmed requirements, proposed designs, implemented behavior and historical
observations. Later explicit decisions supersede earlier proposals; preserve the
record of that transition.

- Desktop: C++20, Qt 6 Widgets, CMake and MariaDB. Preserve Linux and Windows
  support. Development must work from a terminal with VIM; do not require an IDE
  or introduce editor-specific workflows. Windows builds run on Windows or a VM;
  Linux-to-Windows cross-compilation is not required.
- Keep domain and application logic independent of GUI and persistence
  implementations. Put Widgets presentation and database-specific concerns in
  separate adapters. Follow the approved transaction, revision and command design.
- Constants: `UPPER_CASE_SNAKE_CASE`. Variables/functions: `camelCase`.
  Classes and corresponding filenames: `PascalCase`.
- Use 3-space indentation and opening braces on the declaration/control line.
  For multiline declarations/calls, put the first parameter immediately after
  `(`, align subsequent parameters vertically, and keep `)` on the final parameter
  line. Use required Qt interface/override names; discuss other language-specific
  naming exceptions before introducing them.
- Favor focused, maintainable code. Avoid unnecessary dependencies, speculative
  abstractions, unrelated refactoring and general GUI redesign. Do not install
  dependencies or modify system packages without approval.
- Implement only the authorized milestone scope. Future requirements influence
  boundaries but do not authorize implementing future features. Preserve existing
  functionality and the accepted prototype unless a change is explicitly in scope.
- Preserve GPL-3.0-or-later and documented third-party licensing obligations.

## Milestone record

Every implementation milestone must have a Markdown document at
`docs/milestones/Phase<version>.md`, such as
[Phase 1.1](docs/milestones/Phase1.1.md). Create or review it before implementation.
It is the authoritative record of that milestone's implementation and review
history; the roadmap remains the cross-milestone overview.

Each milestone document must include:

1. Status and scope.
2. Prerequisites and relevant baseline information.
3. Implementation plan and architectural decisions.
4. Files created or modified.
5. Database schema and migration changes, when applicable.
6. Tests performed, exact commands and actual results.
7. Known issues, limitations and deferred work.
8. Approval requests and decisions.
9. Remaining work and completion criteria.

Use dated progress entries and clear current-status pointers. Preserve
chronological progress, prior decisions, failures and results. Append or label
superseding information; do not silently replace historical evidence with newer
claims. Mark nonapplicable items explicitly rather than implying work was done.

## Reporting and review

Before concluding a significant implementation step or requesting approval:

1. Update the milestone document with the complete technical report needed for
   independent review, including changes, decisions, files and validation.
2. Clearly distinguish implemented, proposed, tested, untested and pending items.
   Separate agent-executed evidence from owner-reported verification and assumptions.
3. Include exact commands, concrete SQL and relevant error messages where
   appropriate, with credentials and sensitive values omitted or redacted.
4. Identify unresolved decisions and outstanding work. When authorization is
   needed, include a clearly labeled **Approval Requested** section describing
   the exact action, target, scope, risks and applicable recovery procedure.
5. Finish updating the document before stopping at an approval checkpoint.

Keep terminal responses brief: summarize the outcome, files changed and conflicts,
and point to the milestone for the full report. Do not leave essential review
information only in the conversation. The owner commits and pushes files for
external review; that intention is not authorization for Codex to do so.

## Approval checkpoints

Stop and request explicit approval before:

- Executing live database migrations.
- Creating/changing database accounts or privileges.
- Destructive or potentially irreversible operations.
- Major architectural changes outside the approved plan.
- Expanding an approved milestone's scope.
- Committing, merging, tagging or pushing repository changes.

Source-code approval does not imply live database approval. Never infer approval
from an earlier milestone or from silence. Honor explicit authorization already
given for the specific action and scope; do not broaden it. Prepare the concrete
SQL/procedure and complete safe, authorized source/documentation work before
requesting the final approval needed for execution.

## Operator interaction

Owner preference: development scripts must not require typing approval phrases,
restating known targets, or redundant yes/no confirmations. Keep password prompts
and requests for genuinely missing information only. Show operations and required
preconditions as notices; preserve automatic target/identity/evidence checks and
interrupted-operation guards. Existing explicit command-line opt-in flags can
remain. Do not silently replay a potentially partial database operation after an
interruption; inspect its actual stage/evidence before proposing recovery.

## Database safety

- Database credential policy applies to every database account, including
  temporary, development and isolated-test accounts. Never generate passwords
  automatically. Every password must be explicitly chosen by the owner; do not
  impose length, complexity, entropy or rotation requirements. Reuse an existing
  authorized account and credential when appropriate instead of creating an
  unnecessary account. Obtain credentials only through secure, non-echoing local
  prompts; never ask the owner to send a password through Codex conversation.
- Support optional, owner-approved protected local credential storage so an
  explicitly chosen credential can be reused across application restarts, host
  reboots, validation steps and Codex sessions. Use an OS-protected credential
  store (Windows user-bound DPAPI; Linux Secret Service/keyring when available).
  Do not fall back to plaintext files, source, shell history, environment files,
  logs or evidence. If the protected store is unavailable, prompt locally for
  the owner-chosen password and retain it only in memory for that invocation.
- Never print passwords or place them in command-line arguments, logs, execution
  evidence, source files, build artifacts or Git. Use the documented secret
  handling mechanism and redact connector/client errors. Never automatically
  reset or rotate an account password. Any password change requires explicit
  owner authorization for that exact account and isolated fixture; a hidden
  prompt or an ordinary validation command is not authorization. If a credential
  is unavailable or authentication fails, stop safely and name the account and
  fixture without changing it. Do not modify existing accounts or passwords to
  implement this policy. Review any script that creates accounts or submits
  password-changing SQL before reusing it.
- Access only explicitly authorized TaskCompass databases. Never access or modify
  unrelated databases, including eEnvelopes; do not reuse their credentials.
- Preserve separate diagnostic, runtime, migration and test privileges. Use
  least-privilege accounts, bound query parameters and approved transaction rules.
  Do not use elevated accounts for application connectivity.
- Never commit credentials or put them in source, build artifacts, logs or command
  history. Use the documented secret-handling mechanism; examples use placeholders.
- Integration tests require an explicitly configured, isolated database. Ordinary
  tests must not implicitly connect to a live database. Never destructively reset
  a development database as test cleanup.
- Do not automatically repair, reset or destroy database contents. Any deliberate
  destructive test/reset requires explicit approval for that isolated target and
  procedure; keep it opt-in and fail closed on unexpected identities or contents.
- Document migration ordering/version checks, partial-failure detection, recovery
  and backup/rollback limitations before requesting execution approval. Do not
  assume MariaDB DDL rolls back transactionally or silently repair schema history.
- Database-dependent validation must resume safely after host shutdown, reboot or
  VM hibernation. Use the shared readiness adapter before database access. It may
  start/restart only a previously provisioned, identity-verified isolated
  TaskCompass validation fixture under the applicable owner's standing
  authorization. Verify its recorded directory/configuration, executable,
  process, listener, server/database identity and grants; preserve stale PID or
  socket markers as evidence. Start with the existing data directory and a
  bounded wait, then revalidate identity and stage checkpoint before continuing.
  Never infer restart authorization for development/user databases or unrelated
  services. A restart does not authorize reseeding, restoring backups, repeating
  writes, replaying an interrupted migration, fixture replacement or destructive
  recovery. If an operation may have been interrupted, establish its committed
  state from its journal and evidence before allowing continuation. Stop on an
  unexpected process/listener, identity/grant/checkpoint mismatch or startup
  failure, and retain redacted startup diagnostics. Future validation stages
  must use this shared readiness path rather than assume a server stayed running
  between invocations.

## Database schema diagrams

Whenever a migration changes the database schema, update
[docs/diagrams/DatabaseSchema.md](docs/diagrams/DatabaseSchema.md) and
[docs/diagrams/DatabaseSchema.svg](docs/diagrams/DatabaseSchema.svg) in the same
change. Use the cumulative actual migration SQL as authority, not the preliminary
future model or assumptions about a live deployment.

Include all tables, columns, SQL types, nullability, primary/foreign/unique keys,
relationships, CHECK constraints and indexes. Clearly distinguish enforced SQL
foreign keys from logical references without FK constraints, including composite
keys and SQL-permitted cardinalities. Keep the Mermaid source and standalone SVG
consistent, legible and linked from the data model. Update/review any generation
helper for later migrations; do not assume a narrow migration reader applies new
DDL automatically. Record regeneration commands, schema consistency checks, visual
inspection and renderer limitations in the milestone report. Diagram generation
does not authorize database access, migration execution or dependency installation.

## Cross-platform text, scripts and offline fixtures

- Specify `encoding="utf-8"` for project text reads and writes in Python, including
  tests, generated notes, manifests and subprocess text decoding. Do not depend on
  the Windows locale default. If an external tool requires another encoding,
  specify and document that boundary rather than silently replacing bad characters.
- Define line endings at producer/consumer boundaries. Generate canonical UTF-8/LF
  bytes for checksummed fixtures and machine protocols; native Windows Python text
  output must not accidentally translate them to CRLF. Accept CRLF explicitly
  where a native tool legitimately emits it. Never normalize or rewrite sealed
  evidence to make comparisons pass; keep raw integrity checks distinct from
  approved semantic comparisons.
- Offline fixtures must explicitly select each simulated platform and control
  inherited platform/locale/path-conversion state. Do not assume unsetting a
  variable emulates another OS. Exercise Linux and Windows paths with spaces,
  UTF-8 text, LF/CRLF boundaries and inherited MSYS2 state where relevant. Mocked
  platform tests do not establish native Windows compatibility.
- Make fixture failures expose the failing stage/line/exit and relevant captured
  helper output, with secrets redacted. Do not lose unexpected failures inside
  command substitutions. Keep mocks isolated: a missing fake must fail closed,
  never fall back to a real database client, service or preserved database.

### Validation checkpoint and oracle lessons

- Resolve build and evidence roots from the active platform runner and recorded
  configuration. Do not assume a generic `build/` directory exists on a native
  Windows checkout. Print the exact selected path before using it.
- Test numbered script wrappers end to end, including option forwarding,
  preflight and continuation entry points. A helper accepting a flag does not
  prove the operator-facing wrapper passes it through.
- Keep successful checkpoints immutable. When an offline package changes,
  preserve the earlier PASS evidence and create a clearly identified refreshed
  checkpoint. When a native attempt may have written, never replay it merely
  because a later build or oracle was corrected; first reconcile its preserved
  journal, backups, row state and operation identities.
- Distinguish no-write preflight failures from possible-write failures in the
  checkpoint format. A narrowly scoped offline reconciliation may accept a
  prior attempt only when its exact failure, raw integrity evidence, full
  semantic state, prior-row preservation and expected deltas all match. Keep
  the original FAIL and record reconciliation as a separate checkpoint; do not
  rewrite sealed evidence or imply the native process exited successfully.
- Derive row-count expectations from all persisted effects, including
  append-only audit/outbox/work history produced by undo and redo. Check
  semantic links, states, revisions and operation identities as well as counts.
  Account for native identifier casing in semantic comparisons, while retaining
  separate raw checksum checks for sealed SQL backups.
- Test evidence parsers against the actual producer formats and platform
  boundaries: manifest record syntax, whitespace, LF/CRLF, UTF-8, and native
  path conventions. Do not weaken evidence checks or normalize sealed artifacts
  to make a comparison pass.
- Give long-running lifecycle probes flushed begin/completion progress for each
  operation. On failure, report the operation, exit status, redacted diagnostics,
  observed row deltas and the precise preserved evidence path.
- Before requesting native execution, review the complete fresh and recovery
  paths, test offline checkpoint copies using representative preserved formats,
  and verify credential lookup/readiness behavior. Offline mocks do not prove
  native platform behavior; retain the platform-specific execution gate.
- Review these boundaries whenever adding/changing scripts, generators or tests.
  Add a focused regression for a confirmed portability defect where practical.
  Run relevant offline checks on available platforms and require native Windows
  results before declaring a portability fix verified there. Record unavailable
  validation explicitly; do not infer service/database failure from an offline
  fixture failure or weaken production safety checks to accommodate a mock.

## Validation and completion

- Run relevant builds and automated tests after changes. For documentation-only
  work, validate Markdown references and consistency; explain why application
  build/tests were not rerun when they are unaffected.
- Build/validation procedures needing platform, Qt, database server or source
  revision evidence should call `scripts/environment-report.sh` automatically.
  Preserve its timestamped reports/change notes rather than asking the owner to
  gather known version information manually. Label saved server metadata provenance;
  the reporter must not add database connections or credential storage.
- Preserve Linux/Windows compatibility. Distinguish tests actually executed from
  tests pending owner execution or unavailable platforms/services.
- Do not claim validation success without evidence. Record failures, relevant
  errors, unresolved issues and unexecuted checks in the milestone document.
- A successful compile is not milestone completion. Check the approved acceptance
  criteria, required runtime/manual/platform checks and remaining work before
  marking a milestone complete.

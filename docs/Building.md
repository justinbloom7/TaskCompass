# Development guide

Build/validation metadata is collected automatically; see
[automatic environment and build notes](BuildNotes.md) for Linux/Windows report
paths, change tracking and server-evidence provenance.

**Phase 1.3 was formally accepted by the owner on 2026-12-04 on Linux and native Windows MSYS2 UCRT64.**
The persistent desktop opens verified schema 2 or 3 and never migrates
on startup. Phase 1.3 features require schema 3. See the
[Phase 1.3 milestone](milestones/Phase1.3.md) for the current build and
validation record. The older validation procedures below are historical.

Phase 1.4 Stage C adds the schema 4 migration-tool candidate and an
offline SQL preview (`TaskCompassMigrate --print-migration 4`). The desktop
still requires schema 2 or 3 until the schema 4 workspace adapter is
implemented. See the [isolated rehearsal runbook](phase1.4/NativeRehearsal.md)
for authorization and native validation.

The Phase 0.1 prototype is accepted (owner-reported Linux/Windows builds, launches
and CLI/Qt connectivity). Historical observations below remain dated evidence.
Phase 1.1 adds separate executables. The owner reports the isolated integration
suite, development migration, persistent GUI/restart and backup/restore checks
passed on the current host. Windows build/CTest, live integration, migration/grants
and populated backup/restore comparison also passed per owner transcripts on
MariaDB 13.0.2 / UCRT64, Qt 6.12.0 and GCC 16.2.0. The owner accepted Phase 1.1 on
2026-11-14 and confirmed Windows GUI restart with persisted data intact. Preserve
all backup/export artifacts and restored integration databases. Live database
work still requires separate approval.
The authoritative [Phase 1.1 report](milestones/Phase1.1.md) contains SQL, privilege
separation, backup/recovery, commands, test results and pending approvals.

For a step-by-step operator walkthrough, see [Testing Phase 1.1](TestingPhase1.1.md):
database-free tests, isolated integration database/account setup, live test commands
and the separate approval needed before persistent GUI testing.

For a numbered scripted Windows validation route, see
[WindowsPhase1.1.md](WindowsPhase1.1.md). It automates the reviewed provisioning,
migration, backup/restore and full data comparisons while preserving approval
checkpoints. No live operations are performed by help or --print-plan.

## Historical Phase 1.2 source branch

Use [TestingPhase1.2.md](TestingPhase1.2.md) for the numbered offline build/review
and separately gated new-target setup/testing steps. Both CMake live-test options
must remain OFF for ordinary builds. During Phase 1.2, `TaskCompass` required
schema 2 and did not migrate on startup. Both
development upgrades and final runtime privileges passed B7.5 on Linux/Windows
(owner-reported); live GUI acceptance remains distinct from that verification.
Do not run the old Phase 1.1 disposable scripts against preserved restored databases.
The Phase 1.1 commands below remain historical/reference procedures for that phase.

The populated **taskcompass_phase12_test** rehearsals and both development schema2
upgrades passed (see the Phase1.2 milestone). Preserve those databases; do not rerun
reset-capable tests against them. Use [B7.7](Phase1.2B77.md) for historical GUI acceptance
and automatic environment evidence. The [Phase 1.2 acceptance report](Phase1.2B710.md)
records the final backup/restore and acceptance boundaries.

## Phase 1.1 executables and safety

Existing configure/build commands build the new targets too. `TaskCompassPrototype`
and `TaskCompassDbDiagnostic` retain their original behavior. `TaskCompass` requires
an explicitly migrated taskcompass_dev database and taskcompass_app runtime account.
It never creates a schema or changes grants. `TaskCompassMigrate` without arguments
prints the embedded DDL without connecting; `--verify` is read-only. **Do not use
--apply or enable live integration tests until the milestone SQL/procedures are
approved.** Integration tests only accept taskcompass_integration/taskcompass_test.

The integration database must start completely empty, even of recognized tables
from an earlier failed run. Tests never clean up pre-existing objects at startup.
Only known InnoDB tables created after the current process's fresh-schema check
may be reset, with fully qualified integration-only DROP statements. Unexpected
objects/types/engines or stored code stop the run. Preserve failure evidence and
request reviewed recovery; do not rerun expecting automatic cleanup. An advisory
migration lock excludes other cooperating test/migration runs. Initial stored-object
and effective-grant inspection by the authorized operator is still required because
restricted metadata visibility and noncooperating writers cannot be ruled out by
client checks alone. See the milestone's latest pre-approval safety review.

```bash
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
./build/TaskCompassMigrate
```

Ordinary CTest covers prototype, core, desktop, configuration and SQL-resource
checks; MariaDbIntegrationTests is reported skipped by default (no networking).
Core tests use an in-memory repository and do not prove MariaDB SQL compatibility.
The old dev-database.sh test intentionally still requires an empty SELECT-only
validation schema: after an approved migration it will reject taskcompass_dev as
nonempty. Do not weaken that safety check; use the new schema verifier and separate
integration tests for Phase 1.1. dev-environment.sh still selects the diagnostic
account; override USER explicitly for the runtime/migrator after approval.

After runtime provisioning/migration approval and execution, Linux launch is:

```bash
source scripts/dev-environment.sh --password
export TASKCOMPASS_DB_USER=taskcompass_app
./build/TaskCompass
clearTaskCompassDatabasePassword
```

Enter the runtime account's password, not the diagnostic password. Only this shell
and child processes receive it. Never use tracing or literal passwords in commands.
Windows/UCRT64 uses the same commands with build-ucrt64 and `.exe`. Migration and
test account commands, grants and reset scope are documented in the milestone.
A stopped server is not a password failure: check `systemctl status mariadb` and
TCP 3306 before repeating password entry. The application reports connection and
schema failures and provides View → Reload; it does not start services or repair
permissions. Runtime errors omit connector text that might disclose secrets.

The persistent window supports independent task capture/edit, lifecycle checkboxes,
explicit reopen, Show Completed and session Undo/Redo. Commits run on a worker;
closing waits until a mutation completes. Session history clears on restart;
audit/task records persist. No organization/date/priority/context editors are
implemented. New platform/live results must be recorded in the milestone before
claiming Phase 1.1 completion.

## Historical Phase 0.1 guide and results

Start with [Installation.md](Installation.md) for the complete Windows/UCRT64 and
CentOS Stream 9 prerequisite checklist, MariaDB Server installation/service setup,
and the install → build → dedicated database → validation sequence. This guide
covers the existing project's commands, script behavior and observed results.

This is a **desktop technology prototype**, not the task manager. It uses C++20,
Qt 6 Widgets, Qt SQL and CMake. Tasks, statuses, priorities and navigation links are
disposable presentation fixtures. Only window geometry, splitter position and
navigation visibility persist through QSettings. No TaskCompass tables, migrations,
application records, shared domain implementation or synchronization exist.

Phase 0.2 added documentation and GPL-3.0-or-later licensing only; the following
connectivity-validation follow-up permits an isolated empty development database. The prototype
still has sample text priorities, a sample status editor and fixture filter tags;
it has no production Worked Today/Done for Today/Completed controls, contexts,
undo/redo, ordering persistence, date-filter engine or custom fields. Do not use its
sample behavior as the production contract. See [Interactions.md](Interactions.md)
and [Licensing.md](Licensing.md) for the designs and redistribution review. Build
and test commands below are unchanged; outstanding 0.1 checks remain pending.

## CentOS Stream 9 prerequisites and observed environment

Inspection/validation: 2026-11-10.

| Component | Initially found | Validated after user-installed prerequisites |
| --- | --- | --- |
| Compiler | GCC/G++ 11.5.0 | C++20 Debug build passes |
| CMake | 3.31.8 | Configure/generate passes |
| Ninja | 1.10.2 | Build passes |
| Qt 6 Core/Widgets/SQL/Test and development tools | Missing | Qt 6.10.3 from qt6-qtbase-devel and dependencies |
| Qt 6 MariaDB driver | Missing; Qt 5 mysql plugin was installed | qt6-qtbase-mysql 6.10.3; QMYSQL available and loadable |
| MariaDB Connector/C | Runtime 3.2.6, development headers missing | mariadb-connector-c-devel 3.2.6; QMYSQL resolves libmariadb.so.3 |
| MariaDB client/server packages | 10.5.29 installed | No server connection attempted; no isolated database configuration supplied |
| Display | DISPLAY=:1, X11 socket present | Actual-display startup/automatic close passed; interactive usability review pending |
| Windows toolchain | Unavailable in this environment | Build and runtime validation pending |

The initial CMake failure was missing `Qt6Config.cmake`, not a C++ compilation
failure. The attempted sudo install could not authenticate; the user subsequently
confirmed installation. No application code invokes a package manager.

For a machine missing prerequisites, review and run these commands yourself or
approve installation first:

```bash
sudo dnf install gcc-c++ cmake ninja-build qt6-qtbase-devel qt6-qtbase-mysql mariadb-connector-c-devel
```

Package availability depends on enabled distribution repositories; Qt 6 packages
may require EPEL. Do not enable a new repository automatically. This project does
not require a server installation to build or run the GUI. A server is needed only
for an explicitly requested connectivity test. The project declares CMake 3.21+
and Qt 6.2+; only the exact versions above have been tested. Current filtering APIs
are used on Qt 6.10+, with an older-Qt fallback. GCC 11's supported C++20 subset is
sufficient for this prototype; no claim about every C++20 library feature is made.

## Configure, build, run, test, clean

From the repository root, using any terminal and VIM:

```bash
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug
cmake --build build --parallel 2
./build/TaskCompassPrototype
ctest --test-dir build --output-on-failure
cmake --build build --target clean
cmake --build build --parallel 2
```

For an alternate Qt installation add `-DCMAKE_PREFIX_PATH=/path/to/Qt/6.x/gcc_64`
to configure. For a build without automated tests, use `-DBUILD_TESTING=OFF`;
Qt Test is then unnecessary. No IDE, QML runtime, ORM or third-party testing library
is required. CMake builds three executables when tests are enabled:
`TaskCompassPrototype`, `TaskCompassDbDiagnostic`, and `PrototypeTests`.

Normal GUI execution needs an accessible desktop display. A short startup check:

```bash
./build/TaskCompassPrototype --smoke-test
QT_QPA_PLATFORM=offscreen ./build/TaskCompassPrototype --smoke-test
```

Smoke mode closes after 500 ms and uses temporary QSettings, leaving normal layout
preferences untouched. CTest uses the offscreen plugin and temporary test settings,
so it can run without a display and does not change your layout. Offscreen
`propagateSizeHints` warnings are platform-plugin limitations, not test failures.
A missing offscreen platform plugin is a runtime dependency failure, distinct from
compilation failure. Offscreen testing does not establish visual usability.

The main window uses QMainWindow, QSplitter, QTreeView and QTableView. Header clicks
sort a proxy; source insertion order remains unchanged. Drag header boundaries to
resize columns; use arrow keys to select rows. Double-click a row or use Ctrl+E to
edit. Ctrl+N adds a sample task, Ctrl+F focuses filtering, Ctrl+Shift+N toggles the
navigation panel, Ctrl+Q exits, and F1 opens About. Filtering is a case-insensitive
literal substring across all displayed columns, intersected with navigation tags.

The pillar tree demonstrates Family → Household project → Family outing objective;
Council → Service focus objective directly under the pillar; and Learning → Study
subpillar → TaskCompass project → Desktop notes subproject / Complete desktop
prototype objective. Household and Desktop notes expose direct project tasks;
objectives expose their tasks; Inbox exposes an independent capture.

The alternate Objectives and Sprints branches reuse the same fixture keys and task
rows. Complete desktop prototype appears in November and December 2026 selections
without changing its TaskCompass ownership context. These are static presentation
fixtures, not planning-period records, task scheduling or production ownership
logic. The Organization context column and ancestor tags are hand-authored display
values; the future domain will derive those paths from the documented parents.
New samples are always independent inbox captures, regardless of the selected view;
the UI returns to All sample tasks to show the new row. The dialog does not edit
ownership, priorities or context labels. There is no manual drag ordering, Done for
Today operation, recurrence, planning or lifecycle enforcement yet.

Normal layout settings are stored in `TaskCompass/DesktopPrototype.ini` under Qt's
platform user configuration directory (typically `~/.config` on Linux and the
user's application configuration directory on Windows). No task data or credentials
are stored there. A settings write failure does not prevent closing the prototype.

## Scripted development environment and database validation

The repository now includes Bash helpers for **Linux and MSYS2 UCRT64 on Windows**.
They require Bash and a MariaDB command-line client; no Python, new libraries,
package installation or IDE is required. Run from the repository root. Keep shell
scripts with LF line endings; `.gitattributes` enforces this for Git checkouts.
These scripts are development diagnostics/provisioning, not application persistence
or migrations. They never install packages, start services or create application
tables. A running local MariaDB service on port 3306 remains a prerequisite.

### Windows/UCRT64 quick start

After installing the prerequisites/server from Installation.md, open the
**UCRT64 terminal** in the repository. Source the environment and build first;
setup runs the compiled diagnostic automatically.

```bash
source scripts/dev-environment.sh
```

The environment helper sets the existing TASKCOMPASS_DB_* non-secret settings,
puts UCRT64 tools first in PATH and sets CMAKE_PREFIX_PATH for the UCRT64 kit. It
changes only this shell, not Windows settings or startup files. Use a fresh
`build-ucrt64` directory for this kit. Build before setup's automatic Qt check:

```bash
cmake -S . -B build-ucrt64 -G Ninja -DCMAKE_BUILD_TYPE=Debug
cmake --build build-ucrt64 --parallel 2
ctest --test-dir build-ucrt64 --output-on-failure
bash scripts/dev-database.sh setup
```

If the client is not on PATH, setup searches standard `C:/Program Files/MariaDB*/bin`
installations. With multiple installations, specify which executable to use. For
example, adjusting the version/path to your actual installation:

```bash
bash scripts/dev-database.sh setup \
   --client '/c/Program Files/MariaDB 11.4/bin/mariadb.exe' \
   --build-dir build-ucrt64
```

Setup prompts for the **MariaDB administrator password** and then asks once for
a development password of your choice. Credentials stay in memory during setup. Setup inspects database names, target defaults, account
hosts, grants and roles first; it **stops without changing anything if either the
database or any same-name account exists**. A stopped setup is not a password reset.
For a newly created account, it immediately runs CLI and Qt validation with the
password still in memory. If that later check fails, inspect the partial result;
do not expect a repeat setup to overwrite the created account.

For an existing development database, use **test**, not setup:

```bash
bash scripts/dev-database.sh test --build-dir build-ucrt64
```

It prompts for the development password, checks TCP authentication, selected schema,
CURRENT_USER host matching, empty tables, privilege metadata and direct grants,
runs the existing Qt diagnostic with --connect, and checks that tables remain empty.
Use the same --client option if client discovery needs help. For a multi-config
build, pass the directory actually containing the executable, e.g. build/Debug.

### Linux quick start

```bash
source scripts/dev-environment.sh
# Only when the service needs to be started, by an authorized local operator:
sudo systemctl start mariadb
# Fresh database/account only; local root socket authentication:
sudo bash scripts/dev-database.sh setup --admin-socket --client /usr/bin/mariadb
# Existing database; restricted account, no sudo required:
bash scripts/dev-database.sh test --build-dir build
```

If socket administration needs review before creation:

```bash
sudo bash scripts/dev-database.sh inspect --admin-socket --client /usr/bin/mariadb
```

On Windows use `inspect` without --admin-socket; it prompts for the database admin
password and uses TCP. --admin-user selects a different authorized administrator.
No administrator password is requested during `test`. The GUI prototype never
uses administrator credentials or connects automatically.

### Optional diagnostic environment

The test action supplies variables only to its child diagnostic. If you want to
run the diagnostic manually or keep settings in your current shell:

```bash
source scripts/dev-environment.sh --password
./build-ucrt64/TaskCompassDbDiagnostic.exe --connect
clearTaskCompassDatabasePassword
```

Use `./build/TaskCompassDbDiagnostic --connect` on Linux. The hidden prompt loads
TASKCOMPASS_DB_PASSWORD without putting its value in shell history. The helper
sets TASKCOMPASS_DB_HOST=127.0.0.1, PORT=3306, NAME=taskcompass_dev,
USER=taskcompass_dev and ISOLATED=1 under their established full variable names.
Source with --no-password for noninteractive environment setup. Without --connect,
the diagnostic still lists drivers and skips networking. Never use shell tracing
with real secrets; the source helper refuses it. Clear the password when finished.

### Scope, privileges and credential handling

The permanent project policy in [AGENTS.md](../AGENTS.md) applies to every
database account: owners choose passwords; scripts never generate or
automatically reset them; authorized credentials are reused when appropriate;
and secure local hidden prompts are the fallback when protected storage is not
available. Never send a database password through Codex conversation. Windows
Phase 1.4 validation uses the user-bound DPAPI vault. Linux Phase 1.4 currently
uses a hidden prompt and invocation-memory credentials; protected cross-session
Linux credential storage is planned before Stage E native validation. Failed
authentication stops with the account and fixture named and no password change.

The target is fixed to **taskcompass_dev@127.0.0.1:3306**, with
**utf8mb4 / utf8mb4_unicode_ci**. These scripts do not repurpose existing application
configuration or credentials. No password appears in process arguments or logs;
passwords are held in shell memory and short-lived child environments (MYSQL_PWD
for the CLI, existing TASKCOMPASS_DB_PASSWORD for Qt). Administrators/processes with
sufficient access may inspect environments; this is not encrypted credential
storage. Nothing is persisted by the helpers. They neither read nor delete the old
private `/tmp/taskcompass-dev-*/client.cnf` from earlier manual provisioning; manage
that file separately and retain its password privately if still needed.

Fresh setup executes only database/account/grant statements, with password SQL
supplied on stdin, escaped for a session-only NO_BACKSLASH_ESCAPES SQL mode:

```sql
CREATE DATABASE taskcompass_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'taskcompass_dev'@'127.0.0.1' IDENTIFIED BY '<private-password>';
GRANT SELECT ON `taskcompass\_dev`.* TO 'taskcompass_dev'@'127.0.0.1';
```

CREATE deliberately fails on a concurrent create instead of granting to an unknown
account. The escaped underscore makes the grant exact rather than a database-name
pattern ([MariaDB GRANT](https://mariadb.com/docs/server/reference/sql-statements/account-management-sql-statements/grant)).
There is no GRANT OPTION, table creation or automatic privilege repair. Validation
inspects grants without displaying authentication hashes and makes no destructive
CREATE/DROP permission test.

Validation distinguishes these grant sources before running Qt:

- Direct-account metadata must retain the exact SELECT-only development-schema
  grant, without global, table, column or grant privileges.
- Account `SHOW GRANTS` includes inherited PUBLIC grants on MariaDB 10.11+.
  Unrelated schema grants, including PUBLIC rights on `test` and `test\_%`, are
  accepted because their scopes do not match taskcompass_dev. PUBLIC is not ignored:
  global, exact-schema and wildcard scopes covering TaskCompass are checked.
- Applicable and enabled roles are enumerated and their grants inspected recursively,
  including nested and currently inactive but activatable roles. Safe read roles are
  accepted; write/schema-change privileges covering TaskCompass and grant/admin
  authority are rejected. This is deliberately stricter than testing only the
  currently enabled role.

Matching scopes permit only SELECT/USAGE. Database-scope matching respects `%`, `_`
and backslash escapes, with conservative case-insensitive comparison for Windows.
Unreadable role grants, unknown privilege syntax and unsupported routine/proxy/column
grant forms stop validation for administrator review. No automatic privilege repair
or blanket acceptance of PUBLIC grants occurs. The Qt diagnostic runs only after
identity, database emptiness, direct metadata and all grant-source checks succeed.
These are a scoped snapshot of declared grants, not a server-wide security audit or
a guarantee against concurrent administrator changes.

See MariaDB's [PUBLIC grant behavior](https://mariadb.org/grant-to-public-in-mariadb/),
[SHOW GRANTS](https://mariadb.com/docs/server/reference/sql-statements/administrative-sql-statements/show/show-grants)
and [applicable-role metadata](https://mariadb.com/docs/server/reference/system-tables/information-schema/information-schema-tables/information-schema-applicable_roles-table).
 For preexisting accounts, administrator `inspect` also
checks same-name host accounts and roles; do not infer complete server-wide security
policy from restricted-user metadata alone.

| Purpose | Account policy |
| --- | --- |
| Current validation | Empty taskcompass_dev, SELECT only; no application schema or migrations. |
| Future development persistence | Add only explicitly authorized privileges for the milestone; scripts do not upgrade existing users. |
| Future production runtime | Separate database/credentials, least-privilege DML; not this development account or root. |
| Future migrations | Separate operator/migration credentials with scoped DDL; none created here. |

### Troubleshooting and manual fallback

Service/listener problems: inspect Windows Services or use `systemctl is-active
mariadb` / `ss -ltn 'sport = :3306'` on Linux. Scripts report the failure and do not
start/reconfigure a server or open a firewall. Install MariaDB Server separately if
only client libraries are present. For access denied, check password and the exact
127.0.0.1 account; unknown database means provisioning/name needs review. Use
`bash scripts/dev-database.sh inspect ...` with authorized admin access before
changing anything. An existing unescaped wildcard grant is rejected for review,
not automatically revoked/replaced. Partially completed setup requires inspection.

For direct client testing (use the full executable path on Windows if needed):

```bash
mariadb --no-defaults --protocol=TCP --host=127.0.0.1 --port=3306 \
   --user=taskcompass_dev --password taskcompass_dev
```

Run `SELECT VERSION(); SELECT DATABASE(); SELECT CURRENT_USER(); SHOW TABLES;`.
No tables are expected. `mysql` is an equivalent client command when available.

QMYSQL issues are separate from database credentials. CentOS needs qt6-qtbase-mysql,
not a Qt 5 plugin. Inspect `ldd /usr/lib64/qt6/plugins/sqldrivers/libqsqlmysql.so` or
use QT_DEBUG_PLUGINS=1 for plugin/library errors, without sharing secrets in logs.
Windows Qt, connector, compiler and architecture must match; keep the UCRT64 kit
consistent. See [Qt SQL drivers](https://doc.qt.io/qt-6/sql-driver.html). A working CLI
with failed Qt open calls for plugin/configuration investigation, not architecture
changes or global grants. The diagnostic's existing exit codes remain documented
in its source: 0 skipped/success, 2 missing plugin, 3 bad configuration, 4 connection
failure, 5 query failure. Read the text to distinguish skipped from connected.

### Phase 1.2 read-only constraint verification

On the observed Linux MariaDB 10.5.29 installation, SELECT-only taskcompass_migrate
could read SHOW CREATE TABLE, FK columns and indexes, but TABLE_CONSTRAINTS exposed
no CHECK rows. The Phase 1.2 verifier now reads named constraints from SHOW CREATE
and retains registered-shape/FK checks and the full unchanged DDL fingerprint.
Do not grant write privileges or edit migration metadata to fix catalog visibility.
Rebuild before repeating the explicit `--verify --to-version 1` preflight; any
remaining mismatch stops the upgrade for review. See the dated evidence and
pending live/platform checks in [Phase1.2.md](milestones/Phase1.2.md).

### MariaDB client warnings are diagnostics, not query rows

The helper keeps SQL results on stdout and forwards sanitized client stderr
separately, including warnings from otherwise successful commands. A prior version
merged both streams and could mistake a warning on an empty query for an existing
database/account. The resulting “Database/account already exists” message was false
in that case; that run stopped before creation. Use the corrected script and retry
setup, without dropping/resetting accounts or changing server configuration.

Some MariaDB clients can issue the “insecure passwordless login” TLS warning when
a password is supplied through MYSQL_PWD; the TLS option check examines the client's
explicit opt_password setting. The warning alone does not establish that the server
account has an empty password. See the [MariaDB TLS-option check](https://github.com/MariaDB/server/blob/11.8/include/sslopt-vars.h).
The exact repeated warning is displayed once per helper invocation, followed by an
explanation; identical repeats are omitted. Other diagnostics remain visible and
password-redacted. Only empty temporary directories track warning state and are
removed on exit; they contain no credentials. The helper does not disable TLS or
certificate verification, change passwords, or add insecure connection flags to
silence the warning. This handling addresses the reported MariaDB 13.0 client
message without asserting that Windows live validation has passed. A genuinely
passwordless account or TLS configuration still requires administrator inspection.

### Helper validation status

Shell syntax and the mock-client regression suite pass on Linux, including paths with
spaces, native-client CRLF output, exact grant SQL, quoting a password containing
quote/backslash, rejection of existing resources/nonempty schemas/unsafe grants,
redaction, successful-query stderr warnings and environment cleanup. Grant cases
cover unrelated PUBLIC test scopes, safe/multiple roles, nested and inactive write
roles, unreadable role audits, global/schema/wildcard PUBLIC writes and DDL, and
direct-account excess privileges. Rejection cases assert that Qt never runs. Exact
TLS warnings appear once with an explanation; verification settings are unchanged. CTest now includes DevDatabaseScripts when Bash
is available; these tests create no real databases. No extra test library is used.
The normal C++ build and all three CTest targets passed. A live Linux helper run
failed before authentication with ERROR 2002 (HY000), unable to reach
127.0.0.1:3306; it made no database changes. Windows script execution and successful
live connectivity remain pending. No server/account was provisioned by this script
implementation task, and Phase 1.1 has not started.

## Historical prototype tests and results

`ctest --test-dir build --output-on-failure` runs:

- `PrototypeTests`: eight behavior cases covering model structure/notifications,
  insert/update validation, proxy sorting without changing source order, combined
  navigation/text filtering, consistent project/objective/sprint views of the same
  fixture rows, independent capture, accepted/cancelled dialog edits, action-driven editing
  of a sorted row and creation, QSettings layout restoration/navigation visibility,
  and diagnostics with no connection or incomplete configuration. Qt's model tester
  checks source/proxy model contracts. Diagnostic subprocess tests strip all
  TASKCOMPASS_DB variables and never contact a server.
- `DevDatabaseScripts` (when Bash is available): isolated fake-client tests of the
  database/environment helpers; no server, database or real credentials needed.
- `GuiStartup`: starts the actual application offscreen and closes it cleanly with
  temporary settings.

Actual commands/results and pending acceptance checks are recorded in
[Roadmap.md](Roadmap.md). No successful live helper connection result or Windows build is available
from this helper follow-up; provisioning/availability must be reviewed separately. These checks remain pending;
Phase 0.1 must not be called complete yet.

## Windows (pending validation)

MSYS2 UCRT64 is a supported development choice for this prototype design. Use its
Qt/compiler/CMake/Ninja kit consistently, source scripts/dev-environment.sh and use
`build-ucrt64` as above. The Bash database scripts run in that terminal and can call
the separately installed native Windows MariaDB client by full path. MSVC below is
an alternative, not a requirement. Neither kit has been compiled by this Linux
agent; reported Windows QMYSQL loading is user evidence, not a server connection.

Use a Windows machine/VM with CMake 3.21+, Ninja, a C++20 compiler (for example
Visual Studio 2022 **Build Tools**, no editor required), and a matching Qt 6 desktop
kit with Core, Gui, Widgets, SQL and Test. The Qt kit, compiler and MariaDB
Connector/C must agree on architecture and ABI; the commands below assume MSVC
x64, not a MinGW kit. QMYSQL is not necessarily included in a Qt SDK: obtain/build
the matching plugin and distribute its MariaDB Connector/C runtime dependencies.
See the [Qt SQL driver instructions](https://doc.qt.io/qt-6/sql-driver.html).

Run from an x64 compiler developer terminal (PowerShell example; adjust Qt version):

```powershell
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug -DCMAKE_PREFIX_PATH=C:/Qt/6.x/msvc2022_64
cmake --build build --parallel 2
.\build\TaskCompassPrototype.exe
ctest --test-dir build --output-on-failure
.\build\TaskCompassDbDiagnostic.exe
cmake --build build --target clean
cmake --build build --parallel 2
```

If using the Visual Studio multi-configuration CMake generator, omit
`CMAKE_BUILD_TYPE` and use `cmake --build build --config Debug`,
`ctest --test-dir build -C Debug --output-on-failure`, and executables under
`build/Debug/`. Use a fresh build directory when changing generator or Qt kit.
This prototype uses a console-subsystem GUI executable, so diagnostics remain
visible during evaluation. MSVC compilation is configured for UTF-8 source text.

For a deployed smoke check, build Release, run the matching Qt kit's
`windeployqt` on the GUI executable, then verify the Qt SQL diagnostic separately
with its `sqldrivers/qsqlmysql.dll` and MariaDB runtime on the DLL search path.
Match debug/release DLL variants; do not copy Linux plugins to Windows. The GUI
has no SQL dependency and needs no MariaDB installation; a Windows-hosted database
requires a separately configured MariaDB service. No installer is supplied yet.

Use PowerShell `$env:TASKCOMPASS_DB_HOST`, `$env:TASKCOMPASS_DB_NAME`,
`$env:TASKCOMPASS_DB_USER`, `$env:TASKCOMPASS_DB_PORT` and
`$env:TASKCOMPASS_DB_ISOLATED='1'` for an existing isolated database. Set its password
through an appropriate secure local process and remove the environment value
after running `.\build\TaskCompassDbDiagnostic.exe --connect`.

Windows compilation, plugin deployment, layout/shortcuts and connectivity must be
verified on Windows before marking the platform criterion complete. Linux success
is not evidence of a verified Windows build.

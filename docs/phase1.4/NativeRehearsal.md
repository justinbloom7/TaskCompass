<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Stage C isolated native migration rehearsal

Terminology note: historical narratives in this runbook may describe numbered
operations as “Stage 01–08”; those labels mean Steps 1–8 within Stage C.
Evidence paths, script names and saved checkpoint identifiers keep their
historical forms.

**Protected. See current authorization and stop conditions in the [milestone](../milestones/Phase1.4.md).** The procedure
uses fresh disposable server data directories and a synthetic dataset per
platform. Keep every database, dump, diagnostic, failed attempt and checksum.
Never substitute a development server, a preserved Phase 1.3 fixture or a
different schema. Native acceptance requires evidence from **both** CentOS
Stream 9 MariaDB 10.5.29 and Windows MariaDB 13.0.2 using native UCRT64 Qt/QMYSQL.
Record the actual version and stop on a mismatch. Use the committed review pin
and CMake build for that pin after the owner publishes it.

Linux passed the focused padding-mode verification and Steps 5–8 after
retaining the successful 01–04 evidence. The numbered procedure below is
the fresh-platform rehearsal. Windows is authorized and has not run. The
[Linux completion record](../milestones/Phase1.4.md#2026-12-04--consolidated-native-linux-resume-complete)
identifies the tested pin, checksums and limitations.

## Database credentials

Follow the permanent credential policy in [AGENTS.md](../../AGENTS.md): every
password is chosen by the owner; never generate one automatically. Reuse an
authorized existing account/credential when it meets the fixture's reviewed
least-privilege contract. Otherwise, account creation and grants require the
milestone's separate approval. Obtain passwords only through hidden local
prompts and never put them in Codex chat, command arguments, logs or evidence.
Windows Stage C stores owner-entered values in the user-bound DPAPI vault. The
Linux Stage C path prompts locally and keeps values in invocation memory; it
does not yet provide cross-session protected storage. Stage E planning includes
Linux OS credential-store support. Do not reset a password automatically. An
authentication failure identifies the exact account and fixture, preserves
evidence and stops without attempting a reset. Password changes require
separate explicit owner authorization.

Stage E now provides the shared `CredentialStore.py` helper: Linux can reuse an
owner-approved Secret Service entry or prompt locally, and Windows can use a
user-bound DPAPI entry. Linux Stage E offers an explicit
`--remember-credentials` option; without it, newly entered credentials remain in
memory for that invocation. Stage E does not require a nonempty or minimum
length password; authentication determines whether the owner-chosen value is
usable. The older Stage C statement above describes its historical storage
behavior and remains accurate for those completed runs.

## Restart-safe fixture readiness

Each validation invocation treats server lifetime as independent from script
lifetime. The Phase 1.3 native adapters use the shared
`scripts/phase13/DatabaseReadiness.py` state machine. Before a database client is
started, the platform adapter checks the existing fixture root/data permissions,
exact config, installed executable and process/listener ownership. A proven live
fixture is revalidated and reused. If no process or listener exists, a stale PID
marker is archived under a unique `.stale-<UTC>-<pid>` filename; Linux also
archives a stale socket marker. Neither is deleted. A PID reused by another
process, a process referencing the fixture without its expected listener, or an
unexpected port listener blocks startup. The adapter starts the same server
against the same data directory/configuration and applies a bounded 30-second
readiness wait. It records the startup command and retains MariaDB output in the
fixture launcher log; Linux also appends readiness events and launch status to
`readiness.log`. Stage C Windows records startup commands in its redacted command
ledger/progress output and retains MariaDB output in `launcher.log`. It verifies
version/datadir/account/schema identity and exact scoped grants on every fixture access; each stage's
existing checkpoint gates remain authoritative for writes.

The owner has authorized routine startup/restart of previously provisioned,
verified isolated Phase 1.4 fixtures across host shutdown/reboot/hibernation.
MariaDB's normal built-in crash recovery is included. This standing authorization
does not cover development/user databases, unrelated services, fixture
replacement, reseeding, backup restoration, destructive recovery, or replay of
an uncertain operation. A stopped service is not evidence that a prior write
did not commit. Before continuing a stage, validate its migration journal,
source/restore contents, sealed evidence and expected stage checkpoint. Do not
repeat a write after interruption until its committed state is established.
Startup, identity, grant, or checkpoint mismatch stops the stage and preserves
all data and diagnostics. These rules apply to every future TaskCompass
database-dependent validation stage; see [AGENTS.md](../../AGENTS.md).

## Targets and requested permissions

The same loopback addresses are independently reserved on each native host.
Any of these ports or directories already in use blocks operation. The schema
is `taskcompass_phase14_test` on every port except 34153. Each server has a
separate private datadir under a fresh, platform-specific fixture root.

| TCP port | Role | Starting content |
| --- | --- | --- |
| 34140, 34141 | Empty migration and independent restore | 001–003 native empty workspace on 34140; exact schema 3 dump restored to 34141 |
| 34142, 34143 | Populated migration and independent restore | 001–003 plus reviewed synthetic seed on 34142; exact schema 3 dump restored to 34143 |
| 34144 | Independent schema 4 restore | Populated 004 backup from 34142 |
| 34145 | Structural DDL happened before journal acknowledgement | Independent copy of reviewed populated schema 3 dump |
| 34146 | Transformation writes before transaction commit | Same |
| 34147 | Transformation committed | Same |
| 34148 | Preservation validation checkpoint | Same |
| 34149 | Finalization DDL before journal acknowledgement | Same |
| 34150 | Version publication before COMMIT | Same |
| 34151 | Version publication committed before process acknowledgement | Same |
| 34152 | Constraint probes | Verified schema 4 copy from 34142 |
| 34153 | Old binary compatibility control | Separate schema `taskcompass_phase13_test`; restored schema 4 dump only |
| 34154 | Invalid source control | Clone of populated schema 3 dump with separately authorized synthetic corruption |

Use the installed server with an explicit private `--defaults-file`, loopback
binding, `skip-name-resolve`, `local-infile=0` and
`STRICT_ALL_TABLES,NO_ZERO_DATE,NO_ZERO_IN_DATE,NO_ENGINE_SUBSTITUTION`.
The provisioning helper borrows the accepted Phase 1.3 native process and
private-directory guards. On Windows the accepted bootstrap adjusts only
the fresh fixture's internal administrator/anonymous accounts while the
server is offline. Review this protected initialization as part of provisioning.
Production, system-wide service and previous data directories are out of scope.

For each Phase 1.4 fixture, the dedicated administrator creates only the following
schema/accounts. Secrets in this illustration are placeholders. The helper
prompts securely and passes secret-bearing SQL through stdin with raw driver
errors suppressed. Separate from these accounts, preserve all existing roles.

```sql
CREATE DATABASE taskcompass_phase14_test CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
CREATE USER 'taskcompass_phase14_migrate'@'127.0.0.1' IDENTIFIED BY '<fixture password>';
CREATE USER 'taskcompass_phase14_read'@'127.0.0.1' IDENTIFIED BY '<fixture password>';
GRANT SELECT, CREATE, ALTER, INDEX, DROP, INSERT, UPDATE ON taskcompass_phase14_test.*
   TO 'taskcompass_phase14_migrate'@'127.0.0.1';
GRANT SELECT ON taskcompass_phase14_test.* TO 'taskcompass_phase14_read'@'127.0.0.1';
```

`RENAME TABLE TaskContext TO LegacyTaskContext` needs DROP on the old name and
CREATE/INSERT on the new name. DROP privilege is restricted to the specifically
approved disposable schema. The source contains no DROP TABLE, DELETE, privilege
changes or reset/retry path for 004. Use a read-only operator for planning,
backup capture and ordinary verification. Port 34153 uses the old fixture
schema/name pair `taskcompass_phase13_test`, with only SELECT, CREATE and INSERT
to restore and verify the compatibility clone. There is no schema 4 runtime
write role in Stage C; D/E/F will review table-level privileges and keep
LegacyTaskContext and audit data outside ordinary mutable fields.

## Protected step 1 — Fresh fixture and pinned tools

Use a fresh private directory. On Linux use `mkdir -m 700 "$fixtureRoot"`.
On Windows create the directory and use the existing native ACL helper
`scripts/phase13/windows-db-guard.ps1 -Action protect -Path <native fixtureRoot>`,
then verify with `-Action acl`. The parent directory and socket path on Linux
must meet the existing Phase 1.3 socket length guard. Preserve the initial
provisioning evidence. Use an operator-selected absolute path in this setup:

```bash
set -euo pipefail
set -o noclobber
# Linux defaults
platform=linux
nativePython=python3
sqlClient=/usr/bin/mariadb
dumpClient=/usr/bin/mariadb-dump
# On native Windows UCRT64 use platform=windows and nativePython=/ucrt64/bin/python.exe.
# Resolve fixtureRoot, reviewRoot and buildDir with cygpath -am before assigning them.
# Use <installed MariaDB 13.0 bin>/mariadb[ -dump].exe for the two client paths.
# Pin the old accepted pre-Stage-C TaskCompassMigrate binary separately.
for key in ${!TASKCOMPASS_@} ${!MYSQL_@} ${!MARIADB_@}; do
   [[ $key == TASKCOMPASS_WINDOWS_MARIADB_BIN ]] || unset "$key"
done
unset MSYS2_ARG_CONV_EXCL MSYS2_ENV_CONV_EXCL
[[ $platform == linux ]] || export MSYS2_ARG_CONV_EXCL='*'
migrate="$buildDir/TaskCompassMigrate"
[[ $platform == linux ]] || migrate="$migrate.exe"
"$nativePython" scripts/phase14/ProvisionFixture.py --platform "$platform" --fixture-root "$fixtureRoot" --port 34140 34141 34142 34143 34144 34145 34146 34147 34148 34149 34150 34151 34152 34153 34154
```

Use a native MSYS2 terminal with native console password input. The helper checks
the expected installed executables, datadir, process ownership, PID and loopback
listener, and stores authenticated account identity, version, mode and grants.
The owner chooses every account password. Reusing one owner-chosen password
across isolated accounts is permitted when the owner prefers it; the helper
never generates a password.
Use only the reviewed files and binaries. A build invocation can use CMake
Debug/Ninja and `--target TaskCompassMigrate TaskCompass QtTimeZoneRulesTests`;
on Windows set `CMAKE_PREFIX_PATH` to the native UCRT64 prefix. Execute native
`QtTimeZoneRulesTests` before 004. Run `scripts/environment-report.sh` with the
build directory and an evidence directory. Feed it a saved `SERVER` line
from a verified fixture, in this order:
`SERVER<TAB>version<TAB>platform<TAB>port<TAB>schema`.
The environment reporter makes no server connection.

## Protected step 2 — Bootstrap, review plan and verify backup restoration

Read each account's password once per operator session (no echo or tracing).
The commands below use shell functions that pass credentials only in each
child process environment. `reviewRoot` is a private existing evidence directory
approved for this run. Redirect outputs to new files using noclobber.
If a command fails, stop and keep the stage log and process evidence.

```bash
read -rs -p 'Isolated migrator password: ' fixtureMigratePassword
printf '\n'
read -rs -p 'Isolated reader password: ' fixtureReadPassword
printf '\n'
reader=taskcompass_phase14_read
writer=taskcompass_phase14_migrate
schema=taskcompass_phase14_test
guard() {
   "$nativePython" scripts/phase14/ProvisionFixture.py --platform "$platform" --fixture-root "$fixtureRoot" --guard --port "$1"
}
tc() {
   local port=$1 account=$2 secret=$3
   shift 3
   guard "$port" || return
   TASKCOMPASS_PHASE14_TEST_DB_ISOLATED=1 TASKCOMPASS_PHASE14_TEST_DB_HOST=127.0.0.1 \
   TASKCOMPASS_PHASE14_TEST_DB_PORT="$port" TASKCOMPASS_PHASE14_TEST_DB_NAME="$schema" \
   TASKCOMPASS_PHASE14_TEST_DB_USER="$account" TASKCOMPASS_PHASE14_TEST_DB_PASSWORD="$secret" \
      "$migrate" --phase14-test "$@"
}
nativeSql() {
   local port=$1 account=$2 secret=$3
   shift 3
   guard "$port" || return
   MYSQL_PWD="$secret" "$sqlClient" --no-defaults --protocol=TCP --host=127.0.0.1 --port="$port" \
      --user="$account" --batch --raw --skip-column-names --binary-mode --default-character-set=utf8mb4 "$@" "$schema"
}
nativeDump() {
   local port=$1
   guard "$port" || return
   MYSQL_PWD="$fixtureReadPassword" "$dumpClient" --no-defaults --protocol=TCP --host=127.0.0.1 --port="$port" \
      --user="$reader" --single-transaction --skip-lock-tables --skip-add-locks --skip-disable-keys \
      --skip-add-drop-table --skip-triggers --order-by-primary --hex-blob --skip-dump-date "$schema"
}
```

For every protected sequence capture identity with
`SELECT DATABASE(),CURRENT_USER(),@@port,@@datadir,VERSION(),@@SESSION.sql_mode,@@foreign_key_checks,@@check_constraint_checks;`.
Compare with each account's provisioned identity JSON. Verify the TCP listener
and exact datadir before any mutation, and close other writers. Preflight a
restore target as empty with `SELECT COUNT(*) FROM information_schema.TABLES
WHERE TABLE_SCHEMA=DATABASE();` and no triggers, routines or events. The
following is the populated sequence (`sourcePort=34142`, `restorePort=34143`).
Use the same sequence at 34140/34141 without seeding. Archive evidence separately
per source port.

```bash
sourcePort=34142
restorePort=34143
runDir="$reviewRoot/$sourcePort"
mkdir "$runDir"
tc "$sourcePort" "$writer" "$fixtureMigratePassword" --apply --to-version 2 > "$runDir/bootstrap-002.log"
tc "$sourcePort" "$reader" "$fixtureReadPassword" --verify --to-version 2 > "$runDir/verified-002.log"
datasetId=$(nativeSql "$sourcePort" "$reader" "$fixtureReadPassword" -e 'SELECT id FROM Dataset;')
baseline=$(nativeSql "$sourcePort" "$reader" "$fixtureReadPassword" -e 'SELECT schemaFingerprint FROM SchemaMigration WHERE version=2;')
tc "$sourcePort" "$writer" "$fixtureMigratePassword" --apply --to-version 3 --expected-dataset "$datasetId" \
   --expected-baseline-fingerprint "$baseline" > "$runDir/bootstrap-003.log"
nativeSql "$sourcePort" "$writer" "$fixtureMigratePassword" < scripts/phase14/SeedSchema3.sql
zone=America/Denver
evaluation=1713736800000
tc "$sourcePort" "$reader" "$fixtureReadPassword" --plan-004 --calendar-zone "$zone" --evaluation-ms "$evaluation" \
   > "$runDir/source-plan.json"
nativeDump "$sourcePort" > "$runDir/schema3.sql"
sha256sum "$runDir/schema3.sql" > "$runDir/schema3.sql.sha256"
# Confirm restore target is empty and has the exact provisioned identity before this step.
sha256sum -c "$runDir/schema3.sql.sha256"
nativeSql "$restorePort" "$writer" "$fixtureMigratePassword" < "$runDir/schema3.sql"
tc "$restorePort" "$reader" "$fixtureReadPassword" --verify --to-version 3 > "$runDir/restore-verified.log"
tc "$restorePort" "$reader" "$fixtureReadPassword" --plan-004 --calendar-zone "$zone" --evaluation-ms "$evaluation" \
   > "$runDir/restored-plan.json"
"$nativePython" scripts/phase14/ReviewBackup.py "$runDir/source-plan.json" "$runDir/restored-plan.json" \
   "$runDir/schema3.sql" "$runDir/restore-seal.json"
```

The evaluation reproduces the fixture's April 21, 2024 dataset day. The
fixture includes a recorded action on April 22 in Kathmandu that occurred
on April 21 in Denver. Plans record the approved zone, evaluation instant,
preflight day, and each task's persisted due date and expected allocation.
Historical capture data stays unchanged in the audit. The persisted due
date alone determines initial active allocation, irrespective of those
capture details. Malformed source or mismatched receipt/change records
still block preflight. Review and seal a fresh format 2 plan; format 1 plans
are superseded. Stage L will approve the authoritative zone and capture
instant for its target. These values are independent of Stage F preference import.

## Protected step 3 — Apply and verify schema 4 on approved isolated targets

Do this only after explicit fixture approval, successful schema 3 restoration
and sealing the format 2 source plan. Keep the restore target
unchanged. Use the authenticated schema/port pair from the plan and compare
all hashes against the seal before executing. The runner repeats the source
projection and plan equality under migration and mutation locks before any
DDL. Use `sha256sum -c` against the saved dump checksum again immediately
before this command. The two hash arguments below are the exact reviewed
`planSha256` and `backupSha256` fields printed by ReviewBackup.py.

```bash
tc "$sourcePort" "$writer" "$fixtureMigratePassword" --apply --to-version 4 \
   --reviewed-plan "$runDir/source-plan.json" --expected-plan-sha256 "$planSha" \
   --reviewed-backup "$runDir/schema3.sql" --expected-backup-sha256 "$backupSha" > "$runDir/004-apply.log"
tc "$sourcePort" "$reader" "$fixtureReadPassword" --verify --to-version 4 > "$runDir/004-verify.log"
```

Expected duplicate invocation refuses because the target no longer has verified
schema 3. Recheck version, catalog and logical data against captured schema 4
exports. Compare task and allocation pairs (including binary rank and context),
all legacy link IDs/tombstones, work and command history and timestamp
projections. Expect the completed representative's actual completion time,
`resolvedDateSource='unknown'`, no scheduled or resolved effective date and no
manufactured work link. Existing tombstoned rows stay tombstoned. All timed
fields and legacy WorkEntry allocation IDs are NULL. Expect Sunday (ISO weekday
7), mask 31, the authoritative zone, a stable default application user and no
initial personal layout values. Dataset and context capacities are NULL.
A published schema must have an unchanged 001–003 journal and a completed
version 4 attempt with last step 14 and the exact embedded 004 checksum.
Restore the 004 dump to 34144, verify schema 4 and compare all ordered rows
including user/planning preferences. Compare dump bytes for repeat captures of
the same artifact and logical exports for independently restored servers.
Never normalize sealed evidence. Run native backup/restore tools from the same
version on each host.

For the compatibility test on port 34153, verify the private old target identity
and empty schema, import the verified populated schema 4 dump with the account
listed above, then point the retained pre-C migrator there via
`TASKCOMPASS_PHASE13_TEST_DB_{HOST,PORT,NAME,USER,PASSWORD,ISOLATED}` and
`--phase13-test --verify`. It must connect and reject the newer history. If
it fails to authenticate, the compatibility result is BLOCKED instead.
The Stage C desktop deliberately refuses schema 4 pending workspace support.
Keep all legacy payloads readable as audit records and exclude schema 3 receipts
from future schema 4 compensation. Stage E defines version 4 receipt semantics.

## Protected step 4 — Constraints and failure/recovery matrix

Clone the verified schema 4 backup into 34152 for raw integrity checks.
Use one native SQL session per case, with `START TRANSACTION`, the proposed
writes and `ROLLBACK`; the client must stop at the first unexpected error.
No changes are committed in this probe. Generate each exact SQL input and
record its expected MariaDB error code (zero means success):

```bash
"$nativePython" scripts/phase14/Schema4ProbePlan.py > "$runDir/constraint-cases.txt"
while IFS= read -r caseName; do
   "$nativePython" scripts/phase14/Schema4ProbePlan.py "$caseName" > "$runDir/probe-$caseName.sql"
   "$nativePython" scripts/phase14/Schema4ProbePlan.py "$caseName" --expected-error > "$runDir/probe-$caseName.expected"
   probeUser=$writer
   probePassword=$fixtureMigratePassword
   if [[ $caseName == reader-cannot-write ]]; then
      probeUser=$reader
      probePassword=$fixtureReadPassword
   fi
   probeExit=0
   nativeSql 34152 "$probeUser" "$probePassword" < "$runDir/probe-$caseName.sql" \
      > "$runDir/probe-$caseName.stdout" 2> "$runDir/probe-$caseName.stderr" || probeExit=$?
   "$nativePython" scripts/phase14/Schema4ProbePlan.py "$caseName" --verify-result "$probeExit" \
      "$runDir/probe-$caseName.stdout" "$runDir/probe-$caseName.stderr"
done < "$runDir/constraint-cases.txt"
unset probePassword
```

Record each actual MariaDB error
number and constraint/index name with credentials omitted. Confirm a successful
statement really wrote the expected row before rollback.

On the populated source fixture verify the archived and tombstone samples.
Capture the following ordered result on both native platforms:

```bash
nativeSql 34142 "$reader" "$fixtureReadPassword" -e "
   SELECT RIGHT(t.id,3),DATE_FORMAT(t.dueDate,'%Y-%m-%d'),a.allocationStatus,a.scheduledDate
   FROM Task t JOIN Allocation a ON a.datasetId=t.datasetId AND a.taskId=t.id
   WHERE RIGHT(t.id,3) IN ('003','004','005','008','017','018','019')
   ORDER BY BINARY t.id;" > "$runDir/persisted-deadline-outcomes.tsv"
```

| Task suffix | Persisted due date | Allocation | scheduledDate |
| --- | --- | --- | --- |
| 003 | 2024-04-26 | Allocated without receipt | NULL |
| 004 | NULL | Unallocated | NULL |
| 005 | 2024-04-22 | Implicit Allocated after recorded advance | NULL |
| 008 | 2024-04-23 | Implicit Allocated across calendar-zone disagreement | NULL |
| 017 | 2024-04-22 | Implicit Allocated with no receipt, matching the legacy no-op state | NULL |
| 018 | NULL | Unallocated after a recorded clear | NULL |
| 019 | NULL | Unallocated repeatable | NULL |

Compare all historic payload bytes with the source projection, including
the Denver and Kathmandu capture fields and existing WorkEntry records.
 The following
control cases are mandatory on both platforms:

| Test | Expected outcome |
| --- | --- |
| Allocation keyed to task 003, NULL context and NULL date twice | Duplicate rejected by allocationContextlessOngoing; no writes committed |
| Same task/date in two distinct contexts | Both accepted |
| Same context/NULL date with a historical or tombstoned old row | New ongoing row accepted |
| Date `1000-01-01` and NULL date in the same context | Both accepted; day zero cannot alias a real supported date |
| Allocation in dataset A referencing task/context in B | Foreign key rejection |
| Allocation replacing a different-task row, or WorkEntry using a different-task allocation | Composite FK rejection |
| Unallocated with scheduled date; resolved state without resolvedAt; zero priority | CHECK rejection |
| Fixed midnight, floating midnight, and date-only | Accepted on separate task rows |
| Negative or 24-hour time, fixed without zone, floating with zone, time without date | CHECK rejection |
| User-wide, dataset and application scopes for one preference key | Distinct overlays accepted |
| Duplicate live preference within one scope, simultaneous dataset/application IDs | Uniqueness or CHECK rejection |
| Reader attempts UPDATE/DDL | Permission rejection, with no effect |

For invalid source 34154, restore schema 3, then execute the specific authorized
synthetic corruption
`UPDATE LocalChange SET immutablePayload='{}' WHERE id='43140000-0000-4000-8000-000000000009';`
with the migration account. The 004 planner must fail on mismatched audit/outbox
before a version 4 attempt. Confirm unmodified source and restore remain intact.

For each interrupted rehearsal restore the sealed schema 3 backup into its
own empty target. Generate a fresh source plan for its port and seal it against
the unchanged independent restore plan; all fields except port must match.
Use the step-3 invocation with an added `--interrupt-004-at <checkpoint>`.
Expect process exit 86 and the chosen checkpoint. Retain separate output paths.

| Port | Checkpoint | Expected evidence |
| --- | ---: | --- |
| 34145 | -3 | Allocation DDL present, journal still shows step 3 |
| 34146 | 17 | Expanded schema; uncommitted transformation rolled back; step 10 |
| 34147 | 11 | Complete transformed rows and journal step 11, no retirement |
| 34148 | 12 | Transformed and validated; superseded structures still present |
| 34149 | -10 | LegacyTaskContext rename persisted; journal still step 12 |
| 34150 | 15 | Final physical shape; metadata transaction rolled back; step 14 with no schema 4 publication |
| 34151 | 16 | Metadata transaction committed; verified schema 4 even though caller did not receive success |

Capture `SELECT * FROM MigrationAttempt ORDER BY version;`,
`SELECT * FROM SchemaMigration ORDER BY version;`, the actual catalog
`SELECT TABLE_NAME,ENGINE FROM information_schema.TABLES WHERE
TABLE_SCHEMA=DATABASE() ORDER BY BINARY TABLE_NAME;`, relevant SHOW CREATE
TABLE outputs and ordered row counts/digests using the reader. Use exact
observed DDL and data fingerprints, never infer state solely from the last
acknowledged step. Except for the verified-committed control, both ordinary
verification and a second apply must fail without further mutation.
For an uncertain publication use read-only verification on a new connection.
If both final journal and version records agree and shape/preservation match,
record committed. If any are absent, inconsistent or ambiguous, quarantine
the fixture. Use a newly authorized, empty replacement instance to restore the
sealed backup, verify schema and ordered data, and rerun after review. MariaDB
DDL is not transactionally reversible. No automatic repair, restart, deletion,
overwrite or replay of a partially executed operation. Preserve the original
failed fixtures and logs. A later protected recovery action requires its own
specific approval.

Stage C exit requires both native reports with PASS or explicit failure
dispositions for all applicable cases; it does not authorize migrating an
actual database. Stage K still carries the outstanding Phase 1.3 recovery
obligations. Stage F supplies preference editing, revisions and authorized
import after schema migration. Stage E must coordinate audit roots/FK insertion
order, freeze historical date/source on resolution and apply whole-state
invariants before transactional write sequencing.

## Native Windows preparation and execution handoff

Windows execution is authorized for the automated package below. The package
uses shared Python verification logic, the existing Phase 1.3 native Windows
process/ACL adapter, and eight numbered MSYS2 Bash entry points. It does not
install packages. No database credentials are written to logs or evidence.
Step 2 asks once for an isolated administrator password and once for the
fixture-account password. It reuses them only among these disposable fixtures
and stores them in a current-user DPAPI-protected file under an ACL-protected
root. Continue all stages as the same Windows user.

The Linux tested pin is
`89f958e31f19472ad9cd37fe5ec89fb4d0a4b178`, and the corrected 004 SHA-256 is
`0dc7a20e581e7cc4109c3562d3b06d9e4ceea60fc2b51dbe4d861bcf749fc5d0`. The
package requires a clean source tree descended from that pin, checks the
committed changes against the reviewed Phase 1.4 set, verifies the embedded
004 bytes, and builds the legacy compatibility desktop from
`228fb37ca2cca22bddaa16610185930e491e7581`. It requires native MSYS2 UCRT64,
native Qt/QMYSQL, and MariaDB 13.0.2. A different source or environment stops
before protected database work.

### Windows operator checklist

1. In native MSYS2 UCRT64 Bash, open the reviewed clean checkout and verify its
   branch and revision. `git status --porcelain --untracked-files=all` must be
   empty. If MariaDB 13.0.2 is installed outside the default
   `%ProgramFiles%/MariaDB 13.0/bin`, set
   `TASKCOMPASS_WINDOWS_MARIADB_BIN` to that native bin path. Do not set
   application database variables. The scripts create a new
   `build-phase14-native-windows` root and refuse to reuse an existing path on
   a new run. Preserve any existing root for review. For a failed Step 1
   caused specifically by missing `installation.json`, the runner permits a
   retry only when its `FAIL` record matches that cause, the Step 1 evidence
   directory is empty, no lock, fixture generation, vault, command log or
   installation stamp exists, and the root contains only the expected state
   and evidence paths. It preserves the earlier failure in `results.json` and
   rechecks the clean reviewed source pin. Do not delete or recreate the root.
   Other `RUNNING`, `FAIL`, or `BLOCKED` stages are not eligible for automatic
   replay.

   ```bash
   cd /c/path/to/TaskCompass
   git status --short --branch
   git rev-parse HEAD
   test -z "$(git status --porcelain --untracked-files=all)"
   [[ $MSYSTEM == UCRT64 && $(uname -s) == *_NT-* && -x /ucrt64/bin/python.exe ]]
   export CMAKE_PREFIX_PATH="$(cygpath -m /ucrt64)"
   # Optional only when MariaDB uses a non-default installation directory:
   # export TASKCOMPASS_WINDOWS_MARIADB_BIN="$(cygpath -am '/c/Program Files/MariaDB 13.0/bin')"
   ```

2. Run the numbered scripts in order. Each script prints its result summary
   and stops on the first unexpected outcome.

   ```bash
   ./scripts/phase14/01-windows-build.sh
   ./scripts/phase14/02-windows-provision.sh
   ./scripts/phase14/03-windows-schema3.sh
   ./scripts/phase14/04-windows-backup-restore.sh
   ./scripts/phase14/05-windows-migrate.sh
   ./scripts/phase14/06-windows-compatibility.sh
   ./scripts/phase14/07-windows-constraints.sh
   ./scripts/phase14/08-windows-recovery.sh
   ```

3. Step 6 is the only planned manual GUI checkpoint. The script prepares the
   schema 4 compatibility fixture, verifies the historical migrator refusal,
   hashes the database rows, and launches the Phase 1.3 desktop using a
   SELECT-only compatibility identity. Observe these three items, close the
   window, then enter `P` or `F` when prompted:

   - The legacy desktop displays a database/validation error for unsupported
     schema history.
   - No task workspace or editable task list opens.
   - After dismissing the error, close the still-running empty window.

   The script then captures the database again and requires identical row
   hashes. This one-character result is the manual observation record; no
   confirmation phrase is required.

4. Step 5 runs the nine tested expansion DDL statements on two independent
   schema 3 clones: normal strict SQL mode on 34144 and strict mode plus
   `PAD_CHAR_TO_FULL_LENGTH` on 34145. It runs all eleven focused generated
   column/uniqueness probes in each mode and verifies rollback. After retaining
   those DDL-only datadirs, Step 6 and Step 8 perform identity-checked
   graceful shutdowns and provision fresh replacements for 34144 and 34145.
   The prior datadirs and logs remain preserved.

5. The scripts use only loopback ports 34140–34154. They capture exact fixture
   process identity, version, datadir, SQL mode, schema, grants, migration
   journal, backup hashes and ordered logical rows. Step 7 directly tests
   reader DDL denial, requires MariaDB error 1142 or 1044, confirms the table
   is absent, and never attempts cleanup if CREATE unexpectedly succeeds.
   Step 8 verifies source-integrity refusal and all seven interruption
   boundaries, including the committed publication case.

   To run only the specifically approved Linux reader DDL denial probe after
   confirming the existing reader password is available, run from the
   repository root:

   ```bash
   python3 scripts/phase14/linux-step7-reader-ddl-probe.py --owner-approved-reader-password-reset
   ```

   The historical probe changes the isolated reader password as part of its
   recovery path, so the explicit flag is required and may be used only after
   separate owner authorization for this account and fixture. It prompts
   securely for the owner-chosen replacement password, then uses shared Linux
   fixture readiness and checks identity, SELECT-only grant, table absence and
   sealed row baseline before the DDL-denial check. It creates a fresh evidence
   directory and preserves stdout/stderr and before/after row dumps. It never
   drops a table. Stop on any precondition mismatch or unexpected result; retain
   its evidence directory for review. Missing/failed authentication never
   triggers an automatic retry or password change.

6. Successful checkpoints are verified and skipped if their numbered script
   is run again. A failed, interrupted, evidence-changed, or identity-mismatched
   checkpoint blocks continuation. Do not delete the active-stage guard, reset
   a fixture, replace a failed datadir, or replay an uncertain operation.
   Preserve the full root and request review for any recovery outside the
   documented successful sequence.

7. The eighth script prints PASS, FAIL, BLOCKED or NOT RUN for all stages and,
   after Step 8, saves `build-phase14-native-windows/evidence/08/summary.json`.
   Preserve and return the complete `build-phase14-native-windows` evidence
   root, including backups, failed fixtures, logs, checksums and the encrypted
   credential vault. All fifteen isolated server instances remain available
   for inspection after normal completion.

### Step 2 grant-verification failure

If Step 2 reports `Unexpected grants` after creating a fixture, do not rerun
Step 2, delete the failed generation, or shut down its servers. Preserve the
root. The runner will block replay. After reviewing and publishing the current
diagnostic helper, run this single read-only command:

```bash
./scripts/phase14/diagnose-windows-grants.sh
```

It is limited to the recorded writer-grant failure on isolated port 34140. It
selects the Phase 1.4 schema explicitly, then checks the saved installation,
DPAPI vault, server process identity and saved
authenticated account identity, then issues only `SHOW GRANTS`. It writes
redacted grant text and a PASS/FAIL result under
`build-phase14-native-windows/evidence/02/grant-diagnostic*/`; authentication
hashes are removed. It does not alter the Step 2 status or database. If the
grant set is actually unexpected, stop with the fixture preserved and request
review before any replacement or recovery operation. A successful read-only
diagnostic alone does not authorize replay or replacement of Step 2.

The owner-reported diagnostic result confirmed two grants to `PUBLIC` on the
default `test` and `test_%` schemas, in addition to the intended account grants.
Those defaults explain the verifier failure; they are effective extra schema
privileges and must not be ignored. MariaDB documents these test-schema grants
as initializer defaults and documents `--skip-test-db` for the Unix helper;
the Windows `mariadb-install-db.exe` option list does not document that switch.
[MariaDB initializer behavior](https://mariadb.com/docs/server/clients-and-utilities/deployment-tools/mariadb-install-db),
[Windows initializer options](https://mariadb.com/docs/server/server-management/install-and-upgrade-mariadb/installing-mariadb/installing-system-tables-mariadb-install-db/mariadb-install-db-exe).
The corrected Windows fixture bootstrap revokes those two exact PUBLIC scopes,
drops the default `test` schema, and verifies both absence before creating
fixture accounts. It does not exempt PUBLIC grants in the strict account
verifier.

After publishing the corrected package to a clean checkout, rerun the
read-only diagnostic once. The corrected diagnostic must record
`CONFIRMED_DEFAULT_PUBLIC_TEST_GRANTS` in a new timestamped evidence directory;
the earlier diagnostic directory remains preserved. After separately
approving the bounded replacement described in the milestone's
**Approval Requested** section, execute:

```bash
./scripts/phase14/recover-windows-stage02.sh
```

This automated recovery revalidates the diagnostic output and identities,
gracefully stops only the verified failed listener on port 34140, preserves its
entire original `f` datadir, and provisions the complete fixture set in a new
`g02` generation. It reuses the encrypted credentials, verifies the default
test schema/PUBLIC grants are absent, records recovery evidence, and then marks
Step 2 PASS. Any mismatch leaves the fixture and lock/evidence in place and
stops; it does not delete or replay the original failed datadir.

The tracked package is `scripts/phase14/01-windows-build.sh` through
`08-windows-recovery.sh`, `windows-execution.sh`, `WindowsExecution.py`,
`WindowsSecretVault.py`, `diagnose-windows-grants.sh` and
`recover-windows-stage02.sh`. Offline Linux package tests do not establish
native Windows compatibility. Keep the Windows run separate from the
successful Linux evidence and stop on version, identity, permission,
data-integrity or recovery deviations.

### Owner-reported interrupted Step 2 shutdown checkpoint

On 2026-12-06, the owner ran the approved recovery. It returned
`Failed fixture shutdown was not confirmed; preserve generation f.` after the
shutdown SQL returned and the script's listener, PID-file and process checks
all reported absence. The then-current code rejected the event because it
required `Shutdown complete` on the final server-log line. It had already
created the active-stage lock and marked Step 2 RUNNING; `g02` provisioning
had not started. The owner summary therefore shows Step 2 BLOCKED. Preserve
the lock, generation `f`, and the full evidence root. Do not run ordinary
recovery again.

The Windows adapter starts `mysqld.exe` with `--console` and redirects its
stdout/stderr to `launcher.log`; MariaDB documents that on Windows `--console`
routes log messages to stdout/stderr and takes precedence over `--log-error`
when both are specified ([MariaDB `--console` option](https://mariadb.com/docs/server/server-management/starting-and-stopping-mariadb/mariadbd-options#console)).
Therefore `launcher.log`, rather than the configured `server.log`, is the
authoritative console log for this fixture. The corrected package records both
logs and requires the normal shutdown marker anywhere in `launcher.log`, not
specifically on its last line. The special
continuation verifies the interrupted lock owner has exited, Step 1 evidence
and binaries remain intact, the old fixture is stopped, all approved ports are
free, the evidence and original source transition match, and only explicitly
reviewed tooling changes occurred after the interrupted revision. It also
rechecks Step 1 hashes and Migration 004 bytes. It does not send another
shutdown. After publishing these updates to a clean checkout, run:

```bash
./scripts/phase14/recover-windows-stage02.sh --resume-after-shutdown
```

If the preserved server log has no normal shutdown marker anywhere, the
continuation saves its evidence and stops before provisioning; request review
of that evidence. Step 2 remains BLOCKED until the continuation completes
and reports PASS.

### Owner-reported g02 bootstrap failure

The owner subsequently resumed the stopped-fixture continuation. It verified
the shutdown evidence and began provisioning `g02`, but MariaDB initialization
then reported `Creation of the database was successful` and the following
offline `mysqld --bootstrap` exited with status 1. The Step 2 summary remains
BLOCKED; Steps 3–8 remain NOT RUN. The previous adapter redirected both
bootstrap stdout and stderr to `DEVNULL`, so the MariaDB diagnostic was lost
and the root cause is unknown. Do not retry or alter `g02/34140`: it may contain
partially initialized system tables, and the remaining `g02` ports may not
have been provisioned. Preserve `f`, `g02`, the active-stage lock, and all
evidence.

The corrected adapter captures bootstrap stdout and stderr in memory, writes
them as private fixture files with the fixture password and derived password
hash redacted, and reports the filenames and exit status without printing the
captured contents. It leaves failed datadirs in place and does not start a
server after bootstrap failure. An exclusive file-create guard prevents
overwriting prior diagnostic evidence. The offline regression injects a
bootstrap failure and verifies redaction, CRLF preservation, fixture retention,
and that the server start is not attempted.

This correction cannot recover output discarded by the earlier execution.
Any next native attempt requires review of the partial `g02` identity and an
explicitly approved recovery target/procedure. No automatic cleanup, reset,
or provisioning into an existing generation is permitted.

### Superseding authorized recovery: generation g03

On 2026-12-06, the owner authorized fresh isolated generation `g03` on loopback
ports 34140–34154, explicitly preserving generations `f` and `g02`. This
supersedes the earlier g02-only recovery command above. Do not run the older
`--resume-after-shutdown` path; its launcher now refuses to continue. Step 2
remains BLOCKED until the new recovery completes on native Windows.

#### MariaDB initialization review

The native Windows utility is `mariadb-install-db.exe` (with
`mysql_install_db.exe` accepted as its older executable name). MariaDB's
Windows documentation lists `--datadir`, `--port`, `--skip-networking`,
`--verbose-bootstrap`, and `--config`; `--config` is a template copied into the
data directory as `my.ini`, with generated settings appended. The script uses
an absolute native Windows `Path` in a subprocess argument list, a private
option-file template, and no shell interpolation. It omits `--service` so it
does not register a service. It omits `--password` because that would put the
root password in a process command line. Instead it updates root authentication
through offline bootstrap SQL sent on stdin. See [MariaDB Windows system-table
installation options](https://mariadb.com/docs/server/server-management/install-and-upgrade-mariadb/installing-mariadb/installing-system-tables-mariadb-install-db/mariadb-install-db-exe).

The option file specifies datadir, PID, log, temporary directory, loopback
bind address, port, name resolution, local-infile, and the strict SQL mode.
Server startup passes `--defaults-file` first and then `--console`; output is
captured in the private `launcher.log`. Bootstrap passes `--defaults-file`
first and `--console`, routing its diagnostics to captured stdout/stderr rather
than the previous `--log-error=NUL` sink. MariaDB documents that Windows
`--console` routes messages to stdout/stderr and takes precedence over
`--log-error` ([server option reference](https://mariadb.com/docs/server/server-management/starting-and-stopping-mariadb/mariadbd-options#console)).

The native binary version must match the sealed Step 1 MariaDB 13.0.2
installation record. After startup, authenticated queries check listener,
port, datadir, current account, schema, version, SQL mode, foreign-key checks,
and CHECK-constraint checks. The fixture then verifies the default `test`
schema and the two PUBLIC test-scope grants previously observed in the owner's
native evidence are absent, creates only the approved schema/accounts, checks
exact grants and account logins, and verifies the schema is empty. The owner-only
ACL is applied before initialization and revalidated across the initialized
data tree, including ownership and reparse-point checks.

The failed `g02/34140` output is irretrievably unavailable, so its cause remains
unknown. The new recovery verifies the old runner exited, source revision,
Step 1 binaries and evidence, MariaDB installation stamp, active lock,
process/port identities, and hashes of preserved `f` and `g02` before creating
anything. It never shuts down or rewrites either preserved generation and
reuses the DPAPI-protected fixture credentials.

#### g03 provisioning and checkpoint behavior

The automated `--g03` operation provisions only port 34140 first. It does not
begin port 34141 until port 34140 has passed initialization, startup,
authenticated identity, SQL mode, privilege, default-schema/PUBLIC-grant,
and empty-schema checks. It then provisions the remaining fourteen ports in
ascending order.

Each instance receives its completion marker only after all checks pass. On
continuation, the runner reauthenticates marked instances, verifies marker
hashes, listener/PID/process identity and exact grants, and skips
reprovisioning them. A stopped or identity-mismatched marked fixture blocks.
An incomplete unmarked g03 instance remains preserved; only that port is
retried in a new unique private subdirectory under `g03/replacements/`, leaving
the partial attempt intact. A live listener or unexpected process for an
unmarked fixture blocks and is never stopped automatically. Per-port
generation mappings identify which attempt is current. Before Step 2 passes,
the runner compares complete `f` and `g02` tree hashes with the pre-recovery
snapshots.

#### Subprocess review and diagnostic behavior

| Operation | Failure evidence and credential handling |
|---|---|
| PowerShell identity, ACL, listener, process, and session guards | Captures exit status/stdout/stderr and writes diagnostics under protected evidence. |
| MariaDB version discovery | Captures both streams and reports exit status/output. |
| Windows initialization utility | Uses `--verbose-bootstrap`, captures both streams, redacts secrets, and stops before later provisioning on failure. |
| Offline bootstrap | Uses `--console`, captures both streams, redacts fixture password and derived hash, preserves partial datadir, and never starts a failed instance. |
| Server startup | Captures console output and reports exit status or timeout with `launcher.log`; the server receives no password. |
| SQL and backup clients | Password stays in `MYSQL_PWD`; errors report status and redacted output. Partial backup output is retained and identified. |
| Migration/test executables and environment reporter | Saves stdout/stderr and reports status plus evidence paths. |
| Step 1 builds/tests | Keeps combined logs and reports status/path/tail; g03 recovery does not rebuild Step 1. |
| Historical desktop | Streams output through chunk-boundary-safe redaction and retains status and sanitized output. |

The g03 recovery prints timestamped preflight checkpoints and detailed checks
for first-gate port 34140. Later ports print concise completion lines instead
of repeated per-query messages. The Windows initializer and offline bootstrap
emit a heartbeat every 15 seconds while running. On failure, the console
reports the operation and exit status, followed by separate redacted
stdout/stderr excerpts (up to 12,000 characters each) and full evidence paths.
Full logs remain under each fixture attempt; the recovery also writes
`failure-report.txt` once its run evidence directory exists. Progress messages
omit SQL text and passwords. For a successful run, the final stage summary is
enough to report. If a run fails, provide the failure output and any named logs
or `failure-report.txt`. Do not provide the encrypted credential vault.

Concise output is the default. All eight numbered scripts accept an optional
`--verbose` argument; the g03 recovery accepts `--g03 --verbose`. Verbose mode
prints the otherwise-suppressed per-port and SQL progress, successful SQL and
application output, and captured initializer/bootstrap output. It does not
print SQL statement text, passwords, or the encrypted vault. Failure output is
detailed regardless of this option. For example, the next schema-3 stage can
be run as `./scripts/phase14/03-windows-schema3.sh --verbose` when detailed
successful-step output is useful. The recovery's verbose form is
`./scripts/phase14/recover-windows-stage02.sh --g03 --verbose`.

Step 3 commands use captured SQL/CLI paths and database identity checks.
Step 4 dump errors retain stderr and partial backups; restore checks retain
SQL output and identity/checksum evidence. Step 5 keeps both strict and
`PAD_CHAR_TO_FULL_LENGTH` generated-column modes and every exact expected
constraint error. Step 6 retains restore and historical CLI output, performs
the sole manual GUI checkpoint, sanitizes desktop output, and compares database
rows before/after. Step 7 preserves constraint errors, including direct
reader DDL denial and proof that no table was created. Step 8 retains
interruption plans, backups, journal state, exit-86 output and replay refusal;
it does not automatically repair or resume interrupted SQL. Unexpected results
stop the stage and preserve its evidence and lock.

Focused offline verification simulates installer, bootstrap, and SQL failures;
checks credential redaction including chunk boundaries; validates continuation
that reuses a completed fixture and provisions only missing ports; reconciles
source paths against the actual repository diff from the Linux test pin; and
checks migration bytes. These tests do not establish native Windows behavior.

#### Windows operator handoff

After the owner publishes the reviewed changes to the Windows checkout, run
this single command from the repository root in MSYS2 UCRT64:

```bash
./scripts/phase14/recover-windows-stage02.sh --g03
```

It reuses Step 1 PASS and the encrypted credentials, and requires no manual
MariaDB commands. Review the output and
`build-phase14-native-windows/evidence/02-g03-recovery-*`. If interrupted, run
the same command only after the prior process has exited; verified successful
fixtures are reused. On any identity, permission, version, or data-integrity
mismatch, preserve all generations/evidence and stop. Do not run Steps 3–8
until Step 2 reports PASS.

#### Owner-reported g03 recovery result

On 2026-12-06, the owner reran the g03 procedure after the `FLUSH PRIVILEGES`
ordering correction. The prior failed `g03/34140` attempt was retained; the
replacement was created under `g03/replacements/34140-attempt-01`. The native
output reports initializer, ACL, bootstrap, loopback startup, authentication,
SQL mode, grants, empty-schema and identity checks passing for all 15
instances on ports 34140–34154. It also reports that the hashes of `f` and
`g02` still match, then records Step 2 **PASS**. This is owner-reported native
Windows evidence; no Windows process was run by Codex. Steps 3–8 remain
**NOT RUN**. During the run the owner reported that the verbose per-query
output was excessive. The subsequent runner revision condenses the remaining
per-port detail while retaining the first-instance diagnostic gate, slow-child
heartbeats, and full failure diagnostics. The Step 2 final summary remains
the useful success report.

#### Step 3 source-checkpoint mismatch and safe retry

On 2026-12-06, the owner ran
`./scripts/phase14/03-windows-schema3.sh --verbose`. Step 1 and Step 2
remained PASS; Step 3 was recorded FAIL because the checkout revision no
longer exactly matched the source revision stored by Step 2 recovery. The
reported current revision was `31ac0b23b8e98a789668cf0866b59f1cc68b1bc9`.
The failure occurred in `ready()` before secret loading, fixture connection,
or Step 3 SQL. The additional verbose-mode change was source-only and was
already within the approved Phase 14 script/test path set, but readiness still
used the obsolete exact-revision rule. Therefore Step 3's failure does not
indicate a database failure or any Step 3 database mutation.

The readiness gate now accepts a clean descendant checkout only after checking
the existing Linux source pin, path allowlist since both the native build and
source checkpoint, and unchanged Migration 004 bytes. Before Step 3 proceeds,
it re-verifies the Step 1 evidence, native executable hashes and embedded
migration bytes. A narrowly scoped retry recognizes only this exact Step 3
preflight failure reason, verifies the completed Step 1 and 02 evidence and
the stored source/build pins, records hashes of the failed Step 3 evidence,
and uses a new Step 3 evidence directory. It updates the source checkpoint
while retaining the Step 1 build revision; it does not re-run Steps 1–2,
replace fixtures, or permit unrelated application/SQL changes. Any failed
guard leaves the existing failure state/evidence for review. The retry has not
been run natively. Once this reviewed source is published, the owner may rerun
the same `03-windows-schema3.sh --verbose` command; Step 3 remains FAIL until
that native execution succeeds. Steps 4–8 remain NOT RUN.

#### Owner-reported g03 bootstrap failure and correction

On 2026-12-06, the owner ran the approved g03 command. Native initialization
and initialized-data ACL verification passed for port 34140. Offline bootstrap
then exited 1 with MariaDB error 1290: the server was running with
`--skip-grant-tables`, so it could not execute the next statement. The native
log identifies the error but not its SQL statement. Comparing the exact
bootstrap input with its order identifies the first grant-managed operation:
the code directly edited `mysql.global_priv`, then ran `REVOKE` before
reactivating the grant tables. This is the confirmed source defect consistent
with the reported error. MariaDB documents that `--skip-grant-tables` starts
without grant tables and that `FLUSH PRIVILEGES` reactivates them
([option reference](https://mariadb.com/docs/server/server-management/starting-and-stopping-mariadb/mariadbd-options#skip-grant-tables),
[FLUSH reference](https://mariadb.com/docs/server/reference/sql-statements/administrative-sql-statements/flush-commands/flush)).

The bootstrap SQL now runs `FLUSH PRIVILEGES` immediately after the initial
direct system-table edits and before the approved PUBLIC-grant revocations.
The failed `g03/34140` directory and its initialization/bootstrap logs remain
preserved. On continuation, the existing incomplete-port checkpoint creates a
new unique attempt under `g03/replacements/` for port 34140; it does not erase
or reuse the failed datadir and does not replace validated ports. Step 2
remains **BLOCKED** until this corrected sequence passes natively. The owner
provided sufficient stdout to diagnose this failure; no extra evidence file is
needed at this point.

#### Owner-reported Step 3 baseline argument failure

On 2026-12-06, the owner reran Step 3 at revision
`4d413448766fc83fa10179659f5a930bddf664e3`. The source-checkpoint retry passed
its allowlist and Migration 004 checks, reverified the Step 1 artifacts and
Step 2 fixtures, and began schema preparation. The schema 2 bootstrap and
verification on port 34140 succeeded. The subsequent schema 3 CLI invocation
failed because the runner omitted the required `--expected-dataset` and
`--expected-baseline-fingerprint` arguments. `MigrateMain.cpp` validates these
required arguments before constructing its database configuration, so the
reported 003 attempt did not connect to or mutate MariaDB. Port 34140 is left at
the successfully verified schema 2 checkpoint; port 34142 was not reached and
remains empty. Step 3 is still recorded **FAIL**. This is a confirmed Stage C
execution-package defect, with no need to inspect or recover a partial 003 DDL
state.

The runner now reads the schema 2 dataset UUID and `SchemaMigration` version 2
fingerprint, validates their formats, and supplies both required CLI arguments
for 003. The narrowly scoped retry accepts only the exact recorded missing
baseline error. Its read-only preflight verifies schema 2 on port 34140, reads
the dataset/fingerprint, confirms the peer port 34142 is empty, checks Step 1
artifacts and source pins, and retains hashes of the failed attempt. The resumed
Step 3 skips schema 2 creation only for port 34140 and only when the live
baseline still matches the preflight checkpoint; it continues normal schema 2
creation on empty port 34142. No attempt is made to resume an uncertain or
partially executed 003 migration. Windows Step 3 remains **FAIL** until the
owner runs the corrected package and observes PASS. Preserve all existing
fixture attempts and evidence.

#### Owner-reported retry evidence-path guard failure

The owner then reran the corrected Step 3 package. Its read-only preflight
verified schema 2 on port 34140, confirmed port 34142 empty, and preserved the
failed 003 attempt. It then refused to start the Step 3 attempt because the
`begin()` validator accepted only `03-source-retry-*` names and rejected the
new valid `03-schema2-retry-20261206T085823Z-1004` checkpoint. The summary
reported Steps 1–2 **PASS**, Step 3 **NOT RUN**, and Steps 4–8 **NOT
RUN**. This happened before creating a Step 3 lock or invoking another
database command; it is a retry-path test harness defect, not a database
failure. The read-only preflight evidence is at the owner-reported path
`evidence/03-schema2-reconciliation-20261206T085823Z-1004-1796547503425184800`.

The Step 3 evidence-directory validator now accepts exactly the two named
Step 3 retry forms (`03-source-retry-...` and `03-schema2-retry-...`) while
still rejecting traversal, arbitrary directory names and retry paths for any
other stage. A focused offline test exercises acceptance of the schema 2 retry
checkpoint and rejection of an unsafe path. No fixture, lock, or database was
created or changed by Codex. After publishing this correction, the same Stage
03 command may be run; the pending retry starts from the already recorded,
read-only verified schema 2 checkpoint.

#### Owner-reported Step 3 completion

After the evidence-path guard correction was published, the owner reran Stage
03 and reported PASS for Steps 1–3, with Steps 4–8 NOT RUN. The final
output included MariaDB's `--ssl-verify-server-cert` disabled warning for
passwordless login; the overall stage completed successfully. This is
owner-reported native Windows evidence. Keep all earlier Step 3 failure
records and their evidence as historical; do not repeat the successful stage
without a specific integrity reason. Continue with
`./scripts/phase14/04-windows-backup-restore.sh` under the already authorized
Windows rehearsal. Stage C remains unaccepted pending Steps 4–8 and final
reconciliation.

#### Owner-reported Step 4 listener identity failure

The owner ran `./scripts/phase14/04-windows-backup-restore.sh`; Step 4
reported FAIL while Steps 1–3 remained PASS. The guard rejected a listener
that did not exactly match the fixture's expected `127.0.0.1` address and PID.
The existing exception omitted the port, expected PID and observed listener
rows, and the run used concise output, so the precise endpoint mismatch is not
yet known. The failing guarded command itself does not proceed to SQL. However,
the output does not identify which Step 4 operation encountered the guard;
earlier backup or restore steps in that stage may have completed. Therefore
preserve all Step 4 evidence and do not assume restore targets are untouched.

The shared Windows fixture guard now includes the fixture port, expected
listener row/PID, and observed listener rows in its error. A narrow Step 4
retry recognizes only this listener failure and performs read-only preflight:
verify all four source/restore fixture identities, verify schema 3 on source
ports 34140 and 34142, and confirm restore ports 34141 and 34143 are empty. It
hashes and retains the failed Step 4 evidence, rechecks Step 1 artifacts and
reviewed source/migration pins, and uses a fresh Step 4 evidence directory.
If either restore target is nonempty or any listener/process identity remains
unexpected, the preflight stops with its evidence path and does not retry Stage
04. No Windows execution was performed by Codex. After publication, the same
Step 4 command can safely perform this guarded preflight; Step 4 remains
FAIL until native completion is reported PASS.

#### Owner-reported empty listener on port 34140

The owner reran Step 4 after publishing the retry and detailed-listener guard.
Read-only retry preflight reported expected loopback listener PID 7296 on port
34140 and observed no listener rows (`[]`); the fixture PID file still contains
7296. No SQL was attempted by this preflight. This establishes that the
immediate problem is an absent listener, but does not establish whether the
server process exited or why. Additional verbosity of the same check is not
needed. Inspect the PID's process status and the isolated fixture's launcher log
before any server/recovery action. Preserve all fixture and Step 4 evidence;
do not remove the PID file or start/stop/replace a server based only on this
output. Step 4 remains FAIL; Steps 1–3 remain owner-reported PASS; Steps
5–8 remain NOT RUN.

The owner also checked PID 7296 with the read-only `process-status` guard and
reported `exists:false`. The isolated launcher log confirms this PID had
previously initialized successfully and reached `ready for connections` on
`127.0.0.1:34140`. The supplied log tail contains no later normal-shutdown or
crash explanation. The service started successfully and later disappeared, but
the cause remains unknown. More verbose rehearsal output cannot recover that
historical exit. A read-only Windows last-boot check can determine whether a
host restart explains the loss. Do not restart MariaDB or alter its stale PID
file without reviewing that evidence; unexpected recovery requires separate
approval.

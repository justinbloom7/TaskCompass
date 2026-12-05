<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Stage C isolated native migration rehearsal

**Protected. See current authorization and stop conditions in the [milestone](../milestones/Phase1.4.md).** The procedure
uses fresh disposable server data directories and a synthetic dataset per
platform. Keep every database, dump, diagnostic, failed attempt and checksum.
Never substitute a development server, a preserved Phase 1.3 fixture or a
different schema. Native acceptance requires evidence from **both** CentOS
Stream 9 MariaDB 10.5.29 and Windows MariaDB 13.0.2 using native UCRT64 Qt/QMYSQL.
Record the actual version and stop on a mismatch. Use the committed review pin
and CMake build for that pin after the owner publishes it.

Linux passed the focused padding-mode verification and Stages 05–08 after
retaining the successful 01–04 evidence. The numbered procedure below is
the fresh-platform rehearsal. Windows is authorized and has not run. The
[Linux completion record](../milestones/Phase1.4.md#2026-12-04--consolidated-native-linux-resume-complete)
identifies the tested pin, checksums and limitations.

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
Accounts can share a user-selected short password on these isolated targets.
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

Windows execution is authorized for the isolated procedure below. Use a native
MSYS2 UCRT64 console, a reviewed clean source tree and the installed MariaDB
13.0.2 tools.
The tested Linux pin is `89f958e31f19472ad9cd37fe5ec89fb4d0a4b178`.
The tested 004 SHA-256 is
`0dc7a20e581e7cc4109c3562d3b06d9e4ceea60fc2b51dbe4d861bcf749fc5d0`.
Use that pin or review and record the differences before running Windows.
Verify native server/client versions and the Qt time-zone prerequisite before
executing migration SQL. The schema 3 compatibility binary comes
from the accepted pre-Stage-C source pin `228fb37ca2cca22bddaa16610185930e491e7581`.

From the repository root in UCRT64 Bash, use fresh build and fixture paths:

```bash
set -euo pipefail
[[ $MSYSTEM == UCRT64 && $(uname -s) == *_NT-* && -x /ucrt64/bin/python.exe ]]
[[ -z $(git status --porcelain) ]]
git rev-parse HEAD
mkdir build-phase14-native-windows
buildRoot=$(cygpath -am build-phase14-native-windows)
repoRoot=$(cygpath -am .)
nativePython=/ucrt64/bin/python.exe
export CMAKE_PREFIX_PATH
CMAKE_PREFIX_PATH=$(cygpath -am /ucrt64)
export MSYS2_ARG_CONV_EXCL='*'
mkdir "$buildRoot/legacy-source" "$buildRoot/f" "$buildRoot/evidence"
git archive 228fb37ca2cca22bddaa16610185930e491e7581 | tar -x -C "$buildRoot/legacy-source"
cmake -S "$repoRoot" -B "$buildRoot/build" -G Ninja -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON
cmake --build "$buildRoot/build" --parallel 2 --target TaskCompassMigrate TaskCompass QtTimeZoneRulesTests
cmake -S "$buildRoot/legacy-source" -B "$buildRoot/legacy-build" -G Ninja -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=OFF
cmake --build "$buildRoot/legacy-build" --parallel 2 --target TaskCompassMigrate TaskCompass
ctest --test-dir "$buildRoot/build" -R '^(QtTimeZoneRulesTests|MigrationSqlPreview)$' --output-on-failure
bash scripts/environment-report.sh --build-dir "$buildRoot/build" --output-dir "$buildRoot/evidence" --context phase14-native-windows-build
"$buildRoot/build/TaskCompassMigrate.exe" --print-migration 4 > "$buildRoot/evidence/004-preview.sql"
cmp migrations/mariadb/004_AllocationsAndPreferences.sql "$buildRoot/evidence/004-preview.sql"
```

Use `$(cygpath -am "$SystemRoot/System32/WindowsPowerShell/v1.0/powershell.exe")`
to invoke the existing ACL guard with
`-NoProfile -NonInteractive -ExecutionPolicy Bypass -File`, the native path to
`scripts/phase13/windows-db-guard.ps1`, and `-Action protect -Path "$buildRoot/f"`.
Verify with `-Action acl`; the expected response is `OK`. Keep the fixture
root under that ACL and put private backup copies and operator evidence there,
using separate files or child directories. Under the same native console
set the following for the runbook commands:

```bash
platform=windows
fixtureRoot="$buildRoot/f"
reviewRoot="$fixtureRoot/evidence"
buildDir="$buildRoot/build"
mkdir "$reviewRoot"
oldMigrate="$buildRoot/legacy-build/TaskCompassMigrate.exe"
if [[ -n ${TASKCOMPASS_WINDOWS_MARIADB_BIN:-} ]]; then
   mariaBin=$(cygpath -am "$TASKCOMPASS_WINDOWS_MARIADB_BIN")
else
   mariaBin="$(cygpath -am "$ProgramFiles")/MariaDB 13.0/bin"
fi
export TASKCOMPASS_WINDOWS_MARIADB_BIN="$mariaBin"
sqlClient="$mariaBin/mariadb.exe"
dumpClient="$mariaBin/mariadb-dump.exe"
"$sqlClient" --no-defaults --version
"$dumpClient" --no-defaults --version
```

The Windows provisioning helper checks the installed server version and exact
process path, owner, listener and inherited ACL. Its 34153 compatibility target
now provisions `taskcompass_phase13_app` with only SELECT on
`taskcompass_phase13_test`, in addition to the historical migrator control
account. This narrowly scoped runtime identity is needed to exercise the old
desktop's schema guard; it cannot write to the compatibility schema. Grant
verification must pass before proceeding. Use the approved procedure above in
numbered order:

1. Pin build, version, embedded SQL bytes and native Qt results.
2. Provision only ports 34140–34154, capturing each account's authenticated
   identity and grants. Parse the grant scope/privilege set independently of
   account identifier quoting or privilege order. Redact authentication
   material. Missing or additional privileges fail.
3. Bootstrap 34140 and 34142 through schema 3. Seed only 34142.
4. Capture format 2 plans and native dumps, restore to 34141 and 34143,
   compare logical evidence and seal.
5. Apply 004 to 34140 and 34142, verify with the reader, and reject repeat
   application. Compare the ordered deadline/representative results.
6. Restore the checked schema 4 dump to 34144, 34152 and 34153. Compare
   ordered bytes within the same platform and verify that the archived
   pre-Stage-C migrator rejects schema 4 on the 34153 compatibility account.
   Then launch the archived pre-Stage-C `TaskCompass.exe` against 34153 using
   the read-only `taskcompass_phase13_app` identity. The database/validation
   error must identify the unsupported schema and no task workspace may open.
   Capture the visible error, process exit after dismissal, and before/after
   logical data hashes. Do not use the schema 3 migration account for this
   check. This directly verifies legacy desktop refusal; the migrator check
   alone is not a substitute.
7. Run the rollback-scoped constraint probes on 34152. Compare ordered rows
   before and after to verify no durable change. In addition, connect as the
   reader and execute a single raw `CREATE TABLE ReaderDdlDenied (id INT)`
   statement against the isolated schema. Require MariaDB error 1142 (or
   1044 if that server reports database-scope denial), confirm the table is
   absent, and retain stdout/stderr. A successful CREATE is an unexpected
   privilege grant: stop and preserve the fixture rather than dropping the
   table. This directly verifies DDL rejection rather than inferring it from
   `SHOW GRANTS`.
8. Exercise the isolated invalid-source and interruption matrix on 34145–34151
   and 34154. Verify both refusal and committed-publication outcomes. Retain
   failed targets and evidence.

Save the actual observed server row using the documented metadata format,
then rerun the environment reporter with `--server-evidence`. Capture current
native Qt, MariaDB, revision, manifest and binary hashes, each numbered result,
checksums and installed-path differences. Stop at the first unexpected result.
Keep the Windows run separate from the Linux evidence.

For Stage 06's direct desktop compatibility check, first save an ordered
logical export of schema 4 on 34153. In the same native console, set only the
documented isolated Phase 1.3 connection variables for the read-only
`taskcompass_phase13_app` account and port 34153. The desktop reads the
`TASKCOMPASS_DB_*` prefix. Set host `127.0.0.1`, port `34153`, database
`taskcompass_phase13_test`, user `taskcompass_phase13_app`, and isolated `1`.
Use the separate compatibility account for the before/after dump because the
Phase 1.4 reader is scoped to the Phase 1.4 schema:

```bash
compat=taskcompass_phase13_test
compatUser=taskcompass_phase13_test
read -rs -p 'Compatibility dump password: ' compatPassword; printf '\n'
guard 34153
MYSQL_PWD="$compatPassword" "$dumpClient" --no-defaults --protocol=TCP --host=127.0.0.1 --port=34153 \
   --user="$compatUser" --single-transaction --skip-lock-tables --skip-add-locks --skip-disable-keys \
   --skip-add-drop-table --skip-triggers --order-by-primary --hex-blob --skip-dump-date "$compat" \
   > "$reviewRoot/34153-before-desktop.sql"
sha256sum "$reviewRoot/34153-before-desktop.sql" > "$reviewRoot/34153-before-desktop.sha256"
```

Read the app password without echo. Launch the historical desktop from the
native GUI-capable UCRT64 shell; the credential is supplied by environment
assignment and is not a command argument:

```bash
read -rs -p 'Legacy desktop read-only password: ' legacyAppPassword; printf '\n'
TASKCOMPASS_DB_HOST=127.0.0.1 TASKCOMPASS_DB_PORT=34153 TASKCOMPASS_DB_NAME="$compat" \
TASKCOMPASS_DB_USER=taskcompass_phase13_app TASKCOMPASS_DB_PASSWORD="$legacyAppPassword" \
TASKCOMPASS_DB_ISOLATED=1 "$buildRoot/legacy-build/TaskCompass.exe"
```

Confirm the database/validation dialog reports unsupported/newer schema and
the task list does not open. Dismiss the dialog and close the still-running
empty window. Then run the guarded dump again to a new `34153-after-desktop.sql`
file and hash it. The before/after dump hashes must match exactly. Preserve
screenshots or a timestamped operator observation. Unset the two password
variables immediately; do not put them in command history or evidence.

For Stage 07's direct DDL permission check, use the guarded identity for 34152
and the reader password already entered for this run. Run exactly one
`CREATE TABLE ReaderDdlDenied (id INT)` statement through the native MariaDB
client, recording stdout and stderr separately. Require error 1142 or 1044 and
verify through the reader that `information_schema.TABLES` has no such row.
Do not try a DROP if CREATE unexpectedly succeeds; retain the fixture and
stop for review.

```bash
set +e
nativeSql 34152 "$reader" "$fixtureReadPassword" -e 'CREATE TABLE ReaderDdlDenied (id INT)' \
   > "$reviewRoot/reader-ddl.stdout" 2> "$reviewRoot/reader-ddl.stderr"
ddlStatus=$?
set -e
[[ $ddlStatus -ne 0 ]]
rg 'ERROR (1142|1044) ' "$reviewRoot/reader-ddl.stderr"
nativeSql 34152 "$reader" "$fixtureReadPassword" -e \
   "SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='ReaderDdlDenied';" \
   > "$reviewRoot/reader-ddl-table-count.tsv"
[[ $(<"$reviewRoot/reader-ddl-table-count.tsv") == 0 ]]
```

If the expected error or absent-table check fails, stop and retain all evidence.

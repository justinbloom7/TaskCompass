#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run or inspect the isolated Milestone 1.4 Stage F Linux native probe."""

from __future__ import annotations

import argparse
import collections
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[2]
FIXTURE_PARENT = REPO / "build-phase14-native-resume.H0VIHFwa" / "r"
BASE = REPO / "build-phase14-native-resume.H0VIHFwa" / "stage-f"
EVIDENCE_ROOT = BASE / "evidence"
STATE = BASE / "results.json"
PORT = 34152
SCHEMA = "taskcompass_phase14_test"
WRITER = "taskcompass_phase14_migrate"
READER = "taskcompass_phase14_read"
DEFAULT_USER_ID = "bdd1dce9-b6b7-4d56-a8fe-273912d3515c"
FIXTURE_NAME = f"TaskCompass-Milestone-1.4-Stage-E-port-{PORT}"
PROBE = REPO / "build" / "TaskCompassPhase14PreferencesProbe"
TABLES = ("UserPreference", "DatasetPlanning", "Context", "CommandRecord",
          "LocalChange", "Task", "Allocation", "WorkEntry")
EXPECTED_ADDED = {"UserPreference": 3, "DatasetPlanning": 1, "Context": 1,
                  "CommandRecord": 1, "LocalChange": 1}
EXPECTED_REMOVED = {"DatasetPlanning": 1, "Context": 1}
ACTIVE_ATTEMPT = None


def require(condition: bool, message: str) -> None:
   if not condition:
      raise RuntimeError(message)


def load_module(name: str, path: Path):
   spec = importlib.util.spec_from_file_location(name, path)
   require(spec is not None and spec.loader is not None, f"Cannot load validation helper: {path}")
   module = importlib.util.module_from_spec(spec)
   spec.loader.exec_module(module)
   return module


def sha256(path: Path) -> str:
   digest = hashlib.sha256()
   with path.open("rb") as stream:
      for block in iter(lambda: stream.read(1024 * 1024), b""):
         digest.update(block)
   return digest.hexdigest()


def write_text(path: Path, value: str) -> None:
   with path.open("x", encoding="utf-8", newline="\n") as stream:
      stream.write(value)


def write_json(path: Path, value) -> None:
   write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def save_state(value: dict) -> None:
   BASE.mkdir(mode=0o700, parents=True, exist_ok=True)
   require(not BASE.is_symlink() and not STATE.is_symlink(), "Unsafe Stage F checkpoint path; preserve it.")
   temporary = STATE.with_name("results.json.new")
   require(not temporary.exists() and not temporary.is_symlink(),
           "Interrupted Stage F checkpoint update exists; preserve it.")
   write_json(temporary, value)
   os.replace(temporary, STATE)


def load_state() -> dict:
   if not STATE.exists():
      return {"milestone": "1.4", "stage": "F", "steps": {}}
   require(STATE.is_file() and not STATE.is_symlink(), "Unsafe Stage F checkpoint file; preserve it.")
   value = json.loads(STATE.read_text(encoding="utf-8"))
   require(value.get("milestone") == "1.4" and value.get("stage") == "F"
           and isinstance(value.get("steps"), dict), "Stage F checkpoint identity differs; preserve it.")
   return value


def insert_rows(path: Path):
   rows = collections.Counter()
   for line in path.read_bytes().splitlines():
      match = re.match(rb"INSERT INTO `([^`]+)` VALUES ", line, re.IGNORECASE)
      if match:
         rows[(match.group(1).decode("ascii").casefold(), line)] += 1
   return rows


def primary_key(table: str, row: bytes):
   match = re.match(rb"INSERT INTO `[^`]+` VALUES \('((?:''|\\\\.|[^'])*)'", row)
   return match.group(1).replace(b"''", b"'") if match else None


def compare_rows(before_path: Path, after_path: Path) -> dict:
   before = insert_rows(before_path)
   after = insert_rows(after_path)
   require(before and after, "Row-only dump has no INSERT rows; preserve evidence and stop.")
   removed = before - after
   added = after - before
   removed_tables = collections.Counter()
   added_tables = collections.Counter()
   for (table, _row), amount in removed.items():
      removed_tables[table] += amount
   for (table, _row), amount in added.items():
      added_tables[table] += amount
   expected_added = {name.casefold(): count for name, count in EXPECTED_ADDED.items()}
   expected_removed = {name.casefold(): count for name, count in EXPECTED_REMOVED.items()}
   added_matches = dict(sorted(added_tables.items())) == dict(sorted(expected_added.items()))
   removed_matches = dict(sorted(removed_tables.items())) == dict(sorted(expected_removed.items()))
   update_identity_matches = True
   for table in ("datasetplanning", "context"):
      old_rows = [row for (name, row), amount in removed.items() if name == table for _ in range(amount)]
      new_rows = [row for (name, row), amount in added.items() if name == table for _ in range(amount)]
      update_identity_matches = update_identity_matches and (
         len(old_rows) == len(new_rows) == 1 and primary_key(table, old_rows[0]) is not None
         and primary_key(table, old_rows[0]) == primary_key(table, new_rows[0]))
   unrelated_removed = {table: amount for table, amount in removed_tables.items()
                        if table not in expected_removed}
   unexpected_added = {table: amount for table, amount in added_tables.items()
                       if table not in expected_added}
   preserved = not unrelated_removed and update_identity_matches
   return {"preexistingRowsPreservedOutsideExpectedUpdates": preserved,
           "updateIdentityMatches": update_identity_matches,
           "addedCountsMatch": added_matches,
           "updatedCountsMatch": removed_matches,
           "unexpectedRemovedRows": unrelated_removed,
           "unexpectedAddedRows": unexpected_added,
           "observedRemovedRows": dict(sorted(removed_tables.items())),
           "observedAddedRows": dict(sorted(added_tables.items())),
           "actualAddedRows": {name: added_tables[name.casefold()] for name in EXPECTED_ADDED},
           "expectedAddedRows": EXPECTED_ADDED,
           "actualUpdatedRows": {name: removed_tables[name.casefold()]
                                 for name in EXPECTED_REMOVED},
           "expectedUpdatedRows": EXPECTED_REMOVED}


def redact(data: bytes, secrets) -> bytes:
   for secret in secrets:
      encoded = secret.encode("utf-8") if isinstance(secret, str) else secret
      if encoded:
         data = data.replace(encoded, b"<redacted>")
   return data


def preserve_unexpected_postwrite_failure(error: Exception) -> None:
   """Turn an uncaught post-checkpoint error into a durable, non-replayable FAIL."""
   global ACTIVE_ATTEMPT
   if ACTIVE_ATTEMPT is None:
      return
   state, record, evidence, secrets = ACTIVE_ATTEMPT
   if record.get("status") not in ("RUNNING", "PASS"):
      return
   message = redact(str(error).encode("utf-8", errors="replace"), secrets).decode("utf-8", errors="replace")
   diagnostic = evidence / "post-write-diagnostic.txt"
   try:
      with diagnostic.open("x", encoding="utf-8", newline="\n") as stream:
         stream.write(message + "\n")
      record.update({"status": "FAIL", "failureReason": message,
                     "evidenceSha256": {path.relative_to(evidence).as_posix(): sha256(path)
                        for path in sorted(evidence.rglob("*")) if path.is_file()}})
      state["steps"]["6"] = record
      save_state(state)
   except Exception:
      # Keep the original error visible; the RUNNING checkpoint remains fail-closed.
      pass
   ACTIVE_ATTEMPT = None


def make_fixture(db):
   require(FIXTURE_PARENT.is_dir() and not FIXTURE_PARENT.is_symlink(),
           f"Existing isolated Linux fixture root is missing or unsafe: {FIXTURE_PARENT}")
   fixture = db.Instance(FIXTURE_PARENT.resolve(strict=True), PORT)
   marker = db.load(fixture.root / "phase14-provisioned.json")
   expected_marker = {"port": PORT, "schema": SCHEMA, "datadir": str(fixture.data)}
   require(marker == expected_marker, "Saved fixture marker differs; preserve it and stop.")
   return fixture, marker


def validate_saved_identity(db, fixture, account):
   path = fixture.root / f"{account}-identity.json"
   record = db.load(path)
   require(len(record) == 9 and record[0] == str(PORT)
           and Path(record[1]) == fixture.data and Path(record[2]) == fixture.socket
           and record[3:5] == [f"{account}@127.0.0.1", SCHEMA]
           and record[5].startswith("10.5.29-MariaDB")
           and set(record[6].split(",")) == set(db.MODE.split(","))
           and record[7:] == ["1", "1"], f"Saved fixture identity differs for {account}; preserve it.")
   grants = (fixture.root / f"{account}-grants.txt").read_text(encoding="utf-8")
   expected = (f"GRANT SELECT, INSERT, UPDATE, CREATE, DROP, INDEX, ALTER ON `{SCHEMA}`.* "
               f"TO `{WRITER}`@`127.0.0.1`\n" if account == WRITER else
               f"GRANT SELECT ON `{SCHEMA}`.* TO `{READER}`@`127.0.0.1`\n")
   require(grants == expected, f"Saved fixture grants differ for {account}; preserve it.")
   return record, grants


def create_evidence(state, prior_attempts):
   require(not BASE.is_symlink() and not EVIDENCE_ROOT.is_symlink(), "Unsafe Stage F evidence path.")
   EVIDENCE_ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
   stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"-{os.getpid()}"
   evidence = EVIDENCE_ROOT / f"native-{stamp}"
   evidence.mkdir(mode=0o700, exist_ok=False)
   record = {"status": "PREFLIGHT", "runId": stamp, "possibleWriteStarted": False,
             "evidenceDirectory": evidence.relative_to(BASE).as_posix(),
             "priorAttempts": prior_attempts}
   state["steps"]["6"] = record
   save_state(state)
   return stamp, evidence, record


def main(argv=None) -> int:
   global ACTIVE_ATTEMPT
   ACTIVE_ATTEMPT = None
   parser = argparse.ArgumentParser(description=__doc__)
   group = parser.add_mutually_exclusive_group(required=True)
   group.add_argument("--execute-native", action="store_true",
                      help="execute the single additive native probe; requires separate approval")
   group.add_argument("--inspect-native", action="store_true",
                      help="read-only inspect a preserved RUNNING/FAIL attempt; never resumes it")
   parser.add_argument("--remember-credentials", action="store_true",
                       help="save owner-entered credentials to the OS-protected store after authentication")
   args = parser.parse_args(argv)
   require(sys.platform == "linux" and not os.environ.get("MSYSTEM"),
           "Run this command from native Linux, not MSYS2 or Windows.")
   require(not args.remember_credentials or args.execute_native,
           "Credential storage is available only during the explicitly requested native preflight.")
   state = load_state()
   prior = state["steps"].get("6")
   if args.execute_native:
      require(not prior or (prior.get("status") in ("PREFLIGHT", "FAIL")
                            and prior.get("possibleWriteStarted") is False),
              "A prior Stage F attempt may have written. Inspect its evidence; do not replay it.")
      require(not prior or prior.get("status") != "PASS",
              "Stage F native probe already has a PASS checkpoint; do not repeat it.")
   else:
      require(prior and prior.get("status") in ("RUNNING", "FAIL"),
              "Read-only inspection requires a preserved RUNNING/FAIL checkpoint.")

   db = load_module("phase14_stage_f_linux_db", REPO / "scripts/phase13/linux-db-validation.py")
   db.SCHEMA = SCHEMA
   provision = load_module("phase14_stage_f_provision", REPO / "scripts/phase14/ProvisionFixture.py")
   credential_module = load_module("phase14_stage_f_credentials", REPO / "scripts/phase14/CredentialStore.py")
   fixture, marker = make_fixture(db)
   identities = {account: validate_saved_identity(db, fixture, account) for account in (WRITER, READER)}

   prior_attempts = (list(prior.get("priorAttempts", [])) + [prior]) if prior else []
   if args.execute_native:
      stamp, evidence, record = create_evidence(state, prior_attempts)
   else:
      relative_evidence = Path(prior.get("evidenceDirectory", ""))
      require(not relative_evidence.is_absolute() and not relative_evidence.drive
              and relative_evidence.parts and ".." not in relative_evidence.parts
              and len(relative_evidence.parts) == 2 and relative_evidence.parts[0] == "evidence",
              "Stage F inspection evidence path is unsafe; preserve the checkpoint.")
      stamp, evidence, record = prior["runId"], BASE / relative_evidence, prior
      require(not BASE.is_symlink() and not EVIDENCE_ROOT.is_symlink()
              and evidence.is_dir() and not evidence.is_symlink(),
              "Stage F inspection evidence is missing or unsafe; preserve it.")
   db.private_directory(EVIDENCE_ROOT)
   db.private_directory(evidence)
   helper_log = None
   if args.execute_native:
      helper_log = (evidence / "fixture-operations.log").open("x", encoding="utf-8", newline="\n")
      db.CHECKPOINT_LOG = helper_log
   write_json(evidence / "fixture-marker.json", marker) if args.execute_native else None
   write_json(evidence / "saved-identities.json", {key: value[0] for key, value in identities.items()}) if args.execute_native else None
   for account, (_, grant_text) in identities.items():
      write_text(evidence / f"saved-{account}-grants.txt", grant_text) if args.execute_native else None

   env_dir = evidence / "environment"
   if args.execute_native:
      env_result = subprocess.run(["bash", str(REPO / "scripts/environment-report.sh"),
                                   "--build-dir", str(REPO / "build"), "--output-dir", str(env_dir),
                                   "--context", "milestone-1.4-stage-f-linux-native"],
                                  cwd=REPO, env=db.CLIENT_ENV, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, check=False)
      (evidence / "environment-report.stdout").write_bytes(env_result.stdout)
      (evidence / "environment-report.stderr").write_bytes(env_result.stderr)
      write_text(evidence / "environment-report.exit", f"{env_result.returncode}\n")
      require(env_result.returncode == 0, "Environment report failed before database access; preserve evidence.")

   if args.execute_native:
      build = subprocess.run(["cmake", "--build", str(REPO / "build"), "--parallel", "2", "--target",
                              "TaskCompassPhase14PreferencesProbe"], cwd=REPO, env=db.CLIENT_ENV,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
      (evidence / "probe-build.stdout").write_bytes(build.stdout)
      (evidence / "probe-build.stderr").write_bytes(build.stderr)
      write_text(evidence / "probe-build.exit", f"{build.returncode}\n")
      require(build.returncode == 0, f"Probe build failed with exit {build.returncode}; see preserved evidence.")

   fixture.guard()
   store = credential_module.CredentialStore(EVIDENCE_ROOT / "credential-cache")
   secrets = {}

   def identify(account, secret):
      actual = fixture.identify(account, secret)
      require(actual == identities[account][0], f"Live identity differs for {account} on port {PORT}.")
      return actual

   print(f"Milestone 1.4, Stage F, Step 6: preflighting existing credentials for port {PORT}.", flush=True)
   def record_preflight_failure(error):
      message = f"Fixture preflight stopped for {FIXTURE_NAME} on port {PORT}: {error}"
      message = redact(message.encode("utf-8", errors="replace"), secrets.values()).decode("utf-8", errors="replace")
      write_text(evidence / "fixture-preflight.failure", message + "\n")
      record["preflightFailure"] = message
      record["evidenceSha256"] = {path.relative_to(evidence).as_posix(): sha256(path)
                                  for path in sorted(evidence.rglob("*")) if path.is_file()}
      state["steps"]["6"] = record
      save_state(state)
      return message

   try:
      secrets = store.preflight(FIXTURE_NAME, (WRITER, READER), identify,
                                remember=args.remember_credentials)
   except Exception as error:
      raise RuntimeError(record_preflight_failure(error)) from None
   for account, expected_privileges in ((WRITER, "SELECT, INSERT, UPDATE, CREATE, DROP, INDEX, ALTER"),
                                        (READER, "SELECT")):
      try:
         output = fixture.sql("SHOW GRANTS;", account, secrets[account])
         observed = provision.verifyGrants(output, account, SCHEMA, expected_privileges)
         require(observed == identities[account][1],
                 f"Live grants differ for {account} on port {PORT}; no probe write was attempted.")
      except Exception as error:
         raise RuntimeError(record_preflight_failure(error)) from None

   if args.inspect_native:
      for relative, digest in prior.get("evidenceSha256", {}).items():
         path = evidence / relative
         require(not Path(relative).is_absolute() and ".." not in Path(relative).parts
                 and path.is_file() and not path.is_symlink() and sha256(path) == digest,
                 "Preserved Stage F attempt evidence checksum differs; inspection stopped.")
      inspect_dir = EVIDENCE_ROOT / f"inspection-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{os.getpid()}"
      inspect_dir.mkdir(mode=0o700, exist_ok=False)
      db.private_directory(inspect_dir)
      before = evidence / "schema4-rows-before.sql"
      full = evidence / "schema4-before.sql"
      require(before.is_file() and full.is_file()
              and prior.get("rowBackupSha256") == sha256(before)
              and prior.get("fullBackupSha256") == sha256(full),
              "Preserved backup hashes differ; inspection stopped without changing the checkpoint.")
      after = inspect_dir / "schema4-rows-current.sql"
      fixture.dump(READER, secrets[READER], after, rows_only=True)
      try:
         row_comparison = compare_rows(before, after)
         comparison_error = None
      except Exception as error:
         row_comparison = None
         comparison_error = str(error)
      report_path = inspect_dir / "inspection.json"
      report = {"mode": "READ_ONLY_INSPECTION", "checkpointUnchanged": True,
                "originalStatus": prior["status"], "currentRowsSha256": sha256(after),
                "rowComparison": row_comparison, "comparisonError": comparison_error,
                "evidenceDirectory": str(inspect_dir)}
      write_json(report_path, report)
      print(json.dumps(report, indent=2), flush=True)
      print("Inspection did not change checkpoint status and cannot authorize replay.", flush=True)
      return 0

   for account in (WRITER, READER):
      print(f"Step 6: verified {account} identity and scoped grant on isolated port {PORT}.", flush=True)
   before = evidence / "schema4-rows-before.sql"
   full = evidence / "schema4-before.sql"
   fixture.dump(READER, secrets[READER], full)
   fixture.dump(READER, secrets[READER], before, rows_only=True)
   require(full.stat().st_size > 0 and before.stat().st_size > 0,
           "Full or row-only backup is empty; no write will start.")
   write_text(evidence / "schema4-before.sha256", f"{sha256(full)}\n")
   write_text(evidence / "schema4-rows-before.sha256", f"{sha256(before)}\n")
   preflight_rows = fixture.sql("SELECT COUNT(*) FROM UserPreference;", READER, secrets[READER]).strip()
   require(preflight_rows == "0", "UserPreference is not empty as expected; stop before writes.")

   run_id = stamp.replace("-", "")[:48]
   environment = db.CLIENT_ENV.copy()
   environment.update({"TASKCOMPASS_PHASE14_TEST_DB_ISOLATED": "1",
                       "TASKCOMPASS_PHASE14_TEST_DB_HOST": "127.0.0.1",
                       "TASKCOMPASS_PHASE14_TEST_DB_PORT": str(PORT),
                       "TASKCOMPASS_PHASE14_TEST_DB_NAME": SCHEMA,
                       "TASKCOMPASS_PHASE14_TEST_DB_USER": WRITER,
                       "TASKCOMPASS_PHASE14_TEST_DB_PASSWORD": secrets[WRITER],
                       "TASKCOMPASS_PHASE14_READ_DB_PASSWORD": secrets[READER],
                       "TASKCOMPASS_PHASE14_EXPECTED_PORT": str(PORT),
                       "TASKCOMPASS_PHASE14_EXPECTED_DATADIR": str(fixture.data),
                       "TASKCOMPASS_PHASE14_EXPECTED_SERVER_PREFIX": identities[WRITER][0][5].split("-")[0],
                       "TASKCOMPASS_PHASE14_STAGE_F_RUN_ID": run_id,
                       "TASKCOMPASS_PHASE14_STAGE_F_PROGRESS_FILE": str(evidence / "lifecycle-progress.log"),
                       "TASKCOMPASS_PHASE14_STAGE_F_CHECKPOINT_FILE": str(evidence / "operation-checkpoints.jsonl")})
   write_json(evidence / "operation-plan.json", {"milestone": "1.4", "stage": "F", "step": 6,
      "runId": stamp, "operationId": run_id, "port": PORT, "schema": SCHEMA,
      "accounts": {"writer": WRITER, "reader": READER},
      "expectedAddedRows": EXPECTED_ADDED, "expectedUpdatedRows": EXPECTED_REMOVED,
      "priorPreferenceRows": 0, "backupSha256": sha256(full), "rowBackupSha256": sha256(before)})
   record.update({"status": "RUNNING", "possibleWriteStarted": True,
                  "fullBackupSha256": sha256(full), "rowBackupSha256": sha256(before)})
   record["priorAttempts"] = prior_attempts
   state["steps"]["6"] = record
   save_state(state)
   ACTIVE_ATTEMPT = (state, record, evidence, tuple(secrets.values()))
   write_json(evidence / "stage-f-checkpoint.json", record)
   print(f"Stage F, Step 6: running the one additive adapter probe on verified port {PORT}.", flush=True)
   progress_path = evidence / "lifecycle-progress.log"
   with progress_path.open("x", encoding="utf-8", newline="\n"):
      pass
   child = subprocess.Popen([str(PROBE)], cwd=REPO, env=environment,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
   offset = 0
   while child.poll() is None:
      current = progress_path.read_bytes()
      if len(current) > offset:
         for line in current[offset:].decode("utf-8", errors="replace").splitlines():
            print(f"Lifecycle: {line}", flush=True)
         offset = len(current)
      time.sleep(0.1)
   stdout, stderr = child.communicate()
   current = progress_path.read_bytes()
   if len(current) > offset:
      for line in current[offset:].decode("utf-8", errors="replace").splitlines():
         print(f"Lifecycle: {line}", flush=True)
   process = subprocess.CompletedProcess([str(PROBE)], child.returncode, stdout, stderr)
   safe_stdout = redact(process.stdout, secrets.values())
   safe_stderr = redact(process.stderr, secrets.values())
   (evidence / "probe.stdout").write_bytes(safe_stdout)
   (evidence / "probe.stderr").write_bytes(safe_stderr)
   write_text(evidence / "probe.exit", f"{process.returncode}\n")
   if safe_stdout:
      console_stdout = b"\n".join(line for line in safe_stdout.splitlines()
                                   if not line.startswith(b"Lifecycle: "))
      if console_stdout:
         sys.stdout.write(console_stdout.decode("utf-8", errors="replace") + "\n")
         sys.stdout.flush()
   if safe_stderr:
      sys.stderr.write(safe_stderr.decode("utf-8", errors="replace")); sys.stderr.flush()
   fixture.guard()
   after = evidence / "schema4-rows-after.sql"
   fixture.dump(READER, secrets[READER], after, rows_only=True)
   write_text(evidence / "schema4-rows-after.sha256", f"{sha256(after)}\n")
   comparison = compare_rows(before, after)
   comparison.update({"probeExit": process.returncode, "runId": stamp, "port": PORT,
                      "result": "PASS" if process.returncode == 0 and comparison["addedCountsMatch"]
                      and comparison["updatedCountsMatch"] and comparison["preexistingRowsPreservedOutsideExpectedUpdates"]
                      else "FAIL"})
   write_json(evidence / "row-comparison.json", comparison)
   if comparison["result"] != "PASS":
      write_json(evidence / "stage-f-outcome.json", {"status": "FAIL", "runId": stamp,
         "possibleWriteStarted": True, "probeExit": process.returncode,
         "rowComparison": (evidence / "row-comparison.json").relative_to(BASE).as_posix()})
      record.update({"status": "FAIL", "failureReason": "Probe or semantic comparison failed",
                     "probeExit": process.returncode,
                     "rowComparison": (evidence / "row-comparison.json").relative_to(BASE).as_posix(),
                     "evidenceSha256": {path.relative_to(evidence).as_posix(): sha256(path)
                        for path in sorted(evidence.rglob("*")) if path.is_file()}})
      save_state(state)
      ACTIVE_ATTEMPT = None
      require(False, f"Native probe or semantic comparison failed; inspect preserved evidence at {evidence}; do not replay.")
   write_json(evidence / "stage-f-outcome.json", {"status": "PASS", "runId": stamp,
      "possibleWriteStarted": True, "probeExit": process.returncode,
      "rowComparison": (evidence / "row-comparison.json").relative_to(BASE).as_posix()})
   record.update({"status": "PASS", "finishedAt": time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()),
                  "probeExit": process.returncode, "evidenceSha256": {
                     path.relative_to(evidence).as_posix(): sha256(path)
                     for path in sorted(evidence.rglob("*")) if path.is_file()}})
   state["steps"]["6"] = record
   save_state(state)
   ACTIVE_ATTEMPT = None
   print(f"PASS: Stage F native evidence preserved at {evidence}.", flush=True)
   if helper_log:
      helper_log.close()
   return 0


if __name__ == "__main__":
   try:
      raise SystemExit(main())
   except Exception as error:
      safe_error = str(error)
      if ACTIVE_ATTEMPT is not None:
         safe_error = redact(safe_error.encode("utf-8", errors="replace"),
                             ACTIVE_ATTEMPT[3]).decode("utf-8", errors="replace")
      preserve_unexpected_postwrite_failure(error)
      print(f"Stage F, Step 6 stopped: {safe_error}", file=sys.stderr, flush=True)
      raise SystemExit(1)

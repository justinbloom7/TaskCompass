#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepare Stage H Linux runtime identity and launch/resume its GUI session.

Native modes are explicitly opt-in and require separate owner approval.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[3]
FIXTURE_ROOT = REPO / "build-phase14-native-resume.H0VIHFwa" / "r"
PORT = 34142
SCHEMA = "taskcompass_phase14_test"
DATADIR = FIXTURE_ROOT / str(PORT) / "data"
READER = "taskcompass_phase14_read"
APP = "taskcompass_phase14_app"
FIXTURE_LABEL = "TaskCompass-Milestone-1.4-Stage-H-port-34142"
EVIDENCE = REPO / "build-phase14-native-resume.H0VIHFwa" / "stage-h"
H11_START_CLOCK_MS = 1797361200000
H11_BOUNDARY_CLOCK_MS = 1797447600000
TABLE_PRIVILEGES = {
   "SchemaMigration": "SELECT",
   "MigrationAttempt": "SELECT",
   "Dataset": "SELECT",
   "Task": "SELECT, INSERT, UPDATE",
   "Pillar": "SELECT, INSERT, UPDATE",
   "Project": "SELECT, INSERT, UPDATE",
   "Objective": "SELECT, INSERT, UPDATE",
   "Context": "SELECT, INSERT, UPDATE",
   "Allocation": "SELECT, INSERT, UPDATE",
   "WorkEntry": "SELECT, INSERT, UPDATE",
   "CommandRecord": "SELECT, INSERT",
   "LocalChange": "SELECT, INSERT",
   "DatasetPlanning": "SELECT, UPDATE",
   "LegacyTaskContext": "SELECT",
   "ApplicationUser": "SELECT",
   "UserPreference": "SELECT, INSERT, UPDATE",
}
GRANTS = tuple(
   f"GRANT {privileges} ON `{SCHEMA}`.`{table}` TO '{APP}'@'127.0.0.1'"
   for table, privileges in TABLE_PRIVILEGES.items()
)
PRE_GRANT_TABLE_PRIVILEGES = {
   table: privileges for table, privileges in TABLE_PRIVILEGES.items()
   if table not in {"LegacyTaskContext", "ApplicationUser", "UserPreference"}
}
PRE_GRANTS = tuple(
   f"GRANT {privileges} ON `{SCHEMA}`.`{table}` TO '{APP}'@'127.0.0.1'"
   for table, privileges in PRE_GRANT_TABLE_PRIVILEGES.items()
)
PRIOR_APP_GRANTS = tuple(
   grant.replace("SELECT, INSERT, UPDATE", "SELECT") if "`UserPreference`" in grant else grant
   for grant in GRANTS
)
SCHEMA4_TABLES = tuple(sorted(table.lower() for table in {
   "SchemaMigration", "Dataset", "Task", "CommandRecord", "LocalChange",
   "MigrationAttempt", "Pillar", "Project", "Objective", "Context",
   "LegacyTaskContext", "WorkEntry", "Allocation", "DatasetPlanning",
   "ApplicationUser", "UserPreference",
}))
SCHEMA_INSPECTION_GRANTS = tuple(
   f"GRANT SELECT ON `{SCHEMA}`.`{table}` TO '{APP}'@'127.0.0.1'"
   for table in ("LegacyTaskContext", "ApplicationUser", "UserPreference")
)


def require(condition: bool, message: str) -> None:
   if not condition:
      raise RuntimeError(message)


def module(name: str, path: Path):
   spec = importlib.util.spec_from_file_location(name, path)
   require(spec is not None and spec.loader is not None, f"Could not load helper: {path}")
   result = importlib.util.module_from_spec(spec)
   spec.loader.exec_module(result)
   return result


def fixture_modules():
   require(sys.platform == "linux" and not os.environ.get("MSYSTEM"),
           "Run Stage H acceptance preparation on native Linux.")
   db = module("stage_h_linux_db", REPO / "scripts/phase13/linux-db-validation.py")
   db.SCHEMA = SCHEMA
   provision = module("stage_h_provision", REPO / "scripts/phase14/ProvisionFixture.py")
   credentials = module("stage_h_credentials", REPO / "scripts/phase14/CredentialStore.py")
   return db, provision, credentials


def saved_grant_text(account: str, privileges: str) -> str:
   return f"GRANT {privileges} ON `{SCHEMA}`.* TO `{account}`@`127.0.0.1`\n"


def validate_fixture(db, target) -> dict:
   marker_path = target.root / "phase14-provisioned.json"
   marker = db.load(marker_path)
   require(marker == {"port": PORT, "schema": SCHEMA, "datadir": str(DATADIR)},
           "Stage H fixture marker differs from the approved port/schema/datadir; preserve it.")
   require(target.data == DATADIR, "Stage H fixture data directory differs; preserve it.")
   identity = target.identify(admin=True)
   require(identity[0] == str(PORT) and Path(identity[1]) == DATADIR
           and identity[4] == "NULL" and identity[5].startswith("10.5.29-MariaDB")
           and set(identity[6].split(",")) == set(db.MODE.split(","))
           and identity[7:] == ["1", "1"],
           "MariaDB server, data directory, schema, version or enforcement settings differ.")
   return {"port": PORT, "schema": SCHEMA, "datadir": str(DATADIR),
           "serverVersion": identity[5], "adminIdentity": identity[3],
           "strictMode": identity[6], "foreignKeyChecks": identity[7],
           "checkConstraintChecks": identity[8]}


def validate_fixture_with_reader(db, target, provision, reader_password: str) -> dict:
   """Verify the approved fixture through TCP, without depending on its admin socket path."""
   marker_path = target.root / "phase14-provisioned.json"
   marker = db.load(marker_path)
   require(marker == {"port": PORT, "schema": SCHEMA, "datadir": str(DATADIR)},
           "Stage H fixture marker differs from the approved port/schema/datadir; preserve it.")
   require(target.data == DATADIR, "Stage H fixture data directory differs; preserve it.")
   identity = target.identify(READER, reader_password)
   require(identity[0] == str(PORT) and Path(identity[1]) == DATADIR
           and Path(identity[2]) == target.socket
           and identity[3:5] == [f"{READER}@127.0.0.1", SCHEMA]
           and identity[5].startswith("10.5.29-MariaDB")
           and set(identity[6].split(",")) == set(db.MODE.split(","))
           and identity[7:] == ["1", "1"],
           "MariaDB server, data directory, schema, version or enforcement settings differ.")
   grants = command_output(target, "SHOW GRANTS;", account=READER, secret=reader_password)
   require(provision.verifyGrants(grants, READER, SCHEMA, "SELECT")
           == saved_grant_text(READER, "SELECT"),
           "Live reader grants differ from the saved fixture record; preserve evidence and stop.")
   return {"port": PORT, "schema": SCHEMA, "datadir": str(DATADIR),
           "serverVersion": identity[5], "runtimeIdentity": identity[3],
           "strictMode": identity[6], "foreignKeyChecks": identity[7],
           "checkConstraintChecks": identity[8], "readerGrantsVerified": True}


def normalize_grant(line: str) -> str:
   line = re.sub(r"(?i)\s+IDENTIFIED\s+BY(?:\s+PASSWORD)?\s+'[^']*'", "", line)
   line = re.sub(r"[`']", "", line)
   return " ".join(line.upper().rstrip("; ").split())


def redact_text(value: str, secret: str) -> str:
   value = value.replace(secret, "<redacted>") if secret else value
   value = re.sub(r"(?i)(password\s*[:=]\s*)[^\s,;]+", r"\1<redacted>", value)
   value = re.sub(r"(?i)(identified\s+by(?:\s+password)?\s+)'[^']*'", r"\1'<redacted>'", value)
   return value


def verify_app_grants(raw: str, *, expected_grants=GRANTS) -> str:
   lines = [line.strip() for line in raw.splitlines() if line.strip()]
   normalized = {normalize_grant(line) for line in lines}
   expected = {normalize_grant("GRANT USAGE ON *.* TO " + APP + "@127.0.0.1"),
               *(normalize_grant(grant) for grant in expected_grants)}
   if normalized != expected or len(lines) != len(expected) or any("GRANT OPTION" in line.upper() for line in lines):
      raise RuntimeError("Runtime account grants differ from the exact Stage H table-level grant set; preserve them.")
   provision = module("stage_h_provision_grants", REPO / "scripts/phase14/ProvisionFixture.py")
   return provision.redactGrantOutput(raw)


def sql_literal(value: str) -> str:
   require("\0" not in value, "Owner-selected database password contains an unsupported NUL character.")
   return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"


def append_event(path: Path, event: str, **fields) -> None:
   with path.open("a", encoding="utf-8", newline="\n") as stream:
      stream.write(json.dumps({"event": event, **fields}, sort_keys=True) + "\n")
      stream.flush()
      os.fsync(stream.fileno())


def read_events(path: Path) -> list[dict]:
   if not path.exists():
      return []
   require(path.is_file() and not path.is_symlink(), "Unsafe Stage H setup journal; preserve it.")
   rows = []
   for line in path.read_text(encoding="utf-8").splitlines():
      try:
         row = json.loads(line)
      except json.JSONDecodeError:
         raise RuntimeError("Stage H setup journal is partial; preserve it and do not replay account operations.") from None
      require(isinstance(row, dict) and isinstance(row.get("event"), str),
              "Stage H setup journal is invalid; preserve it and do not replay account operations.")
      rows.append(row)
   return rows


def account_setup_decision(events: list[dict]) -> str:
   if not events:
      return "START"
   if events[-1].get("event") == "COMPLETE":
      return "COMPLETE"
   if events[-1].get("event") == "PREFLIGHT_COMPLETE":
      return "START"  # Only read-only preflight/backups have completed; no account write was checkpointed.
   raise RuntimeError("Prior account setup is partial or uncertain; do not replay it.")


def has_complete_app_account_checkpoint(events: list[dict]) -> bool:
   return any(event.get("event") == "COMPLETE"
              and event.get("account") == f"{APP}@127.0.0.1" for event in events)


def reader_reset_decision(events: list[dict]) -> str:
   if not events:
      return "START"
   if events[-1].get("event") == "COMPLETE":
      return "COMPLETE"
   raise RuntimeError("Prior reader password reset is partial or uncertain; do not replay it.")


def write_redacted(path: Path, value: str) -> None:
   with path.open("x", encoding="utf-8", newline="\n") as stream:
      stream.write(value.replace("\r\n", "\n").replace("\r", "\n"))


def write_evidence_text(path: Path, value: str, *, encoding="utf-8") -> None:
   """Create a new UTF-8/LF evidence file without Path.write_text version quirks."""
   with path.open("x", encoding=encoding, newline="\n") as stream:
      stream.write(value)


def sha256_file(path: Path) -> str:
   digest = hashlib.sha256()
   with path.open("rb") as stream:
      for chunk in iter(lambda: stream.read(1024 * 1024), b""):
         digest.update(chunk)
   return digest.hexdigest()


def command_output(target, statement: str, *, account="", secret="", admin=False, schema=True) -> str:
   try:
      return target.sql(statement, account, secret, admin=admin, schema=schema, log_error=False)
   except Exception as error:
      # The client can echo statement text, so never surface raw exception/stdout here.
      raise RuntimeError(f"MariaDB operation failed for port {PORT}, account "
                         f"{APP if not admin else 'fixture administrator'}; preserve evidence and stop.") from None


def verify_reader_metadata(target, provision) -> str:
   identity = command_output(target,
      f"SELECT CONCAT(User,'@',Host) FROM mysql.user WHERE User='{READER}' AND Host='127.0.0.1';",
      admin=True, schema=False).strip()
   require(identity == f"{READER}@127.0.0.1",
           "The recorded reader account identity is missing or ambiguous; preserve fixture and stop.")
   raw = command_output(target, f"SHOW GRANTS FOR '{READER}'@'127.0.0.1';",
                        admin=True, schema=False)
   expected = saved_grant_text(READER, "SELECT")
   require(provision.verifyGrants(raw, READER, SCHEMA, "SELECT") == expected,
           "Saved/live reader grants differ; preserve fixture and stop.")
   return provision.redactGrantOutput(raw)


def provision_account(journal: Path, evidence: Path, app_password: str, *, create_user,
                      apply_grant, tables=TABLE_PRIVILEGES):
   """Issue each account DDL once, journaling before and after every statement."""
   require(len(tables) == len(GRANTS), "Stage H table grant plan is incomplete.")
   append_event(journal, "CREATE_USER_STARTED", evidenceDirectory=str(evidence), account=f"{APP}@127.0.0.1")
   create_user(app_password)
   append_event(journal, "CREATE_USER_COMPLETE", evidenceDirectory=str(evidence))
   for index, (table, grant) in enumerate(zip(tables, GRANTS), start=1):
      append_event(journal, "GRANT_STARTED", index=index, table=table)
      apply_grant(grant)
      append_event(journal, "GRANT_COMPLETE", index=index, table=table)


def create_evidence_dir(prefix="account-setup") -> Path:
   ensure_private_evidence_root()
   stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
   path = EVIDENCE / "evidence" / f"{prefix}-{stamp}-{os.getpid()}"
   path.mkdir(mode=0o700, parents=True, exist_ok=False)
   return path


def ensure_private_evidence_root() -> None:
   EVIDENCE.mkdir(mode=0o700, parents=True, exist_ok=True)
   info = EVIDENCE.lstat()
   require(EVIDENCE.is_dir() and not EVIDENCE.is_symlink()
           and info.st_uid == os.getuid() and not info.st_mode & 0o077,
           f"Stage H evidence directory is not private: {EVIDENCE}")


def capture_backups(target, reader_password: str, evidence: Path) -> dict:
   full = evidence / "schema4-before.sql"
   rows = evidence / "schema4-rows-before.sql"
   target.dump(READER, reader_password, full)
   target.dump(READER, reader_password, rows, rows_only=True)
   require(full.stat().st_size > 0 and rows.stat().st_size > 0,
           "Pre-setup fixture backup is empty; no account operation may start.")
   hashes = {}
   for path in (full, rows):
      digest = hashlib.sha256(path.read_bytes()).hexdigest()
      checksum = path.with_suffix(path.suffix + ".sha256")
      with checksum.open("x", encoding="ascii", newline="\n") as stream:
         stream.write(digest + "\n")
      hashes[path.name] = digest
   return hashes


def verify_gui_snapshot(path: Path) -> str:
   checksum = path.with_suffix(path.suffix + ".sha256")
   require(path.is_file() and not path.is_symlink() and checksum.is_file()
           and not checksum.is_symlink(), f"Missing or unsafe GUI snapshot: {path}")
   expected = checksum.read_text(encoding="ascii").strip()
   actual = sha256_file(path)
   require(expected == actual, f"GUI snapshot checksum differs; preserve evidence: {path}")
   return actual


def verify_gui_resume_checkpoint(evidence: Path, events: list[dict]) -> tuple[dict, Path]:
   evidence_root = EVIDENCE / "evidence"
   evidence_info = evidence.lstat() if evidence.exists() else None
   require(evidence.is_absolute() and evidence.is_dir() and not evidence.is_symlink()
           and evidence_info is not None and stat.S_ISDIR(evidence_info.st_mode)
           and evidence_info.st_uid == os.getuid() and not evidence_info.st_mode & 0o077
           and evidence.resolve().parent == evidence_root.resolve(),
           "Resume evidence must be one private Stage H GUI run directory; preserve and stop.")
   evidence_id = str(evidence)
   related = [event for event in events if event.get("evidenceDirectory") == evidence_id]
   starts = [event for event in related if event.get("event") == "GUI_SESSION_STARTED"]
   exits = [event for event in related if event.get("event") == "GUI_SESSION_EXITED"]
   snapshots = [event for event in related if event.get("event") == "GUI_POST_SNAPSHOT_COMPLETE"]
   require(len(starts) == 1 and len(exits) == 1 and exits[0].get("exit") == 0
           and len(snapshots) == 1,
           "Initial GUI session is incomplete or uncertain; do not relaunch it.")
   require(not any(event.get("event", "").startswith("GUI_RESUME_") for event in related),
           "A GUI resume attempt already started; preserve evidence and do not replay it.")
   require(related[-1].get("event") == "GUI_POST_SNAPSHOT_COMPLETE",
           "Initial GUI post-session snapshot is not the latest checkpoint; preserve evidence and stop.")
   backup_hashes = starts[0].get("backupHashes")
   require(isinstance(backup_hashes, dict)
           and backup_hashes.get("schema4-before.sql")
           and backup_hashes.get("schema4-rows-before.sql"),
           "Initial pre-session backup checkpoint is incomplete; preserve evidence and stop.")
   for filename, expected in backup_hashes.items():
      path = evidence / filename
      require(path.is_file() and not path.is_symlink() and sha256_file(path) == expected,
              f"Pre-session backup differs from its checkpoint: {path}")
      require(path.with_suffix(path.suffix + ".sha256").read_text(encoding="ascii").strip() == expected,
              f"Pre-session backup checksum sidecar differs: {path}")
   verify_gui_snapshot(evidence / "schema4-rows-after.sql")
   binary_hash = starts[0].get("appBinarySha256")
   binary_hash_path = evidence / "application-binary.sha256"
   require(isinstance(binary_hash, str) and len(binary_hash) == 64
           and binary_hash_path.is_file() and not binary_hash_path.is_symlink()
           and binary_hash_path.read_text(encoding="ascii").strip() == binary_hash
           and sha256_file(REPO / "build/TaskCompass") == binary_hash,
           "Application build differs from the first GUI session; rebuild/review separately.")
   clock = evidence / "evaluation-clock-ms.txt"
   require(clock.is_file() and not clock.is_symlink()
           and clock.read_text(encoding="ascii").strip() == str(H11_BOUNDARY_CLOCK_MS),
           "H-11 resume requires the preserved clock file at the approved Dec 16 noon boundary.")
   return starts[0], clock


def setup_account(args) -> int:
   db, provision, credential_module = fixture_modules()
   instance_type = db.Instance
   target = instance_type(FIXTURE_ROOT, PORT)
   ensure_private_evidence_root()
   journal = EVIDENCE / "account-setup.jsonl"
   old_events = read_events(journal)
   decision = account_setup_decision(old_events)
   if decision == "COMPLETE":
      print(f"Stage H runtime account checkpoint already complete: {journal}", flush=True)
      return 0

   report = subprocess.run([str(REPO / "scripts/environment-report.sh")], cwd=REPO,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           encoding="utf-8", check=False)
   require(report.returncode == 0, "Environment report failed; no fixture access started.")
   print(report.stdout.rstrip(), flush=True)
   print(f"Stage H account setup: verifying only the recorded isolated port {PORT} fixture.", flush=True)
   target.guard()
   identity = validate_fixture(db, target)
   fixture_label = FIXTURE_LABEL
   store = credential_module.CredentialStore(EVIDENCE / "credential-cache")
   reader_credentials = store.preflight(
      fixture_label, (READER,), lambda account, secret: target.identify(account, secret),
      remember=args.remember_credentials)
   reader_password = reader_credentials[READER]
   expected_reader = saved_grant_text(READER, "SELECT")
   saved_reader = (target.root / f"{READER}-grants.txt").read_text(encoding="utf-8")
   require(saved_reader == expected_reader, "Saved Stage H fixture reader grants differ; preserve fixture.")
   observed_reader = command_output(target, "SHOW GRANTS;", account=READER, secret=reader_password)
   require(provision.verifyGrants(observed_reader, READER, SCHEMA, "SELECT") == expected_reader,
           "Live fixture reader grants differ; preserve fixture and stop.")
   print("Stage H account setup: fixture identity and existing reader grants verified.", flush=True)
   evidence = create_evidence_dir()
   write_evidence_text(evidence / "fixture-identity.json", json.dumps(identity, indent=2) + "\n")
   write_redacted(evidence / "saved-reader-grants.txt", expected_reader)
   write_redacted(evidence / "observed-reader-grants.txt", provision.redactGrantOutput(observed_reader))
   backup_hashes = capture_backups(target, reader_password, evidence)
   print("Stage H account setup: full-schema and row backups captured and hashed.", flush=True)
   append_event(journal, "PREFLIGHT_COMPLETE", evidenceDirectory=str(evidence), port=PORT,
                schema=SCHEMA, datadir=str(DATADIR), backupHashes=backup_hashes)

   user_count = command_output(target,
      f"SELECT COUNT(*) FROM mysql.user WHERE User='{APP}' AND Host='127.0.0.1';",
      admin=True, schema=False).strip()
   require(user_count in {"0", "1"}, "Cannot establish exact runtime-account existence; preserve evidence and stop.")
   if user_count == "1":
      grants = command_output(target, f"SHOW GRANTS FOR '{APP}'@'127.0.0.1';", admin=True, schema=False)
      write_redacted(evidence / "existing-app-grants.txt", provision.redactGrantOutput(grants))
      append_event(journal, "EXISTING_ACCOUNT_STOP", evidenceDirectory=str(evidence),
                   account=f"{APP}@127.0.0.1")
      raise RuntimeError(f"{APP}@127.0.0.1 already exists; no changes made. Redacted grants: "
                         f"{evidence / 'existing-app-grants.txt'}")

   require(sys.stdin.isatty(), "Secure terminal input is required to enter your chosen application password.")
   import getpass
   app_password = getpass.getpass(f"Owner-chosen password for isolated {APP}@127.0.0.1 on port {PORT} (not echoed): ")
   sql = f"CREATE USER '{APP}'@'127.0.0.1' IDENTIFIED BY {sql_literal(app_password)}"
   print("Stage H account setup: dedicated account created; applying exact table grants.", flush=True)
   provision_account(journal, evidence, app_password,
      create_user=lambda _secret: command_output(target, sql, admin=True, schema=False),
      apply_grant=lambda statement: command_output(target, statement, admin=True, schema=False))

   app_identity = target.identify(APP, app_password)
   raw_grants = command_output(target, "SHOW GRANTS;", account=APP, secret=app_password)
   redacted_grants = verify_app_grants(raw_grants)
   write_redacted(evidence / "verified-app-grants.txt", redacted_grants)
   write_evidence_text(evidence / "app-identity.json", json.dumps({
      "port": app_identity[0], "datadir": app_identity[1], "account": app_identity[3],
      "schema": app_identity[4], "version": app_identity[5], "strictMode": app_identity[6],
      "foreignKeyChecks": app_identity[7], "checkConstraintChecks": app_identity[8],
   }, indent=2) + "\n")
   if args.remember_credentials:
      try:
         store._write(fixture_label, APP, app_password)
      except RuntimeError:
         append_event(journal, "PROTECTED_CREDENTIAL_NOT_STORED", fixture=fixture_label,
                      account=f"{APP}@127.0.0.1")
         print("Notice: protected storage was unavailable; account is verified, credential was not saved.", flush=True)
      else:
         append_event(journal, "PROTECTED_CREDENTIAL_STORED", fixture=fixture_label,
                      account=f"{APP}@127.0.0.1")
   append_event(journal, "COMPLETE", evidenceDirectory=str(evidence),
                account=f"{APP}@127.0.0.1", grantsSha256=hashlib.sha256(redacted_grants.encode("utf-8")).hexdigest())
   print(f"PASS: Stage H runtime account and exact grants verified on port {PORT}. Evidence: {evidence}", flush=True)
   return 0


def schema_grant_decision(events: list[dict]) -> str:
   if not events:
      return "START"
   if events[-1].get("event") == "COMPLETE":
      return "COMPLETE"
   raise RuntimeError("Schema-inspection grants are partial or uncertain; preserve evidence and do not replay.")


def add_schema_inspection_grants(args) -> int:
   db, provision, credential_module = fixture_modules()
   ensure_private_evidence_root()
   journal = EVIDENCE / "schema-inspection-grants.jsonl"
   require(not journal.is_symlink(), "Unsafe schema-inspection grant journal; preserve and stop.")
   events = read_events(journal)
   decision = schema_grant_decision(events)
   if decision == "COMPLETE":
      print(f"Stage H schema-inspection grant checkpoint already complete: {journal}", flush=True)
      return 0

   report = subprocess.run([str(REPO / "scripts/environment-report.sh")], cwd=REPO,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           encoding="utf-8", check=False)
   require(report.returncode == 0, "Environment report failed; grant operation did not start.")
   print(report.stdout.rstrip(), flush=True)
   print(f"Stage H grant correction: verifying only the approved port {PORT} fixture.", flush=True)
   target = db.Instance(FIXTURE_ROOT, PORT)
   target.guard()
   identity = validate_fixture(db, target)
   store = credential_module.CredentialStore(EVIDENCE / "credential-cache")
   credentials = store.preflight(
      FIXTURE_LABEL, (APP,), lambda account, secret: target.identify(account, secret),
      remember=False)
   app_password = credentials[APP]
   grants_before = command_output(target, "SHOW GRANTS;", account=APP, secret=app_password)
   redacted_before = verify_app_grants(grants_before, expected_grants=PRE_GRANTS)
   visible_before = command_output(
      target, "SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() ORDER BY TABLE_NAME;",
      account=APP, secret=app_password).splitlines()
   expected_before = sorted(table.lower() for table in PRE_GRANT_TABLE_PRIVILEGES)
   require(sorted(name.lower() for name in visible_before) == expected_before,
           "App-visible table set differs from the exact pre-change grant set; preserve and stop.")

   evidence = create_evidence_dir("schema-inspection-grants")
   write_evidence_text(evidence / "fixture-identity.json", json.dumps(identity, indent=2) + "\n")
   write_redacted(evidence / "app-grants-before.txt", redacted_before)
   write_evidence_text(evidence / "visible-tables-before.txt", "\n".join(visible_before) + "\n")
   write_evidence_text(evidence / "environment-report.stdout", report.stdout)
   append_event(journal, "STARTED", evidenceDirectory=str(evidence), port=PORT, schema=SCHEMA,
                datadir=str(DATADIR), account=f"{APP}@127.0.0.1",
                priorGrantSha256=hashlib.sha256(redacted_before.encode("utf-8")).hexdigest(),
                visibleTablesBefore=visible_before, grants=["LegacyTaskContext", "ApplicationUser", "UserPreference"])

   for index, (table, grant) in enumerate(zip(
         ("LegacyTaskContext", "ApplicationUser", "UserPreference"), SCHEMA_INSPECTION_GRANTS), start=1):
      append_event(journal, "GRANT_STARTED", evidenceDirectory=str(evidence), index=index, table=table)
      command_output(target, grant, admin=True, schema=False)
      append_event(journal, "GRANT_COMPLETE", evidenceDirectory=str(evidence), index=index, table=table)

   grants_after = command_output(target, "SHOW GRANTS;", account=APP, secret=app_password)
   redacted_after = verify_app_grants(grants_after)
   visible_after = command_output(
      target, "SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() ORDER BY TABLE_NAME;",
      account=APP, secret=app_password).splitlines()
   require(sorted(name.lower() for name in visible_after) == list(SCHEMA4_TABLES),
           "App-visible schema table set still differs after grants; preserve and stop.")
   for table in ("LegacyTaskContext", "ApplicationUser", "UserPreference"):
      command_output(target, f"SHOW CREATE TABLE `{table}`;", account=APP, secret=app_password)
   write_redacted(evidence / "app-grants-after.txt", redacted_after)
   write_evidence_text(evidence / "visible-tables-after.txt", "\n".join(visible_after) + "\n")
   append_event(journal, "COMPLETE", evidenceDirectory=str(evidence),
                grantSha256=hashlib.sha256(redacted_after.encode("utf-8")).hexdigest(),
                visibleTablesAfter=visible_after)
   print(f"PASS: three approved SELECT grants verified; all {len(SCHEMA4_TABLES)} schema tables are visible. Evidence: {evidence}",
         flush=True)
   return 0


def add_time_display_preference_grants(args) -> int:
   db, provision, credential_module = fixture_modules()
   ensure_private_evidence_root()
   journal = EVIDENCE / "time-display-preference-grants.jsonl"
   require(not journal.is_symlink(), "Unsafe preference-grant journal; preserve it and stop.")
   events = read_events(journal)
   require(not events, "Preference-grant operation already has a checkpoint; inspect it and do not replay.")

   report = subprocess.run([str(REPO / "scripts/environment-report.sh")], cwd=REPO,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           encoding="utf-8", check=False)
   require(report.returncode == 0, "Environment report failed; grant operation did not start.")
   print(report.stdout.rstrip(), flush=True)
   target = db.Instance(FIXTURE_ROOT, PORT)
   target.guard()
   identity = validate_fixture(db, target)
   target.identify(admin=True)
   store = credential_module.CredentialStore(EVIDENCE / "credential-cache")
   credentials = store.preflight(
      FIXTURE_LABEL, (APP, READER), lambda account, secret: target.identify(account, secret),
      remember=False)
   app_password, reader_password = credentials[APP], credentials[READER]
   reader_identity = validate_fixture_with_reader(db, target, provision, reader_password)
   app_identity = target.identify(APP, app_password)
   raw_before = command_output(target, "SHOW GRANTS;", account=APP, secret=app_password)
   grants_before = verify_app_grants(raw_before, expected_grants=PRIOR_APP_GRANTS)
   before_path = EVIDENCE / "evidence" / "account-setup-20261218T054539Z-304112" / "schema4-rows-after.sql"
   require(before_path.is_file() and not before_path.is_symlink(),
           "The completed GUI session after-snapshot is missing; preserve and stop.")
   require(verify_gui_snapshot(before_path) == hashlib.sha256(before_path.read_bytes()).hexdigest(),
           "The completed GUI session after-snapshot checksum is invalid; preserve and stop.")

   evidence = create_evidence_dir("time-display-preference-grants")
   rows_before = evidence / "schema4-rows-before.sql"
   target.dump(READER, reader_password, rows_before, rows_only=True)
   rows_before_hash = hashlib.sha256(rows_before.read_bytes()).hexdigest()
   write_evidence_text(rows_before.with_suffix(rows_before.suffix + ".sha256"), rows_before_hash + "\n", encoding="ascii")
   write_evidence_text(evidence / "fixture-identity.json", json.dumps(identity, indent=2) + "\n")
   write_evidence_text(evidence / "reader-identity.json", json.dumps(reader_identity, indent=2) + "\n")
   write_redacted(evidence / "app-grants-before.txt", grants_before)
   write_evidence_text(evidence / "environment-report.stdout", report.stdout)
   grant = f"GRANT INSERT, UPDATE ON `{SCHEMA}`.`UserPreference` TO '{APP}'@'127.0.0.1';"
   append_event(journal, "STARTED", evidenceDirectory=str(evidence), port=PORT, schema=SCHEMA,
                datadir=str(DATADIR), account=f"{APP}@127.0.0.1",
                appGrantSha256=hashlib.sha256(grants_before.encode("utf-8")).hexdigest(),
                rowsBeforeSha256=rows_before_hash)

   print("Stage H preference grant: applying only INSERT and UPDATE on UserPreference.", flush=True)
   command_output(target, grant, admin=True, schema=False)
   raw_after = command_output(target, "SHOW GRANTS;", account=APP, secret=app_password)
   grants_after = verify_app_grants(raw_after)
   app_identity_after = target.identify(APP, app_password)
   require(app_identity_after[3:5] == [f"{APP}@127.0.0.1", SCHEMA],
           "Runtime account authentication or schema identity changed after the grant; preserve and stop.")
   write_redacted(evidence / "app-grants-after.txt", grants_after)
   rows_after = evidence / "schema4-rows-after.sql"
   target.dump(READER, reader_password, rows_after, rows_only=True)
   rows_after_hash = hashlib.sha256(rows_after.read_bytes()).hexdigest()
   write_evidence_text(rows_after.with_suffix(rows_after.suffix + ".sha256"), rows_after_hash + "\n", encoding="ascii")
   require(rows_after_hash == rows_before_hash,
           f"Application rows changed during the grant operation; preserve evidence and stop: {evidence}")
   append_event(journal, "COMPLETE", evidenceDirectory=str(evidence), port=PORT,
                account=f"{APP}@127.0.0.1", rowsUnchanged=True,
                runtimeIdentityVerified=True,
                rowsSha256=rows_after_hash,
                grantSha256=hashlib.sha256(grants_after.encode("utf-8")).hexdigest())
   print(f"PASS: only the approved UserPreference INSERT/UPDATE grant was added; app authentication, exact grants and unchanged rows verified. Evidence: {evidence}", flush=True)
   return 0


def reset_reader_password(args) -> int:
   db, provision, credential_module = fixture_modules()
   target = db.Instance(FIXTURE_ROOT, PORT)
   ensure_private_evidence_root()
   journal = EVIDENCE / "reader-password-reset.jsonl"
   events = read_events(journal)
   decision = reader_reset_decision(events)
   if decision == "COMPLETE":
      print(f"Reader password reset already verified; no change made: {journal}", flush=True)
      return 0

   report = subprocess.run([str(REPO / "scripts/environment-report.sh")], cwd=REPO,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           encoding="utf-8", check=False)
   require(report.returncode == 0, "Environment report failed; no fixture access started.")
   print(report.stdout.rstrip(), flush=True)
   print(f"Stage H reader credential reset: verifying only port {PORT}.", flush=True)
   target.guard()
   identity = validate_fixture(db, target)
   saved = (target.root / f"{READER}-grants.txt").read_text(encoding="utf-8")
   expected = saved_grant_text(READER, "SELECT")
   require(saved == expected, "Saved reader grants differ from the reviewed fixture record; stop.")
   observed = verify_reader_metadata(target, provision)
   evidence = create_evidence_dir()
   write_evidence_text(evidence / "fixture-identity.json", json.dumps(identity, indent=2) + "\n")
   write_redacted(evidence / "reader-grants-before.txt", observed)
   write_redacted(evidence / "reader-grants-expected.txt", expected)
   require(sys.stdin.isatty(), "Secure terminal input is required to enter your chosen reader password.")
   import getpass
   password = getpass.getpass(
      f"Owner-chosen replacement password for isolated {READER}@127.0.0.1 on port {PORT} (not echoed): ")
   password_sql = sql_literal(password)
   append_event(journal, "RESET_STARTED", evidenceDirectory=str(evidence), port=PORT,
                schema=SCHEMA, datadir=str(DATADIR), account=f"{READER}@127.0.0.1")
   print("Stage H reader credential reset: changing only the existing account password.", flush=True)
   command_output(target,
      f"ALTER USER '{READER}'@'127.0.0.1' IDENTIFIED BY {password_sql};",
      admin=True, schema=False)
   reader_identity = target.identify(READER, password)
   observed_after = command_output(target, "SHOW GRANTS;", account=READER, secret=password)
   require(provision.verifyGrants(observed_after, READER, SCHEMA, "SELECT") == expected,
           "Reader grants changed during password reset; preserve evidence and stop.")
   write_redacted(evidence / "reader-grants-after.txt",
                  provision.redactGrantOutput(observed_after))
   write_evidence_text(evidence / "reader-identity-after.json", json.dumps({
      "port": reader_identity[0], "datadir": reader_identity[1],
      "account": reader_identity[3], "schema": reader_identity[4],
      "version": reader_identity[5], "strictMode": reader_identity[6],
      "foreignKeyChecks": reader_identity[7], "checkConstraintChecks": reader_identity[8],
   }, indent=2) + "\n")
   if args.remember_credentials:
      store = credential_module.CredentialStore(EVIDENCE / "credential-cache")
      try:
         store._write(FIXTURE_LABEL, READER, password)
      except RuntimeError:
         append_event(journal, "PROTECTED_CREDENTIAL_NOT_STORED", fixture=FIXTURE_LABEL,
                      account=f"{READER}@127.0.0.1")
         print("Notice: password was verified but Secret Service storage failed; no plaintext fallback used.", flush=True)
      else:
         append_event(journal, "PROTECTED_CREDENTIAL_STORED", fixture=FIXTURE_LABEL,
                      account=f"{READER}@127.0.0.1")
   append_event(journal, "COMPLETE", evidenceDirectory=str(evidence),
                account=f"{READER}@127.0.0.1",
                grantsSha256=hashlib.sha256(observed.encode("utf-8")).hexdigest())
   print(f"PASS: reader password changed and authentication/grants verified. Evidence: {evidence}", flush=True)
   return 0


def verify_account_data_preservation(args) -> int:
   db, provision, credential_module = fixture_modules()
   report = subprocess.run([str(REPO / "scripts/environment-report.sh")], cwd=REPO,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           encoding="utf-8", check=False)
   require(report.returncode == 0, "Environment report failed; no fixture access started.")
   print(report.stdout.rstrip(), flush=True)
   events = read_events(EVIDENCE / "account-setup.jsonl")
   complete = next((event for event in reversed(events) if event.get("event") == "COMPLETE"), None)
   require(complete is not None and complete.get("account") == f"{APP}@127.0.0.1",
           "No completed Stage H app-account setup checkpoint is available.")
   evidence = Path(complete.get("evidenceDirectory", ""))
   require(evidence.is_absolute() and evidence.is_dir() and not evidence.is_symlink(),
           "Account setup evidence path is missing or unsafe; preserve it and stop.")
   before = evidence / "schema4-rows-before.sql"
   before_hash_path = before.with_suffix(before.suffix + ".sha256")
   full = evidence / "schema4-before.sql"
   full_hash_path = full.with_suffix(full.suffix + ".sha256")
   require(before.is_file() and before_hash_path.is_file() and full.is_file() and full_hash_path.is_file(),
           "Preserved full-schema/row backup or checksum is missing; preserve evidence and stop.")
   expected_hash = before_hash_path.read_text(encoding="ascii").strip()
   actual_before_hash = sha256_file(before)
   expected_full_hash = full_hash_path.read_text(encoding="ascii").strip()
   actual_full_hash = sha256_file(full)
   require(expected_hash == actual_before_hash and expected_full_hash == actual_full_hash,
           "Pre-setup row backup checksum differs; preserve evidence and stop.")

   target = db.Instance(FIXTURE_ROOT, PORT)
   target.guard()
   fixture_label = FIXTURE_LABEL
   store = credential_module.CredentialStore(EVIDENCE / "credential-cache")
   credentials = store.preflight(
      fixture_label, (READER, APP), lambda account, secret: target.identify(account, secret))
   reader_password, app_password = credentials[READER], credentials[APP]
   identity = validate_fixture_with_reader(db, target, provision, reader_password)
   reader_identity = target.identify(READER, reader_password)
   expected_reader = (target.root / f"{READER}-grants.txt").read_text(encoding="utf-8")
   require(expected_reader == saved_grant_text(READER, "SELECT"),
           "Saved reader grants differ from the reviewed fixture record; stop.")
   app_grants = command_output(target, "SHOW GRANTS;", account=APP, secret=app_password)
   safe_app_grants = verify_app_grants(app_grants)
   app_identity = target.identify(APP, app_password)

   run_id = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"-{os.getpid()}"
   after = evidence / f"schema4-rows-after-account-setup-{run_id}.sql"
   target.dump(READER, reader_password, after, rows_only=True)
   after_hash = sha256_file(after)
   with after.with_suffix(after.suffix + ".sha256").open("x", encoding="ascii", newline="\n") as stream:
      stream.write(after_hash + "\n")
   report = {
      "result": "PASS" if after_hash == expected_hash else "FAIL",
      "mode": "READ_ONLY_ACCOUNT_DATA_PRESERVATION",
      "port": PORT,
      "schema": SCHEMA,
      "datadir": str(DATADIR),
      "readerIdentity": reader_identity[3],
      "appIdentity": app_identity[3],
      "readerGrantsVerified": True,
      "appGrantsSha256": hashlib.sha256(safe_app_grants.encode("utf-8")).hexdigest(),
      "preSetupRowsSha256": expected_hash,
      "postSetupRowsSha256": after_hash,
      "preSetupFullSchemaSha256": expected_full_hash,
      "preexistingApplicationRowsUnchanged": after_hash == expected_hash,
      "beforeBackup": before.name,
      "afterSnapshot": after.name,
      "fixtureIdentity": identity,
   }
   report_path = evidence / f"account-data-preservation-{run_id}.json"
   write_evidence_text(report_path, json.dumps(report, indent=2) + "\n")
   require(after_hash == expected_hash,
           f"Application row snapshot differs from the pre-setup backup; preserve both snapshots: {evidence}")
   print(f"PASS: app account authentication/grants and application-row preservation verified read-only. Evidence: {report_path}", flush=True)
   return 0


def launch_gui(args) -> int:
   db, provision, credential_module = fixture_modules()
   journal = EVIDENCE / "account-setup.jsonl"
   events = read_events(journal)
   require(has_complete_app_account_checkpoint(events),
           "Stage H runtime account setup has no complete verified checkpoint.")
   print(f"Stage H GUI setup: verifying isolated runtime on port {PORT} before launch.", flush=True)
   target = db.Instance(FIXTURE_ROOT, PORT)
   target.guard()
   identity = validate_fixture(db, target)
   fixture_label = FIXTURE_LABEL
   store = credential_module.CredentialStore(EVIDENCE / "credential-cache")
   credentials = store.preflight(
      fixture_label, (APP, READER), lambda account, secret: target.identify(account, secret),
      remember=args.remember_credentials)
   app_password = credentials[APP]
   reader_password = credentials[READER]
   app_identity = target.identify(APP, app_password)
   raw_grants = command_output(target, "SHOW GRANTS;", account=APP, secret=app_password)
   redacted_grants = verify_app_grants(raw_grants)
   reader_grants = command_output(target, "SHOW GRANTS;", account=READER, secret=reader_password)
   expected_reader = (target.root / f"{READER}-grants.txt").read_text(encoding="utf-8")
   require(provision.verifyGrants(reader_grants, READER, SCHEMA, "SELECT") == expected_reader,
           "Reader grants differ from the fixture record; preserve it and stop.")

   report = subprocess.run([str(REPO / "scripts/environment-report.sh")], cwd=REPO,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", check=False)
   require(report.returncode == 0, "Environment report failed; no GUI session started.")
   build = subprocess.run(["cmake", "--build", "build", "--parallel", "2", "--target", "TaskCompass"],
                          cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          encoding="utf-8", check=False)
   require(build.returncode == 0, f"Stage H application build failed; no GUI session started (exit {build.returncode}).")
   executable = REPO / "build/TaskCompass"
   app_binary_hash = sha256_file(executable)
   evidence = create_evidence_dir()
   backup_hashes = capture_backups(target, reader_password, evidence)
   print("Stage H GUI setup: pre-session backups captured; preparing one application session.", flush=True)
   write_evidence_text(evidence / "fixture-identity.json", json.dumps(identity, indent=2) + "\n")
   write_redacted(evidence / "verified-app-grants.txt", redacted_grants)
   write_evidence_text(evidence / "environment-report.stdout", report.stdout)
   write_evidence_text(evidence / "build.log", build.stdout)
   write_evidence_text(evidence / "application-binary.sha256", app_binary_hash + "\n", encoding="ascii")

   clock = evidence / "evaluation-clock-ms.txt"
   with clock.open("x", encoding="ascii", newline="\n") as stream:
      stream.write(f"{H11_START_CLOCK_MS}\n")  # 2026-12-15 12:00 America/Denver.
   append_event(journal, "GUI_SESSION_STARTED", evidenceDirectory=str(evidence),
                backupHashes=backup_hashes, port=PORT, appBinarySha256=app_binary_hash,
                initialClockMilliseconds=H11_START_CLOCK_MS)
   print(f"Stage H evaluation clock: {clock}", flush=True)
   print(f"At H-11, advance to Dec 16 noon Denver with: printf '%s\\n' '{H11_BOUNDARY_CLOCK_MS}' > '{clock}'",
         flush=True)
   environment = {key: value for key, value in os.environ.items()
                  if not key.startswith(("TASKCOMPASS_", "MYSQL_", "MARIADB_"))}
   environment.update({
      "TASKCOMPASS_DB_HOST": "127.0.0.1", "TASKCOMPASS_DB_PORT": str(PORT),
      "TASKCOMPASS_DB_NAME": SCHEMA, "TASKCOMPASS_DB_USER": APP,
      "TASKCOMPASS_DB_PASSWORD": app_password, "TASKCOMPASS_DB_ISOLATED": "1",
   })
   result = subprocess.run([str(executable), "--evaluation-clock-file", str(clock)], cwd=REPO,
                           env=environment, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           encoding="utf-8", check=False)
   append_event(journal, "GUI_SESSION_EXITED", evidenceDirectory=str(evidence), exit=result.returncode)
   safe_stdout = redact_text(result.stdout, app_password)
   safe_stderr = redact_text(result.stderr, app_password)
   write_evidence_text(evidence / "application.stdout", safe_stdout)
   write_evidence_text(evidence / "application.stderr", safe_stderr)
   append_event(journal, "GUI_POST_SNAPSHOT_STARTED", evidenceDirectory=str(evidence))
   after_rows = evidence / "schema4-rows-after.sql"
   target.dump(READER, reader_password, after_rows, rows_only=True)
   after_hash = hashlib.sha256(after_rows.read_bytes()).hexdigest()
   with after_rows.with_suffix(after_rows.suffix + ".sha256").open("x", encoding="ascii", newline="\n") as stream:
      stream.write(after_hash + "\n")
   append_event(journal, "GUI_POST_SNAPSHOT_COMPLETE", evidenceDirectory=str(evidence),
                afterRowsSha256=after_hash)
   print(f"Stage H GUI session exited {result.returncode}. Preserve fixture and evidence: {evidence}", flush=True)
   return result.returncode


def resume_gui(args) -> int:
   db, provision, credential_module = fixture_modules()
   ensure_private_evidence_root()
   journal = EVIDENCE / "account-setup.jsonl"
   events = read_events(journal)
   require(has_complete_app_account_checkpoint(events),
           "Stage H runtime-account setup has no complete verified checkpoint.")
   evidence = Path(args.resume_gui)
   start_record, clock = verify_gui_resume_checkpoint(evidence, events)
   print(f"Stage H H-11 resume: verifying the same isolated runtime on port {PORT}.", flush=True)
   target = db.Instance(FIXTURE_ROOT, PORT)
   target.guard()
   identity = validate_fixture(db, target)
   store = credential_module.CredentialStore(EVIDENCE / "credential-cache")
   credentials = store.preflight(
      FIXTURE_LABEL, (APP, READER), lambda account, secret: target.identify(account, secret),
      remember=args.remember_credentials)
   app_password, reader_password = credentials[APP], credentials[READER]
   app_identity = target.identify(APP, app_password)
   app_grants = verify_app_grants(command_output(target, "SHOW GRANTS;", account=APP, secret=app_password))
   reader_grants = command_output(target, "SHOW GRANTS;", account=READER, secret=reader_password)
   expected_reader = (target.root / f"{READER}-grants.txt").read_text(encoding="utf-8")
   require(provision.verifyGrants(reader_grants, READER, SCHEMA, "SELECT") == expected_reader,
           "Reader grants differ from the fixture record; preserve it and stop.")
   report = subprocess.run([str(REPO / "scripts/environment-report.sh")], cwd=REPO,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           encoding="utf-8", check=False)
   require(report.returncode == 0, "Environment report failed; H-11 resume did not start.")
   before_resume = evidence / "schema4-rows-before-resume.sql"
   target.dump(READER, reader_password, before_resume, rows_only=True)
   before_hash = sha256_file(before_resume)
   with before_resume.with_suffix(before_resume.suffix + ".sha256").open(
         "x", encoding="ascii", newline="\n") as stream:
      stream.write(before_hash + "\n")
   binary_hash = sha256_file(REPO / "build/TaskCompass")
   require(binary_hash == start_record["appBinarySha256"],
           "Application binary changed since the first session; preserve evidence and stop.")
   write_evidence_text(evidence / "resume-fixture-identity.json", json.dumps(identity, indent=2) + "\n")
   write_redacted(evidence / "resume-verified-app-grants.txt", app_grants)
   write_evidence_text(evidence / "resume-environment-report.stdout", report.stdout)
   append_event(journal, "GUI_RESUME_STARTED", evidenceDirectory=str(evidence),
                clockMilliseconds=H11_BOUNDARY_CLOCK_MS, beforeResumeRowsSha256=before_hash,
                appBinarySha256=binary_hash)
   print("Stage H H-11 resume: launching the same build with the preserved Dec 16 clock.", flush=True)
   environment = {key: value for key, value in os.environ.items()
                  if not key.startswith(("TASKCOMPASS_", "MYSQL_", "MARIADB_"))}
   environment.update({
      "TASKCOMPASS_DB_HOST": "127.0.0.1", "TASKCOMPASS_DB_PORT": str(PORT),
      "TASKCOMPASS_DB_NAME": SCHEMA, "TASKCOMPASS_DB_USER": APP,
      "TASKCOMPASS_DB_PASSWORD": app_password, "TASKCOMPASS_DB_ISOLATED": "1",
   })
   result = subprocess.run([str(REPO / "build/TaskCompass"), "--evaluation-clock-file", str(clock)],
                           cwd=REPO, env=environment, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, encoding="utf-8", check=False)
   append_event(journal, "GUI_RESUME_EXITED", evidenceDirectory=str(evidence), exit=result.returncode)
   write_evidence_text(evidence / "resume-application.stdout", redact_text(result.stdout, app_password))
   write_evidence_text(evidence / "resume-application.stderr", redact_text(result.stderr, app_password))
   append_event(journal, "GUI_RESUME_POST_SNAPSHOT_STARTED", evidenceDirectory=str(evidence))
   after_resume = evidence / "schema4-rows-after-resume.sql"
   target.dump(READER, reader_password, after_resume, rows_only=True)
   after_hash = sha256_file(after_resume)
   with after_resume.with_suffix(after_resume.suffix + ".sha256").open(
         "x", encoding="ascii", newline="\n") as stream:
      stream.write(after_hash + "\n")
   append_event(journal, "GUI_RESUME_POST_SNAPSHOT_COMPLETE", evidenceDirectory=str(evidence),
                beforeResumeRowsSha256=before_hash, afterResumeRowsSha256=after_hash)
   print(f"Stage H H-11 resume exited {result.returncode}. Preserve fixture and evidence: {evidence}", flush=True)
   return result.returncode


def main() -> int:
   parser = argparse.ArgumentParser(description=__doc__)
   mode = parser.add_mutually_exclusive_group(required=True)
   mode.add_argument("--offline-plan", action="store_true")
   mode.add_argument("--execute-account-setup", action="store_true")
   mode.add_argument("--add-schema-inspection-select-grants", action="store_true")
   mode.add_argument("--add-time-display-preference-write-grants", action="store_true")
   mode.add_argument("--reset-reader-password", action="store_true")
   mode.add_argument("--verify-account-data-preservation", action="store_true")
   mode.add_argument("--launch-gui", action="store_true")
   mode.add_argument("--resume-gui", metavar="EVIDENCE_DIRECTORY")
   parser.add_argument("--remember-credentials", action="store_true",
                       help="After successful authentication, save owner-entered credentials to Linux Secret Service.")
   args = parser.parse_args()
   try:
      if args.offline_plan:
         print(f"Milestone 1.4, Stage H: isolated account target {APP}@127.0.0.1, "
               f"127.0.0.1:{PORT}/{SCHEMA}, datadir {DATADIR}.", flush=True)
         for grant in GRANTS:
            print(grant + ";")
         return 0
      if args.execute_account_setup:
         return setup_account(args)
      if args.add_schema_inspection_select_grants:
         return add_schema_inspection_grants(args)
      if args.add_time_display_preference_write_grants:
         return add_time_display_preference_grants(args)
      if args.reset_reader_password:
         return reset_reader_password(args)
      if args.verify_account_data_preservation:
         return verify_account_data_preservation(args)
      if args.resume_gui:
         return resume_gui(args)
      return launch_gui(args)
   except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
      print(f"Stage H acceptance stopped: {error}", file=sys.stderr, flush=True)
      return 1


if __name__ == "__main__":
   raise SystemExit(main())

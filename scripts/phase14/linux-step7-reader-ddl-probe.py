#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run only the approved Linux Milestone 1.4 Stage C Step 7 reader DDL probe."""

import hashlib
import getpass
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO / "build-phase14-native-resume.H0VIHFwa"
FIXTURES = ROOT / "r"
PORT = 34152
SCHEMA = "taskcompass_phase14_test"
READER = "taskcompass_phase14_read"
STATEMENT = b"CREATE TABLE ReaderDdlDenied (id INT);\n"
BASELINE = ROOT / "07-evidence" / "schema4-after-probes-rows.sql"
IDENTITY = FIXTURES / str(PORT) / f"{READER}-identity.json"
GRANTS = FIXTURES / str(PORT) / f"{READER}-grants.txt"
MARKER = FIXTURES / str(PORT) / "phase14-provisioned.json"
EVIDENCE = None
EVIDENCE_CREATED = False


def load(name, path):
   spec = importlib.util.spec_from_file_location(name, path)
   module = importlib.util.module_from_spec(spec)
   spec.loader.exec_module(module)
   return module


def write(name, value):
   path = EVIDENCE / name
   with path.open("xb") as stream:
      stream.write(value.encode("utf-8") if isinstance(value, str) else value)
   return path


def sha256(path):
   return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
   if not condition:
      raise RuntimeError(message)


def admin_dump(instance, destination, clientEnv):
   options = ["--single-transaction", "--skip-lock-tables", "--skip-add-locks",
              "--skip-disable-keys", "--skip-add-drop-table", "--skip-triggers",
              "--order-by-primary", "--hex-blob", "--skip-dump-date",
              "--no-create-info", "--skip-comments", "--skip-extended-insert"]
   with destination.open("xb") as stream:
      subprocess.run(instance.args("", admin=True, binary="dump") + options + [SCHEMA],
                     stdout=stream, check=True, env=clientEnv)


def reset_reader_password(instance, provision, expectedGrant, clientEnv):
   adminIdentity = instance.identify(admin=True)
   require(adminIdentity[0] == str(PORT), "Admin connection reached a different port; stop.")
   generalLog = instance.sql("SELECT @@global.general_log;", admin=True, schema=False).strip()
   require(generalLog == "0", "MariaDB general_log is enabled; refusing to send a password-bearing statement.")
   grants = instance.sql(
      f"SHOW GRANTS FOR '{READER}'@'127.0.0.1';", admin=True, schema=False)
   require(provision.verifyGrants(grants, READER, SCHEMA, "SELECT") == expectedGrant,
           "Reader grants differ from the reviewed SELECT-only grant; refusing password reset.")
   beforeCatalog = instance.sql(
      "SELECT COUNT(*) FROM information_schema.TABLES "
      "WHERE TABLE_SCHEMA='taskcompass_phase14_test' AND TABLE_NAME='ReaderDdlDenied';",
      admin=True, schema=False).strip()
   require(beforeCatalog == "0", "ReaderDdlDenied already exists; refusing password reset and probe.")
   beforeRows = EVIDENCE / "rows-before-password-reset.sql"
   admin_dump(instance, beforeRows, clientEnv)
   require(sha256(beforeRows) == sha256(BASELINE),
           "Admin row dump differs from sealed baseline; refusing password reset and probe.")

   require(sys.stdin.isatty(),
           "Run from an interactive terminal so the new reader password can be entered without echo.")
   secret = getpass.getpass(f"New password for isolated {READER}@127.0.0.1 (not saved): ")
   require(secret and "\0" not in secret, "Enter a nonempty password without NUL.")
   sqlSecret = secret.replace("\\", "\\\\").replace("'", "\\'")
   instance.sql(f"ALTER USER '{READER}'@'127.0.0.1' IDENTIFIED BY '{sqlSecret}';",
                admin=True, schema=False, log_error=False)
   grantsAfter = instance.sql(
      f"SHOW GRANTS FOR '{READER}'@'127.0.0.1';", admin=True, schema=False)
   require(provision.verifyGrants(grantsAfter, READER, SCHEMA, "SELECT") == expectedGrant,
           "Reader grants changed during password reset; stop and preserve evidence.")
   write("reader-password-reset.txt",
         "Password reset for the isolated reader account; secret intentionally not recorded.\n")
   return secret


def main():
   global EVIDENCE, EVIDENCE_CREATED

   require(sys.argv[1:] == ["--owner-approved-reader-password-reset"],
           "This historical probe changes the isolated reader password before testing. "
           "Re-run only with --owner-approved-reader-password-reset after explicit owner authorization.")
   require(sys.platform == "linux", "Run this command in native Linux Python.")
   require(ROOT.is_dir() and not ROOT.is_symlink(), f"Missing or unsafe approved fixture root: {ROOT}")
   require(FIXTURES.is_dir() and not FIXTURES.is_symlink(), f"Missing or unsafe fixture directory: {FIXTURES}")
   require(BASELINE.is_file() and not BASELINE.is_symlink(), f"Missing sealed row baseline: {BASELINE}")

   db = load("phase13_linux_db_validation", REPO / "scripts/phase13/linux-db-validation.py")
   provision = load("phase14_fixture_provision", REPO / "scripts/phase14/ProvisionFixture.py")
   db.SCHEMA = SCHEMA

   instance = db.Instance(FIXTURES, PORT)
   db.private_directory(instance.root)
   db.private_directory(instance.data)
   require(db.load(MARKER) == {"port": PORT, "schema": SCHEMA, "datadir": str(instance.data)},
           "Fixture marker does not match the approved port, schema and datadir; preserve state.")
   expectedIdentity = db.load(IDENTITY)
   expectedGrant = GRANTS.read_text(encoding="utf-8")
   require(expectedIdentity[0] == str(PORT)
           and Path(expectedIdentity[1]) == instance.data
           and Path(expectedIdentity[2]) == instance.socket
           and expectedIdentity[3:5] == [f"{READER}@127.0.0.1", SCHEMA]
           and expectedIdentity[5].startswith("10.5.29-MariaDB")
           and set(expectedIdentity[6].split(",")) == set(db.MODE.split(","))
           and expectedIdentity[7:] == ["1", "1"],
           "Saved reader identity differs from the reviewed fixture identity; preserve state.")
   require(expectedGrant == f"GRANT SELECT ON `{SCHEMA}`.* TO `{READER}`@`127.0.0.1`\n",
           "Saved reader grant is not the reviewed SELECT-only grant; preserve state.")

   timestamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
   EVIDENCE = ROOT / "07-evidence" / f"reader-ddl-denial-{timestamp}-{os.getpid()}"
   EVIDENCE.mkdir(mode=0o700, exist_ok=False)
   EVIDENCE_CREATED = True
   db.private_directory(EVIDENCE)
   write("probe.sql", STATEMENT)
   write("baseline.sha256", f"{sha256(BASELINE)}  {BASELINE.name}\n")
   write("fixture-marker.json", json.dumps(db.load(MARKER), indent=2) + "\n")
   write("saved-reader-identity.json", json.dumps(expectedIdentity, indent=2) + "\n")
   write("saved-reader-grants.txt", expectedGrant)

   print("Milestone 1.4, Stage C, Step 7: checking the isolated reader DDL denial on port 34152.",
         flush=True)
   instance.guard()
   secret = reset_reader_password(instance, provision, expectedGrant, db.CLIENT_ENV)
   observedIdentity = instance.identify(READER, secret)
   require(observedIdentity == expectedIdentity,
           "Authenticated reader identity differs from its saved marker; stop and preserve evidence.")
   write("observed-reader-identity.json", json.dumps(observedIdentity, indent=2) + "\n")

   grantOutput = instance.sql("SHOW GRANTS;", READER, secret)
   normalizedGrant = provision.verifyGrants(grantOutput, READER, SCHEMA, "SELECT")
   require(normalizedGrant == expectedGrant,
           "Authenticated reader grants differ from the saved SELECT-only grant; stop and preserve evidence.")
   write("observed-reader-grants.txt", provision.redactGrantOutput(grantOutput))

   beforeCatalog = instance.sql(
      "SELECT COUNT(*) FROM information_schema.TABLES "
      "WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='ReaderDdlDenied';", READER, secret).strip()
   require(beforeCatalog == "0", "ReaderDdlDenied already exists before the probe; preserve state and stop.")
   write("table-absent-before.txt", beforeCatalog + "\n")

   beforeRows = EVIDENCE / "rows-before.sql"
   instance.dump(READER, secret, beforeRows, rows_only=True)
   require(sha256(beforeRows) == sha256(BASELINE),
           "Current fixture rows differ from the sealed pre-probe baseline; preserve state and stop.")

   result = subprocess.run(
      instance.args(READER) + ["--batch", "--raw", "--skip-column-names", "--binary-mode",
                               "--default-character-set=utf8mb4", SCHEMA],
      input=STATEMENT,
      stdout=subprocess.PIPE,
      stderr=subprocess.PIPE,
      env=db.CLIENT_ENV | {"MYSQL_PWD": secret},
      check=False)
   write("probe.stdout", result.stdout)
   write("probe.stderr", result.stderr)
   write("probe.exit", f"{result.returncode}\n")
   require(result.returncode != 0, "Reader CREATE TABLE succeeded unexpectedly; preserve the table and stop.")
   stderr = result.stderr.decode("utf-8", errors="replace")
   require(re.search(r"ERROR (1142|1044) \(", stderr) is not None,
           f"Reader DDL failed for an unexpected reason; preserve state. See {EVIDENCE / 'probe.stderr'}.")

   afterCatalog = instance.sql(
      "SELECT COUNT(*) FROM information_schema.TABLES "
      "WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='ReaderDdlDenied';", READER, secret).strip()
   write("table-absent-after.txt", afterCatalog + "\n")
   require(afterCatalog == "0", "ReaderDdlDenied exists after the denial; preserve state and stop.")

   afterRows = EVIDENCE / "rows-after.sql"
   instance.dump(READER, secret, afterRows, rows_only=True)
   require(sha256(afterRows) == sha256(beforeRows) == sha256(BASELINE),
           "Logical rows changed across the denied DDL probe; preserve evidence and stop.")
   summary = {
      "result": "PASS",
      "milestone": "1.4",
      "stage": "C",
      "step": 7,
      "port": PORT,
      "schema": SCHEMA,
      "account": f"{READER}@127.0.0.1",
      "mariadbError": re.search(r"ERROR (1142|1044) \(", stderr).group(1),
      "tableAbsentBeforeAndAfter": True,
      "rowBaselineSha256": sha256(BASELINE),
      "rowStateUnchanged": True,
   }
   write("summary.json", json.dumps(summary, indent=2) + "\n")
   print(f"PASS: reader DDL denied; table absent and rows unchanged. Evidence: {EVIDENCE}", flush=True)


if __name__ == "__main__":
   try:
      main()
   except (EOFError, OSError, RuntimeError, subprocess.SubprocessError, ValueError) as error:
      message = f"STOP: {error}"
      if EVIDENCE_CREATED and EVIDENCE is not None:
         try:
            info = EVIDENCE.lstat()
            require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid()
                    and not info.st_mode & 0o077,
                    "Evidence directory became unsafe; do not write to it.")
            write("stop.txt", message + "\n")
            message += f" Evidence preserved at {EVIDENCE}."
         except OSError:
            message += f" Evidence directory: {EVIDENCE}."
      sys.exit(message)

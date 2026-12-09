#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Reset only the existing isolated Stage D probe migrator password on port 34152."""

from __future__ import annotations

import getpass
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time


REPO = Path(__file__).resolve().parents[2]
FIXTURE_ROOT = REPO / "build-phase14-native-resume.H0VIHFwa" / "r"
PORT = 34152
SCHEMA = "taskcompass_phase14_test"
ACCOUNT = "taskcompass_phase14_migrate"
EVIDENCE: Path | None = None


def require(condition: bool, message: str) -> None:
   if not condition:
      raise RuntimeError(message)


def loadAdapter():
   path = REPO / "scripts" / "phase13" / "linux-db-validation.py"
   spec = importlib.util.spec_from_file_location("phase14_migrator_password_reset", path)
   require(spec is not None and spec.loader is not None, "Cannot load the shared Linux database adapter.")
   adapter = importlib.util.module_from_spec(spec)
   spec.loader.exec_module(adapter)
   adapter.SCHEMA = SCHEMA
   return adapter


def main() -> int:
   global EVIDENCE
   require(sys.argv[1:] == ["--owner-approved-reset"],
           "This helper changes an isolated account password. Re-run only with "
           "--owner-approved-reset after explicit owner authorization for this account and fixture.")
   require(sys.platform == "linux" and not os.environ.get("MSYSTEM"),
           "Run this helper from native Linux, not Windows or MSYS2.")
   require(FIXTURE_ROOT.is_dir() and not FIXTURE_ROOT.is_symlink(),
           f"Approved existing fixture root is missing or unsafe: {FIXTURE_ROOT}")
   db = loadAdapter()
   instance = db.Instance(FIXTURE_ROOT.resolve(strict=True), PORT)
   marker = db.load(instance.root / "phase14-provisioned.json")
   expectedMarker = {"port": PORT, "schema": SCHEMA, "datadir": str(instance.data)}
   require(marker == expectedMarker, "Fixture marker mismatch; no account change made.")
   expectedIdentity = db.load(instance.root / f"{ACCOUNT}-identity.json")
   expectedGrant = (instance.root / f"{ACCOUNT}-grants.txt").read_text(encoding="utf-8")
   expectedGrantLine = (f"GRANT SELECT, INSERT, UPDATE, CREATE, DROP, INDEX, ALTER ON `{SCHEMA}`.* "
                        f"TO `{ACCOUNT}`@`127.0.0.1`\n")
   require(expectedGrant == expectedGrantLine,
           "Saved scoped grant differs from the approved fixture; no account change made.")
   require(expectedIdentity[0] == str(PORT)
           and Path(expectedIdentity[1]) == instance.data
           and Path(expectedIdentity[2]) == instance.socket
           and expectedIdentity[3:5] == [f"{ACCOUNT}@127.0.0.1", SCHEMA]
           and expectedIdentity[5].startswith("10.5.29-MariaDB")
           and set(expectedIdentity[6].split(",")) == set(db.MODE.split(","))
           and expectedIdentity[7:] == ["1", "1"],
           "Saved account identity differs from the approved fixture; no account change made.")

   evidenceRoot = REPO / "build-phase14-native-resume.H0VIHFwa" / "step-d-evidence"
   evidenceRoot.mkdir(mode=0o700, exist_ok=True)
   prior = sorted(evidenceRoot.glob("migrator-password-reset-*/reset-status.txt"))
   unresolved = [path for path in prior if path.read_text(encoding="utf-8").strip()
                 != "prepared; reset not yet attempted"]
   require(not unresolved,
           "A prior password-reset SQL attempt is recorded. Inspect its evidence; do not repeat automatically.")
   stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
   EVIDENCE = evidenceRoot / f"migrator-password-reset-{stamp}-{os.getpid()}"
   EVIDENCE.mkdir(mode=0o700, exist_ok=False)
   db.private_directory(EVIDENCE)
   (EVIDENCE / "fixture-marker.json").write_text(json.dumps(marker, indent=2) + "\n", encoding="utf-8")
   (EVIDENCE / "saved-account-identity.json").write_text(json.dumps(expectedIdentity, indent=2) + "\n", encoding="utf-8")
   (EVIDENCE / "saved-scoped-grant.txt").write_text(expectedGrant, encoding="utf-8")
   (EVIDENCE / "reset-status.txt").write_text("prepared; reset not yet attempted\n", encoding="utf-8")

   print("Milestone 1.4, Stage D, Step 4: password-only reset for the existing isolated migrator on port 34152.",
         flush=True)
   instance.guard()
   adminIdentity = instance.identify(admin=True)
   require(Path(adminIdentity[1]) == instance.data and Path(adminIdentity[2]) == instance.socket,
           "Administrative socket identity differs from fixture marker; no account change made.")
   grantRows = instance.sql(f"SHOW GRANTS FOR `{ACCOUNT}`@`127.0.0.1`", admin=True, schema=False).splitlines()
   scoped = [row for row in grantRows if f" ON `{SCHEMA}`.* " in row]
   globalRows = [row for row in grantRows if " ON *.* " in row]
   require(scoped == [expectedGrant.rstrip("\n")]
           and len(globalRows) == 1 and globalRows[0].startswith("GRANT USAGE ON *.* TO "),
           "Current grants differ from the saved least-privilege state; no account change made.")
   (EVIDENCE / "pre-reset-admin-identity.json").write_text(
      json.dumps(adminIdentity, indent=2) + "\n", encoding="utf-8")
   (EVIDENCE / "pre-reset-scoped-grant.txt").write_text(expectedGrant, encoding="utf-8")

   password = getpass.getpass(f"New password for isolated {ACCOUNT}@127.0.0.1 (not saved): ")
   confirmation = getpass.getpass("Confirm new password (not saved): ")
   require(password and "\0" not in password, "Password must be nonempty and contain no NUL; no account change made.")
   require(password == confirmation, "Passwords did not match; no account change made.")
   escaped = password.replace("\\", "\\\\").replace("'", "\\'")
   (EVIDENCE / "reset-status.txt").write_text("password change submitted; verify outcome before retry\n", encoding="utf-8")
   instance.sql(f"ALTER USER `{ACCOUNT}`@`127.0.0.1` IDENTIFIED BY '{escaped}';",
                admin=True, schema=False, log_error=False)

   postGrants = instance.sql(f"SHOW GRANTS FOR `{ACCOUNT}`@`127.0.0.1`", admin=True, schema=False).splitlines()
   postScoped = [row for row in postGrants if f" ON `{SCHEMA}`.* " in row]
   postGlobal = [row for row in postGrants if " ON *.* " in row]
   require(postScoped == [expectedGrant.rstrip("\n")]
           and len(postGlobal) == 1 and postGlobal[0].startswith("GRANT USAGE ON *.* TO "),
           "Post-reset grants differ; stop and preserve evidence without another reset.")
   observedIdentity = instance.identify(ACCOUNT, password)
   require(observedIdentity == expectedIdentity,
           "New password did not authenticate to the saved fixture identity; do not reset again.")
   (EVIDENCE / "post-reset-account-identity.json").write_text(
      json.dumps(observedIdentity, indent=2) + "\n", encoding="utf-8")
   (EVIDENCE / "post-reset-scoped-grant.txt").write_text(expectedGrant, encoding="utf-8")
   (EVIDENCE / "reset-status.txt").write_text("verified; password changed and grants unchanged\n", encoding="utf-8")
   summary = {
      "result": "PASS", "port": PORT, "schema": SCHEMA,
      "account": f"{ACCOUNT}@127.0.0.1", "passwordSaved": False,
      "existingScopedGrantPreserved": True,
      "evidenceDirectory": str(EVIDENCE),
   }
   (EVIDENCE / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
   print(f"PASS: password reset; existing grants unchanged. Evidence: {EVIDENCE}", flush=True)
   return 0


if __name__ == "__main__":
   try:
      raise SystemExit(main())
   except (EOFError, OSError, RuntimeError, subprocess.SubprocessError, ValueError) as error:
      print(f"STOP: {error}", file=sys.stderr)
      if EVIDENCE is not None:
         print(f"Preserve evidence: {EVIDENCE}", file=sys.stderr)
      raise SystemExit(1)

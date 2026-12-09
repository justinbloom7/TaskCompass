#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run the single approved native Linux Milestone 1.4 Stage D Step 4 probe."""

from __future__ import annotations

import collections
import getpass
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
FIXTURE_ROOT = REPO / "build-phase14-native-resume.H0VIHFwa" / "r"
PORT = 34152
SCHEMA = "taskcompass_phase14_test"
MIGRATOR = "taskcompass_phase14_migrate"
PROBE = REPO / "build" / "TaskCompassPhase14AllocationProbe"
SEALED_ROWS = REPO / "build-phase14-native-resume.H0VIHFwa" / "07-evidence" / "schema4-after-probes-rows.sql"
ADDED_TABLES = {"Task": 1, "Allocation": 1, "CommandRecord": 1, "LocalChange": 1}
EVIDENCE: Path | None = None


def require(condition: bool, message: str) -> None:
   if not condition:
      raise RuntimeError(message)


def sha256(path: Path) -> str:
   return hashlib.sha256(path.read_bytes()).hexdigest()


def write_text(path: Path, value: str) -> None:
   with path.open("w", encoding="utf-8", newline="\n") as stream:
      stream.write(value)


def load_linux_adapter():
   path = REPO / "scripts" / "phase13" / "linux-db-validation.py"
   spec = importlib.util.spec_from_file_location("phase14_allocation_linux_adapter", path)
   require(spec is not None and spec.loader is not None, "Cannot load shared Linux database adapter.")
   adapter = importlib.util.module_from_spec(spec)
   spec.loader.exec_module(adapter)
   adapter.SCHEMA = SCHEMA
   return adapter


def loadProvisionHelper():
   path = REPO / "scripts" / "phase14" / "ProvisionFixture.py"
   spec = importlib.util.spec_from_file_location("phase14_allocation_provision", path)
   require(spec is not None and spec.loader is not None, "Cannot load the grant verification helper.")
   helper = importlib.util.module_from_spec(spec)
   spec.loader.exec_module(helper)
   return helper


def insert_rows(path: Path) -> collections.Counter[tuple[str, bytes]]:
   rows: collections.Counter[tuple[str, bytes]] = collections.Counter()
   for line in path.read_bytes().splitlines():
      match = re.match(rb"INSERT INTO `([^`]+)` VALUES ", line)
      if match:
         rows[(match.group(1).decode("ascii"), line)] += 1
   return rows


def main() -> int:
   global EVIDENCE
   require(sys.platform == "linux" and not os.environ.get("MSYSTEM"),
           "Run this helper from native Linux, not Windows or MSYS2.")
   require(FIXTURE_ROOT.is_dir() and not FIXTURE_ROOT.is_symlink(),
           f"Approved existing fixture root is missing or unsafe: {FIXTURE_ROOT}")
   require(PROBE.is_file() and os.access(PROBE, os.X_OK),
           f"Build the approved probe first: {PROBE}")
   require(SEALED_ROWS.is_file() and not SEALED_ROWS.is_symlink(),
           f"Sealed pre-probe row baseline is missing: {SEALED_ROWS}")

   db = load_linux_adapter()
   fixture_root = FIXTURE_ROOT.resolve(strict=True)
   instance = db.Instance(fixture_root, PORT)
   expected_marker = {"port": PORT, "schema": SCHEMA, "datadir": str(instance.data)}
   marker = db.load(instance.root / "phase14-provisioned.json")
   require(marker == expected_marker, "Saved fixture marker differs; preserve state and stop.")
   expected_identity = db.load(instance.root / f"{MIGRATOR}-identity.json")
   expected_grant = (instance.root / f"{MIGRATOR}-grants.txt").read_text(encoding="utf-8")
   require(expected_identity[0] == str(PORT)
           and Path(expected_identity[1]) == instance.data
           and Path(expected_identity[2]) == instance.socket
           and expected_identity[3:5] == [f"{MIGRATOR}@127.0.0.1", SCHEMA]
           and expected_identity[5].startswith("10.5.29-MariaDB")
           and set(expected_identity[6].split(",")) == set(db.MODE.split(","))
           and expected_identity[7:] == ["1", "1"],
           "Saved migrator identity differs from the approved fixture; preserve state and stop.")
   exact_grant = (f"GRANT SELECT, INSERT, UPDATE, CREATE, DROP, INDEX, ALTER ON `{SCHEMA}`.* "
                  f"TO `{MIGRATOR}`@`127.0.0.1`\n")
   require(expected_grant == exact_grant,
           "Saved migrator grant differs from the approved fixture; preserve state and stop.")

   print("Milestone 1.4, Stage D, Step 4: one additive schema 4 adapter probe on isolated port 34152.",
         flush=True)
   instance.guard()
   secret = getpass.getpass(f"Password for isolated {MIGRATOR}@127.0.0.1 on port {PORT}: ")
   require(secret and "\0" not in secret, "Enter a nonempty fixture password without NUL.")
   observed_identity = instance.identify(MIGRATOR, secret)
   require(observed_identity == expected_identity,
           "Live server/account identity differs from saved identity; preserve evidence and stop.")

   evidence_root = REPO / "build-phase14-native-resume.H0VIHFwa" / "step-d-evidence"
   evidence_root.mkdir(mode=0o700, exist_ok=True)
   stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
   EVIDENCE = evidence_root / f"allocation-probe-{stamp}-{os.getpid()}"
   EVIDENCE.mkdir(mode=0o700, exist_ok=False)
   db.private_directory(EVIDENCE)
   write_text(EVIDENCE / "fixture-marker.json", json.dumps(expected_marker, indent=2) + "\n")
   write_text(EVIDENCE / "saved-migrator-identity.json", json.dumps(expected_identity, indent=2) + "\n")
   write_text(EVIDENCE / "saved-migrator-grants.txt", expected_grant)
   write_text(EVIDENCE / "observed-migrator-identity.json", json.dumps(observed_identity, indent=2) + "\n")
   grant_output = instance.sql("SHOW GRANTS;", MIGRATOR, secret)
   provision = loadProvisionHelper()
   verified_grant = provision.verifyGrants(
      grant_output, MIGRATOR, SCHEMA, "SELECT, INSERT, UPDATE, CREATE, DROP, INDEX, ALTER")
   write_text(EVIDENCE / "observed-migrator-grants.txt", provision.redactGrantOutput(grant_output))
   require(verified_grant == expected_grant,
           "Live migrator scoped grants differ from saved grants; preserve evidence and stop.")

   before = EVIDENCE / "rows-before.sql"
   instance.dump(MIGRATOR, secret, before, rows_only=True)
   require(sha256(before) == sha256(SEALED_ROWS),
           "Current rows differ from the sealed pre-probe baseline; no write was attempted.")
   write_text(EVIDENCE / "row-baseline-sha256.txt",
              f"before={sha256(before)}\nsealed={sha256(SEALED_ROWS)}\n")

   environment = os.environ.copy()
   environment.update({
      "TASKCOMPASS_PHASE14_TEST_DB_ISOLATED": "1",
      "TASKCOMPASS_PHASE14_TEST_DB_HOST": "127.0.0.1",
      "TASKCOMPASS_PHASE14_TEST_DB_PORT": str(PORT),
      "TASKCOMPASS_PHASE14_TEST_DB_NAME": SCHEMA,
      "TASKCOMPASS_PHASE14_TEST_DB_USER": MIGRATOR,
      "TASKCOMPASS_PHASE14_TEST_DB_PASSWORD": secret,
      "TASKCOMPASS_PHASE14_EXPECTED_PORT": str(PORT),
      "TASKCOMPASS_PHASE14_EXPECTED_DATADIR": str(instance.data),
   })
   result = subprocess.run([str(PROBE)], cwd=REPO, env=environment,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
   (EVIDENCE / "probe.stdout").write_bytes(result.stdout)
   (EVIDENCE / "probe.stderr").write_bytes(result.stderr)
   write_text(EVIDENCE / "probe.exit", f"{result.returncode}\n")

   # Read-only post-run inspection; never retry the write, even after failure.
   require(instance.identify(MIGRATOR, secret) == expected_identity,
           "Post-run fixture identity changed; preserve evidence and stop.")
   after = EVIDENCE / "rows-after.sql"
   instance.dump(MIGRATOR, secret, after, rows_only=True)
   before_rows = insert_rows(before)
   after_rows = insert_rows(after)
   unchanged = all(after_rows[row] >= count for row, count in before_rows.items())
   deltas = collections.Counter()
   for (table, _), count in (after_rows - before_rows).items():
      deltas[table] += count
   expected_deltas = collections.Counter(ADDED_TABLES) if result.returncode == 0 else collections.Counter()
   exact_additions = deltas == expected_deltas
   passed = result.returncode == 0 and unchanged and exact_additions
   write_text(EVIDENCE / "row-comparison.txt",
              f"before_sha256={sha256(before)}\nafter_sha256={sha256(after)}\n"
              f"preexisting_rows_preserved={unchanged}\nactual_added_rows={dict(sorted(deltas.items()))}\n"
              f"expected_added_rows={dict(sorted(expected_deltas.items()))}\n")
   summary = {
      "result": "PASS" if passed else "FAIL",
      "milestone": "1.4", "stage": "D", "step": 4,
      "port": PORT, "schema": SCHEMA, "probeExit": result.returncode,
      "preexistingRowsPreserved": unchanged, "actualAddedRows": dict(sorted(deltas.items())),
      "expectedAddedRows": dict(sorted(expected_deltas.items())),
      "evidenceDirectory": str(EVIDENCE),
   }
   write_text(EVIDENCE / "summary.json", json.dumps(summary, indent=2) + "\n")
   sys.stdout.write(result.stdout.decode("utf-8", errors="replace"))
   if result.stderr:
      sys.stderr.write(result.stderr.decode("utf-8", errors="replace"))
   print(json.dumps(summary, indent=2))
   if not passed:
      print("STOP: do not replay or clean up; inspect and preserve the fixture and evidence.", file=sys.stderr)
      return 1
   return 0


if __name__ == "__main__":
   try:
      raise SystemExit(main())
   except (EOFError, OSError, RuntimeError, subprocess.SubprocessError, ValueError) as error:
      print(f"STOP: {error}", file=sys.stderr)
      if EVIDENCE is not None:
         print(f"Preserve evidence: {EVIDENCE}", file=sys.stderr)
      raise SystemExit(1)

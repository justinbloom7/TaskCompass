#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Checkpointed native Windows offline validation for Milestone 1.4 Stage E."""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BASE = REPO / "build-phase14-native-windows" / "stage-e"
STATE = BASE / "results.json"
STEPS = {
   1: ("Build application and focused test binaries", "build"),
   2: ("Task and calendar contracts", "task"),
   3: ("Allocation lifecycle and rescheduling", "allocation"),
   4: ("Daily work, completion and reopening", "work"),
   5: ("Workspace persistence and schema codecs", "storage"),
   6: ("Credential and Windows package offline checks", "offline"),
   7: ("Native schema 4 fixture validation", "native"),
}


def require(condition: bool, message: str) -> None:
   if not condition:
      raise RuntimeError(message)


def sha256(path: Path) -> str:
   digest = hashlib.sha256()
   with path.open("rb") as stream:
      for block in iter(lambda: stream.read(1024 * 1024), b""):
         digest.update(block)
   return digest.hexdigest()


def redact_output(value: bytes, secrets) -> bytes:
   """Redact owner-selected credential bytes before output/evidence handling."""
   output = value if isinstance(value, bytes) else str(value).encode("utf-8")
   for secret in secrets:
      if secret:
         encoded = secret if isinstance(secret, bytes) else str(secret).encode("utf-8")
         output = output.replace(encoded, b"<redacted>")
   return output


def load_state() -> dict:
   if not STATE.exists():
      return {"milestone": "1.4", "stage": "E", "steps": {}}
   require(STATE.is_file() and not STATE.is_symlink(), f"Unsafe Stage E checkpoint file: {STATE}")
   value = json.loads(STATE.read_text(encoding="utf-8"))
   require(value.get("milestone") == "1.4" and value.get("stage") == "E"
           and isinstance(value.get("steps"), dict), "Stage E checkpoint identity is invalid; preserve it.")
   return value


def save_state(state: dict) -> None:
   require(not BASE.is_symlink(), f"Stage E state directory is a link; preserve it: {BASE}")
   BASE.mkdir(parents=True, exist_ok=True)
   temporary = STATE.with_name(STATE.name + ".new")
   require(not temporary.exists() and not temporary.is_symlink(),
           f"Interrupted checkpoint update exists; preserve it: {temporary}")
   with temporary.open("x", encoding="utf-8", newline="\n") as stream:
      json.dump(state, stream, indent=2, sort_keys=True)
      stream.write("\n")
   temporary.replace(STATE)


def verified_checkpoint(number: int, state: dict) -> Path:
   record = state["steps"].get(str(number), {})
   require(record.get("status") == "PASS", f"Step {number} is not a PASS checkpoint.")
   relative = Path(record.get("evidenceDirectory", ""))
   require(not relative.is_absolute() and not relative.drive and relative.parts
           and ".." not in relative.parts, f"Step {number} evidence path is unsafe.")
   evidence = BASE / relative
   require(evidence.is_dir() and not evidence.is_symlink(),
           f"Step {number} PASS evidence is missing or unsafe; preserve checkpoint.")
   hashes = {}
   for path in sorted(evidence.rglob("*")):
      require(not path.is_symlink(), f"Step {number} evidence contains a link; preserve checkpoint.")
      if path.is_file():
         hashes[path.relative_to(evidence).as_posix()] = sha256(path)
   require(hashes == record.get("evidenceSha256"),
           f"Step {number} PASS evidence changed; preserve checkpoint.")
   return evidence


def windows_fixture_preflight(rehearsal=None, state=None, evidence=None):
   """Reuse the accepted Stage C Windows fixture and protected credentials."""
   if rehearsal is None:
      spec = __import__("importlib.util", fromlist=["spec_from_file_location"])
      module_spec = spec.spec_from_file_location("phase14_stage_e_windows", HERE / "WindowsExecution.py")
      require(module_spec is not None and module_spec.loader is not None,
              "Shared Windows fixture readiness adapter is unavailable.")
      module = spec.module_from_spec(module_spec)
      module_spec.loader.exec_module(module)
      rehearsal = module.WindowsRehearsal()
   if state is None:
      state = json.loads((REPO / "build-phase14-native-windows" / "results.json").read_text(encoding="utf-8"))
   rehearsal.state = state
   require(all(rehearsal.status(step).get("status") == "PASS" for step in range(1, 9)),
           "Stage C Steps 1–8 are not all PASS; preserve checkpoints and stop before database access.")
   for step in range(1, 9):
      rehearsal.checkpoint_path(step)
   rehearsal.setup_adapter()
   # Stage E owns its own diagnostics and must not append to the accepted
   # Stage C command ledger.
   rehearsal.adapter.COMMAND_RECORDER = None
   if evidence is not None:
      rehearsal.adapter.DIAGNOSTIC_ROOT = evidence
   try:
      rehearsal.load_secrets()
   except Exception:
      raise RuntimeError("Could not retrieve the existing protected credentials for "
                         "taskcompass_phase14_migrate and taskcompass_phase14_read on "
                         "isolated fixture port 34142; no credentials were changed.") from None
   try:
      writer = rehearsal.fixture(34142, "taskcompass_phase14_migrate")
   except Exception as error:
      raise RuntimeError(f"Credential/identity preflight failed for "
                         f"taskcompass_phase14_migrate on isolated fixture port 34142: {error}") from None
   try:
      reader = rehearsal.fixture(34142, "taskcompass_phase14_read")
   except Exception as error:
      raise RuntimeError(f"Credential/identity preflight failed for "
                         f"taskcompass_phase14_read on isolated fixture port 34142: {error}") from None
   return rehearsal, writer, reader


def inserted_rows(path: Path):
   rows = collections.Counter()
   for line in path.read_bytes().splitlines():
      match = re.match(rb"INSERT INTO `([^`]+)` VALUES ", line)
      if match:
         rows[(match.group(1).decode("ascii"), line)] += 1
   return rows


def run_probe_with_progress(probe: Path, evidence: Path, environment: dict) -> subprocess.CompletedProcess:
   progress_path = evidence / "lifecycle-progress.log"
   with progress_path.open("x", encoding="utf-8", newline="\n"):
      pass
   environment["TASKCOMPASS_PHASE14_STAGE_E_PROGRESS_FILE"] = str(progress_path)
   process = subprocess.Popen([str(probe)], cwd=REPO, env=environment,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
   stdout_chunks = []
   stderr_chunks = []
   def drain(stream, chunks):
      while True:
         block = stream.read(65536)
         if not block:
            return
         chunks.append(block)
   readers = [threading.Thread(target=drain, args=(process.stdout, stdout_chunks), daemon=True),
              threading.Thread(target=drain, args=(process.stderr, stderr_chunks), daemon=True)]
   for reader_thread in readers:
      reader_thread.start()
   offset = 0
   while process.poll() is None:
      data = progress_path.read_bytes()
      if len(data) > offset:
         for line in data[offset:].decode("utf-8", errors="replace").splitlines():
            print(f"Lifecycle: {line}", flush=True)
         offset = len(data)
      time.sleep(0.15)
   process.wait()
   for reader_thread in readers:
      reader_thread.join()
   stdout = b"".join(stdout_chunks)
   stderr = b"".join(stderr_chunks)
   data = progress_path.read_bytes()
   if len(data) > offset:
      for line in data[offset:].decode("utf-8", errors="replace").splitlines():
         print(f"Lifecycle: {line}", flush=True)
   return subprocess.CompletedProcess([str(probe)], process.returncode, stdout, stderr)


def run_native_step(number: int, *, verbose: bool, state: dict, old: dict | None,
                    verified_no_write_retry: bool = False):
   if old is None:
      prior_attempts = []
   else:
      safe_prewrite_failure = old.get("status") == "FAIL" and old.get("possibleWriteStarted") is False
      safe_inspected_failure = verified_no_write_retry and old.get("status") == "FAIL" \
         and old.get("possibleWriteStarted") is True
      require(safe_prewrite_failure or safe_inspected_failure,
              "Step 7 has a prior RUNNING or possibly written attempt. Inspect its evidence with "
              "--inspect-native; do not replay the lifecycle probe.")
      prior_attempts = list(old.get("priorAttempts", [])) + [old]
   stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"-{os.getpid()}"
   evidence_root = BASE / "evidence"
   require(not BASE.is_symlink() and not evidence_root.is_symlink(),
           "Stage E state/evidence directory is a link; preserve it and stop.")
   evidence_root.mkdir(parents=True, exist_ok=True)
   evidence = evidence_root / f"07-{stamp}"
   evidence.mkdir(exist_ok=False)
   with (evidence / "operation-plan.json").open("x", encoding="utf-8", newline="\n") as stream:
      json.dump({"attemptId": stamp, "operationId": stamp, "continuation": "fresh",
                 "expectedAddedRows": {"Task": 2, "Allocation": 6, "WorkEntry": 2,
                                        "CommandRecord": 16, "LocalChange": 16},
                 "port": 34142, "schema": "taskcompass_phase14_test"},
                stream, indent=2, sort_keys=True)
      stream.write("\n")
   rehearsal = writer = reader = None
   secrets = ()
   probe_exit = None
   try:
      print("Stage E, Step 7: building the current lifecycle probe before database access.", flush=True)
      build = REPO / "build-phase14-native-windows" / "build"
      build_result = subprocess.run(
         ["cmake", "--build", str(build), "--parallel", "2", "--target",
          "TaskCompassPhase14LifecycleProbe"], cwd=REPO, env=os.environ.copy(),
         stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
      (evidence / "probe-build.stdout").write_bytes(build_result.stdout)
      (evidence / "probe-build.stderr").write_bytes(build_result.stderr)
      with (evidence / "probe-build.exit").open("w", encoding="ascii", newline="\n") as stream:
         stream.write(f"{build_result.returncode}\n")
      require(build_result.returncode == 0,
              f"Current lifecycle probe build failed with exit {build_result.returncode}; "
              f"preserve build diagnostics at {evidence}.")
      print("Stage E, Step 7: current lifecycle probe build passed.", flush=True)
      rehearsal, writer, reader = windows_fixture_preflight(evidence=evidence)
      rehearsal.adapter.DIAGNOSTIC_SECRETS = rehearsal.secret_values()
      secrets = rehearsal.secret_values()
      rehearsal.adapter.private(evidence)
      marker = rehearsal.db.load(reader.root / "phase14-provisioned.json")
      full_backup = evidence / "schema4-before.sql"
      row_backup = evidence / "schema4-rows-before.sql"
      reader.dump("taskcompass_phase14_read", rehearsal.fixturePassword, full_backup)
      reader.dump("taskcompass_phase14_read", rehearsal.fixturePassword, row_backup, rows_only=True)
      require(full_backup.is_file() and full_backup.stat().st_size > 0
              and row_backup.is_file() and row_backup.stat().st_size > 0,
              "Schema or row backup is empty; do not start the lifecycle probe.")
      with (evidence / "schema4-before.sha256").open("x", encoding="ascii", newline="\n") as stream:
         stream.write(sha256(full_backup) + "\n")
      with (evidence / "schema4-rows-before.sha256").open("x", encoding="ascii", newline="\n") as stream:
         stream.write(sha256(row_backup) + "\n")
      before_rows = inserted_rows(row_backup)
      require(before_rows, "Row-only backup contains no rows; do not start the lifecycle probe.")

      # All authentication, identity, grant and backup checks have passed. From
      # this durable checkpoint onward, the probe might write and cannot replay.
      state["steps"]["7"] = {"status": "RUNNING", "startedAt": stamp,
                              "runId": stamp, "possibleWriteStarted": True,
                              "evidenceDirectory": evidence.relative_to(BASE).as_posix(),
                              "fullBackupSha256": sha256(full_backup),
                              "rowBackupSha256": sha256(row_backup),
                              "priorAttempts": prior_attempts}
      save_state(state)

      probe = build / "TaskCompassPhase14LifecycleProbe.exe"
      require(probe.is_file() and not probe.is_symlink(), f"Stage E lifecycle probe is missing: {probe}")
      environment = rehearsal.db.CLIENT_ENV.copy()
      environment.update({
         "TASKCOMPASS_PHASE14_TEST_DB_ISOLATED": "1",
         "TASKCOMPASS_PHASE14_TEST_DB_HOST": "127.0.0.1",
         "TASKCOMPASS_PHASE14_TEST_DB_PORT": "34142",
         "TASKCOMPASS_PHASE14_TEST_DB_NAME": "taskcompass_phase14_test",
         "TASKCOMPASS_PHASE14_TEST_DB_USER": "taskcompass_phase14_migrate",
         "TASKCOMPASS_PHASE14_TEST_DB_PASSWORD": rehearsal.fixturePassword,
         "TASKCOMPASS_PHASE14_EXPECTED_PORT": "34142",
         "TASKCOMPASS_PHASE14_EXPECTED_DATADIR": str(reader.data),
         "TASKCOMPASS_PHASE14_EXPECTED_SERVER_PREFIX": marker["serverVersion"],
         "TASKCOMPASS_PHASE14_STAGE_E_RUN_ID": stamp,
      })
      print("Stage E, Step 7: running the additive schema 4 lifecycle probe on verified port 34142.",
            flush=True)
      result = run_probe_with_progress(probe, evidence, environment)
      probe_exit = result.returncode
      safe_stdout = redact_output(result.stdout, secrets)
      safe_stderr = redact_output(result.stderr, secrets)
      (evidence / "probe.stdout").write_bytes(safe_stdout)
      (evidence / "probe.stderr").write_bytes(safe_stderr)
      with (evidence / "probe.exit").open("w", encoding="ascii", newline="\n") as stream:
         stream.write(f"{probe_exit}\n")
      if verbose or probe_exit:
         sys.stdout.write(safe_stdout.decode("utf-8", errors="replace"))
         sys.stderr.write(safe_stderr.decode("utf-8", errors="replace"))

      # Always do read-only identity and row inspection after the single write
      # attempt. Never replay or clean up a partially applied operation.
      rehearsal.fixture(34142, "taskcompass_phase14_read")
      after_rows_path = evidence / "schema4-rows-after.sql"
      reader.dump("taskcompass_phase14_read", rehearsal.fixturePassword, after_rows_path, rows_only=True)
      after_rows = inserted_rows(after_rows_path)
      preserved = all(after_rows[row] >= amount for row, amount in before_rows.items())
      delta = collections.Counter()
      for (table, _row), amount in (after_rows - before_rows).items():
         delta[table] += amount
      expected = collections.Counter({"Task": 2, "Allocation": 6, "WorkEntry": 2,
                                      "CommandRecord": 16, "LocalChange": 16})
      summary = {"result": "PASS" if probe_exit == 0 and preserved and delta == expected else "FAIL",
                 "milestone": "1.4", "stage": "E", "step": 7, "port": 34142,
                 "runId": stamp, "probeExit": probe_exit, "preexistingRowsPreserved": preserved,
                 "actualAddedRows": dict(sorted(delta.items())),
                 "expectedAddedRows": dict(sorted(expected.items())),
                 "evidenceDirectory": evidence.relative_to(BASE).as_posix()}
      with (evidence / "row-comparison.json").open("x", encoding="utf-8", newline="\n") as stream:
         json.dump(summary, stream, indent=2, sort_keys=True)
         stream.write("\n")
      require(summary["result"] == "PASS",
              "Stage E probe exit, preexisting-row preservation or exact added-row counts differ; "
              "preserve fixture and evidence; do not replay or clean up.")
      hashes = {path.relative_to(evidence).as_posix(): sha256(path)
                for path in sorted(evidence.rglob("*")) if path.is_file()}
      state = load_state()
      state["steps"]["7"] = {"status": "PASS", "startedAt": stamp,
                              "finishedAt": time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()),
                              "runId": stamp, "evidenceDirectory": evidence.relative_to(BASE).as_posix(),
                              "evidenceSha256": hashes, "priorAttempts": []}
      save_state(state)
      print(f"PASS: Stage E schema 4 lifecycle probe; evidence {evidence}.", flush=True)
   except BaseException as error:
      state = load_state()
      record = state["steps"].get("7", {})
      current_attempt = record.get("runId") == stamp
      record.update({"status": "FAIL", "reason": str(error), "probeExit": probe_exit,
                     "possibleWriteStarted": bool(current_attempt and record.get("possibleWriteStarted")),
                     "startedAt": stamp, "runId": stamp,
                     "evidenceDirectory": evidence.relative_to(BASE).as_posix(),
                     "priorAttempts": prior_attempts})
      state["steps"]["7"] = record
      save_state(state)
      raise


def inspect_native_step(*, state: dict, prior: dict):
   """Read-only continuation after a failed or interrupted native attempt."""
   require(prior.get("status") in ("RUNNING", "FAIL"),
           "Inspection is only available for a preserved RUNNING/FAIL Step 7 attempt.")
   require(prior.get("possibleWriteStarted") is True,
           "The recorded failure occurred before any write was possible; use the safe preflight retry.")
   relative = Path(prior.get("evidenceDirectory", ""))
   require(not relative.is_absolute() and not relative.drive and relative.parts
           and ".." not in relative.parts, "Prior Step 7 evidence path is unsafe; preserve it.")
   prior_evidence = BASE / relative
   require(prior_evidence.is_dir() and not prior_evidence.is_symlink(),
           "Prior Step 7 evidence is missing or unsafe; preserve checkpoint.")
   before = prior_evidence / "schema4-rows-before.sql"
   require(before.is_file() and not before.is_symlink(),
           "The pre-write row backup is missing; cannot perform safe inspection.")
   require(prior.get("rowBackupSha256") == sha256(before),
           "The recorded pre-write row backup checksum differs; cannot inspect safely.")
   stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"-{os.getpid()}"
   inspection_root = BASE / "evidence"
   require(not inspection_root.is_symlink(), "Stage E evidence directory is unsafe; preserve it.")
   inspection_root.mkdir(parents=True, exist_ok=True)
   evidence = inspection_root / f"07-inspection-{stamp}"
   evidence.mkdir(exist_ok=False)
   rehearsal, _writer, reader = windows_fixture_preflight(evidence=evidence)
   rehearsal.adapter.private(evidence)
   rehearsal.adapter.DIAGNOSTIC_SECRETS = rehearsal.secret_values()
   after = evidence / "schema4-rows-current.sql"
   reader.dump("taskcompass_phase14_read", rehearsal.fixturePassword, after, rows_only=True)
   prior_rows = inserted_rows(before)
   current_rows = inserted_rows(after)
   preserved = all(current_rows[row] >= count for row, count in prior_rows.items())
   delta = collections.Counter()
   for (table, _row), count in (current_rows - prior_rows).items():
      delta[table] += count
   expected = collections.Counter({"Task": 2, "Allocation": 6, "WorkEntry": 2,
                                   "CommandRecord": 16, "LocalChange": 16})
   report = {"mode": "READ_ONLY_INSPECTION", "checkpointStatusUnchanged": prior.get("status"),
             "port": 34142, "preexistingRowsPreserved": preserved,
             "observedAddedRows": dict(sorted(delta.items())),
             "expectedCompleteProbeAdditions": dict(sorted(expected.items())),
             "evidenceDirectory": evidence.relative_to(BASE).as_posix(),
             "interpretation": "Inspection does not mark Step 7 PASS or authorize replay/cleanup."}
   with (evidence / "inspection.json").open("x", encoding="utf-8", newline="\n") as stream:
      json.dump(report, stream, indent=2, sort_keys=True)
      stream.write("\n")
   with (evidence / "inspection.sha256").open("x", encoding="ascii", newline="\n") as stream:
      stream.write(f"{sha256(after)}  {after.name}\n")
      stream.write(f"{sha256(evidence / 'inspection.json')}  inspection.json\n")
   print("Stage E, Step 7: inspection-only row comparison complete; checkpoint unchanged.", flush=True)
   print(json.dumps(report, indent=2, sort_keys=True), flush=True)


def verify_no_write_inspection(prior: dict) -> None:
   """Allow a fresh probe only after the exact failed attempt was inspected unchanged."""
   require(prior.get("status") == "FAIL" and prior.get("possibleWriteStarted") is True
           and prior.get("runId") == "20261211T020910Z-200"
           and prior.get("evidenceDirectory") == "evidence/07-20261211T020910Z-200"
           and prior.get("probeExit") == 1
           and prior.get("reason") == "module 'phase13_db' has no attribute 'redact_output'",
           "Retry is limited to the preserved Windows evidence-redaction failure.")
   relative = Path(prior.get("evidenceDirectory", ""))
   require(not relative.is_absolute() and not relative.drive and relative.parts
           and ".." not in relative.parts, "Failed Step 7 evidence path is unsafe.")
   failed = BASE / relative
   require(failed.is_dir() and not failed.is_symlink(), "Failed Step 7 evidence is missing or unsafe.")
   before = failed / "schema4-rows-before.sql"
   full = failed / "schema4-before.sql"
   progress = failed / "lifecycle-progress.log"
   require(before.is_file() and not before.is_symlink() and full.is_file() and not full.is_symlink()
           and progress.is_file() and not progress.is_symlink(),
           "Failed probe backup or progress evidence is missing/unsafe; preserve it and stop.")
   require(sha256(before) == prior.get("rowBackupSha256")
           and sha256(full) == prior.get("fullBackupSha256"),
           "Failed probe backup checksums differ from the checkpoint; preserve it and stop.")
   # C++ writes the progress marker in native text mode: LF on Linux and CRLF
   # on Windows. Accept either producer-defined representation without
   # normalizing or rewriting the sealed evidence.
   require(progress.read_bytes() in {
              b"injected transaction rollback: begin\n",
              b"injected transaction rollback: begin\r\n",
           }, "Failed probe progress marker is not the expected pre-write boundary; preserve it and stop.")
   require(not (failed / "probe.stdout").exists() and not (failed / "probe.stderr").exists()
           and not (failed / "schema4-rows-after.sql").exists(),
           "Failed probe contains post-write output; preserve it and stop.")
   inspection_roots = sorted((BASE / "evidence").glob("07-inspection-*"),
                             key=lambda path: path.name, reverse=True)
   require(inspection_roots, "No preserved read-only Step 7 inspection exists.")
   inspection = inspection_roots[0]
   require(inspection.name == "07-inspection-20261211T051604Z-14964"
           and inspection.is_dir() and not inspection.is_symlink(),
           "Inspection evidence path is not the preserved owner inspection.")
   report_path = inspection / "inspection.json"
   rows_path = inspection / "schema4-rows-current.sql"
   checksum_path = inspection / "inspection.sha256"
   require(report_path.is_file() and not report_path.is_symlink()
           and rows_path.is_file() and not rows_path.is_symlink()
           and checksum_path.is_file() and not checksum_path.is_symlink(),
           "Read-only inspection evidence is incomplete.")
   report = json.loads(report_path.read_text(encoding="utf-8"))
   require(report.get("mode") == "READ_ONLY_INSPECTION"
           and report.get("checkpointStatusUnchanged") == "FAIL"
           and report.get("port") == 34142 and report.get("preexistingRowsPreserved") is True
           and report.get("observedAddedRows") == {}
           and report.get("evidenceDirectory") == inspection.relative_to(BASE).as_posix(),
           "Inspection does not prove an unchanged isolated fixture.")
   checksum_lines = checksum_path.read_text(encoding="ascii").splitlines()
   expected_checksums = [f"{sha256(rows_path)}  {rows_path.name}",
                         f"{sha256(report_path)}  inspection.json"]
   # The original inspection writer emitted one extra blank line. Accept that
   # preserved format, while the writer now emits only the two records.
   require(checksum_lines in (expected_checksums, expected_checksums + [""]),
           "Read-only inspection checksums differ; preserve evidence and stop.")
   require(inserted_rows(before) == inserted_rows(rows_path),
           "Inspection row snapshot differs from the failed attempt baseline.")


def run_step(number: int, *, verbose: bool, execute_native: bool = False,
             inspect_native: bool = False, retry_after_verified_no_write: bool = False,
             refresh_checkpoint: bool = False) -> None:
   require(1 <= number <= 7, "Choose a Stage E validation Step from 1 through 7.")
   require(sys.platform == "win32" and os.environ.get("MSYSTEM") == "UCRT64",
           "Use native Windows Python from an MSYS2 UCRT64 terminal.")
   require(os.environ.get("MSYS2_ARG_CONV_EXCL") == "*",
           "Use the numbered launcher so MSYS2 argument conversion is controlled.")
   name, kind = STEPS[number]
   print(f"Milestone 1.4, Stage E, Step {number}: {name}.", flush=True)
   state = load_state()
   old = state["steps"].get(str(number))
   require(sum((execute_native, inspect_native, retry_after_verified_no_write)) <= 1,
           "Choose only one of --execute-native, --inspect-native, or --retry-after-verified-no-write-inspection.")
   require(not refresh_checkpoint or number < 7,
           "--refresh-checkpoint is available only for offline Steps 1–6.")
   if inspect_native:
      require(number == 7, "--inspect-native is valid only for Stage E Step 7.")
      for prerequisite in range(1, 7):
         verified_checkpoint(prerequisite, state)
      require(old is not None, "No prior Step 7 RUNNING/FAIL checkpoint is available for inspection.")
      inspect_native_step(state=state, prior=old)
      return
   if old and old.get("status") == "PASS":
      evidence = verified_checkpoint(number, state)
      if not refresh_checkpoint:
         print(f"PASS checkpoint already verified: {evidence}", flush=True)
         return
      print(f"Refreshing Step {number} offline checks; prior PASS evidence remains preserved: {evidence}",
            flush=True)
   if number == 7:
      require(execute_native or retry_after_verified_no_write,
              "Native Step 7 requires explicit --execute-native or a verified no-write retry; "
              "no database access was attempted.")
      for prerequisite in range(1, 7):
         verified_checkpoint(prerequisite, state)
      if retry_after_verified_no_write:
         require(old is not None, "No failed Step 7 checkpoint is available for guarded retry.")
         verify_no_write_inspection(old)
      run_native_step(number, verbose=verbose, state=state, old=old,
                      verified_no_write_retry=retry_after_verified_no_write)
      return
   require(not execute_native, "--execute-native is valid only for Stage E Step 7.")
   for prerequisite in range(1, number):
      verified_checkpoint(prerequisite, state)

   stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"-{os.getpid()}"
   evidence_root = BASE / "evidence"
   require(not evidence_root.is_symlink(), f"Stage E evidence root is a link; preserve it: {evidence_root}")
   evidence_root.mkdir(parents=True, exist_ok=True)
   evidence = evidence_root / f"{number:02d}-{stamp}"
   evidence.mkdir(exist_ok=False)
   build = REPO / "build-phase14-native-windows" / "build"
   buildExe = lambda name: build / (name + (".exe" if sys.platform == "win32" else ""))
   commands = {
      "build": [["cmake", "-S", str(REPO), "-B", str(build), "-G", "Ninja",
                 "-DCMAKE_BUILD_TYPE=Debug", "-DBUILD_TESTING=ON"],
                ["cmake", "--build", str(build), "--parallel", "2", "--target",
                 "TaskCompass", "TaskCoreTests", "CommandServiceTests", "DailyWorkTests", "WorkspaceCodecTests",
                 "TaskCompassPhase14LifecycleProbe"]],
      "task": [[str(buildExe("TaskCoreTests"))]],
      "allocation": [[str(buildExe("CommandServiceTests"))]],
      "work": [[str(buildExe("DailyWorkTests"))]],
      "storage": [["ctest", "--test-dir", str(build), "-R", "^WorkspaceCodecTests$", "--output-on-failure"]],
      "offline": [[sys.executable, str(REPO / "tests/Phase14CredentialStoreTests.py")],
                  [sys.executable, str(REPO / "tests/Phase14StageEValidationPackageTests.py")],
                  [sys.executable, str(REPO / "tests/Phase14StageELinuxValidationTests.py")],
                  [sys.executable, "-m", "py_compile",
                   str(HERE / "CredentialStore.py"), str(HERE / "StageEValidation.py"),
                   str(HERE / "linux-stage-e-native-fixture.py"),
                   str(REPO / "tests/Phase14CredentialStoreTests.py"),
                   str(REPO / "tests/Phase14StageEValidationPackageTests.py"),
                   str(REPO / "tests/Phase14StageELinuxValidationTests.py")]],
   }[kind]
   prior_attempts = list((old or {}).get("priorAttempts", []))
   if old:
      prior_attempts.append(old)
   state["steps"][str(number)] = {"status": "RUNNING", "startedAt": stamp,
                                  "evidenceDirectory": str(evidence.relative_to(BASE).as_posix()),
                                  "priorAttempts": prior_attempts}
   save_state(state)
   try:
      for index, command in enumerate(commands, 1):
         print(f"Step {number}: running check {index}/{len(commands)}.", flush=True)
         result = subprocess.run(command, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 env=os.environ.copy(), check=False)
         (evidence / f"check-{index}.stdout").write_bytes(result.stdout)
         (evidence / f"check-{index}.stderr").write_bytes(result.stderr)
         with (evidence / f"check-{index}.exit").open("w", encoding="ascii", newline="\n") as stream:
            stream.write(f"{result.returncode}\n")
         if verbose or result.returncode:
            sys.stdout.write(result.stdout.decode("utf-8", errors="replace"))
            sys.stderr.write(result.stderr.decode("utf-8", errors="replace"))
         require(result.returncode == 0,
                 f"Step {number} check {index} failed with exit {result.returncode}; "
                 f"preserve diagnostics at {evidence}.")
         if kind == "build" and index == len(commands):
            report_dir = evidence / "environment"
            report = subprocess.run(["bash", str(REPO / "scripts/environment-report.sh"),
                                     "--build-dir", str(build), "--output-dir", str(report_dir),
                                     "--context", "milestone-1.4-stage-e-windows-offline"],
                                    cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    env=os.environ.copy(), check=False)
            (evidence / "environment-report.stdout").write_bytes(report.stdout)
            (evidence / "environment-report.stderr").write_bytes(report.stderr)
            with (evidence / "environment-report.exit").open("w", encoding="ascii", newline="\n") as stream:
               stream.write(f"{report.returncode}\n")
            require(report.returncode == 0, f"Step 1 environment report failed ({report.returncode}); "
                    f"preserve diagnostics at {evidence}.")
      hashes = {path.relative_to(evidence).as_posix(): sha256(path)
                for path in sorted(evidence.rglob("*")) if path.is_file()}
      state = load_state()
      state["steps"][str(number)] = {"status": "PASS", "startedAt": stamp,
                                     "finishedAt": time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()),
                                     "evidenceDirectory": evidence.relative_to(BASE).as_posix(),
                                     "priorAttempts": prior_attempts,
                                     "evidenceSha256": hashes}
      save_state(state)
      print(f"PASS: Step {number} checkpoint recorded at {evidence}.", flush=True)
   except BaseException as error:
      state = load_state()
      record = state["steps"].get(str(number), {})
      record.update({"status": "FAIL", "reason": str(error), "evidenceDirectory": evidence.relative_to(BASE).as_posix()})
      state["steps"][str(number)] = record
      save_state(state)
      raise


def main() -> int:
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("step", type=int, choices=range(1, 8))
   parser.add_argument("--verbose", action="store_true")
   parser.add_argument("--execute-native", action="store_true",
                       help="run Step 7 against the approved isolated Windows fixture")
   parser.add_argument("--inspect-native", action="store_true",
                       help="perform read-only inspection of a prior Step 7 RUNNING/FAIL attempt")
   parser.add_argument("--retry-after-verified-no-write-inspection", action="store_true",
                       help="start a new probe only after verifying the exact preserved no-write inspection")
   parser.add_argument("--refresh-checkpoint", action="store_true",
                       help="rerun offline checks while preserving the prior PASS evidence")
   args = parser.parse_args()
   try:
      run_step(args.step, verbose=args.verbose, execute_native=args.execute_native,
               inspect_native=args.inspect_native,
               retry_after_verified_no_write=args.retry_after_verified_no_write_inspection,
               refresh_checkpoint=args.refresh_checkpoint)
      return 0
   except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
      print(f"Stage E, Step {args.step} stopped: {error}", file=sys.stderr, flush=True)
      return 1


if __name__ == "__main__":
   raise SystemExit(main())

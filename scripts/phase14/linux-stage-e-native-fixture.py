#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run the approved native Linux Milestone 1.4 Stage E fixture probe."""

from __future__ import annotations

import collections
import argparse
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
EVIDENCE_ROOT = REPO / "build-phase14-native-resume.H0VIHFwa" / "step-e-evidence"
PORT = 34152
SCHEMA = "taskcompass_phase14_test"
MIGRATOR = "taskcompass_phase14_migrate"
READER = "taskcompass_phase14_read"
PROBE = REPO / "build" / "TaskCompassPhase14LifecycleProbe"
PROBE_SOURCE = REPO / "tests" / "Phase14LifecycleNativeProbe.cpp"
STORE = REPO / "scripts/phase14/CredentialStore.py"
EVIDENCE = None


def require(condition, message):
   if not condition:
      raise RuntimeError(message)


def load_helper(name, path):
   spec = importlib.util.spec_from_file_location(name, path)
   require(spec is not None and spec.loader is not None, f"Cannot load helper: {path}.")
   module = importlib.util.module_from_spec(spec)
   spec.loader.exec_module(module)
   return module


def configure_database_adapter(db):
   """Pin the shared Phase 1.3 adapter to the approved Stage E schema."""
   db.SCHEMA = SCHEMA
   return db


def sha256(path):
   return hashlib.sha256(path.read_bytes()).hexdigest()


def inserted_rows(path):
   rows = collections.Counter()
   for line in path.read_bytes().splitlines():
      match = re.match(rb"INSERT INTO `([^`]+)` VALUES ", line)
      if match:
         rows[(match.group(1).decode("ascii"), line)] += 1
   return rows


def row_counts(rows):
   totals = collections.Counter()
   for (table, _line), count in rows.items():
      totals[table] += count
   return totals


def task_primary_key(line):
   match = re.match(rb"INSERT INTO `Task` VALUES \('((?:''|\\\\.|[^'])*)'", line)
   return match.group(1).replace(b"''", b"'") if match else None


def generic_primary_key(table, line):
   match = re.match(rb"INSERT INTO `" + re.escape(table.encode("ascii"))
                    + rb"` VALUES \('((?:''|\\\\.|[^'])*)'", line)
   return match.group(1).replace(b"''", b"'") if match else None


def semantic_resume_delta(before, after, operation_id, allow_allocation_update=False):
   """Treat only the exact expected lifecycle Task replacement as an update."""
   before_rows = inserted_rows(before)
   after_rows = inserted_rows(after)
   removed = before_rows - after_rows
   added = after_rows - before_rows
   marker = f"Stage E lifecycle probe {operation_id}".encode("utf-8")
   removed_tasks = [(row, count) for (table, row), count in removed.items() if table == "Task"]
   added_tasks = [(row, count) for (table, row), count in added.items() if table == "Task"]
   updated = 0
   if removed_tasks or added_tasks:
      require(len(removed_tasks) == 1 and len(added_tasks) == 2
              and all(count == 1 for _row, count in removed_tasks + added_tasks),
              "Continuation changed unexpected pre-existing Task rows.")
      old_row = removed_tasks[0][0]
      old_id = task_primary_key(old_row)
      same_task = [(row, count) for row, count in added_tasks if task_primary_key(row) == old_id]
      new_tasks = [(row, count) for row, count in added_tasks if task_primary_key(row) != old_id]
      require(old_id is not None and len(same_task) == 1 and len(new_tasks) == 1
              and marker in old_row and marker in same_task[0][0]
              and marker + b" repeatable" in new_tasks[0][0],
              "Task row replacement does not match the expected reopen and repeatable-create operations.")
      updated = 1
      removed = collections.Counter({key: value for key, value in removed.items()
                                     if not (key[0] == "Task" and key[1] == old_row)})
      added = collections.Counter({key: value for key, value in added.items()
                                   if not (key[0] == "Task" and key[1] == same_task[0][0])})
   removed_allocations = [(row, count) for (table, row), count in removed.items() if table == "Allocation"]
   added_allocations = [(row, count) for (table, row), count in added.items() if table == "Allocation"]
   updated_allocations = 0
   if removed_allocations:
      require(allow_allocation_update and len(removed_allocations) == 1
              and len(added_allocations) >= 1
              and all(count == 1 for _row, count in removed_allocations + added_allocations),
              "Continuation changed unexpected pre-existing Allocation rows.")
      old_id = generic_primary_key("Allocation", removed_allocations[0][0])
      replacements = [(row, count) for row, count in added_allocations
                      if generic_primary_key("Allocation", row) == old_id]
      require(old_id is not None and len(replacements) == 1,
              "Expected Allocation update did not retain its primary key.")
      updated_allocations = 1
      removed = collections.Counter({key: value for key, value in removed.items()
                                     if not (key[0] == "Allocation" and key[1] == removed_allocations[0][0])})
      added = collections.Counter({key: value for key, value in added.items()
                                   if not (key[0] == "Allocation" and key[1] == replacements[0][0])})
   else:
      updated_allocations = 0
   require(not any(table == "Task" for table, _row in removed),
           "Unexpected Task deletion in lifecycle continuation.")
   require(not removed, "Continuation deleted an unexpected pre-existing row.")
   return row_counts(added), updated, updated_allocations


def lifecycle_plan(options, original_probe_evidence, stamp):
   is_daily_resume = options.continue_after_verified_daily_receipt_failure
   is_crash_resume = (options.continue_after_verified_completion_redo_crash
                      or options.resume_after_verified_missing_task_continuation)
   is_timestamp_resume = getattr(options, "continue_after_verified_done_for_now_timestamp_failure", False)
   is_undo_conflict_resume = getattr(options, "continue_after_verified_done_for_now_undo_conflict", False)
   is_resume = is_daily_resume or is_crash_resume or is_timestamp_resume or is_undo_conflict_resume
   run_id = stamp
   if is_resume:
      require(original_probe_evidence is not None
              and original_probe_evidence.name.startswith("native-lifecycle-"),
              "Continuation lacks its verified original operation evidence.")
      run_id = original_probe_evidence.name.removeprefix("native-lifecycle-")
   if is_daily_resume:
      delta = collections.Counter({"Task": 1, "Allocation": 3, "WorkEntry": 2,
                                   "CommandRecord": 10, "LocalChange": 10})
   elif is_undo_conflict_resume:
      delta = collections.Counter({"Allocation": 1, "WorkEntry": 3,
                                   "CommandRecord": 3, "LocalChange": 3})
   elif is_crash_resume:
      delta = collections.Counter({"Task": 1, "Allocation": 3, "WorkEntry": 1,
                                   "CommandRecord": 7, "LocalChange": 7})
   else:
      delta = collections.Counter({"Task": 2, "Allocation": 6, "WorkEntry": 2,
                                   "CommandRecord": 16, "LocalChange": 16})
   return run_id, is_daily_resume, is_crash_resume, delta


def run_probe_with_progress(progress_path, environment):
   """Capture probe output while emitting only its controlled progress file live."""
   progress_path.open("x", encoding="utf-8", newline="\n").close()
   environment["TASKCOMPASS_PHASE14_STAGE_E_PROGRESS_FILE"] = str(progress_path)
   process = subprocess.Popen([str(PROBE)], cwd=REPO, env=environment,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
   offset = 0
   while process.poll() is None:
      data = progress_path.read_bytes()
      if len(data) > offset:
         chunk = data[offset:]
         offset = len(data)
         for line in chunk.decode("utf-8", errors="replace").splitlines():
            print(f"Lifecycle: {line}", flush=True)
      time.sleep(0.15)
   stdout, stderr = process.communicate()
   data = progress_path.read_bytes()
   if len(data) > offset:
      for line in data[offset:].decode("utf-8", errors="replace").splitlines():
         print(f"Lifecycle: {line}", flush=True)
   return subprocess.CompletedProcess([str(PROBE)], process.returncode, stdout, stderr)


def verified_prewrite_identity_attempt(state_path):
   """Accept only the preserved, proven read-only identity-gate failure."""
   require(state_path.is_file() and not state_path.is_symlink(),
           f"No safe Stage E checkpoint exists to resume: {state_path}.")
   state = json.loads(state_path.read_text(encoding="utf-8"))
   record = state.get("steps", {}).get("7", {})
   require(state.get("milestone") == "1.4" and state.get("stage") == "E"
           and record.get("status") == "FAIL" and record.get("possibleWriteStarted") is True,
           "Resume requires the preserved failed possible-write checkpoint.")
   name = record.get("evidenceDirectory", "")
   require(isinstance(name, str) and Path(name).name == name
           and name.startswith("native-lifecycle-"), "Failed attempt evidence path is unsafe.")
   evidence = EVIDENCE_ROOT / name
   require(evidence.is_dir() and not evidence.is_symlink(),
           "Failed attempt evidence is missing; preserve the checkpoint and stop.")
   marker = json.loads((evidence / "fixture-marker.json").read_text(encoding="utf-8"))
   require(marker.get("port") == PORT and marker.get("schema") == SCHEMA,
           "Failed attempt evidence does not identify the approved isolated fixture; do not resume.")
   hashes = record.get("evidenceSha256")
   require(isinstance(hashes, dict) and hashes, "Failed attempt evidence hashes are missing.")
   actual_hashes = {}
   for path in sorted(evidence.rglob("*")):
      require(not path.is_symlink(), "Failed attempt evidence contains a link; preserve and stop.")
      if path.is_file():
         actual_hashes[path.relative_to(evidence).as_posix()] = sha256(path)
   require(actual_hashes == hashes, "Failed attempt evidence changed; preserve and stop.")
   require((evidence / "probe.exit").read_bytes() == b"1\n"
           and (evidence / "probe.stdout").read_bytes() == b""
           and (evidence / "probe.stderr").read_bytes() ==
              b"STOP: Explicit isolated fixture port, datadir and server version are required.\n",
           "Prior failure is not the exact pre-write identity-gate rejection; do not resume.")
   before = evidence / "schema4-rows-before.sql"
   after = evidence / "schema4-rows-after.sql"
   checksum = before.with_suffix(before.suffix + ".sha256")
   full_backup = evidence / "schema4-before.sql"
   full_checksum = full_backup.with_suffix(full_backup.suffix + ".sha256")
   require(before.is_file() and after.is_file() and checksum.is_file()
           and sha256(before) == record.get("rowBackupSha256")
           and checksum.read_text(encoding="utf-8").strip() == sha256(before)
           and full_backup.is_file() and full_checksum.is_file()
           and sha256(full_backup) == record.get("fullBackupSha256")
           and full_checksum.read_text(encoding="utf-8").strip() == sha256(full_backup)
           and before.read_bytes() == after.read_bytes(),
           "Prior before/after row backups do not prove an unchanged fixture; do not resume.")
   comparison = json.loads((evidence / "row-comparison.json").read_text(encoding="utf-8"))
   require(comparison.get("result") == "FAIL" and comparison.get("actualAddedRows") == {}
           and comparison.get("preexistingRowsPreserved") is True,
           "Prior row comparison does not prove the exact empty delta; do not resume.")
   stage_checkpoint = json.loads((evidence / "stage-e-checkpoint.json").read_text(encoding="utf-8"))
   require(stage_checkpoint.get("status") == "FAIL"
           and stage_checkpoint.get("runId") == record.get("runId")
           and stage_checkpoint.get("possibleWriteStarted") is True
           and stage_checkpoint.get("evidenceDirectory") == name,
           "Prior evidence checkpoint differs; do not resume.")
   return state, record, evidence


def verified_stale_revision_attempt(state_path):
   """Accept only the preserved partial probe stopped by its stale revision."""
   require(state_path.is_file() and not state_path.is_symlink(),
           f"No safe Stage E checkpoint exists to continue: {state_path}.")
   state = json.loads(state_path.read_text(encoding="utf-8"))
   record = state.get("steps", {}).get("7", {})
   require(state.get("milestone") == "1.4" and state.get("stage") == "E"
           and record.get("status") == "FAIL" and record.get("possibleWriteStarted") is True,
           "Continuation requires the preserved failed possible-write checkpoint.")
   name = record.get("evidenceDirectory", "")
   require(isinstance(name, str) and Path(name).name == name
           and name.startswith("native-lifecycle-"), "Failed attempt evidence path is unsafe.")
   evidence = EVIDENCE_ROOT / name
   require(evidence.is_dir() and not evidence.is_symlink(),
           "Failed attempt evidence is missing; preserve the checkpoint and stop.")
   hashes = record.get("evidenceSha256")
   require(isinstance(hashes, dict) and hashes, "Failed attempt evidence hashes are missing.")
   actual_hashes = {}
   for path in sorted(evidence.rglob("*")):
      require(not path.is_symlink(), "Failed attempt evidence contains a link; preserve and stop.")
      if path.is_file():
         actual_hashes[path.relative_to(evidence).as_posix()] = sha256(path)
   require(actual_hashes == hashes, "Failed attempt evidence changed; preserve and stop.")
   marker = json.loads((evidence / "fixture-marker.json").read_text(encoding="utf-8"))
   require(marker.get("port") == PORT and marker.get("schema") == SCHEMA,
           "Failed attempt evidence does not identify the approved isolated fixture; do not continue.")
   require((evidence / "probe.exit").read_bytes() == b"1\n"
           and (evidence / "probe.stdout").read_bytes() == b""
           and (evidence / "probe.stderr").read_bytes() ==
              b"STOP: Record changed or is unavailable. Refresh before retrying.\n",
           "Prior failure is not the exact stale-revision rejection; do not continue.")
   before = evidence / "schema4-rows-before.sql"
   after = evidence / "schema4-rows-after.sql"
   row_checksum = before.with_suffix(before.suffix + ".sha256")
   full_backup = evidence / "schema4-before.sql"
   full_checksum = full_backup.with_suffix(full_backup.suffix + ".sha256")
   require(before.is_file() and after.is_file() and row_checksum.is_file()
           and sha256(before) == record.get("rowBackupSha256")
           and row_checksum.read_text(encoding="utf-8").strip() == sha256(before)
           and full_backup.is_file() and full_checksum.is_file()
           and sha256(full_backup) == record.get("fullBackupSha256")
           and full_checksum.read_text(encoding="utf-8").strip() == sha256(full_backup),
           "Prior backup checksums do not match; do not continue.")
   comparison = json.loads((evidence / "row-comparison.json").read_text(encoding="utf-8"))
   partial_delta = {"Allocation": 2, "CommandRecord": 5, "LocalChange": 5, "Task": 1}
   require(comparison.get("result") == "FAIL"
           and comparison.get("actualAddedRows") == partial_delta
           and comparison.get("preexistingRowsPreserved") is True,
           "Prior row comparison differs from the known partial attempt; do not continue.")
   require(comparison.get("probeExit") == 1 and comparison.get("port") == PORT
           and comparison.get("schema") == SCHEMA,
           "Prior row comparison has the wrong operation identity; do not continue.")
   stage_checkpoint = json.loads((evidence / "stage-e-checkpoint.json").read_text(encoding="utf-8"))
   require(stage_checkpoint.get("status") == "FAIL"
           and stage_checkpoint.get("runId") == record.get("runId")
           and stage_checkpoint.get("possibleWriteStarted") is True
           and stage_checkpoint.get("evidenceDirectory") == name,
           "Prior evidence checkpoint differs; do not continue.")
   return state, record, evidence


def verified_daily_receipt_failure_attempt(state_path):
   """Accept only the preserved schema-4 daily-receipt rejection attempt."""
   require(state_path.is_file() and not state_path.is_symlink(),
           f"No safe Stage E checkpoint exists to continue: {state_path}.")
   state = json.loads(state_path.read_text(encoding="utf-8"))
   record = state.get("steps", {}).get("7", {})
   require(state.get("milestone") == "1.4" and state.get("stage") == "E"
           and record.get("status") == "FAIL" and record.get("possibleWriteStarted") is True,
           "Continuation requires the preserved failed possible-write checkpoint.")
   name = record.get("evidenceDirectory", "")
   require(isinstance(name, str) and Path(name).name == name
           and name.startswith("native-lifecycle-"), "Failed attempt evidence path is unsafe.")
   evidence = EVIDENCE_ROOT / name
   require(evidence.is_dir() and not evidence.is_symlink(),
           "Failed attempt evidence is missing; preserve the checkpoint and stop.")
   hashes = record.get("evidenceSha256")
   require(isinstance(hashes, dict) and hashes, "Failed attempt evidence hashes are missing.")
   actual_hashes = {}
   for path in sorted(evidence.rglob("*")):
      require(not path.is_symlink(), "Failed attempt evidence contains a link; preserve and stop.")
      if path.is_file():
         actual_hashes[path.relative_to(evidence).as_posix()] = sha256(path)
   require(actual_hashes == hashes, "Failed attempt evidence changed; preserve and stop.")
   marker = json.loads((evidence / "fixture-marker.json").read_text(encoding="utf-8"))
   require(marker.get("port") == PORT and marker.get("schema") == SCHEMA,
           "Failed attempt evidence does not identify the approved isolated fixture; do not continue.")
   require((evidence / "probe.exit").read_bytes() == b"1\n"
           and (evidence / "probe.stdout").read_bytes() == b""
           and (evidence / "probe.stderr").read_bytes() ==
              b"STOP: Daily receipts require a schema-3 task.\n",
           "Prior failure is not the exact daily-receipt rejection; do not continue.")
   before = evidence / "schema4-rows-before.sql"
   after = evidence / "schema4-rows-after.sql"
   row_checksum = before.with_suffix(before.suffix + ".sha256")
   full_backup = evidence / "schema4-before.sql"
   full_checksum = full_backup.with_suffix(full_backup.suffix + ".sha256")
   require(before.is_file() and after.is_file() and row_checksum.is_file()
           and sha256(before) == record.get("rowBackupSha256")
           and row_checksum.read_text(encoding="utf-8").strip() == sha256(before)
           and full_backup.is_file() and full_checksum.is_file()
           and sha256(full_backup) == record.get("fullBackupSha256")
           and full_checksum.read_text(encoding="utf-8").strip() == sha256(full_backup),
           "Prior backup checksums do not match; do not continue.")
   comparison = json.loads((evidence / "row-comparison.json").read_text(encoding="utf-8"))
   partial_delta = {"Allocation": 3, "CommandRecord": 6, "LocalChange": 6, "Task": 1}
   require(comparison.get("result") == "FAIL"
           and comparison.get("actualAddedRows") == partial_delta
           and comparison.get("preexistingRowsPreserved") is True
           and comparison.get("probeExit") == 1 and comparison.get("port") == PORT
           and comparison.get("schema") == SCHEMA,
           "Prior row comparison differs from the known partial daily-receipt attempt; do not continue.")
   stage_checkpoint = json.loads((evidence / "stage-e-checkpoint.json").read_text(encoding="utf-8"))
   require(stage_checkpoint.get("status") == "FAIL"
           and stage_checkpoint.get("runId") == record.get("runId")
           and stage_checkpoint.get("possibleWriteStarted") is True
           and stage_checkpoint.get("evidenceDirectory") == name,
           "Prior evidence checkpoint differs; do not continue.")
   return state, record, evidence


def verified_completion_redo_crash_attempt(state_path):
   """Accept only the exact preserved SIGSEGV after completion undo/redo writes."""
   require(state_path.is_file() and not state_path.is_symlink(),
           f"No safe Stage E checkpoint exists to continue: {state_path}.")
   state = json.loads(state_path.read_text(encoding="utf-8"))
   record = state.get("steps", {}).get("7", {})
   require(state.get("milestone") == "1.4" and state.get("stage") == "E"
           and record.get("status") == "FAIL" and record.get("possibleWriteStarted") is True,
           "Continuation requires the preserved failed possible-write checkpoint.")
   name = record.get("evidenceDirectory", "")
   require(isinstance(name, str) and Path(name).name == name
           and name.startswith("native-lifecycle-"), "Failed attempt evidence path is unsafe.")
   evidence = EVIDENCE_ROOT / name
   require(evidence.is_dir() and not evidence.is_symlink(),
           "Failed attempt evidence is missing; preserve it and stop.")
   hashes = record.get("evidenceSha256")
   require(isinstance(hashes, dict) and hashes, "Failed attempt evidence hashes are missing.")
   actual_hashes = {}
   for path in sorted(evidence.rglob("*")):
      require(not path.is_symlink(), "Failed attempt evidence contains a link; preserve and stop.")
      if path.is_file():
         actual_hashes[path.relative_to(evidence).as_posix()] = sha256(path)
   require(actual_hashes == hashes, "Failed attempt evidence changed; preserve and stop.")
   marker = json.loads((evidence / "fixture-marker.json").read_text(encoding="utf-8"))
   require(marker == {"port": PORT, "schema": SCHEMA,
                      "datadir": str(FIXTURE_PARENT / str(PORT) / "data")},
           "Failed attempt evidence identifies a different fixture; do not continue.")
   require((evidence / "probe.exit").read_bytes() == b"-11\n"
           and (evidence / "probe.stdout").read_bytes() == b""
           and (evidence / "probe.stderr").read_bytes() == b"",
           "Prior failure is not the exact empty-output SIGSEGV checkpoint; do not continue.")
   before = evidence / "schema4-rows-before.sql"
   after = evidence / "schema4-rows-after.sql"
   row_checksum = before.with_suffix(before.suffix + ".sha256")
   full_backup = evidence / "schema4-before.sql"
   full_checksum = full_backup.with_suffix(full_backup.suffix + ".sha256")
   require(before.is_file() and after.is_file() and row_checksum.is_file()
           and sha256(before) == record.get("rowBackupSha256")
           and row_checksum.read_text(encoding="utf-8").strip() == sha256(before)
           and full_backup.is_file() and full_checksum.is_file()
           and sha256(full_backup) == record.get("fullBackupSha256")
           and full_checksum.read_text(encoding="utf-8").strip() == sha256(full_backup),
           "Prior backup checksums do not match; do not continue.")
   comparison = json.loads((evidence / "row-comparison.json").read_text(encoding="utf-8"))
   partial_delta = {"Allocation": 1, "CommandRecord": 3, "LocalChange": 3,
                    "Task": 1, "WorkEntry": 1}
   combined_delta = {"Allocation": 3, "CommandRecord": 9, "LocalChange": 9,
                     "Task": 1, "WorkEntry": 1}
   observed_delta = row_counts(inserted_rows(after) - inserted_rows(before))
   require(comparison.get("result") == "FAIL" and comparison.get("probeExit") == -11
           and comparison.get("port") == PORT and comparison.get("schema") == SCHEMA
           and comparison.get("actualAddedRows") == partial_delta
           and dict(sorted(observed_delta.items())) == partial_delta
           and comparison.get("combinedAddedRows") == combined_delta
           and comparison.get("preexistingRowsPreservedFromOriginalProbeBaseline") is True,
           "Preserved SIGSEGV row delta differs from the known completion/undo/redo writes; do not continue.")
   prior_checkpoint_path = evidence / "prior-checkpoint.json"
   require(prior_checkpoint_path.is_file() and not prior_checkpoint_path.is_symlink(),
           "Original lifecycle checkpoint is missing; do not continue.")
   original_state, original_record, original_evidence = verified_daily_receipt_failure_attempt(
      prior_checkpoint_path)
   require(original_record.get("runId") == "20261210T040222Z-54190"
           and original_evidence.name == "native-lifecycle-20261210T040222Z-54190",
           "Embedded checkpoint is not the known daily-receipt failure; do not continue.")
   require_same_row_baseline(before, original_evidence / "schema4-rows-after.sql")
   original_rows = inserted_rows(original_evidence / "schema4-rows-before.sql")
   combined_observed = row_counts(inserted_rows(after) - original_rows)
   require(dict(sorted(combined_observed.items())) == combined_delta,
           "Preserved combined row snapshot differs from the recorded crash delta; do not continue.")
   stage_checkpoint = json.loads((evidence / "stage-e-checkpoint.json").read_text(encoding="utf-8"))
   require(stage_checkpoint.get("status") == "FAIL"
           and stage_checkpoint.get("runId") == record.get("runId")
           and stage_checkpoint.get("possibleWriteStarted") is True
           and stage_checkpoint.get("evidenceDirectory") == name,
           "Prior evidence checkpoint differs; do not continue.")
   return state, record, evidence, original_evidence


def verified_missing_task_continuation_attempt(state_path):
   """Accept only the exact no-write failure caused by a wrong continuation run ID."""
   require(state_path.is_file() and not state_path.is_symlink(),
           f"No safe Stage E checkpoint exists to continue: {state_path}.")
   state = json.loads(state_path.read_text(encoding="utf-8"))
   record = state.get("steps", {}).get("7", {})
   require(state.get("milestone") == "1.4" and state.get("stage") == "E"
           and record.get("status") == "FAIL" and record.get("possibleWriteStarted") is True,
           "Continuation requires the preserved failed possible-write checkpoint.")
   name = record.get("evidenceDirectory", "")
   require(isinstance(name, str) and Path(name).name == name
           and name.startswith("native-lifecycle-"), "Failed attempt evidence path is unsafe.")
   evidence = EVIDENCE_ROOT / name
   require(evidence.is_dir() and not evidence.is_symlink(),
           "Failed attempt evidence is missing; preserve it and stop.")
   hashes = record.get("evidenceSha256")
   require(isinstance(hashes, dict) and hashes, "Failed attempt evidence hashes are missing.")
   actual_hashes = {}
   for path in sorted(evidence.rglob("*")):
      require(not path.is_symlink(), "Failed attempt evidence contains a link; preserve and stop.")
      if path.is_file():
         actual_hashes[path.relative_to(evidence).as_posix()] = sha256(path)
   require(actual_hashes == hashes, "Failed attempt evidence changed; preserve and stop.")
   marker = json.loads((evidence / "fixture-marker.json").read_text(encoding="utf-8"))
   require(marker == {"port": PORT, "schema": SCHEMA,
                      "datadir": str(FIXTURE_PARENT / str(PORT) / "data")},
           "Failed attempt evidence identifies a different fixture; do not continue.")
   require((evidence / "probe.exit").read_bytes() == b"1\n"
           and (evidence / "probe.stdout").read_bytes() == b""
           and (evidence / "probe.stderr").read_bytes() ==
              b"STOP: Preserved partial lifecycle Task is missing or has an unexpected state.\n",
           "Prior failure is not the exact missing-Task pre-write rejection; do not continue.")
   before = evidence / "schema4-rows-before.sql"
   after = evidence / "schema4-rows-after.sql"
   row_checksum = before.with_suffix(before.suffix + ".sha256")
   full_backup = evidence / "schema4-before.sql"
   full_checksum = full_backup.with_suffix(full_backup.suffix + ".sha256")
   require(before.is_file() and after.is_file() and row_checksum.is_file()
           and sha256(before) == record.get("rowBackupSha256")
           and row_checksum.read_text(encoding="utf-8").strip() == sha256(before)
           and full_backup.is_file() and full_checksum.is_file()
           and sha256(full_backup) == record.get("fullBackupSha256")
           and full_checksum.read_text(encoding="utf-8").strip() == sha256(full_backup)
           and before.read_bytes() == after.read_bytes(),
           "The failed attempt backups do not prove an unchanged fixture; do not continue.")
   comparison = json.loads((evidence / "row-comparison.json").read_text(encoding="utf-8"))
   require(comparison.get("result") == "FAIL" and comparison.get("probeExit") == 1
           and comparison.get("port") == PORT and comparison.get("schema") == SCHEMA
           and comparison.get("actualAddedRows") == {}
           and comparison.get("preexistingRowsPreserved") is True
           and comparison.get("combinedAddedRows") == {
              "Allocation": 3, "CommandRecord": 9, "LocalChange": 9, "Task": 1, "WorkEntry": 1}
           and not row_counts(inserted_rows(after) - inserted_rows(before)),
           "Preserved no-write row comparison differs; do not continue.")
   prior_checkpoint_path = evidence / "prior-checkpoint.json"
   require(prior_checkpoint_path.is_file() and not prior_checkpoint_path.is_symlink(),
           "Prior completion/undo/redo checkpoint is missing; do not continue.")
   _prior_state, prior_record, prior_evidence, original_evidence = \
      verified_completion_redo_crash_attempt(prior_checkpoint_path)
   require(prior_record.get("runId") == "20261210T070151Z-58711"
           and prior_evidence.name == "native-lifecycle-20261210T070151Z-58711",
           "Embedded checkpoint is not the known completion/undo/redo crash; do not continue.")
   require_same_row_baseline(before, prior_evidence / "schema4-rows-after.sql")
   stage_checkpoint = json.loads((evidence / "stage-e-checkpoint.json").read_text(encoding="utf-8"))
   require(stage_checkpoint.get("status") == "FAIL"
           and stage_checkpoint.get("runId") == record.get("runId")
           and stage_checkpoint.get("possibleWriteStarted") is True
           and stage_checkpoint.get("evidenceDirectory") == name,
           "Prior evidence checkpoint differs; do not continue.")
   return state, record, evidence, original_evidence


def verified_done_for_now_timestamp_attempt(state_path):
   """Accept only the preserved pre-transaction Done for Now timestamp rejection."""
   require(state_path.is_file() and not state_path.is_symlink(),
           f"No safe Stage E checkpoint exists to continue: {state_path}.")
   state = json.loads(state_path.read_text(encoding="utf-8"))
   record = state.get("steps", {}).get("7", {})
   require(state.get("milestone") == "1.4" and state.get("stage") == "E"
           and record.get("status") == "FAIL" and record.get("possibleWriteStarted") is True,
           "Continuation requires the preserved failed possible-write checkpoint.")
   name = record.get("evidenceDirectory", "")
   require(isinstance(name, str) and Path(name).name == name
           and name in ("native-lifecycle-20261210T165505Z-6831",
                        "native-lifecycle-20261210T173953Z-8781"),
           "Latest checkpoint is not a verified Done for Now pre-write rejection.")
   evidence = EVIDENCE_ROOT / name
   require(evidence.is_dir() and not evidence.is_symlink(),
           "Timestamp-failure evidence is missing or unsafe; preserve it and stop.")
   hashes = record.get("evidenceSha256")
   require(isinstance(hashes, dict) and hashes, "Timestamp-failure evidence hashes are missing.")
   actual_hashes = {}
   for path in sorted(evidence.rglob("*")):
      require(not path.is_symlink(), "Timestamp-failure evidence contains a link; preserve and stop.")
      if path.is_file():
         actual_hashes[path.relative_to(evidence).as_posix()] = sha256(path)
   require(actual_hashes == hashes, "Timestamp-failure evidence changed; preserve and stop.")
   nested = evidence / "prior-checkpoint.json"
   require(nested.is_file() and not nested.is_symlink(), "Nested checkpoint is missing.")
   if name == "native-lifecycle-20261210T173953Z-8781":
      require((evidence / "probe.exit").read_bytes() == b"1\n"
              and (evidence / "probe.stdout").read_bytes() == b""
              and (evidence / "probe.stderr").read_bytes() ==
                 b"STOP: Daily receipts require a schema-3 or schema-4 task.\n",
              "Prior failure is not the exact schema-4 allocation receipt rejection.")
   else:
      require((evidence / "probe.exit").read_bytes() == b"1\n"
              and (evidence / "probe.stdout").read_bytes() == b""
              and (evidence / "probe.stderr").read_bytes() ==
                 b"STOP: Invalid allocation timestamps or revision.\n",
              "Prior failure is not the exact Done for Now timestamp rejection.")
   marker = json.loads((evidence / "fixture-marker.json").read_text(encoding="utf-8"))
   require(marker == {"port": PORT, "schema": SCHEMA,
                      "datadir": str(FIXTURE_PARENT / str(PORT) / "data")},
           "Timestamp-failure evidence identifies a different fixture.")
   before = evidence / "schema4-rows-before.sql"
   after = evidence / "schema4-rows-after.sql"
   require(before.is_file() and after.is_file()
           and sha256(before) == record.get("rowBackupSha256")
           and sha256(evidence / "schema4-before.sql") == record.get("fullBackupSha256"),
           "Timestamp-failure backup checksums are missing or changed.")
   comparison = json.loads((evidence / "row-comparison.json").read_text(encoding="utf-8"))
   if name == "native-lifecycle-20261210T173953Z-8781":
      require(before.read_bytes() == after.read_bytes()
              and comparison.get("actualAddedRows") == {}
              and comparison.get("combinedAddedRows") == {
                 "Allocation": 5, "CommandRecord": 13, "LocalChange": 13,
                 "Task": 2, "WorkEntry": 1}
              and comparison.get("preexistingRowsPreservedFromOriginalProbeBaseline") is True,
              "Schema-4 allocation receipt rejection does not prove an unchanged fixture.")
      previous_state = json.loads(nested.read_text(encoding="utf-8"))
      previous_record = previous_state.get("steps", {}).get("7", {})
      require(previous_record.get("runId") == "20261210T165505Z-6831",
              "Receipt-rejection checkpoint does not link to the timestamp-failure attempt.")
      _state, _record, previous_evidence, original_evidence = \
         verified_done_for_now_timestamp_attempt(nested)
      require_same_row_baseline(before, previous_evidence / "schema4-rows-after.sql")
   else:
      partial_delta, updated_tasks, updated_allocations = semantic_resume_delta(
         before, after, "20261210T040222Z-54190")
      require(dict(sorted(partial_delta.items())) == {
         "Allocation": 2, "CommandRecord": 4, "LocalChange": 4, "Task": 1}
         and updated_tasks == 1 and updated_allocations == 0,
         "Timestamp-failure partial rows differ from the exact reopen/creation checkpoint.")
      require(comparison.get("result") == "FAIL" and comparison.get("probeExit") == 1
              and comparison.get("operationRunId") == "20261210T040222Z-54190"
              and comparison.get("combinedAddedRows") == {
                 "Allocation": 5, "CommandRecord": 13, "LocalChange": 13,
                 "Task": 2, "WorkEntry": 1}
              and comparison.get("preexistingRowsPreservedFromOriginalProbeBaseline") is True
              and (evidence / "lifecycle-progress.log").read_bytes().endswith(
                 b"repeatable Done for Now: begin\n"),
              "Saved comparison/progress differs from the expected timestamp failure.")
      _state, previous_record, previous_evidence, original_evidence = \
         verified_missing_task_continuation_attempt(nested)
      require(previous_record.get("runId") == "20261210T094351Z-62625",
              "Nested checkpoint chain does not resolve to the known missing-Task checkpoint.")
   checkpoint = json.loads((evidence / "stage-e-checkpoint.json").read_text(encoding="utf-8"))
   require(checkpoint.get("status") == "FAIL" and checkpoint.get("runId") == record.get("runId")
           and checkpoint.get("possibleWriteStarted") is True
           and checkpoint.get("evidenceDirectory") == name,
           "Timestamp-failure checkpoint metadata is inconsistent.")
   return state, record, evidence, original_evidence


def verified_done_for_now_undo_conflict_attempt(state_path):
   """Accept only the committed DNF plus exact no-write undo conflict checkpoint."""
   require(state_path.is_file() and not state_path.is_symlink(),
           f"No safe Stage E checkpoint exists to continue: {state_path}.")
   state = json.loads(state_path.read_text(encoding="utf-8"))
   record = state.get("steps", {}).get("7", {})
   require(state.get("milestone") == "1.4" and state.get("stage") == "E"
           and record.get("status") == "FAIL" and record.get("possibleWriteStarted") is True,
           "Continuation requires the preserved failed possible-write checkpoint.")
   name = record.get("evidenceDirectory", "")
   require(name == "native-lifecycle-20261210T175307Z-9432",
           "Latest checkpoint is not the known committed Done for Now/undo-conflict attempt.")
   evidence = EVIDENCE_ROOT / name
   require(evidence.is_dir() and not evidence.is_symlink(),
           "Undo-conflict evidence is missing or unsafe; preserve it and stop.")
   hashes = record.get("evidenceSha256")
   require(isinstance(hashes, dict) and hashes, "Undo-conflict evidence hashes are missing.")
   actual_hashes = {}
   for path in sorted(evidence.rglob("*")):
      require(not path.is_symlink(), "Undo-conflict evidence contains a link; preserve and stop.")
      if path.is_file():
         actual_hashes[path.relative_to(evidence).as_posix()] = sha256(path)
   require(actual_hashes == hashes, "Undo-conflict evidence changed; preserve it and stop.")
   require((evidence / "probe.exit").read_bytes() == b"1\n"
           and (evidence / "probe.stdout").read_bytes() == b""
           and (evidence / "probe.stderr").read_bytes() ==
              b"STOP: Workspace write/revision conflict; transaction rolled back. Reload.\n"
           and (evidence / "lifecycle-progress.log").read_bytes().endswith(
              b"repeatable Done for Now: begin\nrepeatable Done for Now: complete\nDone for Now undo: begin\n"),
           "Prior failure is not the exact committed Done for Now/undo conflict boundary.")
   marker = json.loads((evidence / "fixture-marker.json").read_text(encoding="utf-8"))
   require(marker == {"port": PORT, "schema": SCHEMA,
                      "datadir": str(FIXTURE_PARENT / str(PORT) / "data")},
           "Undo-conflict evidence identifies a different fixture.")
   before = evidence / "schema4-rows-before.sql"
   after = evidence / "schema4-rows-after.sql"
   require(before.is_file() and after.is_file()
           and sha256(before) == record.get("rowBackupSha256")
           and sha256(evidence / "schema4-before.sql") == record.get("fullBackupSha256"),
           "Undo-conflict backup checksums are missing or changed.")
   delta, updated_tasks, updated_allocations = semantic_resume_delta(
      before, after, "20261210T040222Z-54190", allow_allocation_update=True)
   require(dict(sorted(delta.items())) == {"Allocation": 1, "CommandRecord": 1,
                                          "LocalChange": 1, "WorkEntry": 1}
           and updated_tasks == 0 and updated_allocations == 1,
           "Observed rows do not match one committed Done for Now transaction.")
   comparison = json.loads((evidence / "row-comparison.json").read_text(encoding="utf-8"))
   require(comparison.get("result") == "FAIL" and comparison.get("probeExit") == 1
           and comparison.get("operationRunId") == "20261210T040222Z-54190"
           and comparison.get("actualAddedRows") == dict(sorted(delta.items()))
           and comparison.get("combinedAddedRows") == {
              "Allocation": 6, "CommandRecord": 14, "LocalChange": 14,
              "Task": 2, "WorkEntry": 2}
           and comparison.get("preexistingRowsPreservedFromOriginalProbeBaseline") is True,
           "Saved row comparison differs from the known committed Done for Now state.")
   nested = evidence / "prior-checkpoint.json"
   require(nested.is_file() and not nested.is_symlink(), "Nested timestamp checkpoint is missing.")
   _state, previous_record, previous_evidence, original_evidence = \
      verified_done_for_now_timestamp_attempt(nested)
   require(previous_record.get("runId") == "20261210T173953Z-8781"
           and original_evidence.name == "native-lifecycle-20261210T040222Z-54190",
           "Nested checkpoint chain does not resolve to the accepted original operation.")
   require_same_row_baseline(before, previous_evidence / "schema4-rows-after.sql")
   checkpoint = json.loads((evidence / "stage-e-checkpoint.json").read_text(encoding="utf-8"))
   require(checkpoint.get("status") == "FAIL" and checkpoint.get("runId") == record.get("runId")
           and checkpoint.get("possibleWriteStarted") is True
           and checkpoint.get("evidenceDirectory") == name,
           "Undo-conflict checkpoint metadata is inconsistent.")
   return state, record, evidence, original_evidence


def require_same_row_baseline(current_path, prior_path):
   current = inserted_rows(current_path)
   prior = inserted_rows(prior_path)
   require(bool(prior) and current == prior,
           "Current fixture rows differ from the preserved pre-write baseline; do not resume.")


def write_text(path, value):
   with path.open("w", encoding="utf-8", newline="\n") as stream:
      stream.write(value)


def inspect_native_attempt(remember_credentials=False):
   """Perform read-only recovery inspection; never change the checkpoint."""
   global EVIDENCE
   state_path = EVIDENCE_ROOT / "results.json"
   require(state_path.is_file() and not state_path.is_symlink(),
           f"No preserved Stage E Step 7 checkpoint is available: {state_path}.")
   state = json.loads(state_path.read_text(encoding="utf-8"))
   prior = state.get("steps", {}).get("7", {})
   require(prior.get("status") in ("RUNNING", "FAIL"),
           "Inspection is available only for a preserved RUNNING/FAIL checkpoint.")
   evidence_name = prior.get("evidenceDirectory", "")
   require(isinstance(evidence_name, str) and Path(evidence_name).name == evidence_name
           and evidence_name.startswith("native-lifecycle-"), "Prior Step 7 evidence path is unsafe.")
   prior_evidence = EVIDENCE_ROOT / evidence_name
   require(prior_evidence.is_dir() and not prior_evidence.is_symlink(),
           "Prior Step 7 evidence is missing or unsafe; preserve it.")
   before = prior_evidence / "schema4-rows-before.sql"
   checksum = before.with_suffix(before.suffix + ".sha256")
   require(before.is_file() and not before.is_symlink() and checksum.is_file() and not checksum.is_symlink()
           and checksum.read_text(encoding="utf-8").strip() == sha256(before)
           and prior.get("rowBackupSha256") == sha256(before),
           "Pre-write row backup is missing or changed; cannot inspect safely.")

   require(FIXTURE_PARENT.is_dir() and not FIXTURE_PARENT.is_symlink(),
           f"Existing isolated fixture parent is missing or unsafe: {FIXTURE_PARENT}.")
   db = configure_database_adapter(load_helper(
      "phase14_stage_e_linux_db_inspect", REPO / "scripts/phase13/linux-db-validation.py"))
   grants = load_helper("phase14_stage_e_provision_inspect", REPO / "scripts/phase14/ProvisionFixture.py")
   credential_module = load_helper("phase14_stage_e_credentials_inspect", STORE)
   fixture = db.Instance(FIXTURE_PARENT.resolve(strict=True), PORT)
   marker = db.load(fixture.root / "phase14-provisioned.json")
   expected_marker = {"port": PORT, "schema": SCHEMA, "datadir": str(fixture.data)}
   require(marker == expected_marker, "Fixture marker differs during inspection; preserve it and stop.")
   identities = {account: db.load(fixture.root / f"{account}-identity.json")
                 for account in (MIGRATOR, READER)}
   grant_files = {account: (fixture.root / f"{account}-grants.txt").read_text(encoding="utf-8")
                  for account in (MIGRATOR, READER)}
   inspection_root = EVIDENCE_ROOT / f"inspection-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{os.getpid()}"
   inspection_root.mkdir(mode=0o700, exist_ok=False)
   db.private_directory(inspection_root)
   EVIDENCE = inspection_root
   require(identities[MIGRATOR][0] == str(PORT) and Path(identities[MIGRATOR][1]) == fixture.data
           and Path(identities[MIGRATOR][2]) == fixture.socket
           and identities[MIGRATOR][3:5] == [f"{MIGRATOR}@127.0.0.1", SCHEMA]
           and identities[MIGRATOR][5].startswith("10.5.29-MariaDB")
           and set(identities[MIGRATOR][6].split(",")) == set(db.MODE.split(","))
           and identities[MIGRATOR][7:] == ["1", "1"], "Saved migrator identity is invalid for inspection.")
   require(identities[READER][0] == str(PORT) and Path(identities[READER][1]) == fixture.data
           and Path(identities[READER][2]) == fixture.socket
           and identities[READER][3:5] == [f"{READER}@127.0.0.1", SCHEMA]
           and identities[READER][5].startswith("10.5.29-MariaDB")
           and set(identities[READER][6].split(",")) == set(db.MODE.split(","))
           and identities[READER][7:] == ["1", "1"], "Saved reader identity is invalid for inspection.")
   require(grant_files[MIGRATOR] ==
           f"GRANT SELECT, INSERT, UPDATE, CREATE, DROP, INDEX, ALTER ON `{SCHEMA}`.* "
           f"TO `{MIGRATOR}`@`127.0.0.1`\n"
           and grant_files[READER] ==
           f"GRANT SELECT ON `{SCHEMA}`.* TO `{READER}`@`127.0.0.1`\n",
           "Saved fixture grants are invalid for inspection.")
   credential_store = credential_module.CredentialStore(EVIDENCE_ROOT / "credential-cache")
   credentials = credential_store.preflight(
      f"TaskCompass-Milestone-1.4-Stage-E-port-{PORT}", (MIGRATOR, READER),
      lambda account, secret: fixture.identify(account, secret) == identities[account],
      remember=remember_credentials)
   fixture.guard()
   for account, privilege in ((MIGRATOR, "SELECT, INSERT, UPDATE, CREATE, DROP, INDEX, ALTER"),
                              (READER, "SELECT")):
      output = fixture.sql("SHOW GRANTS;", account, credentials[account])
      require(grants.verifyGrants(output, account, SCHEMA, privilege) == grant_files[account],
              f"Live {account} grants differ during read-only inspection.")
   after = inspection_root / "schema4-rows-current.sql"
   fixture.dump(READER, credentials[READER], after, rows_only=True)
   current = inserted_rows(after)
   original = inserted_rows(before)
   preserved = all(current[row] >= count for row, count in original.items())
   delta = collections.Counter()
   for (table, _line), count in (current - original).items():
      delta[table] += count
   expected = collections.Counter({"Task": 2, "Allocation": 6, "WorkEntry": 2,
                                   "CommandRecord": 16, "LocalChange": 16})
   report = {"mode": "READ_ONLY_INSPECTION", "checkpointStatusUnchanged": prior["status"],
             "port": PORT, "preexistingRowsPreserved": preserved,
             "observedAddedRows": dict(sorted(delta.items())),
             "expectedCompleteProbeAdditions": dict(sorted(expected.items())),
             "evidenceDirectory": str(inspection_root),
             "interpretation": "Inspection does not mark Step 7 PASS or authorize replay/cleanup."}
   write_text(inspection_root / "inspection.json", json.dumps(report, indent=2) + "\n")
   write_text(inspection_root / "inspection.sha256",
              f"{sha256(after)}  {after.name}\n{sha256(inspection_root / 'inspection.json')}  inspection.json\n")
   print(json.dumps(report, indent=2), flush=True)
   print("Read-only inspection complete; the original checkpoint is unchanged.", flush=True)
   return 0


def main(argv=None):
   global EVIDENCE
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("--execute-native", action="store_true",
                       help="run the one approved isolated port 34152 lifecycle probe")
   parser.add_argument("--resume-after-prewrite-identity-rejection", action="store_true",
                       help="resume only after verifying the preserved exact pre-write identity rejection")
   parser.add_argument("--execute-new-after-verified-partial-failure", action="store_true",
                       help="start a new operation only after verifying the preserved partial stale-revision failure")
   parser.add_argument("--continue-after-verified-daily-receipt-failure", action="store_true",
                       help="continue only the remaining lifecycle after verifying the preserved schema-4 daily receipt failure")
   parser.add_argument("--continue-after-verified-completion-redo-crash", action="store_true",
                       help="continue only after verifying the exact preserved completion/undo/redo crash state")
   parser.add_argument("--resume-after-verified-missing-task-continuation", action="store_true",
                       help="resume after verifying the exact no-write missing-Task continuation rejection")
   parser.add_argument("--continue-after-verified-done-for-now-timestamp-failure", action="store_true",
                       help="continue only after verifying the exact preserved pre-write Done for Now timestamp failure")
   parser.add_argument("--continue-after-verified-done-for-now-undo-conflict", action="store_true",
                       help="continue only after verifying the committed Done for Now and rolled-back undo checkpoint")
   parser.add_argument("--inspect-native", action="store_true",
                       help="perform read-only inspection of a prior RUNNING/FAIL attempt")
   parser.add_argument("--remember-credentials", action="store_true",
                       help="save prompted owner-selected credentials in Linux Secret Service")
   options = parser.parse_args(argv)
   require(sum((options.execute_native, options.inspect_native,
                options.resume_after_prewrite_identity_rejection,
                options.execute_new_after_verified_partial_failure,
                options.continue_after_verified_daily_receipt_failure,
                options.continue_after_verified_completion_redo_crash,
                options.resume_after_verified_missing_task_continuation,
                options.continue_after_verified_done_for_now_timestamp_failure,
                options.continue_after_verified_done_for_now_undo_conflict)) == 1,
           "Choose exactly one native execution, verified continuation, or inspection mode.")
   if options.inspect_native:
      return inspect_native_attempt(options.remember_credentials)
   require(options.execute_native or options.resume_after_prewrite_identity_rejection
           or options.execute_new_after_verified_partial_failure
           or options.continue_after_verified_daily_receipt_failure
           or options.continue_after_verified_completion_redo_crash
           or options.resume_after_verified_missing_task_continuation
           or options.continue_after_verified_done_for_now_timestamp_failure
           or options.continue_after_verified_done_for_now_undo_conflict,
           "This command performs one native database probe; obtain separate owner approval first.")
   require(sys.platform == "linux" and not os.environ.get("MSYSTEM"),
           "Run from native Linux, not Windows or MSYS2.")
   require(FIXTURE_PARENT.is_dir() and not FIXTURE_PARENT.is_symlink(),
           f"Existing isolated fixture parent is missing or unsafe: {FIXTURE_PARENT}.")
   require(PROBE.is_file() and os.access(PROBE, os.X_OK),
           f"Build the focused native probe first: {PROBE}.")
   require(PROBE.stat().st_mtime_ns >= PROBE_SOURCE.stat().st_mtime_ns,
           f"Focused lifecycle probe is older than its source; rebuild it before execution: {PROBE}.")
   state_path = EVIDENCE_ROOT / "results.json"
   prior_state = prior_record = prior_evidence = None
   prior_rows_path = None
   original_probe_evidence = None
   if options.resume_after_prewrite_identity_rejection:
      prior_state, prior_record, prior_evidence = verified_prewrite_identity_attempt(state_path)
      prior_rows_path = prior_evidence / "schema4-rows-before.sql"
   elif options.execute_new_after_verified_partial_failure:
      prior_state, prior_record, prior_evidence = verified_stale_revision_attempt(state_path)
      prior_rows_path = prior_evidence / "schema4-rows-after.sql"
   elif options.continue_after_verified_daily_receipt_failure:
      prior_state, prior_record, prior_evidence = verified_daily_receipt_failure_attempt(state_path)
      prior_rows_path = prior_evidence / "schema4-rows-after.sql"
      original_probe_evidence = prior_evidence
   elif options.continue_after_verified_completion_redo_crash:
      prior_state, prior_record, prior_evidence, original_probe_evidence = \
         verified_completion_redo_crash_attempt(state_path)
      prior_rows_path = prior_evidence / "schema4-rows-after.sql"
   elif options.resume_after_verified_missing_task_continuation:
      prior_state, prior_record, prior_evidence, original_probe_evidence = \
         verified_missing_task_continuation_attempt(state_path)
      prior_rows_path = prior_evidence / "schema4-rows-after.sql"
   elif options.continue_after_verified_done_for_now_timestamp_failure:
      prior_state, prior_record, prior_evidence, original_probe_evidence = \
         verified_done_for_now_timestamp_attempt(state_path)
      prior_rows_path = prior_evidence / "schema4-rows-after.sql"
   elif options.continue_after_verified_done_for_now_undo_conflict:
      prior_state, prior_record, prior_evidence, original_probe_evidence = \
         verified_done_for_now_undo_conflict_attempt(state_path)
      prior_rows_path = prior_evidence / "schema4-rows-after.sql"
   else:
      require(not state_path.exists() and not state_path.is_symlink(),
              f"Stage E Linux Step 7 already has a checkpoint; inspect and preserve it: {state_path}.")

   db = configure_database_adapter(load_helper(
      "phase14_stage_e_linux_db", REPO / "scripts/phase13/linux-db-validation.py"))
   grants = load_helper("phase14_stage_e_provision", REPO / "scripts/phase14/ProvisionFixture.py")
   credential_module = load_helper("phase14_stage_e_credentials", STORE)
   fixture = db.Instance(FIXTURE_PARENT.resolve(strict=True), PORT)
   marker_path = fixture.root / "phase14-provisioned.json"
   marker = db.load(marker_path)
   expected_marker = {"port": PORT, "schema": SCHEMA, "datadir": str(fixture.data)}
   require(marker == expected_marker, "Saved fixture marker differs; preserve it and stop.")

   expected_identity = db.load(fixture.root / f"{MIGRATOR}-identity.json")
   expected_reader_identity = db.load(fixture.root / f"{READER}-identity.json")
   expected_writer_grants = (fixture.root / f"{MIGRATOR}-grants.txt").read_text(encoding="utf-8")
   expected_reader_grants = (fixture.root / f"{READER}-grants.txt").read_text(encoding="utf-8")
   require(expected_identity[0] == str(PORT) and Path(expected_identity[1]) == fixture.data
           and Path(expected_identity[2]) == fixture.socket
           and expected_identity[3:5] == [f"{MIGRATOR}@127.0.0.1", SCHEMA]
           and expected_identity[5].startswith("10.5.29-MariaDB")
           and set(expected_identity[6].split(",")) == set(db.MODE.split(","))
           and expected_identity[7:] == ["1", "1"],
           "Saved migrator identity does not match the isolated fixture.")
   require(expected_reader_identity[0] == str(PORT) and Path(expected_reader_identity[1]) == fixture.data
           and Path(expected_reader_identity[2]) == fixture.socket
           and expected_reader_identity[3:5] == [f"{READER}@127.0.0.1", SCHEMA]
           and expected_reader_identity[5].startswith("10.5.29-MariaDB")
           and set(expected_reader_identity[6].split(",")) == set(db.MODE.split(","))
           and expected_reader_identity[7:] == ["1", "1"],
           "Saved reader identity does not match the isolated fixture.")
   require(expected_writer_grants ==
           f"GRANT SELECT, INSERT, UPDATE, CREATE, DROP, INDEX, ALTER ON `{SCHEMA}`.* "
           f"TO `{MIGRATOR}`@`127.0.0.1`\n",
           "Saved migrator grants differ; preserve fixture and stop.")
   require(expected_reader_grants ==
           f"GRANT SELECT ON `{SCHEMA}`.* TO `{READER}`@`127.0.0.1`\n",
           "Saved reader grants differ; preserve fixture and stop.")

   EVIDENCE_ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
   db.private_directory(EVIDENCE_ROOT)
   stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"-{os.getpid()}"
   EVIDENCE = EVIDENCE_ROOT / f"native-lifecycle-{stamp}"
   EVIDENCE.mkdir(mode=0o700, exist_ok=False)
   db.private_directory(EVIDENCE)
   write_text(EVIDENCE / "fixture-marker.json", json.dumps(marker, indent=2) + "\n")
   write_text(EVIDENCE / "migrator-identity.json", json.dumps(expected_identity, indent=2) + "\n")
   write_text(EVIDENCE / "reader-identity.json", json.dumps(expected_reader_identity, indent=2) + "\n")
   write_text(EVIDENCE / "migrator-grants.txt", expected_writer_grants)
   write_text(EVIDENCE / "reader-grants.txt", expected_reader_grants)

   environment_directory = EVIDENCE / "environment"
   environment_report = subprocess.run(
      ["bash", str(REPO / "scripts/environment-report.sh"), "--build-dir", str(REPO / "build"),
       "--output-dir", str(environment_directory), "--context", "milestone-1.4-stage-e-linux-native"],
      cwd=REPO, env=db.CLIENT_ENV, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
   (EVIDENCE / "environment-report.stdout").write_bytes(environment_report.stdout)
   (EVIDENCE / "environment-report.stderr").write_bytes(environment_report.stderr)
   write_text(EVIDENCE / "environment-report.exit", f"{environment_report.returncode}\n")
   require(environment_report.returncode == 0,
           f"Environment report failed with exit {environment_report.returncode}; no database access started.")

   fixture.guard()

   credential_store = credential_module.CredentialStore(EVIDENCE_ROOT / "credential-cache")
   accounts = (MIGRATOR, READER)
   expected_identities = {MIGRATOR: expected_identity, READER: expected_reader_identity}

   def identify(account, secret):
      observed = fixture.identify(account, secret)
      require(observed == expected_identities[account],
              f"Live identity differs for {account} on port {PORT}.")
      return observed

   if options.execute_new_after_verified_partial_failure:
      mode_text = "verified new additive probe after a preserved partial failure"
   elif options.continue_after_verified_daily_receipt_failure:
      mode_text = "verified lifecycle continuation after preserved schema-4 daily receipt failure"
   elif options.continue_after_verified_completion_redo_crash:
      mode_text = "verified continuation after preserved completion undo/redo crash"
   elif options.resume_after_verified_missing_task_continuation:
      mode_text = "verified no-write continuation resume after preserved missing-Task rejection"
   elif prior_record:
      mode_text = "verified pre-write continuation"
   else:
      mode_text = "native fixture probe"
   print(f"Milestone 1.4, Stage E, Step 7: preflighting {mode_text} credentials on port 34152.", flush=True)
   try:
      secrets = credential_store.preflight(
         f"TaskCompass-Milestone-1.4-Stage-E-port-{PORT}", accounts, identify,
         remember=options.remember_credentials)
   except RuntimeError as error:
      raise RuntimeError(f"Fixture credential preflight stopped for port {PORT}: {error}") from None

   for account, expected in ((MIGRATOR, "SELECT, INSERT, UPDATE, CREATE, DROP, INDEX, ALTER"),
                             (READER, "SELECT")):
      output = fixture.sql("SHOW GRANTS;", account, secrets[account])
      observed = grants.verifyGrants(output, account, SCHEMA, expected)
      stored = expected_writer_grants if account == MIGRATOR else expected_reader_grants
      require(observed == stored, f"Live grants differ for {account} on port {PORT}; no write was attempted.")

   backup = EVIDENCE / "schema4-before.sql"
   rows_before_path = EVIDENCE / "schema4-rows-before.sql"
   for destination, rows_only in ((backup, False), (rows_before_path, True)):
      fixture.dump(READER, secrets[READER], destination, rows_only=rows_only)
      write_text(destination.with_suffix(destination.suffix + ".sha256"), sha256(destination) + "\n")
      require(destination.is_file() and destination.stat().st_size > 0,
              f"Fixture backup is empty; do not start the lifecycle probe: {destination}.")
   before = inserted_rows(rows_before_path)
   require(before, "Row-only backup contains no rows; do not start the lifecycle probe.")
   prior_attempts = []
   if prior_record is not None:
      require_same_row_baseline(rows_before_path, prior_rows_path)
      write_text(EVIDENCE / "prior-checkpoint.json",
                 json.dumps(prior_state, indent=2, sort_keys=True) + "\n")
      prior_attempts = list(prior_record.get("priorAttempts", [])) + [prior_record]
   write_text(EVIDENCE / "stage-e-checkpoint.json", json.dumps(
      {"status": "RUNNING", "runId": stamp, "possibleWriteStarted": True,
       "evidenceDirectory": EVIDENCE.name,
       "priorAttempts": [attempt.get("runId") for attempt in prior_attempts]}, indent=2) + "\n")
   state = {"milestone": "1.4", "stage": "E", "steps": {"7": {
      "status": "RUNNING", "runId": stamp, "possibleWriteStarted": True,
      "evidenceDirectory": EVIDENCE.name,
      "rowBackupSha256": sha256(rows_before_path),
      "fullBackupSha256": sha256(backup), "priorAttempts": prior_attempts}}}
   state_temp = state_path.with_name(state_path.name + ".stage-e-new")
   require(not state_temp.exists() and not state_temp.is_symlink(),
           f"Interrupted checkpoint update exists; preserve it: {state_temp}.")
   with state_temp.open("x", encoding="utf-8", newline="\n") as stream:
      json.dump(state, stream, indent=2, sort_keys=True)
      stream.write("\n")
   os.replace(state_temp, state_path)
   db.private_directory(EVIDENCE_ROOT)

   operation_run_id, is_daily_resume, is_crash_resume, expected_delta = lifecycle_plan(
      options, original_probe_evidence, stamp)
   is_timestamp_resume = options.continue_after_verified_done_for_now_timestamp_failure
   is_undo_conflict_resume = options.continue_after_verified_done_for_now_undo_conflict
   if is_timestamp_resume:
      expected_delta = collections.Counter({"Allocation": 1, "WorkEntry": 1,
                                            "CommandRecord": 3, "LocalChange": 3})
   elif is_undo_conflict_resume:
      expected_delta = collections.Counter({"Allocation": 1, "WorkEntry": 3,
                                            "CommandRecord": 3, "LocalChange": 3})
   write_text(EVIDENCE / "operation-plan.json", json.dumps({
      "attemptId": stamp, "operationId": operation_run_id,
      "continuation": "done-for-now-undo-conflict" if is_undo_conflict_resume else
                      "done-for-now-timestamp" if is_timestamp_resume else
                      "daily-receipt" if is_daily_resume else "completion-redo" if is_crash_resume else "fresh",
      "expectedAddedRows": dict(sorted(expected_delta.items())),
      "port": PORT, "schema": SCHEMA}, indent=2, sort_keys=True) + "\n")
   environment = db.CLIENT_ENV.copy()
   environment.update({
      "TASKCOMPASS_PHASE14_TEST_DB_ISOLATED": "1",
      "TASKCOMPASS_PHASE14_TEST_DB_HOST": "127.0.0.1",
      "TASKCOMPASS_PHASE14_TEST_DB_PORT": str(PORT),
      "TASKCOMPASS_PHASE14_TEST_DB_NAME": SCHEMA,
      "TASKCOMPASS_PHASE14_TEST_DB_USER": MIGRATOR,
      "TASKCOMPASS_PHASE14_TEST_DB_PASSWORD": secrets[MIGRATOR],
      "TASKCOMPASS_PHASE14_EXPECTED_PORT": str(PORT),
      "TASKCOMPASS_PHASE14_EXPECTED_DATADIR": str(fixture.data),
      "TASKCOMPASS_PHASE14_EXPECTED_SERVER_PREFIX": expected_identity[5],
      "TASKCOMPASS_PHASE14_STAGE_E_RUN_ID": operation_run_id,
   })
   if is_daily_resume:
      environment["TASKCOMPASS_PHASE14_STAGE_E_CONTINUE_DAILY_RECEIPT"] = "1"
   if is_crash_resume:
      environment["TASKCOMPASS_PHASE14_STAGE_E_CONTINUE_COMPLETION_REDO"] = "1"
   if is_timestamp_resume:
      environment["TASKCOMPASS_PHASE14_STAGE_E_CONTINUE_DONE_FOR_NOW_TIMESTAMP"] = "1"
   if is_undo_conflict_resume:
      environment["TASKCOMPASS_PHASE14_STAGE_E_CONTINUE_DONE_FOR_NOW_UNDO_CONFLICT"] = "1"
   if is_daily_resume or is_crash_resume or is_timestamp_resume or is_undo_conflict_resume:
      print(f"Step 7: continuing remaining lifecycle operations for run {operation_run_id}; "
            "no earlier commands will be replayed.", flush=True)
   else:
      print("Step 7: executing one schema 4 rollback and lifecycle probe; no restore or cleanup will follow.",
            flush=True)
   result = run_probe_with_progress(EVIDENCE / "lifecycle-progress.log", environment)
   secret_values = (secrets[MIGRATOR].encode("utf-8"), secrets[READER].encode("utf-8"))
   stdout = result.stdout
   stderr = result.stderr
   for secret in secret_values:
      stdout = stdout.replace(secret, b"[REDACTED]")
      stderr = stderr.replace(secret, b"[REDACTED]")
   (EVIDENCE / "probe.stdout").write_bytes(stdout)
   (EVIDENCE / "probe.stderr").write_bytes(stderr)
   write_text(EVIDENCE / "probe.exit", f"{result.returncode}\n")

   # Read-only inspection only; a failed/uncertain probe is never replayed or cleaned up.
   require(fixture.identify(READER, secrets[READER]) == expected_reader_identity,
           "Post-probe reader identity changed; preserve fixture and stop.")
   after_path = EVIDENCE / "schema4-rows-after.sql"
   fixture.dump(READER, secrets[READER], after_path, rows_only=True)
   after = inserted_rows(after_path)
   if is_timestamp_resume or is_undo_conflict_resume:
      delta, updated_tasks, updated_allocations = semantic_resume_delta(
         rows_before_path, after_path, operation_run_id, allow_allocation_update=True)
      preserved = updated_allocations == 1 or after == before
   else:
      preserved = all(after[row] >= count for row, count in before.items())
      delta = collections.Counter()
      for (table, _row), count in (after - before).items():
         delta[table] += count
      updated_tasks = updated_allocations = 0
   combined_delta = collections.Counter()
   combined_preserved = True
   if is_daily_resume or is_crash_resume or is_timestamp_resume or is_undo_conflict_resume:
      original_rows = inserted_rows(original_probe_evidence / "schema4-rows-before.sql")
      combined_preserved = all(after[row] >= count for row, count in original_rows.items())
      for (table, _row), count in (after - original_rows).items():
         combined_delta[table] += count
   expected_combined = (collections.Counter({"Task": 2, "Allocation": 7, "WorkEntry": 5,
                                             "CommandRecord": 17, "LocalChange": 17})
                        if is_undo_conflict_resume else
                        collections.Counter({"Task": 2, "Allocation": 6, "WorkEntry": 2,
                                             "CommandRecord": 16, "LocalChange": 16}))
   combined_passed = (not (options.continue_after_verified_daily_receipt_failure
                           or options.continue_after_verified_completion_redo_crash
                           or options.resume_after_verified_missing_task_continuation
                           or is_timestamp_resume or is_undo_conflict_resume)
                      or (combined_preserved and combined_delta == expected_combined))
   passed = result.returncode == 0 and preserved and delta == expected_delta and combined_passed
   summary = {"result": "PASS" if passed else "FAIL", "milestone": "1.4", "stage": "E",
              "step": 7, "port": PORT, "schema": SCHEMA, "runId": stamp,
              "operationRunId": (prior_record["runId"]
                                 if options.continue_after_verified_daily_receipt_failure else
                                 operation_run_id
                                 if (options.continue_after_verified_completion_redo_crash
                                     or options.resume_after_verified_missing_task_continuation
                                     or is_timestamp_resume or is_undo_conflict_resume) else stamp),
              "probeExit": result.returncode, "preexistingRowsPreserved": preserved,
              "updatedExistingRows": ({**({"Task": updated_tasks} if updated_tasks else {}),
                                       **({"Allocation": updated_allocations} if updated_allocations else {})}),
              "actualAddedRows": dict(sorted(delta.items())),
              "expectedAddedRows": dict(sorted(expected_delta.items())),
              "combinedAddedRows": (dict(sorted(combined_delta.items()))
                                    if (options.continue_after_verified_daily_receipt_failure
                                        or options.continue_after_verified_completion_redo_crash
                                        or options.resume_after_verified_missing_task_continuation
                                        or is_timestamp_resume or is_undo_conflict_resume) else None),
              "expectedCombinedAddedRows": (dict(sorted(expected_combined.items()))
                                            if (options.continue_after_verified_daily_receipt_failure
                                                or options.continue_after_verified_completion_redo_crash
                                                or options.resume_after_verified_missing_task_continuation
                                                or is_timestamp_resume or is_undo_conflict_resume) else None),
              "preexistingRowsPreservedFromOriginalProbeBaseline": combined_preserved,
              "evidenceDirectory": str(EVIDENCE)}
   write_text(EVIDENCE / "row-comparison.json", json.dumps(summary, indent=2) + "\n")
   write_text(EVIDENCE / "stage-e-checkpoint.json", json.dumps(
      {"status": summary["result"], "runId": stamp, "possibleWriteStarted": True,
       "evidenceDirectory": EVIDENCE.name}, indent=2) + "\n")
   hashes = {path.relative_to(EVIDENCE).as_posix(): sha256(path)
             for path in sorted(EVIDENCE.rglob("*")) if path.is_file()}
   state["steps"]["7"] = {"status": summary["result"], "runId": stamp,
                           "possibleWriteStarted": True,
                           "rowBackupSha256": sha256(rows_before_path),
                           "fullBackupSha256": sha256(backup),
                           "evidenceDirectory": EVIDENCE.name, "evidenceSha256": hashes,
                           "priorAttempts": prior_attempts}
   write_text(state_path, json.dumps(state, indent=2, sort_keys=True) + "\n")
   if not passed:
      diagnostic = stderr.decode("utf-8", errors="replace").strip()
      if diagnostic:
         print(f"Lifecycle probe diagnostic (exit {result.returncode}): {diagnostic}",
               file=sys.stderr, flush=True)
      print(f"Observed row additions: {json.dumps(dict(sorted(delta.items())), sort_keys=True)}",
            file=sys.stderr, flush=True)
      print("STOP: preserve fixture/evidence; do not replay or clean up after a possible write.",
            file=sys.stderr)
      return 1
   print("PASS: Stage E native Linux lifecycle, rollback, exact row additions and prior-row preservation.",
         flush=True)
   print(f"Evidence: {EVIDENCE}", flush=True)
   return 0


if __name__ == "__main__":
   try:
      raise SystemExit(main())
   except (EOFError, KeyboardInterrupt, OSError, RuntimeError, subprocess.SubprocessError, ValueError) as error:
      print(f"Stage E, Step 7 stopped: {error}", file=sys.stderr, flush=True)
      if EVIDENCE is not None:
         try:
            with (EVIDENCE / "failure.txt").open("x", encoding="utf-8", newline="\n") as stream:
               stream.write(f"{error}\n")
         except FileExistsError:
            pass
         print(f"Preserve evidence: {EVIDENCE}", file=sys.stderr, flush=True)
      raise SystemExit(1)

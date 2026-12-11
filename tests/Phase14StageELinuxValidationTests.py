#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline safety checks for the Stage E native Linux fixture runner."""

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import json
import os
import shutil
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/phase14/linux-stage-e-native-fixture.py"
SPEC = importlib.util.spec_from_file_location("stage_e_linux_fixture", SCRIPT)
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


class StageELinuxValidationTests(unittest.TestCase):
   def test_actual_nested_continuation_checkpoint_copies_validate_offline(self):
      saved_root = RUNNER.EVIDENCE_ROOT
      saved_state = saved_root / "results.json"
      if not saved_state.is_file():
         self.skipTest("Preserved owner execution checkpoint is unavailable in this checkout")
      recorded = json.loads(saved_state.read_text(encoding="utf-8")).get("steps", {}).get("7", {})
      if recorded.get("runId") != "20261210T175307Z-9432" or recorded.get("status") != "FAIL":
         self.skipTest("The active checkpoint has advanced beyond the historical undo-conflict failure")
      with tempfile.TemporaryDirectory() as directory:
         copied_root = Path(directory) / "evidence"
         shutil.copytree(saved_root, copied_root)
         with patch.object(RUNNER, "EVIDENCE_ROOT", copied_root):
            _state, record, evidence, original = RUNNER.verified_done_for_now_undo_conflict_attempt(
               copied_root / "results.json")
         self.assertEqual(record["status"], "FAIL")
         self.assertEqual(evidence.name, "native-lifecycle-20261210T175307Z-9432")
         self.assertEqual(original.name, "native-lifecycle-20261210T040222Z-54190")
         self.assertEqual(RUNNER.semantic_resume_delta(
            evidence / "schema4-rows-before.sql", evidence / "schema4-rows-after.sql",
            "20261210T040222Z-54190", allow_allocation_update=True),
            ({"Allocation": 1, "CommandRecord": 1, "LocalChange": 1, "WorkEntry": 1}, 0, 1))
         plan = RUNNER.lifecycle_plan(SimpleNamespace(
            continue_after_verified_daily_receipt_failure=False,
            continue_after_verified_completion_redo_crash=True,
            resume_after_verified_missing_task_continuation=False,
            continue_after_verified_done_for_now_timestamp_failure=False,
            continue_after_verified_done_for_now_undo_conflict=True),
            original, "intermediate-attempt")
         self.assertEqual(plan[0], "20261210T040222Z-54190")
         self.assertEqual(dict(plan[3]), {"Allocation": 1, "WorkEntry": 3,
                                         "CommandRecord": 3, "LocalChange": 3})

   def test_latest_undo_conflict_checkpoint_and_nested_timestamp_copy_validate_offline(self):
      saved_root = RUNNER.EVIDENCE_ROOT
      if not (saved_root / "results.json").is_file():
         self.skipTest("Preserved owner execution checkpoint is unavailable in this checkout")
      recorded = json.loads((saved_root / "results.json").read_text(encoding="utf-8")) \
         .get("steps", {}).get("7", {})
      if recorded.get("runId") != "20261210T175307Z-9432" or recorded.get("status") != "FAIL":
         self.skipTest("The active checkpoint has advanced beyond the historical undo-conflict failure")
      with tempfile.TemporaryDirectory() as directory:
         copied_root = Path(directory) / "evidence"
         shutil.copytree(saved_root, copied_root)
         with patch.object(RUNNER, "EVIDENCE_ROOT", copied_root):
            _state, record, evidence, original = RUNNER.verified_done_for_now_undo_conflict_attempt(
               copied_root / "results.json")
         self.assertEqual(record["runId"], "20261210T175307Z-9432")
         self.assertEqual(original.name, "native-lifecycle-20261210T040222Z-54190")
         self.assertEqual((evidence / "lifecycle-progress.log").read_text(encoding="utf-8").splitlines()[-1],
                          "Done for Now undo: begin")
         previous_checkpoint = evidence / "prior-checkpoint.json"
         _state, _prior_record, prior_evidence, _original = RUNNER.verified_done_for_now_timestamp_attempt(
            previous_checkpoint)
         self.assertEqual(prior_evidence.name, "native-lifecycle-20261210T173953Z-8781")
         timestamp_checkpoint = prior_evidence / "prior-checkpoint.json"
         _state, _older_record, timestamp_evidence, _original = RUNNER.verified_done_for_now_timestamp_attempt(
            timestamp_checkpoint)
         self.assertEqual(timestamp_evidence.name, "native-lifecycle-20261210T165505Z-6831")
         self.assertEqual(RUNNER.semantic_resume_delta(
            timestamp_evidence / "schema4-rows-before.sql", timestamp_evidence / "schema4-rows-after.sql",
            "20261210T040222Z-54190"),
            ({"Allocation": 2, "CommandRecord": 4, "LocalChange": 4, "Task": 1}, 1, 0))

   def test_semantic_resume_rejects_extra_task_or_allocation_mutations(self):
      with tempfile.TemporaryDirectory() as directory:
         before = Path(directory) / "before.sql"
         after = Path(directory) / "after.sql"
         before.write_bytes(b"INSERT INTO `Task` VALUES ('task-1','Stage E lifecycle probe op','completed');\n")
         after.write_bytes(b"INSERT INTO `Task` VALUES ('task-1','Stage E lifecycle probe op','active');\n"
                           b"INSERT INTO `Task` VALUES ('task-2','Stage E lifecycle probe op repeatable','active');\n"
                           b"INSERT INTO `Allocation` VALUES ('allocation-1','active');\n")
         self.assertEqual(RUNNER.semantic_resume_delta(before, after, "op"),
                          ({"Allocation": 1, "Task": 1}, 1, 0))
         after.write_bytes(after.read_bytes() +
                           b"INSERT INTO `Task` VALUES ('task-3','unexpected','active');\n")
         with self.assertRaisesRegex(RuntimeError, "unexpected pre-existing Task"):
            RUNNER.semantic_resume_delta(before, after, "op")

   def test_done_for_now_semantic_diff_counts_source_update_separately(self):
      with tempfile.TemporaryDirectory() as directory:
         before = Path(directory) / "before.sql"
         after = Path(directory) / "after.sql"
         before.write_bytes(b"INSERT INTO `Allocation` VALUES ('source','allocated');\n")
         after.write_bytes(b"INSERT INTO `Allocation` VALUES ('source','satisfied');\n"
                           b"INSERT INTO `Allocation` VALUES ('successor','unallocated');\n"
                           b"INSERT INTO `WorkEntry` VALUES ('work');\n")
         self.assertEqual(RUNNER.semantic_resume_delta(
            before, after, "op", allow_allocation_update=True),
            ({"Allocation": 1, "WorkEntry": 1}, 0, 1))

   def test_verified_resume_accepts_only_exact_prewrite_identity_failure(self):
      with tempfile.TemporaryDirectory() as directory:
         evidence_root = Path(directory) / "evidence"
         evidence = evidence_root / "native-lifecycle-prior"
         evidence.mkdir(parents=True)
         before = b"INSERT INTO `Task` VALUES ('a');\n"
         for name, content in {
            "fixture-marker.json": json.dumps({"port": 34152,
               "schema": "taskcompass_phase14_test", "datadir": "/fixture/data"}).encode("utf-8"),
            "probe.exit": b"1\n",
            "probe.stdout": b"",
            "probe.stderr": b"STOP: Explicit isolated fixture port, datadir and server version are required.\n",
            "schema4-rows-before.sql": before,
            "schema4-rows-after.sql": before,
         }.items():
            (evidence / name).write_bytes(content)
         checksum = RUNNER.sha256(evidence / "schema4-rows-before.sql")
         (evidence / "schema4-rows-before.sql.sha256").write_text(checksum + "\n", encoding="utf-8")
         full_backup = evidence / "schema4-before.sql"
         full_backup.write_bytes(b"-- isolated fixture backup\n")
         full_checksum = RUNNER.sha256(full_backup)
         (evidence / "schema4-before.sql.sha256").write_text(full_checksum + "\n", encoding="utf-8")
         (evidence / "row-comparison.json").write_text(json.dumps({
            "result": "FAIL", "actualAddedRows": {}, "preexistingRowsPreserved": True}), encoding="utf-8")
         record = {"status": "FAIL", "runId": "prior-run", "possibleWriteStarted": True,
                   "evidenceDirectory": evidence.name, "rowBackupSha256": checksum,
                   "fullBackupSha256": full_checksum}
         (evidence / "stage-e-checkpoint.json").write_text(json.dumps({
            "status": "FAIL", "runId": "prior-run", "possibleWriteStarted": True,
            "evidenceDirectory": evidence.name}), encoding="utf-8")
         record["evidenceSha256"] = {
            path.relative_to(evidence).as_posix(): RUNNER.sha256(path)
            for path in evidence.iterdir() if path.is_file()}
         state_path = evidence_root / "results.json"
         state_path.write_text(json.dumps({"milestone": "1.4", "stage": "E",
                                           "steps": {"7": record}}), encoding="utf-8")
         with patch.object(RUNNER, "EVIDENCE_ROOT", evidence_root):
            _state, actual_record, actual_evidence = RUNNER.verified_prewrite_identity_attempt(state_path)
         self.assertEqual(actual_record["runId"], "prior-run")
         self.assertEqual(actual_evidence, evidence)
         (evidence / "probe.stderr").write_bytes(b"different failure\n")
         with patch.object(RUNNER, "EVIDENCE_ROOT", evidence_root):
            with self.assertRaisesRegex(RuntimeError, "evidence changed"):
               RUNNER.verified_prewrite_identity_attempt(state_path)

   def test_verified_resume_requires_current_fixture_rows_to_match_baseline(self):
      with tempfile.TemporaryDirectory() as directory:
         current = Path(directory) / "current.sql"
         prior = Path(directory) / "prior.sql"
         prior.write_bytes(b"INSERT INTO `Task` VALUES ('a');\n")
         current.write_bytes(prior.read_bytes())
         RUNNER.require_same_row_baseline(current, prior)
         current.write_bytes(prior.read_bytes() + b"INSERT INTO `Task` VALUES ('b');\n")
         with self.assertRaisesRegex(RuntimeError, "differ from the preserved pre-write baseline"):
            RUNNER.require_same_row_baseline(current, prior)

   def test_new_probe_requires_exact_preserved_partial_stale_revision_attempt(self):
      with tempfile.TemporaryDirectory() as directory:
         evidence_root = Path(directory) / "evidence"
         evidence = evidence_root / "native-lifecycle-prior"
         evidence.mkdir(parents=True)
         before = b"INSERT INTO `Task` VALUES ('original');\n"
         after = before + b"INSERT INTO `Task` VALUES ('partial');\n"
         after += b"INSERT INTO `Allocation` VALUES ('a');\n" * 2
         after += b"INSERT INTO `CommandRecord` VALUES ('c');\n" * 5
         after += b"INSERT INTO `LocalChange` VALUES ('l');\n" * 5
         (evidence / "fixture-marker.json").write_text(json.dumps({
            "port": 34152, "schema": "taskcompass_phase14_test"}), encoding="utf-8")
         (evidence / "probe.exit").write_bytes(b"1\n")
         (evidence / "probe.stdout").write_bytes(b"")
         (evidence / "probe.stderr").write_bytes(
            b"STOP: Record changed or is unavailable. Refresh before retrying.\n")
         (evidence / "schema4-rows-before.sql").write_bytes(before)
         (evidence / "schema4-rows-after.sql").write_bytes(after)
         row_hash = RUNNER.sha256(evidence / "schema4-rows-before.sql")
         (evidence / "schema4-rows-before.sql.sha256").write_text(row_hash + "\n", encoding="utf-8")
         full = evidence / "schema4-before.sql"
         full.write_bytes(b"-- full backup\n")
         full_hash = RUNNER.sha256(full)
         (evidence / "schema4-before.sql.sha256").write_text(full_hash + "\n", encoding="utf-8")
         comparison = {"result": "FAIL", "actualAddedRows": {
            "Allocation": 2, "CommandRecord": 5, "LocalChange": 5, "Task": 1},
            "preexistingRowsPreserved": True, "probeExit": 1, "port": 34152,
            "schema": "taskcompass_phase14_test"}
         (evidence / "row-comparison.json").write_text(json.dumps(comparison), encoding="utf-8")
         record = {"status": "FAIL", "runId": "partial-run", "possibleWriteStarted": True,
                   "evidenceDirectory": evidence.name, "rowBackupSha256": row_hash,
                   "fullBackupSha256": full_hash}
         (evidence / "stage-e-checkpoint.json").write_text(json.dumps({
            "status": "FAIL", "runId": "partial-run", "possibleWriteStarted": True,
            "evidenceDirectory": evidence.name}), encoding="utf-8")
         record["evidenceSha256"] = {
            path.relative_to(evidence).as_posix(): RUNNER.sha256(path)
            for path in evidence.iterdir() if path.is_file()}
         state_path = evidence_root / "results.json"
         state_path.write_text(json.dumps({"milestone": "1.4", "stage": "E",
                                           "steps": {"7": record}}), encoding="utf-8")
         with patch.object(RUNNER, "EVIDENCE_ROOT", evidence_root):
            _state, actual_record, actual_evidence = RUNNER.verified_stale_revision_attempt(state_path)
         self.assertEqual(actual_record["runId"], "partial-run")
         self.assertEqual(actual_evidence, evidence)
         comparison["actualAddedRows"]["Task"] = 2
         (evidence / "row-comparison.json").write_text(json.dumps(comparison), encoding="utf-8")
         record["evidenceSha256"]["row-comparison.json"] = RUNNER.sha256(evidence / "row-comparison.json")
         state_path.write_text(json.dumps({"milestone": "1.4", "stage": "E",
                                           "steps": {"7": record}}), encoding="utf-8")
         with patch.object(RUNNER, "EVIDENCE_ROOT", evidence_root):
            with self.assertRaisesRegex(RuntimeError, "known partial attempt"):
               RUNNER.verified_stale_revision_attempt(state_path)

   def test_lifecycle_continuation_requires_exact_schema4_daily_receipt_failure(self):
      with tempfile.TemporaryDirectory() as directory:
         evidence_root = Path(directory) / "evidence"
         evidence = evidence_root / "native-lifecycle-daily-failure"
         evidence.mkdir(parents=True)
         before = b"INSERT INTO `Task` VALUES ('baseline');\n"
         after = before + b"INSERT INTO `Task` VALUES ('partial');\n"
         after += b"INSERT INTO `Allocation` VALUES ('a');\n" * 3
         after += b"INSERT INTO `CommandRecord` VALUES ('c');\n" * 6
         after += b"INSERT INTO `LocalChange` VALUES ('l');\n" * 6
         (evidence / "fixture-marker.json").write_text(json.dumps({
            "port": 34152, "schema": "taskcompass_phase14_test"}), encoding="utf-8")
         (evidence / "probe.exit").write_bytes(b"1\n")
         (evidence / "probe.stdout").write_bytes(b"")
         (evidence / "probe.stderr").write_bytes(b"STOP: Daily receipts require a schema-3 task.\n")
         (evidence / "schema4-rows-before.sql").write_bytes(before)
         (evidence / "schema4-rows-after.sql").write_bytes(after)
         row_hash = RUNNER.sha256(evidence / "schema4-rows-before.sql")
         (evidence / "schema4-rows-before.sql.sha256").write_text(row_hash + "\n", encoding="utf-8")
         full = evidence / "schema4-before.sql"
         full.write_bytes(b"-- full backup\n")
         full_hash = RUNNER.sha256(full)
         (evidence / "schema4-before.sql.sha256").write_text(full_hash + "\n", encoding="utf-8")
         comparison = {"result": "FAIL", "actualAddedRows": {
            "Allocation": 3, "CommandRecord": 6, "LocalChange": 6, "Task": 1},
            "preexistingRowsPreserved": True, "probeExit": 1, "port": 34152,
            "schema": "taskcompass_phase14_test"}
         (evidence / "row-comparison.json").write_text(json.dumps(comparison), encoding="utf-8")
         record = {"status": "FAIL", "runId": "daily-failure", "possibleWriteStarted": True,
                   "evidenceDirectory": evidence.name, "rowBackupSha256": row_hash,
                   "fullBackupSha256": full_hash}
         (evidence / "stage-e-checkpoint.json").write_text(json.dumps({
            "status": "FAIL", "runId": "daily-failure", "possibleWriteStarted": True,
            "evidenceDirectory": evidence.name}), encoding="utf-8")
         record["evidenceSha256"] = {
            path.relative_to(evidence).as_posix(): RUNNER.sha256(path)
            for path in evidence.iterdir() if path.is_file()}
         state_path = evidence_root / "results.json"
         state_path.write_text(json.dumps({"milestone": "1.4", "stage": "E",
                                           "steps": {"7": record}}), encoding="utf-8")
         with patch.object(RUNNER, "EVIDENCE_ROOT", evidence_root):
            _state, actual_record, actual_evidence = RUNNER.verified_daily_receipt_failure_attempt(state_path)
         self.assertEqual(actual_record["runId"], "daily-failure")
         self.assertEqual(actual_evidence, evidence)

   def test_completion_redo_crash_requires_exact_preserved_rows_and_prior_checkpoint(self):
      with tempfile.TemporaryDirectory() as directory:
         evidence_root = Path(directory) / "evidence"
         evidence = evidence_root / "native-lifecycle-crash"
         evidence.mkdir(parents=True)
         original = evidence_root / "native-lifecycle-20261210T040222Z-54190"
         original.mkdir()
         baseline = b"INSERT INTO `Task` VALUES ('original');\n"
         before = baseline + b"INSERT INTO `Task` VALUES ('probe-active');\n"
         before += b"INSERT INTO `Allocation` VALUES ('a-rescheduled');\n"
         before += b"INSERT INTO `Allocation` VALUES ('a-cancelled');\n"
         before += b"INSERT INTO `Allocation` VALUES ('a-unallocated');\n"
         before += b"INSERT INTO `CommandRecord` VALUES ('c%d');\n" * 6
         before += b"INSERT INTO `LocalChange` VALUES ('l%d');\n" * 6
         after = baseline + b"INSERT INTO `Task` VALUES ('probe-completed');\n"
         after += b"INSERT INTO `Allocation` VALUES ('a-rescheduled');\n"
         after += b"INSERT INTO `Allocation` VALUES ('a-cancelled');\n"
         after += b"INSERT INTO `Allocation` VALUES ('a-satisfied');\n"
         after += b"INSERT INTO `CommandRecord` VALUES ('c%d');\n" * 9
         after += b"INSERT INTO `LocalChange` VALUES ('l%d');\n" * 9
         after += b"INSERT INTO `WorkEntry` VALUES ('w1');\n"
         (original / "schema4-rows-before.sql").write_bytes(baseline)
         (original / "schema4-rows-after.sql").write_bytes(before)
         (evidence / "fixture-marker.json").write_text(json.dumps({
            "port": 34152, "schema": "taskcompass_phase14_test",
            "datadir": str(RUNNER.FIXTURE_PARENT / "34152" / "data")}), encoding="utf-8")
         (evidence / "probe.exit").write_bytes(b"-11\n")
         (evidence / "probe.stdout").write_bytes(b"")
         (evidence / "probe.stderr").write_bytes(b"")
         (evidence / "schema4-rows-before.sql").write_bytes(before)
         (evidence / "schema4-rows-after.sql").write_bytes(after)
         row_hash = RUNNER.sha256(evidence / "schema4-rows-before.sql")
         (evidence / "schema4-rows-before.sql.sha256").write_text(row_hash + "\n", encoding="utf-8")
         full = evidence / "schema4-before.sql"
         full.write_bytes(b"-- full backup\n")
         full_hash = RUNNER.sha256(full)
         (evidence / "schema4-before.sql.sha256").write_text(full_hash + "\n", encoding="utf-8")
         (evidence / "row-comparison.json").write_text(json.dumps({
            "result": "FAIL", "probeExit": -11, "port": 34152,
            "schema": "taskcompass_phase14_test",
            "actualAddedRows": {"Allocation": 1, "CommandRecord": 3,
               "LocalChange": 3, "Task": 1, "WorkEntry": 1},
            "combinedAddedRows": {"Allocation": 3, "CommandRecord": 9,
               "LocalChange": 9, "Task": 1, "WorkEntry": 1},
            "preexistingRowsPreservedFromOriginalProbeBaseline": True}), encoding="utf-8")
         (evidence / "prior-checkpoint.json").write_text("{}\n", encoding="utf-8")
         record = {"status": "FAIL", "runId": "crash-run", "possibleWriteStarted": True,
                   "evidenceDirectory": evidence.name, "rowBackupSha256": row_hash,
                   "fullBackupSha256": full_hash}
         (evidence / "stage-e-checkpoint.json").write_text(json.dumps({
            "status": "FAIL", "runId": "crash-run", "possibleWriteStarted": True,
            "evidenceDirectory": evidence.name}), encoding="utf-8")
         record["evidenceSha256"] = {
            path.relative_to(evidence).as_posix(): RUNNER.sha256(path)
            for path in evidence.iterdir() if path.is_file()}
         state_path = evidence_root / "results.json"
         state_path.write_text(json.dumps({"milestone": "1.4", "stage": "E",
                                           "steps": {"7": record}}), encoding="utf-8")
         original_record = {"runId": "20261210T040222Z-54190"}
         with patch.object(RUNNER, "EVIDENCE_ROOT", evidence_root), \
              patch.object(RUNNER, "verified_daily_receipt_failure_attempt",
                           return_value=({}, original_record, original)):
            _state, actual_record, actual_evidence, original_evidence = \
               RUNNER.verified_completion_redo_crash_attempt(state_path)
         self.assertEqual(actual_record["runId"], "crash-run")
         self.assertEqual(actual_evidence, evidence)
         self.assertEqual(original_evidence, original)

   def test_missing_task_resume_requires_exact_no_write_and_embedded_crash_checkpoint(self):
      with tempfile.TemporaryDirectory() as directory:
         evidence_root = Path(directory) / "evidence"
         evidence = evidence_root / "native-lifecycle-missing-task"
         evidence.mkdir(parents=True)
         previous = evidence_root / "native-lifecycle-20261210T070151Z-58711"
         previous.mkdir()
         original = evidence_root / "native-lifecycle-20261210T040222Z-54190"
         original.mkdir()
         rows = b"INSERT INTO `Task` VALUES ('same rows');\n"
         (previous / "schema4-rows-after.sql").write_bytes(rows)
         (original / "schema4-rows-before.sql").write_bytes(b"INSERT INTO `Task` VALUES ('original');\n")
         (evidence / "fixture-marker.json").write_text(json.dumps({
            "port": 34152, "schema": "taskcompass_phase14_test",
            "datadir": str(RUNNER.FIXTURE_PARENT / "34152" / "data")}), encoding="utf-8")
         (evidence / "probe.exit").write_bytes(b"1\n")
         (evidence / "probe.stdout").write_bytes(b"")
         (evidence / "probe.stderr").write_bytes(
            b"STOP: Preserved partial lifecycle Task is missing or has an unexpected state.\n")
         (evidence / "schema4-rows-before.sql").write_bytes(rows)
         (evidence / "schema4-rows-after.sql").write_bytes(rows)
         row_hash = RUNNER.sha256(evidence / "schema4-rows-before.sql")
         (evidence / "schema4-rows-before.sql.sha256").write_text(row_hash + "\n", encoding="utf-8")
         full = evidence / "schema4-before.sql"
         full.write_bytes(b"-- full backup\n")
         full_hash = RUNNER.sha256(full)
         (evidence / "schema4-before.sql.sha256").write_text(full_hash + "\n", encoding="utf-8")
         (evidence / "row-comparison.json").write_text(json.dumps({
            "result": "FAIL", "probeExit": 1, "port": 34152,
            "schema": "taskcompass_phase14_test", "actualAddedRows": {},
            "preexistingRowsPreserved": True,
            "combinedAddedRows": {"Allocation": 3, "CommandRecord": 9,
               "LocalChange": 9, "Task": 1, "WorkEntry": 1}}), encoding="utf-8")
         (evidence / "prior-checkpoint.json").write_text("{}\n", encoding="utf-8")
         record = {"status": "FAIL", "runId": "missing-task-run", "possibleWriteStarted": True,
                   "evidenceDirectory": evidence.name, "rowBackupSha256": row_hash,
                   "fullBackupSha256": full_hash}
         (evidence / "stage-e-checkpoint.json").write_text(json.dumps({
            "status": "FAIL", "runId": "missing-task-run", "possibleWriteStarted": True,
            "evidenceDirectory": evidence.name}), encoding="utf-8")
         record["evidenceSha256"] = {
            path.relative_to(evidence).as_posix(): RUNNER.sha256(path)
            for path in evidence.iterdir() if path.is_file()}
         state_path = evidence_root / "results.json"
         state_path.write_text(json.dumps({"milestone": "1.4", "stage": "E",
                                           "steps": {"7": record}}), encoding="utf-8")
         previous_record = {"runId": "20261210T070151Z-58711"}
         with patch.object(RUNNER, "EVIDENCE_ROOT", evidence_root), \
              patch.object(RUNNER, "verified_completion_redo_crash_attempt",
                           return_value=({}, previous_record, previous, original)):
            _state, actual_record, actual_evidence, actual_original = \
               RUNNER.verified_missing_task_continuation_attempt(state_path)
         self.assertEqual(actual_record["runId"], "missing-task-run")
         self.assertEqual(actual_evidence, evidence)
         self.assertEqual(actual_original, original)

   def test_shared_adapter_is_pinned_to_phase14_schema(self):
      adapter = SimpleNamespace(SCHEMA="taskcompass_phase13_test")
      configured = RUNNER.configure_database_adapter(adapter)
      self.assertIs(configured, adapter)
      self.assertEqual(adapter.SCHEMA, "taskcompass_phase14_test")

   def test_readiness_adopts_only_exact_listener_with_preserved_fixture_markers(self):
      adapter = RUNNER.load_helper(
         "stage_e_readiness_test", ROOT / "scripts/phase13/linux-db-validation.py")
      with tempfile.TemporaryDirectory() as directory:
         root = Path(directory) / "34152"
         root.mkdir()
         data = root / "data"
         data.mkdir()
         config = root / "server.cnf"
         config.write_text("fixture config\n", encoding="utf-8")
         server = Path(directory) / "mariadbd"
         pid = "51975"
         (root / "server.pid.stale-run").write_text(pid + "\n", encoding="utf-8")
         stale_socket = root / "server.sock.stale-run"
         stale_socket.write_text("offline socket marker stand-in\n", encoding="utf-8")
         process_root = Path(directory) / "proc"
         process = process_root / pid
         process.mkdir(parents=True)
         (process / "cmdline").write_bytes(
            os.fsencode(server) + b"\0" + os.fsencode(f"--defaults-file={config}") + b"\0")
         # /proc/<pid>/cwd is a Linux kernel symlink. Mock readlink so this
         # offline fixture exercises the identity comparison on Windows
         # without requiring Developer Mode or elevated symlink privileges.
         (process / "cwd").write_text("mock proc cwd", encoding="utf-8")
         rows = (f"LISTEN 0 80 127.0.0.1:34152 0.0.0.0:* "
                 f"users:((\"mariadbd\",pid={pid},fd=24))")
         owner_uid = getattr(process.stat(), "st_uid", 0)
         with patch.object(adapter.os, "readlink", return_value=str(data)), \
              patch.object(adapter.os, "getuid", create=True, return_value=owner_uid), \
              patch.object(adapter.stat, "S_ISSOCK", return_value=True):
            adopted = adapter.verified_stale_listener(
               root, rows, config=config, data=data, server=str(server), process_root=process_root)
         self.assertIsNotNone(adopted)
         self.assertEqual(adopted["pid"], pid)
         self.assertEqual((root / "server.pid.stale-run").read_text(encoding="utf-8"), pid + "\n")
         with patch.object(adapter.os, "readlink", return_value=str(data)), \
              patch.object(adapter.os, "getuid", create=True, return_value=owner_uid), \
              patch.object(adapter.stat, "S_ISSOCK", return_value=True):
            self.assertIsNone(adapter.verified_stale_listener(
               root, rows.replace(f"pid={pid}", "pid=51976"), config=config, data=data,
               server=str(server), process_root=process_root))
         (process / "cmdline").write_bytes(b"/unrelated/server\0--defaults-file=other\0")
         with patch.object(adapter.os, "readlink", return_value=str(data)), \
              patch.object(adapter.os, "getuid", create=True, return_value=owner_uid), \
              patch.object(adapter.stat, "S_ISSOCK", return_value=True):
            self.assertIsNone(adapter.verified_stale_listener(
               root, rows, config=config, data=data, server=str(server), process_root=process_root))

   def test_runner_requires_explicit_native_execution_flag_before_fixture_access(self):
      result = subprocess.run([sys.executable, str(SCRIPT)], cwd=ROOT,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
      self.assertEqual(result.returncode, 1)
      output = result.stdout + result.stderr
      self.assertIn(b"Choose exactly one native execution", output)
      self.assertNotIn(b"Fixture 34152:", output)

   def test_runner_rejects_a_probe_binary_older_than_its_source(self):
      source = (ROOT / "scripts/phase14/linux-stage-e-native-fixture.py").read_text(encoding="utf-8")
      self.assertIn("PROBE.stat().st_mtime_ns >= PROBE_SOURCE.stat().st_mtime_ns", source)
      self.assertIn("rebuild it before execution", source)

   def test_row_comparison_detects_exact_new_rows_and_mutated_prior_rows(self):
      with tempfile.TemporaryDirectory() as directory:
         before = Path(directory) / "before.sql"
         after = Path(directory) / "after.sql"
         before.write_bytes(b"INSERT INTO `Task` VALUES ('a');\nINSERT INTO `Task` VALUES ('b');\n")
         after.write_bytes(before.read_bytes() + b"INSERT INTO `Allocation` VALUES ('c');\n")
         before_rows = RUNNER.inserted_rows(before)
         after_rows = RUNNER.inserted_rows(after)
         self.assertTrue(all(after_rows[row] >= count for row, count in before_rows.items()))
         self.assertEqual(RUNNER.row_counts(after_rows - before_rows), {"Allocation": 1})
         after.write_bytes(b"INSERT INTO `Task` VALUES ('a');\nINSERT INTO `Task` VALUES ('changed');\n")
         changed = RUNNER.inserted_rows(after)
         self.assertFalse(all(changed[row] >= count for row, count in before_rows.items()))


if __name__ == "__main__":
   unittest.main()

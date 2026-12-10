#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline safety checks for the Stage E native Linux fixture runner."""

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/phase14/linux-stage-e-native-fixture.py"
SPEC = importlib.util.spec_from_file_location("stage_e_linux_fixture", SCRIPT)
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


class StageELinuxValidationTests(unittest.TestCase):
   def test_verified_resume_accepts_only_exact_prewrite_identity_failure(self):
      with tempfile.TemporaryDirectory() as directory:
         evidence_root = Path(directory) / "evidence"
         evidence = evidence_root / "native-lifecycle-prior"
         evidence.mkdir(parents=True)
         before = b"INSERT INTO `Task` VALUES ('a');\n"
         for name, content in {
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
                   "fullBackupSha256": full_checksum, "port": 34152,
                   "schema": "taskcompass_phase14_test"}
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

   def test_shared_adapter_is_pinned_to_phase14_schema(self):
      adapter = SimpleNamespace(SCHEMA="taskcompass_phase13_test")
      configured = RUNNER.configure_database_adapter(adapter)
      self.assertIs(configured, adapter)
      self.assertEqual(adapter.SCHEMA, "taskcompass_phase14_test")

   def test_runner_requires_explicit_native_execution_flag_before_fixture_access(self):
      result = subprocess.run([sys.executable, str(SCRIPT)], cwd=ROOT,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
      self.assertEqual(result.returncode, 1)
      output = result.stdout + result.stderr
      self.assertIn(b"Choose exactly one native execution", output)
      self.assertNotIn(b"Fixture 34152:", output)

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

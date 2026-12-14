#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline, read-only tests for Stage F native evidence reconciliation."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/phase14/reconcile-stage-f-native-evidence.py"
SPEC = importlib.util.spec_from_file_location("stage_f_reconciler", SCRIPT)
reconciler = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reconciler)
SOURCE_BASE = SCRIPT.parents[2] / "build-phase14-native-resume.H0VIHFwa/stage-f"
RUN = reconciler.EXPECTED_RUN


class StageFNativeEvidenceReconciliationTests(unittest.TestCase):
   def setUp(self):
      self.temp = tempfile.TemporaryDirectory()
      self.base = Path(self.temp.name) / "stage-f"
      self.base.mkdir()
      source_state = json.loads((SOURCE_BASE / "results.json").read_text(encoding="utf-8"))
      record = source_state["steps"]["6"]
      self.evidence_rel = record["evidenceDirectory"]
      shutil.copytree(SOURCE_BASE / self.evidence_rel, self.base / self.evidence_rel)
      (self.base / "results.json").write_text(json.dumps(source_state), encoding="utf-8")

   def tearDown(self):
      self.temp.cleanup()

   def test_actual_preserved_checkpoint_reconciles_without_changing_original_fail(self):
      state_before = (self.base / "results.json").read_bytes()
      report = reconciler.reconcile(self.base, RUN)
      self.assertEqual(report["result"], "PASS")
      self.assertEqual(report["originalCheckpointStatusPreserved"], "FAIL")
      self.assertFalse(report["nativeProcessSucceeded"])
      self.assertEqual((self.base / "results.json").read_bytes(), state_before)

   def test_sealed_evidence_tampering_fails_closed(self):
      evidence = self.base / self.evidence_rel
      with (evidence / "schema4-rows-after.sql").open("ab") as stream:
         stream.write(b"\n")
      with self.assertRaisesRegex(ValueError, "checksum mismatch"):
         reconciler.reconcile(self.base, RUN)

   def test_rehashed_semantic_context_mutation_fails_closed(self):
      evidence = self.base / self.evidence_rel
      after = evidence / "schema4-rows-after.sql"
      content = after.read_text(encoding="utf-8")
      prefix = "INSERT INTO `Context` VALUES ('" + reconciler.EXPECTED_CONTEXT + "'"
      lines = content.splitlines(keepends=True)
      matches = [i for i, line in enumerate(lines) if line.startswith(prefix)]
      self.assertEqual(len(matches), 1)
      lines[matches[0]] = lines[matches[0]].replace(",2,7654321);", ",2,1);", 1)
      with after.open("w", encoding="utf-8", newline="\n") as stream:
         stream.writelines(lines)
      record = json.loads((self.base / "results.json").read_text(encoding="utf-8"))["steps"]["6"]
      record["evidenceSha256"]["schema4-rows-after.sql"] = reconciler.digest(after)
      (evidence / "schema4-rows-after.sha256").write_text(reconciler.digest(after) + "\n", encoding="utf-8")
      record["evidenceSha256"]["schema4-rows-after.sha256"] = reconciler.digest(evidence / "schema4-rows-after.sha256")
      state = json.loads((self.base / "results.json").read_text(encoding="utf-8"))
      state["steps"]["6"] = record
      (self.base / "results.json").write_text(json.dumps(state), encoding="utf-8")
      with self.assertRaisesRegex(ValueError, "Persisted Context update"):
         reconciler.reconcile(self.base, RUN)

   def test_different_attempt_identity_is_rejected(self):
      with self.assertRaisesRegex(ValueError, "exact preserved native attempt"):
         reconciler.reconcile(self.base, "different-run")


if __name__ == "__main__":
   unittest.main()

#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline safety checks for the Stage E native Linux fixture runner."""

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/phase14/linux-stage-e-native-fixture.py"
SPEC = importlib.util.spec_from_file_location("stage_e_linux_fixture", SCRIPT)
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


class StageELinuxValidationTests(unittest.TestCase):
   def test_runner_requires_explicit_native_execution_flag_before_fixture_access(self):
      result = subprocess.run([sys.executable, str(SCRIPT)], cwd=ROOT,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
      self.assertEqual(result.returncode, 1)
      output = result.stdout + result.stderr
      self.assertIn(b"obtain separate owner approval first", output)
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

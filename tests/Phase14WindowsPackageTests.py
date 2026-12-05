#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline packaging, checkpoint, and credential-vault checks."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
   spec = importlib.util.spec_from_file_location(name, path)
   module = importlib.util.module_from_spec(spec)
   spec.loader.exec_module(module)
   return module


execution = load("phase14_windows_execution", ROOT / "scripts/phase14/WindowsExecution.py")
vaultModule = load("phase14_windows_secret_vault", ROOT / "scripts/phase14/WindowsSecretVault.py")


class WindowsPackageTests(unittest.TestCase):
   def testEightNumberedEntrypointsAndStageOrder(self):
      files = sorted((ROOT / "scripts/phase14").glob("[0-9][0-9]-windows-*.sh"))
      self.assertEqual(len(files), 8)
      for number, path in enumerate(files, 1):
         self.assertTrue(path.stat().st_mode & 0o111, path.name)
         self.assertIn(f'phase14WindowsStage "{number:02d}"', path.read_text(encoding="utf-8"))
      self.assertEqual(tuple(execution.STAGES), tuple(range(1, 9)))
      self.assertEqual(execution.STAGES[6][1], (5,))
      self.assertEqual(execution.STAGES[8][1], (7,))

   def testCompletedCheckpointsSkipAndInterruptedOnesBlock(self):
      self.assertEqual(execution.next_status({"status": "PASS"}, "RUNNING", []), "PASS")
      self.assertEqual(execution.next_status({"status": "RUNNING"}, "RUNNING", ["PASS"]), "BLOCKED")
      self.assertEqual(execution.next_status({"status": "FAIL"}, "RUNNING", ["PASS"]), "BLOCKED")
      self.assertEqual(execution.next_status({"status": "NOT RUN"}, "RUNNING", ["NOT RUN"]), "BLOCKED")
      self.assertEqual(execution.status_summary({"stages": {"1": {"status": "RUNNING"}}})["01"], "BLOCKED")
      self.assertEqual(execution.status_summary({})["08"], "NOT RUN")

   def testRunnerUsesTheModuleEvidenceRoot(self):
      runner = execution.WindowsRehearsal()
      self.assertEqual(runner.stage_path(1), execution.BASE / "evidence" / "01")
      source = (ROOT / "scripts/phase14/WindowsExecution.py").read_text(encoding="utf-8")
      self.assertNotIn("self.BASE", source)

   def testGeneratedColumnGateCoversBothModesAndAllFocusedCases(self):
      sql = (ROOT / "migrations/mariadb/004_AllocationsAndPreferences.sql").read_text(encoding="utf-8")
      statements = [item.strip() for item in sql.split(";") if item.strip()]
      self.assertEqual(len(statements), 11)
      self.assertTrue(statements[2].startswith("CREATE TABLE Allocation ("))
      self.assertIn("ongoingKey INT", sql)
      self.assertIn("contextlessOngoingKey INT", sql)
      self.assertIn("scheduledDayNumber BIGINT", sql)
      self.assertEqual(len(execution.FOCUSED_CASES), 11)
      self.assertIn("PAD_CHAR_TO_FULL_LENGTH", Path(ROOT / "scripts/phase14/WindowsExecution.py")
                    .read_text(encoding="utf-8"))

   def testInitializedDataAclGuardAllowsOnlyApprovedPhase14Generations(self):
      guard = (ROOT / "scripts/phase13/windows-db-guard.ps1").read_text(encoding="utf-8")
      self.assertIn("build-phase14-native-windows", guard)
      self.assertIn("(?:f|g06|g08)", guard)
      self.assertIn("3414[0-9]|3415[0-4]", guard)
      self.assertIn("Unexpected initialized data path", guard)

   def testVaultEncryptsAtRestAndRejectsOverwrite(self):
      with tempfile.TemporaryDirectory() as directory:
         path = Path(directory) / "vault.dpapi"
         transform = lambda value: bytes(item ^ 0xA5 for item in value)
         vault = vaultModule.SecretVault(path, protect=transform, unprotect=transform)
         values = {"isolatedAdministrator": "simple-password", "fixtureAccounts": "another-password"}
         vault.create(values)
         self.assertNotIn(b"simple-password", path.read_bytes())
         self.assertEqual(vault.read(), values)
         with self.assertRaises(RuntimeError):
            vault.create(values)

   def testCredentialPayloadUsesExplicitUtf8AndRejectsBadPayload(self):
      with tempfile.TemporaryDirectory() as directory:
         path = Path(directory) / "vault.dpapi"
         vault = vaultModule.SecretVault(path, protect=lambda value: value,
                                         unprotect=lambda value: b"\xff")
         path.write_bytes(b"encrypted-placeholder")
         with self.assertRaises(UnicodeDecodeError):
            vault.read()


if __name__ == "__main__":
   unittest.main()

#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location(
   "review", Path(__file__).resolve().parents[1] / "scripts/phase14/ReviewBackup.py")
REVIEW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REVIEW)


class ReviewBackupTests(unittest.TestCase):
   def setUp(self):
      root = tempfile.TemporaryDirectory(prefix="TaskCompass 004 café ")
      self.addCleanup(root.cleanup)
      base = Path(root.name)
      self.source, self.restored, self.dump, self.seal = (
         base / file for file in ("source plan.json", "restore plan.json", "dump.sql", "sealed.json"))
      self.plan = {"format": 2, "database": "taskcompass_phase14_test", "port": 34140,
                   "datasetId": "9ebe02cb-872d-4ac0-8a09-ab1027906cd2",
                   "baselineFingerprint": "0" * 64, "sourceDigest": "1" * 64, "migrationChecksum": "2" * 64,
                   "tasks": [{"reason": "café"}]}
      self.write(self.source, self.plan)
      self.write(self.restored, self.plan | {"port": 34141})
      self.dump.write_bytes("-- résumé\r\n".encode("utf-8"))

   def write(self, path, value):
      path.write_bytes((json.dumps(value, ensure_ascii=False) + "\n").encode("utf-8"))

   def allEvidence(self):
      return REVIEW.seal(self.source, self.restored, self.dump, self.seal)

   def testHashesOriginalBytesAndNeverOverwrites(self):
      record = self.allEvidence()
      self.assertEqual(record["backupSha256"], REVIEW.digest(self.dump))
      original = self.seal.read_bytes()
      with self.assertRaises(FileExistsError):
         self.allEvidence()
      self.assertEqual(self.seal.read_bytes(), original)

   def testLogicalDifferenceAndSamePortFailClosed(self):
      for changes in ({"port": 34140}, {"tasks": []}, {"database": "unrelated"}):
         self.write(self.restored, self.plan | {"port": 34141} | changes)
         with self.assertRaises(ValueError):
            self.allEvidence()
         self.assertFalse(self.seal.exists())

   def testFailedBackupAndNoncanonicalPlanAreRejected(self):
      self.dump.write_bytes(b"")
      with self.assertRaises(ValueError):
         self.allEvidence()
      self.dump.write_bytes(b"-- retained dump\n")
      self.restored.write_bytes(self.restored.read_bytes().replace(b"\n", b"\r\n"))
      with self.assertRaises(ValueError):
         self.allEvidence()
      self.assertFalse(self.seal.exists())

   def testSupersededPlansFailEvenWhenBothMatch(self):
      self.write(self.source, self.plan | {"format": 1})
      self.write(self.restored, self.plan | {"format": 1, "port": 34141})
      with self.assertRaises(ValueError):
         self.allEvidence()
      self.assertFalse(self.seal.exists())


if __name__ == "__main__":
   unittest.main()

#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline grant and native probe-result checks without a database client."""
import importlib.util
from pathlib import Path
import unittest


def load(name):
   path = Path(__file__).resolve().parents[1] / "scripts/phase14" / f"{name}.py"
   spec = importlib.util.spec_from_file_location(name, path)
   module = importlib.util.module_from_spec(spec)
   spec.loader.exec_module(module)
   return module


provision = load("ProvisionFixture")
probe = load("Schema4ProbePlan")


class RehearsalChecks(unittest.TestCase):
   def testNativeGrantStylesAndRedaction(self):
      name = provision.MIGRATOR
      schema = "taskcompass_phase14_test"
      privileges = "SELECT, INSERT, UPDATE, CREATE, DROP, INDEX, ALTER"
      for quote in ("'", "`"):
         identity = f"{quote}{name}{quote}@{quote}127.0.0.1{quote}"
         scoped = f"GRANT {privileges} ON `{schema}`.* TO {identity}"
         usage = f"GRANT USAGE ON *.* TO {identity} IDENTIFIED BY PASSWORD '<mock>'"
         self.assertEqual(provision.verifyGrants(scoped + "\r\n" + usage, name, schema, provision.MIGRATION_GRANTS),
                          scoped + "\n")
         for wrong in (scoped + " WITH GRANT OPTION", scoped.replace("SELECT", "SELECT, DELETE"),
                       scoped.replace(schema, "taskcompass_dev"), scoped.replace("127.0.0.1", "localhost")):
            with self.assertRaises(RuntimeError):
               provision.verifyGrants(usage + "\n" + wrong, name, schema, provision.MIGRATION_GRANTS)

      noSpaces = (f"GRANT USAGE ON *.* TO `{name}` @ `127.0.0.1` IDENTIFIED VIA "
                  "mysql_native_password USING '*sensitive-hash';\r\n"
                  f"GRANT SELECT,CREATE,ALTER,INDEX,DROP,INSERT,UPDATE ON `{schema}`.* "
                  f"TO `{name}`@`127.0.0.1`;\r\n")
      self.assertEqual(provision.verifyGrants(noSpaces, name, schema, provision.MIGRATION_GRANTS),
                       noSpaces.splitlines()[1] + "\n")
      self.assertNotIn(b"sensitive-hash", provision.redactGrantOutput(noSpaces).encode("utf-8"))

   def testDefaultPublicTestDatabaseGrantsAreDetected(self):
      grants = ("GRANT SELECT ON `test`.* TO PUBLIC\n"
                "GRANT SELECT ON `test\\_%`.* TO PUBLIC\n"
                "GRANT SELECT ON `taskcompass_phase14_test`.* TO PUBLIC\n")
      self.assertTrue(provision.hasDefaultPublicTestGrants(grants))
      self.assertFalse(provision.hasDefaultPublicTestGrants(
         "GRANT SELECT ON `taskcompass_phase14_test`.* TO PUBLIC\n"))

   def testKnownWindowsInstallerGrantsAreClassifiedWithoutBroadeningFixtureRights(self):
      account = provision.MIGRATOR
      schema = "taskcompass_phase14_test"
      privileges = ", ".join(sorted(provision.WINDOWS_DEFAULT_TEST_PRIVILEGES))
      raw = (f"GRANT USAGE ON *.* TO `{account}`@`127.0.0.1` IDENTIFIED BY PASSWORD '<hash>'\n"
             f"GRANT SELECT, CREATE, ALTER, INDEX, DROP, INSERT, UPDATE ON `{schema}`.* "
             f"TO `{account}`@`127.0.0.1`\n"
             f"GRANT {privileges} ON `test`.* TO PUBLIC\n"
             f"GRANT {privileges} ON `test\\_%`.* TO PUBLIC\n")
      self.assertEqual(provision.verifyWindowsStage02DefaultTestGrants(
         raw, account, schema, provision.MIGRATION_GRANTS).split(" ON ")[0],
         "GRANT SELECT, CREATE, ALTER, INDEX, DROP, INSERT, UPDATE")
      for changed in (raw.replace("CREATE TEMPORARY TABLES", "DELETE"),
                      raw.replace("`test\\_%`", "`other_%`"),
                      raw + "GRANT ALL PRIVILEGES ON *.* TO PUBLIC\n"):
         with self.assertRaises(RuntimeError):
            provision.verifyWindowsStage02DefaultTestGrants(
               changed, account, schema, provision.MIGRATION_GRANTS)

   def testLegacyDesktopCompatibilityAccountIsReadOnly(self):
      name = provision.LEGACY_APP
      schema = "taskcompass_phase13_test"
      identity = f"'{name}'@'127.0.0.1'"
      usage = f"GRANT USAGE ON *.* TO {identity} IDENTIFIED BY PASSWORD '<mock>'"
      scoped = f"GRANT SELECT ON `{schema}`.* TO {identity}"
      self.assertEqual(provision.verifyGrants(usage + "\n" + scoped, name, schema, "SELECT"),
                       scoped + "\n")
      for wrong in (scoped.replace("SELECT", "SELECT, CREATE"),
                    scoped.replace(schema, "taskcompass_dev"),
                    scoped.replace("127.0.0.1", "localhost")):
         with self.assertRaises(RuntimeError):
            provision.verifyGrants(usage + "\n" + wrong, name, schema, "SELECT")

   def testSuccessfulProbesHaveExactRows(self):
      self.assertEqual(set(probe.SUCCESS_ROWS), {name for name, (error, _) in probe.CASES.items() if error == 0})
      expected = probe.SUCCESS_ROWS["fixed-midnight"]
      probe.verifyResult("fixed-midnight", 0, expected.replace(b"\n", b"\r\n"), b"")
      warning = probe.CLIENT_WARNING + b"\r\n"
      probe.verifyResult("different-contexts", 0, b"2\r\n", warning)
      with self.assertRaises(ValueError):
         probe.verifyResult("different-contexts", 0, b"2\n", warning + b"unexpected warning\n")
      for wrong in (b"", b"2099-01-01\tNULL\tfixed\tAmerica/Denver\n"):
         with self.assertRaises(ValueError):
            probe.verifyResult("fixed-midnight", 0, wrong, b"")

   def testFailureRequiresCorrectErrorExitAndIndex(self):
      correct = b"ERROR 1062 (23000) at line 12: Duplicate entry for key 'allocationContextlessOngoing'\n"
      probe.verifyResult("duplicate-unallocated", 1, b"", correct)
      probe.verifyResult("duplicate-unallocated", 1, b"",
                         probe.CLIENT_WARNING + b"\r\n" + correct)
      for status, error in ((0, correct), (86, correct), (1, b"ERROR 1142 (42000) denied"),
                            (1, correct.replace(b"allocationContextlessOngoing", b"PRIMARY"))):
         with self.assertRaises(ValueError):
            probe.verifyResult("duplicate-unallocated", status, b"", error)
      with self.assertRaises(ValueError):
         probe.verifyResult("duplicate-unallocated", 1, b"",
                            b"WARNING: unexpected diagnostic\n" + correct)

   def testFocusedGateProbeContractAndTransactionShape(self):
      expected = {
         "duplicate-scheduled": 1062,
         "duplicate-unallocated": 1062,
         "duplicate-context-scheduled": 1062,
         "different-contexts": 0,
         "sentinel": 0,
         "history-exclusion": 0,
         "tombstone-exclusion": 0,
         "preference-overlap": 0,
         "preference-duplicate": 1062,
         "preference-duplicate-dataset": 1062,
         "preference-duplicate-application": 1062,
      }
      self.assertEqual(set(probe.CASES) & set(expected), set(expected))
      self.assertEqual(len(expected), 11)
      for case, error in expected.items():
         self.assertEqual(probe.CASES[case][0], error)
         statement = probe.statement_for(case)
         self.assertTrue(statement.startswith("START TRANSACTION;\n"), case)
         self.assertTrue(statement.endswith("\nROLLBACK;\n"), case)
      self.assertEqual(probe.DUPLICATE_INDEXES["duplicate-scheduled"],
                       b"allocationContextlessOngoing")
      self.assertEqual(probe.DUPLICATE_INDEXES["duplicate-unallocated"],
                       b"allocationContextlessOngoing")
      self.assertEqual(probe.DUPLICATE_INDEXES["duplicate-context-scheduled"], b"allocationOngoing")
      self.assertEqual(probe.SUCCESS_ROWS["different-contexts"], b"2\n")
      self.assertEqual(probe.SUCCESS_ROWS["sentinel"], b"2\n")
      self.assertEqual(probe.SUCCESS_ROWS["history-exclusion"], b"2\n")
      self.assertEqual(probe.SUCCESS_ROWS["tombstone-exclusion"], b"2\n")
      self.assertEqual(probe.SUCCESS_ROWS["preference-overlap"], b"3\n")
      readerStatement = probe.statement_for("reader-cannot-write")
      self.assertIn("UPDATE Task SET title=title WHERE id=@task;", readerStatement)
      self.assertNotIn("INSERT INTO ApplicationUser", readerStatement)
      self.assertEqual(readerStatement.count("UPDATE "), 1)


if __name__ == "__main__":
   unittest.main()

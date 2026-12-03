#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline guard checks, with every would-be database program mocked."""

import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

SOURCE = Path(__file__).resolve().parents[1] / "scripts/phase13/linux-db-validation.py"
SPEC = importlib.util.spec_from_file_location("phase13_linux", SOURCE)
VALIDATION = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATION)


class FixtureGuards(unittest.TestCase):
   def test_purpose_only_invokes_no_tools(self):
      with patch.object(VALIDATION.sys, "argv", [str(SOURCE), "11"]), patch.object(VALIDATION, "run") as run:
         VALIDATION.main()
         run.assert_not_called()

   def test_port_conflict_stops_before_allocation(self):
      with tempfile.TemporaryDirectory() as directory:
         instance = VALIDATION.Instance(Path(directory), 3313)
         with patch.object(VALIDATION, "listener", return_value="occupied"), patch.object(VALIDATION, "run") as run:
            with self.assertRaisesRegex(RuntimeError, "already in use"):
               instance.provision()
            run.assert_not_called()
            self.assertFalse(instance.root.exists())

   def test_symlink_is_not_a_private_directory(self):
      with tempfile.TemporaryDirectory() as directory:
         path = Path(directory) / "link"
         path.symlink_to(directory)
         with self.assertRaisesRegex(RuntimeError, "Unsafe fixture directory"):
            VALIDATION.private_directory(path)

   def test_wrong_server_identity_rejects(self):
      instance = VALIDATION.Instance(Path("/synthetic/build-phase13-db/run-mock"), 3313)
      actual = ["3313", str(instance.data), str(instance.socket), f"{VALIDATION.RUNTIME}@127.0.0.1",
                VALIDATION.SCHEMA, "10.5.29-MariaDB", VALIDATION.MODE, "1", "1"]
      with patch.object(instance, "sql", return_value="\t".join(actual) + "\n"):
         self.assertEqual(instance.identify(VALIDATION.RUNTIME), actual)
      for index, bad in [(0, "3306"), (1, "/var/lib/mysql"), (2, "/var/lib/mysql/mysql.sock"),
                         (3, "root@localhost"), (4, "taskcompass_dev"), (6, "ALLOW_INVALID_DATES"), (8, "0")]:
         row = actual.copy()
         row[index] = bad
         with self.subTest(index=index), patch.object(instance, "sql", return_value="\t".join(row) + "\n"):
            with self.assertRaisesRegex(RuntimeError, "differ from the reviewed fixture"):
               instance.identify(VALIDATION.RUNTIME)

   def test_guard_runs_before_client_command(self):
      instance = VALIDATION.Instance(Path("/synthetic/build-phase13-db/run-mock"), 3313)
      with patch.object(instance, "guard", side_effect=RuntimeError("foreign listener")), patch.object(VALIDATION, "output") as run:
         with self.assertRaisesRegex(RuntimeError, "foreign listener"):
            instance.sql("SELECT 1;", VALIDATION.RUNTIME)
         run.assert_not_called()

   def test_provisioning_sql_uses_secure_channel_and_redacts_errors(self):
      instance = Mock()
      instance.sql.side_effect = subprocess.CalledProcessError(1, ["mock-sql"])
      with self.assertRaisesRegex(RuntimeError, "Provisioning SQL failed") as failure:
         VALIDATION.create_accounts(instance, [(VALIDATION.RUNTIME, "SELECT")], {VALIDATION.RUNTIME: "short_test"})
      self.assertNotIn("short_test", str(failure.exception))
      self.assertEqual(instance.sql.call_args.kwargs,
                       {"admin": True, "schema": False, "log_error": False})
      instance.identify.assert_called_once_with(admin=True)

   def test_short_fixture_password_is_accepted(self):
      with patch.object(VALIDATION.sys.stdin, "isatty", return_value=True):
         with patch.object(VALIDATION.getpass, "getpass", return_value="a"):
            accounts = [(VALIDATION.RUNTIME, "SELECT"), (VALIDATION.MIGRATOR, "SELECT")]
            self.assertEqual(VALIDATION.account_passwords(accounts),
                             {VALIDATION.RUNTIME: "a", VALIDATION.MIGRATOR: "a"})
         for invalid in ("", "a\0b"):
            with patch.object(VALIDATION.getpass, "getpass", return_value=invalid):
               with self.assertRaises(RuntimeError):
                  VALIDATION.password(VALIDATION.RUNTIME)

   def test_provisioning_quotes_password_without_backslash_escapes(self):
      instance = Mock()
      secret = "é'a\\b"
      VALIDATION.create_accounts(instance, [(VALIDATION.RUNTIME, "SELECT")], {VALIDATION.RUNTIME: secret})
      sql = instance.sql.call_args.args[0]
      self.assertTrue(sql.startswith("SET SESSION sql_mode='NO_BACKSLASH_ESCAPES';"))
      self.assertIn("IDENTIFIED BY 'é''a\\b';", sql)

   def test_evidence_is_exclusive_and_hashes_original_bytes(self):
      with tempfile.TemporaryDirectory() as directory:
         path = Path(directory) / "evidence"
         VALIDATION.new_file(path, "abc")
         with self.assertRaises(FileExistsError):
            VALIDATION.new_file(path, "overwrite")
         self.assertEqual(VALIDATION.file_hash(path),
                          "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")


if __name__ == "__main__":
   unittest.main()

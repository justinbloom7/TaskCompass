#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline guard checks, with every would-be database program mocked."""

import importlib.util
from pathlib import Path
from types import SimpleNamespace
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


class RevisionGuards(unittest.TestCase):
   def setUp(self):
      temp = tempfile.TemporaryDirectory()
      self.addCleanup(temp.cleanup)
      self.root = Path(temp.name)
      self.instance = VALIDATION.Instance(self.root, 3313)
      self.original = "1" * 40
      self.new = "2" * 40
      self.identity = {"11.done.json": "fixture-checksum"}
      self.record = {"from": self.original, "to": self.new, "provisioning": self.identity,
                     "schemaInputs": {"001.sql": "migration-checksum"}, "diffSha256": "approved"}
      self.args = SimpleNamespace(from_revision=self.original, revision=self.new,
                                  approve_transition=False, reviewed_diff_sha256=None, successor_candidate=False)
      VALIDATION.save(self.root / "11.done.json", {"revision": self.original})

   def test_review_is_read_only_and_approval_requires_exact_digest(self):
      directory = self.root / "revision-transitions"
      with patch.object(VALIDATION, "transition_record", return_value=self.record):
         VALIDATION.approve_transition(self.instance, self.args, [self.original], self.identity)
         self.assertFalse(directory.exists())
         self.args.approve_transition = True
         with self.assertRaisesRegex(RuntimeError, "diff SHA-256"):
            VALIDATION.approve_transition(self.instance, self.args, [self.original], self.identity)
         self.assertFalse(directory.exists())
         self.args.reviewed_diff_sha256 = "approved"
         VALIDATION.approve_transition(self.instance, self.args, [self.original], self.identity)
         self.assertEqual(VALIDATION.load(directory / "0001.json"), self.record)
         self.assertEqual(VALIDATION.load(self.root / "11.done.json"), {"revision": self.original})

   def test_chain_rejects_modified_provisioning_evidence(self):
      directory = self.root / "revision-transitions"
      directory.mkdir(mode=0o700)
      VALIDATION.save(directory / "0001.json", self.record)
      with patch.object(VALIDATION, "provisioning_identity", return_value=(self.original, self.identity)), \
           patch.object(VALIDATION, "schema_inputs", return_value=self.record["schemaInputs"]), \
           patch.object(VALIDATION, "transition_record", return_value=self.record):
         self.assertEqual(VALIDATION.revision_chain(self.instance)[0], [self.original, self.new])
      with patch.object(VALIDATION, "provisioning_identity", return_value=(self.original, {})):
         with self.assertRaisesRegex(RuntimeError, "Invalid fixture revision history"):
            VALIDATION.revision_chain(self.instance)

   def test_incomplete_checkpoint_and_schema_change_are_rejected(self):
      (self.root / "12-evidence").mkdir()
      with patch.object(VALIDATION, "transition_record") as record:
         with self.assertRaisesRegex(RuntimeError, "Checkpoint 12 is incomplete"):
            VALIDATION.approve_transition(self.instance, self.args, [self.original], self.identity)
         record.assert_not_called()
      with patch.object(VALIDATION, "run"), patch.object(VALIDATION, "schema_inputs", side_effect=[{}, {"changed": True}]):
         with self.assertRaisesRegex(RuntimeError, "checksum changed"):
            VALIDATION.transition_record(self.instance, self.original, self.new, self.identity, self.original)

   def test_unchanged_non_documentation_sources_can_reuse_build(self):
      VALIDATION.save(self.root / "phase13-build.json", {"revision": self.original, "binaries": {}})
      with patch.object(VALIDATION, "git_bytes", side_effect=[b"", b"001", b"002", b"003"]), \
           patch.object(VALIDATION, "run", side_effect=[SimpleNamespace(stdout=value) for value in (b"001", b"002", b"003")]):
         VALIDATION.verify_build(self.root, self.new, [self.original, self.new], ())
      with patch.object(VALIDATION, "git_bytes", return_value=b"src/changed.cpp"):
         with self.assertRaisesRegex(RuntimeError, "Prepare a build"):
            VALIDATION.verify_build(self.root, self.new, [self.original, self.new], ())

   def test_successor_accepts_only_the_pinned_candidate_and_preserves_both_hash_sets(self):
      fixture = self.root / "build-phase13-db/run-linux-02"
      instance = VALIDATION.Instance(fixture, 3313)
      provisioning = "67a83cc30066292334d475ece2c0e2f5bac5a1c9"
      before = dict.fromkeys(VALIDATION.SCHEMA_INPUTS, "unchanged")
      after = before.copy()
      for path, (old, new) in VALIDATION.SUCCESSOR_CANDIDATE.items():
         before[path], after[path] = old, new
      with patch.object(VALIDATION, "REPO", self.root), patch.object(VALIDATION, "run"), \
           patch.object(VALIDATION, "git_bytes", return_value=b"reviewed diff"), \
           patch.object(VALIDATION, "schema_inputs", side_effect=[before, after]):
         record = VALIDATION.transition_record(instance, provisioning, self.new, self.identity, provisioning,
                                               successor=True)
      self.assertEqual(record["previousSchemaInputs"], before)
      self.assertEqual(record["schemaInputs"], after)
      wrong = after | {VALIDATION.SCHEMA_INPUTS[0]: "changed 001"}
      with patch.object(VALIDATION, "REPO", self.root), patch.object(VALIDATION, "run"), \
           patch.object(VALIDATION, "schema_inputs", side_effect=[before, wrong]):
         with self.assertRaisesRegex(RuntimeError, "successor differs"):
            VALIDATION.transition_record(instance, provisioning, self.new, self.identity, provisioning,
                                         successor=True)

   def test_successor_cannot_transition_a_bootstrapped_fixture(self):
      self.args.successor_candidate = True
      (self.root / "12-evidence").mkdir()
      VALIDATION.save(self.root / "12.done.json", {"revision": self.original})
      with patch.object(VALIDATION, "transition_record") as record:
         with self.assertRaisesRegex(RuntimeError, "provisioning-only"):
            VALIDATION.approve_transition(self.instance, self.args, [self.original], self.identity)
         record.assert_not_called()


if __name__ == "__main__":
   unittest.main()

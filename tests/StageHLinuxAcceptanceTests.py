#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline tests for Stage H Linux account and launch safeguards."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import ExitStack
from types import SimpleNamespace
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts/phase14/stage-h/linux-acceptance.py"
SPEC = importlib.util.spec_from_file_location("stage_h_linux_acceptance", SCRIPT)
STAGE_H = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STAGE_H)


class StageHLinuxAcceptanceTests(unittest.TestCase):
   def test_fixture_target_is_the_recorded_linux_stage_h_target(self):
      self.assertEqual(STAGE_H.PORT, 34142)
      self.assertEqual(STAGE_H.SCHEMA, "taskcompass_phase14_test")
      self.assertEqual(STAGE_H.DATADIR, STAGE_H.FIXTURE_ROOT / "34142" / "data")
      self.assertEqual(STAGE_H.APP, "taskcompass_phase14_app")

   def test_grant_set_is_exact_and_includes_shared_time_preference_writes(self):
      raw = ("GRANT USAGE ON *.* TO `taskcompass_phase14_app`@`127.0.0.1` "
             "IDENTIFIED BY PASSWORD '*REDACTED_HASH*'\n" +
             "\n".join(grant + ";" for grant in STAGE_H.GRANTS) + "\n")
      verified = STAGE_H.verify_app_grants(raw)
      self.assertNotIn("REDACTED_HASH", verified)
      self.assertNotIn("DELETE", " ".join(STAGE_H.GRANTS))
      self.assertIn("UserPreference", " ".join(STAGE_H.GRANTS))
      self.assertIn("DatasetPlanning", " ".join(STAGE_H.GRANTS))
      preference_grant = next(value for value in STAGE_H.GRANTS if "`UserPreference`" in value)
      self.assertEqual(preference_grant.split(" ON ", 1)[0], "GRANT SELECT, INSERT, UPDATE")
      for table, grant in zip(("LegacyTaskContext", "ApplicationUser", "UserPreference"),
                              STAGE_H.SCHEMA_INSPECTION_GRANTS):
         self.assertIn(f"`{table}`", grant)
         self.assertEqual(grant.split(" ON ", 1)[0], "GRANT SELECT")
      previous = next(value for value in STAGE_H.PRIOR_APP_GRANTS if "`UserPreference`" in value)
      self.assertEqual(previous.split(" ON ", 1)[0], "GRANT SELECT")

   def test_grant_verification_rejects_extra_privilege_or_missing_table(self):
      usage = "GRANT USAGE ON *.* TO 'taskcompass_phase14_app'@'127.0.0.1'\n"
      expected = usage + "\n".join(STAGE_H.GRANTS) + "\n"
      with self.assertRaisesRegex(RuntimeError, "exact Stage H table-level grant set"):
         STAGE_H.verify_app_grants(expected +
            "GRANT DELETE ON `taskcompass_phase14_test`.`Task` TO 'taskcompass_phase14_app'@'127.0.0.1'\n")
      with self.assertRaisesRegex(RuntimeError, "exact Stage H table-level grant set"):
         STAGE_H.verify_app_grants(usage + "\n".join(STAGE_H.GRANTS[:-1]) + "\n")

   def test_prechange_grants_match_exact_baseline_and_grant_journal_blocks_replay(self):
      usage = "GRANT USAGE ON *.* TO 'taskcompass_phase14_app'@'127.0.0.1'\n"
      raw = usage + "\n".join(STAGE_H.PRE_GRANTS) + "\n"
      STAGE_H.verify_app_grants(raw, expected_grants=STAGE_H.PRE_GRANTS)
      self.assertEqual(len(STAGE_H.PRE_GRANTS), 13)
      self.assertEqual(len(STAGE_H.GRANTS), 16)
      self.assertEqual(len(STAGE_H.SCHEMA_INSPECTION_GRANTS), 3)
      self.assertEqual(STAGE_H.schema_grant_decision([]), "START")
      self.assertEqual(STAGE_H.schema_grant_decision([{"event": "COMPLETE"}]), "COMPLETE")
      with self.assertRaisesRegex(RuntimeError, "do not replay"):
         STAGE_H.schema_grant_decision([
            {"event": "STARTED"}, {"event": "GRANT_STARTED", "table": "ApplicationUser"}])

   def test_gui_checkpoint_survives_later_session_journal_events(self):
      events = [
         {"event": "COMPLETE", "account": "taskcompass_phase14_app@127.0.0.1"},
         {"event": "GUI_SESSION_STARTED"},
         {"event": "GUI_SESSION_EXITED", "exit": 0},
         {"event": "GUI_POST_SNAPSHOT_COMPLETE"},
      ]
      self.assertTrue(STAGE_H.has_complete_app_account_checkpoint(events))
      self.assertFalse(STAGE_H.has_complete_app_account_checkpoint([
         {"event": "COMPLETE", "account": "other@127.0.0.1"}]))
      self.assertFalse(STAGE_H.has_complete_app_account_checkpoint([]))

   def test_sql_password_quoting_accepts_owner_values_without_length_policy(self):
      value = " owner\\'chosen ; -- "
      self.assertEqual(STAGE_H.sql_literal(value), "' owner\\\\\\'chosen ; -- '")
      self.assertEqual(STAGE_H.sql_literal(""), "''")
      with self.assertRaisesRegex(RuntimeError, "NUL"):
         STAGE_H.sql_literal("bad\0value")

   def test_database_diagnostics_redact_password_fields(self):
      result = STAGE_H.redact_text("password=owner-picked-secret; IDENTIFIED BY 'secret'",
                                   "owner-picked-secret")
      self.assertNotIn("owner-picked-secret", result)
      self.assertNotIn("'secret'", result)

   def test_evidence_root_rejects_symlink_and_group_access(self):
      original = STAGE_H.EVIDENCE
      with tempfile.TemporaryDirectory() as directory:
         root = Path(directory) / "evidence"
         root.mkdir(mode=0o700)
         try:
            STAGE_H.EVIDENCE = root
            STAGE_H.ensure_private_evidence_root()
            root.chmod(0o750)
            with self.assertRaisesRegex(RuntimeError, "not private"):
               STAGE_H.ensure_private_evidence_root()
         finally:
            STAGE_H.EVIDENCE = original
         link = Path(directory) / "link"
         link.symlink_to(root, target_is_directory=True)
         try:
            STAGE_H.EVIDENCE = link
            with self.assertRaisesRegex(RuntimeError, "not private"):
               STAGE_H.ensure_private_evidence_root()
         finally:
            STAGE_H.EVIDENCE = original

   def test_evidence_text_writer_uses_explicit_utf8_lf_and_exclusive_create(self):
      with tempfile.TemporaryDirectory() as directory:
         path = Path(directory) / "evidence.txt"
         STAGE_H.write_evidence_text(path, "caf\u00e9\nsecond\n")
         self.assertEqual(path.read_bytes(), "caf\u00e9\nsecond\n".encode("utf-8"))
         with self.assertRaises(FileExistsError):
            STAGE_H.write_evidence_text(path, "must not overwrite\n")

   def test_streamed_backup_checksum_matches_sha256(self):
      with tempfile.TemporaryDirectory() as directory:
         path = Path(directory) / "backup.sql"
         path.write_bytes(b"CREATE TABLE T (id INT);\nINSERT INTO T VALUES (1);\n")
         import hashlib
         self.assertEqual(STAGE_H.sha256_file(path), hashlib.sha256(path.read_bytes()).hexdigest())

   def test_only_read_only_preflight_checkpoint_can_be_reentered(self):
      self.assertEqual(STAGE_H.account_setup_decision([]), "START")
      self.assertEqual(STAGE_H.account_setup_decision([{"event": "PREFLIGHT_COMPLETE"}]), "START")
      self.assertEqual(STAGE_H.account_setup_decision([{"event": "COMPLETE"}]), "COMPLETE")
      for event in ("CREATE_USER_STARTED", "CREATE_USER_COMPLETE", "GRANT_STARTED",
                    "EXISTING_ACCOUNT_STOP", "GUI_SESSION_STARTED", "GUI_POST_SNAPSHOT_STARTED"):
         with self.subTest(event=event), self.assertRaisesRegex(RuntimeError, "do not replay"):
            STAGE_H.account_setup_decision([{"event": event}])

   def test_uncertain_reader_password_reset_is_never_replayed(self):
      self.assertEqual(STAGE_H.reader_reset_decision([]), "START")
      self.assertEqual(STAGE_H.reader_reset_decision([{"event": "COMPLETE"}]), "COMPLETE")
      for event in ("RESET_STARTED", "PROTECTED_CREDENTIAL_STORED"):
         with self.subTest(event=event), self.assertRaisesRegex(RuntimeError, "do not replay"):
            STAGE_H.reader_reset_decision([{"event": event}])

   def test_reader_identity_and_grants_are_verified_using_local_admin_metadata(self):
      class FakeTarget:
         root = Path("/fixture/34142")

         def __init__(self, identity, grants):
            self.identity = identity
            self.grants = grants
            self.calls = []

         def sql(self, statement, account="", secret="", admin=False, schema=True, log_error=True):
            self.calls.append((statement, account, secret, admin, schema))
            if not admin or schema:
               raise AssertionError("reader metadata must be inspected through local admin socket")
            return self.identity if statement.startswith("SELECT CONCAT") else self.grants

      class FakeProvision:
         @staticmethod
         def verifyGrants(raw, account, schema, privileges):
            return STAGE_H.saved_grant_text(account, privileges) if "SELECT ON" in raw else "mismatch"

         @staticmethod
         def redactGrantOutput(raw):
            return raw

      grants = ("GRANT USAGE ON *.* TO `taskcompass_phase14_read`@`127.0.0.1`\n"
                "GRANT SELECT ON `taskcompass_phase14_test`.* TO `taskcompass_phase14_read`@`127.0.0.1`\n")
      target = FakeTarget("taskcompass_phase14_read@127.0.0.1", grants)
      self.assertEqual(STAGE_H.verify_reader_metadata(target, FakeProvision), grants)
      self.assertEqual(len(target.calls), 2)
      self.assertTrue(all(call[3] for call in target.calls))
      self.assertTrue(all(call[2] == "" for call in target.calls))
      target = FakeTarget("", grants)
      with self.assertRaisesRegex(RuntimeError, "identity is missing or ambiguous"):
         STAGE_H.verify_reader_metadata(target, FakeProvision)

   def test_preservation_verifier_uses_tcp_reader_without_admin_socket(self):
      with tempfile.TemporaryDirectory() as directory:
         root = Path(directory)
         fixture = root / "34142"
         data = fixture / "data"
         fixture.mkdir()
         data.mkdir()
         socket = fixture / "server.sock"
         marker = {"port": 34142, "schema": STAGE_H.SCHEMA, "datadir": str(data)}
         (fixture / "phase14-provisioned.json").write_text(
            json.dumps(marker), encoding="utf-8")
         grants = STAGE_H.saved_grant_text(STAGE_H.READER, "SELECT")

         class FakeTarget:
            def __init__(self):
               self.root = fixture
               self.data = data
               self.socket = socket
               self.calls = []

            def identify(self, account, secret):
               self.calls.append(("identify", account, secret))
               return ["34142", str(data), str(socket), f"{account}@127.0.0.1",
                       STAGE_H.SCHEMA, "10.5.29-MariaDB",
                       "STRICT_ALL_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION",
                       "1", "1"]

            def sql(self, statement, account="", secret="", admin=False, schema=True,
                    log_error=False):
               self.calls.append(("sql", statement, account, secret, admin, schema))
               if admin:
                  raise AssertionError("Preservation comparison must not depend on the admin socket")
               return ("GRANT USAGE ON *.* TO `taskcompass_phase14_read`@`127.0.0.1`\n" + grants)

         class FakeDb:
            MODE = "STRICT_ALL_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION"

            @staticmethod
            def load(path):
               return json.loads(path.read_text(encoding="utf-8"))

         class FakeProvision:
            @staticmethod
            def verifyGrants(raw, account, schema, privileges):
               return STAGE_H.saved_grant_text(account, privileges)

         target = FakeTarget()
         with ExitStack() as stack:
            stack.enter_context(patch.object(STAGE_H, "PORT", 34142))
            stack.enter_context(patch.object(STAGE_H, "SCHEMA", marker["schema"]))
            stack.enter_context(patch.object(STAGE_H, "DATADIR", data))
            identity = STAGE_H.validate_fixture_with_reader(
               FakeDb, target, FakeProvision, "owner-selected-secret")
         self.assertTrue(identity["readerGrantsVerified"])
         self.assertEqual(target.calls[0], ("identify", STAGE_H.READER, "owner-selected-secret"))
         self.assertTrue(any(call[0] == "sql" and call[1] == "SHOW GRANTS;"
                             and call[4] is False for call in target.calls))

   def test_gui_resume_requires_complete_exact_checkpoint_and_boundary_clock(self):
      with tempfile.TemporaryDirectory() as directory:
         root = Path(directory)
         evidence_root = root / "stage-h" / "evidence"
         evidence = evidence_root / "account-setup-run"
         evidence.mkdir(parents=True, mode=0o700)
         evidence.chmod(0o700)
         app = root / "build" / "TaskCompass"
         app.parent.mkdir()
         app.write_bytes(b"stage-h app build")
         app_hash = STAGE_H.sha256_file(app)
         backup_hashes = {}
         for name in ("schema4-before.sql", "schema4-rows-before.sql"):
            item = evidence / name
            item.write_bytes((name + " fixture backup\n").encode("ascii"))
            digest = STAGE_H.sha256_file(item)
            item.with_suffix(item.suffix + ".sha256").write_text(digest + "\n", encoding="ascii")
            backup_hashes[name] = digest
         after = evidence / "schema4-rows-after.sql"
         after.write_bytes(b"first-session row snapshot\n")
         after.with_suffix(after.suffix + ".sha256").write_text(
            STAGE_H.sha256_file(after) + "\n", encoding="ascii")
         (evidence / "application-binary.sha256").write_text(app_hash + "\n", encoding="ascii")
         clock = evidence / "evaluation-clock-ms.txt"
         clock.write_text(str(STAGE_H.H11_BOUNDARY_CLOCK_MS) + "\n", encoding="ascii")
         events = [
            {"event": "GUI_SESSION_STARTED", "evidenceDirectory": str(evidence),
             "backupHashes": backup_hashes, "appBinarySha256": app_hash},
            {"event": "GUI_SESSION_EXITED", "evidenceDirectory": str(evidence), "exit": 0},
            {"event": "GUI_POST_SNAPSHOT_COMPLETE", "evidenceDirectory": str(evidence)},
         ]
         with ExitStack() as stack:
            stack.enter_context(patch.object(STAGE_H, "EVIDENCE", root / "stage-h"))
            stack.enter_context(patch.object(STAGE_H, "REPO", root))
            record, observed_clock = STAGE_H.verify_gui_resume_checkpoint(evidence, events)
            self.assertEqual(record["appBinarySha256"], app_hash)
            self.assertEqual(observed_clock, clock)
            with self.assertRaisesRegex(RuntimeError, "incomplete or uncertain"):
               STAGE_H.verify_gui_resume_checkpoint(evidence, events[:2])
            with self.assertRaisesRegex(RuntimeError, "already started"):
               STAGE_H.verify_gui_resume_checkpoint(evidence, events + [
                  {"event": "GUI_RESUME_STARTED", "evidenceDirectory": str(evidence)}])
            clock.write_text(str(STAGE_H.H11_START_CLOCK_MS) + "\n", encoding="ascii")
            with self.assertRaisesRegex(RuntimeError, "Dec 16 noon boundary"):
               STAGE_H.verify_gui_resume_checkpoint(evidence, events)

   def test_reader_reset_full_path_stays_scoped_and_journals_before_alter(self):
      expected = STAGE_H.saved_grant_text(STAGE_H.READER, "SELECT")
      raw_grants = (f"GRANT USAGE ON *.* TO `{STAGE_H.READER}`@`127.0.0.1`\n"
                    f"{expected}")
      with tempfile.TemporaryDirectory() as directory:
         root = Path(directory)
         fixture_root = root / "fixture"
         fixture = fixture_root / "34142"
         fixture.mkdir(parents=True)
         (fixture / f"{STAGE_H.READER}-grants.txt").write_text(expected, encoding="utf-8")
         evidence_root = root / "stage-h"

         class FakeTarget:
            def __init__(self, unused_root, port):
               self.root = fixture
               self.port = port
               self.calls = []

            def guard(self):
               return None

            def sql(self, statement, account="", secret="", admin=False, schema=True, log_error=True):
               self.calls.append((statement, account, secret, admin, schema))
               if statement.startswith("SELECT CONCAT"):
                  return f"{STAGE_H.READER}@127.0.0.1\n"
               if "SHOW GRANTS" in statement:
                  return raw_grants
               return ""

            def identify(self, account, secret):
               self.calls.append(("IDENTIFY", account, secret, False, True))
               return ["34142", str(fixture / "data"), str(fixture / "mysql.sock"),
                       f"{account}@127.0.0.1", STAGE_H.SCHEMA, "10.5.29-MariaDB",
                       "STRICT_ALL_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION",
                       "1", "1"]

         db = SimpleNamespace(Instance=FakeTarget)
         provision = STAGE_H.module("stage_h_provision_for_reset_test", REPO / "scripts/phase14/ProvisionFixture.py")

         class FakeCredentialStore:
            saved = []

            def __init__(self, unused_root):
               pass

            def _write(self, fixture_label, account, password):
               self.saved.append((fixture_label, account, password))

         credentials = SimpleNamespace(CredentialStore=FakeCredentialStore)
         (evidence_root).mkdir(mode=0o700)
         with ExitStack() as stack:
            stack.enter_context(patch.object(STAGE_H, "EVIDENCE", evidence_root))
            stack.enter_context(patch.object(STAGE_H, "FIXTURE_ROOT", fixture_root))
            stack.enter_context(patch.object(STAGE_H, "fixture_modules", return_value=(db, provision, credentials)))
            stack.enter_context(patch.object(STAGE_H, "validate_fixture", return_value={"port": 34142}))
            stack.enter_context(patch.object(STAGE_H.subprocess, "run",
                                             return_value=subprocess.CompletedProcess([], 0, "report", "")))
            stack.enter_context(patch("getpass.getpass", return_value="owner-chosen-reset-value"))
            stack.enter_context(patch.object(STAGE_H.sys.stdin, "isatty", return_value=True))
            result = STAGE_H.reset_reader_password(SimpleNamespace(remember_credentials=True))

         self.assertEqual(result, 0)
         journal = evidence_root / "reader-password-reset.jsonl"
         events = STAGE_H.read_events(journal)
         self.assertEqual(events[0]["event"], "RESET_STARTED")
         self.assertEqual(events[-1]["event"], "COMPLETE")
         self.assertNotIn("owner-chosen-reset-value", journal.read_text(encoding="utf-8"))
         self.assertEqual(FakeCredentialStore.saved,
                          [(STAGE_H.FIXTURE_LABEL, STAGE_H.READER, "owner-chosen-reset-value")])

   def test_partial_account_or_grant_ddl_is_journaled_and_never_replayed(self):
      with tempfile.TemporaryDirectory() as directory:
         journal = Path(directory) / "account-setup.jsonl"
         evidence = Path(directory) / "evidence"
         evidence.mkdir()
         statements = []

         def create_user(secret):
            statements.append(("CREATE USER", secret))

         def apply_grant(statement):
            statements.append(("GRANT", statement))
            if len([row for row in statements if row[0] == "GRANT"]) == 2:
               raise RuntimeError("injected grant failure")

         with self.assertRaisesRegex(RuntimeError, "injected grant failure"):
            STAGE_H.provision_account(journal, evidence, "owner-picked-secret",
                                      create_user=create_user, apply_grant=apply_grant)
         events = STAGE_H.read_events(journal)
         self.assertEqual(events[-1]["event"], "GRANT_STARTED")
         self.assertNotIn("owner-picked-secret", journal.read_text(encoding="utf-8"))
         with self.assertRaisesRegex(RuntimeError, "do not replay"):
            STAGE_H.account_setup_decision(events)
         self.assertEqual(len(statements), 3)  # Create and two grant attempts only.

   def test_offline_plan_command_does_not_open_fixture_or_request_password(self):
      result = subprocess.run([sys.executable, str(SCRIPT), "--offline-plan"],
         cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", check=False)
      self.assertEqual(result.returncode, 0, result.stderr)
      self.assertIn("127.0.0.1:34142/taskcompass_phase14_test", result.stdout)
      self.assertIn("taskcompass_phase14_app@127.0.0.1", result.stdout)
      self.assertNotIn("Password", result.stdout + result.stderr)
      self.assertNotIn("MYSQL_PWD", result.stdout + result.stderr)


if __name__ == "__main__":
   unittest.main()

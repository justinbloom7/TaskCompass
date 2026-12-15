#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline tests for Stage H Linux account and launch safeguards."""

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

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

   def test_grant_set_is_exact_and_has_no_speculative_preference_write(self):
      raw = ("GRANT USAGE ON *.* TO `taskcompass_phase14_app`@`127.0.0.1` "
             "IDENTIFIED BY PASSWORD '*REDACTED_HASH*'\n" +
             "\n".join(grant + ";" for grant in STAGE_H.GRANTS) + "\n")
      verified = STAGE_H.verify_app_grants(raw)
      self.assertNotIn("REDACTED_HASH", verified)
      self.assertNotIn("DELETE", " ".join(STAGE_H.GRANTS))
      self.assertNotIn("UserPreference", " ".join(STAGE_H.GRANTS))
      self.assertIn("DatasetPlanning", " ".join(STAGE_H.GRANTS))

   def test_grant_verification_rejects_extra_privilege_or_missing_table(self):
      usage = "GRANT USAGE ON *.* TO 'taskcompass_phase14_app'@'127.0.0.1'\n"
      expected = usage + "\n".join(STAGE_H.GRANTS) + "\n"
      with self.assertRaisesRegex(RuntimeError, "exact Stage H table-level grant set"):
         STAGE_H.verify_app_grants(expected +
            "GRANT DELETE ON `taskcompass_phase14_test`.`Task` TO 'taskcompass_phase14_app'@'127.0.0.1'\n")
      with self.assertRaisesRegex(RuntimeError, "exact Stage H table-level grant set"):
         STAGE_H.verify_app_grants(usage + "\n".join(STAGE_H.GRANTS[:-1]) + "\n")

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

   def test_only_read_only_preflight_checkpoint_can_be_reentered(self):
      self.assertEqual(STAGE_H.account_setup_decision([]), "START")
      self.assertEqual(STAGE_H.account_setup_decision([{"event": "PREFLIGHT_COMPLETE"}]), "START")
      self.assertEqual(STAGE_H.account_setup_decision([{"event": "COMPLETE"}]), "COMPLETE")
      for event in ("CREATE_USER_STARTED", "CREATE_USER_COMPLETE", "GRANT_STARTED",
                    "EXISTING_ACCOUNT_STOP", "GUI_SESSION_STARTED", "GUI_POST_SNAPSHOT_STARTED"):
         with self.subTest(event=event), self.assertRaisesRegex(RuntimeError, "do not replay"):
            STAGE_H.account_setup_decision([{"event": event}])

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

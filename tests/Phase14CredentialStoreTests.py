#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline tests for the isolated database credential store."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "phase14" / "CredentialStore.py"
SPEC = importlib.util.spec_from_file_location("phase14_credential_store", SCRIPT)
STORE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STORE)


class FakeVault:
   records = {}

   def __init__(self, path):
      self.path = Path(path)

   def read(self):
      if str(self.path) not in self.records:
         raise RuntimeError("Missing protected record")
      return self.records[str(self.path)]

   def create(self, values):
      if str(self.path) in self.records:
         raise RuntimeError("Refusing to overwrite protected record")
      self.records[str(self.path)] = values


class CredentialStoreTests(unittest.TestCase):
   def setUp(self):
      self.temporary = tempfile.TemporaryDirectory()
      self.addCleanup(self.temporary.cleanup)
      FakeVault.records = {}

   def test_linux_prompt_does_not_save_without_explicit_opt_in(self):
      calls = []
      def run(args, **kwargs):
         calls.append((args, kwargs))
         return subprocess.CompletedProcess(args, 1, b"", b"")
      store = STORE.CredentialStore(self.temporary.name, secretTool="secret-tool",
                                    prompt=lambda _message: "owner-chosen", run=run)
      with patch.object(STORE.sys, "platform", "linux"):
         self.assertEqual(store.get("fixture-34152", "taskcompass_test"), "owner-chosen")
      self.assertEqual(len(calls), 1)
      self.assertEqual(calls[0][0][1], "lookup")
      self.assertNotIn("owner-chosen", calls[0][0])
      self.assertNotIn("input", calls[0][1])

   def test_linux_owner_approved_storage_sends_secret_only_on_stdin(self):
      calls = []
      def run(args, **kwargs):
         calls.append((args, kwargs))
         if args[1] == "lookup":
            return subprocess.CompletedProcess(args, 1, b"", b"")
         return subprocess.CompletedProcess(args, 0, b"", b"")
      store = STORE.CredentialStore(self.temporary.name, secretTool="secret-tool",
                                    prompt=lambda _message: "owner-chosen", run=run)
      with patch.object(STORE.sys, "platform", "linux"):
         with self.assertRaisesRegex(RuntimeError, "only after successful fixture authentication"):
            store.get("fixture-34152", "taskcompass_test", remember=True)
         result = store.preflight("fixture-34152", ("taskcompass_test",),
                                  lambda _account, secret: secret == "owner-chosen", remember=True)
      self.assertEqual(result["taskcompass_test"], "owner-chosen")
      self.assertEqual(calls[1][0][1], "store")
      self.assertNotIn("owner-chosen", calls[1][0])
      self.assertEqual(calls[1][1]["input"], b"owner-chosen")
      self.assertTrue(all("password" not in " ".join(call[0]).lower() for call in calls))

   def test_linux_retrieval_uses_secret_service_and_skips_prompt(self):
      def run(args, **kwargs):
         self.assertEqual(args[1], "lookup")
         return subprocess.CompletedProcess(args, 0, b"owner-chosen\n", b"")
      def unexpected_prompt(_message):
         raise AssertionError("Prompt should not run for a saved credential")
      store = STORE.CredentialStore(self.temporary.name, secretTool="secret-tool",
                                    prompt=unexpected_prompt, run=run)
      with patch.object(STORE.sys, "platform", "linux"):
         self.assertEqual(store.get("fixture-34152", "taskcompass_test"), "owner-chosen")

   def test_windows_dpapi_vault_is_opt_in_and_reused(self):
      store = STORE.CredentialStore(self.temporary.name, prompt=lambda _message: "owner-chosen",
                                    vaultFactory=FakeVault)
      with patch.object(STORE.sys, "platform", "win32"):
         with self.assertRaisesRegex(RuntimeError, "only after successful fixture authentication"):
            store.get("fixture-34152", "taskcompass_test", remember=True)
         store.preflight("fixture-34152", ("taskcompass_test",), lambda *_args: True, remember=True)
         self.assertEqual(store.get("fixture-34152", "taskcompass_test"), "owner-chosen")
         path = store._windows_path("fixture-34152", "taskcompass_test")
      self.assertEqual(FakeVault.records[str(path)], {"password": "owner-chosen"})

   def test_storage_failure_names_only_the_fixture_account(self):
      def run(args, **kwargs):
         return subprocess.CompletedProcess(args, 1, b"", b"owner-chosen")
      store = STORE.CredentialStore(self.temporary.name, secretTool="secret-tool",
                                    prompt=lambda _message: "owner-chosen", run=run)
      with patch.object(STORE.sys, "platform", "linux"):
         with self.assertRaisesRegex(RuntimeError, "taskcompass_test on fixture-34152") as failure:
            store.preflight("fixture-34152", ("taskcompass_test",),
                            lambda *_args: (_ for _ in ()).throw(ValueError("auth failed")), remember=True)
      self.assertNotIn("owner-chosen", str(failure.exception))

   def test_preflight_authenticates_every_required_account_before_write_phase(self):
      prompts = []
      identities = []
      store = STORE.CredentialStore(self.temporary.name, secretTool=None,
                                    prompt=lambda message: prompts.append(message) or "owner-chosen")
      with patch.object(STORE.sys, "platform", "other"):
         result = store.preflight("fixture-34152", ("writer", "reader"),
                                  lambda account, _secret: identities.append(account) or {"account": account})
      self.assertEqual(set(result), {"writer", "reader"})
      self.assertEqual(identities, ["writer", "reader"])
      self.assertEqual(len(prompts), 2)

   def test_preflight_stops_on_authentication_failure_without_disclosing_secret(self):
      store = STORE.CredentialStore(self.temporary.name, secretTool=None,
                                    prompt=lambda _message: "owner-chosen")
      with patch.object(STORE.sys, "platform", "other"):
         with self.assertRaisesRegex(RuntimeError, "reader on fixture-34152") as failure:
            store.preflight("fixture-34152", ("writer", "reader", "admin"),
                            lambda account, _secret: (_ for _ in ()).throw(ValueError("owner-chosen"))
                            if account == "reader" else {"account": account})
      self.assertNotIn("owner-chosen", str(failure.exception))

   def test_existing_authorized_store_is_reused_before_prompt(self):
      def unexpected_prompt(_message):
         raise AssertionError("Existing authorized credential should be reused")
      store = STORE.CredentialStore(self.temporary.name, secretTool=None, prompt=unexpected_prompt,
                                    credentialLookup=lambda fixture, account:
                                    "owner-chosen" if (fixture, account) ==
                                    ("fixture-34152", "taskcompass_phase14_migrate") else None)
      with patch.object(STORE.sys, "platform", "other"):
         self.assertEqual(store.get("fixture-34152", "taskcompass_phase14_migrate"), "owner-chosen")

   def test_default_password_prompt_requires_a_terminal(self):
      store = STORE.CredentialStore(self.temporary.name, secretTool="")
      with patch.object(STORE.sys, "platform", "linux"), \
           patch.object(STORE.sys.stdin, "isatty", return_value=False):
         with self.assertRaisesRegex(RuntimeError, "Secure local password entry requires a terminal"):
            store.get("fixture-34152", "taskcompass_phase14_migrate")

   def test_owner_selected_empty_password_is_not_rejected_for_length(self):
      store = STORE.CredentialStore(self.temporary.name, secretTool="",
                                    prompt=lambda _message: "")
      with patch.object(STORE.sys, "platform", "other"):
         self.assertEqual(store.get("fixture-34152", "taskcompass_phase14_migrate"), "")

   def test_owner_selected_empty_password_can_be_reused_from_mock_protected_store(self):
      store = STORE.CredentialStore(self.temporary.name, prompt=lambda _message: "",
                                    vaultFactory=FakeVault)
      with patch.object(STORE.sys, "platform", "win32"):
         store.preflight("fixture-34152", ("taskcompass_test",), lambda *_args: True, remember=True)
         self.assertEqual(store.get("fixture-34152", "taskcompass_test"), "")

   def test_failed_authentication_never_caches_an_owner_entered_secret(self):
      calls = []
      def run(args, **kwargs):
         calls.append(args[1])
         return subprocess.CompletedProcess(args, 1 if args[1] == "lookup" else 0, b"", b"")
      store = STORE.CredentialStore(self.temporary.name, secretTool="secret-tool",
                                    prompt=lambda _message: "owner-chosen", run=run)
      with patch.object(STORE.sys, "platform", "linux"):
         with self.assertRaisesRegex(RuntimeError, "Authentication failed"):
            store.preflight("fixture-34152", ("taskcompass_test",),
                            lambda *_args: (_ for _ in ()).throw(ValueError()), remember=True)
      self.assertEqual(calls, ["lookup"])


if __name__ == "__main__":
   unittest.main()

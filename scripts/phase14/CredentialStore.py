#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Owner-entered credentials with optional OS-protected local reuse."""

from __future__ import annotations

import getpass
import hashlib
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys


class CredentialStore:
   def __init__(self, root, *, secretTool=None, prompt=None, run=None, vaultFactory=None, credentialLookup=None):
      self.root = Path(root)
      self.secretTool = secretTool if secretTool is not None else shutil.which("secret-tool")
      self.requireTty = prompt is None
      self.prompt = prompt if prompt is not None else getpass.getpass
      self.run = run if run is not None else subprocess.run
      self.vaultFactory = vaultFactory
      self.credentialLookup = credentialLookup

   def get(self, fixture, account, *, remember=False):
      if remember:
         raise RuntimeError("Credentials can be saved only after successful fixture authentication.")
      return self._retrieve(fixture, account)[0]

   def _retrieve(self, fixture, account):
      self._validate_names(fixture, account)
      stored = self._read(fixture, account)
      if stored is None and self.credentialLookup is not None:
         stored = self.credentialLookup(fixture, account)
         if stored is not None and (not isinstance(stored, str) or "\0" in stored):
            raise RuntimeError(f"Existing protected credential for {account} on {fixture} is invalid.")
      if stored is not None:
         return stored, True
      if self.requireTty and not sys.stdin.isatty():
         raise RuntimeError(f"Secure local password entry requires a terminal for {account} on {fixture}.")
      secret = self.prompt(f"Password for isolated {account} on {fixture} (not echoed): ")
      if not isinstance(secret, str) or "\0" in secret:
         raise RuntimeError(f"Invalid credential supplied for {account} on {fixture}.")
      return secret, False

   def preflight(self, fixture, accounts, identify, *, remember=False):
      """Retrieve and authenticate every required account before any write phase."""
      credentials = {}
      for account in accounts:
         self._validate_names(fixture, account)
         secret, was_stored = self._retrieve(fixture, account)
         try:
            identity = identify(account, secret)
         except Exception:
            raise RuntimeError(f"Authentication failed for {account} on {fixture}; "
                               "no password or account was changed.") from None
         if not identity:
            raise RuntimeError(f"Fixture identity verification failed for {account} on {fixture}; "
                               "no password or account was changed.")
         if remember and not was_stored:
            self._write(fixture, account, secret)
         credentials[account] = secret
      return credentials

   @staticmethod
   def _validate_names(fixture, account):
      if (not isinstance(fixture, str) or not fixture or not isinstance(account, str) or not account
              or any(character in fixture + account for character in "\0\r\n")):
         raise ValueError("Credential fixture and account identifiers must be nonempty single-line text.")

   def _linux_attributes(self, fixture, account):
      return ["application", "TaskCompass", "fixture", fixture, "account", account]

   def _read(self, fixture, account):
      if sys.platform == "win32":
         path = self._windows_path(fixture, account)
         if not path.exists():
            return None
         values = self._windows_vault(path).read()
         secret = values.get("password")
         if not isinstance(secret, str) or "\0" in secret:
            raise RuntimeError(f"Protected credential for {account} on {fixture} is invalid.")
         return secret
      if sys.platform.startswith("linux") and self.secretTool:
         result = self.run([self.secretTool, "lookup", *self._linux_attributes(fixture, account)],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
         if result.returncode == 0:
            try:
               secret = result.stdout.decode("utf-8").removesuffix("\n")
            except (AttributeError, UnicodeError):
               raise RuntimeError(f"Protected credential for {account} on {fixture} is not valid UTF-8.") from None
            if "\0" in secret:
               raise RuntimeError(f"Protected credential for {account} on {fixture} is invalid.")
            return secret
         if result.returncode != 1:
            raise RuntimeError(f"Could not read the Linux Secret Service credential for {account} on {fixture}.")
      return None

   def _write(self, fixture, account, secret):
      if sys.platform == "win32":
         path = self._windows_path(fixture, account)
         path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
         self._windows_vault(path).create({"password": secret})
         return
      if sys.platform.startswith("linux") and self.secretTool:
         result = self.run([self.secretTool, "store", "--label=TaskCompass isolated database credential",
                            *self._linux_attributes(fixture, account)], input=secret.encode("utf-8"),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
         if result.returncode != 0:
            raise RuntimeError(f"Could not store the owner-approved Secret Service credential for {account} on {fixture}.")
         return
      raise RuntimeError("Protected local credential storage is unavailable; credential was not saved.")

   def _windows_path(self, fixture, account):
      identity = hashlib.sha256((fixture + "\0" + account).encode("utf-8")).hexdigest()
      return self.root / ("credential-" + identity + ".dpapi")

   def _windows_vault(self, path):
      if self.vaultFactory is not None:
         return self.vaultFactory(path)
      module_path = Path(__file__).with_name("WindowsSecretVault.py")
      spec = importlib.util.spec_from_file_location("phase14_windows_secret_vault", module_path)
      if spec is None or spec.loader is None:
         raise RuntimeError("Windows protected credential store helper is unavailable.")
      module = importlib.util.module_from_spec(spec)
      spec.loader.exec_module(module)
      return module.SecretVault(path)

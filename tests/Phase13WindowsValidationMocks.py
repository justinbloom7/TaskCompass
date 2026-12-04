# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline Windows Stage F adapter guards. No native client is run."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "scripts/phase13/windows-db-validation.py"
SPEC = importlib.util.spec_from_file_location("phase13_windows", SOURCE)
win = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(win)


class WindowsFixtureGuards(unittest.TestCase):
   def test_pid_image_owner_and_config_path_with_spaces(self):
      image = Path("C:/Program Files/MariaDB 13.0/bin/mysqld.exe")
      config = "--defaults-file=C:/Repo Ω/build-ucrt64-stage-f-db/fixture/3313/server.ini"
      args = [config, "--console"]
      valid = {"image": str(image), "owner": "S-1-5-21-1",
               "commandLine": subprocess.list2cmdline([str(image), *args])}
      row = [{"LocalAddress": "127.0.0.1", "OwningProcess": 42}]
      with patch.object(win, "ps", return_value=json.dumps(valid)):
         win.process_identity(row, 42, valid["owner"], image, args)
         for invalid in [[{"LocalAddress": "0.0.0.0", "OwningProcess": 42}],
                         [{"LocalAddress": "127.0.0.1", "OwningProcess": 43}], row + row]:
            with self.assertRaisesRegex(RuntimeError, "listener"):
               win.process_identity(invalid, 42, valid["owner"], image, args)
         with self.assertRaisesRegex(RuntimeError, "process owner"):
            win.process_identity(row, 42, "wrong owner", image, args)

   def test_native_probe_uses_exe_and_forward_slashes(self):
      build = Path("C:/Repo Ω/tools")
      argv = [build / "TaskCompassSchema3Probe", "exercise", "synthetic-uuid",
              Path("C:/Repo Ω/fixture/3313/data")]
      with patch.object(win, "shared_run") as run:
         win.native_run(argv, env={})
         run.assert_called_once_with([build / "TaskCompassSchema3Probe.exe", "exercise",
                                      "synthetic-uuid", "C:/Repo Ω/fixture/3313/data"], env={})

   def test_missing_marker_and_changed_revision_fail_closed(self):
      with tempfile.TemporaryDirectory() as directory, patch.object(win, "FIXTURE", Path(directory)):
         with self.assertRaisesRegex(RuntimeError, "Missing fixture evidence"):
            win.prerequisites(20, "reviewed-revision")
         win.db.save(Path(directory) / "11.done.json", {"revision": "another-revision"})
         with self.assertRaisesRegex(RuntimeError, "incompatible checkpoint"):
            win.prerequisites(20, "reviewed-revision")

   def test_native_migration_preview_accepts_crlf_only_as_transport(self):
      expected = [b"a\nb\n", b"b\n", b"c\n"]
      with patch.object(win.db, "git_bytes", side_effect=expected), \
           patch.object(win.db, "run", side_effect=[SimpleNamespace(stdout=s.replace(b"\n", b"\r\n")) for s in expected]):
         win.verify_embedded("reviewed-revision")
      with patch.object(win.db, "git_bytes", return_value=b"expected"), \
           patch.object(win.db, "run", return_value=SimpleNamespace(stdout=b"changed")):
         with self.assertRaisesRegex(RuntimeError, "Embedded migration"):
            win.verify_embedded("reviewed-revision")

   def test_connected_clients_stop_capture(self):
      with patch.object(win, "ps", return_value='[{"LocalAddress":"127.0.0.1"}]'):
         with self.assertRaisesRegex(RuntimeError, "Close other fixture clients"):
            win.closed_clients(3313)

   def test_provision_applies_private_acl_after_initializer_before_bootstrap(self):
      with tempfile.TemporaryDirectory() as directory:
         instance = win.WindowsInstance(Path(directory), 3313)
         events = []
         with patch.object(win, "listener", return_value=[]), \
              patch.object(win, "account_secret", return_value="a"), \
              patch.object(win, "protected_new", side_effect=lambda path: path.mkdir()), \
              patch.object(win, "private", side_effect=lambda path: events.append("verify")), \
              patch.object(win, "ps", side_effect=lambda action, path: events.append(action) or "OK"), \
              patch.object(win, "BINS", {"init": "fixture-init.exe", "server": "fixture-server.exe"}), \
              patch.object(win.db, "run", side_effect=lambda args, **kwargs: events.append(args[0])), \
              patch.object(instance, "start", side_effect=lambda: events.append("start")):
            instance.provision()
         self.assertEqual(events, ["verify", "fixture-init.exe", "protect-initialized-data",
                                  "verify", "fixture-server.exe", "start"])

   def test_simple_password_hash_is_computed_without_a_child(self):
      with patch.object(win.db, "run", side_effect=AssertionError("unexpected child")):
         result = win.native_password_hash("a")
      self.assertRegex(result, r"^\*[0-9A-F]{40}$")


if __name__ == "__main__":
   unittest.main()

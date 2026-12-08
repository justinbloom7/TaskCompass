# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline Windows Stage F adapter guards. No native client is run."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

SOURCE = Path(__file__).resolve().parents[1] / "scripts/phase13/windows-db-validation.py"
SPEC = importlib.util.spec_from_file_location("phase13_windows", SOURCE)
win = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(win)


class WindowsFixtureGuards(unittest.TestCase):
   def test_restart_recovery_uses_preserved_capture_and_does_not_replay_shutdown(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory)
         fixture = base / "fixture"
         (fixture / "3313").mkdir(parents=True)
         (fixture / "3313/launcher.log").write_text("2026-12-03 21:39:56 Shutdown complete\n", encoding="utf-8")
         (base / "active-stage").mkdir()
         interrupted = fixture / "14-restart-evidence"
         interrupted.mkdir()
         before = interrupted / "before.sql"
         before.write_bytes(b"x" * win.RESTART_BYTES)
         win.db.save(fixture / "upgraded.json", {})
         transition = {"beforeSha256": win.db.file_hash(before)}
         evidence = fixture / "14-restart-recovery-evidence"
         with patch.multiple(win, BASE=base, FIXTURE=fixture), \
              patch.object(win, "verify_run"), patch.object(win, "installation_stamp"), \
              patch.object(win, "restart_transition", return_value=transition), \
              patch.object(win, "prerequisites"), patch.object(win, "private"), \
              patch.object(win, "listener", return_value=[]), patch.object(win, "account_secret", return_value="a"), \
              patch.object(win, "closed_clients"), patch.object(win.db, "schema_identity", return_value={}), \
              patch.object(win.WindowsInstance, "check_config"), patch.object(win.WindowsInstance, "start") as start, \
              patch.object(win.WindowsInstance, "sql") as sql, \
              patch.object(win.WindowsInstance, "dump", side_effect=lambda account, secret, path, **k: path.write_bytes(before.read_bytes())):
            with patch.object(win, "ps", return_value='[{"ProcessId":42}]'):
               with self.assertRaisesRegex(RuntimeError, "still active"):
                  win.recover_restart("corrected")
            self.assertFalse(evidence.exists())
            with patch.object(win, "ps", return_value="[]"):
               win.recover_restart("corrected")
            start.assert_called_once()
            sql.assert_not_called()
         self.assertTrue((evidence / "interrupted-stage-reservation").is_dir())
         self.assertEqual(win.db.load(fixture / "14-restart.done.json"), {"revision": "corrected"})
         self.assertEqual(win.db.file_hash(before), transition["beforeSha256"])

   def test_pid_image_owner_and_config_path_with_spaces(self):
      image = Path("C:/Program Files/MariaDB 13.0/bin/mysqld.exe")
      config = "--defaults-file=C:/Repo Ω/build-ucrt64-stage-f-db/fixture/3313/server.ini"
      args = [config, "--console"]
      valid = {"image": str(image), "owner": "S-1-5-21-1",
               "commandLine": subprocess.list2cmdline([str(image), *args])}
      row = [{"LocalAddress": "127.0.0.1", "OwningProcess": 42}]
      with patch.object(win, "ps", return_value=json.dumps(valid)):
         win.process_identity(row, 42, valid["owner"], image, args, 34140)
         for invalid in [[{"LocalAddress": "0.0.0.0", "OwningProcess": 42}],
                         [{"LocalAddress": "127.0.0.1", "OwningProcess": 43}], row + row]:
            with self.assertRaisesRegex(RuntimeError, "Port: 34140; expected:.*observed:"):
               win.process_identity(invalid, 42, valid["owner"], image, args, 34140)
         with self.assertRaisesRegex(RuntimeError, "process owner"):
            win.process_identity(row, 42, "wrong owner", image, args, 34140)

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
         bootstrapInput = []
         def record_run(args, **kwargs):
            events.append(args[0])
            if "--bootstrap" in args:
               bootstrapInput.append(kwargs["input"].decode("ascii"))
            return subprocess.CompletedProcess(args, 0, b"", b"")
         with patch.object(win, "listener", return_value=[]), \
              patch.object(win, "account_secret", return_value="a"), \
              patch.object(win, "protected_new", side_effect=lambda path: path.mkdir()), \
              patch.object(win, "private", side_effect=lambda path: events.append("verify")), \
              patch.object(win, "ps", side_effect=lambda action, path: events.append(action) or "OK"), \
              patch.object(win, "BINS", {"init": "fixture-init.exe", "server": "fixture-server.exe"}), \
              patch.object(win, "run_with_progress", side_effect=record_run), \
              patch.object(instance, "start", side_effect=lambda: events.append("start")):
            instance.provision(bootstrap_sql="REVOKE ALL PRIVILEGES ON `test`.* FROM PUBLIC;\n",
                               admin_secret="a")
         self.assertEqual(events, ["verify", "fixture-init.exe", "protect-initialized-data",
                                  "verify", "fixture-server.exe", "start"])
         sql = bootstrapInput[0]
         self.assertIn("FLUSH PRIVILEGES;\nREVOKE ALL PRIVILEGES ON `test`.* FROM PUBLIC;\n-- end.", sql)
         self.assertLess(sql.index("UPDATE mysql.global_priv"), sql.index("FLUSH PRIVILEGES;"))

   def test_bootstrapReactivatesGrantTablesBeforePublicGrantRevocation(self):
      with tempfile.TemporaryDirectory() as directory:
         instance = win.WindowsInstance(Path(directory), 34140)
         captured = []
         def run(args, **kwargs):
            if "--bootstrap" in args:
               captured.append(kwargs["input"].decode("ascii"))
            return subprocess.CompletedProcess(args, 0, b"", b"")
         with patch.object(win, "listener", return_value=[]), \
              patch.object(win, "account_secret", return_value="fixture-secret"), \
              patch.object(win, "native_password_hash", return_value="*0123456789ABCDEF"), \
              patch.object(win, "protected_new", side_effect=lambda path: path.mkdir()), \
              patch.object(win, "private"), \
              patch.object(win, "ps", return_value="OK"), \
              patch.object(win, "BINS", {"init": "fixture-init.exe", "server": "fixture-server.exe"}), \
              patch.object(win, "run_with_progress", side_effect=run), \
              patch.object(instance, "start"):
            instance.provision(bootstrap_sql="REVOKE ALL PRIVILEGES ON `test`.* FROM PUBLIC;\n",
                               admin_secret="fixture-secret")
         sql = captured[0]
         self.assertLess(sql.index("UPDATE mysql.global_priv"), sql.index("FLUSH PRIVILEGES;"))
         self.assertLess(sql.index("FLUSH PRIVILEGES;"), sql.index("REVOKE ALL PRIVILEGES"))
         self.assertNotIn("fixture-secret", sql)

   def test_bootstrap_failure_preserves_redacted_diagnostics_and_partial_fixture(self):
      with tempfile.TemporaryDirectory() as directory:
         instance = win.WindowsInstance(Path(directory), 34140)
         digest = "*0123456789ABCDEF"
         def run(args, **kwargs):
            if "--bootstrap" in args:
               return subprocess.CompletedProcess(args, 1, f"failed {digest}\r\n".encode("ascii"),
                                                  f"denied {digest}\r\n".encode("ascii"))
            return subprocess.CompletedProcess(args, 0, b"", b"")
         with patch.object(win, "listener", return_value=[]), \
              patch.object(win, "account_secret", return_value="fixture-secret"), \
              patch.object(win, "native_password_hash", return_value=digest), \
              patch.object(win, "protected_new", side_effect=lambda path: path.mkdir()), \
              patch.object(win, "private"), \
              patch.object(win, "ps", return_value="OK"), \
              patch.object(win, "DIAGNOSTIC_SECRETS", ("admin-secret", "fixture-secret")), \
              patch.object(win, "BINS", {"init": "fixture-init.exe", "server": "fixture-server.exe"}), \
              patch.object(win, "run_with_progress", side_effect=run), \
              patch.object(instance, "start") as start:
            with self.assertRaisesRegex(RuntimeError, "offline bootstrap for port 34140 failed") as caught:
               instance.provision(admin_secret="fixture-secret")
         self.assertNotIn(digest, str(caught.exception))
         self.assertIn("stdout evidence", str(caught.exception))
         self.assertIn("stderr evidence", str(caught.exception))
         self.assertIn("--- redacted stdout ---", str(caught.exception))
         self.assertIn("--- redacted stderr ---", str(caught.exception))
         self.assertEqual((instance.root / "bootstrap.stdout.log").read_bytes(),
                          b"failed <redacted>\r\n")
         self.assertEqual((instance.root / "bootstrap.stderr.log").read_bytes(),
                          b"denied <redacted>\r\n")
         self.assertNotIn(b"fixture-secret", (instance.root / "bootstrap.stdout.log").read_bytes())
         self.assertNotIn(b"fixture-secret", (instance.root / "bootstrap.stderr.log").read_bytes())
         self.assertTrue(instance.data.is_dir())
         start.assert_not_called()

   def test_initializer_failureCapturesRedactedOutputAndStopsBeforeBootstrap(self):
      with tempfile.TemporaryDirectory() as directory:
         instance = win.WindowsInstance(Path(directory), 34140)
         calls = []
         def run(args, **kwargs):
            calls.append(args)
            return subprocess.CompletedProcess(args, 2, b"init admin-secret\r\n",
                                               b"initializer failed fixture-secret\r\n")
         with patch.object(win, "listener", return_value=[]), \
              patch.object(win, "account_secret", return_value="fixture-secret"), \
              patch.object(win, "protected_new", side_effect=lambda path: path.mkdir()), \
              patch.object(win, "private"), \
              patch.object(win, "ps", return_value="OK"), \
              patch.object(win, "DIAGNOSTIC_SECRETS", ("admin-secret", "fixture-secret")), \
              patch.object(win, "BINS", {"init": "fixture-init.exe", "server": "fixture-server.exe"}), \
              patch.object(win, "run_with_progress", side_effect=run), \
              patch.object(instance, "start") as start:
            with self.assertRaisesRegex(RuntimeError, "initializer for port 34140 failed \(exit status 2\)") as caught:
               instance.provision(admin_secret="admin-secret")
         self.assertEqual(len(calls), 1)
         self.assertIn("--verbose-bootstrap", calls[0])
         self.assertNotIn("admin-secret", str(caught.exception))
         self.assertNotIn("fixture-secret", str(caught.exception))
         self.assertIn("exit status 2", str(caught.exception))
         self.assertIn("stdout evidence", str(caught.exception))
         self.assertIn("stderr evidence", str(caught.exception))
         self.assertTrue(instance.data.is_dir())
         output = (instance.root / "initialize.stdout.log").read_bytes()
         error = (instance.root / "initialize.stderr.log").read_bytes()
         self.assertNotIn(b"admin-secret", output + error)
         self.assertNotIn(b"fixture-secret", output + error)
         self.assertIn(b"<redacted>", output + error)
         start.assert_not_called()

   def test_initializerHeartbeatReportsLongOperation(self):
      messages = []
      process = type("Process", (), {"returncode": 0,
                                    "communicate": lambda self, **_kwargs: None})()
      communicate = Mock(side_effect=[subprocess.TimeoutExpired("initializer", 15),
                                      (b"ready\n", b"")])
      process.communicate = communicate
      with patch.object(win.subprocess, "Popen", return_value=process), \
           patch.object(win, "PROGRESS_CALLBACK", messages.append):
         result = win.run_with_progress(["initializer"], cwd=".", env={},
                                        operation="MariaDB initializer for port 34140",
                                        heartbeat_seconds=15)
      self.assertEqual(result.returncode, 0)
      self.assertEqual(result.stdout, b"ready\n")
      self.assertTrue(any("still running (" in message and "34140" in message
                          for message in messages))

   def test_sql_failure_captures_redacted_output_and_status(self):
      with tempfile.TemporaryDirectory() as directory:
         instance = win.WindowsInstance(Path(directory), 34140)
         instance.root.mkdir()
         instance.admin_secret = "admin-secret"
         failure = subprocess.CompletedProcess(
            ["fixture-client"], 1, b"query admin-secret\r\n", b"denied fixture-secret\r\n")
         with patch.object(instance, "args", return_value=["fixture-client"]), \
              patch.object(win, "private"), \
              patch.object(win.subprocess, "run", return_value=failure):
            with self.assertRaisesRegex(RuntimeError, "exit status 1") as caught:
               instance.sql("SELECT 1", secret="fixture-secret")
         message = str(caught.exception)
         self.assertNotIn("admin-secret", message)
         self.assertNotIn("fixture-secret", message)
         diagnostics = instance.root / "diagnostics"
         captured = b"".join(path.read_bytes() for path in diagnostics.iterdir())
         self.assertNotIn(b"admin-secret", captured)
         self.assertNotIn(b"fixture-secret", captured)
         self.assertIn(b"<redacted>", captured)

   def test_simple_password_hash_is_computed_without_a_child(self):
      with patch.object(win.db, "run", side_effect=AssertionError("unexpected child")):
         result = win.native_password_hash("a")
      self.assertRegex(result, r"^\*[0-9A-F]{40}$")

   def test_recovery_checks_build_inputs(self):
      allowed = b"scripts/phase13/windows-db-validation.py\0docs/milestones/Phase1.3.md\0"
      with patch.object(win.db, "run"), patch.object(win.db, "git_bytes", return_value=allowed):
         win.verify_recovery_source("corrected")
      with patch.object(win.db, "run"), patch.object(win.db, "git_bytes",
                                                    return_value=allowed + b"tests/Schema3NativeProbe.cpp\0"):
         with self.assertRaisesRegex(RuntimeError, "unexpected source changes"):
            win.verify_recovery_source("changed")

   def test_recovery_refuses_active_fixture_and_preserves_inactive_run(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "build-ucrt64-stage-f-db"
         fixture = base / "fixture"
         build = base / "tools"
         instance = win.WindowsInstance(fixture, 3313)
         instance.data.mkdir(parents=True)
         build.mkdir()
         win.db.new_file(instance.config, instance.configuration())
         evidence = fixture / "11-evidence"
         evidence.mkdir()
         win.db.new_file(evidence / "checkpoint.log", "Creation of the database was successful\nUnexpected fixture ACL")
         for name in win.TOOLS:
            win.db.new_file(build / name, name)
         old = {"revision": win.FAILED_ACL_REVISION, "schema": {},
                "installation": {key: {"path": str(base / (key + ".exe"))}
                                 for key in ("server", "init", "sql", "dump")},
                "binaries": {name: win.db.file_hash(build / name) for name in win.TOOLS}}
         win.db.save(base / "18.done.json", old)
         archive = base.with_name(base.name + "-failed-stage19-22dd518")
         with patch.multiple(win, BASE=base, BUILD=build, FIXTURE=fixture, BINS={}), \
              patch.object(win, "verify_recovery_source"), patch.object(win, "verify_run"), \
              patch.object(win, "installation_stamp"), patch.object(win, "private"), \
              patch.object(win, "verify_embedded"), patch.object(win, "listener", return_value=[]), \
              patch.object(win, "protected_new", side_effect=lambda path: path.mkdir()), \
              patch.object(win.db, "schema_inputs", return_value={}), patch.object(win.db, "reviewed_checkout"):
            with patch.object(win, "ps", side_effect=["OK", '[{"ProcessId":42}]']):
               with self.assertRaisesRegex(RuntimeError, "still active"):
                  win.recover_stage19("corrected")
            self.assertFalse(archive.exists())
            with patch.object(win, "ps", side_effect=["OK", "[]"]):
               win.recover_stage19("corrected")
         self.assertEqual(win.db.load(archive / "18.done.json"), old)
         self.assertTrue((archive / "fixture/11-evidence/checkpoint.log").exists())
         self.assertFalse(fixture.exists())
         self.assertEqual(win.db.load(base / "18.done.json")["revision"], "corrected")
         self.assertEqual({name: win.db.file_hash(build / name) for name in win.TOOLS}, old["binaries"])


if __name__ == "__main__":
   unittest.main()

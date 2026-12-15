# SPDX-License-Identifier: GPL-3.0-or-later
"""Focused offline tests for restart-safe isolated database readiness."""
import importlib.util
import json
import os
from pathlib import Path
import stat
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
   spec = importlib.util.spec_from_file_location(name, path)
   module = importlib.util.module_from_spec(spec)
   spec.loader.exec_module(module)
   return module


ready = load("phase13_readiness_tests", ROOT / "scripts/phase13/DatabaseReadiness.py")
linux = load("phase13_linux_readiness_tests", ROOT / "scripts/phase13/linux-db-validation.py")
windows = load("phase13_windows_readiness_tests", ROOT / "scripts/phase13/windows-db-validation.py")


class DatabaseReadinessTests(unittest.TestCase):
   def execute(self, observation, *, start=None, verify=None, preserve=None):
      calls = []
      def inspect():
         calls.append("inspect")
         return observation
      def validate():
         calls.append("validate")
      def preserveMarkers(markers):
         calls.append(("preserve", markers))
         return preserve if preserve is not None else markers
      def startFixture():
         calls.append("start")
         if start:
            start()
      def wait():
         calls.append("wait")
      def verifyFixture():
         calls.append("verify")
         if verify:
            verify()
      state = ready.ensure_ready(inspect=inspect, validate_fixture=validate,
                                 preserve_markers=preserveMarkers, start=startFixture,
                                 wait=wait, verify=verifyFixture, report=calls.append)
      return state, calls

   def test_already_running_valid_instance_is_verified_without_start(self):
      state, calls = self.execute({"state": "running"})
      self.assertEqual(state, "already-running")
      self.assertEqual(calls, ["inspect", "verify", "already-running"])

   def test_host_reboot_and_stale_pid_preserve_marker_then_restart_same_fixture(self):
      state, calls = self.execute({"state": "stopped", "stale_markers": ["server.pid"]})
      self.assertEqual(state, "restarted")
      self.assertIn(("preserve", ["server.pid"]), calls)
      self.assertLess(calls.index("validate"), calls.index("start"))
      self.assertLess(calls.index("start"), calls.index("wait"))
      self.assertEqual(calls.count("start"), 1)

   def test_listener_or_reused_pid_conflict_never_starts(self):
      for reason in ("unexpected listener", "reused PID"):
         with self.subTest(reason=reason):
            with self.assertRaises(ready.ReadinessError):
               self.execute({"state": "conflict", "reason": reason})

   def test_startup_failure_and_timeout_are_not_retried(self):
      for failure in (RuntimeError("startup exit 1"), TimeoutError("readiness timeout")):
         starts = []
         def fail():
            starts.append(1)
            raise failure
         calls = []
         with self.assertRaises(type(failure)):
            ready.ensure_ready(inspect=lambda: {"state": "stopped"}, validate_fixture=lambda: None,
                               preserve_markers=lambda markers: markers, start=fail,
                               wait=lambda: calls.append("wait"), verify=lambda: None)
         self.assertEqual(len(starts), 1)
         self.assertNotIn("wait", calls)

   def test_identity_grant_or_interrupted_checkpoint_mismatch_blocks_continuation(self):
      for mismatch in ("database identity", "grant", "migration checkpoint"):
         with self.subTest(mismatch=mismatch):
            starts = []
            with self.assertRaisesRegex(RuntimeError, mismatch):
               ready.ensure_ready(inspect=lambda: {"state": "stopped"}, validate_fixture=lambda: None,
                  preserve_markers=lambda markers: markers, start=lambda: starts.append("started"),
                  wait=lambda: None, verify=lambda: (_ for _ in ()).throw(RuntimeError(mismatch)))
            self.assertEqual(starts, ["started"])

   def test_successful_checkpoint_state_is_not_mutated_or_replayed(self):
      checkpoint = {"stage": 3, "status": "PASS", "sha256": "sealed"}
      before = checkpoint.copy()
      databaseCommands = []
      self.execute({"state": "stopped", "stale_markers": ["server.pid"]},
                   start=lambda: None, verify=lambda: None)
      self.assertEqual(checkpoint, before)
      self.assertEqual(databaseCommands, [])

   def test_windows_stale_pid_is_only_stale_when_process_is_absent(self):
      with tempfile.TemporaryDirectory() as directory:
         root = Path(directory) / "fixture"
         target = windows.WindowsInstance(root, 34140)
         target.root.mkdir(parents=True)
         target.data.mkdir()
         with target.config.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(target.configuration())
         with target.pid.open("w", encoding="ascii", newline="\n") as stream:
            stream.write("8123\n")
         fakeServer = root / "mysqld.exe"
         fakeServer.write_bytes(b"binary")
         with patch.object(windows, "BINS", {"server": fakeServer}), \
              patch.object(windows, "OWNER", "S-1-5-21-1"), \
              patch.object(windows, "private"), patch.object(windows, "listener", return_value=[]), \
              patch.object(windows, "ps", side_effect=[json.dumps({"exists": False}), "[]"]):
            observed = target._observe_readiness()
            self.assertEqual(observed["state"], "stopped")
            self.assertEqual(observed["stale_markers"], [target.pid])
         with patch.object(windows, "BINS", {"server": fakeServer}), \
              patch.object(windows, "OWNER", "S-1-5-21-1"), \
              patch.object(windows, "private"), patch.object(windows, "listener", return_value=[]), \
              patch.object(windows, "ps", side_effect=[json.dumps({"exists": True}),
                  json.dumps({"owner": "S-1-5-21-other", "image": "other.exe", "commandLine": "other"})]):
            with self.assertRaisesRegex(RuntimeError, "reused by another process"):
               target._observe_readiness()

   def test_windows_unexpected_listener_blocks_start(self):
      with tempfile.TemporaryDirectory() as directory:
         root = Path(directory) / "fixture"
         target = windows.WindowsInstance(root, 34140)
         target.root.mkdir(parents=True)
         target.data.mkdir()
         with target.config.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(target.configuration())
         server = root / "mysqld.exe"
         server.write_bytes(b"binary")
         with patch.object(windows, "BINS", {"server": server}), \
              patch.object(windows, "private"), \
              patch.object(windows, "listener", return_value=[{"LocalAddress": "127.0.0.1", "OwningProcess": 99}]):
            with self.assertRaisesRegex(RuntimeError, "without its PID marker"):
               target._observe_readiness()

   def test_windows_restart_reuses_existing_datadir_and_keeps_checkpoint(self):
      with tempfile.TemporaryDirectory() as directory:
         target = windows.WindowsInstance(Path(directory) / "fixture", 34140)
         target.root.mkdir(parents=True)
         target.data.mkdir()
         with target.config.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(target.configuration())
         target.pid.write_text("8123\n", encoding="ascii")
         checkpoint = target.root / "stage03-pass.json"
         checkpoint.write_text('{"status":"PASS"}\n', encoding="utf-8")
         originalData = target.data
         seen = []
         with patch.object(windows, "private"), \
              patch.object(target, "_observe_readiness", return_value={
                 "state": "stopped", "stale_markers": [target.pid]}), \
              patch.object(target, "start", side_effect=lambda: seen.append(target.data)), \
              patch.object(target, "_verify_readiness"):
            result = target.guard()
         self.assertEqual(result, "restarted")
         self.assertEqual(seen, [originalData])
         self.assertTrue(originalData.is_dir())
         self.assertEqual(checkpoint.read_text(encoding="utf-8"), '{"status":"PASS"}\n')
         self.assertTrue(list(target.root.glob("server.pid.stale-*")))

   def test_linux_stale_pid_and_socket_markers_are_archived_without_fixture_replacement(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory)
         target = linux.Instance(base, 34140)
         target.root.mkdir(mode=0o700)
         target.data.mkdir(mode=0o700)
         target.socket.write_bytes(b"stale socket marker")
         target.pid.write_text("99999999\n", encoding="ascii")
         with target.config.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(target.configuration())
         target.config.chmod(0o600)
         target.pid.chmod(0o600)
         with patch.object(linux, "BINS", linux.BINS | {"server": "/bin/true"}), \
              patch.object(linux, "listener", return_value=""), \
              patch.object(linux, "private_directory"), patch.object(target, "_validate_server_executable"), \
              patch.object(Path, "is_socket", return_value=True):
            observation = target._observe_readiness()
            self.assertEqual(observation["state"], "stopped")
            archived = target._preserve_stale_markers(observation["stale_markers"])
         self.assertEqual(len(archived), 2)
         self.assertFalse(target.pid.exists())
         self.assertFalse(target.socket.exists())
         self.assertTrue(all(path.is_file() for path in archived))
         self.assertTrue(target.data.is_dir())

   def test_linux_listener_netlink_denial_is_indeterminate(self):
      result = SimpleNamespace(returncode=0, stdout="", stderr="Cannot open netlink socket: Operation not permitted")
      with patch.object(linux.subprocess, "run", return_value=result):
         with self.assertRaisesRegex(RuntimeError, "indeterminate.*Operation not permitted"):
            linux.listener(34142)

   def test_linux_listener_command_failure_is_indeterminate(self):
      result = SimpleNamespace(returncode=1, stdout="", stderr="permission denied")
      with patch.object(linux.subprocess, "run", return_value=result):
         with self.assertRaisesRegex(RuntimeError, "indeterminate.*permission denied"):
            linux.listener(34142)

   def test_linux_uninspectable_proc_inventory_never_marks_fixture_stopped(self):
      with tempfile.TemporaryDirectory() as directory:
         target = linux.Instance(Path(directory), 34142)
         target.root.mkdir(mode=0o700)
         target.data.mkdir(mode=0o700)
         target.pid.write_text("99999999\n", encoding="ascii")
         with target.config.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(target.configuration())
         target.config.chmod(0o600)
         target.pid.chmod(0o600)
         originalIterdir = Path.iterdir
         def unreadableProc(path):
            if path == Path("/proc"):
               raise PermissionError("restricted process inventory")
            return originalIterdir(path)
         with patch.object(linux, "BINS", linux.BINS | {"server": "/bin/true"}), \
              patch.object(linux, "listener", return_value=""), \
              patch.object(linux, "private_directory"), \
              patch.object(target, "_validate_server_executable"), \
              patch.object(Path, "iterdir", unreadableProc):
            observed = target._observe_readiness()
         self.assertEqual(observed["state"], "indeterminate")
         self.assertIn("Cannot establish complete MariaDB process state", observed["reason"])
         self.assertTrue(target.pid.exists())
         self.assertFalse(list(target.root.glob("server.pid.stale-*")))

   def test_linux_live_host_owned_listener_is_adopted_without_duplicate_start(self):
      with tempfile.TemporaryDirectory() as directory:
         target = linux.Instance(Path(directory), 34142)
         target.root.mkdir(mode=0o700)
         target.data.mkdir(mode=0o700)
         target.pid.write_text("41463\n", encoding="ascii")
         target.socket.touch()
         with target.config.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(target.configuration())
         target.config.chmod(0o600)
         target.pid.chmod(0o600)
         rows = "LISTEN 0 80 127.0.0.1:34142 0.0.0.0:* users:((\"mariadbd\",pid=41463,fd=19))"
         originalStat = Path.stat
         originalReadBytes = Path.read_bytes
         def processStat(path, *args, **kwargs):
            if path == Path("/proc/41463"):
               return SimpleNamespace(st_uid=1000)
            return originalStat(path, *args, **kwargs)
         def processReadBytes(path):
            if path == Path("/proc/41463/cmdline"):
               return os.fsencode(f"/bin/true\0--defaults-file={target.config}\0")
            return originalReadBytes(path)
         with patch.object(linux, "BINS", linux.BINS | {"server": "/bin/true"}), \
              patch.object(linux, "listener", return_value=rows), \
              patch.object(linux, "private_directory"), \
              patch.object(target, "_validate_server_executable"), \
              patch.object(Path, "is_socket", return_value=True), \
              patch.object(Path, "stat", processStat), \
              patch.object(Path, "read_bytes", processReadBytes), \
              patch("os.getuid", return_value=1000):
            observed = target._observe_readiness()
         self.assertEqual(observed, {"state": "running"})
         self.assertTrue(target.pid.exists())
         self.assertTrue(target.socket.exists())

   def test_linux_displaced_markers_require_exact_live_listener_adoption(self):
      with tempfile.TemporaryDirectory() as directory:
         target = linux.Instance(Path(directory), 34142)
         target.root.mkdir(mode=0o700)
         target.data.mkdir(mode=0o700)
         suffix = "20261215T100457Z-2"
         pidMarker = target.root / f"server.pid.stale-{suffix}"
         socketMarker = target.root / f"server.sock.stale-{suffix}"
         pidMarker.write_text("41463\n", encoding="ascii")
         socketMarker.write_bytes(b"preserved socket evidence")
         with target.config.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(target.configuration())
         target.config.chmod(0o600)
         originalLstat = Path.lstat
         originalStat = Path.stat
         originalReadBytes = Path.read_bytes
         def fakeLstat(path):
            if path == socketMarker:
               return SimpleNamespace(st_mode=stat.S_IFSOCK)
            return originalLstat(path)
         def fakeStat(path, *args, **kwargs):
            if path == Path("/proc/41463"):
               return SimpleNamespace(st_uid=1000)
            return originalStat(path, *args, **kwargs)
         def fakeReadBytes(path):
            if path == Path("/proc/41463/cmdline"):
               return os.fsencode(f"/bin/true\0--defaults-file={target.config}\0")
            return originalReadBytes(path)
         rows = "LISTEN 0 80 127.0.0.1:34142 0.0.0.0:* users:((\"mariadbd\",pid=41463,fd=19))"
         with patch.object(linux, "BINS", linux.BINS | {"server": "/bin/true"}), \
              patch.object(linux, "listener", return_value=rows), \
              patch.object(linux, "private_directory"), \
              patch.object(target, "_validate_server_executable"), \
              patch.object(Path, "lstat", fakeLstat), \
              patch.object(Path, "stat", fakeStat), \
              patch.object(Path, "read_bytes", fakeReadBytes), \
              patch("os.getuid", return_value=1000), \
              patch("os.readlink", return_value=str(target.data)):
            observed = target._observe_readiness()
         self.assertEqual(observed["state"], "running")
         self.assertEqual(observed["preserved_markers"], [str(pidMarker), str(socketMarker)])
         self.assertEqual(pidMarker.read_text(encoding="utf-8"), "41463\n")
         self.assertEqual(socketMarker.read_bytes(), b"preserved socket evidence")

   def test_linux_listener_inspection_failure_cannot_archive_markers_or_start_server(self):
      with tempfile.TemporaryDirectory() as directory:
         target = linux.Instance(Path(directory), 34142)
         target.root.mkdir(mode=0o700)
         target.data.mkdir(mode=0o700)
         target.pid.write_text("41463\n", encoding="ascii")
         target.socket.write_bytes(b"socket marker evidence")
         checkpoint = target.root / "stage-h-account-setup-pass.json"
         checkpoint.write_text('{"status":"PASS"}\n', encoding="utf-8")
         with target.config.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(target.configuration())
         target.config.chmod(0o600)
         target.pid.chmod(0o600)
         start = []
         with patch.object(linux, "BINS", linux.BINS | {"server": "/bin/true"}), \
              patch.object(linux, "private_directory"), \
              patch.object(target, "_validate_server_executable"), \
              patch.object(linux.subprocess, "run", return_value=SimpleNamespace(
                 returncode=0, stdout="", stderr="Cannot open netlink socket: Operation not permitted")):
            with self.assertRaisesRegex(ready.ReadinessError, "ambiguous"):
               ready.ensure_ready(inspect=target._observe_readiness,
                  validate_fixture=lambda: None,
                  preserve_markers=target._preserve_stale_markers,
                  start=lambda: start.append("start"), wait=lambda: None,
                  verify=lambda: None)
         self.assertEqual(start, [])
         self.assertEqual(target.pid.read_text(encoding="utf-8"), "41463\n")
         self.assertEqual(target.socket.read_bytes(), b"socket marker evidence")
         self.assertFalse(list(target.root.glob("*.stale-*")))
         self.assertEqual(checkpoint.read_text(encoding="utf-8"), '{"status":"PASS"}\n')

   def test_linux_verified_stopped_fixture_starts_once_and_preserves_evidence(self):
      with tempfile.TemporaryDirectory() as directory:
         target = linux.Instance(Path(directory), 34142)
         target.root.mkdir(mode=0o700)
         target.data.mkdir(mode=0o700)
         target.pid.write_text("99999999\n", encoding="ascii")
         target.socket.write_bytes(b"stale marker")
         checkpoint = target.root / "previous-pass.json"
         checkpoint.write_text('{"status":"PASS"}\n', encoding="utf-8")
         with target.config.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(target.configuration())
         target.config.chmod(0o600)
         target.pid.chmod(0o600)
         starts = []
         originalIterdir = Path.iterdir
         def visibleProc(path):
            if path == Path("/proc"):
               return iter(())
            return originalIterdir(path)
         with patch.object(linux, "BINS", linux.BINS | {"server": "/bin/true"}), \
              patch.object(linux, "listener", return_value=""), \
              patch.object(linux, "private_directory"), \
              patch.object(target, "_validate_server_executable"), \
              patch.object(target, "start", side_effect=lambda: starts.append(target.data)), \
              patch.object(target, "_verify_process"), \
              patch.object(Path, "is_socket", return_value=True), \
              patch.object(Path, "iterdir", visibleProc):
            result = target.guard()
         self.assertEqual(result, "restarted")
         self.assertEqual(starts, [target.data])
         self.assertEqual(len(list(target.root.glob("server.*.stale-*"))), 2)
         self.assertEqual(checkpoint.read_text(encoding="utf-8"), '{"status":"PASS"}\n')
         self.assertTrue(target.data.is_dir())


if __name__ == "__main__":
   unittest.main()

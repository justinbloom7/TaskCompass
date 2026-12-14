#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline tests for the Stage F native runner and evidence boundary."""

from __future__ import annotations

import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/phase14/linux-stage-f-native-fixture.py"
SPEC = importlib.util.spec_from_file_location("stage_f_native_fixture", SCRIPT)
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)

DATASET = "86061cd6-37ba-4890-b6af-0ea86d53a44c"
CONTEXT = "00000000-0000-4000-8000-000000000001"
TASK = "00000000-0000-4000-8000-000000000002"
WRITER_SECRET = "owner-selected-writer-value"
READER_SECRET = "owner-selected-reader-value"


def row(table, *values):
   def sql(value):
      if value is None:
         return "NULL"
      if isinstance(value, int):
         return str(value)
      return "'" + str(value).replace("'", "''") + "'"
   return f"INSERT INTO `{table}` VALUES ({','.join(sql(value) for value in values)});\n".encode("utf-8")


def before_dump():
   return (row("DatasetPlanning", DATASET, "America/Denver", 7, 31, None, 100, 1)
           + row("Context", CONTEXT, DATASET, "Offline Context", "1", 100, 100, None, None, None, 1)
           + row("Task", TASK, DATASET, 100, 100, None, 1, "Preserved Task"))


def after_dump(extra_task=False):
   content = (row("DatasetPlanning", DATASET, "America/Denver", 1, 31, 123456, 200, 2)
              + row("Context", CONTEXT, DATASET, "Offline Context", "1", 100, 300, None, None, 7654321, 2)
              + row("Task", TASK, DATASET, 100, 100, None, 1, "Preserved Task")
              + row("UserPreference", "00000000-0000-4000-8000-000000000011", runner.DEFAULT_USER_ID,
                    None, None, "stageF.probe.offline", 1, '{"probe":"user"}', 201, 201, None, 1)
              + row("UserPreference", "00000000-0000-4000-8000-000000000012", runner.DEFAULT_USER_ID,
                    DATASET, None, "stageF.probe.offline", 1, '{"probe":"dataset"}', 201, 201, None, 1)
              + row("UserPreference", "00000000-0000-4000-8000-000000000013", runner.DEFAULT_USER_ID,
                    None, "desktop", "stageF.probe.offline", 1, '{"probe":"application"}', 201, 201, None, 1)
              + row("CommandRecord", "00000000-0000-4000-8000-000000000021", "operation", DATASET,
                    None, None, None, CONTEXT, None, "edit", 4, 301, "{}", "{}", 2, None, None)
              + row("LocalChange", "00000000-0000-4000-8000-000000000021", "operation", DATASET,
                    None, None, None, None, CONTEXT, None, 2, 4, "{}", 301, "pending"))
   if extra_task:
      content += row("Task", "00000000-0000-4000-8000-000000000099", DATASET, 100, 100, None, 1, "Unexpected")
   return content


class FakeFixture:
   def __init__(self, root):
      self.root = root / str(runner.PORT)
      self.root.mkdir()
      self.data = self.root / "data"
      self.data.mkdir()
      self.socket = self.root / "server.sock"
      self.events = []
      self.dump_calls = []
      self.extra_task = False

   def guard(self):
      self.events.append("readiness")

   def identify(self, account, secret):
      self.events.append("identify:" + account)
      if secret != (WRITER_SECRET if account == runner.WRITER else READER_SECRET):
         raise RuntimeError("fake authentication failure")
      return SAVED_IDENTITIES[account]

   def sql(self, statement, account, secret):
      self.events.append("sql:" + account)
      if statement == "SHOW GRANTS;":
         return SAVED_GRANTS[account]
      return "0\n"

   def dump(self, account, secret, destination, *, rows_only=False):
      self.events.append("dump:" + destination.name)
      self.dump_calls.append(destination.name)
      if destination.name == "schema4-before.sql":
         destination.write_bytes(b"-- saved schema\n")
      elif destination.name == "schema4-rows-before.sql":
         destination.write_bytes(before_dump())
      else:
         destination.write_bytes(after_dump(self.extra_task))


def make_fakes(root, fixture):
   class FakeDb:
      SCHEMA = runner.SCHEMA
      MODE = "STRICT_ALL_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION"
      CLIENT_ENV = {}
      Instance = staticmethod(lambda _root, _port: fixture)
      private_directory = staticmethod(lambda path: None)
      @staticmethod
      def load(path):
         if path.name == "phase14-provisioned.json":
            return {"port": runner.PORT, "schema": runner.SCHEMA, "datadir": str(fixture.data)}
         return SAVED_IDENTITIES[path.name.removesuffix("-identity.json")]

   class FakeProvision:
      @staticmethod
      def verifyGrants(value, account, schema, privileges):
         return value

   class FakeCredentials:
      def __init__(self, _path):
         pass
      def preflight(self, name, accounts, identify, *, remember=False):
         fixture.events.append("credential-preflight")
         return {account: (WRITER_SECRET if account == runner.WRITER else READER_SECRET)
                 for account in accounts if identify(account,
                    WRITER_SECRET if account == runner.WRITER else READER_SECRET)}

   class CredentialModule:
      CredentialStore = FakeCredentials

   return FakeDb, FakeProvision, CredentialModule


class FakeProcess:
   calls = []
   def __init__(self, command, *, cwd, env, stdout, stderr):
      self.calls.append((command, cwd, env))
      self.returncode = None
      with Path(env["TASKCOMPASS_PHASE14_STAGE_F_PROGRESS_FILE"]).open(
            "w", encoding="utf-8", newline="\n") as stream:
         stream.write("scoped preference batch: begin\nscoped preference batch: complete\n")
      with Path(env["TASKCOMPASS_PHASE14_STAGE_F_CHECKPOINT_FILE"]).open(
            "w", encoding="utf-8", newline="\n") as stream:
         stream.write('{"operation":"scoped preference batch","state":"begin"}\n'
                      '{"operation":"scoped preference batch","state":"complete"}\n')
      self.stdout = (b"Lifecycle: scoped preference batch: begin\n"
                     b"Lifecycle: scoped preference batch: complete\nPASS: probe completed\n")
      self.stderr = WRITER_SECRET.encode("utf-8") + b" diagnostic"
   def poll(self):
      if self.returncode is None:
         self.returncode = 0
         return None
      return self.returncode
   def communicate(self):
      return self.stdout, self.stderr


SAVED_GRANTS = {
   runner.WRITER: (f"GRANT SELECT, INSERT, UPDATE, CREATE, DROP, INDEX, ALTER ON `{runner.SCHEMA}`.* "
                   f"TO `{runner.WRITER}`@`127.0.0.1`\n"),
   runner.READER: f"GRANT SELECT ON `{runner.SCHEMA}`.* TO `{runner.READER}`@`127.0.0.1`\n",
}
SAVED_IDENTITIES = {}


class StageFNativeRunnerTests(unittest.TestCase):
   def setUp(self):
      self.temp = tempfile.TemporaryDirectory()
      root = Path(self.temp.name)
      (root / "fixture").mkdir()
      fixture = FakeFixture(root / "fixture")
      fixture.socket = fixture.root / "server.sock"
      fixture.marker = {"port": runner.PORT, "schema": runner.SCHEMA, "datadir": str(fixture.data)}
      global SAVED_IDENTITIES
      mode = "STRICT_ALL_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION"
      SAVED_IDENTITIES = {
         account: [str(runner.PORT), str(fixture.data), str(fixture.socket),
                   f"{account}@127.0.0.1", runner.SCHEMA, "10.5.29-MariaDB-test", mode, "1", "1"]
         for account in (runner.WRITER, runner.READER)}
      (fixture.root / f"{runner.WRITER}-grants.txt").write_text(SAVED_GRANTS[runner.WRITER], encoding="utf-8")
      (fixture.root / f"{runner.READER}-grants.txt").write_text(SAVED_GRANTS[runner.READER], encoding="utf-8")
      self.fixture = fixture
      self.base = root / "stage-f"
      self.evidence = self.base / "evidence"
      self.build = root / "build"
      self.build.mkdir()
      self.probe = self.build / "TaskCompassPhase14PreferencesProbe"
      self.probe.write_bytes(b"fake native probe executable")
      self.original = {name: getattr(runner, name) for name in
                       ("BASE", "STATE", "EVIDENCE_ROOT", "FIXTURE_PARENT", "PROBE", "REPO")}
      runner.BASE = self.base
      runner.STATE = self.base / "results.json"
      runner.EVIDENCE_ROOT = self.evidence
      runner.FIXTURE_PARENT = self.fixture.root.parent
      runner.PROBE = self.probe
      runner.REPO = root
      self.fake_modules = make_fakes(root, fixture)
      self.module_patch = patch.object(runner, "load_module", side_effect=self._load_fake)
      self.module_patch.start()
      FakeProcess.calls = []
      self.popen_patch = patch.object(runner.subprocess, "Popen", FakeProcess)
      self.popen_patch.start()
      self.run_patch = patch.object(runner.subprocess, "run", side_effect=self._run)
      self.run_patch.start()

   def tearDown(self):
      self.module_patch.stop()
      self.popen_patch.stop()
      self.run_patch.stop()
      for name, value in self.original.items():
         setattr(runner, name, value)
      self.temp.cleanup()

   def _load_fake(self, _name, path):
      if path.name == "linux-db-validation.py": return self.fake_modules[0]
      if path.name == "ProvisionFixture.py": return self.fake_modules[1]
      if path.name == "CredentialStore.py": return self.fake_modules[2]
      raise AssertionError(f"Unexpected helper requested: {path}")

   def _run(self, command, **kwargs):
      if "environment-report.sh" in command[1]:
         output = Path(command[command.index("--output-dir") + 1])
         output.mkdir(parents=True)
         return subprocess.CompletedProcess(command, 0, b"report", b"")
      if command[0] == "cmake":
         return subprocess.CompletedProcess(command, 0, b"build", b"")
      raise AssertionError(f"Unexpected subprocess command: {command}")

   def test_complete_offline_runner_preflight_checkpoint_write_and_semantic_acceptance(self):
      console = io.StringIO()
      with patch.object(runner.sys, "platform", "linux"), patch.dict(os.environ, {}, clear=True), redirect_stdout(console):
         self.assertEqual(runner.main(["--execute-native"]), 0)
      self.assertEqual(console.getvalue().count("Lifecycle: scoped preference batch:"), 2)
      state = json.loads(runner.STATE.read_text(encoding="utf-8"))
      record = state["steps"]["6"]
      self.assertEqual(record["status"], "PASS")
      self.assertTrue(record["possibleWriteStarted"])
      self.assertLess(self.fixture.events.index("readiness"),
                      self.fixture.events.index("credential-preflight"))
      evidence = runner.BASE / record["evidenceDirectory"]
      comparison = json.loads((evidence / "row-comparison.json").read_text(encoding="utf-8"))
      self.assertEqual(comparison["actualAddedRows"], runner.EXPECTED_ADDED)
      self.assertTrue(comparison["updateIdentityMatches"])
      self.assertLess(self.fixture.events.index("credential-preflight"),
                      next(index for index, event in enumerate(self.fixture.events) if event.startswith("dump:")))
      env = FakeProcess.calls[0][2]
      self.assertEqual(env["TASKCOMPASS_PHASE14_TEST_DB_PASSWORD"], WRITER_SECRET)
      self.assertEqual(env["TASKCOMPASS_PHASE14_READ_DB_PASSWORD"], READER_SECRET)
      self.assertNotIn(WRITER_SECRET, " ".join(FakeProcess.calls[0][0]))
      evidence_bytes = b"".join(path.read_bytes() for path in evidence.rglob("*") if path.is_file())
      self.assertNotIn(WRITER_SECRET.encode(), evidence_bytes)
      self.assertNotIn(READER_SECRET.encode(), evidence_bytes)
      self.assertTrue((evidence / "operation-checkpoints.jsonl").is_file())

   def test_unexpected_delta_is_preserved_and_blocks_replay(self):
      self.fixture.extra_task = True
      with patch.object(runner.sys, "platform", "linux"), patch.dict(os.environ, {}, clear=True):
         with self.assertRaisesRegex(RuntimeError, "do not replay"):
            runner.main(["--execute-native"])
      state = json.loads(runner.STATE.read_text(encoding="utf-8"))
      record = state["steps"]["6"]
      self.assertEqual(record["status"], "FAIL")
      self.assertTrue(record["possibleWriteStarted"])
      before_count = len(FakeProcess.calls)
      with patch.object(runner.sys, "platform", "linux"):
         with self.assertRaisesRegex(RuntimeError, "may have written"):
            runner.main(["--execute-native"])
      self.assertEqual(len(FakeProcess.calls), before_count)
      checkpoint_bytes = runner.STATE.read_bytes()
      with patch.object(runner.sys, "platform", "linux"), patch.dict(os.environ, {}, clear=True):
         self.assertEqual(runner.main(["--inspect-native"]), 0)
      self.assertEqual(runner.STATE.read_bytes(), checkpoint_bytes)

   def test_prewrite_credential_failure_is_retryable_without_probe_execution(self):
      class RejectingCredentials:
         def __init__(self, _path): pass
         def preflight(self, *_args, **_kwargs): raise RuntimeError("Authentication failed for account on fixture")
      self.fake_modules[2].CredentialStore = RejectingCredentials
      with patch.object(runner.sys, "platform", "linux"), patch.dict(os.environ, {}, clear=True):
         with self.assertRaisesRegex(RuntimeError, "Authentication failed"):
            runner.main(["--execute-native"])
      record = json.loads(runner.STATE.read_text(encoding="utf-8"))["steps"]["6"]
      self.assertEqual(record["status"], "PREFLIGHT")
      self.assertFalse(record["possibleWriteStarted"])
      self.assertEqual(FakeProcess.calls, [])

   def test_readonly_inspection_rejects_unsafe_checkpoint_path_before_writing(self):
      state = {"milestone": "1.4", "stage": "F", "steps": {
         "6": {"status": "FAIL", "runId": "offline", "possibleWriteStarted": True,
               "evidenceDirectory": "../outside"}}}
      runner.BASE.mkdir(parents=True)
      runner.STATE.write_text(json.dumps(state), encoding="utf-8")
      outside = runner.BASE.parent / "outside"
      with patch.object(runner.sys, "platform", "linux"):
         with self.assertRaisesRegex(RuntimeError, "evidence path is unsafe"):
            runner.main(["--inspect-native"])
      self.assertFalse(outside.exists())

   def test_unexpected_post_checkpoint_error_is_redacted_and_non_replayable(self):
      evidence = self.evidence / "native-offline"
      evidence.mkdir(parents=True)
      state = {"milestone": "1.4", "stage": "F", "steps": {}}
      record = {"status": "RUNNING", "runId": "offline", "possibleWriteStarted": True}
      state["steps"]["6"] = record
      runner.ACTIVE_ATTEMPT = (state, record, evidence, (WRITER_SECRET, READER_SECRET))
      runner.preserve_unexpected_postwrite_failure(RuntimeError("failed " + WRITER_SECRET))
      self.assertEqual(record["status"], "FAIL")
      diagnostic = (evidence / "post-write-diagnostic.txt").read_text(encoding="utf-8")
      self.assertNotIn(WRITER_SECRET, diagnostic)
      self.assertIn("<redacted>", diagnostic)
      self.assertIsNone(runner.ACTIVE_ATTEMPT)

   def test_live_grant_mismatch_stops_before_backup_and_probe(self):
      class GrantMismatch:
         @staticmethod
         def verifyGrants(*_args):
            raise RuntimeError("saved grant differs")
      self.fake_modules = (self.fake_modules[0], GrantMismatch, self.fake_modules[2])
      with patch.object(runner.sys, "platform", "linux"), patch.dict(os.environ, {}, clear=True):
         with self.assertRaisesRegex(RuntimeError, "grant differs"):
            runner.main(["--execute-native"])
      state = json.loads(runner.STATE.read_text(encoding="utf-8"))
      record = state["steps"]["6"]
      self.assertEqual(record["status"], "PREFLIGHT")
      self.assertFalse(record["possibleWriteStarted"])
      self.assertTrue((runner.BASE / record["evidenceDirectory"] / "fixture-preflight.failure").is_file())
      self.assertEqual(self.fixture.dump_calls, [])
      self.assertEqual(FakeProcess.calls, [])


if __name__ == "__main__":
   unittest.main()

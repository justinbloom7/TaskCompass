#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline packaging, checkpoint, and credential-vault checks."""
import importlib.util
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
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


execution = load("phase14_windows_execution", ROOT / "scripts/phase14/WindowsExecution.py")
vaultModule = load("phase14_windows_secret_vault", ROOT / "scripts/phase14/WindowsSecretVault.py")


def make_stage03_retry_runner(base):
   evidence = base / "evidence"
   for name in ("01", "02", "03"):
      (evidence / name).mkdir(parents=True, exist_ok=True)
   failedEvidence = evidence / "03" / "preflight.log"
   failedEvidence.write_text("source mismatch before database access\n", encoding="utf-8")
   state = {"sourceRevision": "old-pin", "buildRevision": "old-pin", "stages": {
      "1": {"status": "PASS", "evidenceDirectory": "01"},
      "2": {"status": "PASS", "evidenceDirectory": "02"},
      "3": {"status": "FAIL", "startedAt": "started", "finishedAt": "failed",
            "reason": execution.STAGE_READINESS_SOURCE_MISMATCH},
   }}
   runner = execution.WindowsRehearsal()
   runner.state = state
   runner.lockPath = base / "active-stage"
   runner.verify_completed_stage = lambda _number: True
   runner.assert_run_pin = lambda: "new-pin"
   class Adapter:
      @staticmethod
      def private(_path):
         return None
   class Database:
      @staticmethod
      def save(path, value):
         Path(path).write_text(json.dumps(value, indent=3, sort_keys=True) + "\n", encoding="utf-8")
   runner.setup_adapter = lambda: setattr(runner, "db", Database())
   runner.adapter = Adapter()
   runner.verify_stage01_artifacts = lambda: {
      "migration004": execution.digest(ROOT / execution.MIGRATION_004_PATH)}
   return runner, failedEvidence


class WindowsPackageTests(unittest.TestCase):
   def testStage05LoadsSealFromRecordedStage04RetryDirectory(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "build-phase14-native-windows"
         stageEvidence = base / "evidence" / "04-listener-retry-20261208T220152Z-8080"
         stageEvidence.mkdir(parents=True)
         (stageEvidence / "seal-34140.json").write_text("{}\n", encoding="utf-8")
         backup = base / "backup.sql"
         sourcePlan = base / "source-plan.json"
         restoredPlan = base / "restored-plan.json"
         for path in (backup, sourcePlan, restoredPlan):
            path.write_text("evidence\n", encoding="utf-8")
         hashes = {"backupSha256": "evidence-hash", "planSha256": "evidence-hash",
                   "restoredPlanSha256": "evidence-hash"}
         record = {"sourcePort": 34140, "restorePort": 34141, **hashes,
                   "backup": str(backup), "sourcePlan": str(sourcePlan),
                   "restoredPlan": str(restoredPlan)}
         seal = {"restorePort": 34141, **hashes}
         runner = execution.WindowsRehearsal()
         runner.state = {"stages": {"4": {"status": "PASS",
            "evidenceDirectory": "04-listener-retry-20261208T220152Z-8080",
            "evidenceSha256": {"seal-34140.json": "evidence-hash"}}}}
         runner.verify_completed_stage = lambda _number: True
         class Database:
            @staticmethod
            def load(path):
               return record if Path(path).name == "schema3-34140.json" else seal
         runner.db = Database()
         with patch.object(execution, "BASE", base), \
              patch.object(execution, "digest", return_value="evidence-hash"):
            result = runner.source_record(34140)
         self.assertEqual(result, record)

   def testStage02ConsoleCondensesLaterPortDetailsButRetainsHeartbeats(self):
      runner = execution.WindowsRehearsal()
      runner.stage = 2
      output = io.StringIO()
      with patch("sys.stdout", output):
         runner.progress("Port 34140: checking first-instance security details.")
         runner.progress("Port 34141: checking every authenticated SQL operation.")
         runner.progress("MariaDB initializer for port 34141 is still running (15s elapsed).")
      lines = output.getvalue().splitlines()
      self.assertEqual(len(lines), 2)
      self.assertIn("Port 34140", lines[0])
      self.assertIn("still running (15s elapsed)", lines[1])

   def testVerboseOptionAcceptedForStagesAndG03Recovery(self):
      self.assertEqual(execution.parse_execution_request(["03"]), ("stage", 3, False))
      self.assertEqual(execution.parse_execution_request(["03", "--verbose"]),
                       ("stage", 3, True))
      self.assertEqual(execution.parse_execution_request(["--recover-stage02-g03", "--verbose"]),
                       ("--recover-stage02-g03", None, True))
      self.assertEqual(execution.parse_execution_request(["--resume-stage06-after-shutdown"]),
                       ("--resume-stage06-after-shutdown", None, False))
      self.assertEqual(execution.parse_execution_request(
         ["--resume-stage06-after-shutdown", "--verbose"]),
         ("--resume-stage06-after-shutdown", None, True))
      self.assertEqual(execution.parse_execution_request(["--resume-stage06-after-restores"]),
                       ("--resume-stage06-after-restores", None, False))
      self.assertEqual(execution.parse_execution_request(
         ["--resume-stage06-after-restores", "--verbose"]),
         ("--resume-stage06-after-restores", None, True))
      self.assertEqual(execution.parse_execution_request(["--resume-stage06-desktop-check"]),
                       ("--resume-stage06-desktop-check", None, False))
      self.assertEqual(execution.parse_execution_request(["--resume-stage08-after-first-refusal"]),
                       ("--resume-stage08-after-first-refusal", None, False))
      self.assertEqual(execution.parse_execution_request(
         ["--resume-stage08-after-first-refusal", "--verbose"]),
         ("--resume-stage08-after-first-refusal", None, True))
      stage08Wrapper = (ROOT / "scripts/phase14/08-windows-recovery.sh").read_text(encoding="utf-8")
      self.assertIn("--resume-after-first-refusal", stage08Wrapper)
      wrapper = (ROOT / "scripts/phase14/recover-windows-stage06.sh").read_text(encoding="utf-8")
      self.assertIn("--resume-desktop-check", wrapper)
      with self.assertRaises(ValueError):
         execution.parse_execution_request(["03", "--verbose", "unexpected"])
      concise = execution.WindowsRehearsal()
      detailed = execution.WindowsRehearsal(verbose=True)
      concise.stage = detailed.stage = 2
      self.assertFalse(concise.verbose)
      self.assertTrue(detailed.verbose)
      output = io.StringIO()
      with patch("sys.stdout", output):
         detailed.progress("Port 34141: detailed fixture check.")
      self.assertIn("Port 34141", output.getvalue())

   def testStage03SourceMismatchRetryPreservesFailureAndBuildPin(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "build-phase14-native-windows"
         runner, failedEvidence = make_stage03_retry_runner(base)
         originalHash = execution.digest(failedEvidence)
         with patch.object(execution, "BASE", base), \
              patch.object(execution, "STATE_PATH", base / "results.json"), \
              patch.object(execution, "git_changed_paths",
                           return_value={"scripts/phase14/WindowsExecution.py"}), \
              patch.object(execution, "checked_process",
                           side_effect=lambda args, **_kwargs:
                           subprocess.CompletedProcess(args, 0, b"", b"")), \
              patch("sys.stdout", io.StringIO()):
            runner.retry_stage03_source_gate()
         self.assertEqual(runner.state["sourceRevision"], "new-pin")
         self.assertEqual(runner.state["buildRevision"], "old-pin")
         self.assertEqual(runner.state["stages"]["3"]["status"], "NOT RUN")
         self.assertEqual(runner.state["stages"]["3"]["priorFailures"][0]["reason"],
                          execution.STAGE_READINESS_SOURCE_MISMATCH)
         self.assertEqual(execution.digest(failedEvidence), originalHash)
         self.assertTrue((base / "results.json").is_file())

   def testStage03SourceMismatchRetryRejectsApplicationChanges(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "build-phase14-native-windows"
         runner, _failedEvidence = make_stage03_retry_runner(base)
         with patch.object(execution, "BASE", base), \
              patch.object(execution, "STATE_PATH", base / "results.json"), \
              patch.object(execution, "git_changed_paths", return_value={"src/domain/Task.cpp"}), \
              patch.object(execution, "checked_process",
                           side_effect=lambda args, **_kwargs:
                           subprocess.CompletedProcess(args, 0, b"", b"")), \
              patch("sys.stdout", io.StringIO()):
            with self.assertRaisesRegex(RuntimeError, "unreviewed source paths"):
               runner.retry_stage03_source_gate()
         self.assertEqual(runner.state["sourceRevision"], "old-pin")
         self.assertEqual(runner.state["stages"]["3"]["status"], "FAIL")
         self.assertFalse((base / "results.json").exists())

   def testStage03MissingBaselineRetryPreservesFailureAndRecordsVerifiedSchema2(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "build-phase14-native-windows"
         runner, failedEvidence = make_stage03_retry_runner(base)
         runner.state["stages"]["3"]["reason"] = (
            "bootstrap-schema3-34140 failed: " + execution.STAGE03_MISSING_BASELINE_ERROR)
         runner.state["stages"]["3"]["retryEvidenceDirectory"] = "03-source-retry-20261206T000000Z-123"
         failedPath = base / "evidence" / runner.state["stages"]["3"]["retryEvidenceDirectory"]
         failedPath.mkdir()
         (failedPath / "failure.txt").write_text("precondition rejected before connection\n", encoding="utf-8")
         originalHash = execution.digest(failedPath / "failure.txt")
         baseline = {"dataset": "12345678-1234-1234-1234-123456789abc", "fingerprint": "a" * 64}
         runner.install_backend_log = lambda: None
         runner.load_secrets = lambda: None
         runner.cli = lambda *_args, **_kwargs: Path("schema2-verified")
         runner.schema2_baseline = lambda *_args, **_kwargs: baseline
         runner.empty = lambda *_args, **_kwargs: None
         with patch.object(execution, "BASE", base), \
              patch.object(execution, "STATE_PATH", base / "results.json"), \
              patch.object(execution, "git_changed_paths", return_value={"scripts/phase14/WindowsExecution.py"}), \
              patch.object(execution, "checked_process",
                           side_effect=lambda args, **_kwargs:
                           subprocess.CompletedProcess(args, 0, b"", b"")), \
              patch("sys.stdout", io.StringIO()):
            runner.retry_stage03_baseline_gate()
         stage = runner.state["stages"]["3"]
         self.assertEqual(stage["status"], "NOT RUN")
         self.assertEqual(stage["verifiedSchema2Checkpoint"], baseline)
         self.assertEqual(stage["priorFailures"][0]["evidenceHashes"],
                          {"failure.txt": originalHash})
         self.assertEqual(execution.digest(failedPath / "failure.txt"), originalHash)
         self.assertTrue((base / "results.json").is_file())

   def testStage03ProvidesBaselineArgumentsAndSkipsOnlyVerifiedSchema2Resume(self):
      runner = execution.WindowsRehearsal()
      baseline = {"dataset": "12345678-1234-1234-1234-123456789abc", "fingerprint": "b" * 64}
      runner.state = {"stages": {"3": {"verifiedSchema2Checkpoint": baseline}}}
      runner.ready = lambda _stage: None
      runner.status = lambda _number: runner.state["stages"]["3"]
      calls = []
      runner.cli = lambda *args, **_kwargs: calls.append(args)
      runner.schema2_baseline = lambda port, _tag: (
         baseline if port == 34140 else
         {"dataset": "87654321-4321-4321-4321-abcdef123452", "fingerprint": "c" * 64})
      runner.empty = lambda *_args, **_kwargs: None
      runner.sql = lambda _port, _account, _statement, tag, **_kwargs: (
         b"0\n0\n" if tag == "schema3-row-counts-34140" else b"9\n1\n")
      runner.save = lambda *_args, **_kwargs: None
      runner.stage03()
      bootstrap2Ports = [call[0] for call in calls if call[2] == "bootstrap-schema2-34140"
                         or call[2] == "bootstrap-schema2-34142"]
      self.assertEqual(bootstrap2Ports, [34142])
      bootstrap3 = [call for call in calls if call[2] in {"bootstrap-schema3-34140", "bootstrap-schema3-34142"}]
      self.assertEqual(len(bootstrap3), 2)
      for call in bootstrap3:
         self.assertIn("--expected-dataset", call)
         self.assertIn("--expected-baseline-fingerprint", call)

   def testBeginAcceptsOnlyNamedStage03RetryEvidenceDirectories(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "build-phase14-native-windows"
         (base / "evidence").mkdir(parents=True)
         runner = execution.WindowsRehearsal()
         runner.state = {"sourceRevision": "reviewed", "stages": {
            "1": {"status": "PASS"}, "2": {"status": "PASS"},
            "3": {"status": "NOT RUN", "retryEvidenceDirectory":
                  "03-schema2-retry-20261206T085823Z-1004"}}}
         runner.lockPath = base / "active-stage"
         runner.verify_completed_stage = lambda _number: True
         runner.print_summary = lambda: None
         runner.save_state = lambda: None
         with patch.object(execution, "BASE", base), \
              patch.object(execution, "STATE_PATH", base / "results.json"), \
              patch("sys.stdout", io.StringIO()):
            self.assertTrue(runner.begin(3))
         self.assertEqual(runner.evidence.name, "03-schema2-retry-20261206T085823Z-1004")
         self.assertTrue(runner.evidence.is_dir())

         invalid = execution.WindowsRehearsal()
         invalid.state = {"sourceRevision": "reviewed", "stages": {
            "1": {"status": "PASS"}, "2": {"status": "PASS"},
            "3": {"status": "NOT RUN", "retryEvidenceDirectory": "../escape"}}}
         invalid.lockPath = base / "other-stage"
         invalid.verify_completed_stage = lambda _number: True
         invalid.save_state = lambda: None
         invalid.print_summary = lambda: None
         with patch.object(execution, "BASE", base), \
              patch.object(execution, "STATE_PATH", base / "results.json"), \
              patch("sys.stdout", io.StringIO()):
            with self.assertRaisesRegex(RuntimeError, "retry evidence path is invalid"):
               invalid.begin(3)

   def testStage04ListenerRetryPreflightsSourcesAndEmptyRestoreTargets(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "build-phase14-native-windows"
         evidence = base / "evidence"
         (evidence / "01").mkdir(parents=True)
         (evidence / "02").mkdir()
         (evidence / "03").mkdir()
         (evidence / "04").mkdir()
         failedLog = evidence / "04" / "failure.log"
         failedLog.write_text("listener guard stopped execution\n", encoding="utf-8")
         state = {"sourceRevision": "old-pin", "buildRevision": "old-pin", "stages": {
            "1": {"status": "PASS", "evidenceDirectory": "01"},
            "2": {"status": "PASS", "evidenceDirectory": "02"},
            "3": {"status": "PASS", "evidenceDirectory": "03"},
            "4": {"status": "FAIL", "reason": execution.STAGE04_LISTENER_FAILURE,
                  "startedAt": "start", "finishedAt": "fail"}}}
         runner = execution.WindowsRehearsal()
         runner.state = state
         runner.lockPath = base / "active-stage"
         runner.verify_completed_stage = lambda _number: True
         runner.print_summary = lambda: None
         runner.assert_run_pin = lambda: "new-pin"
         runner.setup_adapter = lambda: None
         class Adapter:
            @staticmethod
            def private(_path):
               return None
         class Database:
            @staticmethod
            def save(path, value):
               Path(path).write_text(json.dumps(value, sort_keys=True) + "\n", encoding="utf-8")
         runner.adapter = Adapter()
         runner.db = Database()
         runner.install_backend_log = lambda: None
         runner.load_secrets = lambda: None
         checkedPorts = []
         runner.fixture = lambda port, _account: checkedPorts.append(port)
         runner.cli = lambda port, _account, *_args, **_kwargs: checkedPorts.append(port)
         runner.empty = lambda port, _tag: checkedPorts.append(port)
         runner.verify_stage01_artifacts = lambda: {
            "migration004": execution.digest(ROOT / execution.MIGRATION_004_PATH)}
         runner.save_state = lambda: (base / "results.json").write_text(
            json.dumps(runner.state, sort_keys=True) + "\n", encoding="utf-8")
         with patch.object(execution, "BASE", base), \
              patch.object(execution, "STATE_PATH", base / "results.json"), \
              patch.object(execution, "git_changed_paths", return_value={"scripts/phase14/WindowsExecution.py"}), \
              patch.object(execution, "checked_process",
                           side_effect=lambda args, **_kwargs:
                           subprocess.CompletedProcess(args, 0, b"", b"")), \
              patch("sys.stdout", io.StringIO()):
            runner.retry_stage04_listener_gate()
            self.assertEqual(checkedPorts, [34140, 34141, 34142, 34143, 34140, 34142, 34141, 34143])
            self.assertEqual(runner.state["stages"]["4"]["status"], "NOT RUN")
            self.assertEqual(runner.state["stages"]["4"]["listenerPreflight"], {
               "sourcePortsSchema3Verified": [34140, 34142], "restoreTargetsEmpty": [34141, 34143]})
            self.assertEqual(execution.digest(failedLog),
                             runner.state["stages"]["4"]["priorFailures"][0]["evidenceHashes"]["failure.log"])
            self.assertTrue(runner.begin(4))
            self.assertTrue(runner.evidence.is_dir())

   def testEightNumberedEntrypointsAndStageOrder(self):
      files = sorted((ROOT / "scripts/phase14").glob("[0-9][0-9]-windows-*.sh"))
      self.assertEqual(len(files), 8)
      for number, path in enumerate(files, 1):
         self.assertTrue(path.stat().st_mode & 0o111, path.name)
         self.assertIn(f'phase14WindowsStage "{number:02d}"', path.read_text(encoding="utf-8"))
         self.assertIn("[--verbose]", path.read_text(encoding="utf-8"))
      self.assertEqual(tuple(execution.STAGES), tuple(range(1, 9)))
      self.assertEqual(execution.STAGES[6][1], (5,))
      self.assertEqual(execution.STAGES[8][1], (7,))
      diagnostic = ROOT / "scripts/phase14/diagnose-windows-grants.sh"
      self.assertTrue(diagnostic.stat().st_mode & 0o111)
      self.assertIn("phase14WindowsDiagnostic", diagnostic.read_text(encoding="utf-8"))
      recovery = ROOT / "scripts/phase14/recover-windows-stage02.sh"
      self.assertTrue(recovery.stat().st_mode & 0o111)
      recoverySource = recovery.read_text(encoding="utf-8")
      self.assertIn("phase14WindowsRecovery", recoverySource)
      self.assertIn("--g03", recoverySource)
      self.assertIn("--resume-after-shutdown", recoverySource)

   def testCompletedCheckpointsSkipAndInterruptedOnesBlock(self):
      self.assertEqual(execution.next_status({"status": "PASS"}, "RUNNING", []), "PASS")
      self.assertEqual(execution.next_status({"status": "RUNNING"}, "RUNNING", ["PASS"]), "BLOCKED")
      self.assertEqual(execution.next_status({"status": "FAIL"}, "RUNNING", ["PASS"]), "BLOCKED")
      self.assertEqual(execution.next_status({"status": "NOT RUN"}, "RUNNING", ["NOT RUN"]), "BLOCKED")
      self.assertEqual(execution.status_summary({"stages": {"1": {"status": "RUNNING"}}})["01"], "BLOCKED")
      self.assertEqual(execution.status_summary({})["08"], "NOT RUN")

   def testG03ProvisioningRetainsVerifiedFixtureCheckpoint(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "build-phase14-native-windows"
         generation = base / "g03"
         first = generation / "34140"
         marker = first / "phase14-provisioned.json"
         first.mkdir(parents=True)
         marker.write_text('{"generation":"g03","port":34140}\n', encoding="utf-8")
         evidence = base / "evidence/02-g03-test"
         evidence.mkdir(parents=True)
         calls = []
         runner = execution.WindowsRehearsal()
         runner.stage = 2
         runner.evidence = evidence
         runner.state = {"fixtureGenerations": {"34140": "g03", "34141": "g03"}}
         runner.db = type("Database", (), {
            "load": staticmethod(lambda path: json.loads(
               Path(path).read_text(encoding="utf-8")))})()
         runner.verify_existing_fixture = lambda port: calls.append(("verify", port))
         def create(root, port):
            calls.append(("create", port))
            target = root / str(port)
            target.mkdir(parents=True)
            (target / "phase14-provisioned.json").write_text(
               json.dumps({"generation": root.name, "port": port}) + "\n",
               encoding="utf-8")
         runner.create_fixture = create
         statePath = base / "results.json"
         with patch.object(execution, "BASE", base), patch.object(execution, "STATE_PATH", statePath):
            runner.provision_fixture_set(generation, (34140, 34141), final=False)
         self.assertEqual(calls, [("verify", 34140), ("create", 34141)])
         self.assertTrue(marker.is_file())
         self.assertEqual(runner.state["fixtureGenerations"]["34140"], "g03")

   def testG03RecoveryPreflightRunsOneFixtureThenRemainingFourteen(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "build-phase14-native-windows"
         evidenceRoot = base / "evidence"
         evidenceRoot.mkdir(parents=True)
         for name in ("f", "g02"):
            root = base / name
            root.mkdir()
            (root / "preserved.bin").write_bytes(name.encode("ascii"))
         installation = {"server": {"path": "mariadb.exe"}}
         (base / "installation.json").write_text(json.dumps(installation), encoding="utf-8")
         state = {"sourceRevision": "old", "buildRevision": "old",
                  "stages": {"1": {"status": "PASS", "evidenceDirectory": "01"},
                             "2": {"status": "RUNNING", "resumeCheckpoint":
                                   "verified-shutdown-before-g02-provisioning",
                                   "priorFailures": [{"status": "FAIL"}]}},
                  "fixtureGenerations": {str(port): "g02" for port in execution.PORTS}}
         active = base / "active-stage"
         active.mkdir()
         (active / "owner.json").write_text(json.dumps({
            "stage": 2, "processId": 4242, "sourceRevision": "old",
            "continuation": "verified-shutdown-before-g02-provisioning"}), encoding="utf-8")
         runner = execution.WindowsRehearsal()
         runner.state = state
         runner.lockPath = active
         runner.db = type("Database", (), {
            "load": staticmethod(lambda path: json.loads(Path(path).read_text(encoding="utf-8"))),
            "save": staticmethod(lambda path, value: Path(path).write_text(
               json.dumps(value, indent=3, sort_keys=True) + "\n", encoding="utf-8"))})()
         adapter = type("Adapter", (), {
            "OWNER": "S-1-5-21-1",
            "ps": lambda self, action, path="", port=0: json.dumps(
               {"exists": False, "processId": port}) if action == "process-status" else "[]",
            "discover": lambda self: installation,
            "private": lambda self, path: None,
            "protected_new": lambda self, path: Path(path).mkdir(),
         })()
         runner.adapter = adapter
         runner.adminPassword = "admin-secret"
         runner.fixturePassword = "fixture-secret"
         calls = []
         def provision(root, ports, *, final=True):
            calls.append(tuple(ports))
            for port in ports:
               target = root / str(port)
               target.mkdir()
               (target / "phase14-provisioned.json").write_text(
                  json.dumps({"port": port, "schema": execution.schema_for_port(port),
                              "datadir": str(target / "data"), "generation": root.name}) + "\n",
                  encoding="utf-8")
         runner.provision_fixture_set = provision
         with patch.object(execution, "BASE", base), \
              patch.object(execution, "STATE_PATH", base / "results.json"), \
              patch.object(execution, "VAULT_PATH", base / "credential-vault.dpapi"), \
              patch.object(runner, "check_platform"), \
              patch.object(runner, "setup_adapter"), \
              patch.object(runner, "assert_run_pin", return_value="new"), \
              patch.object(execution, "git_changed_paths", return_value={"scripts/phase14/WindowsExecution.py"}), \
              patch.object(runner, "load_secrets"), \
              patch.object(runner, "verify_stage01_artifacts", return_value={
                 "migration004": execution.digest(execution.REPO / execution.MIGRATION_004_PATH)}):
            runner.recover_stage02_g03()
         self.assertEqual(calls, [(34140,), tuple(execution.PORTS[1:])])
         self.assertEqual(state["stages"]["2"]["status"], "PASS")
         self.assertTrue((base / "f/preserved.bin").is_file())
         self.assertTrue((base / "g02/preserved.bin").is_file())
         self.assertFalse(active.exists())

   def testG03RecoveryValidatesPort34140BeforeRemainingFixtures(self):
      source = (ROOT / "scripts/phase14/WindowsExecution.py").read_text(encoding="utf-8")
      first = source.index("self.provision_fixture_set(generationRoot, (34140,), final=False)")
      remaining = source.index("self.provision_fixture_set(generationRoot, PORTS[1:])")
      self.assertLess(first, remaining)
      self.assertIn("first-instance-34140-validated.json", source)
      self.assertIn("firstInstanceValidated", source)

   def testCredentialRedactionHandlesSubprocessChunkBoundaries(self):
      source = io.BytesIO(b"before-fixture-secret-after-admin-secret-end")
      destination = io.BytesIO()
      execution.copy_redacted_stream(source, destination, ("fixture-secret", "admin-secret"), chunkSize=7)
      result = destination.getvalue()
      self.assertEqual(result, b"before-<redacted>-after-<redacted>-end")
      self.assertNotIn(b"fixture-secret", result)
      self.assertNotIn(b"admin-secret", result)

   def testStage01PassEvidenceRemainsRequiredAndUnchangedForStage02Recovery(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "build-phase14-native-windows"
         evidence = base / "evidence/01"
         evidence.mkdir(parents=True)
         artifact = evidence / "binary-hashes.json"
         artifact.write_text('{"migration004":"sealed"}\n', encoding="utf-8")
         stage01 = {"status": "PASS", "evidenceDirectory": "01",
                    "evidenceSha256": {"binary-hashes.json": execution.digest(artifact)}}
         stage02 = {"status": "FAIL", "reason":
                    "Unexpected grants for taskcompass_phase14_migrate in taskcompass_phase14_test."}
         state = {"stages": {"1": stage01.copy(), "2": stage02.copy()}}
         with patch.object(execution, "BASE", base):
            runner = execution.WindowsRehearsal()
            runner.state = state
            self.assertTrue(runner.verify_completed_stage(1))
            self.assertEqual(state["stages"]["1"], stage01)
            self.assertEqual(state["stages"]["2"], stage02)
            artifact.write_text('{"migration004":"changed"}\n', encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "evidence changed after PASS"):
               runner.verify_completed_stage(1)

   def testWindowsShutdownConfirmationUsesAcknowledgementAndProcessAbsence(self):
      self.assertTrue(execution.shutdown_confirmed(True, False, False, 0))
      self.assertFalse(execution.shutdown_confirmed(False, False, False, 0))
      self.assertFalse(execution.shutdown_confirmed(True, True, False, 0))
      self.assertFalse(execution.shutdown_confirmed(True, False, True, 0))
      self.assertFalse(execution.shutdown_confirmed(True, False, False, 1))
      details = execution.shutdown_log_observation(
         b"server startup\r\n2026-12-06 Shutdown complete\r\nWindows final log line\r\n")
      self.assertTrue(details["shutdownCompleteMarkerPresent"])
      self.assertEqual(details["lastLine"], "Windows final log line")
      with tempfile.TemporaryDirectory() as temporary:
         root = Path(temporary)
         absent = root / "server.log"
         self.assertIsNone(execution.read_optional_safe_log(absent))
         launcher = root / "launcher.log"
         with self.assertRaisesRegex(RuntimeError, "Required launcher log does not exist"):
            execution.read_safe_log(launcher)
         absent.write_bytes(b"auxiliary log\n")
         self.assertEqual(execution.read_optional_safe_log(absent), b"auxiliary log\n")
         absent.unlink()
         absent.symlink_to(root / "missing-target")
         with self.assertRaisesRegex(RuntimeError, "symbolic link"):
            execution.read_optional_safe_log(absent)
         directory = root / "not-a-log"
         directory.mkdir()
         with self.assertRaisesRegex(RuntimeError, "not a regular file"):
            execution.read_safe_log(directory)
      source = (ROOT / "scripts/phase14/WindowsExecution.py").read_text(encoding="utf-8")
      self.assertIn("def resume_stage02_after_shutdown(self):", source)
      self.assertIn('self.adapter.ps("process-status", port=priorProcessId)', source)
      resumeStart = source.index("   def resume_stage02_after_shutdown(self):")
      resumeEnd = source.index("   def create_fixture(self, generationRoot, port):", resumeStart)
      self.assertNotIn('oldInstance.sql("SHUTDOWN;"', source[resumeStart:resumeEnd])
      self.assertIn('self.adapter.protected_new(replacementRoot)', source[resumeStart:resumeEnd])
      self.assertIn("continuationChanges = git_changed_paths(interruptedRevision, newRevision)",
                    source[resumeStart:resumeEnd])
      self.assertIn('"continuation-source-transition.json"', source[resumeStart:resumeEnd])
      self.assertIn('consoleLog = failedInstance.root / "launcher.log"', source[resumeStart:resumeEnd])
      self.assertIn('"shutdown-34140-launcher.log"', source[resumeStart:resumeEnd])
      windowsAdapter = (ROOT / "scripts/phase13/windows-db-validation.py").read_text(encoding="utf-8")
      self.assertIn('return [f"--defaults-file={self.config}", "--console"]', windowsAdapter)
      self.assertIn('log-error="{(self.root / "server.log").as_posix()}"', windowsAdapter)

   def testOnlyKnownPreDatabaseStage01EvidenceFailureCanBeRetried(self):
      known = {"status": "FAIL", "reason":
               "Missing fixture evidence: C:/Users/test/TaskCompass/"
               "build-phase14-native-windows/installation.json"}
      expected = Path("C:/Users/test/TaskCompass/build-phase14-native-windows/installation.json")
      self.assertTrue(execution.retryable_initial_stage01_failure(known, expected))
      self.assertFalse(execution.retryable_initial_stage01_failure(
         known | {"reason": "Build failed"}, expected))
      self.assertFalse(execution.retryable_initial_stage01_failure(
         known | {"status": "RUNNING"}, expected))
      self.assertFalse(execution.retryable_initial_stage01_failure(known, Path("C:/other/installation.json")))

   def testStage01RetryPreservesFailureAndRequiresPristinePreDatabaseRoot(self):
      failure = {"status": "FAIL", "startedAt": "before", "finishedAt": "after",
                 "reason": "Missing fixture evidence: C:/repo/"
                          "build-phase14-native-windows/installation.json"}
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "build-phase14-native-windows"
         evidence = base / "evidence/01"
         evidence.mkdir(parents=True)
         (base / "results.json").write_text("{}\n", encoding="utf-8")
         state = {"sourceRevision": "old", "fixtures": {},
                  "stages": {str(number): {"status": "NOT RUN"}
                             for number in execution.STAGES}}
         state["stages"]["1"] = failure
         failure["reason"] = f"Missing fixture evidence: {base / 'installation.json'}"
         with patch.object(execution, "BASE", base), \
              patch.object(execution, "STATE_PATH", base / "results.json"), \
              patch.object(execution, "VAULT_PATH", base / "credential-vault.dpapi"), \
              patch.object(execution.WindowsRehearsal, "assert_run_pin", return_value="reviewed"):
            runner = execution.WindowsRehearsal()
            runner.state = state
            self.assertTrue(runner.begin(1))
            self.assertEqual(state["sourceRevision"], "reviewed")
            self.assertEqual(state["stages"]["1"]["priorFailures"], [
               failure | {"sourceRevision": "old"}])
            self.assertEqual(state["stages"]["1"]["status"], "RUNNING")

   def testRunnerUsesTheModuleEvidenceRoot(self):
      runner = execution.WindowsRehearsal()
      self.assertEqual(runner.stage_path(1), execution.BASE / "evidence" / "01")
      source = (ROOT / "scripts/phase14/WindowsExecution.py").read_text(encoding="utf-8")
      self.assertNotIn("self.BASE", source)

   def testSharedCheckpointAccessorUsesRecordedRetryDirectoryAndHashes(self):
      with tempfile.TemporaryDirectory() as directory, patch.object(execution, "BASE", Path(directory)):
         evidence = Path(directory) / "evidence/04-listener-retry-20261208T220152Z-8080"
         evidence.mkdir(parents=True)
         content = evidence / "seal-34142.json"
         with content.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write("{}\n")
         runner = execution.WindowsRehearsal()
         runner.state = {"stages": {"4": {
            "status": "PASS", "evidenceDirectory": evidence.relative_to(Path(directory) / "evidence").as_posix(),
            "evidenceSha256": {"seal-34142.json": execution.digest(content)}}}}
         self.assertEqual(runner.checkpoint_path(4), evidence)
         with content.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write("changed\n")
         with self.assertRaises(RuntimeError):
            runner.checkpoint_path(4)

   def testSharedCheckpointAccessorAcceptsLegacyNumberedPathOnlyWithExactSavedHashes(self):
      with tempfile.TemporaryDirectory() as directory, patch.object(execution, "BASE", Path(directory)):
         evidence = Path(directory) / "evidence/01"
         evidence.mkdir(parents=True)
         content = evidence / "build-report.txt"
         content.write_text("native build report\n", encoding="utf-8")
         runner = execution.WindowsRehearsal()
         runner.state = {"stages": {"1": {
            "status": "PASS", "evidenceSha256": {"build-report.txt": execution.digest(content)}}}}
         self.assertEqual(runner.checkpoint_path(1), evidence)
         runner.state["stages"]["1"]["evidenceSha256"] = {"build-report.txt": "0" * 64}
         with self.assertRaises(RuntimeError):
            runner.checkpoint_path(1)
         runner.state["stages"]["1"]["evidenceDirectory"] = "missing-retry"
         with self.assertRaises(RuntimeError):
            runner.checkpoint_path(1)

   def testCompleteStage05SequenceOfflineSimulation(self):
      runner = execution.WindowsRehearsal()
      runner.evidence = Path(tempfile.mkdtemp())
      self.addCleanup(shutil.rmtree, runner.evidence)
      runner.verbose = False
      calls = {"restore": [], "cli": [], "sql": [], "rowCounts": []}
      warning = runner.probes.CLIENT_WARNING + b"\r\n"

      def source_record(port):
         return {"sourcePort": port, "backup": f"backup-{port}.sql", "backupSha256": f"hash-{port}",
                 "sourcePlan": f"plan-{port}.json", "planSha256": f"plan-hash-{port}"}

      def restore(*args):
         calls["restore"].append(args)

      def cli(port, account, tag, *args, **kwargs):
         calls["cli"].append((port, account, tag, args, kwargs))
         return runner.evidence / f"{tag}.out"

      def sql(port, account, statement, tag, *, expected=None, schema=None):
         calls["sql"].append((port, account, statement, tag, expected, schema))
         if re.fullmatch(r"ddl-gate-(?:34144|34145)-\d{2}", tag):
            mode = execution.STRICT_MODE + (",PAD_CHAR_TO_FULL_LENGTH" if port == 34145 else "")
            return mode.encode("ascii")
         if tag.startswith("ddl-gate-baseline-counts-") or tag.startswith("ddl-gate-rollback-counts-"):
            calls["rowCounts"].append(tag)
            return b"9\n1\n0\n0\n0\n"
         if tag.startswith("ddl-gate-probe-"):
            case = tag.removeprefix(f"ddl-gate-probe-{port}-")
            error = runner.probes.CASES[case][0]
            if error:
               index = runner.probes.DUPLICATE_INDEXES.get(case, b"expectedConstraint")
               (runner.evidence / f"{tag}.err").write_bytes(
                  warning + f"ERROR {error} (23000): test rejected ".encode("ascii") + index + b"\r\n")
               return b""
            (runner.evidence / f"{tag}.err").write_bytes(warning)
            return runner.probes.SUCCESS_ROWS[case].replace(b"\n", b"\r\n")
         if tag == "persisted-deadline-outcomes":
            return ("003\t2024-04-26\tallocated\tNULL\n004\tNULL\tunallocated\tNULL\n"
                    "005\t2024-04-22\tallocated\tNULL\n008\t2024-04-23\tallocated\tNULL\n"
                    "017\t2024-04-22\tallocated\tNULL\n018\tNULL\tunallocated\tNULL\n"
                    "019\tNULL\tunallocated\tNULL\n").encode("ascii")
         if tag == "completed-representative":
            return b"satisfied\t1713735000000\tNULL\tunknown\n"
         return b""

      with patch.object(runner, "ready"), patch.object(runner, "source_record", side_effect=source_record), \
           patch.object(runner, "restore", side_effect=restore), patch.object(runner, "cli", side_effect=cli), \
           patch.object(runner, "sql", side_effect=sql):
         runner.stage05()

      ddlCalls = [call for call in calls["sql"]
                  if re.fullmatch(r"ddl-gate-(?:34144|34145)-\d{2}", call[3])]
      self.assertEqual(len(ddlCalls), 18)
      self.assertEqual([call[0] for call in ddlCalls], [34144] * 9 + [34145] * 9)
      ddlParts = [part.strip() + ";\n" for part in
                  (ROOT / "migrations/mariadb/004_AllocationsAndPreferences.sql")
                  .read_text(encoding="utf-8").split(";") if part.strip()]
      for index, call in enumerate(ddlCalls):
         mode = execution.STRICT_MODE + (",PAD_CHAR_TO_FULL_LENGTH" if call[0] == 34145 else "")
         prefix = f"SET SESSION sql_mode='{mode}';\nSELECT @@SESSION.sql_mode;\n"
         self.assertTrue(call[2].startswith(prefix))
         self.assertEqual(call[2][len(prefix):], ddlParts[index % 9])
      probes = [call for call in calls["sql"] if call[3].startswith("ddl-gate-probe-")]
      self.assertEqual(len(probes), 2 * len(execution.FOCUSED_CASES))
      self.assertEqual([call[4] for call in probes[:len(execution.FOCUSED_CASES)]],
                       [runner.probes.CASES[name][0] or None for name in execution.FOCUSED_CASES])
      self.assertEqual([call[2] for call in calls["cli"] if call[2].startswith("apply-004-")],
                       ["apply-004-34140", "apply-004-34142"])
      self.assertEqual([call[2] for call in calls["cli"] if call[2].startswith("refuse-repeat-004-")],
                       ["refuse-repeat-004-34140", "refuse-repeat-004-34142"])
      self.assertTrue(all(call[4].get("contains") == b"Schema 4 verified"
                          for call in calls["cli"] if call[2].startswith("apply-004-")))
      self.assertTrue(all(call[4].get("expected") == 1
                          and call[4].get("contains") == b"Required schema version is unavailable"
                          for call in calls["cli"] if call[2].startswith("refuse-repeat-004-")))
      self.assertEqual([call[0] for call in calls["restore"]], [34144, 34145])
      for port in (34144, 34145):
         self.assertIn(f"ddl-gate-baseline-counts-{port}", calls["rowCounts"])
         self.assertIn(f"ddl-gate-rollback-counts-{port}", calls["rowCounts"])

   def testWindowsSqlProtocolNormalizesReturnedRowsButPreservesRawEvidence(self):
      with tempfile.TemporaryDirectory() as directory:
         runner = execution.WindowsRehearsal()
         runner.evidence = Path(directory)
         runner.db = SimpleNamespace(CLIENT_ENV={}, SCHEMA="fixture")
         runner.secret_values = lambda: ()
         runner.record_command = lambda _args: None

         class Fixture:
            @staticmethod
            def args(_account):
               return ["mariadb"]

         runner.fixture = lambda _port, _account: Fixture()
         warning = runner.probes.CLIENT_WARNING + b"\r\n"
         completed = subprocess.CompletedProcess(["mariadb"], 0, b"2\r\n", warning)
         with patch.object(execution.subprocess, "run", return_value=completed):
            output = runner.sql(34144, "reader", "SELECT 2;", "line-ending-probe")
         self.assertEqual(output, b"2\n")
         self.assertEqual((runner.evidence / "line-ending-probe.out").read_bytes(), b"2\r\n")
         unexpected = subprocess.CompletedProcess(["mariadb"], 0, b"2\n",
                                                   b"WARNING: unreviewed server warning\n")
         with patch.object(execution.subprocess, "run", return_value=unexpected):
            with self.assertRaises(RuntimeError):
               runner.sql(34144, "reader", "SELECT 2;", "unexpected-warning")

   def testSqlErrorAlternativesAreSingleExpectedErrorAndWarningIsNotHidden(self):
      self.assertTrue(execution.sql_exit_matches(1, b"ERROR 1142 (42000): denied\n", (1142, 1044)))
      self.assertTrue(execution.sql_exit_matches(1, b"ERROR 1044 (42000): denied\n", (1142, 1044)))
      self.assertFalse(execution.sql_exit_matches(1,
         b"ERROR 1142 (42000): denied\nERROR 1044 (42000): denied\n", (1142, 1044)))
      self.assertFalse(execution.sql_exit_matches(0, b"", (1142, 1044)))
      probePlan = load("phase14_probe_warning_check", ROOT / "scripts/phase14/Schema4ProbePlan.py")
      self.assertEqual(probePlan.unexpected_warning_lines(b"WARNING: other diagnostic\n"),
                       [b"WARNING: other diagnostic"])
      self.assertEqual(probePlan.unexpected_warning_lines(probePlan.CLIENT_WARNING + b"\r\n"), [])

   def testSourceReconciliationAgainstActualLinuxPinStage01AndCurrentTree(self):
      revisions = (execution.LINUX_PIN, "5d5ffa69c7452dccf7918580435d5ffa34573cba")
      for revision in revisions:
         self.assertEqual(subprocess.run(["git", "merge-base", "--is-ancestor", revision, "HEAD"],
                                         cwd=ROOT).returncode, 0, revision)
         committedChanges = execution.git_changed_paths(revision, "HEAD")
         workingTreeChanges = execution.git_changed_paths(revision)
         self.assertLessEqual(committedChanges, execution.APPROVED_SOURCE_CHANGES,
                              f"HEAD contains unreviewed paths from {revision}: "
                              f"{sorted(committedChanges - execution.APPROVED_SOURCE_CHANGES)}")
         self.assertLessEqual(workingTreeChanges, execution.APPROVED_SOURCE_CHANGES,
                              f"Working tree contains unreviewed paths from {revision}: "
                              f"{sorted(workingTreeChanges - execution.APPROVED_SOURCE_CHANGES)}")
      untracked = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"],
                                 cwd=ROOT, stdout=subprocess.PIPE, check=True,
                                 encoding="utf-8").stdout.splitlines()
      self.assertLessEqual(set(untracked), execution.APPROVED_SOURCE_CHANGES,
                           f"Untracked source paths are outside the reconciled allowlist: {untracked}")

      linuxMigration = subprocess.run(
         ["git", "show", f"{execution.LINUX_PIN}:{execution.MIGRATION_004_PATH}"],
         cwd=ROOT, stdout=subprocess.PIPE, check=True).stdout
      currentMigration = (ROOT / execution.MIGRATION_004_PATH).read_bytes()
      stage01Migration = subprocess.run(
         ["git", "show", f"5d5ffa69c7452dccf7918580435d5ffa34573cba:"
          f"{execution.MIGRATION_004_PATH}"],
         cwd=ROOT, stdout=subprocess.PIPE, check=True).stdout
      self.assertEqual(currentMigration, linuxMigration)
      self.assertEqual(currentMigration, stage01Migration)

      tracked = execution.git_changed_paths(execution.LINUX_PIN, "HEAD")
      self.assertIn("tests/Phase13WindowsValidationMocks.py", tracked)
      self.assertIn("scripts/phase14/recover-windows-stage02.sh", tracked)

   def testFixturePortSelectsItsExactSchema(self):
      self.assertEqual(execution.schema_for_port(34140), "taskcompass_phase14_test")
      self.assertEqual(execution.schema_for_port(34153), "taskcompass_phase13_test")

   def testWindowsFixtureBootstrapRemovesDefaultPublicTestAccess(self):
      source = (ROOT / "scripts/phase14/WindowsExecution.py").read_text(encoding="utf-8")
      self.assertIn("REVOKE ALL PRIVILEGES ON `test`.* FROM PUBLIC", source)
      self.assertIn(r"`test\_%`.* FROM PUBLIC", execution.WINDOWS_FIXTURE_BOOTSTRAP_SQL)
      self.assertIn("DROP DATABASE IF EXISTS `test`", source)
      windowsAdapter = (ROOT / "scripts/phase13/windows-db-validation.py").read_text(encoding="utf-8")
      self.assertIn("def provision(self, *, bootstrap_sql=\"\", admin_secret=None)", windowsAdapter)

   def testGeneratedColumnGateCoversBothModesAndAllFocusedCases(self):
      sql = (ROOT / "migrations/mariadb/004_AllocationsAndPreferences.sql").read_text(encoding="utf-8")
      statements = [item.strip() for item in sql.split(";") if item.strip()]
      self.assertEqual(len(statements), 11)
      self.assertTrue(statements[2].startswith("CREATE TABLE Allocation ("))
      self.assertIn("ongoingKey INT", sql)
      self.assertIn("contextlessOngoingKey INT", sql)
      self.assertIn("scheduledDayNumber BIGINT", sql)
      self.assertEqual(len(execution.FOCUSED_CASES), 11)
      self.assertIn("PAD_CHAR_TO_FULL_LENGTH", Path(ROOT / "scripts/phase14/WindowsExecution.py")
                    .read_text(encoding="utf-8"))

   def testDdlGateUsesSeededFixtureRowsForForeignKeyProbes(self):
      source = (ROOT / "scripts/phase14/WindowsExecution.py").read_text(encoding="utf-8")
      probe = (ROOT / "scripts/phase14/Schema4ProbePlan.py").read_text(encoding="utf-8")
      self.assertIn("source = self.source_record(34142)", source)
      self.assertIn("baselineCounts = self.sql", source)
      self.assertIn("finalCounts == baselineCounts", source)
      self.assertIn("INSERT INTO ApplicationUser (id,name,createdAt,updatedAt,localRevision)", probe)
      self.assertNotIn("SET @user=(SELECT id FROM ApplicationUser)", probe)

   def testStage05RecoveryCommandRequiresExactFirstProbeFailureEvidence(self):
      wrapper = (ROOT / "scripts/phase14/05-windows-migrate.sh").read_text(encoding="utf-8")
      self.assertIn("--recover-ddl-gate", wrapper)
      self.assertIn("--recover-stage05-ddl-gate", wrapper)
      self.assertEqual(execution.parse_execution_request(["--recover-stage05-ddl-gate"]),
                       ("--recover-stage05-ddl-gate", None, False))
      self.assertEqual(execution.parse_execution_request(["--recover-stage05-ddl-gate", "--verbose"]),
                       ("--recover-stage05-ddl-gate", None, True))
      with tempfile.TemporaryDirectory() as directory:
         evidence = Path(directory) / "05"
         evidence.mkdir()
         for index in range(1, 10):
            (evidence / f"ddl-gate-34144-{index:02d}.out").write_bytes(b"")
            (evidence / f"ddl-gate-34144-{index:02d}.err").write_bytes(b"")
         (evidence / "ddl-gate-probe-34144-duplicate-scheduled.out").write_bytes(b"")
         error = evidence / "ddl-gate-probe-34144-duplicate-scheduled.err"
         error.write_bytes(b"ERROR 1452: allocationTask foreign key failed")
         record = {"status": "FAIL", "reason": execution.STAGE05_DDL_GATE_FAILURE}
         self.assertTrue(execution.stage05_gate_failure_evidence_is_exact(record, evidence))
         error.write_bytes(b"ERROR 1062: duplicate key")
         self.assertFalse(execution.stage05_gate_failure_evidence_is_exact(record, evidence))
      with tempfile.TemporaryDirectory() as directory:
         evidence = Path(directory) / "05-ddl-gate-retry-20261208T231729Z-12516"
         evidence.mkdir()
         for index in range(1, 10):
            (evidence / f"ddl-gate-34144-{index:02d}.out").write_bytes(b"")
            (evidence / f"ddl-gate-34144-{index:02d}.err").write_bytes(b"")
         warning = (b"WARNING: option --ssl-verify-server-cert is disabled, because of an "
                    b"insecure passwordless login.\r\n")
         for case in execution.FOCUSED_CASES[:3]:
            (evidence / f"ddl-gate-probe-34144-{case}.out").write_bytes(b"")
            index = (b"allocationOngoing" if case == "duplicate-context-scheduled"
                     else b"allocationContextlessOngoing")
            (evidence / f"ddl-gate-probe-34144-{case}.err").write_bytes(
               warning + b"ERROR 1062 (23000): duplicate key '" + index + b"'\r\n")
         (evidence / "ddl-gate-probe-34144-different-contexts.out").write_bytes(b"2\r\n")
         (evidence / "ddl-gate-probe-34144-different-contexts.err").write_bytes(warning)
         record = {"status": "FAIL", "reason":
                   "different-contexts: unexpected exit or SQL result (exit 0, expected MariaDB error 0)."}
         self.assertTrue(execution.stage05_gate_failure_evidence_is_exact(record, evidence))
         (evidence / "ddl-gate-probe-34144-different-contexts.err").write_bytes(
            warning + b"unexpected warning\r\n")
         self.assertFalse(execution.stage05_gate_failure_evidence_is_exact(record, evidence))
      self.assertTrue(execution.stage05_gate_tables_match(
         {name.lower() for name in execution.STAGE05_PARTIAL_DDL_TABLES}))
      self.assertTrue(execution.stage05_gate_tables_match(execution.STAGE05_PARTIAL_DDL_TABLES))
      self.assertFalse(execution.stage05_gate_tables_match(set()))

   def testStage06RecoveryWrapperIsScopedToVerifiedShutdownCheckpoint(self):
      wrapper = (ROOT / "scripts/phase14/recover-windows-stage06.sh").read_text(encoding="utf-8")
      self.assertIn("--resume-after-shutdown", wrapper)
      self.assertIn("--resume-stage06-after-shutdown", wrapper)
      source = (ROOT / "scripts/phase14/WindowsExecution.py").read_text(encoding="utf-8")
      start = source.index("   def retry_stage06_after_log_guard(self):")
      end = source.index("   def stage06(self):", start)
      recovery = source[start:end]
      self.assertIn("shutdownCompleteMarkerPresent", recovery)
      self.assertIn("_observe_readiness()", recovery)
      self.assertIn("schema4-34142.sql", recovery)
      self.assertIn("retryEvidenceDirectory", recovery)
      self.assertIn("self.run(6)", recovery)
      self.assertIn("validStage06Retry = (number == 6 and isinstance(retryEvidence, str)", source)

   def testStage06PostRestoreResumeNeverReplaysRestoreAndRequiresExactFailure(self):
      wrapper = (ROOT / "scripts/phase14/recover-windows-stage06.sh").read_text(encoding="utf-8")
      self.assertIn("--resume-after-restores", wrapper)
      source = (ROOT / "scripts/phase14/WindowsExecution.py").read_text(encoding="utf-8")
      start = source.index("   def resume_stage06_after_restores(self):")
      end = source.index("   def finish(self, number, status, reason=None):", start)
      recovery = source[start:end]
      self.assertIn("unexpected keyword argument 'old'", recovery)
      self.assertIn("restoresReplayed\": False", recovery)
      self.assertIn("self.stage06_legacy_compatibility()", recovery)
      self.assertNotIn("self.restore(", recovery)
      self.assertIn("restore-schema4-{port}.sql", recovery)
      self.assertIn("resume-verify-schema4-{port}", recovery)
      self.assertIn("digest(source) == digest(restored)", recovery)
      self.assertIn("Fixture marker lacks taskcompass_phase14_read identity on 34153.", recovery)
      self.assertIn("account = LEGACY_USER if port == 34153 else READER", recovery)
      self.assertIn("SELECT version FROM SchemaMigration ORDER BY version;", recovery)
      self.assertIn("Explicit isolated Phase 1.4 fixture configuration is required.", recovery)

   def testStage06DesktopCheckResumeRequiresDeadRunnerAndRepeatsOnlyCompatibilityCheck(self):
      source = (ROOT / "scripts/phase14/WindowsExecution.py").read_text(encoding="utf-8")
      start = source.index("   def resume_stage06_desktop_check(self):")
      end = source.index("   def stage07(self):", start)
      recovery = source[start:end]
      self.assertIn('record.get("status") == "RUNNING"', recovery)
      self.assertIn('self.adapter.ps("process-status", port=priorPid)', recovery)
      self.assertNotIn("Popen", recovery)
      self.assertIn('"desktopWillBeRelaunched": True', recovery)
      self.assertIn('not (priorEvidence / "legacy-desktop-exit.txt").exists()', recovery)
      self.assertIn("self.stage06_legacy_compatibility()", recovery)
      desktop = source[source.index("   def stage06_legacy_compatibility(self):"):
                       source.index("   def resume_stage06_desktop_check(self):")]
      self.assertIn("pumpErrors[0] if pumpErrors else", desktop)

   def testStage08FirstRefusalResumeInitializesAdapterBeforeReadingRecords(self):
      source = (ROOT / "scripts/phase14/WindowsExecution.py").read_text(encoding="utf-8")
      start = source.index("   def resume_stage08_after_first_refusal(self):")
      end = source.index("   def execute(self, number):", start)
      recovery = source[start:end]
      self.assertLess(recovery.index("self.setup_adapter()"),
                      recovery.index("self.source_record(34142)"))
      self.assertNotIn("self.restore(", recovery)
      self.assertIn("self.stage08_fault_matrix(list(FAULTS.items())[1:], populated)", recovery)

   def testInitializedDataAclGuardAllowsOnlyApprovedPhase14Generations(self):
      guard = (ROOT / "scripts/phase13/windows-db-guard.ps1").read_text(encoding="utf-8")
      self.assertIn("build-phase14-native-windows", guard)
      self.assertIn("g03(?:\\\\replacements", guard)
      self.assertIn("3414[0-9]|3415[0-4]", guard)
      self.assertIn("Unexpected initialized data path", guard)
      self.assertIn("'process-status'", guard)
      self.assertIn("exists=$false; processId=$Port", guard)

   def testVaultEncryptsAtRestAndRejectsOverwrite(self):
      with tempfile.TemporaryDirectory() as directory:
         path = Path(directory) / "vault.dpapi"
         transform = lambda value: bytes(item ^ 0xA5 for item in value)
         vault = vaultModule.SecretVault(path, protect=transform, unprotect=transform)
         values = {"isolatedAdministrator": "simple-password", "fixtureAccounts": "another-password"}
         vault.create(values)
         self.assertNotIn(b"simple-password", path.read_bytes())
         self.assertEqual(vault.read(), values)
         with self.assertRaises(RuntimeError):
            vault.create(values)

   def testCredentialPayloadUsesExplicitUtf8AndRejectsBadPayload(self):
      with tempfile.TemporaryDirectory() as directory:
         path = Path(directory) / "vault.dpapi"
         vault = vaultModule.SecretVault(path, protect=lambda value: value,
                                         unprotect=lambda value: b"\xff")
         path.write_bytes(b"encrypted-placeholder")
         with self.assertRaises(UnicodeDecodeError):
            vault.read()


if __name__ == "__main__":
   unittest.main()

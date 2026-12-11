#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline checks for the numbered Stage E Windows validation package."""

import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("stage_e_validation", ROOT / "scripts/phase14/StageEValidation.py")
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


class StageEValidationPackageTests(unittest.TestCase):
   def test_native_probe_output_redaction_is_available_and_byte_safe(self):
      output = b"diagnostic secret-value secret-value"
      self.assertEqual(RUNNER.redact_output(output, ("secret-value",)),
                       b"diagnostic <redacted> <redacted>")
      self.assertEqual(RUNNER.redact_output(b"unchanged", ()), b"unchanged")

   def test_lifecycle_probe_identity_guard_accepts_only_approved_linux_and_windows_ports(self):
      probe = (ROOT / "tests/Phase14LifecycleNativeProbe.cpp").read_text(encoding="utf-8")
      self.assertIn("expectedPort == 34142 || expectedPort == 34152", probe)
      self.assertIn("Explicit isolated fixture port, datadir and server version are required", probe)

   def test_lifecycle_probe_refreshes_allocation_revision_after_redo(self):
      probe = (ROOT / "tests/Phase14LifecycleNativeProbe.cpp").read_text(encoding="utf-8")
      redo = probe.index("service.redo();", probe.index("const auto moved = service.execute(reschedule);"))
      refresh = probe.index("current = repository.read();", redo)
      cancel = probe.index("cancel.expectedRevision = currentSuccessor->localRevision;", refresh)
      self.assertLess(redo, refresh)
      self.assertLess(refresh, cancel)
      self.assertIn("Redo did not restore the rescheduled allocation before cancellation", probe)

   def test_schema4_repository_accepts_task_and_allocation_daily_receipts(self):
      repository = (ROOT / "src/infrastructure/storage/MariaDbWorkspaceRepository.cpp").read_text(encoding="utf-8")
      self.assertIn("(version == 3 && key.kind == EntityKind::TASK)", repository)
      self.assertIn("(version == 4 && (key.kind == EntityKind::TASK || key.kind == EntityKind::ALLOCATION))",
                    repository)
      self.assertIn("Allocation daily receipt has no work entry", repository)
      self.assertIn("receipt.daily->work.front().after.taskId", repository)

   def test_repository_frees_ongoing_allocation_key_before_reactivating_receipt_root(self):
      repository = (ROOT / "src/infrastructure/storage/MariaDbWorkspaceRepository.cpp").read_text(encoding="utf-8")
      start = repository.index("const bool freeUniqueSlotFirst = rootBecomesOngoing")
      release = repository.index("writePatch(patch, current);", start)
      root = repository.index("writePatch({receipt.before, receipt.after, receipt.changedFields}, current);", start)
      audit = repository.index('query.prepare("INSERT INTO CommandRecord', root)
      self.assertLess(release, root)
      self.assertLess(root, audit)
      self.assertIn("if (freeUniqueSlotFirst && releasesOngoing(patch)) { continue; }", repository[start:])

   def test_injected_rollback_occurs_after_task_and_audit_writes(self):
      probe = (ROOT / "tests/Phase14LifecycleNativeProbe.cpp").read_text(encoding="utf-8")
      self.assertIn("if (step == 1) { throw std::runtime_error(\"Expected Stage E injected interruption after Task and CommandRecord writes.\")",
                    probe)
      self.assertIn("Expected Stage E injected interruption after Task and CommandRecord writes.", probe)

   def test_partial_daily_receipt_recovery_continues_without_replaying_prior_commands(self):
      probe = (ROOT / "tests/Phase14LifecycleNativeProbe.cpp").read_text(encoding="utf-8")
      self.assertIn("TASKCOMPASS_PHASE14_STAGE_E_CONTINUE_DAILY_RECEIPT", probe)
      self.assertIn("continueAfterDailyReceiptFailure", probe)
      self.assertIn("Preserved lifecycle Task status is not completed before reopening", probe)

   def test_schema4_continuation_counts_only_task_target_command_rows(self):
      probe = (ROOT / "tests/Phase14LifecycleNativeProbe.cpp").read_text(encoding="utf-8")
      self.assertIn("WHERE datasetId=? AND taskId=?", probe)
      self.assertIn('std::map<std::string, int>{{"complete", 1}, {"create", 1},', probe)
      self.assertIn('{"redo", 1}, {"undo", 1}}', probe)
      self.assertIn("Allocation-target command rows have taskId=NULL in schema 4", probe)

   def test_native_probe_has_controlled_flushed_lifecycle_progress(self):
      probe = (ROOT / "tests/Phase14LifecycleNativeProbe.cpp").read_text(encoding="utf-8")
      for operation in ("consumable reopen", "reopen undo", "reopen redo",
                        "repeatable Done for Now", "Done for Now undo", "Done for Now redo"):
         self.assertIn(f'progress("{operation}", "begin")', probe)
         self.assertIn(f'progress("{operation}", "complete")', probe)
      self.assertIn("stream.flush()", probe)
      self.assertIn("Lifecycle: {line}", (ROOT / "scripts/phase14/StageEValidation.py").read_text(encoding="utf-8"))

   def test_fresh_lifecycle_probe_counts_done_for_now_undo_redo_corrections(self):
      probe = (ROOT / "tests/Phase14LifecycleNativeProbe.cpp").read_text(encoding="utf-8")
      runner = (ROOT / "scripts/phase14/StageEValidation.py").read_text(encoding="utf-8")
      self.assertIn('count(database, "WorkEntry") == workBefore + 4', probe)
      self.assertIn('entry.kind == WorkKind::CORRECTION', probe)
      self.assertIn('entry.correctsEntryId == repeatableClosure->id', probe)
      self.assertIn('"expectedAddedRows": {"Task": 2, "Allocation": 6, "WorkEntry": 4,', runner)

   def test_windows_lowercase_dump_table_names_are_compared_canonically(self):
      with tempfile.TemporaryDirectory() as directory:
         dump = Path(directory) / "rows.sql"
         dump.write_bytes(
            b"INSERT INTO `task` VALUES ('id','dataset','title',NULL,'active',1,1,NULL,NULL,1,NULL,NULL,'consumable',NULL,NULL,NULL,NULL);\r\n"
            b"INSERT INTO `workentry` VALUES ('id','dataset','task','command','2026-12-11','UTC',1,'closure',NULL,NULL,NULL,NULL,1,NULL,'allocation');\r\n")
         rows = RUNNER.inserted_rows(dump)
         self.assertEqual({table for table, _line in rows}, {"Task", "WorkEntry"})
         self.assertEqual(sum(rows.values()), 2)

   def test_saved_windows_lifecycle_rows_prove_completion_closure_and_corrections(self):
      with tempfile.TemporaryDirectory() as directory:
         before = Path(directory) / "before.sql"
         after = Path(directory) / "after.sql"
         before.write_bytes(b"")
         consumable = "11111111-1111-4111-8111-111111111111"
         repeatable = "22222222-2222-4222-8222-222222222222"
         completed_allocation = "33333333-3333-4333-8333-333333333331"
         closure_allocation = "33333333-3333-4333-8333-333333333332"
         closure = "44444444-4444-4444-8444-444444444444"
         rows = [
            f"INSERT INTO `task` VALUES ('{consumable}','dataset','Stage E lifecycle probe run',NULL,'active',1,1,NULL,NULL,1,NULL,NULL,'consumable',NULL,NULL,NULL,NULL);",
            f"INSERT INTO `task` VALUES ('{repeatable}','dataset','Stage E lifecycle probe run repeatable',NULL,'active',1,1,NULL,NULL,1,NULL,NULL,'repeatable',NULL,NULL,NULL,NULL);",
         ]
         for index in range(6):
            identifier = completed_allocation if index == 0 else closure_allocation if index == 1 else f"allocation-{index}"
            task_id = consumable if index == 0 else repeatable if index == 1 else consumable
            status = "satisfied" if index < 2 else "unallocated"
            rows.append(
               f"INSERT INTO `allocation` VALUES ('{identifier}','dataset','{task_id}',NULL,5,0x31,NULL,'{status}',1,NULL,'unknown',NULL,1,1,NULL,1,NULL,NULL,0);")
         rows.extend([
            f"INSERT INTO `workentry` VALUES ('work-completion','dataset','{consumable}','cmd','2026-12-11','UTC',1,'completion',NULL,NULL,NULL,NULL,1,NULL,'{completed_allocation}');",
            f"INSERT INTO `workentry` VALUES ('{closure}','dataset','{repeatable}','cmd','2026-12-11','UTC',1,'closure',NULL,NULL,NULL,NULL,1,NULL,'{closure_allocation}');",
            f"INSERT INTO `workentry` VALUES ('work-void','dataset','{repeatable}','cmd','2026-12-11','UTC',1,'correction','Voided','{closure}',NULL,NULL,1,NULL,NULL);",
            f"INSERT INTO `workentry` VALUES ('work-restore','dataset','{repeatable}','cmd','2026-12-11','UTC',1,'correction','Restored','{closure}',NULL,NULL,1,NULL,NULL);",
         ])
         after.write_text("\n".join(rows) + "\n", encoding="utf-8")
         result = RUNNER.verify_reconciled_lifecycle_rows(before, after, "run")
         self.assertEqual(result["workEntries"], 4)
         self.assertEqual(result["closureCorrections"], 2)

   def test_saved_attempt_reconciliation_is_offline_and_preserves_failed_evidence(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "stage-e"
         run_id = "20261211T172005Z-6652"
         evidence = base / "evidence" / f"07-{run_id}"
         evidence.mkdir(parents=True)
         consumable = "11111111-1111-4111-8111-111111111111"
         repeatable = "22222222-2222-4222-8222-222222222222"
         completed_allocation = "33333333-3333-4333-8333-333333333331"
         closure_allocation = "33333333-3333-4333-8333-333333333332"
         closure = "44444444-4444-4444-8444-444444444444"
         rows = [
            f"INSERT INTO `task` VALUES ('{consumable}','dataset','Stage E lifecycle probe {run_id}',NULL,'active',1,1,NULL,NULL,1,NULL,NULL,'consumable',NULL,NULL,NULL,NULL);",
            f"INSERT INTO `task` VALUES ('{repeatable}','dataset','Stage E lifecycle probe {run_id} repeatable',NULL,'active',1,1,NULL,NULL,1,NULL,NULL,'repeatable',NULL,NULL,NULL,NULL);",
         ]
         for index in range(6):
            identifier = completed_allocation if index == 0 else closure_allocation if index == 1 else f"allocation-{index}"
            task_id = consumable if index == 0 else repeatable if index == 1 else consumable
            status = "satisfied" if index < 2 else "unallocated"
            rows.append(
               f"INSERT INTO `allocation` VALUES ('{identifier}','dataset','{task_id}',NULL,5,0x31,NULL,'{status}',1,NULL,'unknown',NULL,1,1,NULL,1,NULL,NULL,0);")
         rows.extend([
            f"INSERT INTO `workentry` VALUES ('work-completion','dataset','{consumable}','cmd','2026-12-11','UTC',1,'completion',NULL,NULL,NULL,NULL,1,NULL,'{completed_allocation}');",
            f"INSERT INTO `workentry` VALUES ('{closure}','dataset','{repeatable}','cmd','2026-12-11','UTC',1,'closure',NULL,NULL,NULL,NULL,1,NULL,'{closure_allocation}');",
            f"INSERT INTO `workentry` VALUES ('work-void','dataset','{repeatable}','cmd','2026-12-11','UTC',1,'correction','Voided','{closure}',NULL,NULL,1,NULL,NULL);",
            f"INSERT INTO `workentry` VALUES ('work-restore','dataset','{repeatable}','cmd','2026-12-11','UTC',1,'correction','Restored','{closure}',NULL,NULL,1,NULL,NULL);",
         ])
         for index in range(16):
            rows.append(f"INSERT INTO `commandrecord` VALUES ('command-{index}');")
            rows.append(f"INSERT INTO `localchange` VALUES ('change-{index}');")
         (evidence / "schema4-before.sql").write_bytes(b"full backup\n")
         (evidence / "schema4-rows-before.sql").write_bytes(b"")
         (evidence / "schema4-rows-after.sql").write_text("\n".join(rows) + "\n", encoding="utf-8")
         (evidence / "operation-plan.json").write_text(json.dumps({
            "attemptId": run_id, "operationId": run_id, "continuation": "fresh", "port": 34142,
            "schema": "taskcompass_phase14_test",
            "expectedAddedRows": {"Task": 2, "Allocation": 6, "WorkEntry": 2,
                                   "CommandRecord": 16, "LocalChange": 16}}), encoding="utf-8")
         (evidence / "row-comparison.json").write_text(json.dumps({
            "result": "FAIL", "runId": run_id, "probeExit": 1, "port": 34142,
            "preexistingRowsPreserved": True,
            "expectedAddedRows": {"Task": 2, "Allocation": 6, "WorkEntry": 2,
                                   "CommandRecord": 16, "LocalChange": 16},
            "actualAddedRows": {"task": 2, "allocation": 6, "workentry": 4,
                                "commandrecord": 16, "localchange": 16}}), encoding="utf-8")
         operations = (
            "injected transaction rollback", "consumable task creation", "consumable schedule",
            "consumable reschedule", "reschedule undo", "reschedule redo", "consumable cancellation",
            "consumable completion", "completion undo", "completion redo", "consumable reopen",
            "reopen undo", "reopen redo", "repeatable task creation", "repeatable Done for Now",
            "Done for Now undo", "Done for Now redo")
         progress = [f"{name}: {state}" for name in operations for state in ("begin", "complete")]
         (evidence / "lifecycle-progress.log").write_text("\n".join(progress) + "\n", encoding="utf-8")
         (evidence / "probe.stdout").write_bytes(b"")
         (evidence / "probe.stderr").write_text(
            "STOP: Stage E lifecycle probe created an unexpected WorkEntry/audit/outbox count.\n",
            encoding="utf-8")
         (evidence / "probe.exit").write_bytes(b"1\n")
         prior = {"status": "FAIL", "runId": run_id, "possibleWriteStarted": True,
                  "probeExit": 1,
                  "reason": "Stage E probe exit, preexisting-row preservation or exact added-row counts differ; preserve fixture and evidence; do not replay or clean up.",
                  "startedAt": run_id, "evidenceDirectory": f"evidence/07-{run_id}",
                  "fullBackupSha256": RUNNER.sha256(evidence / "schema4-before.sql"),
                  "rowBackupSha256": RUNNER.sha256(evidence / "schema4-rows-before.sql"),
                  "priorAttempts": []}
         state = {"milestone": "1.4", "stage": "E", "steps": {"7": prior}}
         state_path = base / "results.json"
         state_path.write_text(json.dumps(state), encoding="utf-8")
         with patch.object(RUNNER, "BASE", base), patch.object(RUNNER, "STATE", state_path), \
              patch.object(RUNNER, "windows_fixture_preflight", side_effect=AssertionError("database access")):
            RUNNER.reconcile_saved_native_attempt()
            updated = RUNNER.load_state()
            checkpoint = updated["steps"]["7"]
            self.assertEqual(checkpoint["status"], "PASS")
            self.assertEqual(checkpoint["probeExit"], 1)
            self.assertEqual(checkpoint["priorAttempts"], [prior])
            RUNNER.verified_checkpoint(7, updated)

   def test_windows_lowercase_dump_table_names_are_compared_canonically(self):
      with tempfile.TemporaryDirectory() as directory:
         dump = Path(directory) / "rows.sql"
         dump.write_bytes(
            b"INSERT INTO `task` VALUES ('id','dataset','title',NULL,'active',1,1,NULL,NULL,1,NULL,NULL,'consumable',NULL,NULL,NULL,NULL);\r\n"
            b"INSERT INTO `workentry` VALUES ('id','dataset','task','command','2026-12-11','UTC',1,'closure',NULL,NULL,NULL,NULL,1,NULL,'allocation');\r\n")
         rows = RUNNER.inserted_rows(dump)
         self.assertEqual({table for table, _line in rows}, {"Task", "WorkEntry"})
         self.assertEqual(sum(rows.values()), 2)

   def test_windows_progress_runner_drains_child_output_while_polling_progress(self):
      runner = (ROOT / "scripts/phase14/StageEValidation.py").read_text(encoding="utf-8")
      self.assertIn("threading.Thread(target=drain", runner)
      self.assertIn("process.poll() is None", runner)
      self.assertIn("reader_thread.join()", runner)

   def test_seven_numbered_wrappers_are_self_contained_and_match_step_numbers(self):
      wrappers = sorted((ROOT / "scripts/phase14/stage-e").glob("[0-9][0-9]-windows-*.sh"))
      self.assertEqual(len(wrappers), 7)
      for number, path in enumerate(wrappers, 1):
         text = path.read_text(encoding="utf-8")
         self.assertIn("windows-execution.sh", text)
         self.assertIn(f"stageEWindowsStep {number}", text)
         result = subprocess.run(["bash", "-n", str(path)], capture_output=True, check=False)
         self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", errors="replace"))
      native_wrapper = (ROOT / "scripts/phase14/stage-e/07-windows-native-fixture.sh").read_text(encoding="utf-8")
      self.assertIn("--retry-after-verified-no-write-inspection", native_wrapper)
      self.assertIn("--reconcile-observed-workentry-correction-count", native_wrapper)

   def test_shared_launcher_controls_msys_conversion_and_native_python(self):
      text = (ROOT / "scripts/phase14/stage-e/windows-execution.sh").read_text(encoding="utf-8")
      self.assertIn("MSYS2_ARG_CONV_EXCL='*'", text)
      self.assertIn("/ucrt64/bin/python.exe", text)
      self.assertIn("cygpath -am", text)
      self.assertIn('options+=("$nativeApproved")', text)

   def test_refresh_checkpoint_reruns_offline_checks_and_preserves_old_pass(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "stage-e"
         state = {"milestone": "1.4", "stage": "E", "steps": {}}
         for number in range(1, 7):
            evidence = base / "evidence" / f"{number:02d}-old"
            evidence.mkdir(parents=True)
            artifact = evidence / "result.txt"
            artifact.write_text(f"old step {number}\n", encoding="utf-8")
            state["steps"][str(number)] = {
               "status": "PASS", "evidenceDirectory": f"evidence/{number:02d}-old",
               "evidenceSha256": {"result.txt": RUNNER.sha256(artifact)}}
         state_path = base / "results.json"
         state_path.parent.mkdir(parents=True, exist_ok=True)
         state_path.write_text(json.dumps(state), encoding="utf-8")
         with patch.object(RUNNER, "BASE", base), patch.object(RUNNER, "STATE", state_path), \
              patch.object(RUNNER.sys, "platform", "win32"), \
              patch.dict(RUNNER.os.environ, {"MSYSTEM": "UCRT64", "MSYS2_ARG_CONV_EXCL": "*"}), \
              patch.object(RUNNER.subprocess, "run",
                           return_value=subprocess.CompletedProcess([], 0, b"ok", b"")) as run:
            RUNNER.run_step(6, verbose=False, refresh_checkpoint=True)
            updated = RUNNER.load_state()["steps"]["6"]
         self.assertEqual(run.call_count, 4)
         self.assertEqual(updated["status"], "PASS")
         self.assertEqual(updated["priorAttempts"][0]["evidenceDirectory"], "evidence/06-old")
         self.assertTrue((base / "evidence/06-old/result.txt").is_file())

   def test_native_step_fails_before_any_database_or_process_call_without_approval(self):
      with tempfile.TemporaryDirectory() as directory, \
           patch.object(RUNNER, "BASE", Path(directory) / "stage-e"), \
           patch.object(RUNNER, "STATE", Path(directory) / "stage-e/results.json"), \
           patch.object(RUNNER.sys, "platform", "win32"), \
           patch.dict(RUNNER.os.environ, {"MSYSTEM": "UCRT64", "MSYS2_ARG_CONV_EXCL": "*"}), \
           patch.object(RUNNER.subprocess, "run") as run:
         with self.assertRaisesRegex(RuntimeError, "explicit --execute-native"):
            RUNNER.run_step(7, verbose=False)
         run.assert_not_called()

   def test_native_step_refuses_an_interrupted_attempt_without_database_replay(self):
      old = {"status": "RUNNING", "evidenceDirectory": "evidence/07-prior"}
      with patch.object(RUNNER, "windows_fixture_preflight") as preflight:
         with self.assertRaisesRegex(RuntimeError, "prior RUNNING or possibly written attempt"):
            RUNNER.run_native_step(7, verbose=False, state={}, old=old)
         preflight.assert_not_called()

   def test_no_write_retry_requires_the_exact_failed_probe_and_readonly_inspection(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "stage-e"
         failed = base / "evidence/07-20261211T020910Z-200"
         failed.mkdir(parents=True)
         before = failed / "schema4-rows-before.sql"
         before.write_bytes(b"INSERT INTO `Task` VALUES ('existing');\n")
         full = failed / "schema4-before.sql"
         full.write_bytes(b"-- schema backup\n")
         (failed / "lifecycle-progress.log").write_bytes(b"injected transaction rollback: begin\n")
         inspection = base / "evidence/07-inspection-20261211T051604Z-14964"
         inspection.mkdir()
         current = inspection / "schema4-rows-current.sql"
         current.write_bytes(before.read_bytes())
         report = inspection / "inspection.json"
         report.write_text(json.dumps({
            "mode": "READ_ONLY_INSPECTION", "checkpointStatusUnchanged": "FAIL",
            "port": 34142, "preexistingRowsPreserved": True, "observedAddedRows": {},
            "evidenceDirectory": "evidence/07-inspection-20261211T051604Z-14964"}),
            encoding="utf-8")
         (inspection / "inspection.sha256").write_text(
            f"{RUNNER.sha256(current)}  {current.name}\n"
            f"{RUNNER.sha256(report)}  inspection.json\n\n", encoding="ascii")
         prior = {"status": "FAIL", "possibleWriteStarted": True,
                  "runId": "20261211T020910Z-200",
                  "evidenceDirectory": "evidence/07-20261211T020910Z-200",
                  "probeExit": 1, "reason": "module 'phase13_db' has no attribute 'redact_output'",
                  "rowBackupSha256": RUNNER.sha256(before),
                  "fullBackupSha256": RUNNER.sha256(full)}
         with patch.object(RUNNER, "BASE", base):
            RUNNER.verify_no_write_inspection(prior)
            (inspection / "inspection.sha256").write_text(
               f"{RUNNER.sha256(current)}  {current.name}\n"
               f"{RUNNER.sha256(report)}  inspection.json\n", encoding="ascii")
            RUNNER.verify_no_write_inspection(prior)
            (failed / "lifecycle-progress.log").write_bytes(
               b"injected transaction rollback: begin\r\n")
            RUNNER.verify_no_write_inspection(prior)
            current.write_bytes(current.read_bytes() + b"INSERT INTO `Task` VALUES ('unexpected');\n")
            (inspection / "inspection.sha256").write_text(
               f"{RUNNER.sha256(current)}  {current.name}\n"
               f"{RUNNER.sha256(report)}  inspection.json\n", encoding="ascii")
            with self.assertRaisesRegex(RuntimeError, "row snapshot differs"):
               RUNNER.verify_no_write_inspection(prior)

   def test_prewrite_preflight_failure_is_preserved_and_safe_to_retry(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "stage-e"
         state_path = base / "results.json"
         old = {"status": "FAIL", "possibleWriteStarted": False,
                "evidenceDirectory": "evidence/07-preflight-failure"}
         with patch.object(RUNNER, "BASE", base), patch.object(RUNNER, "STATE", state_path), \
              patch.object(RUNNER, "windows_fixture_preflight", side_effect=RuntimeError("offline mock")), \
              patch.object(RUNNER.subprocess, "run",
                           return_value=subprocess.CompletedProcess([], 0, b"build out", b"")):
            with self.assertRaisesRegex(RuntimeError, "offline mock"):
               RUNNER.run_native_step(7, verbose=False, state={}, old=old)
            state = RUNNER.load_state()
         attempt = state["steps"]["7"]
         self.assertEqual(attempt["status"], "FAIL")
         self.assertFalse(attempt["possibleWriteStarted"])
         self.assertEqual(attempt["priorAttempts"], [old])
         self.assertTrue((base / attempt["evidenceDirectory"]).is_dir())

   def test_inspection_continuation_is_read_only_and_preserves_failed_checkpoint(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "stage-e"
         state = {"milestone": "1.4", "stage": "E", "steps": {}}
         for number in range(1, 7):
            evidence = base / "evidence" / f"{number:02d}-prior"
            evidence.mkdir(parents=True)
            artifact = evidence / "result.txt"
            artifact.write_text("preserve", encoding="utf-8")
            state["steps"][str(number)] = {
               "status": "PASS", "evidenceDirectory": f"evidence/{number:02d}-prior",
               "evidenceSha256": {"result.txt": RUNNER.sha256(artifact)}}
         state["steps"]["7"] = {"status": "FAIL", "evidenceDirectory": "evidence/07-failed"}
         (base / "results.json").write_text(__import__("json").dumps(state), encoding="utf-8")
         with patch.object(RUNNER, "BASE", base), patch.object(RUNNER, "STATE", base / "results.json"), \
              patch.object(RUNNER.sys, "platform", "win32"), \
              patch.dict(RUNNER.os.environ, {"MSYSTEM": "UCRT64", "MSYS2_ARG_CONV_EXCL": "*"}), \
              patch.object(RUNNER, "inspect_native_step") as inspect, \
              patch.object(RUNNER.subprocess, "run") as run:
            RUNNER.run_step(7, verbose=False, inspect_native=True)
            inspect.assert_called_once()
            run.assert_not_called()
            self.assertEqual(RUNNER.load_state()["steps"]["7"]["status"], "FAIL")

   def test_row_dump_comparison_counts_rows_and_detects_changed_existing_rows(self):
      with tempfile.TemporaryDirectory() as directory:
         before = Path(directory) / "before.sql"
         after = Path(directory) / "after.sql"
         before.write_bytes(b"INSERT INTO `Task` VALUES ('a');\nINSERT INTO `Task` VALUES ('b');\n")
         after.write_bytes(b"INSERT INTO `Task` VALUES ('a');\nINSERT INTO `Task` VALUES ('changed');\n")
         self.assertEqual(len(RUNNER.inserted_rows(before)), 2)
         self.assertFalse(all(RUNNER.inserted_rows(after)[row] >= amount
                              for row, amount in RUNNER.inserted_rows(before).items()))

   def test_step_failure_records_diagnostics_and_does_not_mark_pass(self):
      with tempfile.TemporaryDirectory() as directory:
         base = Path(directory) / "stage-e"
         evidence = base / "evidence/01-prior"
         evidence.mkdir(parents=True)
         (evidence / "kept.log").write_text("preserve", encoding="utf-8")
         (base / "results.json").write_text(
            '{"milestone":"1.4","stage":"E","steps":{"1":{"status":"PASS",'
            '"evidenceDirectory":"evidence/01-prior","evidenceSha256":{"kept.log":"' +
            RUNNER.sha256(evidence / "kept.log") + '"}}}}\n', encoding="utf-8")
         with patch.object(RUNNER, "BASE", base), patch.object(RUNNER, "STATE", base / "results.json"), \
              patch.object(RUNNER, "REPO", Path(directory)), patch.object(RUNNER.sys, "platform", "win32"), \
              patch.dict(RUNNER.os.environ, {"MSYSTEM": "UCRT64", "MSYS2_ARG_CONV_EXCL": "*"}), \
              patch.object(RUNNER.subprocess, "run", return_value=subprocess.CompletedProcess([], 9, b"out", b"err")):
            with self.assertRaisesRegex(RuntimeError, "check 1 failed with exit 9"):
               RUNNER.run_step(2, verbose=False)
            state = RUNNER.load_state()
         self.assertEqual(state["steps"]["2"]["status"], "FAIL")
         fail_dir = base / state["steps"]["2"]["evidenceDirectory"]
         self.assertEqual((fail_dir / "check-1.stdout").read_bytes(), b"out")
         self.assertEqual((fail_dir / "check-1.stderr").read_bytes(), b"err")
         self.assertTrue((evidence / "kept.log").is_file())

   def test_fixture_preflight_reuses_all_stage_c_checkpoints_and_scoped_accounts(self):
      events = []
      class Rehearsal:
         adapter = SimpleNamespace(COMMAND_RECORDER="stage-c-ledger", DIAGNOSTIC_ROOT=None)
         def status(self, step):
            return state["stages"][str(step)]
         def checkpoint_path(self, step):
            events.append(("checkpoint", step))
            return Path(f"stage-c-{step}")
         def setup_adapter(self):
            events.append(("adapter",))
         def load_secrets(self):
            events.append(("protected-credentials",))
         def fixture(self, port, account):
            events.append(("fixture", port, account))
            return account
      state = {"stages": {str(step): {"status": "PASS"} for step in range(1, 9)}}
      result = RUNNER.windows_fixture_preflight(Rehearsal(), state)
      self.assertEqual([step for step in events if step[0] == "checkpoint"],
                       [("checkpoint", number) for number in range(1, 9)])
      self.assertIsNone(Rehearsal.adapter.COMMAND_RECORDER)
      self.assertEqual(result[1:], ("taskcompass_phase14_migrate", "taskcompass_phase14_read"))
      state["stages"]["7"]["status"] = "FAIL"
      with self.assertRaisesRegex(RuntimeError, "not all PASS"):
         RUNNER.windows_fixture_preflight(Rehearsal(), state)


if __name__ == "__main__":
   unittest.main()

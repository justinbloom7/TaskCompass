#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline-only reconciliation for the preserved Stage F Step 6 attempt."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import time
import os

REPO = Path(__file__).resolve().parents[2]
BASE = REPO / "build-phase14-native-resume.H0VIHFwa" / "stage-f"
STATE = BASE / "results.json"
EXPECTED_RUN = "20261214T163839Z-96044"
EXPECTED_OPERATION = "20261214T163839Z96044"
EXPECTED_SCHEMA = "taskcompass_phase14_test"
EXPECTED_DATASET = "8a7446e9-9b94-4909-add5-be71867eb88f"
EXPECTED_CONTEXT = "43140000-0000-4000-8000-000000000002"
EXPECTED_RECEIPT = "ecc895b6-4604-47b9-901c-ec7d57655d9e"
EXPECTED_FAILURE = "STOP: Context capacity operation did not produce one revisioned receipt patch.\n"
EXPECTED_ADDED = {"userpreference": 3, "datasetplanning": 1, "context": 1,
                  "commandrecord": 1, "localchange": 1}
EXPECTED_UPDATED = {"datasetplanning": 1, "context": 1}
EXPECTED_PROGRESS = [
   "preference transaction rollback: begin", "preference transaction rollback: complete",
   "scoped preference batch: begin", "scoped preference batch: complete",
   "cross-connection preference verification: begin",
   "cross-connection preference verification: complete",
   "dataset planning update: begin", "dataset planning update: complete",
   "stale planning revision rejection: begin", "stale planning revision rejection: complete",
   "Context capacity command: begin",
]


def need(ok: bool, message: str) -> None:
   if not ok:
      raise ValueError(message)


def digest(path: Path) -> str:
   return hashlib.sha256(path.read_bytes()).hexdigest()


def write_lf(path: Path, value: str) -> None:
   with path.open("x", encoding="utf-8", newline="\n") as stream:
      stream.write(value)


def parse_values(text: str) -> list:
   values = []
   index = 0
   while index < len(text):
      if text[index] == ",":
         index += 1
         continue
      if text[index] == "'":
         index += 1
         chars = []
         while index < len(text):
            char = text[index]
            if char == "\\":
               need(index + 1 < len(text), "Truncated SQL escape in preserved row dump.")
               chars.append(text[index + 1])
               index += 2
            elif char == "'":
               if index + 1 < len(text) and text[index + 1] == "'":
                  chars.append("'")
                  index += 2
               else:
                  index += 1
                  break
            else:
               chars.append(char)
               index += 1
         else:
            raise ValueError("Unterminated SQL string in preserved row dump.")
         values.append("".join(chars))
      else:
         end = text.find(",", index)
         if end < 0:
            end = len(text)
         token = text[index:end]
         values.append(None if token == "NULL" else int(token) if re.fullmatch(r"-?\d+", token) else token)
         index = end
   return values


def rows(path: Path) -> dict[str, list[list]]:
   output: dict[str, list[list]] = {}
   for raw in path.read_text(encoding="utf-8").splitlines():
      match = re.fullmatch(r"INSERT INTO `([^`]+)` VALUES \((.*)\);", raw)
      if match:
         output.setdefault(match.group(1).casefold(), []).append(parse_values(match.group(2)))
   need(bool(output), f"No INSERT rows found in {path.name}.")
   return output


def json_value(value, label: str):
   need(isinstance(value, str), f"{label} is not serialized JSON text.")
   try:
      return json.loads(value)
   except json.JSONDecodeError as error:
      raise ValueError(f"{label} is invalid JSON: {error}") from error


def reconcile(base: Path, expected_run: str) -> dict:
   need(expected_run == EXPECTED_RUN, "Run ID is not the exact preserved native attempt.")
   state = json.loads((base / "results.json").read_text(encoding="utf-8"))
   need(state.get("milestone") == "1.4" and state.get("stage") == "F", "Stage state identity differs.")
   attempt = state.get("steps", {}).get("6", {})
   need(attempt.get("runId") == EXPECTED_RUN and attempt.get("status") == "FAIL"
        and attempt.get("possibleWriteStarted") is True and attempt.get("probeExit") == 1,
        "Original native checkpoint is not the expected possible-write FAIL; stop.")
   rel = Path(attempt["evidenceDirectory"])
   need(not rel.is_absolute() and ".." not in rel.parts, "Unsafe evidence path in checkpoint.")
   evidence = base / rel
   need(evidence.is_dir() and not evidence.is_symlink(), "Preserved evidence directory is missing or unsafe.")
   hashes = attempt.get("evidenceSha256", {})
   need(hashes and set(hashes) == {p.relative_to(evidence).as_posix()
      for p in evidence.rglob("*") if p.is_file()}, "Evidence file inventory differs from sealed checkpoint.")
   for name, expected in hashes.items():
      path = evidence / name
      need(not path.is_symlink() and path.is_file() and digest(path) == expected,
           f"Sealed evidence checksum mismatch: {name}.")

   plan = json.loads((evidence / "operation-plan.json").read_text(encoding="utf-8"))
   need(plan == {"milestone": "1.4", "stage": "F", "step": 6, "runId": EXPECTED_RUN,
        "operationId": EXPECTED_OPERATION, "port": 34152, "schema": EXPECTED_SCHEMA,
        "accounts": {"writer": "taskcompass_phase14_migrate", "reader": "taskcompass_phase14_read"},
        "expectedAddedRows": {"UserPreference": 3, "DatasetPlanning": 1, "Context": 1,
                              "CommandRecord": 1, "LocalChange": 1},
        "expectedUpdatedRows": {"Context": 1, "DatasetPlanning": 1}, "priorPreferenceRows": 0,
        "backupSha256": attempt["fullBackupSha256"], "rowBackupSha256": attempt["rowBackupSha256"]},
        "Operation plan differs from the approved isolated probe boundary.")
   need(plan["backupSha256"] == digest(evidence / "schema4-before.sql")
        == (evidence / "schema4-before.sha256").read_text(encoding="utf-8").strip()
        and plan["rowBackupSha256"] == digest(evidence / "schema4-rows-before.sql")
        == (evidence / "schema4-rows-before.sha256").read_text(encoding="utf-8").strip(),
        "Before-backup hashes do not agree across checkpoint, sidecars and raw bytes.")
   need(digest(evidence / "schema4-rows-after.sql")
        == (evidence / "schema4-rows-after.sha256").read_text(encoding="utf-8").strip(),
        "After-snapshot raw checksum sidecar differs.")
   need((evidence / "probe.exit").read_text(encoding="utf-8") == "1\n"
        and (evidence / "probe.stderr").read_text(encoding="utf-8") == EXPECTED_FAILURE,
        "Probe failure is not the exact corrected receipt-shape assertion failure.")
   expected_stdout = "".join(f"Lifecycle: {line}\n" for line in EXPECTED_PROGRESS)
   need((evidence / "probe.stdout").read_text(encoding="utf-8") == expected_stdout,
        "Probe stdout differs from the exact lifecycle boundary; preserve and review manually.")
   for marker in ("probe-build.exit", "environment-report.exit"):
      need((evidence / marker).read_text(encoding="utf-8") == "0\n", f"{marker} did not pass.")

   checkpoint = json.loads((evidence / "stage-f-checkpoint.json").read_text(encoding="utf-8"))
   outcome = json.loads((evidence / "stage-f-outcome.json").read_text(encoding="utf-8"))
   need(checkpoint.get("status") == "RUNNING" and checkpoint.get("possibleWriteStarted") is True
        and checkpoint.get("runId") == EXPECTED_RUN and outcome.get("status") == "FAIL"
        and outcome.get("probeExit") == 1 and outcome.get("runId") == EXPECTED_RUN,
        "Nested checkpoint/outcome does not preserve original RUNNING-to-FAIL history.")
   progress = (evidence / "lifecycle-progress.log").read_text(encoding="utf-8").splitlines()
   need(progress == EXPECTED_PROGRESS, "Lifecycle progress does not match the exact stopped operation boundary.")
   journal = [json.loads(line) for line in (evidence / "operation-checkpoints.jsonl")
              .read_text(encoding="utf-8").splitlines()]
   need(journal == [{"operation": line.rsplit(": ", 1)[0], "state": line.rsplit(": ", 1)[1]}
                 for line in EXPECTED_PROGRESS], "Operation journal differs from progress boundary.")

   before_path = evidence / "schema4-rows-before.sql"
   after_path = evidence / "schema4-rows-after.sql"
   before_raw = Counter((table, tuple(value for value in row))
                        for table, table_rows in rows(before_path).items() for row in table_rows)
   after_raw = Counter((table, tuple(value for value in row))
                       for table, table_rows in rows(after_path).items() for row in table_rows)
   removed = before_raw - after_raw
   added = after_raw - before_raw
   added_counts = Counter({table: sum(n for (name, _), n in added.items() if name == table)
                           for table in {table for table, _ in added}})
   removed_counts = Counter({table: sum(n for (name, _), n in removed.items() if name == table)
                             for table in {table for table, _ in removed}})
   need(dict(added_counts) == EXPECTED_ADDED and dict(removed_counts) == EXPECTED_UPDATED,
        "Raw semantic before/after row delta differs from exact expected inserts and updates.")
   comparison = json.loads((evidence / "row-comparison.json").read_text(encoding="utf-8"))
   need(comparison.get("result") == "FAIL" and comparison.get("probeExit") == 1
        and comparison.get("runId") == EXPECTED_RUN and comparison.get("port") == 34152
        and comparison.get("actualAddedRows") == {"UserPreference": 3, "DatasetPlanning": 1,
             "Context": 1, "CommandRecord": 1, "LocalChange": 1}
        and comparison.get("actualUpdatedRows") == {"Context": 1, "DatasetPlanning": 1}
        and comparison.get("addedCountsMatch") is True and comparison.get("updatedCountsMatch") is True
        and comparison.get("updateIdentityMatches") is True
        and comparison.get("preexistingRowsPreservedOutsideExpectedUpdates") is True
        and comparison.get("unexpectedAddedRows") == {} and comparison.get("unexpectedRemovedRows") == {},
        "Runner semantic comparison artifact conflicts with recomputed raw row delta.")

   before, after = rows(before_path), rows(after_path)
   before_contexts = {row[0]: row for row in before.get("context", [])}
   after_contexts = {row[0]: row for row in after.get("context", [])}
   need(EXPECTED_CONTEXT in before_contexts and EXPECTED_CONTEXT in after_contexts,
        "Context target is absent from a snapshot.")
   c0, c1 = before_contexts[EXPECTED_CONTEXT], after_contexts[EXPECTED_CONTEXT]
   need(len(c0) == len(c1) == 10
        and [c0[i] for i in (0, 1, 2, 3, 4, 6, 7)]
        == [c1[i] for i in (0, 1, 2, 3, 4, 6, 7)]
        and c0[8] == 1 and c1[8] == 2 and c0[9] is None and c1[9] == 7654321
        and c1[5] > c0[5], "Persisted Context update/revision/timestamp is not exact.")

   p0 = {row[0]: row for row in before.get("datasetplanning", [])}
   p1 = {row[0]: row for row in after.get("datasetplanning", [])}
   need(EXPECTED_DATASET in p0 and EXPECTED_DATASET in p1, "DatasetPlanning target is absent.")
   d0, d1 = p0[EXPECTED_DATASET], p1[EXPECTED_DATASET]
   need(len(d0) == len(d1) == 7 and d0[0:2] == d1[0:2] and d0[3] == d1[3]
        and d0[2] == 7 and d1[2] == 1 and d0[4] is None and d1[4] == 123456
        and d1[5] > d0[5] and d1[6] == d0[6] + 1,
        "Persisted DatasetPlanning state, revision, timestamp or preserved fields differ.")

   prefs = after.get("userpreference", [])
   pref_rows = [row for row in prefs if row[4] == f"stageF.probe.{EXPECTED_RUN.replace('-', '')}"]
   need(len(pref_rows) == 3 and len(before.get("userpreference", [])) == 0
        and all(row[1] == "bdd1dce9-b6b7-4d56-a8fe-273912d3515c" and row[5] == 1
                and row[6] == '{"probe":"' + ("user" if row[2] is None and row[3] is None else
                   "dataset" if row[2] == EXPECTED_DATASET else "application") + '"}'
                for row in pref_rows), "Preference inserts do not match the three approved scopes.")
   scopes = {(row[2], row[3]) for row in pref_rows}
   need(scopes == {(None, None), (EXPECTED_DATASET, None), (None, "desktop")},
        "Preference scope identities are incomplete or duplicated.")

   added_command = [row for row in after.get("commandrecord", []) if row[0] == EXPECTED_RECEIPT]
   added_change = [row for row in after.get("localchange", []) if row[0] == EXPECTED_RECEIPT]
   need(len(added_command) == len(added_change) == 1
        and not any(row[0] == EXPECTED_RECEIPT for row in before.get("commandrecord", []) + before.get("localchange", [])),
        "Expected audit/outbox receipt pair is absent or preexisting.")
   command, change = added_command[0], added_change[0]
   need(len(command) == 17 and len(change) == 14 and command[1] == change[1]
        and isinstance(command[1], str) and re.fullmatch(r"[0-9a-f-]{36}", command[1])
        and command[2] == change[2] == EXPECTED_DATASET and command[15] == change[12] == EXPECTED_CONTEXT
        and command[0] == change[0] == EXPECTED_RECEIPT and command[4:6] == ["edit", 4]
        and command[9] == change[4] == 2 and change[5] == 4 and change[8] == "pending",
        "CommandRecord/LocalChange identities, target, kind, version or revision differ.")
   command_after = json_value(command[8], "CommandRecord.afterSnapshot")
   change_payload = json_value(change[6], "LocalChange.immutablePayload")
   command_before = json_value(command[7], "CommandRecord.beforeSnapshot")
   need(command_after == change_payload, "CommandRecord and LocalChange payloads differ semantically.")
   need(command_after.get("kind") == "edit" and command_after.get("version") == 4
        and command_after.get("id") == EXPECTED_RECEIPT
        and command_after.get("operationId") == command[1]
        and command_after.get("changedFields") == 1024 and command_after.get("resultingRevision") == "2"
        and command_after.get("patches") == [] and command_after.get("rootBefore", {}).get("entityType") == "context"
        and command_after.get("rootAfter", {}).get("entityType") == "context"
        and command_after["rootBefore"].get("id") == EXPECTED_CONTEXT
        and command_after["rootAfter"].get("id") == EXPECTED_CONTEXT
        and command_after["rootBefore"].get("dailyCapacity") is None
        and command_after["rootAfter"].get("dailyCapacity") == "7654321"
        and command_after["rootBefore"].get("localRevision") == "1"
        and command_after["rootAfter"].get("localRevision") == "2"
        and command_before.get("rootBefore") == command_after.get("rootBefore")
        and "rootAfter" not in command_before,
        "Receipt root snapshot does not encode the expected Context capacity mutation.")
   need(str(command[6]) == str(change[7]) == command_after.get("recordedAt")
        and command_after.get("rootAfter", {}).get("updatedAt") == str(command[6])
        and command_after.get("rootBefore", {}).get("updatedAt") == str(c0[5]),
        "Receipt timestamps do not agree with persisted Context timestamps.")

   return {
      "result": "PASS", "mode": "OFFLINE_EVIDENCE_RECONCILIATION",
      "milestone": "1.4", "stage": "F", "step": 6, "port": 34152,
      "originalRunId": EXPECTED_RUN, "originalProbeExit": 1,
      "originalCheckpointStatusPreserved": "FAIL",
      "originalFailure": "false receipt-shape expectation; Context root belongs in before/after and patches is empty",
      "evidenceDirectory": rel.as_posix(),
      "checks": {
         "allSealedEvidenceHashes": "PASS", "backupAndSnapshotChecksums": "PASS",
         "fixtureAndOperationBoundary": "PASS", "probeBuildAndFailureIdentity": "PASS",
         "lifecycleAndNestedCheckpointBoundary": "PASS", "exactSemanticRowDelta": "PASS",
         "unrelatedRowsPreserved": "PASS", "contextCapacityAndRevision": "PASS",
         "planningStateAndStaleRevisionResult": "PASS", "threePreferenceScopes": "PASS",
         "auditOutboxIdentityAndPayload": "PASS", "receiptRootAndEmptySecondaryPatches": "PASS",
         "receiptTimestampConsistency": "PASS"
      },
      "actualAddedRows": {"UserPreference": 3, "DatasetPlanning": 1, "Context": 1,
                           "CommandRecord": 1, "LocalChange": 1},
      "rowImageDeltaInterpretation": "DatasetPlanning and Context each have one removed old image plus one added new image; both are updates, not inserts.",
      "actualInsertedRows": {"UserPreference": 3, "CommandRecord": 1, "LocalChange": 1},
      "actualUpdatedRows": {"DatasetPlanning": 1, "Context": 1},
      "preexistingRowsPreserved": True,
      "nativeProcessSucceeded": False,
      "databaseAccessPerformed": False,
      "replayRestoreCleanupPerformed": False,
   }


def main(argv=None) -> int:
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("--run-id", required=True)
   args = parser.parse_args(argv)
   try:
      report = reconcile(BASE, args.run_id)
      outroot = BASE / "evidence"
      stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"-{os.getpid()}"
      out = outroot / f"reconciliation-{stamp}"
      out.mkdir(mode=0o700, parents=True, exist_ok=False)
      target = out / "reconciliation.json"
      write_lf(target, json.dumps(report, indent=2, sort_keys=True) + "\n")
      write_lf(out / "reconciliation.sha256", digest(target) + "  reconciliation.json\n")
      print(f"PASS: offline Stage F Step 6 evidence reconciliation; original FAIL preserved; evidence={out}",
            flush=True)
      return 0
   except Exception as error:
      print(f"STOP: Stage F evidence reconciliation failed closed: {error}", flush=True)
      return 1


if __name__ == "__main__":
   raise SystemExit(main())

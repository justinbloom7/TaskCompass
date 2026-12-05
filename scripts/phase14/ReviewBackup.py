#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Seal a native 004 rehearsal backup after an independent schema 3 restore.

This tool only examines files, preserving original bytes. Native identity,
metadata verification and dump/restore are recorded separately by the operator.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys


def digest(path):
   if path.is_symlink() or not path.is_file():
      raise ValueError(f"Expected a retained evidence file: {path}")
   hasher = hashlib.sha256()
   with path.open("rb") as stream:
      for block in iter(lambda: stream.read(1024 * 1024), b""):
         hasher.update(block)
   return hasher.hexdigest()


def readPlan(path):
   payload = path.read_bytes()
   if b"\r" in payload or not payload.endswith(b"\n"):
      raise ValueError("Migration plan must contain canonical UTF-8/LF bytes")
   plan = json.loads(payload.decode("utf-8"))
   if (plan["format"] != 1 or plan["database"] != "taskcompass_phase14_test"
       or type(plan["port"]) is not int or not 34140 <= plan["port"] <= 34159):
      raise ValueError("Unexpected migration plan or fixture identity")
   for key in ("baselineFingerprint", "sourceDigest", "migrationChecksum"):
      if not isinstance(plan[key], str) or not re.fullmatch("[0-9a-f]{64}", plan[key]):
         raise ValueError(f"Invalid plan field: {key}")
   return plan


def seal(source, restored, backup, output):
   sourceHash, restoredHash, backupHash = (digest(path) for path in (source, restored, backup))
   before, after = readPlan(source), readPlan(restored)
   sourcePort, restorePort = before.pop("port"), after.pop("port")
   if sourcePort == restorePort or before != after:
      raise ValueError("Restored source shape, data, or allocation decisions differ from reviewed source")
   if backup.stat().st_size == 0:
      raise ValueError("Backup is empty")
   if [sourceHash, restoredHash, backupHash] != [digest(path) for path in (source, restored, backup)]:
      raise ValueError("Evidence changed during review")
   record = {"sourcePort": sourcePort, "restorePort": restorePort,
             "datasetId": before["datasetId"], "sourceDigest": before["sourceDigest"],
             "planSha256": sourceHash, "restoredPlanSha256": restoredHash,
             "backupSha256": backupHash}
   with output.open("xb") as stream:
      stream.write((json.dumps(record, indent=3, sort_keys=True) + "\n").encode("utf-8"))
   return record


def main():
   cli = argparse.ArgumentParser(description=__doc__)
   cli.add_argument("source", type=Path)
   cli.add_argument("restored", type=Path)
   cli.add_argument("backup", type=Path)
   cli.add_argument("seal", type=Path)
   args = cli.parse_args()
   try:
      record = seal(args.source, args.restored, args.backup, args.seal)
   except (OSError, ValueError, TypeError, KeyError) as error:
      sys.exit(f"Backup verification failed: {error}")
   print(f"Backup verified. Plan {record['planSha256']}; backup {record['backupSha256']}.")


if __name__ == "__main__":
   main()

#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the complete CTest inventory before executing a Stage E offline tier."""

import argparse
import json
import re
import runpy
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath

FOCUSED = {"DailyWorkTests", "OrganizationDesktopTests", "WorkspaceCodecTests", "CommandServiceTests"}
ACCEPTANCE = FOCUSED | {
   "PersistentDesktopTests", "ContextStageTests", "TaskCoreTests", "DatabaseSchemaTests",
   "StorageSafetyTests", "GuiStartup", "MigrationSqlPreview", "SchemaConstraintsTests",
}
WINDOWS_ONLY = {"Phase12BackupAclPolicyTests", "Phase12RestoreAclTests"}


def check_inventory(tests, expected, forbidden):
   names = set()
   for test in tests:
      name = test["name"]
      command = test.get("command")
      if not command or name in names:
         raise SystemExit(f"Invalid CTest entry: {name}")
      names.add(name)
      executable = PurePosixPath(command[0].replace("\\", "/")).stem.casefold()
      labels = {label.casefold() for prop in test.get("properties", []) if prop["name"] == "LABELS"
                for label in prop["value"]}
      if executable in forbidden or name.casefold() in forbidden or labels & {
         "integration", "database", "database-backed", "live",
      }:
         raise SystemExit(f"Database-backed CTest entry blocked: {name}")
   if names != expected:
      raise SystemExit(f"Unreviewed inventory. Unexpected: {sorted(names - expected)}. Missing: {sorted(expected - names)}.")


def main():
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("--platform", choices=("linux", "windows"), required=True)
   parser.add_argument("--tier", choices=("focused", "acceptance", "full"), default="acceptance")
   parser.add_argument("--build-dir", type=Path, required=True)
   parser.add_argument("--evidence-dir", type=Path, required=True)
   options = parser.parse_args()
   reviewed = runpy.run_path(str(Path(__file__).with_name("check-stage-c-inventory.py")))
   expected = reviewed["OFFLINE_SUITES"] | {"DailyWorkTests"}
   if options.platform == "linux":
      expected -= WINDOWS_ONLY
   evidence = options.evidence_dir.resolve()
   evidence.mkdir(parents=True, exist_ok=True)
   if any((evidence / name).exists() for name in ("ctest-inventory.json", "ctest.xml", "selection.json")):
      evidence = Path(tempfile.mkdtemp(prefix="run.", dir=evidence))
   print(f"Offline tier evidence: {evidence}", flush=True)
   ctest = ["ctest", "--test-dir", str(options.build_dir.resolve())]
   raw = subprocess.check_output(ctest + ["--show-only=json-v1"])
   (evidence / "ctest-inventory.json").write_bytes(raw)
   check_inventory(json.loads(raw)["tests"], expected, reviewed["LIVE_EXECUTABLES"])
   selected = {"focused": FOCUSED, "acceptance": ACCEPTANCE, "full": expected}[options.tier]
   revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=Path(__file__).resolve().parents[2],
                                      encoding="utf-8").strip()
   plan = {"platform": options.platform, "tier": options.tier, "sourceRevision": revision,
           "selected": sorted(selected), "deferred": sorted(expected - selected)}
   report = evidence / "selection.json"
   report.write_bytes((json.dumps(plan, indent=2) + "\n").encode("utf-8"))
   pattern = "^(" + "|".join(re.escape(name) for name in sorted(selected)) + ")$"
   print(f"{options.tier}: {len(selected)} selected, {len(expected - selected)} deferred.", flush=True)
   started = time.monotonic()
   junit = evidence / "ctest.xml"
   result = subprocess.run(ctest + ["-R", pattern, "--output-on-failure",
      "--output-log", str(evidence / "ctest.log"), "--output-junit", str(junit)], check=False)
   cases = ET.parse(junit).findall(".//testcase") if junit.is_file() else []
   plan.update({"elapsedSeconds": round(time.monotonic() - started, 3), "ctestExit": result.returncode,
                "executed": len(cases), "testSeconds": {case.attrib["name"]: float(case.attrib["time"]) for case in cases},
                "skipped": sum(case.find("skipped") is not None for case in cases),
                "failed": sum(case.find("failure") is not None or case.find("error") is not None for case in cases)})
   report.write_bytes((json.dumps(plan, indent=2) + "\n").encode("utf-8"))
   if result.returncode or len(cases) != len(selected) or {case.attrib["name"] for case in cases} != selected or plan["skipped"] or plan["failed"]:
      raise SystemExit("Offline tier did not complete as planned. See selection.json and CTest evidence.")


if __name__ == "__main__":
   main()

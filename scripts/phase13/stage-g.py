#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run a pinned, offline Phase 1.3 Stage G checkpoint."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COUNTS = {"linux": 32, "windows": 34}
STAGES = {"linux": (27, 28, 29, 33), "windows": (30, 31, 32, 33)}
OPERATIONS = ("build", "regression", "gui", "summary")


def require(condition, message):
   if not condition:
      raise RuntimeError(message)


def git(*args):
   return subprocess.check_output(["git", *args], cwd=ROOT, encoding="utf-8")


def clean_revision():
   require(not git("status", "--porcelain", "--untracked-files=all"), "Use a clean checkout of the approved Stage G commit.")
   return git("rev-parse", "HEAD").strip()


def hash_file(path):
   require(path.is_file() and not path.is_symlink(), f"Missing or unsafe evidence file: {path}")
   digest = hashlib.sha256()
   with path.open("rb") as stream:
      for block in iter(lambda: stream.read(128 * 1024), b""):
         digest.update(block)
   return digest.hexdigest()


def save(path, record):
   with path.open("x", encoding="utf-8", newline="\n") as stream:
      json.dump(record, stream, indent=2)
      stream.write("\n")


def load(path):
   require(path.is_file() and not path.is_symlink(), f"Missing stage evidence: {path}")
   return json.loads(path.read_text(encoding="utf-8"))


def execute(command, *, log=None, environment=None):
   options = {"cwd": ROOT, "check": True, "env": environment}
   if log is None:
      subprocess.run(command, **options)
   else:
      with log.open("xb") as stream:
         subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, **options)


def verify_regression(evidence, platform, revision):
   plan = load(evidence / "selection.json")
   reviewed = runpy.run_path(str(HERE / "check-stage-c-inventory.py"))
   expected = reviewed["OFFLINE_SUITES"] | {"DailyWorkTests"}
   if platform == "linux":
      expected -= {"Phase12BackupAclPolicyTests", "Phase12RestoreAclTests"}
   require(plan["platform"] == platform and plan["sourceRevision"] == revision and plan["tier"] == "full"
           and set(plan["selected"]) == expected and len(plan["selected"]) == COUNTS[platform]
           and plan["executed"] == COUNTS[platform] and not plan["deferred"]
           and plan["ctestExit"] == plan["failed"] == plan["skipped"] == 0,
           "Full offline regression evidence differs from the approved inventory or did not pass.")
   return plan


def main(stage, platform):
   require(platform in STAGES and stage in STAGES[platform], "Unsupported Stage G checkpoint.")
   require((platform == "windows" and sys.platform == "win32" and os.environ.get("MSYSTEM") == "UCRT64")
           or (platform == "linux" and sys.platform == "linux" and not os.environ.get("MSYSTEM")),
           "Run in the designated native environment.")
   operation = OPERATIONS[STAGES[platform].index(stage)]
   base = ROOT / f"build-phase13-stage-g-{platform}"
   build = base / "build"
   evidence = base / "evidence" / operation
   print(f"Stage {stage}: {operation}. Evidence directory: {evidence}", flush=True)
   revision = clean_revision()
   env = {key: value for key, value in os.environ.items()
          if not key.upper().startswith(("TASKCOMPASS_", "MYSQL_", "MARIADB_"))}
   names = ("TaskCompass", "OrganizationDesktopTests", "TaskCompassMigrate")
   if platform == "windows":
      names = tuple(name + ".exe" for name in names)
   if operation == "build":
      base.mkdir()
      evidence.mkdir(parents=True)
      execute(["cmake", "-S", ROOT, "-B", build, "-G", "Ninja",
               "-DCMAKE_BUILD_TYPE=Debug", "-DBUILD_TESTING=ON"], log=evidence / "configure.log", environment=env)
      execute(["cmake", "--build", build, "--parallel", "2"], log=evidence / "build.log", environment=env)
      execute(["bash", ROOT / "scripts/environment-report.sh", "--build-dir", build, "--output-dir", evidence,
               "--context", f"phase13-stage-g-{platform}"], environment=env | {"TASKCOMPASS_REPORT_PYTHON": sys.executable})
      require(clean_revision() == revision, "Checkout changed during build.")
      save(evidence / "complete.json", {"revision": revision, "platform": platform,
                                      "binaries": {name: hash_file(build / name) for name in names}})
      return
   require(not base.is_symlink() and not build.is_symlink(), "Unexpected Stage G run location.")
   stamp = load(base / "evidence/build/complete.json")
   require(stamp == {"revision": revision, "platform": platform,
                     "binaries": {name: hash_file(build / name) for name in names}},
           "The reviewed revision or the build binaries changed.")
   if operation == "regression":
      evidence.mkdir()
      execute([sys.executable, HERE / "run-stage-e-offline.py", "--platform", platform,
               "--tier", "full", "--build-dir", build, "--evidence-dir", evidence], environment=env)
      verify_regression(evidence, platform, revision)
      require(clean_revision() == revision, "Checkout changed during regression.")
      save(evidence / "complete.json", {"revision": revision, "reportSha256": hash_file(evidence / "selection.json")})
      return
   regression = base / "evidence/regression"
   expected_regression = {"revision": revision, "reportSha256": hash_file(regression / "selection.json")}
   require(load(regression / "complete.json") == expected_regression, "Regression completion evidence differs.")
   plan = verify_regression(regression, platform, revision)
   if operation == "gui":
      evidence.mkdir()
      print("Perform G-01 through G-04 in Phase1.3.md, then close the memory-only fixture.", flush=True)
      env.pop("QT_QPA_PLATFORM", None)
      execute([build / names[1], "--manual-daily-tasks"], log=evidence / "fixture.log", environment=env)
      require(clean_revision() == revision, "Checkout changed during the GUI session.")
      save(evidence / "session.json", {"revision": revision, "result": "fixture exited successfully",
                                      "operatorCheckpointResults": "reported separately"})
      return
   gui = base / "evidence/gui"
   require(load(gui / "session.json")["revision"] == revision, "GUI session revision differs.")
   evidence.mkdir()
   paths = ("build/complete.json", "regression/selection.json", "regression/ctest-inventory.json",
            "regression/ctest.xml", "regression/ctest.log", "gui/session.json", "gui/fixture.log")
   save(evidence / "summary.json", {"revision": revision, "platform": platform,
                                    "offlineRegression": plan, "gui": load(gui / "session.json"),
                                    "sha256": {path: hash_file(base / "evidence" / path) for path in paths}})


if __name__ == "__main__":
   try:
      stage = int(sys.argv[1])
      main(stage, sys.argv[2])
      print(f"Stage {stage} PASS.", flush=True)
   except (OSError, RuntimeError, ValueError, KeyError, subprocess.CalledProcessError) as error:
      print(f"Stage G FAIL: {error}. Preserve the evidence and stop.", file=sys.stderr)
      sys.exit(1)

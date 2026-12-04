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
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COUNTS = {"linux": 32, "windows": 34}
STAGES = {"linux": (27, 28, 29, 33), "windows": (30, 31, 32, 33)}
OPERATIONS = ("build", "regression", "gui", "summary")
LINUX_BUILD_REVISION = "e9937049cfbbb1795aca1db2c14ebca1eddee574"
PASSWORD_TEST_REVISION = "8b10916b1a2dbd658252c9879b456f11106e42c2"
PASSWORD_TEST = "Phase12ValidationScripts"
REGRESSION_FILES = ("selection.json", "ctest-inventory.json", "ctest.xml", "ctest.log")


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


def reviewed_tests(platform):
   reviewed = runpy.run_path(str(HERE / "check-stage-c-inventory.py"))
   expected = reviewed["OFFLINE_SUITES"] | {"DailyWorkTests"}
   if platform == "linux":
      expected -= {"Phase12BackupAclPolicyTests", "Phase12RestoreAclTests"}
   return expected


def verify_regression(evidence, platform, revision):
   plan = load(evidence / "selection.json")
   expected = reviewed_tests(platform)
   require(plan["platform"] == platform and plan["sourceRevision"] == revision and plan["tier"] == "full"
           and set(plan["selected"]) == expected and len(plan["selected"]) == COUNTS[platform]
           and plan["executed"] == COUNTS[platform] and not plan["deferred"]
           and plan["ctestExit"] == plan["failed"] == plan["skipped"] == 0,
           "Full offline regression evidence differs from the approved inventory or did not pass.")
   return plan


def junit_outcomes(path):
   hash_file(path)
   cases = ET.parse(path).findall(".//testcase")
   outcomes = {}
   for case in cases:
      name = case.attrib["name"]
      require(name not in outcomes, f"Duplicate CTest outcome: {name}")
      require(case.find("skipped") is None, f"Skipped CTest outcome: {name}")
      outcomes[name] = {"seconds": float(case.attrib["time"]),
                        "passed": case.find("failure") is None and case.find("error") is None}
   return outcomes


def linux_transition(base, revision, rerun, env):
   git("merge-base", "--is-ancestor", LINUX_BUILD_REVISION, PASSWORD_TEST_REVISION)
   git("merge-base", "--is-ancestor", PASSWORD_TEST_REVISION, revision)
   reviewed = set(git("diff", "--name-only", LINUX_BUILD_REVISION, PASSWORD_TEST_REVISION).splitlines())
   require(reviewed == {"docs/milestones/Phase1.3.md", "tests/Phase12ValidationScripts.test.sh"},
           "Unexpected change in the approved test correction.")
   later = set(git("diff", "--name-only", PASSWORD_TEST_REVISION, revision).splitlines())
   require(later <= {"docs/milestones/Phase1.3.md", "scripts/phase13/stage-g.py", "scripts/phase13/stage-g.sh"},
           "Successor changes extend beyond documentation and Stage G launchers.")
   original = base / "evidence/regression"
   recovery = base / "evidence/regression-transition"
   files = {f"regression/{name}": hash_file(original / name) for name in REGRESSION_FILES}
   plan = load(original / "selection.json")
   expected = reviewed_tests("linux")
   outcomes = junit_outcomes(original / "ctest.xml")
   require(plan["sourceRevision"] == LINUX_BUILD_REVISION and plan["platform"] == "linux"
           and plan["tier"] == "full" and sorted(plan["selected"]) == sorted(expected)
           and plan["executed"] == len(expected) and not plan["deferred"]
           and plan["ctestExit"] != 0 and plan["failed"] == 1 and plan["skipped"] == 0
           and outcomes.keys() == expected
           and {name for name, result in outcomes.items() if not result["passed"]} == {PASSWORD_TEST},
           "Original evidence does not show exactly the approved failure.")
   inventory = load(original / "ctest-inventory.json")
   runner = runpy.run_path(str(HERE / "run-stage-e-offline.py"))
   reviewed_inventory = runpy.run_path(str(HERE / "check-stage-c-inventory.py"))
   runner["check_inventory"](inventory["tests"], expected, reviewed_inventory["LIVE_EXECUTABLES"])
   argv = next(test["command"] for test in inventory["tests"] if test["name"] == PASSWORD_TEST)
   require(len(argv) == 2 and Path(argv[0]).resolve() == Path("/usr/bin/bash").resolve()
           and Path(argv[1]).resolve() == ROOT / "tests/Phase12ValidationScripts.test.sh",
           "Unexpected command in the original fake-client test inventory.")
   if rerun:
      print(f"Stage 28 transition evidence directory: {recovery}", flush=True)
      recovery.mkdir()
      execute(["ctest", "--test-dir", base / "build", "--show-only=json-v1"],
              log=recovery / "ctest-inventory.json", environment=env)
      require(load(recovery / "ctest-inventory.json") == inventory,
              "Current CTest inventory differs from the original reviewed inventory.")
      execute(["ctest", "--test-dir", base / "build", "-R", f"^{PASSWORD_TEST}$",
               "--output-on-failure", "--output-junit", recovery / "ctest.xml"],
              log=recovery / "ctest.log", environment=env)
      require(clean_revision() == revision, "Checkout changed during the targeted run.")
   corrected = junit_outcomes(recovery / "ctest.xml")
   require(corrected.keys() == {PASSWORD_TEST} and corrected[PASSWORD_TEST]["passed"],
           "Targeted CTest evidence did not pass exactly the corrected test.")
   files.update({f"regression-transition/{name}": hash_file(recovery / name)
                 for name in ("ctest-inventory.json", "ctest.xml", "ctest.log")})
   require(load(recovery / "ctest-inventory.json") == inventory, "Transition inventory differs.")
   record = {"revision": revision, "buildRevision": LINUX_BUILD_REVISION,
             "testCorrectionRevision": PASSWORD_TEST_REVISION, "mode": "combined",
             "combinedPassed": len(expected),
             "originalRun": {"passed": 31, "failed": 1, "seconds": plan["elapsedSeconds"]},
             "targetedRun": {"test": PASSWORD_TEST, **corrected[PASSWORD_TEST]},
             "outcomes": {name: {**result, "revision": LINUX_BUILD_REVISION}
                          for name, result in outcomes.items()},
             "sha256": files}
   record["outcomes"][PASSWORD_TEST] = {**corrected[PASSWORD_TEST], "revision": revision}
   if rerun:
      save(recovery / "complete.json", record)
      print(f"Linux combined regression: {len(expected)}/{len(expected)} passing "
            "(31 retained from the original run, 1 corrected targeted PASS).", flush=True)
   else:
      require(load(recovery / "complete.json") == record, "Combined regression evidence differs.")
   return record


def main(stage, platform, resume=False):
   require(platform in STAGES and stage in STAGES[platform], "Unsupported Stage G checkpoint.")
   require((platform == "windows" and sys.platform == "win32" and os.environ.get("MSYSTEM") == "UCRT64")
           or (platform == "linux" and sys.platform == "linux" and not os.environ.get("MSYSTEM")),
           "Run in the designated native environment.")
   operation = OPERATIONS[STAGES[platform].index(stage)]
   require(not resume or (stage == 28 and platform == "linux"), "Resume is specific to Linux Stage 28.")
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
   transition = platform == "linux" and stamp["revision"] == LINUX_BUILD_REVISION and revision != LINUX_BUILD_REVISION
   require(stamp == {"revision": LINUX_BUILD_REVISION if transition else revision, "platform": platform,
                     "binaries": {name: hash_file(build / name) for name in names}},
           "The reviewed revision or the build binaries changed.")
   if resume:
      require(transition, "No eligible Linux build revision transition.")
      linux_transition(base, revision, True, env)
      return
   require(not transition or operation != "regression", "Use --resume for the reviewed Linux transition.")
   if operation == "regression":
      evidence.mkdir()
      execute([sys.executable, HERE / "run-stage-e-offline.py", "--platform", platform,
               "--tier", "full", "--build-dir", build, "--evidence-dir", evidence], environment=env)
      verify_regression(evidence, platform, revision)
      require(clean_revision() == revision, "Checkout changed during regression.")
      save(evidence / "complete.json", {"revision": revision, "reportSha256": hash_file(evidence / "selection.json")})
      return
   regression = base / "evidence/regression"
   if transition:
      plan = linux_transition(base, revision, False, env)
   else:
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
   if transition:
      paths += ("regression-transition/complete.json", "regression-transition/ctest.xml",
                "regression-transition/ctest.log", "regression-transition/ctest-inventory.json")
   save(evidence / "summary.json", {"revision": revision, "platform": platform,
                                    "offlineRegression": plan, "gui": load(gui / "session.json"),
                                    "sha256": {path: hash_file(base / "evidence" / path) for path in paths}})


if __name__ == "__main__":
   try:
      stage = int(sys.argv[1])
      require(sys.argv[3:] in ([], ["--resume"]), "Unsupported Stage G option.")
      main(stage, sys.argv[2], sys.argv[3:] == ["--resume"])
      print(f"Stage {stage} PASS.", flush=True)
   except (OSError, RuntimeError, ValueError, KeyError, ET.ParseError, subprocess.CalledProcessError) as error:
      print(f"Stage G FAIL: {error}. Preserve the evidence and stop.", file=sys.stderr)
      sys.exit(1)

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
WINDOWS_BUILD_REVISION = "98b3692fc5f17311f23b51a2f988451b3bde4c67"
WINDOWS_PATH_TESTS = {
   "Phase12RestoreScripts", "Phase12Schema2BackupScripts", "Phase12GuiAcceptanceScripts",
   "Phase12ReviewedCompletionScripts", "Phase12UpgradeInspectionScripts",
   "Phase12DevelopmentUpgradeScripts", "Phase12RuntimeRehearsalScripts",
   "Phase12MigrationRehearsalScripts",
}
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


def verify_linux_revision(revision):
   git("merge-base", "--is-ancestor", LINUX_BUILD_REVISION, PASSWORD_TEST_REVISION)
   git("merge-base", "--is-ancestor", PASSWORD_TEST_REVISION, revision)
   reviewed = set(git("diff", "--name-only", LINUX_BUILD_REVISION, PASSWORD_TEST_REVISION).splitlines())
   require(reviewed == {"docs/milestones/Phase1.3.md", "tests/Phase12ValidationScripts.test.sh"},
           "Unexpected change in the approved test correction.")
   later = set(git("diff", "--name-only", PASSWORD_TEST_REVISION, revision).splitlines())
   require(later <= {"docs/milestones/Phase1.3.md", "scripts/phase13/stage-g.py", "scripts/phase13/stage-g.sh"},
           "Successor changes extend beyond documentation and Stage G launchers.")


def transition_regression(base, platform, revision, rerun, env):
   linux = platform == "linux"
   build_revision = LINUX_BUILD_REVISION if linux else WINDOWS_BUILD_REVISION
   failures = {PASSWORD_TEST} if linux else WINDOWS_PATH_TESTS
   if linux:
      verify_linux_revision(revision)
   else:
      git("merge-base", "--is-ancestor", build_revision, revision)
      changed = set(git("diff", "--name-only", build_revision, revision).splitlines())
      require({"scripts/phase13/stage-g.py", "scripts/phase13/stage-g.sh"} <= changed
              <= {"docs/milestones/Phase1.3.md", "scripts/phase13/stage-g.py",
                  "scripts/phase13/stage-g.sh", "tests/Phase13StageGMocks.py"},
              "Windows successor changes are outside the reviewed launcher correction.")
   original = base / "evidence/regression"
   recovery = base / "evidence/regression-transition"
   files = {f"regression/{name}": hash_file(original / name) for name in REGRESSION_FILES}
   plan = load(original / "selection.json")
   expected = reviewed_tests(platform)
   outcomes = junit_outcomes(original / "ctest.xml")
   require(plan["sourceRevision"] == build_revision and plan["platform"] == platform
           and plan["tier"] == "full" and sorted(plan["selected"]) == sorted(expected)
           and plan["executed"] == len(expected) and not plan["deferred"]
           and plan["ctestExit"] != 0 and plan["failed"] == len(failures) and plan["skipped"] == 0
           and outcomes.keys() == expected
           and {name for name, result in outcomes.items() if not result["passed"]} == failures,
           "Original evidence does not show exactly the approved failure.")
   inventory = load(original / "ctest-inventory.json")
   runner = runpy.run_path(str(HERE / "run-stage-e-offline.py"))
   reviewed_inventory = runpy.run_path(str(HERE / "check-stage-c-inventory.py"))
   runner["check_inventory"](inventory["tests"], expected, reviewed_inventory["LIVE_EXECUTABLES"])
   for entry in inventory["tests"]:
      if entry["name"] not in failures:
         continue
      argv = entry["command"]
      require(len(argv) == 2 and Path(argv[0]).stem.lower() == "bash"
              and Path(argv[1]).resolve() == ROOT / "tests" / f'{entry["name"]}.test.sh',
              f'Unexpected fake-client test command for {entry["name"]}.')
   if not linux:
      output = (original / "ctest.log").read_text(encoding="utf-8")
      require("FileNotFoundError" in output and "preflight.sql" in output,
              "Original Windows failure does not show the reviewed preflight path error.")
   if rerun:
      print(f"Stage {28 if linux else 31} transition evidence directory: {recovery}", flush=True)
      recovery.mkdir()
      execute(["ctest", "--test-dir", base / "build", "--show-only=json-v1"],
              log=recovery / "ctest-inventory.json", environment=env)
      require(load(recovery / "ctest-inventory.json") == inventory,
              "Current CTest inventory differs from the original reviewed inventory.")
      pattern = "^(" + "|".join(sorted(failures)) + ")$"
      print(f"Rerunning {len(failures)} failed offline tests. Progress is written to {recovery / 'ctest.log'}.",
            flush=True)
      execute(["ctest", "--test-dir", base / "build", "-R", pattern,
               "--output-on-failure", "--output-junit", recovery / "ctest.xml"],
              log=recovery / "ctest.log", environment=env)
      require(clean_revision() == revision, "Checkout changed during the targeted run.")
   corrected = junit_outcomes(recovery / "ctest.xml")
   require(corrected.keys() == failures and all(result["passed"] for result in corrected.values()),
           "Targeted CTest evidence did not pass exactly the expected tests.")
   files.update({f"regression-transition/{name}": hash_file(recovery / name)
                 for name in ("ctest-inventory.json", "ctest.xml", "ctest.log")})
   require(load(recovery / "ctest-inventory.json") == inventory, "Transition inventory differs.")
   retained = len(expected) - len(failures)
   record = {"revision": revision, "buildRevision": build_revision, "mode": "combined",
             "combinedPassed": len(expected),
             "originalRun": {"passed": retained, "failed": len(failures), "seconds": plan["elapsedSeconds"]},
             "outcomes": {name: {**result, "revision": build_revision}
                          for name, result in outcomes.items()},
             "sha256": files}
   if linux:
      record["testCorrectionRevision"] = PASSWORD_TEST_REVISION
      record["targetedRun"] = {"test": PASSWORD_TEST, **corrected[PASSWORD_TEST]}
   else:
      record["targetedRun"] = corrected
   record["outcomes"].update({name: {**result, "revision": revision} for name, result in corrected.items()})
   if rerun:
      save(recovery / "complete.json", record)
      print(f"{platform.title()} combined regression: {len(expected)}/{len(expected)} passing "
            f"({retained} retained from the original run, {len(failures)} targeted PASS).", flush=True)
   else:
      require(load(recovery / "complete.json") == record, "Combined regression evidence differs.")
   return record


def main(stage, platform, resume=False):
   require(platform in STAGES and stage in STAGES[platform], "Unsupported Stage G checkpoint.")
   require((platform == "windows" and sys.platform == "win32" and os.environ.get("MSYSTEM") == "UCRT64")
           or (platform == "linux" and sys.platform == "linux" and not os.environ.get("MSYSTEM")),
           "Run in the designated native environment.")
   operation = OPERATIONS[STAGES[platform].index(stage)]
   require(not resume or stage in (28, 31), "Resume is specific to Stages 28 and 31.")
   base = ROOT / f"build-phase13-stage-g-{platform}"
   build = base / "build"
   evidence = base / "evidence" / operation
   print(f"Stage {stage}: {operation}. Evidence directory: {evidence}", flush=True)
   revision = clean_revision()
   env = {key: value for key, value in os.environ.items()
          if not key.upper().startswith(("TASKCOMPASS_", "MYSQL_", "MARIADB_"))
          and key.upper() not in {"MSYS2_ARG_CONV_EXCL", "MSYS2_ENV_CONV_EXCL"}}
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
   build_revision = LINUX_BUILD_REVISION if platform == "linux" else WINDOWS_BUILD_REVISION
   transition = stamp["revision"] == build_revision and revision != build_revision
   require(stamp == {"revision": build_revision if transition else revision, "platform": platform,
                     "binaries": {name: hash_file(build / name) for name in names}},
           "The reviewed revision or the build binaries changed.")
   if resume:
      require(transition, "No eligible Stage G build revision transition.")
      transition_regression(base, platform, revision, True, env)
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
      plan = transition_regression(base, platform, revision, False, env)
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

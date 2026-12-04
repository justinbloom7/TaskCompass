#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise Stage G guards without launching builds, CTest, a GUI or MariaDB."""
import importlib.util
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1] / "scripts/phase13"
SPEC = importlib.util.spec_from_file_location("stage_g", HERE / "stage-g.py")
stageG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(stageG)


class StageGTests(unittest.TestCase):
   def testWindowsResume(self):
      with tempfile.TemporaryDirectory(prefix="stage g path ") as directory:
         root = Path(directory)
         base = root / "build-phase13-stage-g-windows"
         build = base / "build"
         build.mkdir(parents=True)
         original = base / "evidence/regression"
         original.mkdir(parents=True)
         binaries = {}
         for name in ("TaskCompass.exe", "OrganizationDesktopTests.exe", "TaskCompassMigrate.exe"):
            (build / name).write_bytes(b"built")
            binaries[name] = stageG.hash_file(build / name)
         stamp = base / "evidence/build/complete.json"
         stamp.parent.mkdir()
         stageG.save(stamp, {"revision": stageG.WINDOWS_BUILD_REVISION, "platform": "windows",
                             "binaries": binaries})
         inventory = {"tests": [{"name": name, "command": [str(root / "bash.exe"),
                       str(root / "tests" / (name + ".test.sh"))]}
                      for name in sorted(stageG.reviewed_tests("windows"))]}
         stageG.save(original / "ctest-inventory.json", inventory)
         stageG.save(original / "selection.json", {"platform": "windows", "tier": "full",
                     "sourceRevision": stageG.WINDOWS_BUILD_REVISION,
                     "selected": [test["name"] for test in inventory["tests"]], "deferred": [],
                     "executed": 34, "ctestExit": 8, "failed": 8, "skipped": 0, "elapsedSeconds": 96.44})
         (original / "ctest.log").write_bytes(b"FileNotFoundError: preflight.sql\n")

         def writeResults(path, names, failed=()):
            rows = [f'<testcase name="{name}" time="1">' +
                    ("<failure/>" if name in failed else "") + "</testcase>" for name in sorted(names)]
            path.write_bytes(("<testsuite>" + "".join(rows) + "</testsuite>").encode("utf-8"))

         writeResults(original / "ctest.xml", stageG.reviewed_tests("windows"), stageG.WINDOWS_PATH_TESTS)
         originalHash = stageG.hash_file(original / "ctest.xml")

         def fakeExecute(command, *, log, environment):
            self.assertNotIn("MSYS2_ARG_CONV_EXCL", environment)
            self.assertNotIn("MSYS2_ENV_CONV_EXCL", environment)
            if command[-1] == "--show-only=json-v1":
               stageG.save(log, inventory)
            elif command[-1] == "--manual-daily-tasks":
               log.write_bytes(b"fixture exit")
            else:
               self.assertEqual(set(command[command.index("-R") + 1][2:-2].split("|")),
                                stageG.WINDOWS_PATH_TESTS)
               writeResults(command[-1], stageG.WINDOWS_PATH_TESTS)
               log.write_bytes(b"targeted PASS")

         changed = "scripts/phase13/stage-g.py\nscripts/phase13/stage-g.sh\n"
         with patch.object(stageG, "ROOT", root), patch.object(sys, "platform", "win32"), \
              patch.dict(stageG.os.environ, {"MSYSTEM": "UCRT64", "MSYS2_ARG_CONV_EXCL": "*",
                                              "MSYS2_ENV_CONV_EXCL": "*"}), \
              patch.object(stageG, "clean_revision", return_value="successor"), \
              patch.object(stageG, "git", return_value=changed), \
              patch.object(stageG, "execute", side_effect=fakeExecute):
            stageG.main(31, "windows", resume=True)
            stageG.main(32, "windows")
            stageG.main(33, "windows")
         summary = stageG.load(base / "evidence/summary/summary.json")["offlineRegression"]
         self.assertEqual(summary["mode"], "combined")
         self.assertEqual(summary["originalRun"]["passed"], 26)
         self.assertEqual(summary["combinedPassed"], 34)
         self.assertEqual(stageG.hash_file(original / "ctest.xml"), originalHash)

   def testPinnedSequence(self):
      for platform, native, msystem in (("linux", "linux", ""), ("windows", "win32", "UCRT64")):
         with self.subTest(platform=platform), tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            base = root / f"build-phase13-stage-g-{platform}"
            evidence = base / "evidence"
            stages = stageG.STAGES[platform]
            suffix = ".exe" if platform == "windows" else ""
            names = [name + suffix for name in ("TaskCompass", "OrganizationDesktopTests", "TaskCompassMigrate")]
            expected = runpy.run_path(str(HERE / "check-stage-c-inventory.py"))["OFFLINE_SUITES"] | {"DailyWorkTests"}
            if platform == "linux":
               expected -= {"Phase12BackupAclPolicyTests", "Phase12RestoreAclTests"}

            def fakeExecute(command, *, log=None, environment=None):
               if command[:2] == ["cmake", "--build"]:
                  build = base / "build"
                  build.mkdir()
                  for name in names:
                     (build / name).write_bytes(b"built")
               elif HERE / "run-stage-e-offline.py" in command:
                  regression = evidence / "regression"
                  stageG.save(regression / "selection.json", {
                     "platform": platform, "sourceRevision": "pinned", "tier": "full",
                     "selected": sorted(expected), "executed": len(expected), "deferred": [],
                     "ctestExit": 0, "failed": 0, "skipped": 0})
                  for name in ("ctest-inventory.json", "ctest.xml", "ctest.log"):
                     (regression / name).write_bytes(b"offline evidence")
               elif command[-1] == "--manual-daily-tasks":
                  log.write_bytes(b"fixture exited")

            with patch.object(stageG, "ROOT", root), patch.object(sys, "platform", native), \
                 patch.dict(stageG.os.environ, {"MSYSTEM": msystem}), \
                 patch.object(stageG, "clean_revision", return_value="pinned") as revision, \
                 patch.object(stageG, "execute", side_effect=fakeExecute) as execute:
               with self.assertRaisesRegex(RuntimeError, "Missing stage evidence"):
                  stageG.main(stages[1], platform)
               execute.assert_not_called()
               stageG.main(stages[0], platform)
               revision.return_value = "changed"
               with self.assertRaisesRegex(RuntimeError, "revision or the build binaries changed"):
                  stageG.main(stages[1], platform)
               revision.return_value = "pinned"
               stageG.main(stages[1], platform)
               with self.assertRaises(FileExistsError):
                  stageG.main(stages[1], platform)
               stageG.main(stages[2], platform)
               stageG.main(stages[3], platform)
               summary = stageG.load(evidence / "summary/summary.json")
               self.assertEqual(summary["offlineRegression"]["executed"], stageG.COUNTS[platform])
               self.assertEqual(summary["gui"]["operatorCheckpointResults"], "reported separately")


if __name__ == "__main__":
   unittest.main()

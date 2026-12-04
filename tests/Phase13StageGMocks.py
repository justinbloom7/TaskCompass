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

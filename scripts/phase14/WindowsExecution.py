#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Checkpointed native Windows Stage C automation for MSYS2 UCRT64."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import threading
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BASE = REPO / "build-phase14-native-windows"
VAULT_PATH = BASE / "credential-vault.dpapi"
STATE_PATH = BASE / "results.json"
LINUX_PIN = "89f958e31f19472ad9cd37fe5ec89fb4d0a4b178"
LEGACY_PIN = "228fb37ca2cca22bddaa16610185930e491e7581"
MIGRATION_004_PATH = "migrations/mariadb/004_AllocationsAndPreferences.sql"
STAGE_READINESS_SOURCE_MISMATCH = \
   "Checkout changed after the reviewed native build; preserve evidence and stop."
STAGE03_MISSING_BASELINE_ERROR = \
   "003 requires an isolated fixture and the reviewed dataset and baseline fingerprint."
STAGE04_LISTENER_FAILURE = \
   "The listener is not the expected fixture-owned loopback endpoint."
STAGE05_MISSING_STAGE04_SEAL = "Missing fixture evidence:"
STAGE05_DDL_GATE_FAILURE = "ddl-gate-probe-34144-duplicate-scheduled: expected SQL errors (1062,), received [b'1452']"
MARIADB_CLIENT_WARNING = (b"WARNING: option --ssl-verify-server-cert is disabled, because of an "
                         b"insecure passwordless login.")
STAGE05_SCHEMA3_TABLES = frozenset({
   "SchemaMigration", "Dataset", "Task", "CommandRecord", "LocalChange", "MigrationAttempt",
   "Pillar", "Project", "Objective", "Context", "TaskContext", "WorkEntry",
})
STAGE05_PARTIAL_DDL_TABLES = STAGE05_SCHEMA3_TABLES | frozenset({
   "Allocation", "DatasetPlanning", "ApplicationUser", "UserPreference",
})
APPROVED_SOURCE_CHANGES = frozenset({
   "AGENTS.md", "docs/milestones/Phase1.4.md", "docs/phase1.4/NativeRehearsal.md",
   "scripts/phase13/DatabaseReadiness.py",
   "scripts/phase13/linux-db-validation.py", "scripts/phase13/windows-db-guard.ps1",
   "scripts/phase13/windows-db-validation.py",
   "scripts/phase14/ProvisionFixture.py", "scripts/phase14/WindowsExecution.py",
   "scripts/phase14/Schema4ProbePlan.py",
   "scripts/phase14/WindowsSecretVault.py", "scripts/phase14/windows-execution.sh",
   "scripts/phase14/01-windows-build.sh", "scripts/phase14/02-windows-provision.sh",
   "scripts/phase14/03-windows-schema3.sh", "scripts/phase14/04-windows-backup-restore.sh",
   "scripts/phase14/05-windows-migrate.sh", "scripts/phase14/06-windows-compatibility.sh",
   "scripts/phase14/07-windows-constraints.sh", "scripts/phase14/08-windows-recovery.sh",
   "scripts/phase14/diagnose-windows-grants.sh", "scripts/phase14/recover-windows-stage02.sh",
   "scripts/phase14/recover-windows-stage06.sh",
   "tests/Phase13WindowsValidationMocks.py", "tests/Phase14RehearsalChecks.py",
   "tests/Phase14WindowsPackageTests.py", "tests/DatabaseReadinessTests.py",
})
READER = "taskcompass_phase14_read"
WRITER = "taskcompass_phase14_migrate"
LEGACY_USER = "taskcompass_phase13_test"
LEGACY_APP = "taskcompass_phase13_app"
SCHEMA = "taskcompass_phase14_test"
LEGACY_SCHEMA = "taskcompass_phase13_test"
PORTS = tuple(range(34140, 34155))
ZONE = "America/Denver"
EVALUATION_MS = "1713736800000"
STRICT_MODE = "STRICT_ALL_TABLES,NO_ZERO_DATE,NO_ZERO_IN_DATE,NO_ENGINE_SUBSTITUTION"
WINDOWS_FIXTURE_BOOTSTRAP_SQL = (
   "REVOKE ALL PRIVILEGES ON `test`.* FROM PUBLIC;\n"
   "REVOKE ALL PRIVILEGES ON `test\\_%`.* FROM PUBLIC;\n"
   "DROP DATABASE IF EXISTS `test`;\n")
GRANTS = {WRITER: "SELECT, CREATE, ALTER, INDEX, DROP, INSERT, UPDATE", READER: "SELECT",
          LEGACY_USER: "SELECT, CREATE, INSERT", LEGACY_APP: "SELECT"}
FOCUSED_CASES = ("duplicate-scheduled", "duplicate-unallocated", "duplicate-context-scheduled",
                 "different-contexts", "sentinel", "history-exclusion", "tombstone-exclusion",
                 "preference-overlap", "preference-duplicate", "preference-duplicate-dataset",
                 "preference-duplicate-application")
FAULTS = {34145: (-3, 3), 34146: (17, 10), 34147: (11, 11), 34148: (12, 12),
          34149: (-10, 12), 34150: (15, 14), 34151: (16, 14)}
STAGE08_PARTIAL_SCHEMA_REFUSAL = b"Uninitialized, partial, or unexpected schema"
STAGES = {
   1: ("Build and prerequisites", ()),
   2: ("Isolated fixture provisioning", (1,)),
   3: ("Schema 3 preparation", (2,)),
   4: ("Backup and independent restoration", (3,)),
   5: ("Two-mode DDL gate and migration 004", (4,)),
   6: ("Schema 4 restoration and compatibility", (5,)),
   7: ("Database constraints and reader DDL denial", (6,)),
   8: ("Interruption, recovery, and final summary", (7,)),
}
VERBOSE_MODE = False
VERBOSE_SECRETS = ()


def load(name, path):
   spec = importlib.util.spec_from_file_location(name, path)
   module = importlib.util.module_from_spec(spec)
   spec.loader.exec_module(module)
   return module


def digest(path):
   if path.is_symlink() or not path.is_file():
      raise RuntimeError(f"Missing or unsafe evidence file: {path}")
   value = hashlib.sha256()
   with path.open("rb") as stream:
      for block in iter(lambda: stream.read(1024 * 1024), b""):
         value.update(block)
   return value.hexdigest()


def operator_text(value):
   """Translate legacy numbered-stage wording for new operator output only."""
   value = re.sub(r"\bStages 0([1-8])(?:[–-]0([1-8]))?\b",
                  lambda match: "Steps " + str(int(match.group(1)))
                  + ("–" + str(int(match.group(2))) if match.group(2) else ""), value)
   return re.sub(r"\bStage 0([1-8])\b", lambda match: "Step " + str(int(match.group(1))), value)


def tree_hashes(root):
   if root.is_symlink() or not root.is_dir():
      raise RuntimeError(f"Missing or unsafe preserved fixture root: {root}")
   result = {}
   for path in sorted(root.rglob("*")):
      if path.is_symlink():
         raise RuntimeError(f"Reparse/symbolic entry in preserved fixture; stop: {path}")
      relative = path.relative_to(root).as_posix()
      if path.is_file():
         result[relative] = digest(path)
      elif not path.is_dir():
         raise RuntimeError(f"Unexpected non-file fixture entry; stop: {path}")
   return result


def git_changed_paths(baseRevision, targetRevision=None):
   command = ["git", "diff", "--name-only", baseRevision]
   if targetRevision is not None:
      command.append(targetRevision)
   result = checked_process(command, cwd=REPO, tag="Git source reconciliation")
   return set(result.stdout.decode("utf-8").splitlines())


def shutdown_confirmed(commandReturned, listenerPresent, pidFilePresent, fixtureProcessCount):
   return commandReturned and not listenerPresent and not pidFilePresent and fixtureProcessCount == 0


def shutdown_log_observation(raw):
   lines = raw.decode("utf-8", errors="replace").splitlines()
   return {"lineCount": len(lines),
           "shutdownCompleteMarkerPresent": any("shutdown complete" in line.casefold() for line in lines),
           "lastLine": lines[-1] if lines else ""}


def read_safe_log(path, *, optional=False):
   """Read a log path safely and report the specific filesystem failure."""
   if path.is_symlink():
      raise RuntimeError(f"Log path is a symbolic link: {path}")
   if not path.exists():
      if optional:
         return None
      raise RuntimeError(f"Required launcher log does not exist: {path}")
   if not path.is_file():
      raise RuntimeError(f"Log path is not a regular file: {path}")
   try:
      return path.read_bytes()
   except OSError as error:
      reason = error.strerror or str(error)
      raise RuntimeError(f"Cannot read log {path}: {reason}") from None


def read_optional_safe_log(path):
   """Read auxiliary server.log when present; --console's launcher log is authoritative."""
   return read_safe_log(path, optional=True)


def status_summary(state):
   result = {}
   for number in STAGES:
      status = state.get("stages", {}).get(str(number), {}).get("status", "NOT RUN")
      result[f"{number:02d}"] = "BLOCKED" if status == "RUNNING" else status
   return result


def redact_bytes(value, secrets):
   output = value if isinstance(value, bytes) else str(value).encode("utf-8")
   for secret in secrets:
      if secret:
         encoded = secret if isinstance(secret, bytes) else str(secret).encode("utf-8")
         output = output.replace(encoded, b"<redacted>")
   return output


def output_excerpt(value, limit=4096):
   text = value.decode("utf-8", errors="replace").strip()
   if len(text) > limit:
      text = "...<truncated>...\n" + text[-limit:]
   return text or "<empty>"


def checked_process(args, *, cwd=REPO, env=None, input=None, secrets=(), tag="subprocess", evidence=None):
   try:
      result = subprocess.run(args, cwd=cwd, env=env, input=input,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
   except OSError as error:
      safeArgs = redact_bytes(json.dumps([str(value) for value in args]).encode("utf-8"), secrets)
      raise RuntimeError(f"{tag} could not start: {error}; command "
                         f"{safeArgs.decode('utf-8', errors='replace')}; exit status unavailable.") from None
   stdout = redact_bytes(result.stdout, secrets)
   stderr = redact_bytes(result.stderr, secrets)
   if result.returncode != 0:
      safeArgs = redact_bytes(json.dumps([str(value) for value in args]).encode("utf-8"), secrets)
      evidenceText = ""
      if evidence is not None and evidence.is_dir() and not evidence.is_symlink():
         failureDir = evidence / ("process-failure-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
                                  + f"-{os.getpid()}-{time.time_ns()}")
         failureDir.mkdir(exist_ok=False)
         (failureDir / "stdout.log").write_bytes(stdout)
         (failureDir / "stderr.log").write_bytes(stderr)
         evidenceText = f"; stdout evidence {failureDir / 'stdout.log'}; stderr evidence {failureDir / 'stderr.log'}"
      raise RuntimeError(f"{tag} failed (exit status {result.returncode}); command "
                         f"{safeArgs.decode('utf-8', errors='replace')}{evidenceText}; "
                         f"stdout: {output_excerpt(stdout)}; stderr: {output_excerpt(stderr)}")
   if VERBOSE_MODE:
      safeSecrets = (*VERBOSE_SECRETS, *secrets)
      stdout = redact_bytes(result.stdout, safeSecrets)
      stderr = redact_bytes(result.stderr, safeSecrets)
      if any(value < 9 or 13 < value < 32 for value in stdout):
         stdoutText = f"<binary output: {len(stdout)} bytes>"
      else:
         stdoutText = output_excerpt(stdout, 12000)
      if any(value < 9 or 13 < value < 32 for value in stderr):
         stderrText = f"<binary output: {len(stderr)} bytes>"
      else:
         stderrText = output_excerpt(stderr, 12000)
      print(f"[verbose] {operator_text(tag)} exited 0\nstdout:\n{stdoutText}\nstderr:\n{stderrText}", flush=True)
   return subprocess.CompletedProcess(result.args, result.returncode, stdout, stderr)


def copy_redacted_stream(source, destination, secrets, *, chunkSize=4096):
   encodedSecrets = [value if isinstance(value, bytes) else str(value).encode("utf-8")
                     for value in secrets if value]
   overlap = max((len(value) for value in encodedSecrets), default=1) - 1
   pending = b""
   while True:
      chunk = source.read(chunkSize)
      if not chunk:
         break
      pending += chunk
      flushLength = len(pending) - overlap
      if flushLength > 0:
         earliestBoundary = flushLength
         for start in range(max(0, flushLength - overlap), flushLength):
            if any(pending.startswith(secret, start) for secret in encodedSecrets):
               earliestBoundary = min(earliestBoundary, start)
         flushLength = earliestBoundary
      if flushLength > 0:
         destination.write(redact_bytes(pending[:flushLength], encodedSecrets))
         pending = pending[flushLength:]
   destination.write(redact_bytes(pending, encodedSecrets))
   destination.flush()


def next_status(current, requested, dependencies):
   """Pure status transition used by the runners and offline package tests."""
   status = current.get("status", "NOT RUN")
   if status == "PASS":
      return "PASS"
   if status in {"RUNNING", "FAIL", "BLOCKED"}:
      return "BLOCKED"
   if requested != "RUNNING":
      raise ValueError("A new stage may only transition to RUNNING.")
   return "RUNNING" if all(value == "PASS" for value in dependencies) else "BLOCKED"


def retryable_initial_stage01_failure(record, installation_path):
   reason = str(record.get("reason", "")).replace("\\", "/")
   expected = f"Missing fixture evidence: {installation_path}".replace("\\", "/")
   return record.get("status") == "FAIL" and reason == expected


def stage05_gate_failure_evidence_is_exact(record, failedEvidence):
   """Recognize only the known first-probe FK failure or second-probe warning false negative."""
   if record.get("status") != "FAIL":
      return False
   if failedEvidence.is_symlink() or not failedEvidence.is_dir():
      return False
   reason = str(record.get("reason", ""))
   if STAGE05_DDL_GATE_FAILURE in reason:
      failureKind = "first-probe-fk"
   elif "different-contexts: unexpected exit or SQL result (exit 0, expected MariaDB error 0)." in reason:
      failureKind = "success-probe-warning"
   else:
      return False

   if failureKind == "success-probe-warning":
      outputPath = failedEvidence / "ddl-gate-probe-34144-different-contexts.out"
      errorPath = failedEvidence / "ddl-gate-probe-34144-different-contexts.err"
      if any(path.is_symlink() or not path.is_file() for path in (outputPath, errorPath)):
         return False
      if outputPath.read_bytes().replace(b"\r\n", b"\n") != b"2\n":
         return False
      warning = MARIADB_CLIENT_WARNING
      errorLines = [line for line in errorPath.read_bytes().replace(b"\r\n", b"\n").splitlines() if line]
      if errorLines != [warning]:
         return False
      for case in FOCUSED_CASES[:3]:
         output = failedEvidence / f"ddl-gate-probe-34144-{case}.out"
         error = failedEvidence / f"ddl-gate-probe-34144-{case}.err"
         if any(path.is_symlink() or not path.is_file() for path in (output, error)):
            return False
         errorBytes = error.read_bytes()
         expectedIndex = (b"allocationContextlessOngoing" if case in
                          {"duplicate-scheduled", "duplicate-unallocated"}
                          else b"allocationOngoing")
         normalizedErrors = errorBytes.replace(b"\r\n", b"\n")
         warningLines = [line for line in normalizedErrors.splitlines()
                         if line.startswith((b"WARNING:", b"Warning:", b"Warning (Code "))]
         errorCodes = re.findall(rb"(?m)^ERROR (\d+) \(", normalizedErrors)
         if (output.read_bytes() or errorCodes != [b"1062"] or expectedIndex not in normalizedErrors
             or warningLines != [MARIADB_CLIENT_WARNING]):
            return False
      if any((failedEvidence / f"ddl-gate-probe-34144-{case}.out").exists()
             or (failedEvidence / f"ddl-gate-probe-34144-{case}.err").exists()
             for case in FOCUSED_CASES[4:]):
         return False
      if ((failedEvidence / "ddl-gate-rollback-counts-34144.out").exists()
          or (failedEvidence / "ddl-gate-rollback-counts-34144.err").exists()
          or any((failedEvidence / f"apply-004-{port}.{suffix}").exists()
                 for port in (34140, 34142) for suffix in ("out", "err"))):
         return False
      return all((failedEvidence / f"ddl-gate-34144-{index:02d}.out").is_file()
                 and (failedEvidence / f"ddl-gate-34144-{index:02d}.err").is_file()
                 for index in range(1, 10))

   errorPath = failedEvidence / "ddl-gate-probe-34144-duplicate-scheduled.err"
   outputPath = failedEvidence / "ddl-gate-probe-34144-duplicate-scheduled.out"
   if errorPath.is_symlink() or outputPath.is_symlink() or not errorPath.is_file() or not outputPath.is_file():
      return False
   error = errorPath.read_bytes()
   if outputPath.read_bytes() or b"ERROR 1452" not in error or b"allocationTask" not in error:
      return False
   if any((failedEvidence / f"ddl-gate-probe-34144-{case}.err").exists()
          for case in FOCUSED_CASES[1:]):
      return False
   if any((failedEvidence / f"apply-004-{port}.out").exists() for port in (34140, 34142)):
      return False
   return all((failedEvidence / f"ddl-gate-34144-{index:02d}.out").is_file()
              and (failedEvidence / f"ddl-gate-34144-{index:02d}.err").is_file()
              for index in range(1, 10))


def stage05_gate_tables_match(observed):
   """Compare MariaDB's platform-dependent table-name casing canonically."""
   return {name.casefold() for name in observed} == {
      name.casefold() for name in STAGE05_PARTIAL_DDL_TABLES}


def sql_exit_matches(returncode, stderr, expected):
   """Check one expected MariaDB error, treating a code tuple as alternatives."""
   codes = expected if isinstance(expected, tuple) else (expected,)
   matches = re.findall(rb"(?m)^ERROR (\d+) \(", stderr)
   return returncode == 1 and len(matches) == 1 and matches[0] in {
      str(code).encode("ascii") for code in codes}


def schema_for_port(port):
   return LEGACY_SCHEMA if port == 34153 else SCHEMA


def atomic_json(path, value):
   temporary = path.with_name(path.name + ".new")
   if temporary.exists() or temporary.is_symlink():
      raise RuntimeError(f"Interrupted state update exists; inspect and preserve it: {temporary}")
   with temporary.open("x", encoding="utf-8", newline="\n") as stream:
      json.dump(value, stream, indent=3, sort_keys=True)
      stream.write("\n")
   temporary.replace(path)


class WindowsRehearsal:
   def __init__(self, *, verbose=False):
      self.adapter = None
      self.db = None
      self.review = load("phase14_review", HERE / "ReviewBackup.py")
      self.provision = load("phase14_provision", HERE / "ProvisionFixture.py")
      self.probes = load("phase14_probes", HERE / "Schema4ProbePlan.py")
      self.vaultModule = load("phase14_vault", HERE / "WindowsSecretVault.py")
      self.vault = None
      self.adminPassword = None
      self.fixturePassword = None
      self.binary = BASE / "build" / "TaskCompassMigrate.exe"
      self.legacyBinary = BASE / "legacy-build" / "TaskCompassMigrate.exe"
      self.legacyDesktop = BASE / "legacy-build" / "TaskCompass.exe"
      self.state = None
      self.stage = 0
      self.evidence = None
      self.lockPath = BASE / "active-stage"
      self._rawDbRun = None
      self._rawInstanceStart = None
      self.verbose = verbose

   def require(self, condition, message):
      if not condition:
         raise RuntimeError(message)

   def progress(self, message):
      portMatch = re.search(r"\bPort (\d+):", message)
      if (not self.verbose and self.stage == 2 and portMatch is not None
            and int(portMatch.group(1)) != 34140
            and "still running" not in message):
         return
      timestamp = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
      print(f"[{timestamp}] Stage C, Step {self.stage} — {operator_text(message)}", flush=True)

   def check_platform(self):
      self.require(sys.platform == "win32" and os.environ.get("MSYSTEM") == "UCRT64",
                   "Use native MSYS2 UCRT64 and /ucrt64/bin/python.exe.")
      self.require(os.environ.get("MSYS2_ARG_CONV_EXCL") == "*",
                   "The Step launcher must disable MSYS argument conversion.")

   def record_command(self, args):
      rendered = json.dumps([str(value) for value in args], ensure_ascii=False).encode("utf-8")
      rendered = redact_bytes(rendered, self.secret_values())
      with (BASE / "commands.jsonl").open("a", encoding="utf-8", newline="\n") as stream:
         stream.write(rendered.decode("utf-8") + "\n")

   def secret_values(self):
      return tuple(value for value in (self.adminPassword, self.fixturePassword) if value)

   def capture(self, tag, args, *, env=None, expected=0, contains=None, cwd=REPO):
      self.record_command(args)
      try:
         result = subprocess.run(args, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
      except OSError as error:
         raise RuntimeError(f"{tag} could not start: {error}; evidence directory {self.evidence}; "
                            "exit status unavailable.") from None
      stdout = redact_bytes(result.stdout, self.secret_values())
      stderr = redact_bytes(result.stderr, self.secret_values())
      stdoutPath = self.save(tag + ".out", stdout)
      stderrPath = self.save(tag + ".err", stderr)
      output = stdout + stderr
      if result.returncode != expected or (contains is not None and contains not in output):
         detail = output.decode("utf-8", errors="replace").strip()
         raise RuntimeError(f"{tag} exited {result.returncode}, expected {expected}; stdout evidence "
                            f"{stdoutPath}, stderr evidence {stderrPath}: {detail or '<empty>'}")
      if self.verbose:
         self.progress(f"{tag} exited {result.returncode}; stdout:\n{output_excerpt(stdout, 12000)}\n"
                       f"stderr:\n{output_excerpt(stderr, 12000)}")
      return result

   def save(self, name, value):
      path = self.evidence / name
      path.parent.mkdir(parents=True, exist_ok=True)
      if isinstance(value, str):
         value = value.encode("utf-8")
      with path.open("xb") as stream:
         stream.write(value)
      return path

   def setup_adapter(self, *, initial=False):
      if self.adapter is not None:
         return
      self.adapter = load("phase14_windows_backend", HERE.parent / "phase13" / "windows-db-validation.py")
      self.db = self.adapter.db
      self.adapter.PROGRESS_CALLBACK = self.progress
      self.adapter.VERBOSE = self.verbose
      if BASE.exists():
         self.adapter.COMMAND_RECORDER = self.record_command
         self.adapter.DIAGNOSTIC_ROOT = (self.evidence if self.evidence is not None
                                         and self.evidence.is_dir() else BASE / "evidence")
      self.adapter.OWNER = self.adapter.ps("identity")
      self.require(re.fullmatch(r"S-1(?:-\d+)+", self.adapter.OWNER) is not None,
                   "Could not establish the Windows owner SID.")
      if initial:
         self.adapter.discover()
         return
      installation = self.db.load(BASE / "installation.json")
      for key in ("server", "init", "sql", "dump"):
         path = Path(installation[key]["path"])
         self.require(path.is_absolute() and path.is_file(), f"Recorded MariaDB {key} binary is missing.")
         self.adapter.BINS[key] = path
      self.require(self.adapter.installation_stamp() == installation,
                   "Installed MariaDB executable bytes changed since Stage 01.")
      self.install_backend_log()

   def install_backend_log(self):
      if self._rawDbRun is not None or not BASE.exists():
         return
      self.adapter.COMMAND_RECORDER = self.record_command
      self.adapter.DIAGNOSTIC_ROOT = (self.evidence if self.evidence is not None
                                      and self.evidence.is_dir() else BASE / "evidence")
      self._rawDbRun = self.db.run
      def logged_run(args, **kwargs):
         if self.adapter.COMMAND_RECORDER is not None:
            self.record_command(args)
         return self._rawDbRun(args, **kwargs)
      self.db.run = logged_run
      self._rawInstanceStart = self.adapter.WindowsInstance.start
      def logged_start(instance):
         if self.adapter.COMMAND_RECORDER is not None:
            self.record_command([self.adapter.BINS["server"], *instance.server_arguments()])
         return self._rawInstanceStart(instance)
      self.adapter.WindowsInstance.start = logged_start

   def load_state(self):
      if self.state is None:
         self.state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
      return self.state

   def save_state(self):
      atomic_json(STATE_PATH, self.state)

   def load_secrets(self):
      self.adapter.private(BASE)
      self.require(digest(VAULT_PATH) == self.state.get("credentialVaultSha256"),
                   "Encrypted credential vault changed since fixture provisioning.")
      self.vault = self.vaultModule.SecretVault(VAULT_PATH)
      secrets = self.vault.read()
      self.adminPassword = secrets["isolatedAdministrator"]
      self.fixturePassword = secrets["fixtureAccounts"]
      global VERBOSE_SECRETS
      VERBOSE_SECRETS = self.secret_values()
      self.adapter.DIAGNOSTIC_SECRETS = self.secret_values()
      self.setup_adapter()
      self.adapter.account_secret = lambda _purpose: self.adminPassword
      return secrets

   def stage_path(self, number):
      return BASE / "evidence" / f"{number:02d}"

   def status(self, number):
      return self.load_state().get("stages", {}).get(str(number), {"status": "NOT RUN"})

   def print_summary(self):
      state = self.load_state() if STATE_PATH.exists() else {"stages": {}}
      print("Windows Stage C results (Steps 1–8)")
      for label, result in status_summary(state).items():
         print(f"Step {int(label)} {result}")
      print(f"Evidence root: {BASE}")
      if self.status(8).get("status") == "PASS":
         summaryPath = self.checkpoint_path(8) / "summary.json"
         if summaryPath.is_file() and not summaryPath.is_symlink():
            print(f"Automated summary: {summaryPath}")

   def checkpoint_path(self, number):
      """Return a PASS stage's recorded, hash-verified evidence directory."""
      record = self.status(number)
      self.require(record.get("status") == "PASS",
                   f"Stage {number:02d} is not a PASS checkpoint.")
      relativeValue = record.get("evidenceDirectory")
      if relativeValue is None:
         # Older Stage C journals recorded a complete hash map before storing
         # evidenceDirectory. Resolve the numbered folder only when its
         # entire tree matches that saved map exactly.
         relativeValue = f"{number:02d}"
      self.require(isinstance(relativeValue, str) and relativeValue,
                   f"Stage {number:02d} has no usable evidence directory.")
      relative = Path(relativeValue)
      self.require(not relative.is_absolute() and not relative.drive and relative.parts
                   and relative != Path(".") and ".." not in relative.parts,
                   f"Stage {number:02d} evidence directory is unsafe.")
      evidenceRoot = BASE / "evidence"
      self.require(evidenceRoot.is_dir() and not evidenceRoot.is_symlink(),
                   "Stage evidence root is missing or unsafe.")
      directory = evidenceRoot / relative
      cursor = evidenceRoot
      for part in relative.parts:
         cursor /= part
         self.require(not cursor.is_symlink(),
                      f"Stage {number:02d} evidence path contains a symbolic/reparse entry: {cursor}")
      self.require(directory.is_dir() and not directory.is_symlink(),
                   f"Stage {number:02d} evidence directory is missing or unsafe.")
      recorded = record.get("evidenceSha256")
      self.require(isinstance(recorded, dict),
                   f"Stage {number:02d} has no recorded evidence hashes.")
      actual = tree_hashes(directory)
      self.require(recorded == actual,
                   f"Stage {number:02d} evidence changed after PASS; preserve and inspect.")
      return directory

   def verify_completed_stage(self, number):
      if self.status(number).get("status") != "PASS":
         return False
      self.checkpoint_path(number)
      return True

   def verify_stage01_artifacts(self):
      self.require(self.verify_completed_stage(1), "Stage 01 is not a verified PASS checkpoint.")
      binaryHashes = self.db.load(self.checkpoint_path(1) / "binary-hashes.json")
      for name, relative in (("TaskCompassMigrate.exe", "build/TaskCompassMigrate.exe"),
                             ("TaskCompass.exe", "build/TaskCompass.exe"),
                             ("legacy-TaskCompassMigrate.exe", "legacy-build/TaskCompassMigrate.exe"),
                             ("legacy-TaskCompass.exe", "legacy-build/TaskCompass.exe")):
         self.require(digest(BASE / relative) == binaryHashes[name],
                     f"Stage 01 binary changed before recovery: {name}")
      migration = (REPO / MIGRATION_004_PATH).read_bytes()
      embedded = checked_process([self.binary, "--print-migration", "4"], cwd=REPO,
                                 tag="Stage 01 embedded migration verification", evidence=self.evidence).stdout
      self.require(digest(REPO / MIGRATION_004_PATH) == binaryHashes["migration004"]
                   and embedded == migration,
                   "Built migration bytes changed since Stage 01.")
      return binaryHashes

   def assert_run_pin(self):
      pin = checked_process(["git", "rev-parse", "HEAD"], cwd=REPO,
                            tag="Git source revision check").stdout.decode("ascii").strip()
      status = checked_process(["git", "status", "--porcelain", "--untracked-files=all"], cwd=REPO,
                               tag="Git clean-checkout check").stdout
      self.require(not status, "Use a clean reviewed checkout so the execution pin is reproducible.")
      checked_process(["git", "merge-base", "--is-ancestor", LINUX_PIN, pin], cwd=REPO,
                      tag="Linux-tested source ancestry check")
      changed = git_changed_paths(LINUX_PIN, pin)
      unreviewed = changed - APPROVED_SOURCE_CHANGES
      self.require(not unreviewed,
                   f"Unreviewed source changes since Linux test pin: {sorted(unreviewed)}")
      testedMigration = checked_process(["git", "show", f"{LINUX_PIN}:{MIGRATION_004_PATH}"],
                                        cwd=REPO, tag="Linux-tested migration SQL read").stdout
      currentMigration = (REPO / MIGRATION_004_PATH).read_bytes()
      self.require(currentMigration == testedMigration,
                   "Migration 004 differs from the SQL tested at the Linux source pin.")
      return pin

   def begin(self, number):
      self.stage = number
      if self.lockPath.exists() or self.lockPath.is_symlink():
         raise RuntimeError("Another or interrupted stage holds the execution lock. Preserve it and inspect state.")
      for previous in range(1, number):
         if self.status(previous).get("status") == "PASS":
            try:
               self.verify_completed_stage(previous)
            except (OSError, RuntimeError) as error:
               self.state["stages"][str(previous)] = self.status(previous) | {
                  "status": "BLOCKED", "reason": str(error)}
               self.save_state()
               self.print_summary()
               raise
      record = self.status(number)
      retryInitialStage01 = (number == 1 and retryable_initial_stage01_failure(
                                record, BASE / "installation.json")
                             and BASE.is_dir() and not BASE.is_symlink()
                             and STATE_PATH.is_file() and not STATE_PATH.is_symlink()
                             and not (BASE / "installation.json").exists()
                             and not VAULT_PATH.exists()
                             and not (BASE / "commands.jsonl").exists()
                             and all(not (BASE / generation).exists()
                                     for generation in ("f", "g02", "g06", "g08"))
                             and self.stage_path(1).is_dir()
                             and not self.stage_path(1).is_symlink()
                             and (BASE / "evidence").is_dir()
                             and not any(path.is_file() or path.is_symlink()
                                         for path in self.stage_path(1).rglob("*"))
                             and not (BASE / "evidence").is_symlink()
                             and {path.name for path in BASE.iterdir()} == {"evidence", "results.json"}
                             and {path.name for path in (BASE / "evidence").iterdir()} == {"01"}
                             and not self.state.get("fixtures"))
      if retryInitialStage01:
         currentRevision = self.assert_run_pin()
         priorFailures = list(record.get("priorFailures", []))
         priorFailures.append({**{key: record[key] for key in
                                  ("status", "startedAt", "finishedAt", "reason") if key in record},
                               "sourceRevision": self.state.get("sourceRevision")})
         record = {"status": "NOT RUN", "priorFailures": priorFailures}
         self.state["stages"][str(number)] = record
         self.state["sourceRevision"] = currentRevision
         self.save_state()
      dependencies = STAGES[number][1]
      if record.get("status") == "PASS" and any(self.status(item).get("status") != "PASS" for item in dependencies):
         reason = "completed stage depends on a checkpoint that is no longer PASS"
         self.state["stages"][str(number)] = record | {"status": "BLOCKED", "reason": reason}
         self.save_state()
         self.print_summary()
         raise RuntimeError(f"Stage {number:02d} BLOCKED: {reason}.")
      if record.get("status") == "PASS":
         try:
            self.verify_completed_stage(number)
         except (OSError, RuntimeError) as error:
            self.state["stages"][str(number)] = record | {"status": "BLOCKED", "reason": str(error)}
            self.save_state()
            self.print_summary()
            raise
         print(f"Stage C, Step {number} already PASS; verified its evidence and skipped execution.")
         self.print_summary()
         return False
      transition = next_status(record, "RUNNING",
                               [self.status(item).get("status", "NOT RUN")
                                for item in STAGES[number][1]])
      if transition == "BLOCKED":
         if record.get("status") in {"RUNNING", "FAIL", "BLOCKED"}:
            reason = "prior run did not reach a verified checkpoint; inspect evidence and request recovery review"
            self.state["stages"][str(number)] = record | {"status": "BLOCKED", "reason": reason}
            self.save_state()
         else:
            reason = "one or more preceding stages are not PASS"
         self.print_summary()
         raise RuntimeError(f"Stage {number:02d} BLOCKED: {reason}.")
      retryEvidence = record.get("retryEvidenceDirectory")
      if retryEvidence is None:
         self.evidence = self.stage_path(number)
      else:
         validStage03Retry = (number == 3 and isinstance(retryEvidence, str)
                              and re.fullmatch(r"03-(?:source|schema2)-retry-\d{8}T\d{6}Z-\d+",
                                               retryEvidence) is not None)
         validStage04Retry = (number == 4 and isinstance(retryEvidence, str)
                              and re.fullmatch(r"04-listener-retry-\d{8}T\d{6}Z-\d+",
                                               retryEvidence) is not None)
         validStage05Retry = (number == 5 and isinstance(retryEvidence, str)
                              and re.fullmatch(r"05-(?:stage04-seal|ddl-gate)-retry-\d{8}T\d{6}Z-\d+",
                                               retryEvidence) is not None)
         validStage06Retry = (number == 6 and isinstance(retryEvidence, str)
                              and re.fullmatch(r"06-log-guard-retry-\d{8}T\d{6}Z-\d+",
                                               retryEvidence) is not None)
         self.require(validStage03Retry or validStage04Retry or validStage05Retry or validStage06Retry,
                      f"Stage {number:02d} retry evidence path is invalid; preserve state.")
         self.evidence = BASE / "evidence" / retryEvidence
      if retryInitialStage01:
         self.require(self.evidence.is_dir() and not self.evidence.is_symlink()
                      and not any(path.is_file() or path.is_symlink()
                                  for path in self.evidence.rglob("*")),
                      "Prior Stage 01 evidence is not an empty pre-database checkpoint; preserve and inspect it.")
      else:
         self.evidence.mkdir(parents=True, exist_ok=False)
      self.lockPath.mkdir()
      with (self.lockPath / "owner.json").open("x", encoding="utf-8", newline="\n") as stream:
         json.dump({"stage": number, "processId": os.getpid(),
                    "sourceRevision": self.state["sourceRevision"]}, stream, sort_keys=True)
         stream.write("\n")
      self.state["stages"][str(number)] = record | {
         "status": "RUNNING", "startedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
      self.save_state()
      print(f"Stage C, Step {number}: {STAGES[number][0]} — {self.evidence}", flush=True)
      return True

   def retry_stage03_source_gate(self):
      self.stage = 3
      record = self.status(3)
      self.require(record.get("status") == "FAIL"
                   and record.get("reason") == STAGE_READINESS_SOURCE_MISMATCH,
                   "Stage 03 automatic retry is limited to the recorded source-checkpoint preflight failure.")
      self.require(not self.lockPath.exists() and not self.lockPath.is_symlink(),
                   "An active or interrupted stage lock exists; preserve state and stop.")
      self.require(self.status(1).get("status") == "PASS" and self.status(2).get("status") == "PASS"
                   and self.verify_completed_stage(1) and self.verify_completed_stage(2),
                   "Stage 01 or 02 PASS evidence is missing or changed; preserve state and stop.")
      sourceRevision = self.state.get("sourceRevision")
      buildRevision = self.state.get("buildRevision")
      self.require(sourceRevision and buildRevision and sourceRevision == buildRevision,
                   "Recorded source/build pins differ before Stage 03 retry; preserve state and stop.")
      self.require(checked_process(["git", "merge-base", "--is-ancestor", sourceRevision, "HEAD"],
                                   cwd=REPO, tag="Stage 03 retry checkpoint ancestry check").returncode == 0,
                   "Current source does not descend from the recorded Stage 02 checkpoint.")
      currentRevision = self.assert_run_pin()
      self.require(checked_process(["git", "merge-base", "--is-ancestor", buildRevision, currentRevision],
                                   cwd=REPO, tag="Stage 03 retry source ancestry check").returncode == 0,
                   "Current source is not a descendant of the Stage 02 review pin.")
      changed = git_changed_paths(buildRevision, currentRevision)
      self.require(not (changed - APPROVED_SOURCE_CHANGES),
                   f"Stage 03 retry contains unreviewed source paths: "
                   f"{sorted(changed - APPROVED_SOURCE_CHANGES)}")

      self.setup_adapter()
      retryEvidence = BASE / "evidence" / (
         "03-source-reconciliation-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
         + f"-{os.getpid()}-{time.time_ns()}")
      retryEvidence.mkdir(exist_ok=False)
      self.adapter.private(retryEvidence)
      self.evidence = retryEvidence
      stage03Evidence = self.stage_path(3)
      self.require(stage03Evidence.is_dir() and not stage03Evidence.is_symlink(),
                   "The failed Stage 03 evidence directory is missing or unsafe.")
      priorStage03Hashes = tree_hashes(stage03Evidence)
      self.db.save(retryEvidence / "prior-stage03-evidence-hashes.json", priorStage03Hashes)
      self.db.save(retryEvidence / "source-transition.json", {
         "from": sourceRevision, "to": currentRevision, "changedPaths": sorted(changed),
         "allChangedPathsApproved": True, "LinuxPinAndCurrentMigration004Equal": True,
      })
      binaryHashes = self.verify_stage01_artifacts()
      self.require(binaryHashes["migration004"] == digest(REPO / MIGRATION_004_PATH),
                   "Stage 01 Migration 004 evidence differs; preserve state and stop.")

      priorFailures = list(record.get("priorFailures", []))
      priorFailures.append({key: record[key] for key in ("status", "startedAt", "finishedAt", "reason")
                            if key in record} | {"evidenceHashes": priorStage03Hashes})
      retryName = "03-source-retry-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"-{os.getpid()}"
      self.state["sourceRevision"] = currentRevision
      self.state["stages"]["3"] = {"status": "NOT RUN", "priorFailures": priorFailures,
                                    "retryEvidenceDirectory": retryName,
                                    "sourceReconciliationEvidence": retryEvidence.relative_to(
                                       BASE / "evidence").as_posix()}
      self.save_state()
      self.progress("Stage 03 preflight-only retry authorized by exact failure reason; "
                    "allowlisted source transition and Stage 01 artifacts verified. "
                    f"Original failure evidence retained; reconciliation evidence: {retryEvidence}.")

   def schema2_baseline(self, port, tag):
      result = self.sql(port, READER,
                        "SELECT id FROM Dataset; SELECT schemaFingerprint "
                        "FROM SchemaMigration WHERE version=2;", tag)
      lines = result.decode("ascii", errors="strict").splitlines()
      self.require(len(lines) == 2 and re.fullmatch(
         r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", lines[0])
         and re.fullmatch(r"[0-9a-f]{64}", lines[1]),
         f"Schema 2 baseline identity is invalid on {port}; evidence {self.evidence}.")
      return {"dataset": lines[0], "fingerprint": lines[1]}

   def retry_stage03_baseline_gate(self):
      self.stage = 3
      record = self.status(3)
      reason = record.get("reason", "")
      self.require(record.get("status") == "FAIL"
                   and "bootstrap-schema3-34140" in reason
                   and STAGE03_MISSING_BASELINE_ERROR in reason,
                   "Stage 03 baseline retry is limited to the recorded missing-003-baseline preflight failure.")
      self.require(not self.lockPath.exists() and not self.lockPath.is_symlink(),
                   "An active or interrupted stage lock exists; preserve state and stop.")
      self.require(self.status(1).get("status") == "PASS" and self.status(2).get("status") == "PASS"
                   and self.verify_completed_stage(1) and self.verify_completed_stage(2),
                   "Stage 01 or 02 PASS evidence is missing or changed; preserve state and stop.")
      sourceRevision = self.state.get("sourceRevision")
      buildRevision = self.state.get("buildRevision")
      self.require(sourceRevision and buildRevision,
                   "Stored Stage 03 source/build pins are missing; preserve state and stop.")
      currentRevision = self.assert_run_pin()
      self.require(checked_process(["git", "merge-base", "--is-ancestor", buildRevision, currentRevision],
                                   cwd=REPO, tag="Stage 03 baseline retry build ancestry check").returncode == 0
                   and checked_process(["git", "merge-base", "--is-ancestor", sourceRevision, currentRevision],
                                       cwd=REPO, tag="Stage 03 baseline retry source ancestry check").returncode == 0,
                   "Current source is not descended from the stored reviewed checkpoints.")
      changed = git_changed_paths(buildRevision, currentRevision)
      self.require(not (changed - APPROVED_SOURCE_CHANGES),
                   f"Stage 03 baseline retry contains unreviewed source paths: "
                   f"{sorted(changed - APPROVED_SOURCE_CHANGES)}")

      self.setup_adapter()
      retryEvidence = BASE / "evidence" / (
         "03-schema2-reconciliation-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
         + f"-{os.getpid()}-{time.time_ns()}")
      retryEvidence.mkdir(exist_ok=False)
      self.adapter.private(retryEvidence)
      self.evidence = retryEvidence
      self.install_backend_log()
      self.load_secrets()

      priorDirectory = record.get("retryEvidenceDirectory")
      self.require(isinstance(priorDirectory, str)
                   and re.fullmatch(r"03-source-retry-\d{8}T\d{6}Z-\d+", priorDirectory) is not None,
                   "Failed Stage 03 evidence path is missing or unsafe; preserve state.")
      failedEvidence = BASE / "evidence" / priorDirectory
      self.require(failedEvidence.is_dir() and not failedEvidence.is_symlink(),
                   "Failed Stage 03 evidence is missing or unsafe; preserve state.")
      failedHashes = tree_hashes(failedEvidence)
      self.save("prior-stage03-evidence-hashes.json", json.dumps(
         failedHashes, indent=3, sort_keys=True) + "\n")

      self.cli(34140, READER, "confirm-schema2-34140", "--verify", "--to-version", "2",
               contains=b"Schema 2 verified")
      baseline = self.schema2_baseline(34140, "confirmed-schema2-baseline-34140")
      self.empty(34142, "confirm-empty-schema3-peer-34142")
      self.db.save(retryEvidence / "schema2-retry-checkpoint.json", {
         "port": 34140, **baseline, "verified": True,
         "peerPort": 34142, "peerEmpty": True,
      })
      binaryHashes = self.verify_stage01_artifacts()
      self.require(binaryHashes["migration004"] == digest(REPO / MIGRATION_004_PATH),
                   "Stage 01 Migration 004 evidence differs; preserve state and stop.")

      priorFailures = list(record.get("priorFailures", []))
      priorFailures.append({key: record[key] for key in ("status", "startedAt", "finishedAt", "reason")
                            if key in record} | {"evidenceDirectory": priorDirectory,
                                                 "evidenceHashes": failedHashes})
      retryName = "03-schema2-retry-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"-{os.getpid()}"
      self.state["sourceRevision"] = currentRevision
      self.state["stages"]["3"] = {
         "status": "NOT RUN", "priorFailures": priorFailures,
         "retryEvidenceDirectory": retryName,
         "verifiedSchema2Checkpoint": baseline,
         "sourceReconciliationEvidence": retryEvidence.relative_to(BASE / "evidence").as_posix(),
      }
      self.save_state()
      self.progress("Stage 03 retry preflight confirmed port 34140 is verified schema 2 and port 34142 is empty. "
                    "The failed 003 invocation was rejected before database connection; original evidence is preserved. "
                    f"Retry evidence: {retryEvidence}.")

   def retry_stage04_listener_gate(self):
      self.stage = 4
      record = self.status(4)
      self.require(record.get("status") == "FAIL"
                   and STAGE04_LISTENER_FAILURE in record.get("reason", ""),
                   "Stage 04 retry is limited to the recorded fixture listener identity failure.")
      self.require(not self.lockPath.exists() and not self.lockPath.is_symlink(),
                   "An active or interrupted stage lock exists; preserve state and stop.")
      self.require(all(self.status(number).get("status") == "PASS"
                       and self.verify_completed_stage(number) for number in (1, 2, 3)),
                   "A prerequisite Stage 01–03 PASS checkpoint is missing or changed.")
      buildRevision = self.state.get("buildRevision")
      sourceRevision = self.state.get("sourceRevision")
      self.require(buildRevision and sourceRevision,
                   "Stored Stage 04 source/build pins are missing; preserve state.")
      currentRevision = self.assert_run_pin()
      self.require(checked_process(["git", "merge-base", "--is-ancestor", buildRevision, currentRevision],
                                   cwd=REPO, tag="Stage 04 retry build ancestry check").returncode == 0
                   and checked_process(["git", "merge-base", "--is-ancestor", sourceRevision, currentRevision],
                                       cwd=REPO, tag="Stage 04 retry source ancestry check").returncode == 0,
                   "Current source is not descended from the stored Stage 04 checkpoints.")
      changed = git_changed_paths(buildRevision, currentRevision)
      self.require(not (changed - APPROVED_SOURCE_CHANGES),
                   f"Stage 04 retry contains unreviewed source paths: "
                   f"{sorted(changed - APPROVED_SOURCE_CHANGES)}")

      self.setup_adapter()
      retryEvidence = BASE / "evidence" / (
         "04-listener-reconciliation-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
         + f"-{os.getpid()}-{time.time_ns()}")
      retryEvidence.mkdir(exist_ok=False)
      self.adapter.private(retryEvidence)
      self.evidence = retryEvidence
      self.install_backend_log()
      self.load_secrets()

      priorDirectory = record.get("retryEvidenceDirectory", "04")
      self.require(priorDirectory == "04" or (isinstance(priorDirectory, str)
                   and re.fullmatch(r"04-listener-retry-\d{8}T\d{6}Z-\d+", priorDirectory) is not None),
                   "Failed Stage 04 evidence path is missing or unsafe; preserve state.")
      failedEvidence = BASE / "evidence" / priorDirectory
      self.require(failedEvidence.is_dir() and not failedEvidence.is_symlink(),
                   "Failed Stage 04 evidence is missing or unsafe; preserve state.")
      failedHashes = tree_hashes(failedEvidence)
      self.save("prior-stage04-evidence-hashes.json", json.dumps(
         failedHashes, indent=3, sort_keys=True) + "\n")

      # Stage 04's failed attempt starts with the source-port guard. A prior
      # attempt might have progressed farther, so prove source schema and all
      # restore targets before permitting a fresh attempt.
      try:
         for port in (34140, 34141, 34142, 34143):
            self.fixture(port, READER)
         for port in (34140, 34142):
            self.cli(port, READER, f"retry-verify-schema3-{port}", "--verify", "--to-version", "3")
         for port in (34141, 34143):
            self.empty(port, f"retry-empty-restore-target-{port}")
         binaryHashes = self.verify_stage01_artifacts()
         self.require(binaryHashes["migration004"] == digest(REPO / MIGRATION_004_PATH),
                      "Stage 01 Migration 004 evidence differs; preserve state and stop.")
      except (OSError, RuntimeError, ValueError, KeyError, TypeError, IndexError,
              subprocess.SubprocessError) as error:
         raise RuntimeError(f"Stage 04 read-only retry preflight failed; preserve fixtures and inspect "
                            f"evidence directory {retryEvidence}: {error}") from None

      priorFailures = list(record.get("priorFailures", []))
      priorFailures.append({key: record[key] for key in ("status", "startedAt", "finishedAt", "reason")
                            if key in record} | {"evidenceHashes": failedHashes,
                                                 "evidenceDirectory": priorDirectory})
      retryName = "04-listener-retry-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"-{os.getpid()}"
      self.state["sourceRevision"] = currentRevision
      self.state["stages"]["4"] = {
         "status": "NOT RUN", "priorFailures": priorFailures,
         "retryEvidenceDirectory": retryName,
         "listenerPreflight": {"sourcePortsSchema3Verified": [34140, 34142],
                               "restoreTargetsEmpty": [34141, 34143]},
         "sourceReconciliationEvidence": retryEvidence.relative_to(BASE / "evidence").as_posix(),
      }
      self.save_state()
      self.progress("Stage 04 read-only retry preflight verified source schema and empty restore targets; "
                    "failed evidence is retained. "
                    f"Retry evidence: {retryEvidence}.")

   def retry_stage05_seal_gate(self):
      self.stage = 5
      record = self.status(5)
      expectedEvidence = self.stage_path(4) / "seal-34140.json"
      reason = str(record.get("reason", "")).replace("\\", "/")
      self.require(record.get("status") == "FAIL"
                   and reason == f"Missing fixture evidence: {expectedEvidence.as_posix()}",
                   "Stage 05 retry is limited to the missing Stage 04 seal path failure.")
      self.require(not self.lockPath.exists() and not self.lockPath.is_symlink(),
                   "An active or interrupted stage lock exists; preserve state and stop.")
      self.require(all(self.status(number).get("status") == "PASS"
                       and self.verify_completed_stage(number) for number in range(1, 5)),
                   "A prerequisite Stage 01–04 PASS checkpoint is missing or changed.")
      buildRevision = self.state.get("buildRevision")
      sourceRevision = self.state.get("sourceRevision")
      self.require(buildRevision and sourceRevision,
                   "Stored Stage 05 source/build pins are missing; preserve state.")
      currentRevision = self.assert_run_pin()
      self.require(checked_process(["git", "merge-base", "--is-ancestor", buildRevision, currentRevision],
                                   cwd=REPO, tag="Stage 05 retry build ancestry check").returncode == 0
                   and checked_process(["git", "merge-base", "--is-ancestor", sourceRevision, currentRevision],
                                       cwd=REPO, tag="Stage 05 retry source ancestry check").returncode == 0,
                   "Current source is not descended from the stored Stage 05 checkpoints.")
      changed = git_changed_paths(buildRevision, currentRevision)
      self.require(not (changed - APPROVED_SOURCE_CHANGES),
                   f"Stage 05 retry contains unreviewed source paths: "
                   f"{sorted(changed - APPROVED_SOURCE_CHANGES)}")

      failedDirectory = record.get("retryEvidenceDirectory", "05")
      self.require(failedDirectory == "05" or (isinstance(failedDirectory, str)
                   and re.fullmatch(r"05-stage04-seal-retry-\d{8}T\d{6}Z-\d+", failedDirectory) is not None),
                   "Failed Stage 05 evidence path is missing or unsafe; preserve state.")
      failedEvidence = BASE / "evidence" / failedDirectory
      failedHashes = tree_hashes(failedEvidence)
      # The Stage 05 call order loads the source seal before restoring DDL-gate
      # fixtures or applying migration 004. This exact failure therefore did
      # not reach a database write; preserve its evidence and checkpoint.
      retryEvidence = BASE / "evidence" / (
         "05-stage04-seal-reconciliation-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
         + f"-{os.getpid()}-{time.time_ns()}")
      retryEvidence.mkdir(exist_ok=False)
      self.evidence = retryEvidence
      self.save("prior-stage05-evidence-hashes.json", json.dumps(
         failedHashes, indent=3, sort_keys=True) + "\n")
      priorFailures = list(record.get("priorFailures", []))
      priorFailures.append({key: record[key] for key in ("status", "startedAt", "finishedAt", "reason")
                            if key in record} | {"evidenceHashes": failedHashes,
                                                 "evidenceDirectory": failedDirectory})
      retryName = "05-stage04-seal-retry-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"-{os.getpid()}"
      self.state["sourceRevision"] = currentRevision
      self.state["stages"]["5"] = {
         "status": "NOT RUN", "priorFailures": priorFailures,
         "retryEvidenceDirectory": retryName,
         "sourceReconciliationEvidence": retryEvidence.relative_to(BASE / "evidence").as_posix(),
      }
      self.save_state()
      self.progress("Stage 05 exact missing-seal failure was confirmed before write operations; Stage 04 PASS "
                    "evidence is intact and retained. "
                    f"Retry evidence: {retryEvidence}.")

   def recover_stage05_ddl_gate(self):
      """Explicit recovery for the known disposable 34144 partial-DDL probe failure."""
      self.stage = 5
      record = self.status(5)
      self.require(record.get("status") == "FAIL"
                   and (STAGE05_DDL_GATE_FAILURE in str(record.get("reason", ""))
                        or "different-contexts: unexpected exit or SQL result (exit 0, expected MariaDB error 0)."
                           in str(record.get("reason", ""))),
                   "DDL-gate recovery is limited to a recognized 34144 focused-probe failure.")
      self.require(not self.lockPath.exists() and not self.lockPath.is_symlink(),
                   "An active or interrupted stage lock exists; preserve state and stop.")
      self.require(all(self.status(number).get("status") == "PASS"
                       and self.verify_completed_stage(number) for number in range(1, 5)),
                   "A prerequisite Stage 01–04 PASS checkpoint is missing or changed.")
      buildRevision = self.state.get("buildRevision")
      sourceRevision = self.state.get("sourceRevision")
      self.require(buildRevision and sourceRevision,
                   "Stored Stage 05 source/build pins are missing; preserve state.")
      currentRevision = self.assert_run_pin()
      self.require(checked_process(["git", "merge-base", "--is-ancestor", buildRevision, currentRevision],
                                   cwd=REPO, tag="Stage 05 DDL recovery build ancestry check").returncode == 0
                   and checked_process(["git", "merge-base", "--is-ancestor", sourceRevision, currentRevision],
                                       cwd=REPO, tag="Stage 05 DDL recovery source ancestry check").returncode == 0,
                   "Current source is not descended from the stored Stage 05 checkpoints.")
      changed = git_changed_paths(buildRevision, currentRevision)
      self.require(not (changed - APPROVED_SOURCE_CHANGES),
                   f"Stage 05 DDL recovery contains unreviewed source paths: "
                   f"{sorted(changed - APPROVED_SOURCE_CHANGES)}")

      priorDirectory = record.get("retryEvidenceDirectory", "05")
      self.require(priorDirectory == "05" or (isinstance(priorDirectory, str)
                   and re.fullmatch(r"05-(?:stage04-seal|ddl-gate)-retry-\d{8}T\d{6}Z-\d+",
                                    priorDirectory) is not None),
                   "Failed Stage 05 evidence path is missing or unsafe; preserve state.")
      failedEvidence = BASE / "evidence" / priorDirectory
      self.require(stage05_gate_failure_evidence_is_exact(record, failedEvidence),
                   "Stage 05 evidence does not prove the exact first-probe 1452 failure; preserve state.")

      recovery = record.get("ddlGateRecovery")
      if recovery is None:
         recoveryName = "05-ddl-gate-recovery-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) \
                        + f"-{os.getpid()}-{time.time_ns()}"
         recoveryEvidence = BASE / "evidence" / recoveryName
         recoveryEvidence.mkdir(exist_ok=False)
         self.evidence = recoveryEvidence
         self.setup_adapter()
         self.adapter.private(recoveryEvidence)
         self.install_backend_log()
         self.load_secrets()
         failedHashes = tree_hashes(failedEvidence)
         self.save("prior-stage05-failed-evidence-hashes.json", json.dumps(
            failedHashes, indent=3, sort_keys=True) + "\n")
      else:
         recoveryName = recovery.get("evidenceDirectory")
         self.require(isinstance(recoveryName, str)
                      and re.fullmatch(r"05-ddl-gate-recovery-\d{8}T\d{6}Z-\d+-\d+",
                                       recoveryName) is not None,
                      "Stage 05 DDL recovery evidence path is unsafe; preserve state.")
         recoveryEvidence = BASE / "evidence" / recoveryName
         self.require(recoveryEvidence.is_dir() and not recoveryEvidence.is_symlink(),
                      "Stage 05 DDL recovery evidence is missing; preserve state.")
         self.evidence = recoveryEvidence
         self.setup_adapter()
         self.install_backend_log()
         self.load_secrets()

      self.require(self.verify_completed_stage(4), "Stage 04 backup/restore checkpoint changed.")
      backupRecord = self.source_record(34142)
      self.require(backupRecord["backupSha256"] == digest(Path(backupRecord["backup"])),
                   "Sealed populated Stage 04 backup changed; preserve state.")
      for port in (34140, 34142, 34144, 34145):
         self.fixture(port, READER)
      for port in (34140, 34142):
         self.cli(port, READER, f"ddl-recovery-verify-source-schema3-{port}",
                  "--verify", "--to-version", "3")
      self.empty(34145, "ddl-recovery-verify-untouched-peer-34145")
      tableOutput = self.sql(34144, READER,
         "SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() "
         "AND TABLE_TYPE='BASE TABLE' ORDER BY BINARY TABLE_NAME;",
         "ddl-recovery-table-check-34144")
      tables = frozenset(tableOutput.decode("ascii", errors="strict").splitlines())
      isPartial = stage05_gate_tables_match(tables)
      isEmpty = not tables
      self.require(isPartial or isEmpty,
                   f"Port 34144 is neither the expected partial DDL checkpoint nor empty: {sorted(tables)}")

      if isPartial:
         shape = self.sql(34144, READER,
            "SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND ("
            "(TABLE_NAME='Task' AND COLUMN_NAME IN ('dueTime','dueTimeMode','dueTimeZone')) OR "
            "(TABLE_NAME='Context' AND COLUMN_NAME='dailyCapacity') OR "
            "(TABLE_NAME='WorkEntry' AND COLUMN_NAME='allocationId') OR "
            "(TABLE_NAME='CommandRecord' AND COLUMN_NAME='allocationId') OR "
            "(TABLE_NAME='LocalChange' AND COLUMN_NAME='allocationId')); "
            "SELECT version FROM SchemaMigration ORDER BY version; "
            "SELECT COUNT(*) FROM Task; SELECT COUNT(*) FROM Context; SELECT COUNT(*) FROM Allocation; "
            "SELECT COUNT(*) FROM ApplicationUser; SELECT COUNT(*) FROM UserPreference;",
            "ddl-recovery-partial-checkpoint-34144")
         expected = (b"7\n1\n2\n3\n9\n1\n0\n0\n0\n"
                     if "different-contexts: unexpected exit or SQL result (exit 0, expected MariaDB error 0)."
                        in str(record.get("reason", ""))
                     else b"7\n1\n2\n3\n0\n0\n0\n0\n0\n")
         self.require(shape == expected,
                      f"Port 34144 does not match the exact partial-DLL checkpoint: {shape!r}")
         if recovery is None:
            self.dump(34144, READER, "pre-recovery-partial-ddl-gate-34144")
      elif recovery is None:
         # Empty state is accepted only when a prior recovery checkpoint shows
         # that its fixed table-drop operation had started.
         raise RuntimeError("Port 34144 is already empty without a recovery checkpoint; preserve state.")

      if recovery is None:
         recovery = {"evidenceDirectory": recoveryName, "phase": "drop-started",
                     "targetPort": 34144, "schema": SCHEMA, "failedEvidenceDirectory": priorDirectory,
                     "backupSha256": backupRecord["backupSha256"],
                     "partialTables": sorted(STAGE05_PARTIAL_DDL_TABLES)}
         self.state["stages"]["5"]["ddlGateRecovery"] = recovery
         self.state["sourceRevision"] = currentRevision
         self.save_state()

      if isPartial:
         orderedTables = sorted(STAGE05_PARTIAL_DDL_TABLES)
         quotedTables = ",".join(f"`{name}`" for name in orderedTables)
         dropSql = f"SET FOREIGN_KEY_CHECKS=0;\nDROP TABLE {quotedTables};\nSET FOREIGN_KEY_CHECKS=1;\n"
         if not (recoveryEvidence / "drop-partial-gate-tables.sql").exists():
            self.save("drop-partial-gate-tables.sql", dropSql)
         self.sql(34144, WRITER, dropSql, "ddl-recovery-drop-verified-partial-tables-34144")
         self.empty(34144, "ddl-recovery-confirm-empty-gate-34144")
      else:
         self.require(recovery.get("phase") == "drop-started",
                      "Empty gate schema lacks a matching interrupted cleanup checkpoint.")

      recovery["phase"] = "gate-empty"
      recovery["emptyVerified"] = True
      self.state["stages"]["5"]["ddlGateRecovery"] = recovery
      priorFailures = list(self.state["stages"]["5"].get("priorFailures", []))
      priorFailures.append({key: self.state["stages"]["5"][key]
                            for key in ("status", "startedAt", "finishedAt", "reason")
                            if key in self.state["stages"]["5"]} | {
                               "evidenceDirectory": priorDirectory,
                               "evidenceHashes": tree_hashes(failedEvidence),
                               "recoveryEvidenceDirectory": recoveryName,
                            })
      retryName = "05-ddl-gate-retry-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) \
                  + f"-{os.getpid()}"
      self.state["stages"]["5"] = {
         "status": "NOT RUN", "priorFailures": priorFailures,
         "retryEvidenceDirectory": retryName,
         "ddlGateRecoveryEvidence": recoveryName,
         "sourceReconciliationEvidence": recoveryEvidence.relative_to(BASE / "evidence").as_posix(),
      }
      self.state["sourceRevision"] = currentRevision
      self.save_state()
      self.progress("Exact Stage 05 focused-probe failure verified. Preserved evidence, sealed 34142 backup, "
                    "untouched sources and partial 34144 schema checkpoint verified; only the disposable "
                    "34144 tables were removed. Resuming Stage 05 with a fresh gate restore.")
      self.run(5)

   def retry_stage06_after_log_guard(self):
      """Resume Stage 06 only at the verified pre-restore clean-shutdown stop."""
      self.check_platform()
      self.stage = 6
      self.load_state()
      record = self.status(6)
      blockedReason = "prior run did not reach a verified checkpoint; inspect evidence and request recovery review"
      failureReason = "Fixture 34144 launcher/server log is missing or unsafe"
      self.require((record.get("status") == "BLOCKED" and record.get("reason") == blockedReason)
                   or (record.get("status") == "FAIL" and failureReason in record.get("reason", "")),
                   "Stage 06 is not at the reviewed missing-optional-log failure checkpoint.")
      self.require(not record.get("evidenceDirectory") and not record.get("retryEvidenceDirectory")
                   and not record.get("stage06RecoveryEvidenceDirectory"),
                   "Stage 06 already has a continuation or retry checkpoint; preserve and inspect it.")
      self.require(not self.lockPath.exists() and not self.lockPath.is_symlink(),
                   "An active or interrupted stage lock exists; preserve and inspect it.")
      self.require(all(self.status(number).get("status") == "PASS" for number in range(1, 6)),
                   "Stages 01–05 are not all PASS; preserve and inspect state.")
      for number in range(1, 6):
         self.require(self.verify_completed_stage(number),
                      f"Stage {number:02d} evidence is not a verified PASS checkpoint.")

      oldRevision = self.state.get("sourceRevision")
      buildRevision = self.state.get("buildRevision")
      self.require(buildRevision and oldRevision,
                   "Stage 06 source/build review pins are missing; preserve and inspect state.")
      currentRevision = self.assert_run_pin()
      self.require(checked_process(["git", "merge-base", "--is-ancestor", buildRevision, currentRevision],
                                   cwd=REPO, tag="Stage 06 recovery build ancestry check").returncode == 0
                   and checked_process(["git", "merge-base", "--is-ancestor", oldRevision, currentRevision],
                                       cwd=REPO, tag="Stage 06 recovery source ancestry check").returncode == 0,
                   "Current source does not descend from both Stage 01 build and Stage 05 source pins.")
      changed = git_changed_paths(oldRevision, currentRevision)
      buildChanges = git_changed_paths(buildRevision, currentRevision)
      unreviewed = (changed | buildChanges) - APPROVED_SOURCE_CHANGES
      self.require(not unreviewed,
                   f"Stage 06 continuation includes unreviewed source paths: {sorted(unreviewed)}")

      oldEvidence = self.stage_path(6)
      self.require(oldEvidence.is_dir() and not oldEvidence.is_symlink(),
                   "Original Stage 06 evidence directory is missing or unsafe.")
      for path in oldEvidence.rglob("*"):
         self.require(not path.is_symlink(), f"Original Stage 06 evidence contains a symbolic link: {path}")
      backup = oldEvidence / "schema4-34142.sql"
      checksumFile = oldEvidence / "schema4.sha256"
      shutdownSql = oldEvidence / "shutdown-34144.sql"
      for path in (backup, checksumFile, shutdownSql):
         self.require(path.is_file() and not path.is_symlink(),
                      f"Required pre-restore Stage 06 evidence is missing or unsafe: {path.name}")
      checksumText = checksumFile.read_text(encoding="utf-8")
      match = re.fullmatch(r"([0-9a-f]{64})  schema4-34142\.sql\n", checksumText)
      self.require(match is not None and digest(backup) == match.group(1),
                   "Stage 06 schema 4 source backup does not match its saved checksum.")
      self.require(shutdownSql.read_text(encoding="utf-8") == "SHUTDOWN;\n",
                   "Stage 06 shutdown evidence differs from the reviewed command.")
      forbiddenEvidence = ("restore-schema4-34144", "empty-before-schema4-34144",
                           "verify-schema4-independent-restore", "restore-schema4-34152",
                           "restore-schema4-34153")
      names = {path.name for path in oldEvidence.rglob("*") if path.is_file()}
      self.require(not any(name.startswith(forbidden) for name in names for forbidden in forbiddenEvidence),
                   "Stage 06 evidence shows restore work began; preserve it for recovery review.")
      self.require(not (BASE / "g06").exists() and not (BASE / "g06").is_symlink(),
                   "A g06 replacement already exists; preserve it and request recovery review.")

      self.setup_adapter()
      installation = self.db.load(BASE / "installation.json")
      self.require(self.adapter.discover() == installation,
                   "MariaDB installation differs from the recorded Stage 01 installation.")
      self.load_secrets()
      self.verify_stage01_artifacts()
      self.adapter.private(BASE)
      fixtureRoot = self.generation_root(34144)
      self.require(fixtureRoot == BASE / "g03",
                   "Fixture 34144 no longer maps to the recorded g03 generation.")
      old = self.adapter.WindowsInstance(fixtureRoot, 34144)
      old.admin_secret = self.adminPassword
      old.check_config()
      marker = self.db.load(old.root / "phase14-provisioned.json")
      self.require(marker.get("port") == 34144 and marker.get("schema") == SCHEMA
                   and marker.get("datadir") == str(old.data) and marker.get("generation") == "g03",
                   "Stopped fixture 34144 marker differs from its recorded isolated identity.")
      readiness = old._observe_readiness()
      self.require(readiness.get("state") == "stopped",
                   "Fixture 34144 is not confirmed stopped; preserve it and inspect the listener/process.")
      rawLauncherLog = read_safe_log(old.root / "launcher.log")
      logObservation = shutdown_log_observation(rawLauncherLog)
      self.require(logObservation["shutdownCompleteMarkerPresent"],
                   "Fixture 34144 launcher.log does not prove normal shutdown; preserve its datadir.")
      rawServerLog = read_optional_safe_log(old.root / "server.log")

      retryName = "06-log-guard-retry-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) \
         + f"-{os.getpid()}"
      recoveryName = "06-resume-after-shutdown-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) \
         + f"-{os.getpid()}"
      self.evidence = BASE / "evidence" / recoveryName
      self.evidence.mkdir(exist_ok=False)
      fixtureHashes = tree_hashes(old.root)
      stageHashes = {path.relative_to(oldEvidence).as_posix(): digest(path)
                     for path in sorted(oldEvidence.rglob("*")) if path.is_file()}
      self.save("pre-continuation.json", json.dumps({
         "previousStage06Status": record.get("status"),
         "previousStage06Reason": record.get("reason", ""),
         "sourceRevisionBeforeRecovery": oldRevision,
         "sourceRevisionForContinuation": currentRevision,
         "approvedSourceChanges": sorted(changed),
         "fixtureGeneration": "g03",
         "fixture34144State": "stopped",
         "launcherLogSha256": digest(old.root / "launcher.log"),
         "launcherLogBytes": len(rawLauncherLog),
         "normalShutdownMarkerPresent": True,
         "serverLogPresent": rawServerLog is not None,
         "preservedStalePidMarkers": [path.name for path in old.root.glob("server.pid.stale-*")],
         "stage06BackupSha256": match.group(1),
         "stage06EvidenceSha256": stageHashes,
         "preservedFixtureTreeSha256": fixtureHashes,
         "continuation": "rerun ordinary Stage 06 guards, safely revalidate the isolated fixture, "
                         "then replace only port 34144 in new generation g06 before restores",
      }, indent=3, sort_keys=True) + "\n")
      self.save("shutdown-34144-launcher.log", rawLauncherLog)
      if rawServerLog is not None:
         self.save("shutdown-34144-server.log", rawServerLog)
      self.db.save(self.evidence / "pre-continuation-observation.json", {
         "shutdown": logObservation, "readiness": "stopped",
         "serverLogPresent": rawServerLog is not None,
      })

      priorFailures = list(record.get("priorFailures", []))
      priorFailures.append({key: record[key] for key in
                            ("status", "startedAt", "finishedAt", "reason") if key in record})
      newRecord = {"status": "NOT RUN", "priorFailures": priorFailures,
                   "retryEvidenceDirectory": retryName,
                   "stage06RecoveryEvidenceDirectory": recoveryName}
      self.state["stages"]["6"] = newRecord
      self.state["sourceRevision"] = currentRevision
      self.save_state()
      self.progress("Stage 06 pre-restore shutdown checkpoint verified. Original g03/34144 and all prior "
                    "evidence remain preserved; starting the ordinary Stage 06 guarded retry.")
      self.run(6)

   def resume_stage06_after_restores(self):
      """Continue after verified Stage 06 restores without replaying restore SQL."""
      self.check_platform()
      self.stage = 6
      self.load_state()
      record = self.status(6)
      legacyKeywordFailure = "unexpected keyword argument 'old'" in record.get("reason", "")
      knownLegacyAccountFailure = record.get("reason") == \
         "Fixture marker lacks taskcompass_phase14_read identity on 34153."
      knownCompatibilityVerifierFailure = (
         "resume-verify-schema4-34153: exit 1, expected 0:" in record.get("reason", "")
         and "Explicit isolated Phase 1.4 fixture configuration is required." in record.get("reason", ""))
      self.require(record.get("status") == "FAIL" and (legacyKeywordFailure or knownLegacyAccountFailure
                   or knownCompatibilityVerifierFailure),
                   "Stage 06 is not at the reviewed post-restore legacy-option failure checkpoint.")
      if knownLegacyAccountFailure or knownCompatibilityVerifierFailure:
         priorResume = record.get("postRestoreResumeEvidenceDirectory")
         self.require(isinstance(priorResume, str)
                      and re.fullmatch(r"06-post-restore-resume-\d{8}T\d{6}Z-\d+", priorResume),
                      "Stage 06 account-check failure lacks its recorded read-only continuation evidence.")
         priorResumePath = BASE / "evidence" / priorResume
         self.require(priorResumePath.is_dir() and not priorResumePath.is_symlink(),
                      "Prior Stage 06 read-only continuation evidence is missing or unsafe.")
         for path in priorResumePath.rglob("*"):
            self.require(not path.is_symlink(),
                         f"Prior Stage 06 continuation evidence contains a symbolic/reparse entry: {path}")
      self.require(not self.lockPath.exists() and not self.lockPath.is_symlink(),
                   "An active or interrupted stage lock exists; preserve state and inspect it.")
      self.require(all(self.status(number).get("status") == "PASS" for number in range(1, 6)),
                   "Stages 01–05 are not all PASS; preserve state and inspect it.")
      for number in range(1, 6):
         self.require(self.verify_completed_stage(number),
                      f"Stage {number:02d} evidence is not a verified PASS checkpoint.")
      retryName = record.get("retryEvidenceDirectory")
      recoveryName = record.get("stage06RecoveryEvidenceDirectory")
      self.require(isinstance(retryName, str)
                   and re.fullmatch(r"06-log-guard-retry-\d{8}T\d{6}Z-\d+", retryName)
                   and isinstance(recoveryName, str)
                   and re.fullmatch(r"06-resume-after-shutdown-\d{8}T\d{6}Z-\d+", recoveryName),
                   "Stage 06 retry/recovery evidence paths are missing or invalid.")
      priorEvidence = BASE / "evidence" / retryName
      priorRecovery = BASE / "evidence" / recoveryName
      for directory in (priorEvidence, priorRecovery):
         self.require(directory.is_dir() and not directory.is_symlink(),
                      f"Stage 06 continuation evidence is missing or unsafe: {directory}")
         for path in directory.rglob("*"):
            self.require(not path.is_symlink(),
                         f"Stage 06 continuation evidence contains a symbolic/reparse entry: {path}")

      backup = priorEvidence / "schema4-34142.sql"
      checksumPath = priorEvidence / "schema4.sha256"
      checksumMatch = None
      for path in (backup, checksumPath):
         self.require(path.is_file() and not path.is_symlink(),
                      f"Required Stage 06 restore evidence is missing or unsafe: {path.name}")
      checksumMatch = re.fullmatch(r"([0-9a-f]{64})  schema4-34142\.sql\n",
                                   checksumPath.read_text(encoding="utf-8"))
      self.require(checksumMatch is not None and digest(backup) == checksumMatch.group(1),
                   "Stage 06 schema 4 backup checksum does not match its evidence.")
      expectedEmpty = b"0\t0\t0\t0\n"
      for port in (34144, 34152, 34153):
         emptyPath = priorEvidence / f"empty-before-schema4-{port}.out"
         restorePath = priorEvidence / f"restore-schema4-{port}.sql"
         restoreOut = priorEvidence / f"restore-schema4-{port}.out"
         restoreErr = priorEvidence / f"restore-schema4-{port}.err"
         for path in (emptyPath, restorePath, restoreOut, restoreErr):
            self.require(path.is_file() and not path.is_symlink(),
                         f"Stage 06 restore checkpoint evidence is missing or unsafe: {path.name}")
         self.require(emptyPath.read_bytes() == expectedEmpty and restorePath.read_bytes() == backup.read_bytes()
                      and restoreOut.read_bytes() == b""
                      and not self.probes.unexpected_warning_lines(restoreErr.read_bytes()),
                      f"Stage 06 restore checkpoint evidence does not prove a successful restore to {port}.")
      sourceRows = priorEvidence / "schema4-source-rows.sql"
      restoredRows = priorEvidence / "schema4-restored-rows.sql"
      for path in (sourceRows, restoredRows):
         self.require(path.is_file() and not path.is_symlink(),
                      f"Stage 06 row comparison evidence is missing or unsafe: {path.name}")
      self.require(digest(sourceRows) == digest(restoredRows),
                   "Saved Stage 06 source/restored row dumps differ; preserve the checkpoint.")
      for name, path in (("schema4-source-rows", sourceRows), ("schema4-restored-rows", restoredRows)):
         sealPath = priorEvidence / f"{name}.sha256"
         self.require(sealPath.is_file() and not sealPath.is_symlink()
                      and sealPath.read_text(encoding="utf-8") == f"{digest(path)}  {path.name}\n",
                      f"Stage 06 row dump checksum is missing or mismatched: {name}.")
      verification = priorEvidence / "verify-schema4-independent-restore.out"
      self.require(verification.is_file() and not verification.is_symlink()
                   and b"Schema 4 verified" in verification.read_bytes(),
                   "Stage 06 independent restore verification evidence is missing or unsuccessful.")

      currentPin = self.assert_run_pin()
      for pinKey in ("sourceRevision", "buildRevision"):
         pin = self.state.get(pinKey)
         self.require(pin and checked_process(["git", "merge-base", "--is-ancestor", pin, currentPin],
                                              cwd=REPO, tag=f"Stage 06 resume {pinKey} ancestry check").returncode == 0,
                      f"Current source is not descended from the recorded {pinKey}.")
      changed = git_changed_paths(self.state["sourceRevision"], currentPin)
      self.require(not (changed - APPROVED_SOURCE_CHANGES),
                   f"Stage 06 resume includes unreviewed source paths: {sorted(changed - APPROVED_SOURCE_CHANGES)}")
      self.require(self.state.get("fixtureGenerations", {}).get("34144") == "g06"
                   and self.state.get("fixtureGenerations", {}).get("34152") == "g03"
                   and self.state.get("fixtureGenerations", {}).get("34153") == "g03",
                   "Stage 06 restored fixture generation mapping changed; preserve and inspect state.")

      resumeName = "06-post-restore-resume-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) \
                   + f"-{os.getpid()}"
      self.evidence = BASE / "evidence" / resumeName
      self.evidence.mkdir(parents=True, exist_ok=False)
      priorFailures = list(record.get("priorFailures", []))
      priorFailures.append({key: record[key] for key in
                            ("status", "startedAt", "finishedAt", "reason", "retryEvidenceDirectory",
                             "stage06RecoveryEvidenceDirectory", "postRestoreResumeEvidenceDirectory")
                            if key in record})
      self.state["stages"]["6"] = {"status": "RUNNING", "priorFailures": priorFailures,
                                    "retryEvidenceDirectory": retryName,
                                    "stage06RecoveryEvidenceDirectory": recoveryName,
                                    "postRestoreResumeEvidenceDirectory": resumeName,
                                    "startedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
      self.state["sourceRevision"] = currentPin
      self.save_state()
      self.lockPath.mkdir()
      with (self.lockPath / "owner.json").open("x", encoding="utf-8", newline="\n") as stream:
         json.dump({"stage": 6, "processId": os.getpid(), "sourceRevision": currentPin}, stream, sort_keys=True)
         stream.write("\n")
      self.save("post-restore-checkpoint.json", json.dumps({
         "failedAttemptEvidence": retryName,
         "failedAttemptTreeSha256": tree_hashes(priorEvidence),
         "recoveryEvidence": recoveryName,
         "recoveryTreeSha256": tree_hashes(priorRecovery),
         "schema4BackupSha256": checksumMatch.group(1),
         "restoresReplayed": False,
         "resumeAction": "read-only fixture verification, legacy migrator refusal, and desktop compatibility check",
      }, indent=3, sort_keys=True) + "\n")
      try:
         self.ready(6)
         source = self.dump(34142, READER, "resume-schema4-source-rows", rowsOnly=True)
         for port in (34144, 34152, 34153):
            account = LEGACY_USER if port == 34153 else READER
            if port == 34153:
               versions = self.sql(port, account, "SELECT version FROM SchemaMigration ORDER BY version;",
                                   "resume-schema4-version-history-34153")
               self.require(versions == b"1\n2\n3\n4\n",
                            f"Compatibility fixture 34153 has unexpected schema history: {versions!r}.")
            else:
               self.cli(port, account, f"resume-verify-schema4-{port}", "--verify", "--to-version", "4",
                        contains=b"Schema 4 verified")
            restored = self.dump(port, account, f"resume-schema4-restored-rows-{port}", rowsOnly=True)
            self.require(digest(source) == digest(restored),
                         f"Live schema 4 fixture {port} differs from the verified source rows.")
         self.stage06_legacy_compatibility()
      except (OSError, RuntimeError, ValueError, KeyError, TypeError, IndexError,
              subprocess.SubprocessError) as error:
         self.finish(6, "FAIL", error)
         self.print_summary()
         raise
      else:
         self.finish(6, "PASS")
         self.print_summary()

   def finish(self, number, status, reason=None):
      record = self.state["stages"].setdefault(str(number), {})
      record["status"] = status
      record["finishedAt"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
      if reason:
         record["reason"] = str(reason)
      if number == 8:
         summary = {"platform": "windows-ucrt64", "sourceRevision": self.state.get("sourceRevision"),
                    "stages": status_summary(self.state), "generatedAt": record["finishedAt"]}
         self.save("summary.json", json.dumps(summary, indent=3, sort_keys=True) + "\n")
      if status == "PASS":
         record["evidenceDirectory"] = self.evidence.relative_to(BASE / "evidence").as_posix()
         record["evidenceSha256"] = {
            path.relative_to(self.evidence).as_posix(): digest(path)
            for path in sorted(self.evidence.rglob("*")) if path.is_file()}
      self.save_state()
      if status in {"PASS", "FAIL"} and self.lockPath.is_dir() and not self.lockPath.is_symlink():
         owner = json.loads((self.lockPath / "owner.json").read_text(encoding="utf-8"))
         self.require(owner.get("stage") == number and owner.get("processId") == os.getpid(),
                      "Execution lock identity changed; preserve it.")
         (self.lockPath / "owner.json").unlink()
         self.lockPath.rmdir()

   def run(self, number):
      self.check_platform()
      if number == 1:
         if STATE_PATH.exists():
            self.load_state()
         else:
            self.initialize()
      else:
         self.load_state()
      if number == 3:
         stage03Reason = self.status(3).get("reason", "")
         if stage03Reason == STAGE_READINESS_SOURCE_MISMATCH:
            self.retry_stage03_source_gate()
         elif "bootstrap-schema3-34140" in stage03Reason and STAGE03_MISSING_BASELINE_ERROR in stage03Reason:
            self.retry_stage03_baseline_gate()
      elif number == 4 and STAGE04_LISTENER_FAILURE in self.status(4).get("reason", ""):
         self.retry_stage04_listener_gate()
      elif number == 5 and STAGE05_MISSING_STAGE04_SEAL in self.status(5).get("reason", ""):
         self.retry_stage05_seal_gate()
      if not self.begin(number):
         return
      try:
         getattr(self, f"stage{number:02d}")()
      except (OSError, RuntimeError, ValueError, KeyError, TypeError, IndexError,
              subprocess.SubprocessError) as error:
         self.finish(number, "FAIL", error)
         self.print_summary()
         raise
      else:
         self.finish(number, "PASS")
         self.print_summary()

   def initialize(self):
      self.require(not BASE.exists() and not BASE.is_symlink(),
                   f"Evidence root already exists. Preserve it and inspect before continuing: {BASE}")
      self.setup_adapter(initial=True)
      sourceRevision = self.assert_run_pin()
      self.adapter.protected_new(BASE)
      (BASE / "evidence").mkdir()
      self.adapter.private(BASE)
      self.install_backend_log()
      self.state = {"format": 1, "platform": "windows-ucrt64", "stages": {}, "fixtures": {}}
      for number in STAGES:
         self.state["stages"][str(number)] = {"status": "NOT RUN"}
      self.state["sourceRevision"] = sourceRevision
      self.save_state()

   def stage01(self):
      currentRevision = checked_process(["git", "rev-parse", "HEAD"], cwd=REPO,
                            tag="Stage 01 Git revision check", evidence=self.evidence).stdout.decode("ascii").strip()
      currentStatus = checked_process(["git", "status", "--porcelain", "--untracked-files=all"], cwd=REPO,
                                      tag="Stage 01 Git checkout check", evidence=self.evidence).stdout
      self.require(currentRevision == self.state["sourceRevision"] and not currentStatus,
                   "Stage 01 source differs from its clean reviewed checkpoint.")
      self.setup_adapter(initial=not (BASE / "installation.json").is_file())
      self.adapter.private(BASE)
      self.adapter.private(self.evidence)
      installation = self.adapter.discover()
      self.require(self.adapter.VERSION == "13.0.2-MariaDB", "Native MariaDB must be 13.0.2.")
      self.save("installation.json", json.dumps(installation, indent=3, sort_keys=True) + "\n")
      self.db.save(BASE / "installation.json", installation)
      build = BASE / "build"
      self.db.require(not build.exists() and not build.is_symlink(), "Build folder exists; preserve and inspect it.")
      buildLog = self.evidence / "build.log"
      env = self.db.CLIENT_ENV.copy()
      env["CMAKE_PREFIX_PATH"] = os.environ.get("CMAKE_PREFIX_PATH", "")
      self.require(bool(env["CMAKE_PREFIX_PATH"]), "Set CMAKE_PREFIX_PATH to the native UCRT64 prefix.")
      with buildLog.open("x+b") as log:
         for args in (["cmake", "-G", "Ninja", "-S", str(REPO), "-B", str(build),
                       "-DCMAKE_BUILD_TYPE=Debug", "-DBUILD_TESTING=ON"],
                      ["cmake", "--build", str(build), "--parallel", "2", "--target",
                       "TaskCompassMigrate", "TaskCompass", "TaskCompassDbDiagnostic", "QtTimeZoneRulesTests"],
                      [str(build / "TaskCompassDbDiagnostic.exe")],
                      ["ctest", "--test-dir", str(build), "-R", "^(QtTimeZoneRulesTests|MigrationSqlPreview)$",
                       "--output-on-failure"]):
            self.record_command(args)
            try:
               result = subprocess.run(args, cwd=REPO, env=env, stdout=log, stderr=subprocess.STDOUT)
            except OSError as error:
               raise RuntimeError(f"Stage 01 command could not start: {args[0]}: {error}; "
                                  f"combined stdout/stderr evidence: {buildLog}; exit status unavailable.") from None
            if result.returncode != 0:
               log.flush()
               log.seek(0)
               excerpt = output_excerpt(log.read())
               raise RuntimeError(f"Stage 01 command {args[0]} failed (exit status {result.returncode}); "
                                  f"combined stdout/stderr evidence: {buildLog}.\n{excerpt}")
            if self.verbose:
               log.flush()
               position = log.tell()
               log.seek(0)
               self.progress(f"Stage 01 command {args[0]} exited 0; combined output:\n"
                             f"{output_excerpt(log.read(), 12000)}")
               log.seek(position)
      self.require("QMYSQL loadable: yes" in buildLog.read_text(encoding="utf-8"),
                   "The build report does not confirm a loadable native QMYSQL plugin.")
      archive = checked_process(["git", "archive", "--format=tar", LEGACY_PIN], cwd=REPO,
                                tag="Stage 01 legacy source archive", evidence=self.evidence).stdout
      legacySource = BASE / "legacy-source"
      legacySource.mkdir()
      with tarfile.open(fileobj=__import__("io").BytesIO(archive), mode="r:") as bundle:
         root = legacySource.resolve()
         for member in bundle.getmembers():
            target = (legacySource / member.name).resolve()
            self.require(target == root or root in target.parents, "Legacy source archive contains an unsafe path.")
            self.require(member.isfile() or member.isdir(), "Legacy source archive contains a non-regular entry.")
            if member.isdir():
               target.mkdir(parents=True, exist_ok=True)
            else:
               target.parent.mkdir(parents=True, exist_ok=True)
               source = bundle.extractfile(member)
               self.require(source is not None, "Cannot read the archived legacy source.")
               with target.open("xb") as output:
                  shutil.copyfileobj(source, output)
      legacyBuild = BASE / "legacy-build"
      legacyBuildLog = self.evidence / "legacy-build.log"
      with legacyBuildLog.open("x+b") as log:
         for args in (["cmake", "-G", "Ninja", "-S", str(legacySource), "-B", str(legacyBuild),
                       "-DCMAKE_BUILD_TYPE=Debug", "-DBUILD_TESTING=OFF"],
                      ["cmake", "--build", str(legacyBuild), "--parallel", "2", "--target",
                       "TaskCompassMigrate", "TaskCompass"]):
            self.record_command(args)
            try:
               result = subprocess.run(args, cwd=REPO, env=env, stdout=log, stderr=subprocess.STDOUT)
            except OSError as error:
               raise RuntimeError(f"Stage 01 historical build could not start: {args[0]}: {error}; "
                                  f"combined stdout/stderr evidence: {self.evidence / 'legacy-build.log'}; "
                                  "exit status unavailable.") from None
            if result.returncode != 0:
               log.flush()
               log.seek(0)
               excerpt = output_excerpt(log.read())
               raise RuntimeError(f"Stage 01 historical build command {args[0]} failed "
                                  f"(exit status {result.returncode}); combined stdout/stderr evidence: "
                                  f"{legacyBuildLog}.\n{excerpt}")
            if self.verbose:
               log.flush()
               position = log.tell()
               log.seek(0)
               self.progress(f"Stage 01 historical build command {args[0]} exited 0; combined output:\n"
                             f"{output_excerpt(log.read(), 12000)}")
               log.seek(position)
      preview = checked_process([self.binary, "--print-migration", "4"], cwd=REPO,
                                tag="Stage 01 embedded migration preview", evidence=self.evidence).stdout
      self.save("004-preview.sql", preview)
      self.require(preview == (REPO / "migrations/mariadb/004_AllocationsAndPreferences.sql").read_bytes(),
                   "Embedded migration 004 bytes differ from reviewed SQL.")
      self.save("binary-hashes.json", json.dumps({
         "TaskCompassMigrate.exe": digest(self.binary), "TaskCompass.exe": digest(BASE / "build/TaskCompass.exe"),
         "legacy-TaskCompassMigrate.exe": digest(self.legacyBinary),
         "legacy-TaskCompass.exe": digest(self.legacyDesktop),
         "migration004": digest(REPO / "migrations/mariadb/004_AllocationsAndPreferences.sql")},
         indent=3, sort_keys=True) + "\n")
      report = ["bash", str(REPO / "scripts/environment-report.sh"), "--build-dir", str(build),
                "--output-dir", str(self.evidence), "--context", "phase14-stage-c-windows-build"]
      self.capture("environment-report", report, env=env)
      self.state["buildRevision"] = self.state["sourceRevision"]
      self.save_state()

   def ready(self, expectedStage):
      sourceRevision = self.state.get("sourceRevision")
      buildRevision = self.state.get("buildRevision")
      self.require(sourceRevision and buildRevision,
                   "Source/build review pins are missing; preserve evidence and stop.")
      currentPin = self.assert_run_pin()
      self.require(checked_process(["git", "merge-base", "--is-ancestor", buildRevision, currentPin],
                                   cwd=REPO, tag="Stage readiness build ancestry check",
                                   evidence=self.evidence).returncode == 0,
                   "Current source is not descended from the reviewed native build pin.")
      self.require(checked_process(["git", "merge-base", "--is-ancestor", sourceRevision, currentPin],
                                   cwd=REPO, tag="Stage readiness source checkpoint ancestry check",
                                   evidence=self.evidence).returncode == 0,
                   "Current source does not descend from the stored source checkpoint.")
      changedSinceBuild = git_changed_paths(buildRevision, currentPin)
      self.require(not (changedSinceBuild - APPROVED_SOURCE_CHANGES),
                   f"Current source adds unreviewed paths since the native build: "
                   f"{sorted(changedSinceBuild - APPROVED_SOURCE_CHANGES)}")
      self.require(self.status(expectedStage).get("status") == "RUNNING", "Stage state is not RUNNING.")
      self.setup_adapter()
      binaryHashes = self.verify_stage01_artifacts()
      self.require(binaryHashes["migration004"] == digest(REPO / MIGRATION_004_PATH),
                   "Stage 01 Migration 004 evidence differs from the current SQL.")
      if currentPin != sourceRevision:
         changedSinceSource = git_changed_paths(sourceRevision, currentPin)
         self.require(not (changedSinceSource - APPROVED_SOURCE_CHANGES),
                      f"Source checkpoint transition contains unreviewed paths: "
                      f"{sorted(changedSinceSource - APPROVED_SOURCE_CHANGES)}")
         self.save("source-checkpoint-transition.json", json.dumps({
            "from": sourceRevision, "to": currentPin,
            "changedPaths": sorted(changedSinceSource),
            "buildRevision": buildRevision,
            "Stage01BinariesAndMigrationVerified": True,
         }, indent=3, sort_keys=True) + "\n")
         self.state["sourceRevision"] = currentPin
         self.save_state()
      self.load_secrets()

   def stage02(self):
      self.setup_adapter()
      self.require(self.state["sourceRevision"] == self.state["buildRevision"],
                   "Stage 01 source revision does not match this provisioning run.")
      currentPin = checked_process(["git", "rev-parse", "HEAD"], cwd=REPO,
                                   tag="Stage 02 Git revision check", evidence=self.evidence).stdout.decode("ascii").strip()
      self.require(currentPin == self.state["sourceRevision"], "Source revision changed after Stage 01.")
      currentStatus = checked_process(["git", "status", "--porcelain", "--untracked-files=all"], cwd=REPO,
                                      tag="Stage 02 Git checkout check", evidence=self.evidence).stdout
      self.require(not currentStatus, "Checkout has uncommitted changes after Stage 01.")
      stamp = self.adapter.discover()
      self.require(stamp == self.db.load(BASE / "installation.json"), "MariaDB installation changed after Stage 01.")
      for port in PORTS:
         self.require(not self.adapter.listener(port), f"Approved port {port} is already occupied.")
      self.require(not json.loads(self.adapter.ps("fixture-processes", BASE)),
                   "A MariaDB process already references the new fixture root.")
      admin = self.adapter.account_secret("one administrator password reused only by these isolated fixtures")
      service = self.adapter.account_secret("one application password reused only by these isolated fixtures")
      self.adminPassword = admin
      self.fixturePassword = service
      self.adapter.DIAGNOSTIC_SECRETS = self.secret_values()
      self.adapter.account_secret = lambda _purpose: self.adminPassword
      self.vault = self.vaultModule.SecretVault(VAULT_PATH)
      self.vault.create({"isolatedAdministrator": admin, "fixtureAccounts": service})
      self.state["credentialVaultSha256"] = digest(VAULT_PATH)
      self.save_state()
      self.save("credential-vault-sha256.txt", self.state["credentialVaultSha256"] + "\n")
      fixtureRoot = BASE / "f"
      self.adapter.protected_new(fixtureRoot)
      self.state["fixtureGenerations"] = {str(port): "f" for port in PORTS}
      self.save_state()
      self.provision_fixture_set(fixtureRoot)

   def provision_fixture_set(self, fixtureRoot, ports=PORTS, *, final=True):
      generation = fixtureRoot.relative_to(BASE).as_posix()
      for port in ports:
         self.provision_fixture_checkpoint(fixtureRoot, generation, port)
      if not final:
         return
      representative = self.db.load(self.generation_root(34140) / "34140" / "phase14-provisioned.json")
      self.save("server-evidence.tsv",
                f"SERVER\t{representative['serverVersion']}\twindows\t34140\t{SCHEMA}\n")
      report = ["bash", str(REPO / "scripts/environment-report.sh"), "--build-dir", str(BASE / "build"),
                "--output-dir", str(self.evidence), "--context", "phase14-stage-c-windows-fixtures",
                "--server-evidence", str(self.evidence / "server-evidence.tsv")]
      self.capture("environment-report", report, env=self.db.CLIENT_ENV)

   def provision_fixture_checkpoint(self, generationRoot, generation, port):
      target = generationRoot / str(port)
      currentGeneration = self.state.get("fixtureGenerations", {}).get(str(port))
      if currentGeneration:
         mappedRoot = self.checked_generation_root(currentGeneration)
         mappedTarget = mappedRoot / str(port)
      else:
         mappedRoot = generationRoot
         mappedTarget = target

      marker = mappedTarget / "phase14-provisioned.json"
      self.require(not mappedTarget.is_symlink(),
                   f"Fixture {port} target is a symbolic link; preserve and inspect it.")
      if marker.is_file() and not marker.is_symlink():
         self.progress(f"Port {port}: checking sealed completion marker and reauthenticating existing fixture.")
         self.verify_existing_fixture(port)
         self.save(f"fixture-{port}-checkpoint-reused.json", json.dumps(
            {"port": port, "generation": currentGeneration or generation,
             "markerSha256": digest(marker), "result": "verified-existing"},
            indent=3, sort_keys=True) + "\n")
         return

      if mappedTarget.exists() or mappedTarget.is_symlink():
         # Preserve every failed attempt and retry only this port in a new
         # private child generation under the explicitly approved g03 root.
         self.require(generation == "g03" and (BASE / "g03").is_dir(),
                      f"Incomplete fixture {port} at {mappedTarget}; preserve it and request recovery review.")
         priorGeneration = currentGeneration or generation
         mappedRoot = self.next_g03_attempt(port)
         currentGeneration = mappedRoot.relative_to(BASE).as_posix()
         self.state["fixtureGenerations"][str(port)] = currentGeneration
         self.state.setdefault("fixtureGenerationHistory", []).append({
            "port": port, "from": priorGeneration, "to": currentGeneration,
            "reason": "preserved incomplete per-port attempt; continue within approved g03 recovery"})
         self.save_state()
         mappedTarget = mappedRoot / str(port)

      if not currentGeneration:
         self.state["fixtureGenerations"][str(port)] = generation
         self.save_state()
      self.progress(f"Port {port}: provisioning new private attempt at {mappedTarget}; prior attempts are preserved.")
      self.create_fixture(mappedRoot, port)
      marker = mappedTarget / "phase14-provisioned.json"
      self.require(marker.is_file() and not marker.is_symlink(),
                   f"Fixture {port} did not produce its completion marker: {marker}")
      self.save(f"fixture-{port}-checkpoint.json", json.dumps(
         {"port": port, "generation": currentGeneration or generation,
          "markerSha256": digest(marker), "result": "initialized-authenticated-and-validated"},
         indent=3, sort_keys=True) + "\n")
      self.save_state()

   def next_g03_attempt(self, port):
      replacements = BASE / "g03" / "replacements"
      if replacements.exists():
         self.adapter.private(replacements)
      else:
         replacements.mkdir()
         self.adapter.private(replacements)
      pattern = re.compile(rf"{port}-attempt-(\d+)")
      indexes = []
      for child in replacements.iterdir():
         self.require(not child.is_symlink() and child.is_dir(),
                      f"Unexpected replacement fixture entry; preserve it: {child}")
         match = pattern.fullmatch(child.name)
         self.require(match is not None,
                      f"Unexpected replacement fixture name; preserve it: {child}")
         indexes.append(int(match.group(1)))
      index = max(indexes, default=0) + 1
      attempt = replacements / f"{port}-attempt-{index:02d}"
      self.adapter.protected_new(attempt)
      return attempt

   def checked_generation_root(self, generation):
      self.require(isinstance(generation, str)
                   and re.fullmatch(r"(?:f|g02|g03|g06|g08)(?:/replacements/\d+-attempt-\d+)?",
                                    generation) is not None,
                   f"Unrecognized fixture generation mapping: {generation!r}")
      root = BASE / generation
      self.require(root.resolve(strict=False).is_relative_to(BASE.resolve(strict=False)),
                   "Fixture generation path escaped the evidence root.")
      for parent in [root, *root.parents]:
         if parent == BASE.parent:
            break
         self.require(not parent.is_symlink(), f"Fixture generation path contains a symbolic link: {parent}")
      return root

   def verify_existing_fixture(self, port):
      instance = self.fixture(port)
      marker = self.db.load(instance.root / "phase14-provisioned.json")
      self.require(marker.get("port") == port and marker.get("schema") == schema_for_port(port)
                   and marker.get("datadir") == str(instance.data)
                   and marker.get("generation") == instance.root.parent.name,
                   f"Fixture {port} checkpoint marker identity differs.")
      adminIdentity = instance.identify(admin=True)
      self.require(adminIdentity == marker.get("adminIdentity"),
                   f"Fixture {port} administrator authentication changed.")
      for account, identity in marker.get("accounts", {}).items():
         self.require(instance.identify(account, self.fixturePassword) == identity,
                      f"Fixture {port} account authentication changed for {account}.")
      self.require(instance.sql("SELECT COUNT(*) FROM information_schema.SCHEMATA WHERE SCHEMA_NAME='test';",
                                admin=True, schema=False).strip() == "0",
                   f"Fixture {port} default test schema reappeared.")
      publicGrants = instance.sql("SHOW GRANTS FOR PUBLIC;", admin=True, schema=False)
      self.require(not self.provision.hasDefaultPublicTestGrants(publicGrants),
                   f"Fixture {port} default PUBLIC test grants reappeared.")
      return instance

   def diagnose_stage02_grants(self):
      self.check_platform()
      self.load_state()
      record = self.status(2)
      self.require(record.get("status") == "FAIL"
                   and "Unexpected grants for taskcompass_phase14_migrate in taskcompass_phase14_test"
                   in record.get("reason", ""),
                   "This diagnostic is limited to the recorded Stage 02 writer-grant failure.")
      self.require(not self.lockPath.exists() and not self.lockPath.is_symlink(),
                   "An active/interrupted stage lock exists; preserve it and stop.")
      self.require(self.state.get("buildRevision") == self.state.get("sourceRevision"),
                   "Stage 01 build and original fixture source revisions differ.")
      self.assert_run_pin()
      self.setup_adapter()
      installation = self.db.load(BASE / "installation.json")
      self.require(self.adapter.discover() == installation,
                   "Installed MariaDB binaries changed since Stage 01.")
      self.load_secrets()
      self.require(self.state.get("fixtureGenerations", {}).get("34140") == "f",
                   "The recorded Stage 02 fixture generation for port 34140 differs.")
      self.db.SCHEMA = schema_for_port(34140)
      instance = self.adapter.WindowsInstance(self.generation_root(34140), 34140)
      instance.admin_secret = self.adminPassword
      self.require(not (instance.root / "phase14-provisioned.json").exists(),
                   "Port 34140 has a completed fixture marker; this diagnostic does not apply.")
      expectedIdentity = self.db.load(instance.root / f"{WRITER}-identity.json")
      observedIdentity = instance.identify(WRITER, self.fixturePassword)
      self.require(observedIdentity == expectedIdentity,
                   "Authenticated writer identity differs from the preserved pre-failure identity.")
      self.adapter.closed_clients(34140)
      grantText = instance.sql("SHOW GRANTS;", WRITER, self.fixturePassword)
      self.adapter.closed_clients(34140)
      diagnosticName = "grant-diagnostic-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
      diagnosticRoot = self.stage_path(2) / diagnosticName
      diagnosticRoot.mkdir(exist_ok=False)
      self.db.save(diagnosticRoot / "identity.json", observedIdentity)
      self.db.new_file(diagnosticRoot / "show-grants-redacted.txt",
                       self.provision.redactGrantOutput(grantText))
      try:
         normalized = self.provision.verifyGrants(grantText, WRITER, SCHEMA, GRANTS[WRITER])
      except RuntimeError as error:
         try:
            normalized = self.provision.verifyWindowsStage02DefaultTestGrants(
               grantText, WRITER, SCHEMA, GRANTS[WRITER])
         except RuntimeError:
            self.db.new_file(diagnosticRoot / "result.txt", f"FAIL\n{error}\n")
            raise
         self.db.new_file(diagnosticRoot / "result.txt",
                          "CONFIRMED_DEFAULT_PUBLIC_TEST_GRANTS\n" + normalized)
         print("Read-only diagnostic confirmed MariaDB's default PUBLIC grants on test/test_%.")
         print("Stage C, Step 2 remains FAIL; replacement requires separate approval.")
         print(f"Redacted evidence: {diagnosticRoot}")
         return
      self.db.new_file(diagnosticRoot / "result.txt", "PASS\n" + normalized)
      print("Read-only grant diagnostic PASS for isolated port 34140.")
      print(f"Redacted evidence: {diagnosticRoot}")

   def recover_stage02_default_public_grants(self):
      self.check_platform()
      self.load_state()
      failure = self.status(2)
      self.require(failure.get("status") == "FAIL"
                   and "Unexpected grants for taskcompass_phase14_migrate in taskcompass_phase14_test"
                   in failure.get("reason", ""),
                   "Recovery is limited to the recorded Stage 02 writer-grant failure.")
      self.require(not self.lockPath.exists() and not self.lockPath.is_symlink(),
                   "An active/interrupted stage lock exists; preserve it and stop.")
      oldRevision = self.state.get("sourceRevision")
      self.require(self.state.get("buildRevision") == oldRevision,
                   "Stage 01 build and original fixture revisions differ.")
      newRevision = self.assert_run_pin()
      diff = git_changed_paths(oldRevision, newRevision)
      unreviewed = diff - APPROVED_SOURCE_CHANGES
      self.require(not unreviewed,
                   f"Stage 02 recovery source contains unreviewed changes: {sorted(unreviewed)}")
      self.setup_adapter()
      installation = self.db.load(BASE / "installation.json")
      self.require(self.adapter.discover() == installation,
                   "Installed MariaDB binaries changed since Stage 01.")
      self.load_secrets()
      binaryHashes = self.verify_stage01_artifacts()
      self.require(self.state.get("fixtureGenerations", {}).get("34140") == "f"
                   and set(self.state.get("fixtureGenerations", {}).values()) == {"f"},
                   "The failed fixture generation map differs from the reviewed Stage 02 stop.")
      diagnosticDirectories = sorted(path for path in self.stage_path(2).glob("grant-diagnostic-*")
                                     if path.is_dir() and not path.is_symlink())
      self.require(diagnosticDirectories,
                   "Run and preserve the read-only Stage 02 grant diagnostic before recovery.")
      diagnosticRoot = diagnosticDirectories[-1]
      diagnosticResult = (diagnosticRoot / "result.txt").read_text(encoding="utf-8")
      self.require(diagnosticResult.startswith("CONFIRMED_DEFAULT_PUBLIC_TEST_GRANTS\n"),
                   "Latest grant diagnostic did not confirm the known installer PUBLIC grants.")
      priorGrantText = (diagnosticRoot / "show-grants-redacted.txt").read_text(encoding="utf-8")
      self.provision.verifyWindowsStage02DefaultTestGrants(
         priorGrantText, WRITER, SCHEMA, GRANTS[WRITER])

      schemaBefore = self.db.SCHEMA
      self.db.SCHEMA = SCHEMA
      oldInstance = self.adapter.WindowsInstance(self.generation_root(34140), 34140)
      oldInstance.admin_secret = self.adminPassword
      self.require(not (oldInstance.root / "phase14-provisioned.json").exists(),
                   "The failed fixture has an unexpected completion marker.")
      oldInstance.guard()
      writerIdentityPath = oldInstance.root / f"{WRITER}-identity.json"
      expectedWriterIdentity = self.db.load(writerIdentityPath)
      actualWriterIdentity = oldInstance.identify(WRITER, self.fixturePassword)
      self.require(actualWriterIdentity == expectedWriterIdentity,
                   "The failed fixture writer identity changed.")
      adminIdentity = oldInstance.identify(admin=True)
      currentGrantText = oldInstance.sql("SHOW GRANTS;", WRITER, self.fixturePassword)
      self.require(self.provision.redactGrantOutput(currentGrantText) == priorGrantText,
                   "Current failed-fixture grants differ from the preserved diagnostic.")
      self.provision.verifyWindowsStage02DefaultTestGrants(
         currentGrantText, WRITER, SCHEMA, GRANTS[WRITER])
      self.adapter.closed_clients(34140)
      for port in range(34141, 34155):
         self.require(not self.adapter.listener(port),
                      f"Unexpected listener on approved fixture port {port}; stop and preserve state.")
      processes = json.loads(self.adapter.ps("fixture-processes", BASE))
      if isinstance(processes, dict):
         processes = [processes]
      pid = int(oldInstance.pid.read_text(encoding="utf-8").strip())
      self.require(processes == [{"ProcessId": pid}],
                   "Unexpected server process references the fixture root.")
      self.require(not (BASE / "g02").exists() and not (BASE / "g02").is_symlink(),
                   "Replacement generation g02 already exists; preserve and inspect it.")

      recoveryName = "02-replacement-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
      recoveryEvidence = BASE / "evidence" / recoveryName
      recoveryEvidence.mkdir(exist_ok=False)
      self.evidence = recoveryEvidence
      priorEvidence = {path.relative_to(self.stage_path(2)).as_posix(): digest(path)
                       for path in sorted(self.stage_path(2).rglob("*"))
                       if path.is_file() and not path.is_symlink()}
      self.db.save(recoveryEvidence / "prior-stage02-evidence-sha256.json", priorEvidence)
      self.db.save(recoveryEvidence / "preserved-writer-identity.json", actualWriterIdentity)
      self.db.save(recoveryEvidence / "preserved-admin-identity.json", adminIdentity)
      self.db.save(recoveryEvidence / "source-transition.json", {
         "from": oldRevision, "to": newRevision, "changedPaths": sorted(diff),
         "Stage01BinaryHashesVerified": True,
         "embeddedMigration004Verified": True,
      })
      self.db.new_file(recoveryEvidence / "replacement-plan.txt",
                       "Preserve generation f; replace only the verified failed listener at 34140; "
                       "provision generation g02 on loopback ports 34140-34154.\n")

      priorFailures = list(failure.get("priorFailures", []))
      priorFailures.append({key: failure[key] for key in
                            ("status", "startedAt", "finishedAt", "reason") if key in failure})
      self.state.setdefault("fixtureGenerationHistory", []).append(
         {"from": "f", "to": "g02", "reason": "approved Stage 02 PUBLIC-grant fixture replacement"})
      self.state["fixtureGenerations"] = {str(port): "g02" for port in PORTS}
      self.state["sourceRevision"] = newRevision
      self.state["buildRevision"] = newRevision
      self.state["stages"]["2"] = {
         "status": "RUNNING", "startedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
         "priorFailures": priorFailures, "evidenceDirectory": recoveryName,
      }
      self.lockPath.mkdir()
      with (self.lockPath / "owner.json").open("x", encoding="utf-8", newline="\n") as stream:
         json.dump({"stage": 2, "processId": os.getpid(), "sourceRevision": newRevision}, stream)
         stream.write("\n")
      self.save_state()

      self.save("shutdown-34140.sql", "SHUTDOWN;\n")
      oldInstance.sql("SHUTDOWN;", admin=True, schema=False)
      shutdownCommandReturned = True
      for _ in range(120):
         processes = json.loads(self.adapter.ps("fixture-processes", BASE))
         if isinstance(processes, dict):
            processes = [processes]
         if shutdown_confirmed(shutdownCommandReturned, bool(self.adapter.listener(34140)), oldInstance.pid.exists(),
                               len(processes)):
            break
         time.sleep(0.25)
      else:
         raise RuntimeError("Failed fixture did not shut down cleanly; preserve generation f.")
      consoleLog = oldInstance.root / "launcher.log"
      serverLog = oldInstance.root / "server.log"
      rawConsoleLog = read_safe_log(consoleLog)
      rawServerLog = read_optional_safe_log(serverLog)
      self.progress(f"Fixture 34140 shutdown logs: launcher.log captured ({len(rawConsoleLog)} bytes); "
                    f"server.log {'captured' if rawServerLog is not None else 'absent (optional with --console)' }.")
      self.save("shutdown-34140-launcher.log", rawConsoleLog)
      if rawServerLog is not None:
         self.save("shutdown-34140-server.log", rawServerLog)
      logObservation = shutdown_log_observation(rawConsoleLog)
      logObservation["shutdownLogSource"] = "launcher.log (--console redirects messages to stdout/stderr)"
      logObservation["serverLogPresent"] = rawServerLog is not None
      logObservation["serverLogShutdownCompleteMarkerPresent"] = \
         shutdown_log_observation(rawServerLog)["shutdownCompleteMarkerPresent"] if rawServerLog is not None else False
      self.require(logObservation["shutdownCompleteMarkerPresent"],
                   "Console launcher log lacks a normal shutdown marker; preserve generation f and inspect captured logs.")
      logObservation.update({"shutdownCommandReturned": True, "listenerAbsent": True,
                             "pidFileAbsent": True, "fixtureProcessAbsent": True})
      self.db.save(self.evidence / "shutdown-34140-observation.json", logObservation)
      if logObservation["lastLine"]:
         self.save("shutdown-34140.txt", logObservation["lastLine"] + "\n")
      replacementRoot = BASE / "g02"
      self.adapter.protected_new(replacementRoot)
      self.adapter.private(replacementRoot)
      self.provision_fixture_set(replacementRoot)
      self.db.SCHEMA = schemaBefore
      self.finish(2, "PASS")
      print("Stage C, Step 2 replacement PASS. Original failed generation f is preserved.")
      self.print_summary()

   def resume_stage02_after_shutdown(self):
      self.check_platform()
      self.load_state()
      record = self.status(2)
      self.require(record.get("status") == "RUNNING",
                   "Interrupted Stage 02 is not in the expected post-shutdown RUNNING checkpoint.")
      priorFailures = record.get("priorFailures", [])
      self.require(any(item.get("status") == "FAIL"
                       and "Unexpected grants for taskcompass_phase14_migrate in taskcompass_phase14_test"
                       in item.get("reason", "") for item in priorFailures),
                   "The interrupted Stage 02 record lacks the reviewed writer-grant failure.")
      self.require(record.get("resumeCheckpoint") == "stopped-fixture-observed",
                   "Stage 02 is not at the reviewed stopped-fixture continuation checkpoint.")
      generations = self.state.get("fixtureGenerations", {})
      self.require(set(generations) == {str(port) for port in PORTS}
                   and set(generations.values()) == {"g02"},
                   "The recorded replacement generation is not g02; preserve and inspect state.")
      interruptedRevision = self.state.get("sourceRevision")
      self.require(self.state.get("buildRevision") == interruptedRevision,
                   "The interrupted recovery source/build revisions differ; preserve and inspect state.")
      newRevision = self.assert_run_pin()
      continuationChanges = git_changed_paths(interruptedRevision, newRevision)
      unreviewed = continuationChanges - APPROVED_SOURCE_CHANGES
      self.require(not unreviewed,
                   f"Continuation contains unreviewed changes: {sorted(unreviewed)}")
      self.require(self.lockPath.is_dir() and not self.lockPath.is_symlink(),
                   "The interrupted Stage 02 recovery lock is missing or unsafe.")
      ownerPath = self.lockPath / "owner.json"
      self.require(ownerPath.is_file() and not ownerPath.is_symlink(),
                   "The interrupted Stage 02 recovery owner record is missing or unsafe.")
      priorOwner = self.db.load(ownerPath) if self.db is not None else json.loads(
         ownerPath.read_text(encoding="utf-8"))
      priorProcessId = int(priorOwner.get("processId", 0))
      self.require(priorOwner.get("stage") == 2
                   and priorOwner.get("sourceRevision") == interruptedRevision
                   and priorProcessId > 1,
                   "The active-stage lock does not identify the interrupted Stage 02 recovery.")

      self.setup_adapter()
      processState = json.loads(self.adapter.ps("process-status", port=priorProcessId))
      self.require(processState.get("exists") is False
                   and processState.get("processId") == priorProcessId,
                   "The prior recovery process is still running or its exit cannot be confirmed.")
      installation = self.db.load(BASE / "installation.json")
      self.require(self.adapter.discover() == installation,
                   "Installed MariaDB binaries changed since Stage 01.")
      self.load_secrets()
      self.verify_stage01_artifacts()

      recoveryName = record.get("evidenceDirectory", "")
      relative = Path(recoveryName)
      self.require(not relative.is_absolute() and len(relative.parts) == 1
                   and re.fullmatch(r"02-replacement-\d{8}T\d{6}Z", recoveryName) is not None,
                   "The interrupted recovery evidence path is not the reviewed Stage 02 path.")
      recoveryEvidence = BASE / "evidence" / relative
      self.require(recoveryEvidence.is_dir() and not recoveryEvidence.is_symlink(),
                   "The interrupted recovery evidence directory is missing or unsafe.")
      requiredEvidence = ("prior-stage02-evidence-sha256.json", "preserved-writer-identity.json",
                         "preserved-admin-identity.json", "source-transition.json",
                         "replacement-plan.txt", "shutdown-34140.sql")
      for name in requiredEvidence:
         path = recoveryEvidence / name
         self.require(path.is_file() and not path.is_symlink(),
                      f"Interrupted recovery evidence is missing or unsafe: {name}")
      self.require(not (recoveryEvidence / "shutdown-34140.txt").exists()
                   and not (recoveryEvidence / "shutdown-34140.txt").is_symlink(),
                   "Shutdown log evidence exists, so the interrupted point differs from the reviewed failure.")
      self.require((recoveryEvidence / "shutdown-34140.sql").read_text(encoding="utf-8") == "SHUTDOWN;\n",
                   "The recorded shutdown command differs from the reviewed operation.")
      transition = self.db.load(recoveryEvidence / "source-transition.json")
      originalRevision = transition.get("from")
      originalChanges = git_changed_paths(originalRevision, interruptedRevision)
      self.require(transition.get("to") == interruptedRevision
                   and transition.get("Stage01BinaryHashesVerified") is True
                   and transition.get("embeddedMigration004Verified") is True
                   and set(transition.get("changedPaths", [])) == originalChanges
                   and not (originalChanges - APPROVED_SOURCE_CHANGES),
                   "The interrupted recovery source transition differs from the reviewed transition.")

      priorStage02Evidence = self.db.load(recoveryEvidence / "prior-stage02-evidence-sha256.json")
      actualStage02Evidence = {
         path.relative_to(self.stage_path(2)).as_posix(): digest(path)
         for path in sorted(self.stage_path(2).rglob("*")) if path.is_file() and not path.is_symlink()}
      self.require(priorStage02Evidence == actualStage02Evidence,
                   "Stage 02 diagnostic evidence changed after the interrupted recovery snapshot.")
      priorResumeEvidence = {}
      for directoryName in record.get("resumeEvidenceDirectories", []):
         resumeRelative = Path(directoryName)
         self.require(not resumeRelative.is_absolute() and len(resumeRelative.parts) == 1
                      and re.fullmatch(r"02-resume-after-shutdown-\d{8}T\d{6}Z-\d+", directoryName)
                      is not None,
                      "A prior continuation evidence path is unsafe; preserve and inspect state.")
         resumeDirectory = BASE / "evidence" / resumeRelative
         self.require(resumeDirectory.is_dir() and not resumeDirectory.is_symlink(),
                      "Prior continuation evidence is missing or unsafe.")
         resumeFiles = sorted(resumeDirectory.rglob("*"))
         self.require(all(not path.is_symlink() for path in resumeFiles),
                      "Prior continuation evidence contains a symbolic link.")
         priorResumeEvidence[directoryName] = {
            path.relative_to(resumeDirectory).as_posix(): digest(path)
            for path in resumeFiles if path.is_file()}
      failedRoot = BASE / "f"
      self.adapter.private(BASE)
      self.adapter.private(failedRoot)
      failedInstance = self.adapter.WindowsInstance(failedRoot, 34140)
      failedInstance.check_config()
      self.require(not (failedInstance.root / "phase14-provisioned.json").exists()
                   and not failedInstance.pid.exists() and not failedInstance.pid.is_symlink(),
                   "The preserved failed fixture has an unexpected marker or PID file.")
      writerIdentity = self.db.load(failedInstance.root / f"{WRITER}-identity.json")
      self.require(writerIdentity == self.db.load(recoveryEvidence / "preserved-writer-identity.json"),
                   "The preserved failed fixture writer identity differs from recovery evidence.")
      self.require(not (BASE / "g02").exists() and not (BASE / "g02").is_symlink(),
                   "Replacement generation g02 already exists; preserve and inspect it.")
      for port in PORTS:
         self.require(not self.adapter.listener(port),
                      f"Unexpected listener on approved fixture port {port}; preserve and inspect state.")
      processes = json.loads(self.adapter.ps("fixture-processes", BASE))
      if isinstance(processes, dict):
         processes = [processes]
      self.require(not processes,
                   "A MariaDB process still references the fixture root; preserve and inspect state.")

      self.evidence = BASE / "evidence" / (
         "02-resume-after-shutdown-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
         + f"-{os.getpid()}")
      self.evidence.mkdir(exist_ok=False)
      priorLock = self.db.load(ownerPath)
      self.db.save(self.evidence / "prior-active-stage-owner.json", priorLock)
      consoleLog = failedInstance.root / "launcher.log"
      serverLog = failedInstance.root / "server.log"
      rawConsoleLog = read_safe_log(consoleLog)
      rawServerLog = read_optional_safe_log(serverLog)
      self.progress(f"Preserved fixture shutdown logs: launcher.log captured ({len(rawConsoleLog)} bytes); "
                    f"server.log {'captured' if rawServerLog is not None else 'absent (optional with --console)' }.")
      self.save("shutdown-34140-launcher.log", rawConsoleLog)
      if rawServerLog is not None:
         self.save("shutdown-34140-server.log", rawServerLog)
      observation = shutdown_log_observation(rawConsoleLog)
      observation["shutdownLogSource"] = "launcher.log (--console redirects messages to stdout/stderr)"
      observation["serverLogPresent"] = rawServerLog is not None
      observation["serverLogShutdownCompleteMarkerPresent"] = \
         shutdown_log_observation(rawServerLog)["shutdownCompleteMarkerPresent"] if rawServerLog is not None else False
      observation.update({"priorExecutionReported": "Failed fixture shutdown was not confirmed; preserve generation f.",
                          "shutdownCommandWasAcknowledgedByPriorExecution": True,
                          "listenerAbsent": True, "pidFileAbsent": True, "fixtureProcessAbsent": True,
                          "priorRunnerProcessAbsent": True})
      self.db.save(self.evidence / "shutdown-34140-observation.json", observation)
      resumeDirectory = self.evidence.relative_to(BASE / "evidence").as_posix()
      record.setdefault("resumeEvidenceDirectories", []).append(resumeDirectory)
      record["resumeCheckpoint"] = "stopped-fixture-observed"
      self.save_state()
      print(f"Preserved shutdown evidence: {self.evidence}", flush=True)
      self.require(observation["shutdownCompleteMarkerPresent"],
                   "The preserved console launcher log has no normal shutdown marker; preserve state and request review.")
      self.db.save(self.evidence / "resume-source-transition.json", transition)
      self.db.save(self.evidence / "continuation-source-transition.json", {
         "from": interruptedRevision, "to": newRevision,
         "changedPaths": sorted(continuationChanges),
         "Stage01BinaryHashesReverified": True,
         "Migration004BytesReverified": True,
      })
      self.db.save(self.evidence / "recovered-stage02-evidence-sha256.json", priorStage02Evidence)
      self.db.save(self.evidence / "prior-resume-evidence-sha256.json", priorResumeEvidence)

      owner = {"stage": 2, "processId": os.getpid(), "sourceRevision": newRevision,
               "continuation": "verified-shutdown-before-g02-provisioning"}
      atomic_json(ownerPath, owner)
      record.setdefault("priorEvidenceDirectories", []).append(recoveryName)
      record["resumeCheckpoint"] = "verified-shutdown-before-g02-provisioning"
      self.state["sourceRevision"] = newRevision
      self.state["buildRevision"] = newRevision
      self.save_state()
      replacementRoot = BASE / "g02"
      self.adapter.protected_new(replacementRoot)
      self.adapter.private(replacementRoot)
      self.db.SCHEMA = SCHEMA
      self.provision_fixture_set(replacementRoot)
      self.finish(2, "PASS")
      print("Stage C, Step 2 replacement PASS. Original failed generation f is preserved.")
      self.print_summary()

   def recover_stage02_g03(self):
      try:
         self._recover_stage02_g03()
      except (OSError, RuntimeError, ValueError, KeyError, TypeError, IndexError,
              subprocess.SubprocessError) as error:
         if self.evidence is not None and self.evidence.is_dir() and not self.evidence.is_symlink():
            reportPath = self.save("failure-report.txt", f"Stage 02 g03 recovery stopped.\n{error}\n")
            self.progress(f"STOPPED: {error}. Failure report: {reportPath}")
         if isinstance(self.state, dict):
            record = self.state.get("stages", {}).get("2")
            if record is not None and record.get("status") == "RUNNING":
               record["lastFailure"] = str(error)
               self.save_state()
         raise

   def _recover_stage02_g03(self):
      self.stage = 2
      self.progress("Starting g03 recovery; generations f and g02 are read-only preservation targets.")
      self.check_platform()
      self.progress("Checking Stage 02 interrupted checkpoint and recovery lock.")
      self.load_state()
      record = self.status(2)
      self.require(record.get("status") == "RUNNING",
                   "Stage 02 is not at its preserved interrupted recovery checkpoint.")
      self.require(not self.lockPath.is_symlink() and self.lockPath.is_dir(),
                   "The interrupted Stage 02 recovery lock is missing or unsafe; preserve state.")
      ownerPath = self.lockPath / "owner.json"
      self.require(ownerPath.is_file() and not ownerPath.is_symlink(),
                   "The interrupted recovery owner record is missing or unsafe.")
      previousOwner = json.loads(ownerPath.read_text(encoding="utf-8"))
      previousPid = int(previousOwner.get("processId", 0))
      self.require(previousOwner.get("stage") == 2 and previousPid > 1
                   and previousOwner.get("sourceRevision") == self.state.get("sourceRevision"),
                   "The active-stage lock does not identify the preserved Stage 02 process.")

      interruptedRevision = self.state.get("sourceRevision")
      previousG03 = self.state.get("g03Recovery")
      if previousG03 is None:
         self.require(record.get("resumeCheckpoint") == "verified-shutdown-before-g02-provisioning"
                      and previousOwner.get("continuation") == "verified-shutdown-before-g02-provisioning",
                      "Stage 02 is not at the reviewed post-shutdown, pre-g02-bootstrap checkpoint.")
         generations = self.state.get("fixtureGenerations", {})
         self.require(set(generations) == {str(port) for port in PORTS}
                      and set(generations.values()) == {"g02"},
                      "The preserved fixture generation mapping differs; preserve state for review.")
         self.require(not (BASE / "g03").exists() and not (BASE / "g03").is_symlink(),
                      "Generation g03 already exists without a recovery checkpoint; preserve it.")
      else:
         self.require(previousG03.get("generation") == "g03"
                      and record.get("resumeCheckpoint") == "g03-provisioning"
                      and previousOwner.get("continuation") == "g03-provisioning",
                      "Existing g03 recovery checkpoint differs; preserve state for review.")

      self.setup_adapter()
      self.progress(f"Confirming prior recovery process {previousPid} has exited.")
      processState = json.loads(self.adapter.ps("process-status", port=previousPid))
      self.require(processState.get("exists") is False and processState.get("processId") == previousPid,
                   "The prior recovery process is still active or its exit cannot be confirmed.")
      installation = self.db.load(BASE / "installation.json")
      self.progress("Verifying MariaDB 13.0.2 binaries against the retained Stage 01 installation stamp.")
      self.require(self.adapter.discover() == installation,
                   "Installed MariaDB binaries differ from the retained Stage 01 checkpoint.")
      newRevision = self.assert_run_pin()
      self.progress("Reconciling the published source revision, approved path list, and Migration 004 bytes.")
      changed = git_changed_paths(interruptedRevision, newRevision)
      self.require(not (changed - APPROVED_SOURCE_CHANGES),
                   f"Unreviewed recovery changes since the interrupted pin: {sorted(changed - APPROVED_SOURCE_CHANGES)}")
      self.load_secrets()
      self.progress("Verifying Stage 01 PASS evidence, binaries, and encrypted fixture credentials.")
      binaryHashes = self.verify_stage01_artifacts()
      self.require(binaryHashes["migration004"] == digest(REPO / MIGRATION_004_PATH),
                   "Migration 004 differs from the retained Stage 01 build evidence.")

      self.adapter.private(BASE)
      self.progress("Hashing preserved generations f and g02 before provisioning.")
      preserved = {name: tree_hashes(BASE / name) for name in ("f", "g02")}
      if previousG03 is not None:
         self.require(previousG03.get("preservedTrees") == preserved,
                      "Generation f or partial g02 changed since g03 recovery began.")
         self.adapter.private(BASE / "g03")
      else:
         self.require(record.get("priorFailures") and
                      any(item.get("status") == "FAIL" for item in record["priorFailures"]),
                      "The original Stage 02 failure history is missing.")

      # Validate every existing g03 success checkpoint before deciding which
      # ports remain. A live listener without a sealed success marker is never
      # stopped or reused automatically.
      expectedPids = []
      if previousG03 is not None:
         self.progress("Rechecking successful g03 fixture checkpoints and their live identities.")
         for port in PORTS:
            generation = self.state.get("fixtureGenerations", {}).get(str(port))
            if generation and generation.startswith("g03"):
               target = self.checked_generation_root(generation) / str(port)
               marker = target / "phase14-provisioned.json"
               if marker.is_file() and not marker.is_symlink():
                  instance = self.verify_existing_fixture(port)
                  firstCheckpoint = previousG03.get("firstInstanceValidated", {}).get(str(port))
                  if firstCheckpoint:
                     self.require(firstCheckpoint.get("generation") == generation
                                  and firstCheckpoint.get("markerSha256") == digest(marker),
                                  f"Fixture {port} first-instance checkpoint evidence changed.")
                  expectedPids.append(int(instance.pid.read_text(encoding="utf-8").strip()))
               else:
                  self.require(not self.adapter.listener(port),
                               f"Incomplete g03 fixture {port} has a listener; preserve it and request review.")
      processes = self.adapter.ps("fixture-processes", BASE)
      self.progress("Checking that no unexpected MariaDB process references the rehearsal evidence root.")
      observedProcesses = json.loads(processes)
      if isinstance(observedProcesses, dict):
         observedProcesses = [observedProcesses]
      observedPids = sorted(int(item.get("ProcessId", 0)) for item in observedProcesses)
      self.require(observedPids == sorted(expectedPids),
                   "Unexpected MariaDB process references the rehearsal root; preserve all fixtures.")

      runName = "02-g03-recovery-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) \
         + f"-{os.getpid()}"
      self.evidence = BASE / "evidence" / runName
      self.evidence.mkdir(exist_ok=False)
      self.db.save(self.evidence / "prior-stage02-state.json", self.state)
      self.db.save(self.evidence / "prior-active-stage-owner.json", previousOwner)
      self.db.save(self.evidence / "preserved-generation-hashes.json", preserved)
      self.db.save(self.evidence / "source-transition.json", {
         "from": interruptedRevision, "to": newRevision, "changedPaths": sorted(changed),
         "Stage01EvidenceAndBinariesVerified": True, "Migration004BytesVerified": True,
         "MariaDBInstallationStampVerified": True,
      })
      if previousG03 is None:
         self.adapter.protected_new(BASE / "g03")
         self.state["fixtureGenerations"] = {str(port): "g03" for port in PORTS}
         self.state.setdefault("fixtureGenerationHistory", []).append({
            "from": "g02", "to": "g03",
            "reason": "approved recovery after preserved partial g02 bootstrap failure"})
         self.state["g03Recovery"] = {"generation": "g03", "preservedTrees": preserved,
                                      "startedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                      "history": []}
      recovery = self.state["g03Recovery"]
      recovery.setdefault("history", []).append({"evidenceDirectory": runName,
                                                   "sourceRevision": newRevision,
                                                   "startedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
      self.state["sourceRevision"] = newRevision
      self.state["buildRevision"] = newRevision
      record["status"] = "RUNNING"
      record["resumeCheckpoint"] = "g03-provisioning"
      record["activeRecoveryEvidence"] = runName
      owner = {"stage": 2, "processId": os.getpid(), "sourceRevision": newRevision,
               "continuation": "g03-provisioning"}
      atomic_json(ownerPath, owner)
      self.save_state()

      self.progress(f"Preflight passed. Preparing private g03 generation at {BASE / 'g03'}.")

      generationRoot = BASE / "g03"
      self.adapter.private(generationRoot)
      self.db.SCHEMA = SCHEMA
      if "34140" not in self.state.get("g03Recovery", {}).get("firstInstanceValidated", {}):
         self.progress("First-instance gate: provisioning only loopback port 34140.")
         self.provision_fixture_set(generationRoot, (34140,), final=False)
         firstMarker = self.db.load(self.generation_root(34140) / "34140" / "phase14-provisioned.json")
         self.require(firstMarker.get("port") == 34140
                      and firstMarker.get("generation") == self.generation_root(34140).name,
                      "The isolated 34140 validation checkpoint does not identify g03.")
         recovery.setdefault("firstInstanceValidated", {})["34140"] = {
            "generation": self.state["fixtureGenerations"]["34140"],
            "markerSha256": digest(self.generation_root(34140) / "34140" / "phase14-provisioned.json")}
         self.db.save(self.evidence / "first-instance-34140-validated.json",
                      recovery["firstInstanceValidated"]["34140"])
         self.save_state()
         self.progress("Port 34140 passed initializer, bootstrap, startup, authentication, SQL mode, "
                       "grant, schema, and identity checks; continuing with ports 34141–34154.")
      else:
         self.progress("Port 34140 has a prior sealed success checkpoint; it was revalidated above.")
      self.provision_fixture_set(generationRoot, PORTS[1:])
      self.require(set(self.state["fixtureGenerations"]) == {str(port) for port in PORTS}
                   and all(value == "g03" or value.startswith("g03/")
                           for value in self.state["fixtureGenerations"].values()),
                   "Final g03 fixture generation mappings are incomplete.")
      self.require({name: tree_hashes(BASE / name) for name in ("f", "g02")} == preserved,
                   "Preserved generation f or partial g02 changed during recovery.")
      self.progress("All 15 fixture identities passed; preserved generation hashes still match.")
      recovery["completedAt"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
      recovery["result"] = "PASS"
      self.save_state()
      self.finish(2, "PASS")
      print("Stage C, Step 2 g03 recovery PASS. Generations f and g02 remain preserved.")
      self.print_summary()

   def create_fixture(self, generationRoot, port):
      self.setup_adapter()
      db = self.db
      db.SCHEMA = schema_for_port(port)
      instance = self.adapter.WindowsInstance(generationRoot, port)
      self.require(not instance.root.exists() and not instance.root.is_symlink(),
                   f"Fixture directory already exists for {port}; preserve it.")
      self.progress(f"Port {port}: beginning isolated initialization and bootstrap sequence.")
      self.save(f"bootstrap-{port}-redacted.sql", WINDOWS_FIXTURE_BOOTSTRAP_SQL)
      instance.provision(bootstrap_sql=WINDOWS_FIXTURE_BOOTSTRAP_SQL,
                         admin_secret=self.adminPassword)
      instance.admin_secret = self.adminPassword
      self.progress(f"Port {port}: checking root identity, datadir, version, SQL modes, and constraint enforcement.")
      adminIdentity = instance.identify(admin=True)
      self.progress(f"Port {port}: checking that MariaDB's default test schema is absent.")
      testDatabase = instance.sql(
         "SELECT COUNT(*) FROM information_schema.SCHEMATA WHERE SCHEMA_NAME='test';",
         admin=True, schema=False)
      self.save(f"fixture-test-schema-count-{port}.txt", testDatabase + "\n")
      self.require(testDatabase.strip() == "0",
                   f"Default test database remains on fixture {port}; observed count {testDatabase.strip()!r}; "
                   f"fixture evidence {instance.root}.")
      publicGrants = instance.sql("SHOW GRANTS FOR PUBLIC;", admin=True, schema=False)
      self.save(f"fixture-public-grants-{port}.txt", self.provision.redactGrantOutput(publicGrants))
      self.progress(f"Port {port}: checking PUBLIC grants before creating the scoped rehearsal accounts.")
      self.require(not self.provision.hasDefaultPublicTestGrants(publicGrants),
                   f"Default PUBLIC test-database grants remain on fixture {port}; "
                   f"redacted grant evidence {self.evidence / f'fixture-public-grants-{port}.txt'}.")
      accounts = [(LEGACY_USER, GRANTS[LEGACY_USER]), (LEGACY_APP, GRANTS[LEGACY_APP])] \
         if port == 34153 else [(WRITER, GRANTS[WRITER]), (READER, GRANTS[READER])]
      secrets = {account: self.fixturePassword for account, _ in accounts}
      statements = ["SET SESSION sql_mode='NO_BACKSLASH_ESCAPES';",
                    f"CREATE DATABASE {db.SCHEMA} CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;"]
      for account, grants in accounts:
         statements.extend((f"CREATE USER '{account}'@'127.0.0.1' IDENTIFIED BY '<redacted>';",
                            f"GRANT {grants} ON {db.SCHEMA}.* TO '{account}'@'127.0.0.1';"))
      self.save(f"provision-{port}-redacted.sql", "\n".join(statements) + "\n")
      self.progress(f"Port {port}: creating only the approved isolated schema and scoped accounts.")
      db.create_accounts(instance, accounts, secrets)
      identities = {}
      observedServerVersion = None
      for account, grants in accounts:
         self.progress(f"Port {port}: authenticating {account} and checking its exact grants.")
         identity = instance.identify(account, self.fixturePassword)
         identities[account] = identity
         observedServerVersion = identity[4]
         self.require(observedServerVersion.startswith("13.0.2-MariaDB"),
                      f"Native fixture {port} runs an unexpected MariaDB version: {observedServerVersion!r}; "
                      f"fixture evidence {instance.root}.")
         db.save(instance.root / f"{account}-identity.json", identity)
         grantText = instance.sql("SHOW GRANTS;", account, self.fixturePassword)
         self.save(f"grants-{port}-{account}.txt", self.provision.redactGrantOutput(grantText))
         normalized = self.provision.verifyGrants(grantText, account, db.SCHEMA, grants)
         db.new_file(instance.root / f"{account}-grants.txt", normalized)
      verifier = READER if port != 34153 else LEGACY_USER
      self.progress(f"Port {port}: verifying the new schema contains no tables, triggers, routines, or events.")
      emptyCounts = instance.sql(
         "SELECT (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE()),"
         "(SELECT COUNT(*) FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE()),"
         "(SELECT COUNT(*) FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA=DATABASE()),"
         "(SELECT COUNT(*) FROM information_schema.EVENTS WHERE EVENT_SCHEMA=DATABASE());",
         verifier, self.fixturePassword)
      emptyEvidence = self.save(f"fixture-empty-{port}.tsv", emptyCounts + "\n")
      self.require(emptyCounts.strip() == "0\t0\t0\t0",
                   f"New schema on port {port} is not empty; observed {emptyCounts.strip()!r}; "
                   f"evidence {emptyEvidence}.")
      db.save(instance.root / "phase14-provisioned.json", {
         "port": port, "schema": db.SCHEMA, "datadir": str(instance.data), "generation": generationRoot.name,
         "serverVersion": observedServerVersion, "adminIdentity": adminIdentity, "accounts": identities})
      db.save(self.evidence / f"fixture-{port}.json", db.load(instance.root / "phase14-provisioned.json"))
      print(f"Provisioned only isolated fixture {port} at {instance.data}", flush=True)

   def generation_root(self, port):
      generation = self.state.get("fixtureGenerations", {}).get(str(port))
      self.require(generation, f"No recorded fixture generation for {port}.")
      root = self.checked_generation_root(generation)
      self.adapter.private(root)
      return root

   def fixture(self, port, account=None):
      self.require(port in PORTS, "Port escaped the approved Stage C range.")
      db = self.db
      db.SCHEMA = schema_for_port(port)
      instance = self.adapter.WindowsInstance(self.generation_root(port), port)
      instance.admin_secret = self.adminPassword
      marker = db.load(instance.root / "phase14-provisioned.json")
      self.require(marker["port"] == port and marker["schema"] == db.SCHEMA
                   and marker["datadir"] == str(instance.data)
                   and marker["generation"] == instance.root.parent.name,
                   "Fixture marker identity differs.")
      instance.guard()
      # Every database-dependent stage access revalidates a saved account and
      # exact grants after readiness, including after host reboot/restart.
      verifiedAccount = account or (LEGACY_USER if port == 34153 else READER)
      expected = marker["accounts"].get(verifiedAccount)
      self.require(expected is not None, f"Fixture marker lacks {verifiedAccount} identity on {port}.")
      actual = instance.identify(verifiedAccount, self.fixturePassword)
      self.require(actual == expected, f"Authenticated identity changed for {verifiedAccount} on {port}.")
      grantText = instance.sql("SHOW GRANTS;", verifiedAccount, self.fixturePassword)
      self.provision.verifyGrants(grantText, verifiedAccount, db.SCHEMA, GRANTS[verifiedAccount])
      return instance

   def sql(self, port, account, statement, tag, *, expected=None, schema=None):
      instance = self.fixture(port, account)
      if schema is not None:
         self.db.SCHEMA = schema
      data = statement.encode("utf-8") if isinstance(statement, str) else statement
      self.save(tag + ".sql", data)
      args = instance.args(account) + ["--batch", "--raw", "--skip-column-names", "--binary-mode",
                                      "--default-character-set=utf8mb4", self.db.SCHEMA]
      env = self.db.CLIENT_ENV | {"MYSQL_PWD": self.fixturePassword}
      self.record_command(args)
      try:
         result = subprocess.run(args, input=data, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
      except OSError as error:
         raise RuntimeError(f"MariaDB client for {tag} could not start: {error}; "
                            f"evidence directory {self.evidence}; exit status unavailable.") from None
      stdout = redact_bytes(result.stdout, self.secret_values())
      stderr = redact_bytes(result.stderr, self.secret_values())
      stdoutPath = self.save(tag + ".out", stdout)
      stderrPath = self.save(tag + ".err", stderr)
      unexpectedWarnings = self.probes.unexpected_warning_lines(stderr)
      self.require(not unexpectedWarnings,
                   f"{tag}: unexpected MariaDB warning(s): {unexpectedWarnings!r}; "
                   f"stderr evidence {stderrPath}.")
      matches = re.findall(rb"(?m)^ERROR (\d+) \(", stderr)
      if expected is None:
         self.require(result.returncode == 0 and not matches,
                      f"{tag}: SQL exit {result.returncode}, error diagnostics {matches}; "
                      f"stdout evidence {stdoutPath}; "
                      f"stderr evidence {stderrPath}; stderr: {output_excerpt(stderr)}")
      else:
         codes = expected if isinstance(expected, tuple) else (expected,)
         self.require(sql_exit_matches(result.returncode, stderr, expected),
                      f"{tag}: expected one SQL error from {codes}, received {matches}; stdout evidence {stdoutPath}; "
                      f"stderr evidence {stderrPath}; stderr: {output_excerpt(stderr)}")
      if self.verbose:
         self.progress(f"{tag} on port {port} exited {result.returncode}; stdout:\n"
                       f"{output_excerpt(stdout, 12000)}\nstderr:\n{output_excerpt(stderr, 12000)}")
      return stdout.replace(b"\r\n", b"\n")

   def cli(self, port, account, tag, *args, expected=0, contains=None, legacy=False):
      instance = self.fixture(port, account)
      prefix = "TASKCOMPASS_PHASE13_TEST_DB_" if legacy else "TASKCOMPASS_PHASE14_TEST_DB_"
      environment = self.db.CLIENT_ENV | {prefix + key: value for key, value in {
         "ISOLATED": "1", "HOST": "127.0.0.1", "PORT": str(port),
         "NAME": self.db.SCHEMA, "USER": account, "PASSWORD": self.fixturePassword}.items()}
      executable = self.legacyBinary if legacy else self.binary
      invocation = [executable, "--phase13-test" if legacy else "--phase14-test", *args]
      self.record_command(invocation)
      try:
         result = subprocess.run(invocation, cwd=REPO, env=environment,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
      except OSError as error:
         raise RuntimeError(f"Application command for {tag} could not start: {error}; "
                            f"evidence directory {self.evidence}; exit status unavailable.") from None
      stdout = redact_bytes(result.stdout, self.secret_values())
      stderr = redact_bytes(result.stderr, self.secret_values())
      stdoutPath = self.save(tag + ".out", stdout)
      stderrPath = self.save(tag + ".err", stderr)
      output = stdout + stderr
      self.require(result.returncode == expected and (contains is None or contains in output),
                   f"{tag}: exit {result.returncode}, expected {expected}: "
                   f"stdout evidence {stdoutPath}; stderr evidence {stderrPath}: "
                   f"{output.decode('utf-8', errors='replace').strip() or '<empty>'}")
      if self.verbose:
         self.progress(f"{tag} on port {port} exited {result.returncode}; stdout:\n"
                       f"{output_excerpt(stdout, 12000)}\nstderr:\n{output_excerpt(stderr, 12000)}")
      return self.evidence / f"{tag}.out"

   def dump(self, port, account, tag, *, rowsOnly=False):
      instance = self.fixture(port, account)
      path = self.evidence / f"{tag}.sql"
      instance.dump(account, self.fixturePassword, path, rows_only=rowsOnly)
      self.save(tag + ".sha256", f"{digest(path)}  {path.name}\n")
      return path

   def empty(self, port, tag):
      account = LEGACY_USER if port == 34153 else READER
      result = self.sql(port, account,
         "SELECT (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE()),"
         "(SELECT COUNT(*) FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE()),"
         "(SELECT COUNT(*) FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA=DATABASE()),"
         "(SELECT COUNT(*) FROM information_schema.EVENTS WHERE EVENT_SCHEMA=DATABASE());", tag)
      self.require(result.strip() == b"0\t0\t0\t0", f"Restore target {port} is not empty.")

   def restore(self, port, backup, checksum, tag):
      self.require(digest(backup) == checksum, f"Reviewed backup changed before restore to {port}.")
      self.empty(port, "empty-before-" + tag)
      account = LEGACY_USER if port == 34153 else WRITER
      self.sql(port, account, backup.read_bytes(), "restore-" + tag)

   def plan(self, port, tag):
      return self.cli(port, READER, tag, "--plan-004", "--calendar-zone", ZONE,
                      "--evaluation-ms", EVALUATION_MS)

   def seal(self, source, restored, backup, path):
      return self.review.seal(source, restored, backup, path)

   def stage03(self):
      self.ready(3)
      resumeSchema2 = self.status(3).get("verifiedSchema2Checkpoint")
      for port in (34140, 34142):
         if port == 34140 and resumeSchema2:
            self.cli(port, READER, f"verify-schema2-resume-{port}", "--verify", "--to-version", "2",
                     contains=b"Schema 2 verified")
         else:
            self.empty(port, f"schema3-empty-{port}")
            self.cli(port, WRITER, f"bootstrap-schema2-{port}", "--apply", "--to-version", "2")
            self.cli(port, READER, f"verify-schema2-{port}", "--verify", "--to-version", "2",
                     contains=b"Schema 2 verified")
         baseline = self.schema2_baseline(port, f"schema2-baseline-{port}")
         if port == 34140 and resumeSchema2:
            self.require(baseline == resumeSchema2,
                         "Port 34140 schema 2 baseline changed since the read-only retry preflight.")
         self.cli(port, WRITER, f"bootstrap-schema3-{port}", "--apply", "--to-version", "3",
                  "--expected-dataset", baseline["dataset"],
                  "--expected-baseline-fingerprint", baseline["fingerprint"])
         self.cli(port, READER, f"verify-schema3-{port}", "--verify", "--to-version", "3")
         if port == 34142:
            self.sql(port, WRITER, (REPO / "scripts/phase14/SeedSchema3.sql").read_bytes(), "seed-populated-34142")
         count = self.sql(port, READER, "SELECT COUNT(*) FROM Task; SELECT COUNT(*) FROM Context;",
                           f"schema3-row-counts-{port}")
         expectedCounts = b"0\n0\n" if port == 34140 else b"9\n1\n"
         self.require(count == expectedCounts, f"Unexpected schema 3 counts on {port}: {count!r}.")

   def stage04(self):
      self.ready(4)
      for port, restorePort in ((34140, 34141), (34142, 34143)):
         self.cli(port, READER, f"verify-schema3-source-{port}", "--verify", "--to-version", "3")
         sourcePlan = self.plan(port, f"source-plan-{port}")
         backup = self.dump(port, READER, f"schema3-{port}")
         checksum = digest(backup)
         self.restore(restorePort, backup, checksum, f"schema3-{restorePort}")
         self.cli(restorePort, READER, f"verify-schema3-restore-{restorePort}", "--verify", "--to-version", "3")
         restoredPlan = self.plan(restorePort, f"restored-plan-{restorePort}")
         sourceSeal = self.seal(sourcePlan, restoredPlan, backup,
                                self.evidence / f"seal-{port}.json")
         self.db.save(BASE / f"schema3-{port}.json", {
            "sourcePort": port, "restorePort": restorePort, "backup": str(backup),
            "backupSha256": sourceSeal["backupSha256"], "sourcePlan": str(sourcePlan),
            "restoredPlan": str(restoredPlan), "planSha256": sourceSeal["planSha256"],
            "restoredPlanSha256": sourceSeal["restoredPlanSha256"]})

   def source_record(self, port):
      record = self.db.load(BASE / f"schema3-{port}.json")
      self.require(self.verify_completed_stage(4), "Stage 04 is not a verified PASS checkpoint.")
      stage04Evidence = self.checkpoint_path(4)
      seal = self.db.load(stage04Evidence / f"seal-{port}.json")
      self.require(record["sourcePort"] == port and record["restorePort"] == seal["restorePort"]
                   and record["backupSha256"] == seal["backupSha256"]
                   and record["planSha256"] == seal["planSha256"]
                   and record["restoredPlanSha256"] == seal["restoredPlanSha256"],
                   f"Saved schema 3 rehearsal record changed for {port}.")
      self.require(digest(Path(record["backup"])) == seal["backupSha256"]
                   and digest(Path(record["sourcePlan"])) == seal["planSha256"]
                   and digest(Path(record["restoredPlan"])) == seal["restoredPlanSha256"],
                   f"Sealed schema 3 source or restore evidence changed for {port}.")
      return record

   def migration_args(self, record):
      return ["--apply", "--to-version", "4", "--reviewed-plan", record["sourcePlan"],
              "--expected-plan-sha256", record["planSha256"], "--reviewed-backup", record["backup"],
              "--expected-backup-sha256", record["backupSha256"]]

   def run_focused_gate(self):
      ddl = (REPO / "migrations/mariadb/004_AllocationsAndPreferences.sql").read_text(encoding="utf-8")
      parts = [part.strip() + ";\n" for part in ddl.split(";") if part.strip()]
      self.require(len(parts) == 11 and parts[2].startswith("CREATE TABLE Allocation ("),
                   "Migration DDL expansion order differs from the tested 004.")
      for port, pad in ((34144, False), (34145, True)):
         # Constraint probes reference the representative tasks, context and
         # work row. Seeded schema 3 port 34142 is their approved source.
         source = self.source_record(34142)
         backup = Path(source["backup"])
         self.restore(port, backup, source["backupSha256"], f"ddl-gate-{port}")
         self.cli(port, READER, f"ddl-gate-schema3-{port}", "--verify", "--to-version", "3")
         sqlMode = STRICT_MODE + (",PAD_CHAR_TO_FULL_LENGTH" if pad else "")
         for index, statement in enumerate(parts[:9], 1):
            prefix = f"SET SESSION sql_mode='{sqlMode}';\nSELECT @@SESSION.sql_mode;\n"
            output = self.sql(port, WRITER, prefix + statement, f"ddl-gate-{port}-{index:02d}")
            observed = output.replace(b"\r\n", b"\n").decode("ascii").strip().split(",")
            self.require(set(observed) == set(sqlMode.split(",")),
                         f"SQL mode changed before DDL {index} on {port}: {observed}.")
         baselineCounts = self.sql(port, READER,
            "SELECT COUNT(*) FROM Task; SELECT COUNT(*) FROM Context; SELECT COUNT(*) FROM Allocation;"
            "SELECT COUNT(*) FROM ApplicationUser; SELECT COUNT(*) FROM UserPreference;",
            f"ddl-gate-baseline-counts-{port}")
         self.require(baselineCounts == b"9\n1\n0\n0\n0\n",
                      f"DDL-gate fixture seed is not the reviewed populated baseline on {port}: "
                      f"{baselineCounts!r}.")
         for case in FOCUSED_CASES:
            prefix = f"SET SESSION sql_mode='{sqlMode}';\n"
            statement = prefix + self.probes.statement_for(case)
            output = self.sql(port, WRITER, statement, f"ddl-gate-probe-{port}-{case}",
                              expected=self.probes.CASES[case][0] or None)
            self.probes.verifyResult(case, 1 if self.probes.CASES[case][0] else 0,
                                     output, (self.evidence / f"ddl-gate-probe-{port}-{case}.err").read_bytes())
         finalCounts = self.sql(port, READER,
            "SELECT COUNT(*) FROM Task; SELECT COUNT(*) FROM Context; SELECT COUNT(*) FROM Allocation;"
            "SELECT COUNT(*) FROM ApplicationUser; SELECT COUNT(*) FROM UserPreference;",
            f"ddl-gate-rollback-counts-{port}")
         self.require(finalCounts == baselineCounts,
                      f"DDL probes changed committed row counts on {port}: "
                      f"before={baselineCounts!r}, after={finalCounts!r}.")

   def stage05(self):
      self.ready(5)
      self.run_focused_gate()
      for port in (34140, 34142):
         record = self.source_record(port)
         self.cli(port, WRITER, f"apply-004-{port}", *self.migration_args(record),
                  contains=b"Schema 4 verified")
         self.cli(port, READER, f"verify-schema4-{port}", "--verify", "--to-version", "4",
                  contains=b"Schema 4 verified")
         self.cli(port, WRITER, f"refuse-repeat-004-{port}", *self.migration_args(record),
                  expected=1, contains=b"Required schema version is unavailable")
      outcomes = self.sql(34142, READER,
         "SELECT RIGHT(t.id,3),DATE_FORMAT(t.dueDate,'%Y-%m-%d'),a.allocationStatus,a.scheduledDate "
         "FROM Task t JOIN Allocation a ON a.datasetId=t.datasetId AND a.taskId=t.id "
         "WHERE RIGHT(t.id,3) IN ('003','004','005','008','017','018','019') ORDER BY BINARY t.id;",
         "persisted-deadline-outcomes")
      expected = ("003\t2024-04-26\tallocated\tNULL\n004\tNULL\tunallocated\tNULL\n"
                  "005\t2024-04-22\tallocated\tNULL\n008\t2024-04-23\tallocated\tNULL\n"
                  "017\t2024-04-22\tallocated\tNULL\n018\tNULL\tunallocated\tNULL\n"
                  "019\tNULL\tunallocated\tNULL\n").encode("utf-8")
      self.require(outcomes == expected, "Persisted legacy deadline migration outcomes differ.")
      completed = self.sql(34142, READER,
         "SELECT allocationStatus,resolvedAt,resolvedEffectiveDate,resolvedDateSource "
         "FROM Allocation WHERE RIGHT(taskId,3)='006';", "completed-representative")
      self.require(completed == b"satisfied\t1713735000000\tNULL\tunknown\n",
                   "Completed representative contains an unexpected date or work event.")

   def shutdown_and_replace(self, port, generationName):
      old = self.fixture(port)
      old.guard()
      self.adapter.closed_clients(port)
      marker = self.db.load(old.root / "phase14-provisioned.json")
      self.require(old.identify(admin=True) == marker["adminIdentity"],
                   f"Administrator identity changed on fixture {port}.")
      self.db.new_file(self.evidence / f"shutdown-{port}.sql", "SHUTDOWN;\n")
      self.record_command(old.args("", admin=True) + ["--batch", "--binary-mode", "<stdin: shutdown"])
      old.sql("SHUTDOWN;", admin=True, schema=False)
      shutdownCommandReturned = True
      for _ in range(120):
         processes = json.loads(self.adapter.ps("fixture-processes", old.root))
         if isinstance(processes, dict):
            processes = [processes]
         if shutdown_confirmed(shutdownCommandReturned, bool(self.adapter.listener(port)), old.pid.exists(),
                               len(processes)):
            break
         time.sleep(0.25)
      else:
         raise RuntimeError(f"Fixture {port} did not shut down cleanly; preserve its datadir.")
      consoleLog = old.root / "launcher.log"
      serverLog = old.root / "server.log"
      rawConsoleLog = read_safe_log(consoleLog)
      rawServerLog = read_optional_safe_log(serverLog)
      self.progress(f"Fixture {port} shutdown logs: launcher.log captured ({len(rawConsoleLog)} bytes); "
                    f"server.log {'captured' if rawServerLog is not None else 'absent (optional with --console)' }.")
      self.save(f"shutdown-{port}-launcher.log", rawConsoleLog)
      if rawServerLog is not None:
         self.save(f"shutdown-{port}-server.log", rawServerLog)
      logObservation = shutdown_log_observation(rawConsoleLog)
      logObservation["shutdownLogSource"] = "launcher.log (--console redirects messages to stdout/stderr)"
      logObservation["serverLogPresent"] = rawServerLog is not None
      logObservation["serverLogShutdownCompleteMarkerPresent"] = \
         shutdown_log_observation(rawServerLog)["shutdownCompleteMarkerPresent"] if rawServerLog is not None else False
      self.require(logObservation["shutdownCompleteMarkerPresent"],
                   f"Fixture {port} console launcher log lacks a normal shutdown marker; preserve its datadir.")
      logObservation.update({"shutdownCommandReturned": True, "listenerAbsent": True,
                             "pidFileAbsent": True, "fixtureProcessAbsent": True})
      self.db.save(self.evidence / f"shutdown-{port}-observation.json", logObservation)
      if logObservation["lastLine"]:
         self.save(f"shutdown-{port}.txt", logObservation["lastLine"] + "\n")
      newRoot = BASE / generationName
      self.require(not newRoot.exists() and not newRoot.is_symlink(), "Replacement root already exists; preserve it.")
      self.adapter.protected_new(newRoot)
      self.create_fixture(newRoot, port)
      self.state["fixtureGenerations"][str(port)] = generationName
      self.save_state()
      return self.fixture(port)

   def stage06(self):
      self.ready(6)
      schema4 = self.dump(34142, READER, "schema4-34142")
      checksum = digest(schema4)
      self.save("schema4.sha256", f"{checksum}  {schema4.name}\n")
      self.shutdown_and_replace(34144, "g06")
      # Port 34144 has the focused DDL-only clone. The old datadir remains intact.
      self.restore(34144, schema4, checksum, "schema4-34144")
      self.restore(34152, schema4, checksum, "schema4-34152")
      self.restore(34153, schema4, checksum, "schema4-34153")
      self.cli(34144, READER, "verify-schema4-independent-restore", "--verify", "--to-version", "4")
      sourceRows = self.dump(34142, READER, "schema4-source-rows", rowsOnly=True)
      restoredRows = self.dump(34144, READER, "schema4-restored-rows", rowsOnly=True)
      self.require(digest(sourceRows) == digest(restoredRows), "Independent schema 4 restore rows differ.")
      self.stage06_legacy_compatibility()

   def stage06_legacy_compatibility(self):
      self.cli(34153, LEGACY_USER, "legacy-migrator-refuses-schema4", "--verify", legacy=True,
               expected=1, contains=b"Unsupported/gapped/newer schema history")
      before = self.dump(34153, LEGACY_APP, "legacy-desktop-before", rowsOnly=True)
      print("Stage C, Step 6 manual GUI checklist:")
      print("  [ ] The historical TaskCompass window displays a database/validation error for schema 4.")
      print("  [ ] No task workspace or editable task list opens.")
      print("  [ ] After dismissing the error, close the still-running empty window.")
      appEnv = self.db.CLIENT_ENV | {
         "TASKCOMPASS_DB_HOST": "127.0.0.1", "TASKCOMPASS_DB_PORT": "34153",
         "TASKCOMPASS_DB_NAME": LEGACY_SCHEMA, "TASKCOMPASS_DB_USER": LEGACY_APP,
         "TASKCOMPASS_DB_PASSWORD": self.fixturePassword, "TASKCOMPASS_DB_ISOLATED": "1"}
      self.record_command([self.legacyDesktop])
      desktopOutput = self.evidence / "legacy-desktop.stdout"
      try:
         with desktopOutput.open("xb") as log:
            process = subprocess.Popen([self.legacyDesktop], cwd=BASE / "legacy-build", env=appEnv,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            pumpErrors = []
            def pumpOutput():
               try:
                  copy_redacted_stream(process.stdout, log, self.secret_values())
               except OSError as error:
                  pumpErrors.append(error)
            pump = threading.Thread(target=pumpOutput, name="legacy-desktop-output", daemon=True)
            pump.start()
            status = process.wait()
            pump.join()
      except OSError as error:
         raise RuntimeError(f"Historical desktop could not start: {error}; evidence path {desktopOutput}; "
                            "exit status unavailable.") from None
      safeOutput = desktopOutput.read_bytes()
      self.require(not pumpErrors,
                   f"Could not capture historical desktop output: "
                   f"{pumpErrors[0] if pumpErrors else 'no capture error was recorded'}; "
                   f"partial redacted output evidence {desktopOutput}; process exit status {status}.")
      self.save("legacy-desktop-exit.txt", f"exit={status}\n")
      self.require(status == 0, f"Historical desktop exited with status {status}; stdout/stderr evidence "
                                f"{desktopOutput}: {output_excerpt(safeOutput)}")
      if not sys.stdin.isatty():
         raise RuntimeError("Stage 06 GUI observation requires the interactive UCRT64 terminal.")
      observation = input("Stage C, Step 6 GUI result: [P]ass or [F]ail? ").strip().upper()
      self.save("legacy-desktop-observation.txt", observation + "\n")
      self.require(observation == "P", "Operator reported Stage 06 GUI compatibility failure.")
      after = self.dump(34153, LEGACY_APP, "legacy-desktop-after", rowsOnly=True)
      self.require(digest(before) == digest(after), "Legacy desktop startup changed compatibility database rows.")
      self.save("legacy-desktop-data-hash.txt", digest(before) + "\n")

   def resume_stage06_desktop_check(self):
      """Recover the lost desktop exit checkpoint and rerun only read-only compatibility checks."""
      self.check_platform()
      self.stage = 6
      self.load_state()
      record = self.status(6)
      self.require(record.get("status") == "RUNNING",
                   "Stage 06 is not at an interrupted desktop-check checkpoint.")
      retryName = record.get("retryEvidenceDirectory")
      recoveryName = record.get("stage06RecoveryEvidenceDirectory")
      priorName = record.get("postRestoreResumeEvidenceDirectory")
      self.require(isinstance(retryName, str)
                   and re.fullmatch(r"06-log-guard-retry-\d{8}T\d{6}Z-\d+", retryName)
                   and isinstance(recoveryName, str)
                   and re.fullmatch(r"06-resume-after-shutdown-\d{8}T\d{6}Z-\d+", recoveryName)
                   and isinstance(priorName, str)
                   and re.fullmatch(r"06-post-restore-resume-\d{8}T\d{6}Z-\d+", priorName),
                   "Interrupted Stage 06 has no recognized post-restore evidence paths.")
      priorEvidence = BASE / "evidence" / priorName
      self.require(priorEvidence.is_dir() and not priorEvidence.is_symlink(),
                   "Interrupted Stage 06 continuation evidence is missing or unsafe.")
      for path in priorEvidence.rglob("*"):
         self.require(not path.is_symlink(),
                      f"Interrupted Stage 06 evidence contains a symbolic/reparse entry: {path}")
      required = {
         "legacy-migrator-refuses-schema4.out": None,
         "legacy-migrator-refuses-schema4.err": None,
         "legacy-desktop-before.sql": None,
         "legacy-desktop-before.sha256": None,
         "legacy-desktop.stdout": None,
         "resume-schema4-source-rows.sql": None,
         "resume-schema4-source-rows.sha256": None,
         "resume-schema4-version-history-34153.out": b"1\n2\n3\n4\n",
      }
      for filename, expected in required.items():
         path = priorEvidence / filename
         self.require(path.is_file() and not path.is_symlink(),
                      f"Interrupted Stage 06 desktop evidence is missing or unsafe: {filename}")
         if expected is not None:
            self.require(path.read_bytes() == expected,
                         f"Interrupted Stage 06 desktop evidence differs from its checkpoint: {filename}")
      refusal = ((priorEvidence / "legacy-migrator-refuses-schema4.out").read_bytes()
                 + (priorEvidence / "legacy-migrator-refuses-schema4.err").read_bytes())
      self.require(b"Unsupported/gapped/newer schema history" in refusal,
                   "Historical migrator refusal evidence does not show the expected schema 4 rejection.")
      before = priorEvidence / "legacy-desktop-before.sql"
      beforeSeal = (priorEvidence / "legacy-desktop-before.sha256").read_text(encoding="utf-8")
      self.require(beforeSeal == f"{digest(before)}  {before.name}\n",
                   "Historical desktop pre-launch row dump checksum does not match.")
      self.require(not (priorEvidence / "legacy-desktop-exit.txt").exists(),
                   "Desktop exit evidence exists; this is not the lost-exit checkpoint.")
      self.require(not (priorEvidence / "legacy-desktop-observation.txt").exists(),
                   "A manual desktop observation is already recorded; preserve the checkpoint.")
      for port in (34144, 34152, 34153):
         rows = priorEvidence / f"resume-schema4-restored-rows-{port}.sql"
         seal = priorEvidence / f"resume-schema4-restored-rows-{port}.sha256"
         self.require(rows.is_file() and not rows.is_symlink() and seal.is_file() and not seal.is_symlink()
                      and seal.read_text(encoding="utf-8") == f"{digest(rows)}  {rows.name}\n"
                      and digest(rows) == digest(priorEvidence / "resume-schema4-source-rows.sql"),
                      f"Interrupted Stage 06 schema 4 row comparison is incomplete for port {port}.")
      for filename in ("resume-verify-schema4-34144.out", "resume-verify-schema4-34152.out"):
         path = priorEvidence / filename
         self.require(path.is_file() and not path.is_symlink()
                      and b"Schema 4 verified" in path.read_bytes(),
                      f"Interrupted Stage 06 schema verification is missing or unsuccessful: {filename}")

      self.require(self.lockPath.is_dir() and not self.lockPath.is_symlink(),
                   "Interrupted Stage 06 active-stage lock is missing or unsafe.")
      ownerPath = self.lockPath / "owner.json"
      self.require(ownerPath.is_file() and not ownerPath.is_symlink(),
                   "Interrupted Stage 06 lock owner record is missing or unsafe.")
      priorOwner = json.loads(ownerPath.read_text(encoding="utf-8"))
      priorPid = int(priorOwner.get("processId", 0))
      interruptedRevision = self.state.get("sourceRevision")
      self.require(priorOwner.get("stage") == 6 and priorPid > 1
                   and priorOwner.get("sourceRevision") == interruptedRevision,
                   "Active-stage lock does not identify the interrupted Stage 06 process.")
      self.setup_adapter()
      processState = json.loads(self.adapter.ps("process-status", port=priorPid))
      self.require(processState.get("exists") is False and processState.get("processId") == priorPid,
                   "Prior Stage 06 process is still active or its exit cannot be confirmed.")
      currentPin = self.assert_run_pin()
      for number in range(1, 6):
         self.require(self.status(number).get("status") == "PASS" and self.verify_completed_stage(number),
                      f"Stage {number:02d} is not a verified PASS checkpoint.")
      for pinKey in ("sourceRevision", "buildRevision"):
         pin = self.state.get(pinKey)
         self.require(pin and checked_process(["git", "merge-base", "--is-ancestor", pin, currentPin],
                                              cwd=REPO, tag=f"Stage 06 desktop resume {pinKey} ancestry check").returncode == 0,
                      f"Current source is not descended from the recorded {pinKey}.")
      changed = git_changed_paths(interruptedRevision, currentPin)
      self.require(not (changed - APPROVED_SOURCE_CHANGES),
                   f"Stage 06 desktop resume includes unreviewed source paths: "
                   f"{sorted(changed - APPROVED_SOURCE_CHANGES)}")

      resumeName = "06-desktop-observation-resume-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) \
                   + f"-{os.getpid()}"
      self.evidence = BASE / "evidence" / resumeName
      self.evidence.mkdir(parents=True, exist_ok=False)
      self.state["stages"]["6"]["postRestoreResumeEvidenceDirectory"] = resumeName
      self.state["sourceRevision"] = currentPin
      atomic_json(ownerPath, {"stage": 6, "processId": os.getpid(),
                              "sourceRevision": currentPin,
                              "continuation": "desktop-observation-only"})
      self.save_state()
      self.save("interrupted-desktop-checkpoint.json", json.dumps({
         "priorProcessId": priorPid,
         "priorContinuationEvidence": priorName,
         "priorContinuationEvidenceSha256": tree_hashes(priorEvidence),
         "priorDesktopExitStatus": "not captured before the formatter exception",
         "priorDesktopOutputCaptured": True,
         "desktopWillBeRelaunched": True,
         "resumeAction": "repeat the read-only legacy refusal and desktop check in a fresh evidence directory",
      }, indent=3, sort_keys=True) + "\n")
      try:
         self.ready(6)
         currentBefore = self.dump(34153, LEGACY_APP, "desktop-resume-before-rows", rowsOnly=True)
         self.require(digest(currentBefore) == digest(before),
                      "Compatibility fixture rows changed during the interrupted desktop check.")
         self.stage06_legacy_compatibility()
      except (OSError, RuntimeError, ValueError, KeyError, TypeError, IndexError,
              subprocess.SubprocessError) as error:
         self.finish(6, "FAIL", error)
         self.print_summary()
         raise
      else:
         self.finish(6, "PASS")
         self.print_summary()

   def stage07(self):
      self.ready(7)
      self.cli(34152, READER, "verify-stage07-schema", "--verify", "--to-version", "4")
      before = self.dump(34152, READER, "before-constraints", rowsOnly=True)
      for name in self.probes.CASES:
         error = self.probes.CASES[name][0]
         account = READER if name == "reader-cannot-write" else WRITER
         output = self.sql(34152, account, self.probes.statement_for(name),
                           "constraint-" + name, expected=error or None)
         self.probes.verifyResult(name, 1 if error else 0, output,
            (self.evidence / f"constraint-{name}.err").read_bytes())
      ddl = self.sql(34152, READER, "CREATE TABLE ReaderDdlDenied (id INT);", "reader-ddl-denial",
                     expected=(1142, 1044))
      self.require(ddl == b"", "Reader DDL denial unexpectedly produced output.")
      count = self.sql(34152, READER,
         "SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() "
         "AND TABLE_NAME='ReaderDdlDenied';", "reader-ddl-table-absence")
      self.require(count == b"0\n", "Reader DDL test left a table; do not attempt cleanup.")
      after = self.dump(34152, READER, "after-constraints", rowsOnly=True)
      self.require(digest(before) == digest(after), "Constraint probes changed persistent rows.")

   def stage08(self):
      self.ready(8)
      populated = self.source_record(34142)
      backup = Path(populated["backup"])
      backupHash = populated["backupSha256"]
      self.restore(34154, backup, backupHash, "invalid-source-34154")
      self.sql(34154, WRITER,
         "UPDATE LocalChange SET immutablePayload='{}' "
         "WHERE id='43140000-0000-4000-8000-000000000009';", "inject-reviewed-source-corruption")
      self.cli(34154, READER, "reject-corrupt-source", "--plan-004", "--calendar-zone", ZONE,
               "--evaluation-ms", EVALUATION_MS, expected=1, contains=b"matching change record")
      attempts = self.sql(34154, READER, "SELECT COUNT(*) FROM MigrationAttempt WHERE version=4;",
                          "corrupt-source-no-attempt")
      self.require(attempts == b"0\n", "Corrupt source reserved a schema 4 attempt.")
      self.stage08_fault_matrix(list(FAULTS.items()), populated)

   def stage08_fault_matrix(self, faultItems, populated):
      backup = Path(populated["backup"])
      backupHash = populated["backupSha256"]
      restoredPlan = Path(populated["restoredPlan"])
      for port, (fault, expectedStep) in faultItems:
         if port == 34145:
            self.shutdown_and_replace(port, "g08")
         self.restore(port, backup, backupHash, f"fault-{port}")
         sourcePlan = self.plan(port, f"fault-plan-{port}")
         seal = self.seal(sourcePlan, restoredPlan, backup, self.evidence / f"fault-seal-{port}.json")
         args = ["--apply", "--to-version", "4", "--reviewed-plan", str(sourcePlan),
                 "--expected-plan-sha256", seal["planSha256"], "--reviewed-backup", str(backup),
                 "--expected-backup-sha256", seal["backupSha256"], "--interrupt-004-at", str(fault)]
         self.cli(port, WRITER, f"interrupt-{port}", *args, expected=86,
                  contains=f"checkpoint {fault}".encode("ascii"))
         self.sql(port, READER,
            "SELECT * FROM MigrationAttempt ORDER BY version; SELECT * FROM SchemaMigration ORDER BY version; "
            "SELECT TABLE_NAME,ENGINE FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() "
            "ORDER BY BINARY TABLE_NAME;", f"journal-catalog-{port}")
         observed = self.sql(port, READER,
            "SELECT lastCompletedStep,attemptState FROM MigrationAttempt WHERE version=4; "
            "SELECT COUNT(*) FROM SchemaMigration WHERE version=4; SELECT COUNT(*) FROM Allocation;",
            f"interrupt-state-{port}")
         committed = fault == 16
         allocationCount = 0 if fault in {-3, 17} else len(self.review.readPlan(sourcePlan)["tasks"])
         expected = (f"{expectedStep}\t{'completed' if committed else 'running'}\n"
                     f"{int(committed)}\n{allocationCount}\n").encode("ascii")
         self.require(observed == expected, f"Unexpected interrupted state on {port}: {observed!r}")
         before = self.dump(port, READER, f"interrupted-before-refusal-{port}")
         if committed:
            self.cli(port, READER, f"verify-committed-{port}", "--verify", "--to-version", "4")
            refusalText = b"Required schema version is unavailable"
         else:
            refusalText = STAGE08_PARTIAL_SCHEMA_REFUSAL
            self.cli(port, READER, f"refuse-incomplete-{port}", "--verify", expected=1,
                     contains=refusalText)
         self.cli(port, WRITER, f"refuse-replay-{port}", *args[:-2], expected=1, contains=refusalText)
         after = self.dump(port, READER, f"interrupted-after-refusal-{port}")
         self.require(digest(before) == digest(after), f"Refusal changed interrupted fixture {port}.")

   def resume_stage08_after_first_refusal(self):
      """Resume the fault matrix after its first refusal-message expectation mismatch."""
      self.check_platform()
      self.stage = 8
      self.load_state()
      record = self.status(8)
      reason = record.get("reason", "")
      self.require(record.get("status") == "FAIL"
                   and reason.startswith("refuse-incomplete-34145: exit 1, expected 1:")
                   and STAGE08_PARTIAL_SCHEMA_REFUSAL.decode("ascii") in reason,
                   "Stage 08 is not at the reviewed first incomplete-refusal diagnostic checkpoint.")
      self.require(not self.lockPath.exists() and not self.lockPath.is_symlink(),
                   "An active or interrupted stage lock exists; preserve and inspect it.")
      for number in range(1, 8):
         self.require(self.status(number).get("status") == "PASS" and self.verify_completed_stage(number),
                      f"Stage {number:02d} is not a verified PASS checkpoint.")
      currentPin = self.assert_run_pin()
      for pinKey in ("sourceRevision", "buildRevision"):
         pin = self.state.get(pinKey)
         self.require(pin and checked_process(["git", "merge-base", "--is-ancestor", pin, currentPin],
                                              cwd=REPO, tag=f"Stage 08 resume {pinKey} ancestry check").returncode == 0,
                      f"Current source is not descended from the recorded {pinKey}.")
      changed = git_changed_paths(self.state["sourceRevision"], currentPin)
      self.require(not (changed - APPROVED_SOURCE_CHANGES),
                   f"Stage 08 resume includes unreviewed source paths: {sorted(changed - APPROVED_SOURCE_CHANGES)}")
      self.require(self.state.get("fixtureGenerations", {}).get("34145") == "g08"
                   and all(self.state.get("fixtureGenerations", {}).get(str(port)) == "g03"
                           for port in (34142, 34146, 34147, 34148, 34149, 34150, 34151, 34154)),
                   "Stage 08 fixture generation mapping differs from the first-refusal checkpoint.")

      priorEvidence = self.stage_path(8)
      self.require(priorEvidence.is_dir() and not priorEvidence.is_symlink(),
                   "Original Stage 08 evidence directory is missing or unsafe.")
      for path in priorEvidence.rglob("*"):
         self.require(not path.is_symlink(), f"Stage 08 evidence contains a symbolic/reparse entry: {path}")
      def evidence_file(name):
         path = priorEvidence / name
         self.require(path.is_file() and not path.is_symlink(),
                      f"Stage 08 first-refusal evidence is missing or unsafe: {name}")
         return path

      self.setup_adapter()
      populated = self.source_record(34142)
      backup = Path(populated["backup"])
      backupHash = populated["backupSha256"]
      self.require(digest(backup) == backupHash,
                   "Stage 08 reviewed schema 3 backup changed; preserve and inspect.")
      self.require(evidence_file("restore-invalid-source-34154.sql").read_bytes() == backup.read_bytes()
                   and evidence_file("empty-before-invalid-source-34154.out").read_bytes() == b"0\t0\t0\t0\n",
                   "Stage 08 corrupt-source fixture restore evidence differs from the reviewed checkpoint.")
      corruption = evidence_file("inject-reviewed-source-corruption.sql").read_bytes()
      self.require(b"UPDATE LocalChange SET immutablePayload='{}'" in corruption
                   and b"43140000-0000-4000-8000-000000000009" in corruption,
                   "Stage 08 source-corruption SQL differs from its reviewed fixture.")
      corruptRefusal = (evidence_file("reject-corrupt-source.out").read_bytes()
                        + evidence_file("reject-corrupt-source.err").read_bytes())
      self.require(b"matching change record" in corruptRefusal
                   and evidence_file("corrupt-source-no-attempt.out").read_bytes() == b"0\n",
                   "Stage 08 corrupt-source refusal checkpoint is incomplete.")

      restore = evidence_file("restore-fault-34145.sql")
      self.require(restore.read_bytes() == backup.read_bytes()
                   and evidence_file("empty-before-fault-34145.out").read_bytes() == b"0\t0\t0\t0\n",
                   "Stage 08 port 34145 restore evidence differs from the reviewed backup.")
      plan = evidence_file("fault-plan-34145.out")
      sealPath = evidence_file("fault-seal-34145.json")
      seal = json.loads(sealPath.read_text(encoding="utf-8"))
      self.require(self.review.readPlan(plan)["port"] == 34145
                   and seal.get("sourcePort") == 34145
                   and seal.get("planSha256") == digest(plan)
                   and seal.get("restoredPlanSha256") == populated["restoredPlanSha256"]
                   and seal.get("backupSha256") == backupHash,
                   "Stage 08 port 34145 plan/backup seal differs from its reviewed source.")
      interruptOutput = (evidence_file("interrupt-34145.out").read_bytes()
                         + evidence_file("interrupt-34145.err").read_bytes())
      self.require(b"checkpoint -3" in interruptOutput,
                   "Stage 08 port 34145 interruption evidence lacks the expected checkpoint.")
      expectedState = b"3\trunning\n0\n0\n"
      self.require(evidence_file("interrupt-state-34145.out").read_bytes() == expectedState,
                   "Stage 08 port 34145 journal evidence differs from the recorded step-3 interruption.")
      partialRefusal = (evidence_file("refuse-incomplete-34145.out").read_bytes()
                        + evidence_file("refuse-incomplete-34145.err").read_bytes())
      self.require(STAGE08_PARTIAL_SCHEMA_REFUSAL in partialRefusal
                   and not (priorEvidence / "refuse-replay-34145.out").exists()
                   and not (priorEvidence / "interrupted-after-refusal-34145.sql").exists(),
                   "Stage 08 port 34145 did not stop at the exact incomplete-refusal checkpoint.")
      before = evidence_file("interrupted-before-refusal-34145.sql")
      beforeSeal = evidence_file("interrupted-before-refusal-34145.sha256").read_text(encoding="utf-8")
      self.require(beforeSeal == f"{digest(before)}  {before.name}\n",
                   "Stage 08 port 34145 pre-refusal dump checksum does not match.")
      for port in tuple(FAULTS)[1:]:
         prefixes = (f"empty-before-fault-{port}", f"restore-fault-{port}", f"fault-plan-{port}",
                     f"fault-seal-{port}", f"interrupt-{port}", f"journal-catalog-{port}")
         self.require(not any(path.is_file() and any(path.name.startswith(prefix) for prefix in prefixes)
                              for path in priorEvidence.rglob("*")),
                      f"Stage 08 evidence shows later fault port {port} already started; preserve it.")

      resumeName = "08-resume-after-first-refusal-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) \
                   + f"-{os.getpid()}"
      self.evidence = BASE / "evidence" / resumeName
      self.evidence.mkdir(parents=True, exist_ok=False)
      priorFailures = list(record.get("priorFailures", []))
      priorFailures.append({key: record[key] for key in ("status", "startedAt", "finishedAt", "reason")
                            if key in record} | {
                               "evidenceDirectory": "08",
                               "evidenceSha256AtResume": tree_hashes(priorEvidence),
                           })
      self.state["stages"]["8"] = {"status": "RUNNING", "priorFailures": priorFailures,
                                    "resumeEvidenceDirectory": resumeName,
                                    "startedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
      self.state["sourceRevision"] = currentPin
      self.save_state()
      self.lockPath.mkdir()
      with (self.lockPath / "owner.json").open("x", encoding="utf-8", newline="\n") as stream:
         json.dump({"stage": 8, "processId": os.getpid(), "sourceRevision": currentPin}, stream, sort_keys=True)
         stream.write("\n")
      self.save("first-refusal-checkpoint.json", json.dumps({
         "failedEvidence": "08",
         "failedEvidenceSha256": tree_hashes(priorEvidence),
         "faultPort": 34145,
         "fault": -3,
         "lastCompletedStep": 3,
         "schema4VersionPublished": False,
         "recovery": "repeat refusal checks and continue with untouched fault ports 34146-34151",
         "restoreReplayedForPort34145": False,
      }, indent=3, sort_keys=True) + "\n")
      try:
         self.ready(8)
         populated = self.source_record(34142)
         beforeCurrent = self.dump(34145, READER, "resume-before-refusal-34145")
         self.require(digest(beforeCurrent) == digest(before),
                      "Port 34145 changed since its interrupted-schema pre-refusal dump.")
         observed = self.sql(34145, READER,
            "SELECT lastCompletedStep,attemptState FROM MigrationAttempt WHERE version=4; "
            "SELECT COUNT(*) FROM SchemaMigration WHERE version=4; SELECT COUNT(*) FROM Allocation;",
            "resume-interrupt-state-34145")
         self.require(observed == expectedState,
                      f"Port 34145 no longer matches the saved interruption state: {observed!r}.")
         self.cli(34145, READER, "resume-refuse-incomplete-34145", "--verify", expected=1,
                  contains=STAGE08_PARTIAL_SCHEMA_REFUSAL)
         seal = json.loads(sealPath.read_text(encoding="utf-8"))
         args = ["--apply", "--to-version", "4", "--reviewed-plan", str(plan),
                 "--expected-plan-sha256", seal["planSha256"], "--reviewed-backup", str(backup),
                 "--expected-backup-sha256", seal["backupSha256"], "--interrupt-004-at", "-3"]
         self.cli(34145, WRITER, "resume-refuse-replay-34145", *args[:-2], expected=1,
                  contains=STAGE08_PARTIAL_SCHEMA_REFUSAL)
         afterCurrent = self.dump(34145, READER, "resume-after-refusal-34145")
         self.require(digest(beforeCurrent) == digest(afterCurrent),
                      "Read-only refusal checks changed interrupted port 34145.")
         self.stage08_fault_matrix(list(FAULTS.items())[1:], populated)
      except (OSError, RuntimeError, ValueError, KeyError, TypeError, IndexError,
              subprocess.SubprocessError) as error:
         self.finish(8, "FAIL", error)
         self.print_summary()
         raise
      else:
         self.finish(8, "PASS")
         self.print_summary()

   def execute(self, number):
      self.run(number)


def parse_execution_request(arguments):
   legacyRequests = {"--diagnose-stage02-grants", "--recover-stage02-public-grants",
                     "--resume-stage02-after-shutdown"}
   if len(arguments) == 1 and arguments[0] in legacyRequests:
      return arguments[0], None, False
   if arguments and arguments[0] == "--recover-stage02-g03" \
         and arguments[1:] in ([], ["--verbose"]):
      return "--recover-stage02-g03", None, len(arguments) == 2
   if arguments and arguments[0] == "--recover-stage05-ddl-gate" \
         and arguments[1:] in ([], ["--verbose"]):
      return "--recover-stage05-ddl-gate", None, len(arguments) == 2
   if arguments and arguments[0] == "--resume-stage06-after-shutdown" \
         and arguments[1:] in ([], ["--verbose"]):
      return "--resume-stage06-after-shutdown", None, len(arguments) == 2
   if arguments and arguments[0] == "--resume-stage06-after-restores" \
         and arguments[1:] in ([], ["--verbose"]):
      return "--resume-stage06-after-restores", None, len(arguments) == 2
   if arguments and arguments[0] == "--resume-stage06-desktop-check" \
         and arguments[1:] in ([], ["--verbose"]):
      return "--resume-stage06-desktop-check", None, len(arguments) == 2
   if arguments and arguments[0] == "--resume-stage08-after-first-refusal" \
         and arguments[1:] in ([], ["--verbose"]):
      return "--resume-stage08-after-first-refusal", None, len(arguments) == 2
   if arguments and arguments[0] in {f"{value:02d}" for value in STAGES} \
         and arguments[1:] in ([], ["--verbose"]):
      return "stage", int(arguments[0]), len(arguments) == 2
   raise ValueError("Provide a numbered stage 01–08, --recover-stage02-g03, "
                    "--recover-stage05-ddl-gate, --resume-stage06-after-shutdown, "
                    "--resume-stage06-after-restores, --resume-stage06-desktop-check, "
                    "or --resume-stage08-after-first-refusal, "
                    "optionally followed by --verbose.")


def main():
   global VERBOSE_MODE
   action, number, verbose = parse_execution_request(sys.argv[1:])
   VERBOSE_MODE = verbose
   if action == "--diagnose-stage02-grants":
      WindowsRehearsal().diagnose_stage02_grants()
      return
   if action == "--recover-stage02-public-grants":
      WindowsRehearsal().recover_stage02_default_public_grants()
      return
   if action == "--resume-stage02-after-shutdown":
      WindowsRehearsal().resume_stage02_after_shutdown()
      return
   if action == "--recover-stage02-g03":
      WindowsRehearsal(verbose=verbose).recover_stage02_g03()
      return
   if action == "--recover-stage05-ddl-gate":
      WindowsRehearsal(verbose=verbose).recover_stage05_ddl_gate()
      return
   if action == "--resume-stage06-after-shutdown":
      WindowsRehearsal(verbose=verbose).retry_stage06_after_log_guard()
      return
   if action == "--resume-stage06-after-restores":
      WindowsRehearsal(verbose=verbose).resume_stage06_after_restores()
      return
   if action == "--resume-stage06-desktop-check":
      WindowsRehearsal(verbose=verbose).resume_stage06_desktop_check()
      return
   if action == "--resume-stage08-after-first-refusal":
      WindowsRehearsal(verbose=verbose).resume_stage08_after_first_refusal()
      return
   runner = WindowsRehearsal(verbose=verbose)
   runner.run(number)


if __name__ == "__main__":
   try:
      main()
   except KeyboardInterrupt:
      print("Stage C Windows execution interrupted. Preserve the active-stage lock and all evidence.",
            file=sys.stderr, flush=True)
      WindowsRehearsal().print_summary()
      sys.exit(130)
   except (OSError, RuntimeError, ValueError, KeyError, TypeError, IndexError,
           subprocess.SubprocessError) as error:
      print(f"Stage C Windows execution stopped: {operator_text(str(error))}", file=sys.stderr, flush=True)
      if STATE_PATH.exists():
         try:
            WindowsRehearsal().print_summary()
         except (OSError, ValueError, KeyError):
            pass
      else:
         WindowsRehearsal().print_summary()
      sys.exit(1)

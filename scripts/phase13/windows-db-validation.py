#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Native UCRT64 adapter for the Stage F isolated fixture sequence."""
import ctypes
from ctypes import wintypes
import filecmp
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("phase13_db", HERE / "linux-db-validation.py")
db = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(db)
READY_SPEC = importlib.util.spec_from_file_location("phase13_readiness", HERE / "DatabaseReadiness.py")
readiness = importlib.util.module_from_spec(READY_SPEC)
READY_SPEC.loader.exec_module(readiness)
read_password = db.password
shared_run = db.run
BASE = db.REPO / "build-ucrt64-stage-f-db"
FIXTURE = BASE / "fixture"
BUILD = BASE / "tools"
VERSION = "13.0.2-MariaDB"
BINS = {}
OWNER = ""
COMMAND_RECORDER = None
DIAGNOSTIC_ROOT = None
DIAGNOSTIC_SECRETS = ()
PROGRESS_CALLBACK = None
VERBOSE = False
TOOLS = ("TaskCompassMigrate.exe", "TaskCompassSchema3Probe.exe", "TaskCompassDbDiagnostic.exe")
FAILED_ACL_REVISION = "22dd518062e674e48c3a90de80b8d214d2ad757d"
INTERRUPTED_RESTART_REVISION = "d5c9d8039746419b9b29fe9eea55252bae6d384b"
RESTART_BYTES = 128508
RECOVERY_FILES = {
   "scripts/phase13/windows-db-guard.ps1",
   "scripts/phase13/windows-db-launch.sh",
   "scripts/phase13/windows-db-validation.py",
   "tests/Phase13WindowsValidationMocks.py",
}
STAGES = {
   19: (11, "", "11"), 20: (12, "", "12"), 21: (13, "", "13"),
   22: (14, "", "14"), 23: (14, "-restart", "14-restart"),
   24: (15, "", "15"), 25: (15, "-restore", "15-restore"),
}
PURPOSE = {
   18: "Build and pin native UCRT64 database tools",
   19: "Provision a fresh isolated primary instance on 3313",
   20: "Apply 001/002 and capture the synthetic schema-2 baseline",
   21: "Apply corrected migration 003 and verify schema 3",
   22: "Validate native runtime privileges, commands and rollback",
   23: "Restart the isolated primary and compare logical exports",
   24: "Capture and hash the schema-3 backup",
   25: "Restore the verified backup on isolated port 3314 and compare",
   26: "Verify recorded checksums and summarize the completed run",
}


def ps(action, path="", port=0):
   powershell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
   args = [powershell, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
           "-File", HERE / "windows-db-guard.ps1",
           "-Action", action, "-Path", str(path or "."), "-Port", str(port)]
   try:
      result = subprocess.run(args, env=db.CLIENT_ENV, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
   except OSError as error:
      raise RuntimeError(f"PowerShell guard action {action} could not start: {error}.") from None
   if result.returncode != 0:
      stdout = result.stdout.decode("utf-8", errors="replace").strip() or "<empty>"
      stderr = result.stderr.decode("utf-8", errors="replace").strip() or "<empty>"
      paths = None
      if DIAGNOSTIC_ROOT is not None and DIAGNOSTIC_ROOT.is_dir() and not DIAGNOSTIC_ROOT.is_symlink():
         paths = save_process_diagnostics(DIAGNOSTIC_ROOT, f"powershell-{action}",
                                          result.stdout, result.stderr, DIAGNOSTIC_SECRETS,
                                          ensurePrivate=False)
      evidence = (f"stdout evidence {paths[0]}, stderr evidence {paths[1]}" if paths
                  else "no private evidence root was established")
      raise RuntimeError(f"PowerShell guard action {action} failed (exit status {result.returncode}); "
                         f"{evidence}; stdout: {stdout}; stderr: {stderr}")
   if VERBOSE:
      progress(f"PowerShell guard {action} exited 0; result: "
               f"{output_excerpt(redact_output(result.stdout, DIAGNOSTIC_SECRETS))}")
   return result.stdout.decode("utf-8").strip()


def listener(port):
   return json.loads(ps("listener", port=port))


def closed_clients(port):
   db.require(not json.loads(ps("sessions", port=port)), f"Close other fixture clients on port {port}.")


def private(path):
   db.require(ps("acl", path) == "OK", "Unexpected directory ownership or ACL.")


def redact_output(value, secrets):
   output = value if isinstance(value, bytes) else b""
   for secret in secrets:
      if secret:
         encoded = secret if isinstance(secret, bytes) else secret.encode("utf-8")
         output = output.replace(encoded, b"<redacted>")
   return output


def output_excerpt(value, limit=4096):
   text = value.decode("utf-8", errors="replace").strip()
   if len(text) > limit:
      text = "...<truncated>...\n" + text[-limit:]
   return text or "<empty>"


def save_process_diagnostics(root, name, stdout, stderr, secrets=(), *, ensurePrivate=False):
   directory = root / "diagnostics"
   if directory.exists():
      db.require(directory.is_dir() and not directory.is_symlink(),
                 "Unsafe fixture diagnostics directory; preserve the fixture.")
   else:
      directory.mkdir()
      if ensurePrivate:
         private(directory)
   stamp = f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{os.getpid()}-{time.time_ns()}"
   stdoutPath = directory / f"{name}-{stamp}.stdout.log"
   stderrPath = directory / f"{name}-{stamp}.stderr.log"
   for path, data in ((stdoutPath, stdout), (stderrPath, stderr)):
      with path.open("xb") as stream:
         stream.write(redact_output(data, secrets))
   return stdoutPath, stderrPath


def subprocess_failure(operation, returncode, stdout, stderr, stdoutPath, stderrPath):
   return (f"{operation} failed (exit status {returncode}); stdout evidence {stdoutPath}; "
           f"stderr evidence {stderrPath}.\n--- redacted stdout ---\n{output_excerpt(stdout, 12000)}\n"
           f"--- redacted stderr ---\n{output_excerpt(stderr, 12000)}")


def progress(message):
   if PROGRESS_CALLBACK is not None:
      PROGRESS_CALLBACK(message)


def report_process_output(operation, stdout, stderr, secrets=()):
   if VERBOSE:
      progress(f"{operation} captured output follows.\n--- stdout ---\n"
               f"{output_excerpt(redact_output(stdout, secrets), 12000)}\n--- stderr ---\n"
               f"{output_excerpt(redact_output(stderr, secrets), 12000)}")


def run_with_progress(args, *, cwd, env, input=None, operation, heartbeat_seconds=15):
   """Capture both streams while periodically telling the operator the child is still running."""
   try:
      process = subprocess.Popen(args, cwd=cwd, env=env,
                                 stdin=subprocess.PIPE if input is not None else subprocess.DEVNULL,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
   except OSError as error:
      raise RuntimeError(f"{operation} could not start: {error}; command executable {args[0]}.") from None
   started = time.monotonic()
   pendingInput = input
   while True:
      try:
         stdout, stderr = process.communicate(input=pendingInput, timeout=heartbeat_seconds)
         break
      except subprocess.TimeoutExpired:
         pendingInput = None
         elapsed = time.monotonic() - started
         progress(f"{operation} is still running ({elapsed:.0f}s elapsed); stdout/stderr are being captured.")
   return subprocess.CompletedProcess(args, process.returncode, stdout, stderr)


def save_bootstrap_output(path, name, value, secrets):
   """Save bootstrap diagnostics without retaining credentials or their hash."""
   output = redact_output(value, secrets)
   target = path / name
   with target.open("xb") as stream:
      stream.write(output)
   return target


def protected_new(path):
   path.mkdir()
   ps("protect", path)
   private(path)


def discover():
   custom = os.environ.get("TASKCOMPASS_WINDOWS_MARIADB_BIN")
   choices = [Path(custom)] if custom else [Path(os.environ["ProgramFiles"]) / "MariaDB 13.0" / "bin"]
   directory = choices[0]
   db.require(directory.is_absolute() and directory.is_dir(), "Set TASKCOMPASS_WINDOWS_MARIADB_BIN to the installed MariaDB 13.0 bin directory.")
   directory = directory.resolve()
   for key, names in {
      "server": ("mysqld.exe", "mariadbd.exe"), "init": ("mariadb-install-db.exe", "mysql_install_db.exe"),
      "sql": ("mariadb.exe",), "dump": ("mariadb-dump.exe",),
   }.items():
      tool = next((directory / name for name in names if (directory / name).is_file()), None)
      db.require(tool is not None, f"Missing installed MariaDB executable for {key}.")
      BINS[key] = tool
   # The Windows initializer invokes the sibling mysqld.exe.
   db.require(BINS["server"].name == "mysqld.exe", "The installed initializer requires its sibling mysqld.exe.")
   try:
      versionResult = subprocess.run([BINS["server"], "--no-defaults", "--version"],
                                     env=db.CLIENT_ENV, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
   except OSError as error:
      raise RuntimeError(f"MariaDB version query could not start: {error}; executable {BINS['server']}.") from None
   versionOutput = versionResult.stdout + versionResult.stderr
   db.require(versionResult.returncode == 0,
              f"MariaDB version query failed (exit status {versionResult.returncode}): "
              f"{output_excerpt(versionOutput)}")
   db.require(re.search(r"\b" + re.escape(VERSION) + r"\b", versionOutput.decode("utf-8", errors="replace")),
              "Unexpected MariaDB server version.")
   report_process_output("MariaDB version query", versionOutput, b"")
   return installation_stamp()


def installation_stamp():
   return {key: {"path": str(path), "sha256": db.file_hash(path)} for key, path in BINS.items()}


def account_secret(account):
   kernel = ctypes.windll.kernel32
   kernel.GetStdHandle.restype = wintypes.HANDLE
   kernel.GetConsoleMode.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
   handle = kernel.GetStdHandle(-10)
   mode = wintypes.DWORD()
   db.require(kernel.GetConsoleMode(handle, ctypes.byref(mode)),
              "Use an MSYS2 UCRT64 terminal with a native Windows console for secure password input.")
   return read_password(account)


def native_run(args, **options):
   if isinstance(args[0], Path) and args[0].name in {"TaskCompassMigrate", "TaskCompassSchema3Probe"}:
      args = [args[0].with_suffix(".exe"), *args[1:]]
      if args[0].name == "TaskCompassSchema3Probe.exe":
         args[3] = Path(args[3]).as_posix()
   return shared_run(args, **options)


def native_password_hash(secret):
   first = hashlib.sha1(secret.encode("utf-8")).digest()
   return "*" + hashlib.sha1(first).hexdigest().upper()


def process_identity(row, pid, owner, executable, arguments, port=None):
   expectedListener = [{"LocalAddress": "127.0.0.1", "OwningProcess": pid}]
   db.require(row == expectedListener,
              "The listener is not the expected fixture-owned loopback endpoint. "
              f"Port: {port if port is not None else 'unknown'}; expected: {expectedListener}; "
              f"observed: {row}; PID file value: {pid}.")
   info = json.loads(ps("process", port=pid))
   db.require(info["owner"] == owner and Path(info["image"]) == executable
              and info["commandLine"] == subprocess.list2cmdline([str(executable), *arguments]),
              f"Fixture process owner, executable or command line differs on port "
              f"{port if port is not None else 'unknown'} (PID {pid}); observed: {info}.")


class WindowsInstance(db.Instance):
   def __init__(self, root, port):
      self.root = root / str(port)
      self.port = port
      self.data = self.root / "data"
      self.socket = self.root / "unused-socket"
      self.pid = self.root / "server.pid"
      self.config = self.root / "server.ini"
      self.admin = "root"
      self.admin_secret = None

   def configuration(self):
      for path in (self.data, self.pid, self.root):
         db.require(not any(c in str(path) for c in ('"', '\n', '\r')), "Unsafe option file path.")
      return ("[mysqld]\n" f'datadir="{self.data.as_posix()}"\n'
              f'pid-file="{self.pid.as_posix()}"\nlog-error="{(self.root / "server.log").as_posix()}"\n'
              f'tmpdir="{(self.root / "tmp").as_posix()}"\n'
              f"port={self.port}\nbind-address=127.0.0.1\nskip-name-resolve\n"
              f"local-infile=0\nsql-mode={db.MODE}\n")

   def provision(self, *, bootstrap_sql="", admin_secret=None):
      started = time.monotonic()
      db.require(not listener(self.port), f"Port {self.port} is occupied.")
      self.admin_secret = (admin_secret if admin_secret is not None
                           else account_secret(f"new isolated administrator on port {self.port}"))
      protected_new(self.root)
      self.data.mkdir()
      (self.root / "tmp").mkdir()
      private(self.data)
      db.new_file(self.config, self.configuration())
      # No service registration or TCP listener during initialization.
      initializeCommand = [BINS["init"], f"--datadir={self.data}", f"--port={self.port}",
                           "--skip-networking", "--verbose-bootstrap", f"--config={self.config}"]
      if COMMAND_RECORDER is not None:
         COMMAND_RECORDER(initializeCommand)
      progress(f"Port {self.port}: starting MariaDB Windows system-table initializer; private datadir {self.data}.")
      initializeResult = run_with_progress(initializeCommand, cwd=self.root, env=db.CLIENT_ENV,
                                           operation=f"MariaDB initializer for port {self.port}")
      stdoutPath = save_bootstrap_output(self.root, "initialize.stdout.log", initializeResult.stdout,
                                         (*DIAGNOSTIC_SECRETS, self.admin_secret))
      stderrPath = save_bootstrap_output(self.root, "initialize.stderr.log", initializeResult.stderr,
                                         (*DIAGNOSTIC_SECRETS, self.admin_secret))
      db.require(initializeResult.returncode == 0,
                 subprocess_failure(f"MariaDB Windows initializer for port {self.port}",
                                    initializeResult.returncode,
                                    redact_output(initializeResult.stdout,
                                                  (*DIAGNOSTIC_SECRETS, self.admin_secret)),
                                    redact_output(initializeResult.stderr,
                                                  (*DIAGNOSTIC_SECRETS, self.admin_secret)),
                                    stdoutPath, stderrPath))
      progress(f"Port {self.port}: initializer exited 0 after {time.monotonic() - started:.1f}s; "
               f"stdout log {stdoutPath}; stderr log {stderrPath}.")
      report_process_output(f"Port {self.port} initializer", initializeResult.stdout,
                            initializeResult.stderr, (*DIAGNOSTIC_SECRETS, self.admin_secret))
      # The Windows initializer can rewrite ACLs on the newly populated tree.
      progress(f"Port {self.port}: validating initialized-data ACLs.")
      db.require(ps("protect-initialized-data", self.data) == "OK",
                 "Could not verify private ACLs on newly initialized data.")
      private(self.data)
      digest = native_password_hash(self.admin_secret)
      # Configure only the fresh system tables via offline bootstrap stdin,
      # following the initializer's mysql.global_priv password update.
      sql = ("DELETE FROM mysql.global_priv WHERE User='' OR (User='root' AND Host<>'localhost');\n"
             "UPDATE mysql.global_priv SET Host='127.0.0.1', Priv=JSON_SET(Priv,"
             "'$.plugin','mysql_native_password','$.auth_or',JSON_ARRAY(JSON_OBJECT()),"
             f"'$.authentication_string','{digest}') WHERE User='root' AND Host='localhost';\n"
             # --bootstrap enables skip-grant-tables. Direct system-table edits
             # are allowed, but account-management statements such as REVOKE
             # are rejected until FLUSH PRIVILEGES reactivates grant tables.
             "FLUSH PRIVILEGES;\n"
             f"{bootstrap_sql}-- end.")
      bootstrapCommand = [BINS["server"], f"--defaults-file={self.config}", "--bootstrap",
                          "--skip-networking", "--console"]
      if COMMAND_RECORDER is not None:
         COMMAND_RECORDER(bootstrapCommand)
      progress(f"Port {self.port}: starting offline bootstrap with captured console output.")
      bootstrapResult = run_with_progress(bootstrapCommand, cwd=self.root, env=db.CLIENT_ENV,
                                          input=sql.encode("ascii"),
                                          operation=f"MariaDB offline bootstrap for port {self.port}")
      if bootstrapResult.returncode != 0:
         bootstrapSecrets = (*DIAGNOSTIC_SECRETS, digest, self.admin_secret)
         stdoutPath = save_bootstrap_output(self.root, "bootstrap.stdout.log", bootstrapResult.stdout,
                                            bootstrapSecrets)
         stderrPath = save_bootstrap_output(self.root, "bootstrap.stderr.log", bootstrapResult.stderr,
                                            bootstrapSecrets)
         redactedStdout = redact_output(bootstrapResult.stdout, bootstrapSecrets)
         redactedStderr = redact_output(bootstrapResult.stderr, bootstrapSecrets)
         raise RuntimeError(subprocess_failure(f"MariaDB offline bootstrap for port {self.port}",
                                               bootstrapResult.returncode, redactedStdout,
                                               redactedStderr, stdoutPath, stderrPath)
                            + f"\nPreserve partial fixture at {self.root}.")
      save_bootstrap_output(self.root, "bootstrap.stdout.log", bootstrapResult.stdout,
                            (*DIAGNOSTIC_SECRETS, digest, self.admin_secret))
      save_bootstrap_output(self.root, "bootstrap.stderr.log", bootstrapResult.stderr,
                            (*DIAGNOSTIC_SECRETS, digest, self.admin_secret))
      progress(f"Port {self.port}: offline bootstrap exited 0 after {time.monotonic() - started:.1f}s; "
               f"stdout log {self.root / 'bootstrap.stdout.log'}; "
               f"stderr log {self.root / 'bootstrap.stderr.log'}.")
      report_process_output(f"Port {self.port} offline bootstrap", bootstrapResult.stdout,
                            bootstrapResult.stderr, (*DIAGNOSTIC_SECRETS, digest, self.admin_secret))
      self.start()

   def server_arguments(self):
      return [f"--defaults-file={self.config}", "--console"]

   def check_config(self):
      private(self.root)
      private(self.data)
      db.require(not self.config.is_symlink() and self.config.read_text(encoding="utf-8") == self.configuration(),
                 "Fixture configuration changed.")

   def start(self):
      self.check_config()
      db.require(not self.pid.exists() and not listener(self.port),
                 "Fixture PID file or listener remains after readiness inspection; preserve evidence.")
      launcherLog = self.root / "launcher.log"
      args = [str(BINS["server"]), *self.server_arguments()]
      if COMMAND_RECORDER is not None:
         COMMAND_RECORDER(args)
      with launcherLog.open("ab") as log:
         progress(f"Port {self.port}: launching MariaDB on 127.0.0.1 with console log {launcherLog}.")
         try:
            process = subprocess.Popen(args, cwd=self.root, env=db.CLIENT_ENV, stdout=log, stderr=log,
                                       creationflags=subprocess.DETACHED_PROCESS)
         except OSError as error:
            raise RuntimeError(f"MariaDB server startup could not launch for port {self.port}: {error}; "
                               f"console evidence: {launcherLog}.") from None
      started = time.monotonic()
      for attempt in range(60):
         returncode = process.poll()
         if returncode is not None:
            output = redact_output(launcherLog.read_bytes(), (*DIAGNOSTIC_SECRETS, self.admin_secret))
            raise RuntimeError(f"MariaDB server startup exited with status {returncode} for port {self.port}; "
                               f"console evidence: {launcherLog}.\n{output_excerpt(output)}")
         if self.pid.is_file() and listener(self.port):
            db.require(self.pid.read_text(encoding="utf-8").strip() == str(process.pid),
                       f"Unexpected startup PID for port {self.port}; console evidence: {launcherLog}.")
            try:
               process_identity(listener(self.port), process.pid, OWNER, BINS["server"],
                                self.server_arguments(), self.port)
            except (OSError, RuntimeError, ValueError) as error:
               raise RuntimeError(f"MariaDB startup identity verification failed for port {self.port}: {error}; "
                                  f"console evidence: {launcherLog}.") from None
            progress(f"Port {self.port}: server ready and authenticated after {time.monotonic() - started:.1f}s; "
                     f"PID {process.pid}.")
            if VERBOSE:
               progress(f"Port {self.port}: MariaDB console tail:\n"
                        f"{output_excerpt(redact_output(launcherLog.read_bytes(), DIAGNOSTIC_SECRETS), 12000)}")
            return
         if attempt and attempt % 10 == 0:
            progress(f"Port {self.port}: still waiting for listener/PID identity "
                     f"({attempt // 2}s elapsed); server log {launcherLog}.")
         time.sleep(0.5)
      status = process.poll()
      output = redact_output(launcherLog.read_bytes(), (*DIAGNOSTIC_SECRETS, self.admin_secret))
      raise RuntimeError(f"MariaDB startup readiness timed out for port {self.port}; process exit status "
                         f"{status if status is not None else 'still running'}, listener/PID identity not ready; "
                         f"console evidence: {launcherLog}.\n{output_excerpt(output)}")

   def _observe_readiness(self):
      self.check_config()
      db.require(Path(BINS["server"]).is_file(), f"MariaDB server executable is missing: {BINS['server']}.")
      rows = listener(self.port)
      db.require(not self.pid.is_symlink(), "Fixture PID marker is a symlink; preserve and inspect it.")
      markerExists = self.pid.exists()
      pid = None
      if markerExists:
         db.require(self.pid.is_file(), "Fixture PID marker is not a regular file; preserve and inspect it.")
         rawPid = self.pid.read_text(encoding="utf-8").strip()
         db.require(rawPid.isascii() and rawPid.isdecimal() and int(rawPid) > 1,
                    "Fixture PID marker is malformed; preserve and inspect it.")
         pid = int(rawPid)
      if rows:
         db.require(pid is not None, f"Unexpected listener on fixture port {self.port} without its PID marker: {rows}")
         process_identity(rows, pid, OWNER, BINS["server"], self.server_arguments(), self.port)
         return {"state": "running"}
      if pid is not None:
         processState = json.loads(ps("process-status", port=pid))
         db.require(isinstance(processState, dict) and "exists" in processState,
                    f"Could not establish process status for fixture PID {pid}: {processState}")
         if processState["exists"]:
            # A reused PID is never treated as a stale marker. Verify the full
            # process identity; a live unrelated process blocks startup.
            info = json.loads(ps("process", port=pid))
            expectedCommand = subprocess.list2cmdline([str(BINS["server"]), *self.server_arguments()])
            db.require(info.get("owner") == OWNER and Path(info.get("image", "")) == BINS["server"]
                       and info.get("commandLine") == expectedCommand,
                       f"Fixture PID {pid} has been reused by another process; preserve state: {info}")
            raise RuntimeError(f"Expected fixture process {pid} is running without its listener; preserve state.")
      processes = json.loads(ps("fixture-processes", self.root))
      if isinstance(processes, dict):
         processes = [processes]
      db.require(not processes,
                 f"MariaDB process references this fixture but has no verified listener/PID identity: {processes}")
      stale = [self.pid] if markerExists else []
      return {"state": "stopped", "stale_markers": stale}

   def _preserve_stale_markers(self, markers):
      preserved = []
      for marker in markers:
         stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
         target = marker.with_name(marker.name + f".stale-{stamp}-{os.getpid()}")
         db.require(not target.exists() and not target.is_symlink(),
                    f"Stale PID evidence target already exists: {target}")
         os.replace(marker, target)
         preserved.append(target)
      return preserved

   def _verify_readiness(self):
      self.check_config()
      db.require(self.pid.is_file() and not self.pid.is_symlink(), "Missing or unsafe fixture PID after startup.")
      rawPid = self.pid.read_text(encoding="utf-8").strip()
      db.require(rawPid.isascii() and rawPid.isdecimal() and int(rawPid) > 1, "Invalid fixture PID after startup.")
      process_identity(listener(self.port), int(rawPid), OWNER, BINS["server"],
                       self.server_arguments(), self.port)

   def guard(self):
      result = readiness.ensure_ready(
         inspect=self._observe_readiness,
         validate_fixture=self.check_config,
         preserve_markers=self._preserve_stale_markers,
         start=self.start,
         wait=lambda: None,  # start() has a bounded startup/readiness wait.
         verify=self._verify_readiness,
         report=lambda event: progress(f"Port {self.port}: fixture readiness {event}."),
      )
      return result

   def args(self, account, admin=False, binary="sql"):
      self.guard()
      return [BINS[binary], "--no-defaults", "--protocol=TCP", "--host=127.0.0.1",
              f"--port={self.port}", f"--user={self.admin if admin else account}"]

   def sql(self, statement, account="", secret="", admin=False, schema=True, log_error=True):
      if admin and self.admin_secret is None:
         self.admin_secret = account_secret(f"isolated administrator on port {self.port}")
      args = self.args(account, admin) + ["--batch", "--raw", "--skip-column-names", "--binary-mode",
                                          "--default-character-set=utf8mb4"]
      if schema:
         args.append(db.SCHEMA)
      if COMMAND_RECORDER is not None:
         COMMAND_RECORDER(args)
      password = self.admin_secret if admin else secret
      if VERBOSE:
         progress(f"Port {self.port}: starting authenticated SQL operation as "
                  f"{'root' if admin else account or '<unspecified>'}; statement text is suppressed.")
      try:
         result = subprocess.run(args, input=(statement + "\n").encode("utf-8"),
                                 env=db.CLIENT_ENV | {"MYSQL_PWD": password},
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
      except OSError as error:
         raise RuntimeError(f"MariaDB SQL client could not start for port {self.port}: {error}; "
                            f"fixture evidence root: {self.root}.") from None
      if result.returncode != 0:
         secrets = (*DIAGNOSTIC_SECRETS, password, self.admin_secret, secret)
         stdout = redact_output(result.stdout, secrets)
         stderr = redact_output(result.stderr, secrets)
         stdoutPath, stderrPath = save_process_diagnostics(
            self.root, f"sql-{self.port}", stdout, stderr, secrets)
         raise RuntimeError(subprocess_failure(f"MariaDB SQL operation on port {self.port}",
                                               result.returncode, stdout, stderr,
                                               stdoutPath, stderrPath))
      if VERBOSE:
         progress(f"Port {self.port}: SQL operation exited 0; result: "
                  f"{output_excerpt(redact_output(result.stdout, (*DIAGNOSTIC_SECRETS, password)), 12000)}")
      return result.stdout.decode("utf-8")

   def identify(self, account="", secret="", admin=False):
      row = self.sql("SELECT @@port,@@datadir,CURRENT_USER(),DATABASE(),VERSION(),@@SESSION.sql_mode,"
                     "@@foreign_key_checks,@@check_constraint_checks;",
                     account, secret, admin=admin, schema=not admin).rstrip("\n").split("\t")
      user = self.admin if admin else account
      db.require(len(row) == 8 and row[:1] == [str(self.port)] and Path(row[1]) == self.data
                 and row[2:4] == [f"{user}@127.0.0.1", "NULL" if admin else db.SCHEMA]
                 and row[4].startswith(VERSION) and set(row[5].split(",")) == set(db.MODE.split(","))
                 and row[6:] == ["1", "1"],
                 f"Unexpected Windows fixture, schema, authenticated login or SQL mode on port {self.port}; "
                 f"observed identity: {row}")
      return row

   def dump(self, account, secret, destination, *, rows_only=False):
      self.identify(account, secret)
      options = ["--single-transaction", "--skip-lock-tables", "--skip-add-locks", "--skip-disable-keys",
                 "--skip-add-drop-table", "--skip-triggers", "--order-by-primary", "--hex-blob", "--skip-dump-date"]
      if rows_only:
         options += ["--no-create-info", "--skip-comments", "--skip-extended-insert"]
      args = self.args(account, binary="dump") + options + [db.SCHEMA]
      if COMMAND_RECORDER is not None:
         COMMAND_RECORDER(args)
      try:
         with destination.open("xb") as stream:
            result = subprocess.run(args, env=db.CLIENT_ENV | {"MYSQL_PWD": secret},
                                    stdout=stream, stderr=subprocess.PIPE)
      except OSError as error:
         raise RuntimeError(f"MariaDB backup command could not start for port {self.port}: {error}; "
                            f"partial output path: {destination}.") from None
      if result.returncode != 0:
         stderr = redact_output(result.stderr, (*DIAGNOSTIC_SECRETS, secret, self.admin_secret))
         stdoutPath, stderrPath = save_process_diagnostics(
            self.root, f"dump-{self.port}", b"Backup output is preserved separately.", stderr,
            (*DIAGNOSTIC_SECRETS, secret, self.admin_secret))
         raise RuntimeError(subprocess_failure(f"MariaDB backup on port {self.port}", result.returncode,
                                               b"<partial backup preserved>", stderr,
                                               stdoutPath, stderrPath)
                            + f"\nPartial backup evidence: {destination}")
      if VERBOSE:
         progress(f"Port {self.port}: backup completed ({destination.stat().st_size} bytes) at {destination}.")


def stage_build(revision, installation):
   db.require(not BASE.exists() and not BASE.is_symlink(), "Build/fixture already reserved. Preserve it for review.")
   protected_new(BASE)
   evidence = BASE / "18-evidence"
   evidence.mkdir()
   print(f"Evidence directory: {evidence}", flush=True)
   with (evidence / "build.log").open("xb") as log:
      db.run(["cmake", "-G", "Ninja", "-S", db.REPO, "-B", BUILD],
             stdout=log, stderr=log)
      db.run(["cmake", "--build", BUILD, "--target", *(name[:-4] for name in TOOLS), "--parallel", "2"],
             stdout=log, stderr=log)
      db.run([BUILD / "TaskCompassDbDiagnostic.exe"], stdout=log, stderr=log)
   db.require("QMYSQL loadable: yes" in (evidence / "build.log").read_text(encoding="utf-8"),
              "Native QMYSQL plugin is unavailable.")
   db.run(["bash", db.REPO / "scripts/environment-report.sh", "--build-dir", BUILD,
           "--output-dir", evidence, "--context", "stage-f-native-windows-db-build"])
   db.reviewed_checkout(revision)
   record = {"revision": revision, "owner": OWNER, "installation": installation,
             "schema": db.schema_inputs(revision), "binaries": {name: db.file_hash(BUILD / name) for name in TOOLS}}
   verify_embedded(revision)
   db.save(BASE / "18.done.json", record)


def verify_embedded(revision):
   for version, path in enumerate(db.SCHEMA_INPUTS[:3], 1):
      raw = db.run([BUILD / TOOLS[0], "--print-migration", str(version)], stdout=subprocess.PIPE).stdout
      reviewed = db.git_bytes("show", f"{revision}:{path}")
      db.require(raw.replace(b"\r\n", b"\n") == reviewed, "Embedded migration bytes differ.")


def verify_run(revision, installation):
   private(BASE)
   stamp = db.load(BASE / "18.done.json")
   db.require(stamp == {"revision": revision, "owner": OWNER, "installation": installation,
                        "schema": db.schema_inputs(revision), "binaries": {name: db.file_hash(BUILD / name) for name in TOOLS}},
              "Pinned revision, tool hashes, installation or owner changed.")
   verify_embedded(revision)


def verify_recovery_source(revision, original=FAILED_ACL_REVISION):
   db.run(["git", "-C", db.REPO, "merge-base", "--is-ancestor", original, revision])
   changed = db.git_bytes("diff", "--name-only", "--no-renames", "-z", original, revision, "--")
   paths = {path for path in changed.decode("utf-8").split("\0") if path}
   db.require(bool(paths & RECOVERY_FILES) and all(path in RECOVERY_FILES or path.endswith(".md") for path in paths),
              "Recovery includes unexpected source changes; review before reusing the native build.")


def recover_stage19(revision):
   verify_recovery_source(revision)
   private(BASE)
   prior = db.load(BASE / "18.done.json")
   for key in ("server", "init", "sql", "dump"):
      BINS[key] = Path(prior["installation"][key]["path"])
      db.require(BINS[key].is_absolute(), "Invalid recorded MariaDB tool path.")
   verify_run(FAILED_ACL_REVISION, installation_stamp())
   db.require(db.schema_inputs(revision) == prior["schema"], "Recovery schema assets changed.")
   instance = WindowsInstance(FIXTURE, 3313)
   private(FIXTURE)
   private(instance.root)
   db.require(ps("owned", instance.data) == "OK", "Failed data directory identity differs.")
   db.require(not instance.config.is_symlink() and instance.config.read_text(encoding="utf-8") == instance.configuration(),
              "Failed fixture configuration differs.")
   log = FIXTURE / "11-evidence/checkpoint.log"
   db.require(log.is_file() and not log.is_symlink(), "Missing failed ACL checkpoint log.")
   detail = log.read_text(encoding="utf-8")
   db.require("Creation of the database was successful" in detail and "Unexpected fixture ACL" in detail,
              "Recorded failure does not match the reviewed Stage 19 ACL stop.")
   db.require(not (BASE / "active-stage").exists() and not instance.pid.exists()
              and not instance.pid.is_symlink() and not (FIXTURE / "3314").exists()
              and not any(path.exists() for path in FIXTURE.glob("*.done.json"))
              and not any(path.exists() for path in FIXTURE.glob("1[2-5]*-evidence")),
              "Unexpected process marker or later checkpoint evidence.")
   db.require(not listener(3313) and not listener(3314) and not json.loads(ps("fixture-processes", BASE)),
              "An instance or initializer is still active, or a fixture port is occupied.")
   archive = BASE.with_name(BASE.name + "-failed-stage19-22dd518")
   db.require(not archive.exists() and not archive.is_symlink(), "Failed-run archive already exists.")
   print(f"Preserving failed run at: {archive}", flush=True)
   BASE.rename(archive)
   protected_new(BASE)
   evidence = BASE / "18-evidence"
   evidence.mkdir()
   BUILD.mkdir()
   print(f"Evidence directory: {evidence}", flush=True)
   for name in TOOLS:
      shutil.copyfile(archive / "tools" / name, BUILD / name)
   db.require({name: db.file_hash(BUILD / name) for name in TOOLS} == prior["binaries"],
              "Copied executable bytes differ from the original build.")
   db.reviewed_checkout(revision)
   verify_embedded(revision)
   db.save(evidence / "stage19-recovery.json", {
      "archive": str(archive), "builtRevision": FAILED_ACL_REVISION, "revision": revision,
      "failedCheckpointSha256": db.file_hash(archive / "fixture/11-evidence/checkpoint.log"),
      "originalBuildStampSha256": db.file_hash(archive / "18.done.json"),
   })
   db.save(BASE / "18.done.json", prior | {"revision": revision})


def prerequisites(number, revision, *, prior_revision=None):
   for stage, (_, _, marker) in STAGES.items():
      if stage >= number:
         break
      expected = prior_revision if stage < 23 and prior_revision else revision
      db.require(db.load(FIXTURE / f"{marker}.done.json") == {"revision": expected},
                 f"Missing or incompatible checkpoint {stage}.")


def run_checkpoint(number, revision, *, prior_revision=None):
   stage, suffix, marker = STAGES[number]
   prerequisites(number, revision, prior_revision=prior_revision)
   if number == 19:
      db.require(not listener(3313) and not listener(3314), "A fixture port is occupied.")
      protected_new(FIXTURE)
   else:
      private(FIXTURE)
   instance = WindowsInstance(FIXTURE, 3313)
   if number != 19:
      instance.guard()
      closed_clients(3313)
   args = SimpleNamespace(stage=stage, revision=revision, restart=number == 23, restore=number == 25,
                          empty=False, migration_fault=None, baseline_sha256=None, backup_sha256=None)
   if number == 21:
      args.baseline_sha256 = db.load(FIXTURE / "baseline.json")["sha256"]
   if number == 25:
      args.backup_sha256 = db.load(FIXTURE / "15-evidence/backup.json")["sha256"]
   evidence = FIXTURE / f"{stage}{suffix}-evidence"
   evidence.mkdir()
   print(f"Evidence directory: {evidence}", flush=True)
   with (evidence / "checkpoint.log").open("xb") as log:
      db.CHECKPOINT_LOG = log
      try:
         db.execute_operation(args, instance, FIXTURE, BUILD, evidence, suffix, [revision])
      finally:
         db.CHECKPOINT_LOG = None
   db.require(db.load(FIXTURE / f"{marker}.done.json") == {"revision": revision}, "Checkpoint produced no completion marker.")


def summarize(revision, *, prior_revision=None):
   prerequisites(26, revision, prior_revision=prior_revision)
   pairs = [("14-restart-evidence/before.sql", "14-restart-evidence/after.sql"),
            ("15-restore-evidence/primary-rows.sql", "15-restore-evidence/restored-rows.sql")]
   checks = {}
   for left, right in pairs:
      digest = db.file_hash(FIXTURE / left)
      db.require(digest == db.file_hash(FIXTURE / right) and filecmp.cmp(FIXTURE / left, FIXTURE / right, shallow=False),
                 "An ordered comparison no longer matches.")
      checks[left] = checks[right] = digest
   for name, record in [("12-evidence/baseline-v2.sql", "baseline.json"),
                        ("15-evidence/schema3.sql", "15-evidence/backup.json")]:
      checks[name] = db.file_hash(FIXTURE / name)
      db.require(checks[name] == db.load(FIXTURE / record)["sha256"], "A saved backup changed.")
   evidence = BASE / "26-evidence"
   evidence.mkdir()
   print(f"Evidence directory: {evidence}", flush=True)
   db.save(evidence / "summary.json", {"revision": revision, "identity": db.load(FIXTURE / "upgraded.json"),
                                      "checkpoints": list(range(18, 27)), "sha256": checks})


def restart_transition(revision):
   verify_recovery_source(revision, INTERRUPTED_RESTART_REVISION)
   db.require(db.schema_inputs(revision) == db.schema_inputs(INTERRUPTED_RESTART_REVISION),
              "Restart recovery schema assets changed.")
   return {"from": INTERRUPTED_RESTART_REVISION, "to": revision,
           "buildStampSha256": db.file_hash(BASE / "18.done.json"),
           "beforeSha256": db.file_hash(FIXTURE / "14-restart-evidence/before.sql")}


def recover_restart(revision):
   verify_run(INTERRUPTED_RESTART_REVISION, installation_stamp())
   transition = restart_transition(revision)
   prerequisites(23, INTERRUPTED_RESTART_REVISION)
   private(FIXTURE)
   instance = WindowsInstance(FIXTURE, 3313)
   instance.check_config()
   interrupted = FIXTURE / "14-restart-evidence"
   before = interrupted / "before.sql"
   db.require(before.stat().st_size == RESTART_BYTES and not (interrupted / "after.sql").exists()
              and not (FIXTURE / "14-restart.done.json").exists()
              and not (FIXTURE / "15-evidence").exists(), "Unexpected interrupted-restart evidence.")
   db.require(not instance.pid.exists() and not instance.pid.is_symlink() and not listener(3313)
              and not json.loads(ps("fixture-processes", BASE))
              and not json.loads(ps("restart-workers", port=os.getpid())),
              "The fixture or an earlier restart worker is still active.")
   launcher = (instance.root / "launcher.log").read_text(encoding="utf-8").rstrip()
   db.require(launcher.endswith("Shutdown complete")
              and "2026-12-03 21:39:56" in launcher.splitlines()[-1],
              "Expected normal shutdown evidence is missing.")
   stale_lock = BASE / "active-stage"
   private(BASE)
   db.require(stale_lock.is_dir() and not stale_lock.is_symlink() and not any(stale_lock.iterdir()),
              "Unexpected interrupted-stage reservation.")
   evidence = FIXTURE / "14-restart-recovery-evidence"
   evidence.mkdir()
   print(f"Evidence directory: {evidence}", flush=True)
   stale_lock.rename(evidence / "interrupted-stage-reservation")
   stale_lock.mkdir()
   try:
      db.save(evidence / "revision-transition.json", transition)
      with (evidence / "checkpoint.log").open("xb") as log:
         db.CHECKPOINT_LOG = log
         try:
            secret = account_secret(db.RUNTIME)
            instance.start()
            db.require(db.schema_identity(instance, db.RUNTIME, secret, 3) == db.load(FIXTURE / "upgraded.json"),
                       "Restarted fixture identity differs.")
            closed_clients(3313)
            after = interrupted / "after.sql"
            instance.dump(db.RUNTIME, secret, after, rows_only=True)
            db.require(db.file_hash(before) == transition["beforeSha256"]
                       and db.file_hash(after) == transition["beforeSha256"]
                       and filecmp.cmp(before, after, shallow=False), "Restart changed the ordered row projection.")
         finally:
            db.CHECKPOINT_LOG = None
      db.save(FIXTURE / "14-restart.done.json", {"revision": revision})
   finally:
      stale_lock.rmdir()


def main(number, recover=False, restart_recovery=False):
   global OWNER
   db.require(sys.platform == "win32" and os.environ.get("MSYSTEM") == "UCRT64", "Run in native MSYS2 UCRT64.")
   print(f"Stage {number}: {PURPOSE[number]}", flush=True)
   OWNER = ps("identity")
   db.require(re.fullmatch(r"S-1(?:-\d+)+", OWNER), "Cannot determine current Windows user SID.")
   revision = db.git_bytes("rev-parse", "HEAD").decode("ascii").strip()
   db.reviewed_checkout(revision)
   if number == 18:
      if recover:
         recover_stage19(revision)
      else:
         stage_build(revision, discover())
      return
   private(BASE)
   installation = db.load(BASE / "18.done.json")["installation"]
   for key in ("server", "init", "sql", "dump"):
      BINS[key] = Path(installation[key]["path"])
      db.require(BINS[key].is_absolute(), "The recorded native tool path must be absolute.")
   if restart_recovery:
      recover_restart(revision)
      return
   prior = None
   transition = FIXTURE / "14-restart-recovery-evidence/revision-transition.json"
   if transition.exists():
      db.require(number >= 24 and db.load(transition) == restart_transition(revision)
                 and db.load(FIXTURE / "14-restart.done.json") == {"revision": revision},
                 "Restart recovery has no valid completion under this revision.")
      prior = INTERRUPTED_RESTART_REVISION
   verify_run(prior or revision, installation_stamp())
   # Exclusive reservation survives interruptions. A failed checkpoint's
   # evidence directory also prevents that stage from running again.
   lock = BASE / "active-stage"
   lock.mkdir()
   try:
      if number == 26:
         summarize(revision, prior_revision=prior)
      else:
         run_checkpoint(number, revision, prior_revision=prior)
   finally:
      lock.rmdir()


if __name__ == "__main__":
   try:
      number = int(sys.argv[1])
      recover = number == 18 and sys.argv[2:] == ["--recover-stage19"]
      restart_recovery = number == 23 and sys.argv[2:] == ["--recover-restart"]
      db.require(len(sys.argv) == 2 or recover or restart_recovery, "Unexpected Stage F arguments.")
      db.Instance = WindowsInstance
      db.listener = listener
      db.password = account_secret
      db.run = native_run
      main(number, recover, restart_recovery)
      print(f"Stage {number} PASS. Evidence root: {BASE}")
   except (OSError, RuntimeError, ValueError, KeyError, subprocess.CalledProcessError) as error:
      print(f"FAIL: {error}. Preserve evidence under {BASE} and stop.", file=sys.stderr)
      sys.exit(1)

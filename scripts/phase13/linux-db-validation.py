#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Operator-only Phase 1.3 Linux MariaDB fixture checkpoints."""

import argparse
import getpass
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time

if sys.platform == "linux":
   import fcntl
   import pwd

READY_MODULE_SPEC = importlib.util.spec_from_file_location(
   "phase13_readiness", Path(__file__).with_name("DatabaseReadiness.py"))
readiness = importlib.util.module_from_spec(READY_MODULE_SPEC)
READY_MODULE_SPEC.loader.exec_module(readiness)

REPO = Path(__file__).resolve().parents[2]
SCHEMA = "taskcompass_phase13_test"
MIGRATOR = SCHEMA
RUNTIME = "taskcompass_phase13_app"
RESTORER = "taskcompass_phase13_restore"
MODE = "STRICT_ALL_TABLES,NO_ZERO_DATE,NO_ZERO_IN_DATE,NO_ENGINE_SUBSTITUTION"
BINS = {"server": "/usr/sbin/mariadbd", "init": "/usr/bin/mariadb-install-db",
        "sql": "/usr/bin/mariadb", "dump": "/usr/bin/mariadb-dump", "ss": "/usr/sbin/ss"}
PURPOSE = {
   11: "Initialize and provision a fresh primary fixture on port 3313.",
   12: "Bootstrap schema 2, seed synthetic tasks, and capture a rollback dump.",
   13: "Apply migration 003 against the reviewed schema-2 baseline.",
   14: "Run standalone native schema-3 probes or compare a planned restart.",
   15: "Back up schema 3, or restore a reviewed backup into a fresh instance on port 3314.",
}
CLIENT_ENV = {key: value for key, value in os.environ.items()
              if not key.startswith(("TASKCOMPASS_", "MYSQL_", "MARIADB_"))}
CHECKPOINT_LOG = None


class ReadinessInspectionError(RuntimeError):
   """The host did not provide enough evidence to classify fixture readiness."""


def require(condition, message):
   if not condition:
      raise RuntimeError(message)


def run(args, **options):
   if CHECKPOINT_LOG is not None:
      options.setdefault("stdout", CHECKPOINT_LOG)
      options.setdefault("stderr", CHECKPOINT_LOG)
   return subprocess.run(args, env=options.pop("env", CLIENT_ENV), check=True, **options)


def output(args, **options):
   return run(args, stdout=subprocess.PIPE, encoding="utf-8", **options).stdout


def listener(port):
   """Inspect listeners or fail closed when the kernel does not expose them."""
   try:
      result = subprocess.run([BINS["ss"], "-H", "-ltnp", f"sport = :{port}"],
                              env=CLIENT_ENV, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              encoding="utf-8", check=False)
   except OSError as error:
      raise ReadinessInspectionError(f"Cannot establish listener state for port {port}: {error}") from None
   stderr = result.stderr.strip()
   if result.returncode != 0 or stderr:
      detail = stderr or result.stdout.strip() or "no diagnostic output"
      raise ReadinessInspectionError(f"Listener state for port {port} is indeterminate "
                                     f"(ss exit {result.returncode}): {detail}")
   return result.stdout


def private_directory(path):
   info = path.lstat()
   require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid()
           and not info.st_mode & 0o077, f"Unsafe fixture directory: {path}")


def verified_stale_listener(root, rows, *, config, data, server, process_root=Path("/proc")):
   """Return a proven live fixture process whose marker pair was preserved as stale evidence."""
   listener_rows = rows.splitlines()
   if len(listener_rows) != 1:
      return None
   pid_matches = re.findall(r'pid=(\d+),', listener_rows[0])
   if len(pid_matches) != 1 or f"127.0.0.1:{root.name}" not in listener_rows[0].split():
      return None
   pid = pid_matches[0]
   pid_markers = []
   try:
      marker_entries = root.glob("server.pid.stale-*")
      for marker in marker_entries:
         try:
            marker_info = marker.lstat()
         except FileNotFoundError:
            continue
         except OSError as error:
            raise ReadinessInspectionError(f"Cannot inspect preserved PID marker {marker}: {error}") from None
         if not stat.S_ISREG(marker_info.st_mode):
            continue
         try:
            marker_text = marker.read_text(encoding="utf-8").strip()
         except FileNotFoundError:
            continue
         except OSError as error:
            raise ReadinessInspectionError(f"Cannot read preserved PID marker {marker}: {error}") from None
         if marker_text == pid:
            pid_markers.append(marker)
   except OSError as error:
      raise ReadinessInspectionError(f"Cannot enumerate preserved PID markers in {root}: {error}") from None
   if len(pid_markers) != 1:
      return None
   suffix = pid_markers[0].name.removeprefix("server.pid.stale-")
   socket_marker = root / f"server.sock.stale-{suffix}"
   try:
      socket_info = socket_marker.lstat()
      if not stat.S_ISSOCK(socket_info.st_mode):
         return None
      process = process_root / pid
      if process.stat().st_uid != os.getuid():
         return None
      command = (process / "cmdline").read_bytes().split(b"\0")
      cwd = Path(os.readlink(process / "cwd"))
   except OSError as error:
      raise ReadinessInspectionError(f"Cannot establish preserved listener process identity "
                                     f"for PID {pid}: {error}") from None
   expected = [os.fsencode(server), os.fsencode(f"--defaults-file={config}")]
   if command[:2] != expected or cwd != data:
      return None
   return {"pid": pid, "pid_marker": pid_markers[0], "socket_marker": socket_marker}


def new_file(path, text):
   with path.open("x", encoding="utf-8", newline="\n") as stream:
      stream.write(text)


def save(path, value):
   new_file(path, json.dumps(value, indent=2) + "\n")


def load(path):
   require(path.is_file() and not path.is_symlink(), f"Missing fixture evidence: {path}")
   return json.loads(path.read_text(encoding="utf-8"))


def password(account):
   require(sys.stdin.isatty(), "An interactive terminal is required for secure credential entry.")
   value = getpass.getpass(f"Fixture password for {account}: ")
   require("\0" not in value, "Fixture password cannot contain NUL")
   return value


class Instance:
   def __init__(self, root, port):
      self.root = root / str(port)
      self.port = port
      self.data = self.root / "data"
      self.socket = self.root / "server.sock"
      self.pid = self.root / "server.pid"
      self.config = self.root / "server.cnf"
      self.admin = pwd.getpwuid(os.getuid()).pw_name
      self._adopted_markers = None

   def provision(self):
      require(not listener(self.port), f"Port {self.port} is already in use.")
      require(len(os.fsencode(self.socket)) < 104, "Choose a shorter fixture root for the Unix socket.")
      self.root.mkdir(mode=0o700)
      self.data.mkdir(mode=0o700)
      (self.root / "tmp").mkdir(mode=0o700)
      new_file(self.config, self.configuration())
      run([BINS["init"], "--no-defaults", "--basedir=/usr", f"--datadir={self.data}",
           "--auth-root-authentication-method=socket", f"--auth-root-socket-user={self.admin}",
           f"--tmpdir={self.root / 'tmp'}", "--skip-test-db", "--skip-name-resolve"])
      self.start()

   def configuration(self):
      return ("[mariadbd]\n" f'datadir="{self.data}"\nsocket="{self.socket}"\n'
              f'pid-file="{self.pid}"\nlog-error="{self.root / "server.log"}"\n'
              f'tmpdir="{self.root / "tmp"}"\n'
              f"port={self.port}\nbind-address=127.0.0.1\nskip-name-resolve\n"
              f"local-infile=0\nsql-mode={MODE}\n")

   def start(self):
      require(self.config.read_text(encoding="utf-8") == self.configuration(), "Fixture configuration changed.")
      self._validate_server_executable()
      require(not self.pid.exists() and not self.socket.exists() and not listener(self.port),
              "Fixture PID, socket or listener remains after readiness inspection; preserve evidence.")
      command = [BINS["server"], f"--defaults-file={self.config}"]
      self._record_readiness(f"launch command: {command!r}")
      try:
         with (self.root / "launcher.log").open("ab") as log:
            process = subprocess.Popen(command, env=CLIENT_ENV, stdout=log, stderr=log,
                                       start_new_session=True)
      except OSError as error:
         self._record_readiness(f"launch failed; exit status unavailable: {error}")
         raise
      for _ in range(120):
         returncode = process.poll()
         if returncode is not None:
            self._record_readiness(f"server startup exited with status {returncode}")
            raise RuntimeError(f"Isolated server startup exited with status {returncode}; preserve "
                               f"{self.root / 'launcher.log'} and {self.root / 'server.log'}.")
         if self.pid.is_file() and self.socket.is_socket():
            rows = listener(self.port)
            if rows and f"pid={process.pid}," in rows:
               self._verify_process()
               self._record_readiness(f"server ready; pid {process.pid}")
               return
         time.sleep(0.25)
      status = process.poll()
      self._record_readiness(f"readiness timed out after 30 seconds; exit status "
                             f"{status if status is not None else 'still running'}")
      raise RuntimeError(f"Isolated server readiness timed out after 30 seconds; exit status "
                         f"{status if status is not None else 'still running'}; preserve "
                         f"{self.root / 'launcher.log'} and {self.root / 'server.log'}.")

   def _observe_readiness(self):
      try:
         return self._observe_readiness_checked()
      except ReadinessInspectionError as error:
         return {"state": "indeterminate", "reason": str(error)}

   def _observe_readiness_checked(self):
      self._adopted_markers = None
      private_directory(self.root)
      private_directory(self.data)
      require(not self.config.is_symlink() and self.config.read_text(encoding="utf-8") == self.configuration(),
              "Unexpected fixture configuration.")
      self._validate_server_executable()
      require(not self.pid.is_symlink() and not self.socket.is_symlink(),
              "Fixture PID/socket marker is a symlink; preserve and inspect it.")
      markerExists = self.pid.exists()
      pid = None
      if markerExists:
         require(self.pid.is_file(), "Fixture PID marker is not a regular file.")
         rawPid = self.pid.read_text(encoding="utf-8").strip()
         require(rawPid.isascii() and rawPid.isdecimal() and int(rawPid) > 1,
                 "Fixture PID marker is malformed; preserve and inspect it.")
         pid = rawPid
      rows = listener(self.port).splitlines()
      if rows:
         if pid is None:
            adopted = verified_stale_listener(
               self.root, "\n".join(rows), config=self.config, data=self.data,
               server=BINS["server"])
            if adopted is not None:
               self._adopted_markers = adopted
               return {"state": "running", "preserved_markers": [
                  str(adopted["pid_marker"]), str(adopted["socket_marker"])]}
         require(pid is not None and len(rows) == 1 and f"127.0.0.1:{self.port}" in rows[0].split()
                 and f"pid={pid}," in rows[0],
                 f"Unexpected listener on fixture port {self.port}: {rows}; expected PID {pid}.")
         self._verify_process(pid)
         require(self.socket.is_socket(), "Running fixture has no expected Unix socket.")
         return {"state": "running"}
      if pid is not None:
         try:
            process = Path("/proc") / pid
            processInfo = process.stat()
         except FileNotFoundError:
            processInfo = None
         except OSError as error:
            raise ReadinessInspectionError(f"Cannot establish process identity for fixture PID {pid}: {error}") from None
         if processInfo is not None:
            try:
               cmdline = (process / "cmdline").read_bytes().split(b"\0")[:2]
            except OSError as error:
               raise ReadinessInspectionError(f"Cannot establish process identity for fixture PID {pid}: {error}") from None
            expected = [os.fsencode(BINS["server"]), os.fsencode(f"--defaults-file={self.config}")]
            require(processInfo.st_uid == os.getuid() and cmdline == expected,
                    f"Fixture PID {pid} was reused by an unrelated process; preserve evidence.")
            raise RuntimeError(f"Expected fixture process {pid} is alive without its listener; preserve evidence.")
      expectedConfig = os.fsencode(f"--defaults-file={self.config}")
      matchingProcesses = []
      try:
         processEntries = Path("/proc").iterdir()
      except OSError as error:
         raise ReadinessInspectionError(f"Cannot establish complete MariaDB process state from /proc: {error}") from None
      try:
         for candidate in processEntries:
            if candidate.name.isdecimal():
               try:
                  command = (candidate / "cmdline").read_bytes().split(b"\0")
               except FileNotFoundError:
                  continue
               except OSError as error:
                  raise ReadinessInspectionError(f"Cannot establish complete MariaDB process state "
                                                 f"while inspecting {candidate}: {error}") from None
               if expectedConfig in command:
                  matchingProcesses.append(candidate.name)
      except OSError as error:
         raise ReadinessInspectionError(f"Cannot establish complete MariaDB process state from /proc: {error}") from None
      require(not matchingProcesses,
              f"MariaDB process references this fixture without a verified PID/listener: {matchingProcesses}")
      stale = [self.pid] if markerExists else []
      if self.socket.exists():
         require(self.socket.is_socket(), "Unexpected non-socket fixture socket marker; preserve and inspect it.")
         stale.append(self.socket)
      return {"state": "stopped", "stale_markers": stale}

   def _verify_process(self, expectedPid=None):
      if self._adopted_markers is not None and not self.pid.exists():
         adopted = self._adopted_markers
         pid = adopted["pid"]
         require(adopted["pid_marker"].read_text(encoding="utf-8").strip() == pid
                 and not adopted["pid_marker"].is_symlink()
                 and not adopted["socket_marker"].is_symlink()
                 and adopted["socket_marker"].is_socket(),
                 "Preserved fixture markers changed during readiness verification.")
         process = Path("/proc") / pid
         require(process.stat().st_uid == os.getuid()
                 and (process / "cmdline").read_bytes().split(b"\0")[:2]
                 == [os.fsencode(BINS["server"]), os.fsencode(f"--defaults-file={self.config}")]
                 and Path(os.readlink(process / "cwd")) == self.data,
                 "Preserved fixture listener process identity changed.")
         rows = listener(self.port).splitlines()
         require(len(rows) == 1 and f"127.0.0.1:{self.port}" in rows[0].split()
                 and f"pid={pid}," in rows[0],
                 f"The loopback listener does not belong to preserved fixture PID {pid}: {rows}.")
         return
      require(self.pid.is_file() and not self.pid.is_symlink(), "Missing fixture PID after startup.")
      pid = self.pid.read_text(encoding="utf-8").strip()
      require(pid.isascii() and pid.isdecimal() and int(pid) > 1, "Invalid fixture PID after startup.")
      if expectedPid is not None:
         require(pid == str(expectedPid), "Fixture PID changed during startup.")
      process = Path("/proc") / pid
      require(process.stat().st_uid == os.getuid()
              and (process / "cmdline").read_bytes().split(b"\0")[:2]
              == [os.fsencode(BINS["server"]), os.fsencode(f"--defaults-file={self.config}")],
              "The listener PID was not started with the fixture configuration.")
      rows = listener(self.port).splitlines()
      require(len(rows) == 1 and f"127.0.0.1:{self.port}" in rows[0].split()
              and f"pid={pid}," in rows[0],
              f"The loopback listener does not belong to fixture PID {pid}: {rows}.")

   def _validate_server_executable(self):
      executable = Path(BINS["server"])
      require(executable.is_file() and os.access(executable, os.X_OK),
              f"MariaDB server executable is missing or not executable: {executable}.")
      result = subprocess.run([str(executable), "--no-defaults", "--version"],
                              env=CLIENT_ENV, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
      observed = (result.stdout + result.stderr).decode("utf-8", errors="replace")
      require(result.returncode == 0 and "10.5.29-MariaDB" in observed,
              f"MariaDB executable/version verification failed (exit {result.returncode}): {observed.strip()}")

   def _preserve_stale_markers(self, markers):
      preserved = []
      stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
      for marker in markers:
         target = marker.with_name(marker.name + f".stale-{stamp}-{os.getpid()}")
         require(not target.exists() and not target.is_symlink(),
                 f"Stale marker evidence target already exists: {target}")
         os.replace(marker, target)
         preserved.append(target)
      return preserved

   def _record_readiness(self, message):
      stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
      with (self.root / "readiness.log").open("a", encoding="utf-8", newline="\n") as stream:
         stream.write(f"{stamp} port={self.port} {message}\n")

   def guard(self):
      return readiness.ensure_ready(
         inspect=self._observe_readiness,
         validate_fixture=lambda: (private_directory(self.root), private_directory(self.data),
                                   require(self.config.read_text(encoding="utf-8") == self.configuration(),
                                           "Fixture configuration changed."),
                                   self._validate_server_executable()),
         preserve_markers=self._preserve_stale_markers,
         start=self.start,
         wait=lambda: None,  # start() performs the bounded PID/socket/listener wait.
         verify=self._verify_process,
         report=lambda event: (self._record_readiness(f"readiness {event}"),
                               print(f"Fixture {self.port}: readiness {event}.", flush=True)),
      )

   def args(self, account, admin=False, binary="sql"):
      self.guard()
      if admin:
         return [BINS[binary], "--no-defaults", "--protocol=SOCKET", f"--socket={self.socket}", f"--user={self.admin}"]
      return [BINS[binary], "--no-defaults", "--protocol=TCP", "--host=127.0.0.1",
              f"--port={self.port}", f"--user={account}"]

   def sql(self, statement, account="", secret="", admin=False, schema=True, log_error=True):
      args = self.args(account, admin) + ["--batch", "--raw", "--skip-column-names", "--binary-mode", "--default-character-set=utf8mb4"]
      if schema:
         args += [SCHEMA]
      # SQL and credentials stay out of process arguments. Suppress raw SQL error
      # output when provisioning because MariaDB can echo secret-bearing input.
      return output(args, input=statement + "\n", env=CLIENT_ENV | {"MYSQL_PWD": secret},
                    stderr=CHECKPOINT_LOG if log_error else subprocess.DEVNULL)

   def identify(self, account="", secret="", admin=False):
      identity = self.sql("SELECT @@port,@@datadir,@@socket,CURRENT_USER(),DATABASE(),VERSION(),"
                          "@@SESSION.sql_mode,@@foreign_key_checks,@@check_constraint_checks;",
                          account, secret, admin=admin, schema=not admin).rstrip("\n").split("\t")
      user = f"{self.admin}@localhost" if admin else f"{account}@127.0.0.1"
      require(len(identity) == 9 and identity[0] == str(self.port)
              and Path(identity[1]) == self.data and Path(identity[2]) == self.socket
              and identity[3:5] == [user, "NULL" if admin else SCHEMA]
              and identity[5].startswith("10.5.29-MariaDB")
              and set(identity[6].split(",")) == set(MODE.split(","))
              and identity[7:] == ["1", "1"], "Server, account, schema or SQL modes differ from the reviewed fixture.")
      return identity

   def dump(self, account, secret, destination, *, rows_only=False):
      self.identify(account, secret)
      options = ["--single-transaction", "--skip-lock-tables", "--skip-add-locks", "--skip-disable-keys",
                 "--skip-add-drop-table", "--skip-triggers", "--order-by-primary", "--hex-blob", "--skip-dump-date"]
      if rows_only:
         options += ["--no-create-info", "--skip-comments", "--skip-extended-insert"]
      with destination.open("xb") as stream:
         run(self.args(account, binary="dump") + options + [SCHEMA],
             env=CLIENT_ENV | {"MYSQL_PWD": secret}, stdout=stream)


def grant_runtime(version):
   editable = ["Task", "Pillar", "Project", "Objective"]
   grants = {table: "INSERT, UPDATE" for table in editable}
   grants.update(CommandRecord="INSERT", LocalChange="INSERT")
   if version == 3:
      grants = {
         "Context": "INSERT, UPDATE", "TaskContext": "INSERT, UPDATE",
         "WorkEntry": "INSERT, UPDATE (voidedAt,voidedByCommandId,localRevision)",
      }
   return "\n".join(f"GRANT {privileges} ON {SCHEMA}.{table} TO '{RUNTIME}'@'127.0.0.1';"
                    for table, privileges in grants.items())


def verify_runtime_denials(instance, secret, evidence):
   statements = ["DELETE FROM Task WHERE 1=0;",
                 "UPDATE SchemaMigration SET appliedAt=appliedAt WHERE 1=0;",
                 "UPDATE CommandRecord SET afterSnapshot=afterSnapshot WHERE 1=0;",
                 "UPDATE LocalChange SET immutablePayload=immutablePayload WHERE 1=0;",
                 "UPDATE WorkEntry SET note=note WHERE 1=0;"]
   results = []
   for statement in statements:
      instance.identify(RUNTIME, secret)
      try:
         output(instance.args(RUNTIME) + ["--batch", "--binary-mode", SCHEMA],
                input=statement + "\n", stderr=subprocess.PIPE, env=CLIENT_ENV | {"MYSQL_PWD": secret})
      except subprocess.CalledProcessError as error:
         require(re.search(r"ERROR (1142|1143) \(", error.stderr or ""), "Expected an explicit runtime privilege denial.")
         results.append(statement + "\n" + error.stderr)
      else:
         raise RuntimeError("A prohibited runtime statement was accepted.")
   new_file(evidence / "runtime-denials.log", "\n".join(results))


def account_passwords(accounts):
   return {account: password(account) for account, _ in accounts}


def create_accounts(instance, accounts, secrets):
   instance.identify(admin=True)
   statements = ["SET SESSION sql_mode='NO_BACKSLASH_ESCAPES';",
                 f"CREATE DATABASE {SCHEMA} CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;"]
   for account, grants in accounts:
      secret = secrets[account].replace("'", "''")
      statements += [f"CREATE USER '{account}'@'127.0.0.1' IDENTIFIED BY '{secret}';",
                     f"GRANT {grants} ON {SCHEMA}.* TO '{account}'@'127.0.0.1';"]
   try:
      instance.sql("\n".join(statements), admin=True, schema=False, log_error=False)
   except subprocess.CalledProcessError:
      raise RuntimeError("Provisioning SQL failed. Inspect actual fixture state through a separately reviewed procedure.") from None


def app_env(instance, account, secret, *, migration=False):
   prefix = "TASKCOMPASS_PHASE13_TEST_DB_" if migration else "TASKCOMPASS_DB_"
   return CLIENT_ENV | {prefix + key: value for key, value in
                       {"ISOLATED": "1", "HOST": "127.0.0.1", "PORT": str(instance.port),
                        "NAME": SCHEMA, "USER": account, "PASSWORD": secret}.items()}


def schema_identity(instance, account, secret, version):
   instance.identify(account, secret)
   data, fingerprint = instance.sql(
      f"SELECT id FROM Dataset; SELECT schemaFingerprint FROM SchemaMigration WHERE version={version};",
      account, secret).splitlines()
   require(re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", data)
           and re.fullmatch(r"[0-9a-f]{64}", fingerprint), "Invalid dataset or fingerprint.")
   return {"dataset": data, "fingerprint": fingerprint}


def file_hash(path):
   require(path.is_file() and not path.is_symlink(), f"Missing regular evidence file: {path}")
   with path.open("rb") as stream:
      digest = hashlib.sha256()
      for block in iter(lambda: stream.read(1024 * 1024), b""):
         digest.update(block)
      return digest.hexdigest()


REVISION = r"[0-9a-f]{40}"
DOCS_EXCLUSION = ":(exclude,glob)**/*.md"
SCHEMA_INPUTS = (
   "migrations/mariadb/001_PersistentTaskFoundation.sql",
   "migrations/mariadb/002_OrganizationalManagement.sql",
   "migrations/mariadb/003_ContextsAndDailyWork.sql",
   "migrations/mariadb/SchemaManifest.json",
   "migrations/mariadb/Schema3Manifest.json",
   "src/infrastructure/storage/Migrations.qrc",
)
CHECKPOINTS = ("11", "12", "13", "14", "14-restart", "15", "15-restore")
SUCCESSOR_CANDIDATE = {
   SCHEMA_INPUTS[2]: ("86e4a84969a6eb36e77682ef2b8410546dbd511607a11840c817568c294abf32",
                     "b2a5d4921f1a8c670882bc2f97ab36319dd14118884592f7ef17b8a17d2db507"),
   SCHEMA_INPUTS[4]: ("a2c60f2787bb0aa4de6eb00caa0414a792f5733746e3e9597867b66e719220f5",
                     "de883c472a66815033a67056e4e9c31d41cfeba943565a2ffc054525f42e399a"),
}


def git_bytes(*args):
   return run(["git", "-C", REPO, *args], stdout=subprocess.PIPE).stdout


def reviewed_checkout(revision):
   require(revision and re.fullmatch(REVISION, revision)
           and git_bytes("rev-parse", "HEAD").decode("ascii").strip() == revision
           and not git_bytes("status", "--porcelain", "--untracked-files=all", "--", ".", DOCS_EXCLUSION),
           "HEAD must match the reviewed revision and source changes must be committed (Markdown edits are allowed).")


def schema_inputs(revision):
   return {path: hashlib.sha256(git_bytes("show", f"{revision}:{path}")).hexdigest() for path in SCHEMA_INPUTS}


def provisioning_identity(instance):
   root = instance.root.parent
   allocation = load(root / "allocated.json")
   original = allocation["revision"]
   require(re.fullmatch(REVISION, original) and allocation["root"] == str(root)
           and load(root / "11.done.json") == {"revision": original},
           "Provisioning evidence does not match this fixture.")
   evidence = root / "11-evidence"
   for account in (MIGRATOR, RUNTIME):
      identity = load(evidence / f"{account}.json")
      require(identity[:5] == [str(instance.port), str(instance.data) + "/", str(instance.socket),
                              f"{account}@127.0.0.1", SCHEMA], "Saved provisioning identity differs.")
   paths = ["allocated.json", "11.done.json", "3313/server.cnf"]
   paths += [f"11-evidence/{account}.{suffix}" for account in (MIGRATOR, RUNTIME) for suffix in ("json", "grants")]
   require(instance.config.read_text(encoding="utf-8") == instance.configuration(), "Fixture configuration changed.")
   return original, {path: file_hash(root / path) for path in paths}


def revision_chain(instance):
   root = instance.root.parent
   original, identity = provisioning_identity(instance)
   revisions = [original]
   directory = root / "revision-transitions"
   if directory.exists() or directory.is_symlink():
      private_directory(directory)
      for index, path in enumerate(sorted(directory.iterdir()), 1):
         record = load(path)
         require(path.name == f"{index:04d}.json" and record["from"] == revisions[-1]
                 and re.fullmatch(REVISION, record["to"]) and record["to"] not in revisions
                 and record["provisioning"] == identity
                 and record == transition_record(instance, revisions[-1], record["to"], identity, original,
                                                 successor=record.get("mode") == "schema3-daily-correction"),
                 "Invalid fixture revision history.")
         revisions.append(record["to"])
   return revisions, identity


def transition_record(instance, previous, revision, identity, original, *, successor=False):
   run(["git", "-C", REPO, "merge-base", "--is-ancestor", previous, revision])
   before = schema_inputs(previous)
   hashes = schema_inputs(revision)
   if successor:
      require(instance.root.parent == REPO / "build-phase13-db/run-linux-02"
              and original == "67a83cc30066292334d475ece2c0e2f5bac5a1c9",
              "The schema-3 correction is approved for review only on the preserved run-linux-02 fixture.")
      expected = before.copy()
      for path, (old, new) in SUCCESSOR_CANDIDATE.items():
         require(before[path] == old, "Unexpected previous schema-3 candidate checksum.")
         expected[path] = new
      require(hashes == expected, "The successor differs from the reviewed schema-3 candidate or changes other schema assets.")
   else:
      require(hashes == before, "Migration, manifest or resource checksum changed.")
   diff = git_bytes("diff", "--no-ext-diff", "--no-textconv", "--no-color", "--no-renames",
                    "--full-index", "--binary", previous, revision, "--")
   files = git_bytes("diff", "--name-status", "--no-renames", previous, revision, "--").decode("utf-8").splitlines()
   record = {"from": previous, "to": revision, "fixture": str(instance.root.parent),
             "provisioningRevision": original, "provisioning": identity, "schemaInputs": hashes,
             "diffSha256": hashlib.sha256(diff).hexdigest(), "changedFiles": files}
   if successor:
      record.update(mode="schema3-daily-correction", previousSchemaInputs=before)
   return record


def approve_transition(instance, args, revisions, identity):
   root = instance.root.parent
   require(args.from_revision == revisions[-1] and args.revision not in revisions,
           "Transition must start at the current approved revision and target a new revision.")
   for checkpoint in CHECKPOINTS:
      marker = root / f"{checkpoint}.done.json"
      evidence = root / f"{checkpoint}-evidence"
      if marker.exists() or evidence.exists():
         require(marker.exists() and load(marker)["revision"] in revisions,
                 f"Checkpoint {checkpoint} is incomplete or has unapproved provenance. Inspect before transitioning.")
   if args.successor_candidate:
      paths = [root / f"{stage}{suffix}" for stage in CHECKPOINTS[1:] for suffix in ("-evidence", ".done.json")]
      paths += [root / name for name in ("baseline.json", "upgraded.json", "3314")]
      require(not any(path.exists() or path.is_symlink() for path in paths),
              "The corrected schema-3 candidate requires a provisioning-only fixture with no Stage 12 or later activity.")
   record = transition_record(instance, revisions[-1], args.revision, identity, revisions[0],
                              successor=args.successor_candidate)
   print(json.dumps(record, indent=2))
   if args.approve_transition:
      require(args.reviewed_diff_sha256 == record["diffSha256"], "Explicit approval of the reviewed diff SHA-256 is required.")
      directory = root / "revision-transitions"
      directory.mkdir(mode=0o700, exist_ok=True)
      private_directory(directory)
      save(directory / f"{len(revisions):04d}.json", record)


def verify_build(build, revision, revisions, binaries):
   require(build and build.is_absolute(), "Supply the absolute path of the reviewed native build.")
   stamp = load(build / "phase13-build.json")
   built = stamp["revision"]
   require(built in revisions and not git_bytes("diff", "--name-only", built, revision, "--", ".", DOCS_EXCLUSION),
           "Source affecting validation changed. Prepare a build at the current approved revision.")
   require(stamp == {"revision": built, "binaries": {name: file_hash(build / name) for name in binaries}},
           "The build binaries do not match their reviewed provenance.")
   for version, path in enumerate(SCHEMA_INPUTS[:3], 1):
      embedded = run([build / "TaskCompassMigrate", "--print-migration", str(version)], stdout=subprocess.PIPE).stdout
      require(embedded == git_bytes("show", f"{revision}:{path}"), "Embedded migration differs from reviewed bytes.")


def main():
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("stage", type=int, choices=PURPOSE)
   action = parser.add_mutually_exclusive_group()
   action.add_argument("--execute", action="store_true", help="Execute only after explicit approval of this operation.")
   action.add_argument("--prepare-build", action="store_true", help="Build and record reviewed binaries offline (Stage 11).")
   action.add_argument("--review-transition", action="store_true", help="Review an offline revision transition (Stage 11).")
   action.add_argument("--approve-transition", action="store_true", help="Record a separately approved revision transition (Stage 11).")
   parser.add_argument("--from-revision")
   parser.add_argument("--successor-candidate", action="store_true",
                       help="Review the pinned daily correction on the provisioning-only run-linux-02 fixture.")
   parser.add_argument("--reviewed-diff-sha256")
   parser.add_argument("--build-dir", type=Path)
   parser.add_argument("--revision")
   parser.add_argument("--baseline-sha256", help="Reviewed schema-2 backup SHA-256 (Stage 13).")
   parser.add_argument("--backup-sha256", help="Reviewed schema-3 backup SHA-256 for restore (Stage 15).")
   parser.add_argument("--fixture", type=Path, help="Absolute path of a new run directly under build-phase13-db.")
   parser.add_argument("--migration-fault", type=int, choices=list(range(-8, 0)) + list(range(1, 12)))
   parser.add_argument("--restart", action="store_true", help="Restart only the verified disposable port-3313 fixture.")
   parser.add_argument("--empty", action="store_true", help="Leave schema 2 unseeded (Stage 12).")
   parser.add_argument("--restore", action="store_true", help="Restore only after explicit approval (Stage 15).")
   args = parser.parse_args()
   stage = args.stage
   print(PURPOSE[stage], flush=True)
   transition = args.review_transition or args.approve_transition
   if not (args.execute or args.prepare_build or transition):
      return
   require(sys.platform == "linux" and os.getuid() != 0 and not os.environ.get("MSYSTEM"),
           "This procedure requires an unprivileged native Linux operator.")
   require("CentOS Stream 9" in Path("/etc/os-release").read_text(encoding="utf-8"), "Unreviewed Linux platform.")
   require(not args.restart or stage == 14, "--restart is only valid at Stage 14.")
   require(args.migration_fault is None or stage == 13, "--migration-fault is only valid at Stage 13.")
   require(args.baseline_sha256 is None or stage == 13, "--baseline-sha256 is only valid at Stage 13.")
   require(not args.empty or stage == 12, "--empty is only valid at Stage 12.")
   require(not args.restore or stage == 15, "--restore is only valid at Stage 15.")
   require(args.backup_sha256 is None or args.restore, "--backup-sha256 is only valid with --restore.")
   os.umask(0o077)
   require(not transition or stage == 11, "Use Stage 11 to review or record a transition.")
   require(not args.successor_candidate or transition, "--successor-candidate requires a transition action.")
   reviewed_checkout(args.revision)
   build = args.build_dir
   binaries = ("TaskCompassMigrate", "TaskCompassSchema3Probe")
   if args.prepare_build:
      require(stage == 11 and build and build.is_absolute(), "Choose a new absolute Stage 11 build directory.")
      build.mkdir(mode=0o700)
      run(["cmake", "-S", REPO, "-B", build, "-G", "Ninja"])
      run(["cmake", "--build", build, "--target", *binaries, "--parallel", "2"])
      reviewed_checkout(args.revision)
      run(["bash", REPO / "scripts/environment-report.sh", "--build-dir", build, "--output-dir", build / "evidence",
           "--context", "stage-f-linux-isolated-offline-build"])
      save(build / "phase13-build.json", {"revision": args.revision,
                                         "binaries": {name: file_hash(build / name) for name in binaries}})
      return
   base = REPO / "build-phase13-db"
   root = args.fixture
   require(root and root.parent == base and re.fullmatch(r"run-[a-z0-9-]+", root.name),
           f"Use an absolute fixture path directly under {base}/run-…")
   require(all(re.fullmatch(r"[/a-zA-Z0-9_.-]+", str(path)) for path in (root, REPO)), "Unsafe fixture path.")
   instance = Instance(root, 3313)
   if stage == 11 and not transition:
      require("10.5.29-MariaDB" in output([BINS["server"], "--no-defaults", "--version"]),
              "The native server version differs from the approved Linux target.")
      require(not any(listener(port) for port in (3313, 3314)), "Fixture ports are occupied.")
      base.mkdir(mode=0o700, exist_ok=True)
      private_directory(base)
      root.mkdir(mode=0o700)
      save(root / "allocated.json", {"revision": args.revision, "root": str(root)})
   private_directory(base)
   private_directory(root)
   lock_path = root / "checkpoint.lock"
   require(not lock_path.is_symlink(), "Unexpected fixture lock.")
   with lock_path.open("xb" if stage == 11 and not transition else "r+b") as lock:
      fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
      if stage == 11 and not transition:
         revisions = [args.revision]
      else:
         revisions, identity = revision_chain(instance)
         if transition:
            approve_transition(instance, args, revisions, identity)
            return
         require(args.revision == revisions[-1], "Revision is not approved for this fixture.")
      execute_checkpoint(args, instance, root, build, binaries, revisions)


def execute_checkpoint(args, instance, root, build, binaries, revisions):
   global CHECKPOINT_LOG
   stage = args.stage
   if stage != 11:
      verify_build(build, args.revision, revisions, binaries)
      instance.guard()

   suffix = "-restart" if args.restart else "-restore" if args.restore else ""
   evidence = root / f"{stage}{suffix}-evidence"
   evidence.mkdir(mode=0o700)
   print(f"Evidence directory: {evidence}", flush=True)
   with (evidence / "checkpoint.log").open("xb") as log:
      CHECKPOINT_LOG = log
      try:
         execute_operation(args, instance, root, build, evidence, suffix, revisions)
      finally:
         CHECKPOINT_LOG = None


def execute_operation(args, instance, root, build, evidence, suffix, revisions):
   stage = args.stage
   if stage == 11:
      accounts = [(MIGRATOR, "SELECT,CREATE,ALTER,INSERT,UPDATE"), (RUNTIME, "SELECT")]
      secrets = account_passwords(accounts)
      instance.provision()
      create_accounts(instance, accounts, secrets)
      for account, secret in secrets.items():
         save(evidence / f"{account}.json", instance.identify(account, secret))
         grants = instance.sql(
            "SELECT PRIVILEGE_TYPE,IS_GRANTABLE FROM information_schema.SCHEMA_PRIVILEGES "
            f"WHERE TABLE_SCHEMA='{SCHEMA}' AND GRANTEE=CONCAT(QUOTE('{account}'),'@',QUOTE('127.0.0.1')) "
            "ORDER BY PRIVILEGE_TYPE;", admin=True, schema=False)
         allowed = {"SELECT"} if account == RUNTIME else {"SELECT", "CREATE", "ALTER", "INSERT", "UPDATE"}
         require(set(grants.splitlines()) == {f"{privilege}\tNO" for privilege in allowed}, "Unexpected schema grants.")
         new_file(evidence / f"{account}.grants", grants)
      require(instance.sql("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE();",
                           RUNTIME, secrets[RUNTIME]).strip() == "0", "Provisioned schema was not empty.")
   elif stage == 12:
      migration = password(MIGRATOR)
      runtime = password(RUNTIME)
      instance.identify(MIGRATOR, migration)
      instance.identify(RUNTIME, runtime)
      instance.identify(admin=True)
      require(instance.sql("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE();",
                           MIGRATOR, migration).strip() == "0", "Expected an empty schema for bootstrap.")
      env = app_env(instance, MIGRATOR, migration, migration=True)
      run([build / "TaskCompassMigrate", "--phase13-test", "--apply", "--to-version", "2"], env=env)
      run([build / "TaskCompassMigrate", "--phase13-test", "--verify", "--to-version", "2"], env=env)
      baseline = schema_identity(instance, MIGRATOR, migration, 2)
      instance.sql(grant_runtime(2), admin=True, schema=False)
      if not args.empty:
         probe(instance, build, runtime, baseline, "seed")
      dump = evidence / "baseline-v2.sql"
      instance.dump(RUNTIME, runtime, dump)
      save(root / "baseline.json", baseline | {"sha256": file_hash(dump)})
   elif stage == 13:
      migration = password(MIGRATOR)
      baseline = load(root / "baseline.json")
      require(args.baseline_sha256 == baseline["sha256"]
              and schema_identity(instance, MIGRATOR, migration, 2) == {k: baseline[k] for k in ("dataset", "fingerprint")}
              and file_hash(root / "12-evidence/baseline-v2.sql") == baseline["sha256"], "Schema-2 identity or backup differs.")
      env = app_env(instance, MIGRATOR, migration, migration=True)
      if args.migration_fault is not None:
         run([build / "TaskCompassSchema3Probe", "migration-fault", baseline["dataset"], str(instance.data),
              baseline["fingerprint"], str(args.migration_fault)], env=env)
         new_file(evidence / "interrupted-journal.tsv", instance.sql(
            "SELECT version,attemptState,lastCompletedStep FROM MigrationAttempt ORDER BY version;",
            MIGRATOR, migration))
         new_file(evidence / "interrupted-tables.tsv", instance.sql("SHOW TABLES;", MIGRATOR, migration))
         print("Expected interruption reached. Preserve this fixture for review. Normal validation cannot continue.")
         return
      else:
         run([build / "TaskCompassMigrate", "--phase13-test", "--apply", "--to-version", "3",
              "--expected-dataset", baseline["dataset"], "--expected-baseline-fingerprint", baseline["fingerprint"]], env=env)
         run([build / "TaskCompassMigrate", "--phase13-test", "--verify", "--to-version", "3"], env=env)
         upgraded = schema_identity(instance, MIGRATOR, migration, 3)
         require(upgraded["dataset"] == baseline["dataset"], "Migration changed dataset identity.")
         save(root / "upgraded.json", upgraded)
   elif stage == 14:
      runtime = password(RUNTIME)
      upgraded = load(root / "upgraded.json")
      require(schema_identity(instance, RUNTIME, runtime, 3) == upgraded, "Schema-3 identity differs.")
      if args.restart:
         require(load(root / "14.done.json")["revision"] in revisions, "Run the native probes first.")
         before, after = (evidence / f"{name}.sql" for name in ("before", "after"))
         instance.dump(RUNTIME, runtime, before, rows_only=True)
         instance.identify(admin=True)
         instance.sql("SHUTDOWN;", admin=True, schema=False)
         for _ in range(120):
            if not (instance.pid.exists() or instance.socket.exists() or listener(instance.port)):
               break
            time.sleep(0.25)
         instance.start()
         require(schema_identity(instance, RUNTIME, runtime, 3) == upgraded, "Restarted fixture identity differs.")
         instance.dump(RUNTIME, runtime, after, rows_only=True)
         require(file_hash(before) == file_hash(after), "Restart changed the ordered row projection.")
      else:
         instance.identify(admin=True)
         instance.sql(grant_runtime(3), admin=True, schema=False)
         verify_runtime_denials(instance, runtime, evidence)
         probe(instance, build, runtime, upgraded, "exercise")
   else:
      runtime = password(RUNTIME)
      upgraded = load(root / "upgraded.json")
      require(load(root / "14-restart.done.json")["revision"] in revisions
              and schema_identity(instance, RUNTIME, runtime, 3) == upgraded, "Complete restart validation first.")
      dump = root / "15-evidence/schema3.sql"
      if not args.restore:
         instance.dump(RUNTIME, runtime, dump)
         save(evidence / "backup.json", {"sha256": file_hash(dump), "identity": upgraded})
         save(root / "15.done.json", {"revision": args.revision})
         print(f"Stage 15 backup passed. Evidence: {evidence}")
         return
      digest = args.backup_sha256
      require(load(root / "15.done.json")["revision"] in revisions
              and load(dump.parent / "backup.json") == {"sha256": digest, "identity": upgraded}
              and file_hash(dump) == digest, "The requested restore does not match the reviewed backup.")
      require(not listener(3314), "Restore port is occupied.")
      restore = Instance(root, 3314)
      require(not restore.root.exists(), "Restore fixture already exists.")
      accounts = [(RESTORER, "SELECT,CREATE,INSERT"), (MIGRATOR, "SELECT")]
      secrets = account_passwords(accounts)
      restore.provision()
      create_accounts(restore, accounts, secrets)
      restore.identify(RESTORER, secrets[RESTORER])
      require(file_hash(dump) == digest, "Backup bytes changed.")
      with dump.open("rb") as stream:
         run(restore.args(RESTORER) + ["--binary-mode", SCHEMA], stdin=stream,
             env=CLIENT_ENV | {"MYSQL_PWD": secrets[RESTORER]})
      run([build / "TaskCompassMigrate", "--phase13-test", "--verify", "--to-version", "3"],
          env=app_env(restore, MIGRATOR, secrets[MIGRATOR], migration=True))
      require(schema_identity(restore, MIGRATOR, secrets[MIGRATOR], 3) == upgraded, "Restored identity differs.")
      before, after = (evidence / f"{name}.sql" for name in ("primary-rows", "restored-rows"))
      instance.dump(RUNTIME, runtime, before, rows_only=True)
      restore.dump(MIGRATOR, secrets[MIGRATOR], after, rows_only=True)
      require(file_hash(before) == file_hash(after), "Restore changed the ordered row projection.")
   save(root / f"{stage}{suffix}.done.json", {"revision": args.revision})
   print(f"Stage {stage}{suffix} passed. Evidence: {evidence}")


def probe(instance, build, secret, identity, mode):
   instance.identify(RUNTIME, secret)
   run([build / "TaskCompassSchema3Probe", mode, identity["dataset"], str(instance.data)],
       env=app_env(instance, RUNTIME, secret))


if __name__ == "__main__":
   try:
      main()
   except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as error:
      print(f"Checkpoint stopped: {error}. Preserve the fixture and evidence.", file=sys.stderr)
      sys.exit(1)

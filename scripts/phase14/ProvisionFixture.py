#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Protected Stage C fixture provisioning. Never run from ordinary tests."""
import argparse
import importlib.util
import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
MIGRATOR = "taskcompass_phase14_migrate"
READER = "taskcompass_phase14_read"
LEGACY_APP = "taskcompass_phase13_app"
MIGRATION_GRANTS = "SELECT, CREATE, ALTER, INDEX, DROP, INSERT, UPDATE"
WINDOWS_DEFAULT_TEST_PRIVILEGES = frozenset({
   "SELECT", "INSERT", "UPDATE", "DELETE", "CREATE", "DROP", "REFERENCES", "INDEX",
   "ALTER", "CREATE TEMPORARY TABLES", "LOCK TABLES", "CREATE VIEW", "SHOW VIEW",
   "CREATE ROUTINE", "EVENT", "TRIGGER", "DELETE HISTORY", "SHOW CREATE ROUTINE",
})

def verifyGrants(raw, account, schema, expected):
   def quoted(value):
      escaped = re.escape(value)
      return rf"(?:'{escaped}'|`{escaped}`)"

   identity = quoted(account) + r"\s*@\s*" + quoted("127.0.0.1")
   scope = rf"(?:`{re.escape(schema)}`|{re.escape(schema)})"
   usage = rf"GRANT\s+USAGE\s+ON\s+\*\.\*\s+TO\s+{identity}(?:\s+IDENTIFIED\b.*)?\s*;?"
   scoped = rf"GRANT\s+(.+?)\s+ON\s+{scope}\.\*\s+TO\s+{identity}\s*;?"
   lines = [line.strip() for line in raw.splitlines() if line.strip()]
   usageMatches = [line for line in lines if re.fullmatch(usage, line, re.IGNORECASE)]
   scopedMatches = [(match, line) for line in lines
                    if (match := re.fullmatch(scoped, line, re.IGNORECASE))]
   expectedPrivileges = [item.strip().upper() for item in expected.split(",")]
   actualPrivileges = ([item.strip().upper() for item in scopedMatches[0][0][1].split(",")]
                       if len(scopedMatches) == 1 else [])
   if (len(lines) != 2 or len(usageMatches) != 1 or len(scopedMatches) != 1
       or len(actualPrivileges) != len(set(actualPrivileges))
       or sorted(actualPrivileges) != sorted(expectedPrivileges)
       or any("WITH GRANT OPTION" in line.upper() for line in lines)):
      observed = redactGrantOutput(raw).strip().replace("\n", " | ") or "<empty>"
      raise RuntimeError(f"Unexpected grants for {account} in {schema}. Observed: {observed}")
   return scopedMatches[0][1] + "\n"


def redactGrantOutput(raw):
   value = raw.replace("\r\n", "\n").replace("\r", "\n")
   value = re.sub(r"(?i)(IDENTIFIED\s+BY(?:\s+PASSWORD)?\s+)'[^']*'", r"\1'<redacted>'", value)
   value = re.sub(r"(?i)(USING\s+)('[^']*')", r"\1'<redacted>'", value)
   return value


def hasDefaultPublicTestGrants(raw):
   for line in raw.splitlines():
      normalized = line.replace("`", "").strip()
      match = re.search(r"(?i)\bON\s+([^\s]+)\.\*\s+TO\s+PUBLIC(?:\s|$)", normalized)
      if match and match[1].lower() in {"test", r"test\_%", "test_%"}:
         return True
   return False


def verifyWindowsStage02DefaultTestGrants(raw, account, schema, expected):
   lines = [line.strip() for line in raw.splitlines() if line.strip()]
   publicLines = [line for line in lines if re.search(r"(?i)\bTO\s+PUBLIC\s*;?$", line)]
   ownLines = [line for line in lines if line not in publicLines]
   if len(publicLines) != 2:
      raise RuntimeError("Unexpected number of PUBLIC grants in the Stage 02 fixture.")
   scopes = set()
   for line in publicLines:
      match = re.fullmatch(r"(?i)GRANT\s+(.+?)\s+ON\s+(.+?)\.\*\s+TO\s+PUBLIC\s*;?", line)
      if not match:
         raise RuntimeError("Unrecognized PUBLIC grant in the Stage 02 fixture.")
      privileges = frozenset(item.strip().upper() for item in match[1].split(","))
      scope = match[2].replace("`", "").lower()
      if privileges != WINDOWS_DEFAULT_TEST_PRIVILEGES:
         raise RuntimeError("Unexpected privilege set on a PUBLIC test-database grant.")
      if scope not in {"test", r"test\_%"}:
         raise RuntimeError("Unexpected PUBLIC grant scope in the Stage 02 fixture.")
      scopes.add(scope)
   if scopes != {"test", r"test\_%"}:
      raise RuntimeError("The PUBLIC test-database scopes differ from the known installer defaults.")
   return verifyGrants("\n".join(ownLines), account, schema, expected)


def loadAdapter(platform):
   # The native Phase 1.3 adapters verify the process owner, installed binary,
   # private datadir and exact loopback listener on each platform.
   implementation = "linux-db-validation.py" if platform == "linux" else "windows-db-validation.py"
   spec = importlib.util.spec_from_file_location("phase14_isolation", HERE.parent / "phase13" / implementation)
   adapter = importlib.util.module_from_spec(spec)
   spec.loader.exec_module(adapter)
   if platform == "linux":
      adapter.require(sys.platform == "linux" and not os.environ.get("MSYSTEM"), "Use native Linux.")
      return adapter, adapter.Instance, adapter.private_directory, adapter.password
   adapter.db.require(sys.platform == "win32" and os.environ.get("MSYSTEM") == "UCRT64",
                      "Use native Windows Python from MSYS2 UCRT64.")
   adapter.OWNER = adapter.ps("identity")
   adapter.discover()
   return adapter.db, adapter.WindowsInstance, adapter.private, adapter.account_secret


def main():
   cli = argparse.ArgumentParser(description=__doc__)
   cli.add_argument("--platform", choices=("linux", "windows"), required=True)
   cli.add_argument("--fixture-root", type=Path, required=True)
   cli.add_argument("--port", nargs="+", type=int, required=True)
   cli.add_argument("--guard", action="store_true", help="Verify process and saved identity without opening SQL.")
   args = cli.parse_args()
   ports = args.port
   try:
      if len(set(ports)) != len(ports) or any(not 34140 <= port <= 34154 for port in ports):
         raise RuntimeError("Choose distinct Stage C fixture ports within 34140–34154.")
      if not args.fixture_root.is_absolute() or args.fixture_root.is_symlink():
         raise RuntimeError("Use an explicitly named absolute private fixture directory.")
      db, instanceType, private, password = loadAdapter(args.platform)
      root = args.fixture_root.resolve(strict=True)
      private(root)
      if args.guard:
         for port in ports:
            target = instanceType(root, port)
            schema = "taskcompass_phase13_test" if port == 34153 else "taskcompass_phase14_test"
            marker = db.load(target.root / "phase14-provisioned.json")
            db.require(marker == {"port": port, "schema": schema, "datadir": str(target.data)},
                       "Unexpected fixture identity; do not start an unsealed fixture.")
            target.guard()
         return
      if any((root / str(port)).exists() or (root / str(port)).is_symlink() for port in ports):
         raise RuntimeError("A requested fixture directory already exists. Preserve and inspect it.")
      # The original Phase 1.3 runner continues to use its own module globals.
      # Adjust only this private import of the adapter.
      shared = [port for port in ports if port != 34153]
      accounts = [(MIGRATOR, MIGRATION_GRANTS), (READER, "SELECT")]
      secrets = {account: password(account) for account, _ in accounts} if shared else {}
      compatibility = "taskcompass_phase13_test"
      if 34153 in ports:
         secrets[compatibility] = password(f"{compatibility} on compatibility fixture 34153")
         secrets[LEGACY_APP] = password(f"{LEGACY_APP} on compatibility fixture 34153")
      for port in ports:
         target = instanceType(root, port)
         db.SCHEMA = compatibility if port == 34153 else "taskcompass_phase14_test"
         target.provision()
         if port == 34153:
            selected = [(compatibility, "SELECT, CREATE, INSERT"), (LEGACY_APP, "SELECT")]
         else:
            selected = accounts
         db.create_accounts(target, selected, secrets)
         for account, expected in selected:
            # Full process and account/target checks precede the grants query.
            identity = target.identify(account, secrets[account])
            db.save(target.root / f"{account}-identity.json", identity)
            grants = target.sql("SHOW GRANTS;", account, secrets[account])
            # MariaDB may return an authentication hash in the USAGE grant.
            db.new_file(target.root / f"{account}-grants.txt", verifyGrants(grants, account, db.SCHEMA, expected))
         db.save(target.root / "phase14-provisioned.json",
                 {"port": port, "schema": db.SCHEMA, "datadir": str(target.data)})
         print(f"Provisioned isolated port {port}. Evidence: {target.root}", flush=True)
   except (OSError, RuntimeError, subprocess.SubprocessError, ValueError) as error:
      # Driver output from password-bearing provisioning SQL is already suppressed
      # by the reused adapter. A failed fixture/evidence directory is preserved.
      sys.exit(f"Stage C provisioning stopped: {error}")


if __name__ == "__main__":
   main()

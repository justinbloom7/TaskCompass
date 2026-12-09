#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Print the exact transaction-scoped native SQL for the authorized 34152 clone."""
import argparse
from pathlib import Path
import re
import sys

PREFIX = "START TRANSACTION;\nSET @dataset=(SELECT id FROM Dataset);\n"
PREFIX += """SET @task='43140000-0000-4000-8000-000000000003';
SET @other='43140000-0000-4000-8000-000000000004';
SET @context='43140000-0000-4000-8000-000000000002';
SET @time=1713736800000;
SET @first='f3140000-0000-4000-8000-000000000001';
SET @second='f3140000-0000-4000-8000-000000000002';
SET @otherAllocation=(SELECT id FROM Allocation WHERE taskId=@other);
SET @user='f3140000-0000-4000-8000-000000000003';
INSERT INTO ApplicationUser (id,name,createdAt,updatedAt,localRevision)
VALUES (@user,'Phase 1.4 DDL probe',@time,@time,1);
"""
SUFFIX = "\nROLLBACK;\n"
ALLOCATE = ("INSERT INTO Allocation (id,datasetId,taskId,contextId,manualOrderKey,"
            "scheduledDate,allocationStatus,createdAt,updatedAt,localRevision) VALUES ")
PREF = ("INSERT INTO UserPreference (id,userId,datasetId,applicationId,preferenceKey,"
        "valueVersion,preferenceValue,createdAt,updatedAt,localRevision) VALUES ")


def allocation(identity, context, date, status="'allocated'"):
   return f"({identity},@dataset,@task,{context},X'31',{date},{status},@time,@time,1)"


def preference(identity, dataset, application):
   return f"({identity},@user,{dataset},{application},'probe.key',1,'true',@time,@time,1)"


def updateDeadline(date, time, mode, zone):
   return f"UPDATE Task SET dueDate={date},dueTime={time},dueTimeMode={mode},dueTimeZone={zone} WHERE id=@task;"


def statement_for(case):
   if case == "reader-cannot-write":
      return ("START TRANSACTION;\nSET @task='43140000-0000-4000-8000-000000000003';\n"
              + CASES[case][1] + SUFFIX)
   return PREFIX + CASES[case][1] + SUFFIX


EMPTY = "NULL"
DAY = "'2099-01-01'"
DUPLICATE = ALLOCATE + ",".join(allocation(key, EMPTY, DAY) for key in ("@first", "@second")) + ";"
DEADLINE_RESULT = ("\nSELECT dueDate,TIME_FORMAT(dueTime,'%H:%i:%s.%f'),dueTimeMode,dueTimeZone"
                   " FROM Task WHERE id=@task;")
CASES = {
   "duplicate-scheduled": (1062, DUPLICATE),
   "duplicate-context-scheduled": (1062, ALLOCATE + ",".join(
      allocation(key, "@context", DAY) for key in ("@first", "@second")) + ";"),
   "duplicate-unallocated": (1062, ALLOCATE + ",".join(
      allocation(key, EMPTY, EMPTY, "'unallocated'") for key in ("@first", "@second")) + ";"),
   "different-contexts": (0, ALLOCATE + ",".join((allocation("@first", EMPTY, DAY),
                                                 allocation("@second", "@context", DAY))) +
                          ";\nSELECT COUNT(*) FROM Allocation WHERE id IN (@first,@second);"),
   "sentinel": (0, ALLOCATE + ",".join((allocation("@first", EMPTY, "'1000-01-01'"),
                                        allocation("@second", EMPTY, EMPTY, "'unallocated'"))) +
                ";\nSELECT COUNT(*) FROM Allocation WHERE id IN (@first,@second);"),
   "history-exclusion": (0, ALLOCATE + allocation("@first", EMPTY, DAY) +
                         ";\nUPDATE Allocation SET allocationStatus='missed',resolvedAt=@time,"
                         "resolvedEffectiveDate=scheduledDate,resolvedDateSource='explicit' WHERE id=@first;\n"
                         + ALLOCATE + allocation("@second", EMPTY, DAY) +
                         ";\nSELECT COUNT(*) FROM Allocation WHERE id IN (@first,@second);"),
   "tombstone-exclusion": (0, ALLOCATE + allocation("@first", EMPTY, DAY) +
                           ";\nUPDATE Allocation SET deletedAt=@time WHERE id=@first;\n"
                           + ALLOCATE + allocation("@second", EMPTY, DAY) +
                           ";\nSELECT COUNT(*) FROM Allocation WHERE id IN (@first,@second);"),
   "replacement-cross-task": (1452, ALLOCATE + allocation("@first", EMPTY, DAY) +
                              ";\nUPDATE Allocation SET replacesAllocationId=@otherAllocation WHERE id=@first;"),
   "work-cross-task": (1452, "UPDATE WorkEntry SET allocationId=@otherAllocation"
                             " WHERE id='43140000-0000-4000-8000-000000000016';"),
   "cross-dataset-task": (1452, "SET @dataset='f3140000-0000-4000-8000-000000000099';\n"
                               "INSERT INTO Dataset (id,name,createdAt) VALUES (@dataset,'Probe other dataset',@time);\n"
                               + ALLOCATE + allocation("@first", EMPTY, DAY) + ";"),
   "unallocated-dated": (4025, ALLOCATE + allocation("@first", EMPTY, DAY, "'unallocated'") + ";"),
   "no-resolution-metadata": (4025, ALLOCATE + allocation("@first", EMPTY, DAY, "'satisfied'") + ";"),
   "priority-zero": (4025, "UPDATE Allocation SET priority=0 WHERE taskId=@task;"),
   "fixed-midnight": (0, updateDeadline(DAY, "'00:00:00'", "'fixed'", "'America/Denver'") + DEADLINE_RESULT),
   "floating-midnight": (0, updateDeadline(DAY, "'00:00:00'", "'floating'", EMPTY) + DEADLINE_RESULT),
   "date-only": (0, updateDeadline(DAY, EMPTY, EMPTY, EMPTY) + DEADLINE_RESULT),
   "negative-time": (4025, updateDeadline(DAY, "'-01:00:00'", "'floating'", EMPTY)),
   "long-time": (4025, updateDeadline(DAY, "'24:00:00'", "'floating'", EMPTY)),
   "fixed-missing-zone": (4025, updateDeadline(DAY, "'00:00:00'", "'fixed'", EMPTY)),
   "floating-with-zone": (4025, updateDeadline(DAY, "'00:00:00'", "'floating'", "'UTC'")),
   "time-without-date": (4025, updateDeadline(EMPTY, "'00:00:00'", "'floating'", EMPTY)),
   "preference-overlap": (0, PREF + ",".join((preference("@first", EMPTY, EMPTY),
                                              preference("@second", "@dataset", EMPTY),
                                              preference("'f3140000-0000-4000-8000-000000000003'", EMPTY, "'desktop'"))) +
                           ";\nSELECT COUNT(*) FROM UserPreference WHERE userId=@user AND preferenceKey='probe.key';"),
   "preference-duplicate": (1062, PREF + ",".join(preference(key, EMPTY, EMPTY) for key in ("@first", "@second")) + ";"),
   "preference-duplicate-dataset": (1062, PREF + ",".join(
      preference(key, "@dataset", EMPTY) for key in ("@first", "@second")) + ";"),
   "preference-duplicate-application": (1062, PREF + ",".join(
      preference(key, EMPTY, "'desktop'") for key in ("@first", "@second")) + ";"),
   "preference-bad-scope": (4025, PREF + preference("@first", "@dataset", "'desktop'") + ";"),
   "reader-cannot-write": (1142, "UPDATE Task SET title=title WHERE id=@task;")
}

SUCCESS_ROWS = {
   "different-contexts": b"2\n", "sentinel": b"2\n", "history-exclusion": b"2\n", "tombstone-exclusion": b"2\n",
   "fixed-midnight": b"2099-01-01\t00:00:00.000000\tfixed\tAmerica/Denver\n",
   "floating-midnight": b"2099-01-01\t00:00:00.000000\tfloating\tNULL\n",
   "date-only": b"2099-01-01\tNULL\tNULL\tNULL\n",
   "preference-overlap": b"3\n",
}
DUPLICATE_INDEXES = {
   "duplicate-scheduled": b"allocationContextlessOngoing",
   "duplicate-unallocated": b"allocationContextlessOngoing",
   "duplicate-context-scheduled": b"allocationOngoing",
   "preference-duplicate": b"preferenceActiveUser",
   "preference-duplicate-dataset": b"preferenceActiveDataset",
   "preference-duplicate-application": b"preferenceActiveApplication",
}
CLIENT_WARNING = (b"WARNING: option --ssl-verify-server-cert is disabled, because of an "
                  b"insecure passwordless login.")


def unexpected_client_output(stderr):
   """Return stderr content other than the MariaDB client's known SSL notice."""
   normalized = stderr.replace(b"\r\n", b"\n")
   lines = [line for line in normalized.splitlines() if line]
   return [line for line in lines if line != CLIENT_WARNING]


def unexpected_warning_lines(stderr):
   """Find MariaDB warning diagnostics other than the known client notice."""
   normalized = stderr.replace(b"\r\n", b"\n")
   return [line for line in normalized.splitlines()
           if (line.startswith((b"WARNING:", b"Warning:", b"Warning (Code ")))
           and line != CLIENT_WARNING]


def verifyResult(case, status, stdout, stderr):
   # Compare the TSV protocol, retaining its original bytes in evidence.
   output = stdout.replace(b"\r\n", b"\n")
   error = CASES[case][0]
   if error == 0:
      valid = status == 0 and not unexpected_client_output(stderr) and output == SUCCESS_ROWS[case]
   else:
      messages = re.findall(rb"(?m)^ERROR (\d+) [^\r\n]+", stderr)
      valid = (status == 1 and not output and messages == [str(error).encode("ascii")]
               and not unexpected_warning_lines(stderr))
      if case in DUPLICATE_INDEXES:
         valid = valid and DUPLICATE_INDEXES[case] in stderr
   if not valid:
      raise ValueError(f"{case}: unexpected exit or SQL result (exit {status}, expected MariaDB error {error}).")


def main():
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("case", choices=sorted(CASES), nargs="?")
   parser.add_argument("--expected-error", action="store_true")
   parser.add_argument("--verify-result", nargs=3, metavar=("EXIT", "STDOUT", "STDERR"))
   args = parser.parse_args()
   if args.verify_result:
      if args.case is None or args.expected_error:
         parser.error("Result verification requires exactly one test case.")
      status, stdout, stderr = args.verify_result
      try:
         verifyResult(args.case, int(status), Path(stdout).read_bytes(), Path(stderr).read_bytes())
      except (OSError, ValueError) as error:
         sys.exit(str(error))
      return
   if args.case is None:
      payload = "\n".join(sorted(CASES)) + "\n"
   elif args.expected_error:
      payload = f"{CASES[args.case][0]}\n"
   else:
      payload = PREFIX + CASES[args.case][1] + SUFFIX
   sys.stdout.buffer.write(payload.encode("utf-8"))


if __name__ == "__main__":
   main()

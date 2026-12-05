#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Print the exact transaction-scoped native SQL for the authorized 34152 clone."""
import argparse
import sys

PREFIX = "START TRANSACTION;\nSET @dataset=(SELECT id FROM Dataset);\n"
PREFIX += """SET @task='43140000-0000-4000-8000-000000000003';
SET @other='43140000-0000-4000-8000-000000000004';
SET @context='43140000-0000-4000-8000-000000000002';
SET @time=1713736800000;
SET @first='f3140000-0000-4000-8000-000000000001';
SET @second='f3140000-0000-4000-8000-000000000002';
SET @otherAllocation=(SELECT id FROM Allocation WHERE taskId=@other);
SET @user=(SELECT id FROM ApplicationUser);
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


EMPTY = "NULL"
DAY = "'2099-01-01'"
DUPLICATE = ALLOCATE + ",".join(allocation(key, EMPTY, DAY) for key in ("@first", "@second")) + ";"
CASES = {
   "duplicate-scheduled": (1062, DUPLICATE),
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
   "fixed-midnight": (0, updateDeadline(DAY, "'00:00:00'", "'fixed'", "'America/Denver'")
                     + "\nSELECT dueDate,dueTime,dueTimeMode,dueTimeZone FROM Task WHERE id=@task;"),
   "floating-midnight": (0, updateDeadline(DAY, "'00:00:00'", "'floating'", EMPTY)
                        + "\nSELECT dueDate,dueTime,dueTimeMode,dueTimeZone FROM Task WHERE id=@task;"),
   "date-only": (0, updateDeadline(DAY, EMPTY, EMPTY, EMPTY)
                 + "\nSELECT dueDate,dueTime,dueTimeMode,dueTimeZone FROM Task WHERE id=@task;"),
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
   "preference-bad-scope": (4025, PREF + preference("@first", "@dataset", "'desktop'") + ";"),
   "reader-cannot-write": (1142, "UPDATE Task SET title=title WHERE id=@task;")
}


def main():
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("case", choices=sorted(CASES), nargs="?")
   parser.add_argument("--expected-error", action="store_true")
   args = parser.parse_args()
   if args.case is None:
      payload = "\n".join(sorted(CASES)) + "\n"
   elif args.expected_error:
      payload = f"{CASES[args.case][0]}\n"
   else:
      payload = PREFIX + CASES[args.case][1] + SUFFIX
   sys.stdout.buffer.write(payload.encode("utf-8"))


if __name__ == "__main__":
   main()

#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared fail-closed readiness state machine for isolated validation databases."""


class ReadinessError(RuntimeError):
   pass


def ensure_ready(*, inspect, validate_fixture, preserve_markers, start, wait,
                 verify, report=lambda _message: None):
   """Verify an existing fixture and start it only when safely proven stopped.

   Adapter callbacks own platform process, listener, filesystem and SQL checks.
   The coordinator never retries a database command or changes database data.
   """
   state = inspect()
   if state.get("state") == "running":
      verify()
      report("already-running")
      return "already-running"
   if state.get("state") != "stopped":
      raise ReadinessError("Fixture process/listener state is ambiguous; preserve evidence and stop: "
                           + str(state.get("reason", state)))
   validate_fixture()
   markers = state.get("stale_markers", [])
   if markers:
      preserved = preserve_markers(markers)
      report("preserved-stale-markers:" + ",".join(str(path) for path in preserved))
   report("starting-existing-fixture")
   start()
   wait()
   verify()
   report("restarted-and-verified")
   return "restarted"

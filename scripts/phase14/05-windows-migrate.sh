#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
source "$(dirname -- "${BASH_SOURCE[0]}")/windows-execution.sh"
if [[ $# -gt 2 ]]; then
   printf 'Usage: %s [--verbose] | [--recover-ddl-gate [--verbose]]\n' "${BASH_SOURCE[0]}" >&2
   exit 2
fi
if [[ ${1:-} == --recover-ddl-gate ]]; then
   shift
   if [[ $# -gt 1 || ( $# == 1 && $1 != --verbose ) ]]; then
      printf 'Usage: %s [--verbose] | [--recover-ddl-gate [--verbose]]\n' "${BASH_SOURCE[0]}" >&2
      exit 2
   fi
   phase14WindowsPython --recover-stage05-ddl-gate "$@"
   exit $?
fi
if [[ $# -gt 1 || ( $# == 1 && $1 != --verbose ) ]]; then
   printf 'Usage: %s [--verbose] | [--recover-ddl-gate [--verbose]]\n' "${BASH_SOURCE[0]}" >&2
   exit 2
fi
phase14WindowsStage "05" "$@"

#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail

phase14WindowsPython() {
   local directory
   directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
   local -a requested=("$@")
   local stage=${requested[0]}
   if [[ ${MSYSTEM:-} != UCRT64 || $(uname -s) != *_NT-* || ! -x /ucrt64/bin/python.exe ]]; then
      printf 'Windows Stage C FAIL: use native MSYS2 UCRT64 and /ucrt64/bin/python.exe.\n' >&2
      return 1
   fi
   cd -- "$directory/../.."
   export CMAKE_PREFIX_PATH MSYS2_ARG_CONV_EXCL
   CMAKE_PREFIX_PATH=$(cygpath -m /ucrt64)
   MSYS2_ARG_CONV_EXCL='*'
   MSYS2_ENV_CONV_EXCL='TASKCOMPASS_WINDOWS_MARIADB_BIN;CMAKE_PREFIX_PATH'
   export MSYS2_ENV_CONV_EXCL
   MSYS2_ARG_CONV_EXCL='*' /ucrt64/bin/python.exe "$(cygpath -am "$directory/WindowsExecution.py")" "${requested[@]}"
}

phase14WindowsStage() {
   phase14WindowsPython "$1"
}

phase14WindowsDiagnostic() {
   phase14WindowsPython --diagnose-stage02-grants
}

phase14WindowsRecovery() {
   phase14WindowsPython --recover-stage02-public-grants
}

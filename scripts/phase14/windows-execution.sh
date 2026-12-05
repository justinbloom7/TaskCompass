#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail

phase14WindowsStage() {
   local number=$1 directory
   directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
   if [[ ${MSYSTEM:-} != UCRT64 || $(uname -s) != *_NT-* || ! -x /ucrt64/bin/python.exe ]]; then
      printf 'Stage %s FAIL: use native MSYS2 UCRT64 and /ucrt64/bin/python.exe.\n' "$number" >&2
      return 1
   fi
   cd -- "$directory/../.."
   export CMAKE_PREFIX_PATH MSYS2_ARG_CONV_EXCL
   CMAKE_PREFIX_PATH=$(cygpath -m /ucrt64)
   MSYS2_ARG_CONV_EXCL='*'
   MSYS2_ENV_CONV_EXCL='TASKCOMPASS_WINDOWS_MARIADB_BIN;CMAKE_PREFIX_PATH'
   export MSYS2_ENV_CONV_EXCL
   MSYS2_ARG_CONV_EXCL='*' /ucrt64/bin/python.exe "$(cygpath -am "$directory/WindowsExecution.py")" "$number"
}

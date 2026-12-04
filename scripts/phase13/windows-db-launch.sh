#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail

windowsDbLaunch() {
   local stage=$1 directory status
   shift
   directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
   if [[ ${MSYSTEM:-} != UCRT64 || $(uname -s) != *_NT-* || ! -x /ucrt64/bin/python.exe ]] ||
      [[ $# != 0 && ! ( $# == 1 && ( ( $stage == 18 && $1 == --recover-stage19 ) ||
                                   ( $stage == 23 && $1 == --recover-restart ) ) ) ]]; then
      printf 'Stage %s FAIL: use native MSYS2 UCRT64 with native Python and the documented arguments. Evidence root: build-ucrt64-stage-f-db\n' "$stage" >&2
      return 1
   fi
   cd -- "$directory/../.."
   export CMAKE_PREFIX_PATH
   CMAKE_PREFIX_PATH=$(cygpath -m /ucrt64)
   # Native Python handles Windows paths itself from this point on.
   if MSYS2_ARG_CONV_EXCL='*' MSYS2_ENV_CONV_EXCL='TASKCOMPASS_WINDOWS_MARIADB_BIN;CMAKE_PREFIX_PATH' \
      /ucrt64/bin/python.exe "$(cygpath -m "$directory/windows-db-validation.py")" "$stage" "$@"; then
      return 0
   else
      status=$?
      printf 'Stage %s FAIL (exit %s). Preserve evidence under build-ucrt64-stage-f-db.\n' "$stage" "$status" >&2
      return "$status"
   fi
}

#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail

stageGLaunch() {
   local stage=$1 platform=$2 directory python key
   shift 2
   if [[ $# != 0 && ! ( $stage == 28 && $# == 1 && $1 == --resume ) ]]; then
      printf 'Stage %s FAIL: unsupported arguments.\n' "$stage" >&2
      return 1
   fi
   directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
   cd -- "$directory/../.."
   for key in "${!TASKCOMPASS_@}"; do unset "$key"; done
   unset MYSQL_PWD MSYS2_ARG_CONV_EXCL MSYS2_ENV_CONV_EXCL
   if [[ $platform == windows ]]; then
      if [[ ${MSYSTEM:-} != UCRT64 || $(uname -s) != *_NT-* || ! -x /ucrt64/bin/python.exe ]]; then
         printf 'Stage %s FAIL: use native MSYS2 UCRT64 with native Python.\n' "$stage" >&2
         return 1
      fi
      python=/ucrt64/bin/python.exe
      export CMAKE_PREFIX_PATH
      CMAKE_PREFIX_PATH=$(cygpath -m /ucrt64)
      directory=$(cygpath -m "$directory")
      export MSYS2_ARG_CONV_EXCL='*'
   else
      if [[ $(uname -s) != Linux || -n ${MSYSTEM:-} ]]; then
         printf 'Stage %s FAIL: use native Linux.\n' "$stage" >&2
         return 1
      fi
      python=$(command -v python3)
   fi
   "$python" "$directory/stage-g.py" "$stage" "$platform" "$@"
}

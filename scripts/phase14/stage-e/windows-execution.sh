#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail

stageEWindowsStep() {
   local number=$1
   local verbose=${2:-}
   local nativeApproved=${3:-}
   local inspectNative=${4:-}
   local refreshCheckpoint=${5:-}
   local directory
   directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
   if [[ ${MSYSTEM:-} != UCRT64 || $(uname -s) != *_NT-* || ! -x /ucrt64/bin/python.exe ]]; then
      printf 'Milestone 1.4, Stage E, Step %s requires native MSYS2 UCRT64 and /ucrt64/bin/python.exe.\n' "$number" >&2
      return 1
   fi
   cd -- "$directory/../../.."
   export CMAKE_PREFIX_PATH MSYS2_ARG_CONV_EXCL MSYS2_ENV_CONV_EXCL
   CMAKE_PREFIX_PATH=$(cygpath -m /ucrt64)
   MSYS2_ARG_CONV_EXCL='*'
   MSYS2_ENV_CONV_EXCL='TASKCOMPASS_WINDOWS_MARIADB_BIN;TASKCOMPASS_PHASE14_STAGE_E_PROGRESS_FILE;CMAKE_PREFIX_PATH'
   local -a options=("$number")
   [[ -z $verbose ]] || options+=(--verbose)
   [[ -z $nativeApproved ]] || options+=("$nativeApproved")
   [[ -z $inspectNative ]] || options+=(--inspect-native)
   [[ -z $refreshCheckpoint ]] || options+=(--refresh-checkpoint)
   MSYS2_ARG_CONV_EXCL='*' /ucrt64/bin/python.exe "$(cygpath -am "$directory/../StageEValidation.py")" "${options[@]}"
}

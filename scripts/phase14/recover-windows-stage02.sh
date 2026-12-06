#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
source "$(dirname -- "${BASH_SOURCE[0]}")/windows-execution.sh"
if [[ $# == 0 ]]; then
   phase14WindowsRecovery
elif [[ $# == 1 && $1 == --g03 ]]; then
   phase14WindowsPython --recover-stage02-g03
elif [[ $# == 2 && $1 == --g03 && $2 == --verbose ]]; then
   phase14WindowsPython --recover-stage02-g03 --verbose
elif [[ $# == 1 && $1 == --resume-after-shutdown ]]; then
   printf 'The g02 provisioning attempt is partial. Preserve it and use the reviewed --g03 recovery after publication.\n' >&2
   exit 2
else
   printf 'Use --g03 only for the approved fresh-generation recovery.\n' >&2
   exit 2
fi

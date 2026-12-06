#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
source "$(dirname -- "${BASH_SOURCE[0]}")/windows-execution.sh"
if [[ $# == 0 ]]; then
   phase14WindowsRecovery
elif [[ $# == 1 && $1 == --resume-after-shutdown ]]; then
   phase14WindowsPython --resume-stage02-after-shutdown
else
   printf 'Use no arguments for a new recovery or --resume-after-shutdown for the guarded post-shutdown continuation.\n' >&2
   exit 2
fi

#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
source "$(dirname -- "${BASH_SOURCE[0]}")/windows-execution.sh"
if [[ $# == 1 && $1 == --resume-after-first-refusal ]]; then
   phase14WindowsPython --resume-stage08-after-first-refusal
elif [[ $# == 2 && $1 == --resume-after-first-refusal && $2 == --verbose ]]; then
   phase14WindowsPython --resume-stage08-after-first-refusal --verbose
elif [[ $# -gt 1 || ( $# == 1 && $1 != --verbose ) ]]; then
   printf 'Usage: %s [--resume-after-first-refusal] [--verbose]\n' "${BASH_SOURCE[0]}" >&2
   exit 2
else
   phase14WindowsStage "08" "$@"
fi

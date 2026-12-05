#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
source "$(dirname -- "${BASH_SOURCE[0]}")/windows-execution.sh"
if [[ $# != 0 ]]; then
   printf 'Stage 04 FAIL: this numbered entry point takes no arguments.\n' >&2
   exit 2
fi
phase14WindowsStage "04"

#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
source "$(dirname -- "${BASH_SOURCE[0]}")/windows-execution.sh"
if [[ $# == 1 && $1 == --resume-after-shutdown ]]; then
   phase14WindowsPython --resume-stage06-after-shutdown
elif [[ $# == 2 && $1 == --resume-after-shutdown && $2 == --verbose ]]; then
   phase14WindowsPython --resume-stage06-after-shutdown --verbose
elif [[ $# == 1 && $1 == --resume-after-restores ]]; then
   phase14WindowsPython --resume-stage06-after-restores
elif [[ $# == 2 && $1 == --resume-after-restores && $2 == --verbose ]]; then
   phase14WindowsPython --resume-stage06-after-restores --verbose
else
   printf 'Usage: %s --resume-after-shutdown|--resume-after-restores [--verbose]\n' "${BASH_SOURCE[0]}" >&2
   exit 2
fi

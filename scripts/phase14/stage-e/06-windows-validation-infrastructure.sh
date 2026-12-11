#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
source "$(dirname -- "${BASH_SOURCE[0]}")/windows-execution.sh"
verbose=
refresh=
for option in "$@"; do
   case $option in
      --verbose) [[ -z $verbose ]] || { printf 'Duplicate option: %s\n' "$option" >&2; exit 2; }; verbose=--verbose ;;
      --refresh-checkpoint) [[ -z $refresh ]] || { printf 'Duplicate option: %s\n' "$option" >&2; exit 2; }; refresh=--refresh-checkpoint ;;
      *) printf 'Usage: %s [--verbose] [--refresh-checkpoint]\n' "${BASH_SOURCE[0]}" >&2; exit 2 ;;
   esac
done
stageEWindowsStep 6 "$verbose" "" "" "$refresh"

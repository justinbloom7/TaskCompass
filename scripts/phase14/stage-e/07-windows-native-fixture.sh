#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
source "$(dirname -- "${BASH_SOURCE[0]}")/windows-execution.sh"
verbose=
nativeApproved=
inspectNative=
for option in "$@"; do
   case $option in
      --verbose) [[ -z $verbose ]] || { printf 'Duplicate option: %s\n' "$option" >&2; exit 2; }; verbose=--verbose ;;
      --execute-native) [[ -z $nativeApproved ]] || { printf 'Duplicate option: %s\n' "$option" >&2; exit 2; }; nativeApproved=--execute-native ;;
      --inspect-native) [[ -z $inspectNative ]] || { printf 'Duplicate option: %s\n' "$option" >&2; exit 2; }; inspectNative=--inspect-native ;;
      *) printf 'Usage: %s [--verbose] [--execute-native|--inspect-native]\n' "${BASH_SOURCE[0]}" >&2; exit 2 ;;
   esac
done
if [[ -n $nativeApproved && -n $inspectNative ]]; then
   printf 'Choose only one of --execute-native and --inspect-native.\n' >&2
   exit 2
fi
stageEWindowsStep 7 "$verbose" "$nativeApproved" "$inspectNative"

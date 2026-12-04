#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -Eeuo pipefail
trap 'status=$?; printf "Stage 17 failed at line %s (exit %s).\n" "$LINENO" "$status" >&2' ERR
source "$(dirname -- "${BASH_SOURCE[0]}")/stage-b-windows.sh"
tier=acceptance
case "${1:-}" in
   --focused) tier=focused; shift ;;
   --acceptance) tier=acceptance; shift ;;
   --full) tier=full; shift ;;
esac
stageBPreflight "$@"
stageBRunRoot="$stageBRepository/build-ucrt64-daily-correction"

[[ -s "$stageBRunRoot/latest" ]] || stageBFail 'Run stage 16 successfully first.'
IFS= read -r stageBRun < "$stageBRunRoot/latest"
[[ $stageBRun =~ ^run\.[[:alnum:]]{8}$ ]] || stageBFail 'Invalid build run selector. Rerun stage 16.'
stageBBuild="$stageBRunRoot/$stageBRun"
[[ -s "$stageBBuild/source-revision" && -f "$stageBBuild/CTestTestfile.cmake" ]] \
   || stageBFail 'The selected run is incomplete. Rerun stage 16.'
IFS= read -r stageBBuiltRevision < "$stageBBuild/source-revision"
[[ "$stageBBuiltRevision" == "$stageBRevision" ]] || stageBFail 'The source revision changed. Rerun stage 16.'
stageBBuildWindows=$(cygpath -m "$stageBBuild")
stageBEvidenceWindows="$stageBBuildWindows/evidence"
printf 'Stage 17 evidence directory: %s\n' "$stageBEvidenceWindows"

stageBReport daily-correction-native-ucrt64-test
tierEvidence=$(mktemp -d "$stageBBuild/evidence/$tier.XXXXXXXX")
tierEvidenceWindows=$(cygpath -m "$tierEvidence")
printf 'Stage 17 %s evidence directory: %s\n' "$tier" "$tierEvidenceWindows"
"$stageBPython" "$stageBSourceWindows/scripts/phase13/run-stage-e-offline.py" \
   --platform windows --tier "$tier" --build-dir "$stageBBuildWindows" --evidence-dir "$tierEvidenceWindows"
[[ $(git rev-parse HEAD) == "$stageBRevision" && -z $(git status --porcelain) ]] \
   || stageBFail 'The source changed during testing. Rerun both stages.'
printf 'Stage 17 passed. Evidence directory: %s\n' "$stageBEvidenceWindows"

#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -Eeuo pipefail
trap 'status=$?; printf "Stage 09 failed at line %s (exit %s).\n" "$LINENO" "$status" >&2' ERR
source "$(dirname -- "${BASH_SOURCE[0]}")/stage-b-windows.sh"
stageBPreflight "$@"
# Keep Stage F evidence and build selection independent of earlier stages.
stageBRunRoot="$stageBRepository/build-ucrt64-stage-f"

mkdir -p -- "$stageBRunRoot"
# A failed build must never leave a previous run selected.
: > "$stageBRunRoot/latest"
stageBBuild=$(mktemp -d "$stageBRunRoot/run.XXXXXXXX")
mkdir -p -- "$stageBBuild/evidence"
stageBBuildWindows=$(cygpath -m "$stageBBuild")
stageBEvidenceWindows="$stageBBuildWindows/evidence"
printf 'Stage 09 evidence directory: %s\n' "$stageBEvidenceWindows"
git status --short --branch
printf 'Stage 09 source revision: %s\n' "$stageBRevision"

cmake -S "$stageBSourceWindows" -B "$stageBBuildWindows" -G Ninja -DCMAKE_BUILD_TYPE=Debug \
   -DBUILD_TESTING=ON \
   2>&1 | tee "$stageBBuild/evidence/configure.log"
cmake --build "$stageBBuildWindows" --parallel 2 2>&1 | tee "$stageBBuild/evidence/build.log"
stageBReport stage-f-native-ucrt64-build
[[ $(git rev-parse HEAD) == "$stageBRevision" && -z $(git status --porcelain) ]] \
   || stageBFail 'The source changed during the build. Rerun stage 09.'
printf '%s\n' "$stageBRevision" > "$stageBBuild/source-revision"
printf '%s\n' "${stageBBuild##*/}" > "$stageBRunRoot/latest"
printf 'Stage 09 passed. Run bash scripts/phase13/10-test.sh\n'

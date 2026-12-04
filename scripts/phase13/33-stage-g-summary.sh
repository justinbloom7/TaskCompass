#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
source "$(dirname -- "${BASH_SOURCE[0]}")/stage-g.sh"
if [[ ${MSYSTEM:-} == UCRT64 ]]; then
   stageGLaunch 33 windows "$@"
else
   stageGLaunch 33 linux "$@"
fi

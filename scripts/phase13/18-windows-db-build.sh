#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
source "$(dirname -- "${BASH_SOURCE[0]}")/windows-db-launch.sh"
windowsDbLaunch 18 "$@"

#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

cat <<EOF
# Add the following line to your crontab (run: crontab -e):
# ┌──────── minute (0 - 59)
# │ ┌────── hour (0 - 23)
# │ │ ┌──── day of month (1 - 31)
# │ │ │ ┌── month (1 - 12)
# │ │ │ │ ┌ day of week (0 - 7, where both 0 and 7 are Sunday)
# │ │ │ │ │
# 0 6 * * * means: run every day at 06:00.
# This command changes to your project directory and runs the pipeline script.
0 6 * * * cd "${PROJECT_ROOT}" && /usr/bin/env bash "${PROJECT_ROOT}/scripts/run_pipeline.sh"
EOF

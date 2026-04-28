#!/usr/bin/env bash

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
RAW_DIR="${PROJECT_ROOT}/data/raw"
LOG_FILE="${PROJECT_ROOT}/data/logs/pipeline.log"

mkdir -p "${RAW_DIR}" "${PROJECT_ROOT}/data/logs"

timestamp() {
  date +"%Y-%m-%d %H:%M:%S"
}

log_line() {
  local level="$1"
  local message="$2"
  echo "$(timestamp) [${level}] ${message}" >> "${LOG_FILE}"
}

run_pipeline_once() {
  if /usr/bin/env bash "${PROJECT_ROOT}/scripts/run_pipeline.sh"; then
    log_line "INFO" "watch_folder trigger completed successfully"
  else
    log_line "ERROR" "watch_folder trigger failed"
    return 1
  fi
}

echo "Watching ${RAW_DIR} for new CSV files..."

if command -v inotifywait >/dev/null 2>&1; then
  echo "Using inotifywait mode."
  while true; do
    if inotifywait -q -e create -e moved_to --format '%f' "${RAW_DIR}" | grep -E '\.csv$' >/dev/null 2>&1; then
      run_pipeline_once || exit 1
    fi
  done
else
  echo "inotifywait not found. Using polling mode (every 10 seconds)."
  last_snapshot=""
  while true; do
    current_snapshot="$(ls "${RAW_DIR}"/*.csv 2>/dev/null | tr '\n' '|' || true)"
    if [[ -n "${current_snapshot}" && "${current_snapshot}" != "${last_snapshot}" ]]; then
      run_pipeline_once || exit 1
    fi
    last_snapshot="${current_snapshot}"
    sleep 10
  done
fi

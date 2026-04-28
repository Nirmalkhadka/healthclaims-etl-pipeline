#!/usr/bin/env bash

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

RAW_DIR="${PROJECT_ROOT}/data/raw"
PROCESSED_DIR="${PROJECT_ROOT}/data/processed"
LOG_DIR="${PROJECT_ROOT}/data/logs"
LOG_FILE="${LOG_DIR}/pipeline.log"
VENV_DIR="${PROJECT_ROOT}/.venv"

mkdir -p "${RAW_DIR}" "${PROCESSED_DIR}" "${LOG_DIR}"

timestamp() {
  date +"%Y-%m-%d %H:%M:%S"
}

log_line() {
  local level="$1"
  local message="$2"
  echo "$(timestamp) [${level}] ${message}" >> "${LOG_FILE}"
}

# Activate Python virtual environment.
if [[ -d "${VENV_DIR}" ]]; then
  # shellcheck source=/dev/null
  source "${VENV_DIR}/bin/activate"
else
  log_line "ERROR" "Virtual environment not found at ${VENV_DIR}"
  exit 1
fi

shopt -s nullglob
csv_files=("${RAW_DIR}"/*.csv)
shopt -u nullglob

if [[ ${#csv_files[@]} -eq 0 ]]; then
  log_line "INFO" "No new CSV files found in ${RAW_DIR}"
  exit 0
fi

for csv_file in "${csv_files[@]}"; do
  file_name="$(basename "${csv_file}")"
  log_line "INFO" "Starting pipeline for ${file_name}"

  if python -m etl.pipeline --file "${csv_file}"; then
    if mv "${csv_file}" "${PROCESSED_DIR}/${file_name}"; then
      log_line "SUCCESS" "Processed ${file_name} and moved to data/processed/"
    else
      log_line "ERROR" "Pipeline succeeded but failed to move ${file_name} to data/processed/"
      exit 1
    fi
  else
    log_line "ERROR" "Pipeline failed for ${file_name}"
    exit 1
  fi
done

exit 0

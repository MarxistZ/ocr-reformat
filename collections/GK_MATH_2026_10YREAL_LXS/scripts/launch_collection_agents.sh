#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
COLLECTION_ID="${COLLECTION_ID:-GK_MATH_2026_10YREAL_LXS}"
RUN_TS="${1:-$(date +%Y%m%d_%H%M%S)}"
RUN_DIR="${ROOT}/collections/${COLLECTION_ID}/logs/agents/${RUN_TS}"
PROMPT_DIR="${ROOT}/collections/${COLLECTION_ID}/prompts"
YEARS=(2016 2017 2018 2019 2020 2021 2022 2023 2024 2025)
START_DELAY_SECONDS="${START_DELAY_SECONDS:-20}"
MAX_CONCURRENT="${MAX_CONCURRENT:-2}"
LAST_YEAR="${YEARS[${#YEARS[@]}-1]}"

mkdir -p "${RUN_DIR}"

MANIFEST="${RUN_DIR}/manifest.txt"
{
  echo "run_ts=${RUN_TS}"
  echo "root=${ROOT}"
  echo "started_at=$(date '+%F %T %Z')"
  echo "collection_id=${COLLECTION_ID}"
  echo "agents=subcollection:${YEARS[*]}"
} > "${MANIFEST}"

launch_agent() {
  local name="$1"
  local prompt_file="$2"
  local log_file="${RUN_DIR}/${name}.log"
  local final_file="${RUN_DIR}/${name}.final.md"
  local pid_file="${RUN_DIR}/${name}.pid"

  (
    cd "${ROOT}"
    codex exec \
      --skip-git-repo-check \
      --full-auto \
      -C "${ROOT}" \
      -o "${final_file}" \
      - < "${prompt_file}"
  ) > "${log_file}" 2>&1 &

  local pid=$!
  echo "${pid}" > "${pid_file}"
  echo "${name} pid=${pid}" | tee -a "${MANIFEST}"
}

count_running_agents() {
  local running=0
  local pid

  shopt -s nullglob
  for pid_file in "${RUN_DIR}"/*.pid; do
    pid="$(tr -d '[:space:]' < "${pid_file}")"
    if [[ -n "${pid}" ]] && kill -0 "${pid}" 2>/dev/null; then
      running=$((running + 1))
    fi
  done
  shopt -u nullglob

  echo "${running}"
}

wait_for_slot() {
  while true; do
    if [[ "$(count_running_agents)" -lt "${MAX_CONCURRENT}" ]]; then
      return 0
    fi
    sleep 5
  done
}

for year in "${YEARS[@]}"; do
  wait_for_slot
  launch_agent "reformat-${year}" "${PROMPT_DIR}/reformat-${year}.md"
  if [[ "${year}" != "${LAST_YEAR}" ]]; then
    sleep "${START_DELAY_SECONDS}"
  fi
done

cat <<EOF
Started run: ${RUN_TS}
Run directory: ${RUN_DIR}
Start delay seconds: ${START_DELAY_SECONDS}
Max concurrent agents: ${MAX_CONCURRENT}

Agents:
  reformat-2016
  reformat-2017
  reformat-2018
  reformat-2019
  reformat-2020
  reformat-2021
  reformat-2022
  reformat-2023
  reformat-2024
  reformat-2025

Useful commands:
  find "${RUN_DIR}" -maxdepth 1 -type f | sort
  tail -f "${RUN_DIR}/reformat-2016.log"
  tail -f "${RUN_DIR}/reformat-2017.log"
  tail -f "${RUN_DIR}/reformat-2024.log"
  tail -f "${RUN_DIR}/reformat-2025.log"
EOF

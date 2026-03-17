#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_TS="${1:-$(date +%Y%m%d_%H%M%S)}"
RUN_DIR="${ROOT}/automation/agents/runs/${RUN_TS}"
PROMPT_DIR="${ROOT}/automation/agents/prompts"
YEARS=(2016 2017 2018 2019 2020 2021 2022 2023 2024)
START_DELAY_SECONDS="${START_DELAY_SECONDS:-20}"
MAX_CONCURRENT="${MAX_CONCURRENT:-2}"
LAST_YEAR="${YEARS[${#YEARS[@]}-1]}"

mkdir -p "${RUN_DIR}"

MANIFEST="${RUN_DIR}/manifest.txt"
{
  echo "run_ts=${RUN_TS}"
  echo "root=${ROOT}"
  echo "started_at=$(date '+%F %T %Z')"
  echo "agents=yearly:${YEARS[*]}"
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
  launch_agent "year-${year}" "${PROMPT_DIR}/year-${year}.md"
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
  year-2016
  year-2017
  year-2018
  year-2019
  year-2020
  year-2021
  year-2022
  year-2023
  year-2024

Useful commands:
  find "${RUN_DIR}" -maxdepth 1 -type f | sort
  tail -f "${RUN_DIR}/year-2016.log"
  tail -f "${RUN_DIR}/year-2017.log"
  tail -f "${RUN_DIR}/year-2024.log"
EOF

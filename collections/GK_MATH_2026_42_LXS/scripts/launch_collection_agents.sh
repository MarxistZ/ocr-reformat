#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
COLLECTION_ID="${COLLECTION_ID:-GK_MATH_2026_42_LXS}"
RUN_TS="${1:-$(date +%Y%m%d_%H%M%S)}"
RUN_DIR="${ROOT}/collections/${COLLECTION_ID}/logs/agents/${RUN_TS}"
PROMPT_DIR="${ROOT}/collections/${COLLECTION_ID}/prompts"
SUBCOLLECTIONS=(intro basic intermediate advanced)
START_DELAY_SECONDS="${START_DELAY_SECONDS:-30}"
MODEL="${MODEL:-gpt-5.4}"
MODEL_REASONING_EFFORT="${MODEL_REASONING_EFFORT:-medium}"
LAST_SUBCOLLECTION="${SUBCOLLECTIONS[${#SUBCOLLECTIONS[@]}-1]}"

mkdir -p "${RUN_DIR}"

MANIFEST="${RUN_DIR}/manifest.txt"
{
  echo "run_ts=${RUN_TS}"
  echo "root=${ROOT}"
  echo "started_at=$(date '+%F %T %Z')"
  echo "collection_id=${COLLECTION_ID}"
  echo "model=${MODEL}"
  echo "model_reasoning_effort=${MODEL_REASONING_EFFORT}"
  echo "start_delay_seconds=${START_DELAY_SECONDS}"
  echo "agents=subcollection:${SUBCOLLECTIONS[*]}"
} > "${MANIFEST}"

launch_agent() {
  local subcollection="$1"
  local prompt_file="${PROMPT_DIR}/reformat-${subcollection}.md"
  local log_file="${RUN_DIR}/reformat-${subcollection}.log"
  local final_file="${RUN_DIR}/reformat-${subcollection}.final.md"
  local pid_file="${RUN_DIR}/reformat-${subcollection}.pid"

  if [[ ! -f "${prompt_file}" ]]; then
    echo "Missing prompt file: ${prompt_file}" >&2
    exit 1
  fi

  (
    cd "${ROOT}"
    codex exec \
      --skip-git-repo-check \
      --full-auto \
      --model "${MODEL}" \
      -c "model_reasoning_effort=\"${MODEL_REASONING_EFFORT}\"" \
      -C "${ROOT}" \
      -o "${final_file}" \
      - < "${prompt_file}"
  ) > "${log_file}" 2>&1 &

  local pid=$!
  echo "${pid}" > "${pid_file}"
  echo "reformat-${subcollection} pid=${pid}" | tee -a "${MANIFEST}"
}

for subcollection in "${SUBCOLLECTIONS[@]}"; do
  launch_agent "${subcollection}"
  if [[ "${subcollection}" != "${LAST_SUBCOLLECTION}" ]]; then
    sleep "${START_DELAY_SECONDS}"
  fi
done

cat <<EOF
Started run: ${RUN_TS}
Run directory: ${RUN_DIR}
Model: ${MODEL}
Reasoning effort: ${MODEL_REASONING_EFFORT}
Start delay seconds: ${START_DELAY_SECONDS}

Agents:
  reformat-intro
  reformat-basic
  reformat-intermediate
  reformat-advanced

Useful commands:
  find "${RUN_DIR}" -maxdepth 1 -type f | sort
  tail -f "${RUN_DIR}/reformat-intro.log"
  tail -f "${RUN_DIR}/reformat-basic.log"
  tail -f "${RUN_DIR}/reformat-intermediate.log"
  tail -f "${RUN_DIR}/reformat-advanced.log"
EOF

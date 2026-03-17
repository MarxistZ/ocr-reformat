#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
COLLECTION_ID="${COLLECTION_ID:-GK_MATH_2026_42_LXS}"
RUNS_DIR="${ROOT}/collections/${COLLECTION_ID}/logs/agents"

if [[ $# -ne 1 ]]; then
  echo "Usage: $0 <run_ts>" >&2
  echo "Example: $0 20260317_153000" >&2
  exit 1
fi

RUN_TS="$1"
RUN_DIR="${RUNS_DIR}/${RUN_TS}"

if [[ ! -d "${RUN_DIR}" ]]; then
  echo "Run directory not found: ${RUN_DIR}" >&2
  exit 1
fi

shopt -s nullglob
PID_FILES=("${RUN_DIR}"/*.pid)
shopt -u nullglob

if [[ ${#PID_FILES[@]} -eq 0 ]]; then
  echo "No pid files found under ${RUN_DIR}" >&2
  exit 1
fi

echo "Stopping agents for run: ${RUN_TS}"

for pid_file in "${PID_FILES[@]}"; do
  name="$(basename "${pid_file}" .pid)"
  pid="$(tr -d '[:space:]' < "${pid_file}")"

  if [[ -z "${pid}" ]]; then
    echo "skip ${name}: empty pid"
    continue
  fi

  if kill -0 "${pid}" 2>/dev/null; then
    kill "${pid}" 2>/dev/null || true
    echo "sent TERM to ${name} pid=${pid}"
  else
    echo "skip ${name}: pid=${pid} not running"
  fi
done

echo "Done. If any process ignores TERM, inspect with:"
echo "  ps -fp \$(cat \"${RUN_DIR}\"/*.pid 2>/dev/null)"

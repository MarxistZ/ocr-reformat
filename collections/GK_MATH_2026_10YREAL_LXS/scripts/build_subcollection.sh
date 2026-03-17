#!/usr/bin/env bash

set -euo pipefail

if [[ $# -lt 1 || $# -gt 2 ]]; then
  echo "Usage: $0 <subcollection> [collection_id]" >&2
  exit 1
fi

subcollection="$1"
collection_id="${2:-GK_MATH_2026_10YREAL_LXS}"
source_file="collections/${collection_id}/tex/${subcollection}/main.tex"
output_dir="collections/${collection_id}/dist"
temp_pdf="${output_dir}/main.pdf"
final_pdf="${output_dir}/${subcollection}.pdf"

if [[ ! -f "${source_file}" ]]; then
  echo "Missing source file: ${source_file}" >&2
  exit 1
fi

mkdir -p "${output_dir}"

tectonic -Z search-path=third_party/exam-zh --outdir "${output_dir}" "${source_file}"

if [[ ! -f "${temp_pdf}" ]]; then
  echo "Expected output not found: ${temp_pdf}" >&2
  exit 1
fi

mv -f "${temp_pdf}" "${final_pdf}"

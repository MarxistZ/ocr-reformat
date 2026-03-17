#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONDA_ENV_NAME="pdf_tools"

echo "[1/4] Checking platform..."
if [[ ! -f /etc/os-release ]]; then
  echo "Unsupported system: /etc/os-release not found" >&2
  exit 1
fi

. /etc/os-release
if [[ "${ID:-}" != "ubuntu" && "${ID_LIKE:-}" != *"debian"* ]]; then
  echo "This script targets Ubuntu/Debian systems." >&2
  echo "Detected: ${PRETTY_NAME:-unknown}" >&2
  exit 1
fi

echo "[2/4] Installing system packages..."
sudo apt-get update
sudo apt-get install -y \
  poppler-utils \
  qpdf \
  imagemagick \
  ghostscript \
  python3-venv \
  python3-pip \
  python3-dev \
  libgl1 \
  libglib2.0-0

echo "[3/4] Checking conda..."
if ! command -v conda >/dev/null 2>&1; then
  echo "conda not found in PATH" >&2
  exit 1
fi

eval "$(conda shell.bash hook)"
if conda env list | awk '{print $1}' | grep -Fxq "${CONDA_ENV_NAME}"; then
  echo "Conda environment '${CONDA_ENV_NAME}' already exists."
else
  conda create -y -n "${CONDA_ENV_NAME}" python=3.11
fi

conda activate "${CONDA_ENV_NAME}"
python -m pip install --upgrade pip setuptools wheel

echo "[4/4] Installing Python packages..."
python -m pip install \
  opencv-python \
  pillow \
  numpy \
  pymupdf \
  pypdf \
  img2pdf

cat <<EOF

Toolchain installation complete.

System tools:
  - pdfinfo / pdftoppm / pdfseparate / pdfunite
  - qpdf
  - magick
  - gs

Conda environment:
  - ${CONDA_ENV_NAME}

Activate with:
  conda activate ${CONDA_ENV_NAME}

Quick verification:
  pdfinfo -v
  qpdf --version
  magick -version
  gs --version
  python -c "import cv2, fitz, pypdf, PIL; print('python libs ok')"

EOF

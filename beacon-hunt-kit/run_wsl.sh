#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
if ! command -v python3 >/dev/null 2>&1; then
  echo 'Python 3 is required. On Ubuntu WSL: sudo apt update && sudo apt install -y python3 python3-tk'
  exit 1
fi
if ! python3 -c 'import tkinter' >/dev/null 2>&1; then
  echo 'Tkinter is required. On Ubuntu WSL: sudo apt update && sudo apt install -y python3-tk'
  exit 1
fi
exec python3 armada_dashboard.py

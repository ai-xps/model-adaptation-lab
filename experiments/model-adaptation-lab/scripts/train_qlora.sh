#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ ! -x .venv/bin/python ]]; then
  echo "Create the isolated environment first: python3.12 -m venv .venv" >&2
  exit 1
fi

.venv/bin/python scripts/preflight.py
.venv/bin/python -m model_adaptation_lab.cli train "$@"

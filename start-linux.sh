#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  "${PYTHON:-python3}" -m venv .venv
fi
if [ ! -f .venv/installed ]; then
  .venv/bin/python -m pip install -r requirements.txt
  touch .venv/installed
fi
exec .venv/bin/python app.py "$@"

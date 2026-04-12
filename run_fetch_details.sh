#!/usr/bin/env bash
set -euo pipefail
cd /home/ubuntu/.openclaw/workspace/projects/running-dashboard
. .venv/bin/activate
python3 scripts/fetch_run_details.py

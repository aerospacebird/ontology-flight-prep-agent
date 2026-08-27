#!/usr/bin/env bash
# AeroPrep demo runner
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "=== AeroPrep Demo ==="
echo "1) Unit tests"
python -m pytest tests/ -q

echo ""
echo "2) Agent v4 (console)"
cd agent
python flight_prep_agent_v4.py
cd ..

echo ""
echo "3) UI 실행 안내:"
echo "   streamlit run ui/app.py"
echo "=== Done ==="

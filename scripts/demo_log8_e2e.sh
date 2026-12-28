#!/usr/bin/env bash
# 2-minute offline reproducible demo of ExperimentEML's zero-multiplier Log8 stack.
# Runs with $0 cloud spend and verifies paper numbers, SmoothLog8 + FP8 smoke, and TT RTL.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "========================================================================"
echo " ExperimentEML · Zero-Multiplier Log8 Silicon & Transformer Demo"
echo "========================================================================"
echo " Live 3D GDS (IHP 27a 50 MHz): https://kartar-sachmeet.github.io/tt-r1-log8-ihp27a/"
echo " Official CI (10/10 precheck): https://github.com/kartar-sachmeet/tt-r1-log8-ihp27a/actions/runs/51332103349"
echo " Preprint PDF:                 docs/paper/main.pdf"
echo ""

echo "[1/3] Auditing every number in paper, LaTeX, and executive deck against source reports..."
python3 docs/paper/verify_log8_paper_numbers.py

echo ""
echo "[2/3] Checking source inventory and tool routes..."
python3 scripts/tool_index.py --check

echo ""
echo "[3/3] Checking Tiny Tapeout pin-level micro-LLM + DeepSeek slice (if iverilog available)..."
if command -v iverilog >/dev/null 2>&1; then
  (cd hardware/tt_r1_log8_reuse && test/run_icarus.sh && python3 host/run_tiny_llm.py && python3 host/verify_deepseek_slice.py)
else
  echo "  (iverilog not on host PATH; run inside ghcr.io/librelane/librelane:3.0.17 to execute pin-level RTL demo)"
fi

echo ""
echo "DEMO CHECKS COMPLETE."

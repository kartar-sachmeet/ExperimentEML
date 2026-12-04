#!/usr/bin/env bash
set -euo pipefail
HOST=${1:?host}
PORT=${2:?port}
KEY="$HOME/.ssh/id_ed25519_runpod"
SSH=(ssh -i "$KEY" -p "$PORT" -o StrictHostKeyChecking=no -o ConnectTimeout=20 -o ServerAliveInterval=15 -o ServerAliveCountMax=6 "root@$HOST")
SCP=(scp -i "$KEY" -P "$PORT" -o StrictHostKeyChecking=no -o ConnectTimeout=20)

cd "$(dirname "$0")/.."
echo "=== Uploading EML + GPU All-Bets Runner to $HOST:$PORT ==="
tar czf - --exclude=__pycache__ eml experiments/gpu_sweep_all_bets.py pyproject.toml | "${SSH[@]}" \
  'mkdir -p /workspace/eml_bets/experiments && tar xzf - --no-same-owner -C /workspace/eml_bets && nvidia-smi -L'

echo "=== Installing python-flint, mpmath, sympy on pod ==="
"${SSH[@]}" 'pip install -q python-flint mpmath sympy'

echo "=== Executing GPU Sweep (--gpu-only) ==="
"${SSH[@]}" 'cd /workspace/eml_bets && python -u experiments/gpu_sweep_all_bets.py --gpu-only'

echo "=== Pulling exp19_gpu_all_bets_summary.json ==="
"${SCP[@]}" "root@$HOST:/workspace/eml_bets/experiments/exp19_gpu_all_bets_summary.json" experiments/exp19_gpu_all_bets_summary.json
ls -la experiments/exp19_gpu_all_bets_summary.json

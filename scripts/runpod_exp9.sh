#!/usr/bin/env bash
# Exp 9 at scale on a RunPod GPU pod (any "RunPod PyTorch 2.x" template, one GPU).
#
#   scripts/runpod_exp9.sh push  <ssh-target> [port]   copy the code to /workspace/eml9
#   scripts/runpod_exp9.sh run   <ssh-target> [port]   start the sweep (nohup; survives disconnect)
#   scripts/runpod_exp9.sh tail  <ssh-target> [port]   show the end of every log
#   scripts/runpod_exp9.sh pull  <ssh-target> [port]   fetch summaries and logs into experiments/
#
# <ssh-target> is the "root@<ip>" of the pod's "SSH over exposed TCP" line;
# the key is ~/.ssh/id_ed25519_runpod.  Checkpoints stay on the pod in
# /workspace/eml9/corpus (pull them with scp if wanted).
#
# The sweep: one ranker (tree encoder, full softmax over every tree <= 8),
# then decoders of growing size on the same data, each with its held-out
# loss curve, test on size 9, ranker reranking and one self-improvement round.
# Search runs on one CPU core per run, so the GPU is shared: the GRU run trains
# the ranker first, then the three transformers run side by side.
# Safety net: the pod stops itself one hour after the sweep ends, or after 8 h.
set -euo pipefail
cmd=${1:?push|run|tail|pull}; target=${2:?ssh target}; port=${3:-22}
KEY=~/.ssh/id_ed25519_runpod
SSH=(ssh -i "$KEY" -p "$port" -o StrictHostKeyChecking=accept-new "$target")
cd "$(dirname "$0")/.."

SWEEP='set -x
P="python experiments/exp9_scale.py --val 300 --test 500 --budget 10000 --ranker-upto 8 --ranker-steps 3000 --rounds 1 --pool 4000 --pool-budget 2000 --batch 1024 --log-every 1000 --threads 2"
$P --tag g_gru128 --arch gru --d 128 --layers 2 --steps 20000 --lr 1e-3 --round-steps 5000 > log_g_gru128.txt 2>&1
[ -f corpus/scale_ranker_u8_d128.pt ] || { echo RANKER_FAILED; exit 1; }
$P --tag g_t256x6  --arch transformer --d 256 --layers 6  --steps 30000 --lr 6e-4 --round-steps 8000  > log_g_t256x6.txt 2>&1 &
$P --tag g_res256x6 --arch residual    --d 256 --layers 6  --steps 30000 --lr 6e-4 --round-steps 8000  > log_g_res256x6.txt 2>&1 &
$P --tag g_t512x8  --arch transformer --d 512 --layers 8  --steps 40000 --lr 4e-4 --round-steps 10000 > log_g_t512x8.txt 2>&1 &
$P --tag g_t768x12 --arch transformer --d 768 --layers 12 --steps 40000 --lr 3e-4 --round-steps 10000 > log_g_t768x12.txt 2>&1 &
wait'

STOP='. /etc/rp_environment; runpodctl stop pod $RUNPOD_POD_ID'

case $cmd in
push)
  tar czf - --exclude=__pycache__ eml experiments/exp9_scale.py pyproject.toml | "${SSH[@]}" \
    'mkdir -p /workspace/eml9 && tar xzf - --no-same-owner -C /workspace/eml9 && nvidia-smi -L' ;;
run)
  printf '%s\n' "$SWEEP" | "${SSH[@]}" "cd /workspace/eml9 && cat > sweep.sh && \
    (nohup bash -c 'bash sweep.sh; echo SWEEP_DONE; sleep 3600; $STOP' > sweep.log 2>&1 &) && \
    (nohup bash -c 'sleep 28800; $STOP' > /dev/null 2>&1 &) && sleep 5 && tail -3 sweep.log" ;;
tail)
  "${SSH[@]}" 'cd /workspace/eml9; tail -n 4 sweep.log log_g_*.txt' ;;
pull)
  tmp=$(mktemp -d)
  "${SSH[@]}" 'cd /workspace/eml9 && tar czf - sweep.log log_g_*.txt experiments/exp9_scale_g_*_summary.json' \
    | tar xzf - -C "$tmp"
  cp "$tmp"/experiments/*.json experiments/
  cat "$tmp"/sweep.log "$tmp"/log_g_*.txt > experiments/exp9_scale_gpu_output.log
  ls -la experiments/exp9_scale_g_*_summary.json ;;
*) echo "unknown command $cmd" >&2; exit 1 ;;
esac

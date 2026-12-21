# Source from repository root.
sources=(hardware/eml_training/b2_claude_hbm_streamer/eml_hbm2_pingpong_streamer.v
         hardware/qwen_fixed/qf_pe.v hardware/qwen_stream/bank.sv hardware/qwen_hbm/hbm_bank.sv)
if [[ ${QWEN_MAC:-0} == 1 ]]; then
  sources+=(-DQWEN_MAC hardware/qwen_hbm/mac_bank.sv)
fi
if [[ ${QWEN_TILE:-0} == 1 ]]; then
  if [[ ${QWEN_MAC:-0} == 1 ]]; then echo "Select one bank" >&2; exit 2; fi
  sources+=(-DQWEN_TILE hardware/qwen_hbm/tile_bank.sv)
fi
if [[ ${QWEN_WIDE:-0} == 1 && ${QWEN_QUEUE:-0} != 1 ]]; then
  echo 'QWEN_WIDE requires QWEN_QUEUE=1' >&2
  exit 2
fi
if [[ ${QWEN_QUEUE:-0} == 1 ]]; then
  if [[ ${QWEN_TILE:-0} != 1 ]]; then echo 'Queue requires QWEN_TILE=1' >&2; exit 2; fi
  sources+=(-DQWEN_QUEUE)
  if [[ ${QWEN_WIDE:-0} == 1 ]]; then sources+=(-DQWEN_WIDE); fi
fi

if [[ ${QWEN_FAST:-0} == 1 ]]; then
  if [[ ${QWEN_QUEUE:-0} != 1 ]]; then echo 'Fast path requires queue' >&2; exit 2; fi
  sources+=(-DQWEN_FAST)
fi

if [[ ${QWEN_R1:-0} == 1 ]]; then
  if [[ ${QWEN_FAST:-0} != 1 || ${QWEN_WIDE:-0} == 1 ]]; then
    echo 'QWEN_R1 requires QWEN_TILE=1 QWEN_QUEUE=1 QWEN_FAST=1 and QWEN_WIDE=0' >&2
    exit 2
  fi
  sources+=(-DQWEN_R1)
fi

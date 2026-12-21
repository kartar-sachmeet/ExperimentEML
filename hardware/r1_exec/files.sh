# Source from the repository root.
export QWEN_TILE=1 QWEN_QUEUE=1 QWEN_FAST=1 QWEN_R1=1 QWEN_WIDE=0 QWEN_MAC=0
source hardware/qwen_hbm/files.sh
sources+=(hardware/qwen_stream/stream.sv hardware/r1_exec/r1_exec.sv)
if [[ ${R1_VECTOR:-0} == 1 ]]; then
    sources+=(-DR1_VECTOR hardware/r1_parallel/swiglu.sv)
fi
if [[ ${R1_SHORT:-0} == 1 ]]; then sources+=(-DR1_SHORT); fi

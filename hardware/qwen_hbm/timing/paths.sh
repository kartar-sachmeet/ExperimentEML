#!/usr/bin/env bash
# Report combinational depth. No device mapping or delay model.
set -euo pipefail
cd "$(dirname "$0")/../../.."
yosys=${YOSYS:-.venv/bin/yowasp-yosys}
pe=hardware/qwen_fixed/qf_pe.v
bank=hardware/qwen_stream/bank.sv
streamer=hardware/eml_training/b2_claude_hbm_streamer/eml_hbm2_pingpong_streamer.v
params=''
guard=""
for flag in QWEN_TILE QWEN_QUEUE QWEN_WIDE QWEN_FAST QWEN_R1; do
  [[ ${!flag-0} =~ ^[01]$ ]] || { echo "Expected $flag=0 or 1" >&2; exit 2; }
done
if [[ ${QWEN_QUEUE:-0} == 1 && ${QWEN_TILE:-0} != 1 ]]; then
  echo "QWEN_QUEUE requires QWEN_TILE=1" >&2
  exit 2
fi
if [[ ${QWEN_WIDE:-0} == 1 && ${QWEN_QUEUE:-0} != 1 ]]; then
  echo "QWEN_WIDE requires QWEN_QUEUE=1" >&2
  exit 2
fi
if [[ ${QF_CSA:-0} == 1 ]]; then params="-D QF_CSA"; fi
mode=${1:-hbm}
if [[ ${QWEN_TILE:-0} == 1 ]]; then
  if [[ ${QWEN_MAC:-0} != 0 || ${QF_CSA:-0} != 0 || ${QWEN_HYBRID:-0} != 0 ]]; then
    echo "Tile excludes MAC, CSA and hybrid" >&2
    exit 2
  fi
  [[ $mode == hbm || $mode == gates ]] || { echo "Tile requires hbm or gates" >&2; exit 2; }
fi
case "$mode" in
  hbm|gates)
    top=hbm_bank
    source hardware/qwen_hbm/files.sh
    if [[ ${QWEN_TILE:-0} == 1 ]]; then
      guard='select -assert-any a:src=*tile_bank.sv*; select -assert-none t:$mul t:$macc t:$macc_v2 t:DSP48*;'
      [[ " ${sources[*]} " == *" -DQWEN_TILE "* && " ${sources[*]} " == *" hardware/qwen_hbm/tile_bank.sv "* ]] ||
        { echo "Tile sources missing from files.sh" >&2; exit 1; }
    fi
    ;;
  small)
    top=bank
    params="$params -G N=1 -G W=14"
    sources=("$pe" "$bank")
    ;;
  streamer)
    top=eml_hbm2_pingpong_streamer
    sources=("$streamer")
    ;;
  *) echo "Usage: $0 [hbm|gates|small|streamer]" >&2; exit 2 ;;
esac
"$yosys" -V
echo "Top $top $params ${sources[*]} (word cells first)"
extra=''
expected=1
if [[ $mode == gates || $mode == small ]]; then
  expected=2
  extra="techmap; opt; check -assert; ltp -noff"
fi
"$yosys" -Q -T -p "
  read_slang -j 1 --top $top $params ${sources[*]};
  hierarchy -check -top $top; proc; flatten; opt;
  $guard
  memory -nomap; opt; check -assert -nolatches; ltp -noff;
  $extra" | awk -v expected="$expected" '
    /^Longest topological path/ { path=1; count++ }
    /^$/ { path=0 }
    path || /Warning:|Found and reported/ { print }
    END { if (count != expected) { print "Incomplete path report" > "/dev/stderr"; exit 1 } }
  '

#!/usr/bin/env bash
# One fresh Vivado process per bank. Keep diagnostics for both even on failure.
set -euo pipefail
unset QWEN_R1
cd "$(dirname "$0")"
if [[ ${QWEN_FAST-0} != 0 || ${QWEN_QUEUE-0} != 0 || ${QWEN_WIDE-0} != 0 ]]; then
  echo 'matched.sh compares default and unqueued tile only. Unset QWEN_FAST, QWEN_QUEUE and QWEN_WIDE.' >&2
  exit 2
fi
if [[ ${QWEN_MAC:-0} != 0 || ${QWEN_HYBRID:-0} != 0 || ${QF_CSA:-0} != 0 || -v QWEN_SAIF ]]; then
  echo 'Use default and tile only. Supply paired activity via QWEN_DEFAULT_SAIF and QWEN_TILE_SAIF.' >&2
  exit 2
fi
if [[ -v QWEN_DEFAULT_SAIF || -v QWEN_TILE_SAIF || -v QWEN_STRIP_PATH ]]; then
  if [[ ! -s ${QWEN_DEFAULT_SAIF:-} || ! -s ${QWEN_TILE_SAIF:-} ||
        $QWEN_DEFAULT_SAIF -ef $QWEN_TILE_SAIF || -z ${QWEN_STRIP_PATH:-} ||
        $QWEN_DEFAULT_SAIF != /* || $QWEN_TILE_SAIF != /* ]]; then
    echo 'Supply distinct absolute SAIF paths and a common QWEN_STRIP_PATH.' >&2
    exit 2
  fi
fi
command -v vivado >/dev/null || { echo 'Vivado unavailable' >&2; exit 1; }
QWEN_OUT_ROOT=$(mktemp -d "$PWD/matched.XXXXXXXX")
export QWEN_OUT_ROOT
echo "Matched run in $QWEN_OUT_ROOT"
inputs=(signoff.tcl checks.tcl bank.xdc ../{hbm_bank.sv,tile_bank.sv,exp36.hex}
        ../../qwen_fixed/{qf_pe.v,exp.hex,log.hex} ../../qwen_stream/{bank.sv,mantissa.hex}
        ../../eml_training/b2_claude_hbm_streamer/eml_hbm2_pingpong_streamer.v)
if [[ -v QWEN_STRIP_PATH ]]; then inputs+=("$QWEN_DEFAULT_SAIF" "$QWEN_TILE_SAIF"); fi
sha256sum "${inputs[@]}" > "$QWEN_OUT_ROOT/inputs.sha256"
status=0
for tile in 0 1; do
  if [[ -v QWEN_STRIP_PATH ]]; then
    if ((tile)); then export QWEN_SAIF=$QWEN_TILE_SAIF
    else export QWEN_SAIF=$QWEN_DEFAULT_SAIF
    fi
  fi
  QWEN_TILE=$tile vivado -mode batch -source signoff.tcl \
    -log "$QWEN_OUT_ROOT/bank$tile.log" -journal "$QWEN_OUT_ROOT/bank$tile.jou" || status=1
  sha256sum --quiet -c "$QWEN_OUT_ROOT/inputs.sha256"
done
exit "$status"

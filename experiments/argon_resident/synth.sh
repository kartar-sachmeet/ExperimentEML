#!/usr/bin/env bash
# Run with a Yosys build containing the slang plugin and its ABC executable.
# Set MAP_STOP=coarse to obtain just the 7-series DSP mapping.
set -eu
src=$(realpath "$(dirname "$0")")
export_cmd=
if [[ -n ${OUT_EDIF:-} ]]; then
    export_cmd="write_edif \"$(realpath -m "$OUT_EDIF")\""
fi
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
python "$src/../argon_synthesis.py" "$1" "$scratch" --top argon_resident --elaborate-only --use-eml "${USE_EML:-1}" --yosys "${YOSYS:-yosys}"
cd "$scratch"
"${YOSYS:-yosys}" -p "
read_rtlil design.il
synth_xilinx -family xc7 -noiopad -noclkbuf -top argon_resident -run begin:${MAP_STOP:-}
stat
$export_cmd"

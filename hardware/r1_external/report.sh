#!/usr/bin/env bash
# Run the RTL regressions, map the external top and emit one evidence file.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?build directory}")
hardware/r1_external/test.sh "$out"
"${YOSYS:-yosys}" -q -p "read_verilog -sv -DR1_EXTERNAL hardware/r1_control/control.sv hardware/r1_external/kv.sv;
    synth_xilinx -family xcup -top r1_external_control -nolutram -noiopad -flatten;
    check -assert; select -assert-none t:DSP48E1 t:DSP48E2;
    tee -q -o \"$out/stat.json\" stat -json"
python3 - "$out" <<'PY'
import json, pathlib, sys
out = pathlib.Path(sys.argv[1])
def read(name):
    return json.loads((out / name).read_text())
report = {
    "scope": "Verilated RTL with simulated AXI memory and synthetic executor; Yosys XCUP mapping only",
    "capacity_positions": 131072,
    "layers": 28,
    "aperture_bytes": 131072 * 28 * 4096,
    "base_bytes": 2**31,
    "last_row_address": 2**34 - 4096,
    "beats_per_burst": 128,
    "bytes_per_beat": 32,
    "address_check": {"rows_per_base": 3670016, "bases_bytes": [0, 2147483648]},
    "backend": {
        "sequential_writes_layer_27": 131072,
        "readback_positions_layer_27": [0, 1, 65535, 65536, 131070, 131071],
        "counters_including_negative_tests": read("r1_external_kv.json"),
    },
    "controller": {
        "prompt": 3, "decisions": 2, "layers": 28,
        "store_words": 112 * 512, "fetch_words": 196 * 512,
        "counters_including_negative_tests": read("r1_external_control.json"),
    },
    "xcup_cells": read("stat.json")["design"]["num_cells_by_type"],
}
(out / "r1_external.json").write_text(json.dumps(report, indent=2) + "\n")
PY

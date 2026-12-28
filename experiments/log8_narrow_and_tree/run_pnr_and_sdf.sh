#!/usr/bin/env bash
# Items 13 & 14: Post-Route 45nm Nangate45 P&R + Zero-Delay + Extracted-Parasitic SDF Glitch Power
# Runs 100% locally ($0) inside ghcr.io/librelane/librelane:3.0.17 (--network none).
# Never mutates hardware/r2_tile/r2_4way_pnr/ golden artifacts.
set -euo pipefail

WORK="${WORK:-/dev/shm/r2-narrow-and-tree}"
PERIOD_NS="${PERIOD_NS:-5.0}"

if [[ ! -v R2_NT_CONTAINER ]]; then
    mkdir -p "$WORK"
    python3 experiments/log8_narrow_and_tree/model.py "$WORK/vec"
    docker run --rm --network none -u "$(id -u):$(id -g)" \
        -e R2_NT_CONTAINER=1 \
        -e PERIOD_NS="$PERIOD_NS" \
        -v "$PWD:/repo:ro" \
        -v "$(realpath "$WORK"):/work" \
        -w /work \
        -v "${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}:/p:ro" \
        --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 \
        /repo/experiments/log8_narrow_and_tree/run_pnr_and_sdf.sh "$@"
    exit 0
fi

cd /work
[ -f cells.v ] || yosys -p 'read_liberty -ignore_miss_func -ignore_miss_dir /p/cells.lib; write_verilog -noattr /work/cells.v' >/dev/null
printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > /work/loads

# Build cells_specify.v with Verilog specify IOPATH blocks (identical to run_r2_sdf_power.sh)
if [[ ! -f /work/cells_specify.v ]]; then
python3 - <<'PY'
import re
from pathlib import Path

txt = Path("/work/cells.v").read_text()
mods = re.split(r"(?=^module\s+)", txt, flags=re.M)
out = ["`timescale 1ns/1ps\n"]
for m in mods:
    if not m.strip():
        continue
    hdr = re.search(r"^module\s+(\w+)\s*\(([^)]*)\);", m, flags=re.M)
    if not hdr:
        out.append(m)
        continue
    ins = re.findall(r"^\s*input\s+(?:\[[^\]]+\]\s+)?(\w+)\s*;", m, flags=re.M)
    outs = re.findall(r"^\s*output\s+(?:\[[^\]]+\]\s+)?(\w+)\s*;", m, flags=re.M)
    spec_lines = []
    if "CK" in ins:
        for o in outs:
            spec_lines.append(f"    (posedge CK => ({o} +: D)) = (0.0, 0.0);")
            if "RN" in ins:
                spec_lines.append(f"    (negedge RN => ({o} +: 1'b0)) = (0.0, 0.0);")
            if "SN" in ins:
                spec_lines.append(f"    (negedge SN => ({o} +: 1'b1)) = (0.0, 0.0);")
    else:
        for i in ins:
            for o in outs:
                spec_lines.append(f"    ({i} => {o}) = (0.0, 0.0);")
    if spec_lines:
        spec_blk = "  specify\n" + "\n".join(spec_lines) + "\n  endspecify\n"
        m = re.sub(r"\bendmodule\b", spec_blk + "endmodule", m, count=1)
    out.append(m)

Path("/work/cells_specify.v").write_text("".join(out))
print("Built /work/cells_specify.v")
PY
fi

# Zero-delay testbench (1ps/1ps matching r2_4way_pnr/tb_tile16.sv)
cat > /work/tb_zd.sv <<'EOF'
`timescale 1ps/1ps
module tb_r3_pe;
    localparam int XW = `XW;
    localparam int XMEMW = `XMEMW;
    localparam int PERIOD_CYC = `PERIOD_CYC;
    reg clk = 0, rst = 1, clear = 0, acc_en = 0;
    reg [XW-1:0] x_vec = '0;
    reg [31:0]   w_vec = 32'd0;
    wire [127:0] y_fold;
    reg [XMEMW-1:0] x_mem [0:511];
    reg [127:0]     w_mem_full [0:511];
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .x_vec(x_vec), .w_vec(w_vec), .y_fold(y_fold));
    reg [127:0] running_hash = 128'd0;
    always #2500 clk = ~clk;
    integer cyc;
    initial begin
        $readmemh(`X_HEX, x_mem);
        $readmemh(`W_HEX, w_mem_full);
        $dumpfile("mode1_complex.vcd");
        $dumpvars(0, dut);
        repeat (4) @(negedge clk);
        rst = 0;
        for (cyc = 0; cyc < 512; cyc = cyc + 1) begin
            @(negedge clk);
            acc_en = 1;
            clear = ((cyc & (PERIOD_CYC - 1)) == 0);
            x_vec = x_mem[cyc][XW-1:0];
            w_vec = w_mem_full[cyc][31:0];
            if ((cyc & (PERIOD_CYC - 1)) == (PERIOD_CYC - 1)) begin
                @(posedge clk);
                #1;
                running_hash = {running_hash[126:0], running_hash[127]} ^ y_fold;
            end
        end
        @(negedge clk);
        acc_en = 0;
        clear = 0;
        repeat (4) @(negedge clk);
        running_hash = running_hash ^ y_fold;
        $display("FINAL_HASH %h", running_hash);
        $finish;
    end
endmodule
EOF

# SDF-annotated testbench (1ns/1ps matching OpenROAD SDF TIMESCALE 1ns)
cat > /work/tb_sdf.sv <<'EOF'
`timescale 1ns/1ps
module tb_r3_pe;
    localparam int XW = `XW;
    localparam int XMEMW = `XMEMW;
    localparam int PERIOD_CYC = `PERIOD_CYC;
    reg clk = 0, rst = 1, clear = 0, acc_en = 0;
    reg [XW-1:0] x_vec = '0;
    reg [31:0]   w_vec = 32'd0;
    wire [127:0] y_fold;
    reg [XMEMW-1:0] x_mem [0:511];
    reg [127:0]     w_mem_full [0:511];
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .x_vec(x_vec), .w_vec(w_vec), .y_fold(y_fold));
    reg [127:0] running_hash = 128'd0;
    always #2.5 clk = ~clk;
    integer cyc;
    initial begin
        $sdf_annotate("route.sdf", dut, , "sdf_annot.log", "TYPICAL");
        $readmemh(`X_HEX, x_mem);
        $readmemh(`W_HEX, w_mem_full);
        $dumpfile("mode1_sdf.vcd");
        $dumpvars(0, dut);
        repeat (4) @(negedge clk);
        rst = 0;
        for (cyc = 0; cyc < 512; cyc = cyc + 1) begin
            @(negedge clk);
            acc_en = 1;
            clear = ((cyc & (PERIOD_CYC - 1)) == 0);
            x_vec = x_mem[cyc][XW-1:0];
            w_vec = w_mem_full[cyc][31:0];
            if ((cyc & (PERIOD_CYC - 1)) == (PERIOD_CYC - 1)) begin
                @(posedge clk);
                #2.0;
                running_hash = {running_hash[126:0], running_hash[127]} ^ y_fold;
            end
        end
        @(negedge clk);
        acc_en = 0;
        clear = 0;
        repeat (4) @(negedge clk);
        running_hash = running_hash ^ y_fold;
        $display("FINAL_HASH %h", running_hash);
        $finish;
    end
endmodule
EOF

cat > /work/run_sdf_export.tcl <<'EOF'
read_lef /p/NangateOpenCellLibrary.tech.lef
read_lef /p/NangateOpenCellLibrary.macro.mod.lef
read_liberty /p/cells.lib
read_db route.odb
read_spef route.spef
create_clock -name clk -period $::env(PERIOD_NS) [get_ports clk]
set_propagated_clock [all_clocks]
write_sdf -divider / -include_typ route.sdf
EOF

cat > /work/run_sdf_power.tcl <<'EOF'
read_lef /p/NangateOpenCellLibrary.tech.lef
read_lef /p/NangateOpenCellLibrary.macro.mod.lef
read_liberty /p/cells.lib
read_db route.odb
read_spef route.spef
create_clock -name clk -period $::env(PERIOD_NS) [get_ports clk]
set_propagated_clock [all_clocks]
read_vcd -scope tb_r3_pe/dut mode1_sdf.vcd
report_activity_annotation -report_unannotated
report_power -digits 6
EOF

run_one() {
    local name="$1" xw="$2" xmemw="$3" pcyc="$4" opt="$5" mul_guard="$6" x_hex="$7" w_hex="$8"
    local d="/work/rt_${name}"
    mkdir -p "$d"
    cd "$d"

    # 1. RTL verification vs Python golden model
    iverilog -g2012 -DDUT="$name" -DXW="$xw" -DXMEMW="$xmemw" -DPERIOD_CYC="$pcyc" \
        -DX_HEX="\"$x_hex\"" -DW_HEX="\"$w_hex\"" \
        -o rtl_sim /repo/experiments/log8_narrow_and_tree/tiles.sv /work/tb_zd.sv 2>rtl_iverilog.err
    local rtl_hash exp_hash
    rtl_hash=$(vvp rtl_sim | grep '^FINAL_HASH' | tail -1)
    exp_hash=$(cat "/work/vec/${name}.hash")
    if [[ "$rtl_hash" != "$exp_hash" ]]; then
        echo "FAIL_MODEL_PARITY $name rtl='$rtl_hash' exp='$exp_hash'" >&2
        return 1
    fi

    # 2. Yosys synthesis + ABC mapping (identical to run_r2_4way_pnr.sh)
    if [[ ! -f mapped.v ]]; then
        yosys -p "
read_liberty -lib /p/cells.lib
read_verilog -sv /repo/experiments/log8_narrow_and_tree/tiles.sv
hierarchy -check -top $name
proc; flatten; opt; check -assert
$mul_guard
synth -top $name -noabc $opt
dfflibmap -liberty /p/cells.lib
abc -liberty /p/cells.lib -constr /work/loads -D 5000
clean; flatten; clean
$mul_guard
hilomap -hicell LOGIC1_X1 Z -locell LOGIC0_X1 Z
stat -liberty /p/cells.lib
write_verilog -noattr mapped.v
" > map.log 2>&1
    fi

    local map_area die_um
    map_area=$(grep 'Chip area for' map.log | tail -1 | grep -o '[0-9.]*$')
    die_um=$(python3 -c "import math; print(int(math.ceil((float('$map_area')/0.44)**0.5/4)*4 + 12))")
    python3 -c 'import re;print(re.sub(r"^  (wire|output|input) signed ",r"  \1 ",open("mapped.v").read(),flags=re.M))' > structural.v

    # 3. OpenROAD full physical P&R + OpenRCX SPEF extraction
    if [[ ! -f route.odb ]]; then
        STAGE=pnr TOP="$name" DIE_UM="$die_um" PERIOD_NS="$PERIOD_NS" \
            openroad -no_init -threads 3 -exit /repo/hardware/r3_complex_pe/pnr.tcl > pnr.log 2>&1
    fi

    # 4. Zero-delay post-route gate sim + OpenROAD report_power
    iverilog -g2012 -DDUT="$name" -DXW="$xw" -DXMEMW="$xmemw" -DPERIOD_CYC="$pcyc" \
        -DX_HEX="\"$x_hex\"" -DW_HEX="\"$w_hex\"" \
        -o gl_sim /work/cells.v gates.v /work/tb_zd.sv 2>gl_iverilog.err
    local gl_hash
    gl_hash=$(vvp gl_sim | grep '^FINAL_HASH' | tail -1)
    STAGE=power_mode1 TOP="$name" DIE_UM="$die_um" PERIOD_NS="$PERIOD_NS" \
        openroad -no_init -threads 2 -exit /repo/hardware/r3_complex_pe/pnr.tcl > power.log 2>&1

    # 5. Extracted-parasitic SDF export + SDF gate sim + SDF glitch power
    openroad -no_init -threads 2 -exit /work/run_sdf_export.tcl > sdf_export.log 2>&1
    iverilog -g2012 -gspecify -ginterconnect -Ttyp -DDUT="$name" -DXW="$xw" -DXMEMW="$xmemw" -DPERIOD_CYC="$pcyc" \
        -DX_HEX="\"$x_hex\"" -DW_HEX="\"$w_hex\"" \
        -o gl_sdf_sim /work/cells_specify.v gates.v /work/tb_sdf.sv 2>sdf_iverilog.err
    local sdf_hash
    sdf_hash=$(vvp gl_sdf_sim | grep '^FINAL_HASH' | tail -1)
    openroad -no_init -threads 2 -exit /work/run_sdf_power.tcl > power_sdf.log 2>&1

    # 6. Collect structured per-tile metrics JSON
    python3 - "$name" "$rtl_hash" "$gl_hash" "$sdf_hash" "$exp_hash" "$map_area" "$die_um" "$PERIOD_NS" <<'PY'
import hashlib, json, re, sys
from pathlib import Path

name, rtl_h, gl_h, sdf_h, exp_h, map_area, die_um, period_ns = sys.argv[1:9]
period_ns = float(period_ns)
pnr = Path("pnr.log").read_text()
pwr_zd = Path("power.log").read_text()
pwr_sdf = Path("power_sdf.log").read_text()
map_txt = Path("map.log").read_text()
drc_txt = Path("drc.rpt").read_text() if Path("drc.rpt").exists() else ""
ant_txt = Path("antenna.rpt").read_text() if Path("antenna.rpt").exists() else ""

area = float(re.findall(r"Design area ([0-9.]+)", pnr)[-1])
fmax_matches = re.findall(r"fmax = ([0-9.]+)", pnr)
fmax_reg = float(fmax_matches[0]) if len(fmax_matches) >= 1 else 0.0
fmax_ports = float(fmax_matches[-1]) if fmax_matches else 0.0
drc = len(re.findall(r"^violation", drc_txt, re.M))
ant = len(re.findall(r"^\[ERROR|^violation", ant_txt, re.M | re.I))

def parse_pwr(txt: str):
    total_w = float(re.findall(r"^Total\s+\S+\s+\S+\s+\S+\s+(\S+)", txt, re.M)[-1])
    groups = {}
    for g in ("Sequential", "Combinational", "Clock", "Total"):
        m = re.findall(r"^" + g + r"\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)", txt, re.M)
        if m:
            groups[g] = [float(x) * 1e3 for x in m[-1]]  # mW: [int, sw, leak, tot]
    ann_m = re.findall(r"Annotated (\d+) pin activities", txt)
    unann_m = re.findall(r"(\d+) unannotated", txt, re.I)
    return {
        "total_mw": total_w * 1e3,
        "pj_per_mac": total_w * 1e12 / (16.0 * (1e9 / period_ns)),
        "groups_mw": groups,
        "annotated_pins": int(ann_m[-1]) if ann_m else 0,
        "unannotated_pins": int(unann_m[-1]) if unann_m else 0,
    }

zd = parse_pwr(pwr_zd)
sdf = parse_pwr(pwr_sdf)

# Count flip-flops from map.log (DFF*)
dff_count = sum(int(m) for m in re.findall(r"DFF\w*\s+(\d+)", map_txt))
# Also count DFF instances in gates.v
gates_txt = Path("gates.v").read_text()
dff_routed = len(re.findall(r"^\s*DFF\w*\s+", gates_txt, re.M))

rec = {
    "name": name,
    "mapped_area_um2": float(map_area),
    "die_um": int(die_um),
    "area_um2": area,
    "area_per_mac_um2": round(area / 16.0, 2),
    "dff_synth": dff_count,
    "dff_routed": dff_routed,
    "fmax_reg_mhz": fmax_reg,
    "fmax_ports_mhz": fmax_ports,
    "drc": drc,
    "antenna_violations": ant,
    "parity_model_rtl": "EXACT" if rtl_h == exp_h else "MISMATCH",
    "parity_rtl_gl_zd": "EXACT" if rtl_h == gl_h else "MISMATCH",
    "parity_rtl_gl_sdf": "EXACT" if rtl_h == sdf_h else "MISMATCH",
    "hash": rtl_h.split()[-1],
    "zd": zd,
    "sdf": sdf,
    "sdf_glitch_multiplier": round(sdf["pj_per_mac"] / zd["pj_per_mac"], 4),
    "route_odb_sha256_16": hashlib.sha256(Path("route.odb").read_bytes()).hexdigest()[:16],
    "gates_v_sha256_16": hashlib.sha256(gates_txt.encode()).hexdigest()[:16],
}
Path(f"/work/metrics_{name}.json").write_text(json.dumps(rec, indent=2) + "\n")
print(
    f"{name:28s} | area={area:7.0f} um2 | ff={dff_routed:4d} | fmax={fmax_ports:6.2f} MHz | "
    f"ZD={zd['pj_per_mac']:.4f} | SDF={sdf['pj_per_mac']:.4f} ({rec['sdf_glitch_multiplier']:.2f}x) | "
    f"drc={drc} | {rec['parity_rtl_gl_zd']}/{rec['parity_rtl_gl_sdf']} | unann={zd['unannotated_pins']}/{sdf['unannotated_pins']}"
)
PY
}

echo "=== Items 13 & 14: 15-Tile Post-Route 45nm Nangate45 P&R + SDF Glitch Power @ 200 MHz ==="

# Batch 1: Core Item 13 (Log8 & INT8 32b vs 29b)
run_one tile16_r2_log8_acc32      32  128 32 ""       "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8_16.hex /work/vec/w_log8_16.hex &
run_one tile16_r2_log8_acc29      32  128 32 ""       "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8_16.hex /work/vec/w_log8_16.hex &
run_one tile16_int8_booth_acc32   32   32 32 "-booth" ""                                     /work/vec/x_int8_4.hex  /work/vec/w_int8_16.hex &
run_one tile16_int8_booth_acc29   32   32 32 "-booth" ""                                     /work/vec/x_int8_4.hex  /work/vec/w_int8_16.hex &
wait

# Batch 2: Core Item 13 FP8 (32b vs 31b exact vs 29b Q14-aligned) + Log8 Cap32
run_one tile16_fp8_e4m3_acc32     32   32 32 ""       ""                                     /work/vec/x_fp8_4.hex   /work/vec/w_fp8_16.hex  &
run_one tile16_fp8_e4m3_acc31     32   32 32 ""       ""                                     /work/vec/x_fp8_4.hex   /work/vec/w_fp8_16.hex  &
run_one tile16_fp8_e4m3_q14_acc29 32   32 32 ""       ""                                     /work/vec/x_fp8_4.hex   /work/vec/w_fp8_16.hex  &
run_one tile16_r2_log8_cap32      32  128 32 ""       "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8_16.hex /work/vec/w_log8_16.hex &
wait

# Batch 3: Capture registers (Log8 Cap29, INT8 Cap32/29) + Item 14 K=2 32b
run_one tile16_r2_log8_cap29      32  128 32 ""       "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8_16.hex /work/vec/w_log8_16.hex &
run_one tile16_int8_booth_cap32   32   32 32 "-booth" ""                                     /work/vec/x_int8_4.hex  /work/vec/w_int8_16.hex &
run_one tile16_int8_booth_cap29   32   32 32 "-booth" ""                                     /work/vec/x_int8_4.hex  /work/vec/w_int8_16.hex &
run_one tile16_r2_log8_k2_acc32   64  128 16 ""       "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8_16.hex /work/vec/w_log8_16.hex &
wait

# Batch 4: Item 14 K=2 29b and K=4 (32b & 29b)
run_one tile16_r2_log8_k2_acc29   64  128 16 ""       "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8_16.hex /work/vec/w_log8_16.hex &
run_one tile16_r2_log8_k4_acc32  128  128  8 ""       "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8_16.hex /work/vec/w_log8_16.hex &
run_one tile16_r2_log8_k4_acc29  128  128  8 ""       "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8_16.hex /work/vec/w_log8_16.hex &
wait

echo "=== ALL 15 TILES COMPLETE ==="

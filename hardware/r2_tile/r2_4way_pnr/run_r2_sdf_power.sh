#!/usr/bin/env bash
# Signoff-grade Extracted-Parasitic SDF Glitch Power on all 8 Audited Shot 2 v2 45nm Tiles ($0 local).
# Uses OpenROAD write_sdf from each tile's routed route.odb + extracted route.spef,
# back-annotated onto Nangate45 cells with specify IOPATH blocks in iverilog -gspecify,
# then re-measures OpenROAD report_power on the exact SDF glitch VCD!
set -euo pipefail

WORK="${WORK:-/dev/shm/r2-4way-pnr-v2}"
PERIOD_NS="${PERIOD_NS:-5.0}"

if [[ ! -v R2_SDF_CONTAINER ]]; then
    docker run --rm --network none -u "$(id -u):$(id -g)" \
        -e R2_SDF_CONTAINER=1 \
        -e PERIOD_NS="$PERIOD_NS" \
        -v "$PWD:/repo:ro" \
        -v "$(realpath "$WORK"):/work" \
        -w /work \
        -v "${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}:/p:ro" \
        --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 \
        /repo/hardware/r2_tile/r2_4way_pnr/run_r2_sdf_power.sh "$@"
    exit 0
fi

cd /work

# 1. Build Nangate45 cells_specify.v with real Verilog `specify` IOPATH hooks matching OpenROAD SDF
python3 - <<'PY'
import re
from pathlib import Path

txt = Path("/work/cells.v").read_text()
# Parse each module in Yosys-generated cells.v and add specify IOPATHs for every (input -> output)
# and posedge CK -> Q/QN on flip-flops so $sdf_annotate back-annotates ALL cell delays!
mods = re.split(r"(?=^module\s+)", txt, flags=re.M)
out = ["`timescale 1ns/1ps\n"]
for m in mods:
    if not m.strip():
        continue
    hdr = re.search(r"^module\s+(\w+)\s*\(([^)]*)\);", m, flags=re.M)
    if not hdr:
        out.append(m)
        continue
    name = hdr.group(1)
    ins = re.findall(r"^\s*input\s+(?:\[[^\]]+\]\s+)?(\w+)\s*;", m, flags=re.M)
    outs = re.findall(r"^\s*output\s+(?:\[[^\]]+\]\s+)?(\w+)\s*;", m, flags=re.M)
    spec_lines = []
    if "CK" in ins:
        # Sequential cell (DFF / SDFF / DFFR / DFFS / DFFRS): CK -> Q/QN, RN/SN -> Q/QN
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
print("Built /work/cells_specify.v with specify IOPATH hooks")
PY

# 2. Build SDF-annotated testbench (1ns/1ps timescale matching OpenROAD TIMESCALE 1ns!)
cat > /work/tb_tile16_sdf.sv <<'EOF'
`timescale 1ns/1ps
module tb_r3_pe;
    localparam int WW = `WW;
    reg clk = 0, rst = 1, clear = 0, acc_en = 0;
    reg [31:0] x_vec = 32'd0;
    reg [WW-1:0] w_vec = '0;
    wire [127:0] y_fold;
    reg [31:0] x_mem [0:511];
    reg [127:0] w_mem_full [0:511];
`ifdef HAS_W4MODE
    reg w4_mode = `W4MODE_VAL;
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .w4_mode(w4_mode), .x_vec(x_vec), .w_vec(w_vec), .y_fold(y_fold));
`else
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .x_vec(x_vec), .w_vec(w_vec), .y_fold(y_fold));
`endif
    reg [127:0] running_hash = 128'd0;
    always #2.5 clk = ~clk;  // 5.0 ns period (200 MHz)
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
            clear = ((cyc & 31) == 0);
            x_vec = x_mem[cyc];
            w_vec = w_mem_full[cyc][WW-1:0];
            if ((cyc & 31) == 31) begin
                @(posedge clk);
                #2.0; // Sample cleanly mid-cycle after worst-case ~2.5ns delay!
                running_hash = {running_hash[126:0], running_hash[127]} ^ y_fold;
            end
        end
        @(negedge clk);
        acc_en = 0;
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
report_power
EOF

run_one_sdf() {
    local name="$1" top="$2" ww="$3" x_hex="$4" w_hex="$5" extra_def="$6"
    local d="/work/rt_${name}"
    cd "$d"

    # A. Export exact extracted-parasitic SDF from route.odb + route.spef
    openroad -no_init -threads 2 -exit /work/run_sdf_export.tcl > sdf_export.log 2>&1

    # B. Run SDF-annotated gate-level sim (real extracted cell + wire INTERCONNECT delays -> real glitches in VCD!)
    iverilog -g2012 -gspecify -ginterconnect -Ttyp -DDUT="$top" -DWW="$ww" -DX_HEX="\"$x_hex\"" -DW_HEX="\"$w_hex\"" $extra_def \
        -o gl_sdf_sim /work/cells_specify.v gates.v /work/tb_tile16_sdf.sv 2>sdf_iverilog.err
    local rtl_hash sdf_hash
    rtl_hash=$(vvp rtl_sim | grep '^FINAL_HASH' | tail -1)
    sdf_hash=$(vvp gl_sdf_sim | grep '^FINAL_HASH' | tail -1)

    # C. Measure OpenROAD report_power on the exact SDF glitch VCD
    openroad -no_init -threads 2 -exit /work/run_sdf_power.tcl > power_sdf.log 2>&1

    local parity="MISMATCH"
    [[ "$rtl_hash" == "$sdf_hash" ]] && parity="EXACT"
    local pwr_zd pwr_sdf pj_zd pj_sdf mult ann warns
    pwr_zd=$(python3 -c "import re; s=open('power.log').read(); m=re.findall(r'^Total\s+\S+\s+\S+\s+\S+\s+(\S+)', s, re.M); print(m[-1])")
    pwr_sdf=$(python3 -c "import re; s=open('power_sdf.log').read(); m=re.findall(r'^Total\s+\S+\s+\S+\s+\S+\s+(\S+)', s, re.M); print(m[-1])")
    pj_zd=$(python3 -c "print(f'{float(\"$pwr_zd\")*1e12/(16.0*(1e9/float(\"$PERIOD_NS\"))):.4f}')")
    pj_sdf=$(python3 -c "print(f'{float(\"$pwr_sdf\")*1e12/(16.0*(1e9/float(\"$PERIOD_NS\"))):.4f}')")
    mult=$(python3 -c "print(f'{float(\"$pwr_sdf\")/float(\"$pwr_zd\"):.2f}x')")
    ann=$(grep -o 'Annotated [0-9]* pin activities' power_sdf.log | tail -1 || echo "ANNOTATION_MISSING")
    warns=$(grep -ci 'warning\|error' sdf_annot.log 2>/dev/null || echo 0)

    printf "%-24s | ZD=%6s pJ | SDF=%6s pJ (%5s) | %s | %s | sdf_warns=%s\n" \
        "$name" "$pj_zd" "$pj_sdf" "$mult" "$parity" "$ann" "$warns" \
        | tee /work/sdf_summary_"$name".txt
}

echo "=== Signoff-Grade Extracted-Parasitic SDF Glitch Power (All 8 Shot 2 v2 Tiles @ 200 MHz) ==="
run_one_sdf tile16_r2_log8         tile16_r2_log8             32 /work/vec/x_log8.hex /work/vec/w_log8.hex           "" &
run_one_sdf tile16_r2_dual_m8      tile16_r2_dual_log8_log4   32 /work/vec/x_log8.hex /work/vec/w_log8.hex           "-DHAS_W4MODE -DW4MODE_VAL=1'b0" &
run_one_sdf tile16_r2_dual_m4      tile16_r2_dual_log8_log4   32 /work/vec/x_log8.hex /work/vec/w_log4_in8.hex       "-DHAS_W4MODE -DW4MODE_VAL=1'b1" &
run_one_sdf tile16_r2_log4_opt     tile16_r2_log4_opt         16 /work/vec/x_log8.hex /work/vec/w_log4_4b.hex        "" &
wait
run_one_sdf tile16_r2_log4_step4   tile16_r2_log4_step4       16 /work/vec/x_log8.hex /work/vec/w_log4_step4_4b.hex  "" &
run_one_sdf tile16_int8_booth      tile16_int8_booth          32 /work/vec/x_int8.hex /work/vec/w_int8.hex           "" &
run_one_sdf tile16_fp8_e4m3        tile16_fp8_e4m3            32 /work/vec/x_fp8.hex  /work/vec/w_fp8.hex            "" &
run_one_sdf tile16_w4int4_a8int8   tile16_w4int4_a8int8_booth 16 /work/vec/x_int8.hex /work/vec/w_int4_4b.hex        "" &
wait
echo "=== ALL 8 SDF GLITCH POWER RUNS COMPLETE ==="

# build_vu47p_vivado.tcl -- Turnkey Xilinx Vivado Batch Build for AWS EC2 F2 VU47P
# Usage:
#   vivado -mode batch -source hardware/eml_fpga/aws_f2/build_vu47p_vivado.tcl \
#          -tclargs [N_LANES] [OUT_DIR] [AWS_SHELL_FLAG] [ARCH_TARGET]
#   ARCH_TARGET: "axi_neon" (default), "ensemble_champion", or "claude_lns"
#
# Hard Invariants:
#   1. Fails with exit code 1 if ANY DSP48E2 primitive is inferred (DSP48E2 > 0).
#   2. Fails with exit code 1 if core_clk is missing or WNS SLACK is empty.

set part_name "xcvu47p-fsvh2892-2L-e"
set n_lanes   [expr {$argc > 0 ? [lindex $argv 0] : 16}]
set out_dir   [expr {$argc > 1 ? [lindex $argv 1] : "hardware/eml_fpga/aws_f2/vivado_out"}]
set aws_shell [expr {$argc > 2 ? [lindex $argv 2] : "0"}]
set arch_tgt  [expr {$argc > 3 ? [lindex $argv 3] : "axi_neon"}]

file mkdir $out_dir
set_part $part_name

if {$arch_tgt eq "ensemble_champion"} {
    set top_mod  "ARCH_ENSEMBLE_BARREL_SIMD_EML"
    set clk_port "clk"
    set rst_port "reset"
    puts "=== \[1/6\] Reading Ensemble Champion RTL for $top_mod (N_LANES=$n_lanes, part=$part_name) ==="
    read_verilog hardware/eml_fpga/ensemble_champion/cell.v
    read_verilog hardware/eml_fpga/ensemble_champion/top.v

    puts "=== \[2/6\] Running synth_design (-directive PerformanceOptimized -max_dsp 0) ==="
    synth_design \
        -top $top_mod \
        -part $part_name \
        -mode out_of_context \
        -directive PerformanceOptimized \
        -max_dsp 0 \
        -generic N_LANES=$n_lanes
} elseif {$arch_tgt eq "claude_lns"} {
    set top_mod  "eml_lns_top"
    set clk_port "clk"
    set rst_port "rst_i"
    puts "=== \[1/6\] Reading Claude Signed-LNS RTL for $top_mod (part=$part_name) ==="
    read_verilog hardware/eml_fpga/arch_claude_lns/top.v

    puts "=== \[2/6\] Running synth_design (-directive PerformanceOptimized -max_dsp 0) ==="
    synth_design \
        -top $top_mod \
        -part $part_name \
        -mode out_of_context \
        -directive PerformanceOptimized \
        -max_dsp 0
} else {
    set top_mod  "eml_f2_axi_wrapper"
    set clk_port "aclk"
    set rst_port "aresetn"
    puts "=== \[1/6\] Reading AXI-Neon RTL for $top_mod (N_LANES=$n_lanes, part=$part_name) ==="
    read_verilog hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v
    read_verilog hardware/eml_fpga/aws_f2/eml_f2_axi_wrapper.v

    puts "=== \[2/6\] Running synth_design (-directive PerformanceOptimized -max_dsp 0) ==="
    synth_design \
        -top $top_mod \
        -part $part_name \
        -mode out_of_context \
        -directive PerformanceOptimized \
        -max_dsp 0 \
        -generic N_LANES=$n_lanes \
        -generic PROG_DEPTH=32768 \
        -generic PC_BITS=15
}

# Apply post-synth timing, SLR0 floorplan, and reset switching constraints directly on live netlist
puts "=== Applying 250.0 MHz (4.000 ns) core_clk and SLR0 Floorplan Constraints ==="
create_clock -period 4.000 -name core_clk [get_ports $clk_port]
set_clock_uncertainty 0.150 [get_clocks core_clk]
if {[llength [get_clocks -quiet core_clk]] != 1} {
    puts "ERROR: Failed to create core_clk on port $clk_port!"
    exit 1
}
if {[llength [get_ports -quiet $rst_port]] > 0} {
    set_false_path -from [get_ports $rst_port]
    if {$rst_port eq "aresetn"} {
        set_switching_activity -static_probability 0.999 -toggle_rate 0.0 [get_ports $rst_port]
    } else {
        set_switching_activity -static_probability 0.001 -toggle_rate 0.0 [get_ports $rst_port]
    }
}
create_pblock pblock_eml_slr0
add_cells_to_pblock [get_pblocks pblock_eml_slr0] [get_cells -quiet *]
resize_pblock [get_pblocks pblock_eml_slr0] -add {SLR0:SLR0}

# Hard invariant check 1: DSP48E2 count MUST be exactly 0
set dsp_cells [get_cells -quiet -hier -filter {PRIMITIVE_TYPE =~ MULT.dsp.* || PRIMITIVE_TYPE =~ ARITHMETIC.DSP.* || REF_NAME =~ DSP48*}]
set dsp_count [llength $dsp_cells]
puts "=== HARD INVARIANT CHECK: DSP48E2 count = $dsp_count ==="
if {$dsp_count > 0} {
    puts "ERROR: Hard invariant violated - DSP48E2 count ($dsp_count) > 0!"
    exit 1
}

puts "=== \[3/6\] Running Timing-Driven opt_design, place_design, phys_opt_design, route_design ==="
opt_design
place_design
phys_opt_design
route_design

puts "=== \[4/6\] Writing Checkpoint and Reports ==="
write_checkpoint -force "$out_dir/eml_vu47p_routed.dcp"
report_utilization -hierarchical -file "$out_dir/vu47p_utilization.rpt"
report_timing_summary -delay_type min_max -max_paths 10 -file "$out_dir/vu47p_timing_summary.rpt"
report_power -file "$out_dir/vu47p_power.rpt"

puts "=== \[5/6\] Extracting Post-Route WNS, Fmax, Utilization, and Power JSON ==="
set wns_paths [get_timing_paths -quiet -max_paths 1 -nworst 1 -setup]
if {[llength $wns_paths] == 0} {
    puts "ERROR: 0 setup timing paths found!"
    exit 1
}
set worst_path [lindex $wns_paths 0]
set wns_ns [get_property SLACK $worst_path]
if {$wns_ns eq ""} {
    puts "ERROR: Empty SLACK on worst_path ($worst_path)!"
    exit 1
}
set req_ns [get_property REQUIREMENT $worst_path]
if {$req_ns eq "" || $req_ns <= 0.0} {
    set req_ns 4.000
}
set eff_period [expr {$req_ns - $wns_ns}]
set fmax_mhz [expr {1000.0 / $eff_period}]
set sp_start [get_property STARTPOINT_PIN $worst_path]
set sp_end   [get_property ENDPOINT_PIN $worst_path]
set logic_lv [get_property LOGIC_LEVELS $worst_path]

set lut_count    [llength [get_cells -quiet -hier -filter {PRIMITIVE_GROUP == LUT}]]
set ff_count     [llength [get_cells -quiet -hier -filter {PRIMITIVE_GROUP == FLOP_LATCH}]]
set carry8_count [llength [get_cells -quiet -hier -filter {REF_NAME == CARRY8}]]
set ramb18_count [llength [get_cells -quiet -hier -filter {PRIMITIVE_SUBGROUP == RAMB18 || REF_NAME == RAMB18E2}]]
set ramb36_count [llength [get_cells -quiet -hier -filter {PRIMITIVE_SUBGROUP == RAMB36 || REF_NAME == RAMB36E2}]]
set uram_count   [llength [get_cells -quiet -hier -filter {PRIMITIVE_SUBGROUP == URAM || REF_NAME == URAM288}]]

set total_power_w 0.0
set dynamic_power_w 0.0
set static_power_w 0.0
set pf [open "$out_dir/vu47p_power.rpt" r]
while {[gets $pf line] >= 0} {
    if {[regexp {Total On-Chip Power \(W\)\s*\|\s*([0-9\.]+)} $line _ pval]} {
        set total_power_w $pval
    }
    if {[regexp {Dynamic \(W\)\s*\|\s*([0-9\.]+)} $line _ dval]} {
        set dynamic_power_w $dval
    }
    if {[regexp {Device Static \(W\)\s*\|\s*([0-9\.]+)} $line _ sval]} {
        set static_power_w $sval
    }
}
close $pf

set jf [open "$out_dir/vu47p_postroute_metrics.json" w]
puts $jf "\{"
puts $jf "  \"arch_target\": \"$arch_tgt\","
puts $jf "  \"part\": \"$part_name\","
puts $jf "  \"top\": \"$top_mod\","
puts $jf "  \"n_lanes\": $n_lanes,"
puts $jf "  \"target_clock_mhz\": 250.0,"
puts $jf "  \"target_period_ns\": $req_ns,"
puts $jf "  \"wns_ns\": $wns_ns,"
puts $jf "  \"effective_period_ns\": [format %.4f $eff_period],"
puts $jf "  \"vu47p_routed_fmax_mhz\": [format %.3f $fmax_mhz],"
puts $jf "  \"critical_path_start\": \"$sp_start\","
puts $jf "  \"critical_path_end\": \"$sp_end\","
puts $jf "  \"critical_path_logic_levels\": $logic_lv,"
puts $jf "  \"dsp48e2_count\": $dsp_count,"
puts $jf "  \"lut_count\": $lut_count,"
puts $jf "  \"ff_count\": $ff_count,"
puts $jf "  \"carry8_count\": $carry8_count,"
puts $jf "  \"ramb18_count\": $ramb18_count,"
puts $jf "  \"ramb36_count\": $ramb36_count,"
puts $jf "  \"equiv_ramb18_count\": [expr {$ramb18_count + 2 * $ramb36_count}],"
puts $jf "  \"uram288_count\": $uram_count,"
puts $jf "  \"total_on_chip_power_w\": $total_power_w,"
puts $jf "  \"dynamic_power_w\": $dynamic_power_w,"
puts $jf "  \"device_static_power_w\": $static_power_w"
puts $jf "\}"
close $jf
puts "Wrote $out_dir/vu47p_postroute_metrics.json (arch=$arch_tgt, Fmax=[format %.2f $fmax_mhz] MHz, WNS=${wns_ns} ns, DSP48E2=$dsp_count, DynPower=${dynamic_power_w} W, TotalPower=${total_power_w} W)"

if {$aws_shell eq "1" || $aws_shell eq "--aws-shell"} {
    if {[info exists env(HDK_DIR)] && [file isdirectory $env(HDK_DIR)]} {
        file copy -force "$out_dir/eml_vu47p_routed.dcp" "$out_dir/cl_eml_vu47p.dcp"
    }
}
exit 0

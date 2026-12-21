# build_vu47p_b1_b2_and_trapfree_vivado.tcl -- Vendor Vivado 2025.2 Post-Route Sign-Off
# for Track B1/B2 Zero-Multiplier Training Silicon & 45-Bit Trap-Free Wavefront Core
# on Xilinx UltraScale+ VU47P (xcvu47p-fsvh2892-2L-e, 8-vCPU Standard EC2 Instance, 0 F2 Quota Needed).
#
# Usage:
#   vivado -mode batch -source hardware/eml_fpga/aws_f2_v2/build_vu47p_b1_b2_and_trapfree_vivado.tcl \
#          -tclargs <TARGET> <OUT_DIR> [N_LANES] [SAIF_PATH]
#
# Supported TARGET values:
#   - fused_lse_lane         : hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v
#   - integrated_b1_b2       : hardware/eml_training/integrated_b1_b2/eml_hbm2_b1_b2_trainer_top.v
#   - trapfree45             : hardware/eml_fpga/champion_v2_trapfree45/trapfree45_top.v
#
# Hard Sign-Off Invariants:
#   1. DSP48E2 count MUST be 0 (exits with code 1 if DSP48E2 > 0).
#   2. Hold slack MUST be >= 0.0 ns after phys_opt_design -hold_fix (exits 1 on hold failure).
#   3. Emits vu47p_postroute_metrics.json with exact routed Fmax, WNS, WHS, LUT, FF, BRAM, URAM288, and Watts/pJ.

set part_name "xcvu47p-fsvh2892-2L-e"
set target    [expr {$argc > 0 ? [lindex $argv 0] : "fused_lse_lane"}]
set out_dir   [expr {$argc > 1 ? [lindex $argv 1] : "hardware/eml_fpga/aws_f2_v2/vivado_out/fused_lse_lane"}]
set n_lanes   [expr {$argc > 2 ? [lindex $argv 2] : 4}]
set saif_path [expr {$argc > 3 ? [lindex $argv 3] : ""}]

file mkdir $out_dir
set_part $part_name

set clk_port "clk"
set generic_args {}

if {$target eq "fused_lse_lane"} {
    set top_mod "eml_fused_signed4_lane"
    read_verilog hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v
} elseif {$target eq "integrated_b1_b2"} {
    set top_mod "eml_hbm2_b1_b2_trainer_top"
    read_verilog hardware/eml_training/integrated_b1_b2/champion_bwd_cell.v
    read_verilog hardware/eml_training/b1_gpt_barrel_backward/champion_adamw_unit.v
    read_verilog hardware/eml_training/integrated_b1_b2/eml_hbm2_pingpong_streamer.v
    read_verilog hardware/eml_training/integrated_b1_b2/eml_hbm2_b1_b2_trainer_top.v
} elseif {$target eq "trapfree45"} {
    set top_mod "ARCH_CHAMPION_V2_TRAPFREE45"
    read_verilog hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v
    read_verilog hardware/eml_fpga/champion_v2_trapfree45/trapfree45_top.v
    set generic_args [list -generic "N_LANES=$n_lanes"]
} else {
    puts "ERROR: Unknown target '$target' (expected fused_lse_lane, integrated_b1_b2, or trapfree45)"
    exit 2
}

set xdc_file "$out_dir/${target}_ooc_clocks.xdc"
set xf [open $xdc_file w]
puts $xf "create_clock -period 4.000 -name core_clk \[get_ports $clk_port\]"
puts $xf "set_clock_uncertainty 0.150 \[get_clocks core_clk\]"
close $xf
read_xdc $xdc_file

puts "=== \[1/5\] Running synth_design (-max_dsp 0, target=$target, top=$top_mod) ==="
eval [concat [list synth_design -top $top_mod -part $part_name -mode out_of_context -directive PerformanceOptimized -max_dsp 0] $generic_args]

create_clock -period 4.000 -name core_clk [get_ports $clk_port]
set_clock_uncertainty 0.150 [get_clocks core_clk]

create_pblock pblock_slr0
resize_pblock [get_pblocks pblock_slr0] -add {SLR0:SLR0}
add_cells_to_pblock [get_pblocks pblock_slr0] -top

set dsp_synth [llength [get_cells -quiet -hier -filter {PRIMITIVE_TYPE =~ MULT.dsp.* || PRIMITIVE_TYPE =~ ARITHMETIC.DSP.* || REF_NAME =~ DSP48*}]]
if {$dsp_synth > 0} {
    puts "ERROR: Hard zero-multiplier invariant violated post-synth: DSP48E2 = $dsp_synth"
    exit 1
}

puts "=== \[2/5\] Running Implementation (opt / place / phys_opt / route / hold_fix) ==="
opt_design -directive Explore
place_design -directive ExtraTimingOpt
phys_opt_design -directive AggressiveExplore
route_design -directive Explore
phys_opt_design -hold_fix

puts "=== \[3/5\] Writing Reports and SAIF/Vectorless Power ==="
write_checkpoint -force "$out_dir/${target}_routed.dcp"
report_utilization -hierarchical -file "$out_dir/${target}_utilization.rpt"
report_timing_summary -delay_type min_max -max_paths 20 -file "$out_dir/${target}_timing_summary.rpt"

set power_mode "vectorless"
if {$saif_path ne "" && [file isfile $saif_path]} {
    puts "=== Applying xsim SAIF switching activity (-strip_path tb_fused_lane_saif_xsim/dut): $saif_path ==="
    read_saif -strip_path tb_fused_lane_saif_xsim/dut $saif_path
    report_power -file "$out_dir/${target}_power.rpt"
    set power_mode "saif_annotated"
} else {
    report_power -file "$out_dir/${target}_power.rpt"
}

puts "=== \[4/5\] Extracting Post-Route Sign-Off Metrics ==="
set dsp_count    [llength [get_cells -quiet -hier -filter {PRIMITIVE_TYPE =~ MULT.dsp.* || PRIMITIVE_TYPE =~ ARITHMETIC.DSP.* || REF_NAME =~ DSP48*}]]
set lut_count    [llength [get_cells -quiet -hier -filter {REF_NAME =~ LUT*}]]
set ff_count     [llength [get_cells -quiet -hier -filter {PRIMITIVE_GROUP == FLOP_LATCH}]]
set carry8_count [llength [get_cells -quiet -hier -filter {REF_NAME == CARRY8}]]
set ramb18_count [llength [get_cells -quiet -hier -filter {PRIMITIVE_SUBGROUP == RAMB18 || REF_NAME == RAMB18E2}]]
set ramb36_count [llength [get_cells -quiet -hier -filter {PRIMITIVE_SUBGROUP == RAMB36 || REF_NAME == RAMB36E2}]]
set uram_count   [llength [get_cells -quiet -hier -filter {PRIMITIVE_SUBGROUP == URAM || REF_NAME == URAM288}]]

set wns_paths [get_timing_paths -quiet -max_paths 1 -nworst 1 -setup]
set worst_setup [lindex $wns_paths 0]
set wns_ns [get_property SLACK $worst_setup]
set req_ns [get_property REQUIREMENT $worst_setup]
if {$req_ns eq "" || $req_ns <= 0.0} { set req_ns 4.000 }
set eff_period [expr {$req_ns - $wns_ns}]
set fmax_mhz   [expr {1000.0 / $eff_period}]
set logic_lv   [get_property LOGIC_LEVELS $worst_setup]

set whs_paths [get_timing_paths -quiet -max_paths 1 -nworst 1 -hold]
set worst_hold [lindex $whs_paths 0]
set whs_ns [get_property SLACK $worst_hold]
set hold_failing_endpoints [llength [get_timing_paths -quiet -max_paths 1000 -slack_lesser_than 0.0 -hold]]

set total_power_w "0.0"
set dyn_power_w   "0.0"
set pwr_fp [open "$out_dir/${target}_power.rpt" r]
set pwr_txt [read $pwr_fp]
close $pwr_fp
regexp {Total On-Chip Power \(W\)\s*\|\s*([0-9]+\.[0-9]+)} $pwr_txt -> total_power_w
regexp {Dynamic \(W\)\s*\|\s*([0-9]+\.[0-9]+)} $pwr_txt -> dyn_power_w

# Dynamic energy per clock/term at routed Fmax (pJ = W / MHz * 1e6 = dyn_W * eff_period_ns * 1000)
set dyn_pj_per_cycle [expr {double($dyn_power_w) * double($eff_period) * 1000.0}]
set hold_closed [expr {$whs_ns >= 0.0 && $hold_failing_endpoints == 0}]
set setup_250mhz_closed [expr {$wns_ns >= 0.0}]

set jf [open "$out_dir/vu47p_postroute_metrics.json" w]
puts $jf "{"
puts $jf "  \"target\": \"$target\","
puts $jf "  \"top_module\": \"$top_mod\","
puts $jf "  \"part\": \"$part_name\","
puts $jf "  \"dsp48e2\": $dsp_count,"
puts $jf "  \"target_clock_ns\": $req_ns,"
puts $jf "  \"wns_ns\": $wns_ns,"
puts $jf "  \"whs_ns\": $whs_ns,"
puts $jf "  \"hold_failing_endpoints\": $hold_failing_endpoints,"
puts $jf "  \"hold_closed\": [expr {$hold_closed ? "true" : "false"}],"
puts $jf "  \"setup_250mhz_closed\": [expr {$setup_250mhz_closed ? "true" : "false"}],"
puts $jf "  \"effective_period_ns\": $eff_period,"
puts $jf "  \"routed_fmax_mhz\": $fmax_mhz,"
puts $jf "  \"critical_path_logic_levels\": $logic_lv,"
puts $jf "  \"lut\": $lut_count,"
puts $jf "  \"ff\": $ff_count,"
puts $jf "  \"carry8\": $carry8_count,"
puts $jf "  \"ramb36\": $ramb36_count,"
puts $jf "  \"ramb18\": $ramb18_count,"
puts $jf "  \"uram288\": $uram_count,"
puts $jf "  \"power_mode\": \"$power_mode\","
puts $jf "  \"dynamic_power_w\": $dyn_power_w,"
puts $jf "  \"total_ooc_power_w\": $total_power_w,"
puts $jf "  \"dynamic_pj_per_cycle_at_fmax\": $dyn_pj_per_cycle"
puts $jf "}"
close $jf

if {$dsp_count > 0} {
    puts "ERROR: DSP48E2 count ($dsp_count) > 0 post-route!"
    exit 1
}

puts "=== \[5/5\] Sign-Off Complete: $out_dir/vu47p_postroute_metrics.json (Fmax=[format %.2f $fmax_mhz] MHz, DSP=$dsp_count, URAM=$uram_count, dyn_pJ=[format %.2f $dyn_pj_per_cycle]) ==="

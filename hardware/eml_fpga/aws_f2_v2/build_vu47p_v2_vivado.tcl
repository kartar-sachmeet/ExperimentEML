# build_vu47p_v2_vivado.tcl -- Sign-Off Grade Vivado 2025.2 Batch Build for
#                              AWS EC2 F2 VU47P 3-SLR Barrel-SIMD Champion v2
#
# Usage:
#   vivado -mode batch -source hardware/eml_fpga/aws_f2_v2/build_vu47p_v2_vivado.tcl \
#          -tclargs [N_CLUSTERS] [N_LANES] [OUT_DIR] [SAIF_PATH] [AWS_SHELL_FLAG]
#
# Defaults:
#   N_CLUSTERS     = 3 (SLR0, SLR1, SLR2)
#   N_LANES        = 4 per cluster (12 lanes x 16 contexts = 192 streams)
#   OUT_DIR        = hardware/eml_fpga/aws_f2_v2/vivado_out
#   SAIF_PATH      = "" (optional xsim SAIF file for vector-annotated power reporting)
#   AWS_SHELL_FLAG = 0
#
# Hard Sign-Off Invariants (exits with code 1 on ANY violation):
#   1. DSP48E2 count MUST be exactly 0 (DSP48E2 > 0 -> exit 1).
#   2. Setup timing MUST close at 250.0 MHz (WNS < 0.0 -> exit 1).
#   3. Hold timing MUST close with zero failing endpoints
#      (WHS < 0.0 || hold_failing_endpoints > 0 -> exit 1).
#   4. core_clk must exist on port aclk with non-empty setup and hold slack.

set part_name  "xcvu47p-fsvh2892-2L-e"
set n_clusters [expr {$argc > 0 ? [lindex $argv 0] : 3}]
set n_lanes    [expr {$argc > 1 ? [lindex $argv 1] : 4}]
set out_dir    [expr {$argc > 2 ? [lindex $argv 2] : "hardware/eml_fpga/aws_f2_v2/vivado_out"}]
set saif_path  [expr {$argc > 3 ? [lindex $argv 3] : ""}]
set aws_shell  [expr {$argc > 4 ? [lindex $argv 4] : "0"}]

set top_mod  "eml_f2_champion_axi_top"
set clk_port "aclk"
set rst_port "aresetn"

file mkdir $out_dir
set_part $part_name

puts "=== \[1/7\] Reading AWS F2 v2 3-SLR Champion RTL ($top_mod, N_CLUSTERS=$n_clusters, N_LANES=$n_lanes, part=$part_name) ==="
read_verilog hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v
read_verilog hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v

set xdc_file "$out_dir/vu47p_v2_ooc_clocks.xdc"
set xf [open $xdc_file w]
puts $xf "create_clock -period 4.000 -name core_clk \[get_ports $clk_port\]"
puts $xf "set_clock_uncertainty 0.150 \[get_clocks core_clk\]"
close $xf
read_xdc $xdc_file

puts "=== \[2/7\] Running timing-driven synth_design (-directive PerformanceOptimized -max_dsp 0) ==="
synth_design \
    -top $top_mod \
    -part $part_name \
    -mode out_of_context \
    -directive PerformanceOptimized \
    -max_dsp 0 \
    -generic N_CLUSTERS=$n_clusters \
    -generic N_LANES=$n_lanes \
    -generic PROG_DEPTH=18346

puts "=== \[3/7\] Verifying 250.0 MHz core_clk and Multi-SLR Pblocks (pblock_slr0, pblock_slr1, pblock_slr2) ==="
create_clock -period 4.000 -name core_clk [get_ports $clk_port]
set_clock_uncertainty 0.150 [get_clocks core_clk]
if {[llength [get_clocks -quiet core_clk]] != 1} {
    puts "ERROR: Failed to create core_clk on port $clk_port"
    exit 1
}
if {[llength [get_ports -quiet $rst_port]] > 0} {
    # aresetn drives synchronous reset logic and must meet timing.
    set_switching_activity -static_probability 0.999 -toggle_rate 0.0 [get_ports $rst_port]
}

# Whole-SLR pblocks for this out-of-context build.
create_pblock pblock_slr0
resize_pblock [get_pblocks pblock_slr0] -add {SLR0:SLR0}
set_property EXCLUDE_PLACEMENT 0 [get_pblocks pblock_slr0]

create_pblock pblock_slr1
resize_pblock [get_pblocks pblock_slr1] -add {SLR1:SLR1}
set_property EXCLUDE_PLACEMENT 0 [get_pblocks pblock_slr1]

create_pblock pblock_slr2
resize_pblock [get_pblocks pblock_slr2] -add {SLR2:SLR2}
set_property EXCLUDE_PLACEMENT 0 [get_pblocks pblock_slr2]

# Assign each SLR cluster AND its destination-SLR SLL slice stages (fwd_s2_*, rev_s1_*)
# to its dedicated SLR pblock, and source-SLR SLL slice stages (fwd_s1_*, rev_s2_*) to SLR1.
for {set c 0} {$c < $n_clusters} {incr c} {
    set slr_idx [expr {$c % 3}]
    set pb_name "pblock_slr${slr_idx}"
    set c_cells [get_cells -quiet -hier -regexp ".*slr_cluster\\\[${c}\\\]\\.u_cluster.*"]
    if {![llength $c_cells]} {error "Missing synthesized cluster $c"}
    if {[llength $c_cells] > 0} {
        add_cells_to_pblock [get_pblocks $pb_name] $c_cells
        puts "Assigned slr_cluster\[$c\].u_cluster ([llength $c_cells] cells) -> $pb_name"
    }
    set dst_sll_cells [get_cells -quiet -hier -regexp ".*slr_cluster\\\[${c}\\\]\\.(fwd_s2_|rev_s1_).*"]
    if {[llength $dst_sll_cells] > 0} {
        add_cells_to_pblock [get_pblocks $pb_name] $dst_sll_cells
    }
    set src_sll_cells [get_cells -quiet -hier -regexp ".*slr_cluster\\\[${c}\\\]\\.(fwd_s1_|rev_s2_).*"]
    if {[llength $src_sll_cells] > 0} {
        add_cells_to_pblock [get_pblocks pblock_slr1] $src_sll_cells
    }
    if {$slr_idx != 1 && ([llength $dst_sll_cells] > 0 || [llength $src_sll_cells] > 0)} {
        set crossing_sll [get_cells -quiet -hier -regexp ".*slr_cluster\\\[${c}\\\]\\.(fwd_s1_|fwd_s2_|rev_s1_|rev_s2_).*"]
        if {[llength $crossing_sll] > 0} {
            set_property USER_SLL_REG true $crossing_sll
        }
    }
}

# Pin central Replay FIFO BRAM and top-level AXI OCL / batch control into SLR1
set replay_cells [get_cells -quiet -hier -regexp ".*u_replay_bram.*"]
if {[llength $replay_cells] > 0} {
    add_cells_to_pblock [get_pblocks pblock_slr1] $replay_cells
}
set top_ctrl_cells [get_cells -quiet -filter {IS_PRIMITIVE == 1}]
if {[llength $top_ctrl_cells] > 0} {
    add_cells_to_pblock [get_pblocks pblock_slr1] $top_ctrl_cells
}

# Hard Sign-Off Check 1 (Post-Synth): DSP48E2 count MUST be 0
set dsp_cells_synth [get_cells -quiet -hier -filter {PRIMITIVE_TYPE =~ MULT.dsp.* || PRIMITIVE_TYPE =~ ARITHMETIC.DSP.* || REF_NAME =~ DSP48*}]
set dsp_count_synth [llength $dsp_cells_synth]
puts "=== HARD SIGN-OFF CHECK 1 (POST-SYNTH): DSP48E2 count = $dsp_count_synth ==="
if {$dsp_count_synth > 0} {
    puts "ERROR: Hard invariant violated post-synth - DSP48E2 count ($dsp_count_synth) > 0"
    exit 1
}

puts "=== \[4/7\] Running Sign-Off Implementation Flow (ExtraTimingOpt / AggressiveExplore / -hold_fix) ==="
opt_design -directive Explore
place_design -directive ExtraTimingOpt
phys_opt_design -directive AggressiveExplore
route_design -directive Explore
phys_opt_design -hold_fix

puts "=== \[5/7\] Writing Routed Checkpoint and Reports ==="
write_checkpoint -force "$out_dir/eml_vu47p_v2_routed.dcp"
report_utilization -hierarchical -file "$out_dir/vu47p_v2_utilization.rpt"
report_timing_summary -delay_type min_max -max_paths 20 -file "$out_dir/vu47p_v2_timing_summary.rpt"
report_utilization -slr -file "$out_dir/vu47p_v2_slr_crossings.rpt"

# Optional SAIF hook for vector-annotated power reporting from xsim
set power_mode "vectorless"
if {$saif_path ne ""} {
    if {![file isfile $saif_path]} {error "Missing requested SAIF: $saif_path"}
    puts "=== Applying vector-annotated SAIF activity file: $saif_path ==="
    read_saif $saif_path
    report_power -file "$out_dir/vu47p_v2_power.rpt"
    set power_mode "saif_annotated"
} else {
    report_power -file "$out_dir/vu47p_v2_power.rpt"
}

puts "=== \[6/7\] Extracting Post-Route Sign-Off Metrics (Setup WNS, Hold WHS, DSP48E2, URAM288, Power) ==="
set dsp_cells [get_cells -quiet -hier -filter {PRIMITIVE_TYPE =~ MULT.dsp.* || PRIMITIVE_TYPE =~ ARITHMETIC.DSP.* || REF_NAME =~ DSP48*}]
set dsp_count [llength $dsp_cells]

set wns_paths [get_timing_paths -quiet -max_paths 1 -nworst 1 -setup]
if {[llength $wns_paths] == 0} {
    puts "ERROR: 0 setup timing paths found"
    exit 1
}
set worst_setup [lindex $wns_paths 0]
set wns_ns [get_property SLACK $worst_setup]
if {$wns_ns eq ""} {
    puts "ERROR: Empty setup SLACK"
    exit 1
}
set req_ns [get_property REQUIREMENT $worst_setup]
if {$req_ns eq "" || $req_ns <= 0.0} {
    set req_ns 4.000
}
set eff_period [expr {$req_ns - $wns_ns}]
set fmax_mhz   [expr {1000.0 / $eff_period}]
set sp_start   [get_property STARTPOINT_PIN $worst_setup]
set sp_end     [get_property ENDPOINT_PIN $worst_setup]
set logic_lv   [get_property LOGIC_LEVELS $worst_setup]

set whs_paths [get_timing_paths -quiet -max_paths 1 -nworst 1 -hold]
if {[llength $whs_paths] == 0} {
    puts "ERROR: 0 hold timing paths found"
    exit 1
}
set worst_hold [lindex $whs_paths 0]
set whs_ns [get_property SLACK $worst_hold]
if {$whs_ns eq ""} {
    puts "ERROR: Empty hold SLACK"
    exit 1
}
set hold_fail_paths [get_timing_paths -quiet -max_paths 1000 -slack_lesser_than 0.0 -hold]
set hold_failing_endpoints [llength $hold_fail_paths]

set lut_count    [llength [get_cells -quiet -hier -filter {REF_NAME =~ LUT*}]]
set ff_count     [llength [get_cells -quiet -hier -filter {PRIMITIVE_GROUP == FLOP_LATCH}]]
set carry8_count [llength [get_cells -quiet -hier -filter {REF_NAME == CARRY8}]]
set ramb18_count [llength [get_cells -quiet -hier -filter {PRIMITIVE_SUBGROUP == RAMB18 || REF_NAME == RAMB18E2}]]
set ramb36_count [llength [get_cells -quiet -hier -filter {PRIMITIVE_SUBGROUP == RAMB36 || REF_NAME == RAMB36E2}]]
set uram_count   [llength [get_cells -quiet -hier -filter {PRIMITIVE_SUBGROUP == URAM || REF_NAME == URAM288}]]

set total_power_w {}
set dynamic_power_w {}
set static_power_w {}
set pf [open "$out_dir/vu47p_v2_power.rpt" r]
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
foreach value [list $total_power_w $dynamic_power_w $static_power_w] {
    if {![string is double -strict $value]} {error "Incomplete power report"}
}

set signoff_pass [expr {$dsp_count == 0 && $wns_ns >= 0.0 && $whs_ns >= 0.0 && $hold_failing_endpoints == 0}]

set jf [open "$out_dir/vu47p_v2_postroute_metrics.json" w]
puts $jf "\{"
puts $jf "  \"part\": \"$part_name\","
puts $jf "  \"top\": \"$top_mod\","
puts $jf "  \"n_clusters\": $n_clusters,"
puts $jf "  \"n_lanes_per_cluster\": $n_lanes,"
puts $jf "  \"total_lanes\": [expr {$n_clusters * $n_lanes}],"
puts $jf "  \"target_clock_mhz\": 250.0,"
puts $jf "  \"target_period_ns\": $req_ns,"
puts $jf "  \"wns_ns\": $wns_ns,"
puts $jf "  \"whs_ns\": $whs_ns,"
puts $jf "  \"hold_failing_endpoints\": $hold_failing_endpoints,"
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
puts $jf "  \"power_mode\": \"$power_mode\","
puts $jf "  \"total_on_chip_power_w\": $total_power_w,"
puts $jf "  \"dynamic_power_w\": $dynamic_power_w,"
puts $jf "  \"device_static_power_w\": $static_power_w,"
puts $jf "  \"signoff_pass\": [expr {$signoff_pass ? "true" : "false"}]"
puts $jf "\}"
close $jf

puts "=== \[7/7\] Hard Sign-Off Gate Evaluation ==="
if {$dsp_count > 0} {
    puts "SIGNOFF FAIL: DSP48E2 count ($dsp_count) > 0"
    exit 1
}
if {$wns_ns < 0.0} {
    puts "SIGNOFF FAIL: Setup timing failed (WNS = ${wns_ns} ns < 0.0)"
    exit 1
}
if {$whs_ns < 0.0 || $hold_failing_endpoints > 0} {
    puts "SIGNOFF FAIL: Hold timing failed (WHS = ${whs_ns} ns, hold_failing_endpoints = $hold_failing_endpoints)"
    exit 1
}

if {$aws_shell eq "1" || $aws_shell eq "--aws-shell"} {
    if {[info exists env(HDK_DIR)] && [file isdirectory $env(HDK_DIR)]} {
        file copy -force "$out_dir/eml_vu47p_v2_routed.dcp" "$out_dir/cl_eml_vu47p_v2.dcp"
    }
}

puts "SIGNOFF PASS: DSP48E2=$dsp_count, WNS=${wns_ns} ns, WHS=${whs_ns} ns, Fmax=[format %.2f $fmax_mhz] MHz, URAM288=$uram_count"
exit 0

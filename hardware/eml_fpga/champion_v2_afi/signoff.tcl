# Run Vivado 2025.2 in batch from the repository root.
# Redirect Vivado's journal and log into the build directory.
set d hardware/eml_fpga/champion_v2_afi
set top ARCH_CHAMPION_V2_BINARY32_URAM
set n [lindex $argv 0]
if {$n ni {2 4 16}} {error "Pass a lane count of 2, 4 or 16"}
set out $d/vivado_n$n
file mkdir $out
read_verilog [list $d/champion_v2_cell.v $d/champion_v2_top.v]
synth_design -mode out_of_context -part xcvu47p-fsvh2892-2L-e -top $top -generic N_LANES=$n -max_dsp 0 -directive PerformanceOptimized
create_clock -name core_clk -period 4.000 [get_ports clk]
set_clock_uncertainty 0.150 [get_clocks core_clk]
# Match the parent OOC experiment. Shell interface timing requires a linked DCP.
create_pblock pblock_eml_slr0
add_cells_to_pblock [get_pblocks pblock_eml_slr0] [get_cells -quiet *]
resize_pblock [get_pblocks pblock_eml_slr0] -add {SLR0:SLR0}
opt_design
place_design
phys_opt_design
route_design
report_timing_summary -delay_type min_max -report_unconstrained -file $out/timing.rpt
report_utilization -hierarchical -file $out/utilization.rpt
report_route_status -file $out/route.rpt
write_checkpoint -force $out/routed.dcp
set urams [get_cells -quiet -hier -filter {REF_NAME =~ URAM288*}]
set dsp [get_cells -quiet -hier -filter {REF_NAME == DSP48E2}]
set mem [open $out/uram_properties.rpt w]
foreach u $urams {
 puts $mem "$u OREG_A=[get_property OREG_A $u] OREG_B=[get_property OREG_B $u]"
}
close $mem
if {[llength $urams] != 5+2*$n || [llength $dsp] != 0} {error "Unexpected URAM or DSP allocation"}
foreach kind {max min} {
 set paths [get_timing_paths -delay_type $kind -max_paths 1]
 if {[llength $paths] == 0 || [get_property SLACK $paths] < 0} {error "$kind timing signoff failed"}
}

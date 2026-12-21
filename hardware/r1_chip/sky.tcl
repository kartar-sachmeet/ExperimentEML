set p $::env(SKY)
read_lef $p/lef/sky130_fd_sc_hd.tlef
read_lef $p/lef/sky130_fd_sc_hd_merged.lef
read_liberty $::env(LIB)
read_verilog mapped.v
link_design tt_um_r1_dot
set_dont_use {sky130_fd_sc_hd__probe* sky130_fd_sc_hd__lpflow*}
create_clock -name core -period 40 [get_ports clk]
set_clock_uncertainty 0.25 [get_clocks core]
set_input_delay -clock core -min 0.2 [all_inputs -no_clock]
set_input_delay -clock core -max 4 [all_inputs -no_clock]
set_output_delay -clock core -min -0.2 [all_outputs]
set_output_delay -clock core -max 4 [all_outputs]
set_load 0.02 [all_outputs]
set_input_transition 0.2 [all_inputs]
initialize_floorplan -utilization 40 -aspect_ratio 1 -core_space 8 -site unithd
source $p/make_tracks.tcl
source $p/setRC.tcl
source $p/global_connect.tcl
global_connect
set_routing_layers -signal met1-met5 -clock met3-met5
place_pins -hor_layers met3 -ver_layers met2
source $p/pdn.tcl
pdngen
global_placement -density 0.58
estimate_parasitics -placement
repair_design
detailed_placement
clock_tree_synthesis -buf_list {sky130_fd_sc_hd__clkbuf_4 sky130_fd_sc_hd__clkbuf_8 sky130_fd_sc_hd__clkbuf_16} -root_buf sky130_fd_sc_hd__clkbuf_8
set_propagated_clock [all_clocks]
detailed_placement
estimate_parasitics -placement
repair_timing -hold -hold_margin 0.10
detailed_placement
global_connect
global_route -guide_file route.guide
estimate_parasitics -global_routing
detailed_route -output_drc drc.rpt
puts "routed=[design_is_routed -verbose]"
check_placement -verbose
write_db route.odb
write_def route.def
write_verilog routed.v
define_process_corner -ext_model_index 0 typical
extract_parasitics -ext_model_file $p/rcx_patterns.rules
write_spef route.spef
read_spef route.spef
report_parasitic_annotation -report_unannotated > annotation.rpt
report_design_area
report_worst_slack -min -digits 4
report_worst_slack -max -digits 4
report_checks -path_delay min_max -digits 4 > timing.rpt
report_check_types -violators -max_slew -max_capacitance -max_fanout > limits.rpt
check_antennas -report_file antenna.rpt
check_power_grid -net VDD
check_power_grid -net VSS

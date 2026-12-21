read_liberty $::env(LIB)
read_db $::env(ORIGINAL)/route.odb
create_clock -name core -period 40 [get_ports clk]
set_load 0.02 [all_outputs]
set_input_transition 0.2 [all_inputs]
set_propagated_clock [all_clocks]
read_spef $::env(ORIGINAL)/route.spef
read_vcd -scope replay/dut gate.vcd
report_activity_annotation -report_unannotated > coverage.rpt
report_power -digits 8

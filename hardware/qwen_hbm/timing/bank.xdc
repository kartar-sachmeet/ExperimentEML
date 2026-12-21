create_clock -name core_clk -period 4.000 [get_ports clk]
set_clock_uncertainty 0.150 [get_clocks core_clk]

# Provisional synchronous OOC budgets, including reset. Replace at integration.
set_input_delay  -clock core_clk -min 0.000 [get_ports -filter {DIRECTION == IN && NAME != clk} *]
set_input_delay  -clock core_clk -max 0.500 [get_ports -filter {DIRECTION == IN && NAME != clk} *]
set_output_delay -clock core_clk -min 0.000 [all_outputs]
set_output_delay -clock core_clk -max 0.500 [all_outputs]

# vu47p_constraints.xdc -- Pure XDC Reference Constraints for AWS EC2 F2 OCL Wrapper
# Target Silicon: Xilinx UltraScale+ xcvu47p-fsvh2892-2L-e (250.0 MHz Recipe A0/A1)
create_clock -period 4.000 -name core_clk [get_ports aclk]
set_clock_uncertainty 0.150 [get_clocks core_clk]
set_false_path -from [get_ports aresetn]

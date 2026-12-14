# Invoke at the repository root: make -f hardware/eml_fpga/arch_gpt_hybrid/Makefile
D := hardware/eml_fpga/arch_gpt_hybrid
Y := .venv/bin/yowasp-yosys
P := .venv/bin/yowasp-nextpnr-ecp5 --85k --package CABGA381 --speed 6
I := -I.venv/lib/python3.13/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime
.PHONY: all tables sim ecp5 xcup pair
all: sim ecp5 xcup pair
tables:
	python $(D)/generate.py
sim: tables
	$(Y) -p 'read_verilog $(D)/top.v; hierarchy -top core; proc; flatten; write_cxxrtl $(D)/rtl_sim.cc' > $(D)/sim.log 2>&1
	g++ -O3 -std=c++17 $(I) $(D)/bench.cc -o $(D)/bench
	$(D)/bench $(D)/vectors.txt > $(D)/cycles.json 2> $(D)/cycles.log
	$(Y) -p 'read_verilog $(D)/top.v; hierarchy -top board; proc; flatten; write_cxxrtl $(D)/board_sim.cc' > $(D)/board_sim.log 2>&1
	g++ -O2 -std=c++17 $(I) $(D)/board_test.cc -o $(D)/board_test
	$(D)/board_test > $(D)/bridge_result.txt
ecp5: tables
	$(Y) -p 'read_verilog $(D)/top.v; synth_ecp5 -top board -json $(D)/ecp5.json; tee -o $(D)/ecp5_stat.json stat -json' > $(D)/ecp5.log 2>&1
	$(P) --freq 150 --timing-allow-fail --lpf $(D)/ulx3s.lpf --json $(D)/ecp5.json --textcfg $(D)/ecp5.config --report $(D)/ecp5_pnr.json > $(D)/pnr.log 2>&1
	.venv/bin/yowasp-ecppack $(D)/ecp5.config $(D)/eml_gpt_ecp5.bit
xcup: tables
	$(Y) -p 'read_verilog $(D)/top.v; synth_xilinx -family xcup -top board -flatten; tee -o $(D)/xcup_stat.json stat -json; tee -o $(D)/xmem.txt select -list t:RAMB18E2 t:RAMB36E2' > $(D)/xcup.log 2>&1
pair: tables
	$(Y) -p 'read_verilog $(D)/top.v $(D)/pair.v; synth_ecp5 -top pair -json $(D)/pair.json' > $(D)/pair_synth.log 2>&1
	$(P) --freq 25 --lpf $(D)/pair.lpf --json $(D)/pair.json --report $(D)/pair_pnr.json > $(D)/pair_route.log 2>&1

.PHONY: evidence
evidence: all
	.venv/bin/python -B $(D)/reference.py
	.venv/bin/yowasp-ecpunpack $(D)/eml_gpt_ecp5.bit $(D)/unpacked.config > $(D)/unpack.log 2>&1
	$(Y) -p 'read_verilog $(D)/top.v; synth_xilinx -family xcup -top board -flatten -run begin:map_ffram; tee -o $(D)/xprog18.txt select -list board/t:RAMB18E2 board/c:*prog* %i; tee -o $(D)/xprog36.txt select -list board/t:RAMB36E2 board/c:*prog* %i' > $(D)/xmem_map.log 2>&1
	python $(D)/thesis.py

#!/bin/bash
set -eu
D=hardware/eml_fpga/ensemble_champion/refined
P=$D/physical
mkdir -p "$P"
V="read_verilog -noautowire $D/cell.v $D/top.v"
Y=.venv/bin/yowasp-yosys
n=${2:-4}
case "$1" in
 sim) "$Y" -p "$V; hierarchy -top ARCH_ENSEMBLE_BARREL_SIMD_EML; proc; flatten; write_cxxrtl $D/model.cc" > "$D/model.log" 2>&1 ;;
 m) "$Y" -p "$V; chparam -set N_LANES $n board; hierarchy -top board; copy slotbank slotbank_bram; select -assert-count $n */c:*banks?1?*bank; chtype -set slotbank_bram */c:*banks?1?*bank; setattr -set ram_style \"ultra\" */m:prog slotbank/m:mem; setattr -set ram_style \"block\" slotbank_bram/m:mem; setattr -set ram_style \"logic\" eml_math/m:convert3; synth_xilinx -family xcup -uram -top board; tee -o $P/m$n.json stat -json" > "$P/m$n.log" 2>&1 ;;
 u) "$Y" -p "$V; chparam -set N_LANES $n board; hierarchy -top board; setattr -set ram_style \"ultra\" */m:prog slotbank/m:mem; synth_xilinx -family xcup -uram -top board; tee -o $P/u$n.json stat -json" > "$P/u$n.log" 2>&1 ;;
 x) "$Y" -p "$V; chparam -set N_LANES $n board; hierarchy -top board; setattr -set ram_style \"distributed\" */m:prog; setattr -set ram_style \"logic\" eml_math/m:*; synth_xilinx -family xcup -top board; tee -o $P/x$n.json stat -json" > "$P/x$n.log" 2>&1 ;;
 e) "$Y" -p "$V; chparam -set N_LANES $n board; synth_ecp5 -top board -json $P/e$n.json; tee -o $P/es$n.json stat -json" > "$P/e$n.log" 2>&1
 .venv/bin/yowasp-nextpnr-ecp5 --85k --package CABGA381 --speed 6 --freq 100 --timing-allow-fail --lpf hardware/eml_fpga/arch_gpt_hybrid/ulx3s.lpf --json "$P/e$n.json" --textcfg "$P/e$n.config" --report "$P/p$n.json" > "$P/p$n.log" 2>&1
 if [ "$n" = 1 ]; then
 .venv/bin/yowasp-ecppack "$P/e1.config" "$D/eml_champion_ecp5.bit"
 .venv/bin/yowasp-ecpunpack "$D/eml_champion_ecp5.bit" "$D/decoded.config"
 fi ;;
esac

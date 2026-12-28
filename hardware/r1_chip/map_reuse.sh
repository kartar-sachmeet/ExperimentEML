#!/usr/bin/env bash
# SKY130HD logic mapping only. Run from repo root with typical Liberty path.
set -eu
lib=$(realpath "$1")
map_design() {
    top=$1
    echo "$@"
    yosys -p "
        read_verilog -sv hardware/r1_local/pe.sv hardware/r1_chip/$top.sv
        chparam $2 $top
        synth -top $top -flatten -noabc
        dfflibmap -liberty $lib
        abc -liberty $lib -dont_use sky130_fd_sc_hd__lpflow* -dont_use sky130_fd_sc_hd__probe*
        hilomap -hicell sky130_fd_sc_hd__conb_1 HI -locell sky130_fd_sc_hd__conb_1 LO
        splitnets
        clean
        stat -liberty $lib
    " | grep -E 'Chip area| cells$|__.*df.*_1$|ERROR'
}
set -o pipefail
map_design tt_um_r1_dot "-set WITH_INT8 0"
for n in 2 3 4; do
    for k in 4 8 16; do
        map_design tt_um_r1_log8_reuse "-set N_LANES $n -set TERMS $k"
    done
done

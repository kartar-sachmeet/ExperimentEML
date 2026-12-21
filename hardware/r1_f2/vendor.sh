#!/usr/bin/env bash
set -eo pipefail
if ! command -v vivado >/dev/null; then
    for f in /opt/Xilinx/{*,Vivado}/**/settings64.sh /opt/Xilinx/*/Vivado/settings64.sh /tools/Xilinx/*/Vivado/settings64.sh /tools/Xilinx/Vivado/*/settings64.sh /etc/profile.d/*.sh; do
        [[ -f $f ]] || continue
        source "$f" >/dev/null 2>&1 || true
        command -v vivado >/dev/null && break
    done
fi
command -v vivado
vivado -mode batch -notrace -source hardware/r1_f2/route.tcl

"""Try pinned Tiny Tapeout signal geometry on an ORFS SKY130HD netlist."""
from pathlib import Path
from hashlib import sha256
import re
import argparse
import subprocess
import os

HERE = Path(__file__).resolve().parent
TEMPLATES = {
    "8553d36f040373e9f8be4cc072043e8ed0a5f77418ab58d0757d80473942299c",
    "aa0c9189bff4d14613c938bf911ca3258c9144c31ab431cd17b00b43a873f978",
}


def layout(template):
    if sha256(template).hexdigest() not in TEMPLATES:
        raise ValueError("unexpected Tiny Tapeout geometry")
    text = template.decode()
    w, h = [int(x)/1000 for x in re.search(r'DIEAREA .*\( (\d+) (\d+) \)', text).groups()]
    pins = re.findall(r'- (\S+) \+ NET .*?\+ LAYER met4 \( -150 -500 \) \( 150 500 \)\s+\+ PLACED \( (\d+) (\d+) \) N', text, re.S)
    if len(pins) != 43:
        raise ValueError("pin mismatch")
    commands = [f'initialize_floorplan -die_area {{0 0 {w} {h}}} -core_area {{4.6 5.44 {w-4.6} {h-5.44}}} -site unithd']
    for name, x, y in pins:
        commands.append(f'place_pin -pin_name {{{name}}} -layer met4 -location {{{int(x)/1000} {int(y)/1000}}} -pin_size {{0.3 1.0}}')
    return commands


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('platform', 'template', 'mapped', 'output'):
        ap.add_argument(name, type=Path)
    a = ap.parse_args()
    cfg = layout(a.template.read_bytes())
    flow = (HERE/'sky.tcl').read_text()
    flow = re.sub(r'initialize_floorplan .*', cfg[0], flow)
    flow = re.sub(r'place_pins .*', '\n'.join(cfg[1:]), flow)
    flow = flow.replace('met5', 'met4').replace('source $p/pdn.tcl', """
set_voltage_domain -name CORE -power VDD -ground VSS
define_pdn_grid -name grid -voltage_domains CORE -pins met4
add_pdn_stripe -grid grid -layer met1 -width 0.48 -pitch 5.44 -offset 0 -followpins
add_pdn_stripe -grid grid -layer met4 -width 1.60 -pitch 27.60 -offset 8.28
add_pdn_connect -grid grid -layers {met1 met4}""")
    flow = flow.replace('global_placement -density 0.58', 'global_placement -density 0.76')
    a.output.mkdir()
    (a.output/'fit.tcl').write_text(flow)
    (a.output/'mapped.v').write_bytes(a.mapped.read_bytes())
    lib = a.platform.resolve()/'lib/sky130_fd_sc_hd__tt_025C_1v80.lib'
    with (a.output/'physical.log').open('w') as log:
        subprocess.run(['openroad','-no_init','-threads','3','-exit','fit.tcl'], cwd=a.output,
                       stdout=log,stderr=subprocess.STDOUT, check=True,
                       env=dict(os.environ,SKY=str(a.platform.resolve()),LIB=str(lib)))


if __name__ == '__main__':
    main()

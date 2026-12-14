#!/bin/bash
set -eu
D=hardware/eml_fpga/ensemble_champion
P=$D/refined/physical
best=$(.venv/bin/python - "$P" <<'PY'
import json,sys
from pathlib import Path
d=Path(sys.argv[1])
names=['p1','seed3','seed11']
def mhz(name):
    return next(iter(json.loads((d/(name+'.json')).read_text())['fmax'].values()))['achieved']
name=max(names,key=mhz)
print('e1' if name=='p1' else name)
PY
)
.venv/bin/yowasp-ecppack "$P/$best.config" "$D/eml_champion_ecp5.bit"
.venv/bin/yowasp-ecpunpack "$D/eml_champion_ecp5.bit" "$D/decoded.config"
.venv/bin/yowasp-ecppack "$D/decoded.config" "$D/repacked.bit"
cmp "$D/eml_champion_ecp5.bit" "$D/repacked.bit"

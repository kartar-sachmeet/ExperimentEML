"""Validate local OpenROAD reports and measured gate traces. No foundry signoff."""
from pathlib import Path
from hashlib import sha256
import json
import re
import sys


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def physical(d, *, postfill=False):
    log = (d/'physical.log').read_text()
    for item in ('routed=1', 'All shapes on net VDD are connected.',
                 'All shapes on net VSS are connected.', 'Found 0 net violations.',
                 'Found 0 pin violations.'):
        require(item in log, item)
    for report in (("limits.rpt",) if postfill else ("limits.rpt", "drc.rpt")):
        require(not (d/report).read_bytes(), report)
    require('[ERROR' not in log, 'tool error')
    annotation = (d/'annotation.rpt').read_text().splitlines()
    require(annotation[-1]=='Found 0 partially unannotated drivers.', 'partial SPEF')
    require(annotation[0]==f'Found {len(annotation)-2} unannotated drivers.', 'annotation count')
    for pin in annotation[1:-1]:
        require(re.fullmatch(r'uio_in\[[4-7]\]|_\d+_/HI|clkload\d+/[XY]',pin.strip()),pin)
    require(not re.search('sky130_fd_sc_hd__(lpflow|probe)',(d/'routed.v').read_text()),'excluded cells')
    timing = {key:float(val) for key,val in re.findall(r'^worst slack (min|max) (-?[0-9.]+)$',log,re.M)}
    require(timing.keys()=={'min','max'} and min(timing.values())>=0,'timing')
    area,util = re.findall(r'Design area (\d+) um\^2 (\d+)% utilization',log)[-1]
    return dict(area_um2=int(area), utilization_pct=int(util), slack_ns=timing,
                unannotated=len(annotation)-2,
                sha256={f:digest(d/f) for f in ['route.def','routed.v','route.odb','route.spef','physical.log']})


def activity(d, cycles=4865, dots=128):
    log = (d/'power.log').read_text()
    annotated = int(re.search(r'Annotated (\d+) pin activities',log)[1])
    coverage = (d/'coverage.rpt').read_text().split()
    require(coverage[:4]==['vcd',str(annotated),'unannotated','0'] and annotated>0,'coverage')
    with (d/'gate.vcd').open() as f:
        header = []
        for line in f:
            header.append(line)
            if '$enddefinitions' in line:
                break
        header = ''.join(header)
        require(re.search(r'\$timescale\s+1ps',header),'time unit')
        clock = re.search(r'\$var wire 1 (\S+) clk \$end',header)[1]
        edges = []
        for line in f:
            if line.startswith('#'):
                tick = int(line[1:])
            elif line.rstrip()=='1'+clock:
                edges.append(tick)
    require(edges==list(range(10000,cycles*40000,40000)) and tick==cycles*40000,'clock cycles')
    watts = float(re.search(r'^Total\s+(.+)$',log,re.M)[1].split()[3])
    require(0<watts<1,'power')
    return dict(pins=annotated, cycles=len(edges), dots=dots, microwatts=watts*1e6,
                pJ_per_dot=round(watts*tick/dots,5),
                sha256={f:digest(d/f) for f in ['gate.vcd','power.log','coverage.rpt','cells.v']})


if __name__ == '__main__':
    check = {'physical':physical,'activity':activity}[sys.argv[1]]
    print(json.dumps(check(Path(sys.argv[2])),indent=2))


def geometry(d, template):
    """Require the exact DEF outline and 43 signal rectangles, independent of power."""
    def parse(path):
        text = path.read_text()
        die = re.search(r'^DIEAREA (.+);', text, re.M)[1]
        pins = re.findall(r'^    - (\S+) \+ NET [^\n]+ \+ USE SIGNAL\s+\+ PORT\s+\+ LAYER (\w+ \( .*? \) \( .*? \))\s+\+ (?:FIXED|PLACED) (\( \d+ \d+ \) N) ;', text, re.M)
        require(len(set(pins)) == len(pins) == 43, "pin count")
        return die, sorted(pins)
    require(parse(template) == parse(d/'route.def'), "signal pins or outline")
    return dict(template=template.name, template_sha256=digest(template), matched_pins=43)

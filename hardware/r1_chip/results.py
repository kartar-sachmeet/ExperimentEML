"""Audit separate routing, power and stream artifacts for the two 1x1 trials."""
from pathlib import Path
import json
import re
import sys

from hardware.r1_chip.check import physical, geometry, activity, require, digest


def collect(root, paired):
    variant = f"{int(paired)}-1x1"
    route = root / f"r1fit-{variant}"
    final = root / f"r1-final-{variant}"
    template = root / "r1-sky-proto/1x1.def"
    require(geometry(route, template)==geometry(final, template), "template changed")
    result = dict(geometry=geometry(final, template), before_fill=physical(route))
    traces = {}
    for mode in (['log8','int8'] if paired else ['log8']):
        trace = root / f"r1fit-{variant}-trace-{int(mode=='int8')}"
        traces[mode] = activity(trace)
    result['traces'] = traces
    require('Netlists match.' in (final/'compare.log').read_text(), "LVS")
    require('No orphan cells' in (final/'merge.log').read_text(), "stream orphan")
    require('All LEF cells have matching GDS' in (final/'merge.log').read_text(), "stream missing")
    for net in ('VDD', 'VSS'):
        require(f'All shapes on net {net} are connected.' in (final/'finish.log').read_text(), net)
    require('Total violations: 0' in (final/'klayout.log').read_text(), 'BEOL/grid checks')
    full = re.findall(r'Total violations: (\d+)',(final/'full.log').read_text())
    require("Total violations: 0" in (final/"flat.log").read_text(), "expanded flat checks")
    rc = final/"rc"
    def normalized(folder):
        return [line for line in (folder/"route.spef").read_text().splitlines()
                if not re.match(r"^\*DATE |^\*\d+ FILLER_", line)]
    require(normalized(route)==normalized(rc), "parasitics changed after taps")
    require((rc/"limits.rpt").read_bytes()==b"", "postfill electrical limits")
    slacks = {k:float(v) for k,v in re.findall(r"^worst slack (min|max) (-?[0-9.]+)$",
                                                (rc/"post.log").read_text(), re.M)}
    require(slacks==result['before_fill']['slack_ns'], "postfill timing changed")
    result['stream'] = dict(postfill_slack_ns=slacks, expanded_flat_drc=0, lvs='matched', beol_grid=0,
                            expanded_hierarchical_drc=int(full[-1]) if full else None,
                            sha256={name:digest(final/name) for name in
                                    ('preview.gds','route.def','complete.cdl','compare.log','klayout.log','flat.log','rc/post.log','rc/route.spef')})
    return result


if __name__ == "__main__":
    root = Path(sys.argv[1])
    data = {"log_only":collect(root, False), "paired":collect(root, True)}
    require(len({trace["sha256"]["cells.v"] for trial in data.values()
                 for trace in trial["traces"].values()})==1, "different gate models")
    print(json.dumps(data, indent=2))

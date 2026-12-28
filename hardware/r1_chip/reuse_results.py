"""Audit the artifacts from run_reuse_pnr.sh in the mounted working directory."""
from hashlib import sha256
import json
from pathlib import Path
import re

from .check import activity, digest, geometry, physical, require

SKY = Path("/sky")
SRC = Path(__file__).parent
TT = "tt_025C_1v80"


def hashes(root, names):
    return {name: digest(root / name) for name in names}


def signal_hash(folder):
    """Ignore the run timestamp and the name map entries for physical-only taps."""
    with (folder / "route.spef").open("rb") as stream:
        lines = (line for line in stream if not re.match(rb"^\*DATE |^\*\d+ FILLER_", line))
        return sha256(b"".join(lines)).hexdigest()


def collect():
    route, final = Path("route"), Path("final")
    template = SKY / "1x1.def"
    pins = geometry(route, template)
    require(geometry(final, template) == pins, "postfill geometry")
    before = physical(route)
    signal_rc = signal_hash(route)
    timing = {}
    for corner in (TT, "ss_100C_1v60", "ff_n40C_1v95"):
        folder = Path(corner)
        lib = SKY / "lib" if corner == TT else Path("/corners")
        report = physical(folder, postfill=True)
        require(geometry(folder, template) == pins, corner)
        require(digest(folder / "route.def") == digest(final / "route.def"), corner)
        require(signal_hash(folder) == signal_rc, f"{corner} signal RC")
        report["sha256"].update(hashes(folder, ("timing.rpt", "annotation.rpt", "limits.rpt")))
        timing[corner] = dict(
            slack_ns=report["slack_ns"], unannotated=report["unannotated"],
            liberty_sha256=digest(lib / f"sky130_fd_sc_hd__{corner}.lib"),
            sha256=report["sha256"],
        )
    require(timing[TT]["slack_ns"] == before["slack_ns"], "postfill timing")
    finish = (final / "finish.log").read_text()
    for net in ("VDD", "VSS"):
        require(f"All shapes on net {net} are connected." in finish, net)
    taps = int(re.search(r"Placed (\d+) filler instances", finish)[1])
    require(taps > 0, "well taps")
    require("Netlists match." in (final / "compare.log").read_text(), "LVS")
    require((final / "complete.cdl").read_bytes() ==
            (SKY / "cdl/sky130hd.cdl").read_bytes() + (final / "chip.cdl").read_bytes(), "CDL")
    for message in ("No orphan cells", "All LEF cells have matching GDS"):
        require(message in (final / "merge.log").read_text(), message)
    for name, mode in (("flat", "flat"), ("full", "deep")):
        deck = (final / f"{name}.py").read_text()
        for setting in (f'MODE = "{mode}"', "FEOL = True", "BEOL = True", "OFFGRID = True"):
            require(re.search("^" + setting, deck, re.M), f"{name} {setting}")
    for name in ("klayout", "flat", "full"):
        require(re.findall(r"Total violations: (\d+)", (final / f"{name}.log").read_text()) == ["0"], name)
    traces = {"reuse": activity(Path("reuse"), 1933, 64)}
    if Path("/log").is_dir():
        for variant in ("log", "paired_log", "paired_int"):
            control = Path("/") / variant.split("_")[0]
            traces[variant] = activity(Path(variant), 2497, 64)
            traces[variant]["inputs_sha256"] = hashes(control, ("routed.v", "route.odb", "route.spef"))
    require(len({t["sha256"]["cells.v"] for t in traces.values()}) == 1, "cell models")
    mapped = float(re.search(r"Chip area for module .*: ([\d.]+)", Path("synth.log").read_text())[1])
    return dict(
        scope="Local SKY130HD, nominal interconnect, zero-delay TT activity, no shuttle signoff",
        image_id=Path("image.id").read_text().strip(), geometry=pins, mapped_um2=mapped,
        signal_spef_sha256=signal_rc, design="tt_um_r1_log8_reuse", lanes=2, resident_terms=4,
        run_sha256=hashes(Path("."), ("mapped.v", "route/fit.tcl", "synth.log")),
        before_fill=before, period_ns=40, postfill=timing, well_taps=taps,
        checks=dict(route_drc=0, antenna_nets=0, antenna_pins=0, lvs="matched",
                    beol_grid=0, flat_feol_beol=0, hierarchical_feol_beol=0),
        seed=417, terms=16, traces=traces,
        stream_sha256=hashes(final, ("preview.gds", "route.def", "complete.cdl", "compare.log",
                                     "klayout.log", "flat.log", "full.log", "finish.log")),
        source_sha256=hashes(SRC, ("tt_um_r1_log8_reuse.sv", "../r1_local/pe.sv", "host.py",
                                  "host_reuse.py", "replay.py", "reuse_trace.py", "sky.tcl",
                                  "fit.py", "finish.tcl", "postfill.tcl", "power.tcl",
                                  "preview.py", "inspect.sh", "flat.sh", "run_reuse_pnr.sh",
                                  "check.py", "reuse_results.py")),
        platform_sha256=hashes(SKY, ("rcx_patterns.rules", "lef/sky130_fd_sc_hd.tlef",
                                     "lef/sky130_fd_sc_hd_merged.lef", "cdl/sky130hd.cdl",
                                     "gds/sky130_fd_sc_hd.gds", "klayout_drc.py", "klayout_lvs.py",
                                     "drc/sky130hd_drc.py", "lvs/sky130hd_lvs.py",
                                     "make_tracks.tcl", "setRC.tcl", "global_connect.tcl",
                                     "def2stream.py", "sky130hd.lyt")),
    )


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))

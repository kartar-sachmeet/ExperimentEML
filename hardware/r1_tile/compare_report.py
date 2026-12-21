"""Collect completed fixed-mode OpenROAD logs, retaining negative results."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def field(log, pattern, convert=float):
    match = re.search(pattern, log, re.MULTILINE)
    if not match:
        raise ValueError(f"missing report field {pattern!r}")
    return convert(match[1])


def collect(root, mode, number, power=True):
    path = root / mode
    mapping = (path / "map" / f"{mode}.log").read_text()
    if f"chparam -set FORMAT {number} r1_tile" not in mapping or "-DPE_PIPE" not in mapping:
        raise ValueError(f"wrong build for {mode}")
    floor = (path / "floorplan.log").read_text()
    if f"Mapped netlist: {mode}.v" not in floor or "pins=113" not in floor:
        raise ValueError(f"unexpected floorplan for {mode}")
    result = {
        "netlist_sha256": hashlib.sha256((path / "map" / f"{mode}.v").read_bytes()).hexdigest(),
        "mapped_um2": field(floor, r"Total instances area:\s+([\d.]+)"),
        "core_um2": field(floor, r"Core area:\s+([\d.]+)"),
        "pins_without_sink": field(floor, r"I/O w/o sink\s+(\d+)", int),
    }
    for stage in ("place", "cts", "global", "power"):
        if stage == "power" and not power:
            break
        if stage in ("global", "power") and not (path / f"{stage}.ok").exists():
            raise ValueError(f"unfinished {mode} {stage}")
        log = (path / f"{stage}.log").read_text()
        if "Using 4 thread(s)" not in log or "[ERROR" in log:
            raise ValueError(f"inspect {mode} {stage}")
        if stage == "power":
            numbers = field(log, r"^Total\s+([\d.e+\- ]+)\s+100\.0%", str).split()
            if len(numbers) != 4:
                raise ValueError(f"unexpected power units or columns for {mode}")
            result["mW"] = dict(zip(("internal", "switching", "leakage", "total"),
                                    [round(float(x)*1000, 8) for x in numbers]))
            result["group_mW"] = {
                group: round(1000 * field(log, rf"^{group}\s+\S+\s+\S+\s+\S+\s+(\S+)"), 8)
                for group in ("Sequential", "Combinational", "Clock")
            }
            result["rails_connected"] = [rail for rail in ("VDD", "VSS")
                                         if f"All shapes on net {rail} are connected." in log]
            continue
        limits = (path / f"{stage}.limits").read_text()
        result[stage] = {
            "area_um2_rounded": field(log, r"^Design area (\d+)", int),
            "setup_ns": field(log, r"^worst slack max ([-\d.]+)"),
            "hold_ns": field(log, r"^worst slack min ([-\d.]+)"),
            "setup_tns_ns": field(log, r"^tns max ([-\d.]+)"),
            "hold_tns_ns": field(log, r"^tns min ([-\d.]+)"),
            "electrical_violations": limits.count("(VIOLATED)"),
        }
        if stage == "cts":
            result[stage]["clock_buffers"] = field(log, r"Buffers Inserted: (\d+)", int)
            result[stage]["sinks"] = field(log, r"number of Sinks: (\d+)", int)
        if stage == "global":
            timing = (path / "global.timing").read_text()
            paths = re.findall(r"Startpoint: (\S+).*?Endpoint: (\S+).*?Path Type: (min|max)",
                               timing, re.DOTALL)
            if {kind for _, _, kind in paths} != {"min", "max"}:
                raise ValueError(f"missing timing paths for {mode}")
            result[stage].update(
                worst_paths={kind: [src, dst] for src, dst, kind in paths},
                instances=field((path / "global.def").read_text(), r"^COMPONENTS (\d+)", int),
                wire_um=field(log, r"Total wirelength: (\d+)", int),
                nets=field(log, r"Routed nets: (\d+)", int),
                overflow=field(log, r"^Total\s+\d+\s+\d+\s+[\d.]+%\s+\d+\s*/\s*\d+\s*/\s*(\d+)", int),
            )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    modes = ("log8", "int8", "bf16", "lse")
    data = {m: collect(args.directory, m, i) for i, m in enumerate(modes)}
    print(json.dumps(data, indent=2))

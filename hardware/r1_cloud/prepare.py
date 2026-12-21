"""Prepare one variant in a fresh disposable AWS HDK checkout."""
import argparse
import os
from pathlib import Path

from hardware.r1_f2.overlay import prepare
from hardware.r1_f2.reference_clock import generate
from hardware.r1_f2.shell_stage import stage

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("hdk", type=Path)
parser.add_argument("variant", choices=["div3", "ref", "half", "ref_h0", "hbm32", "direct32"])
args = parser.parse_args()
native = args.variant in ("hbm32", "direct32")
if native:
    os.environ.update(R1_SHORT="1", R1_BUFFERED="0")
overlay = prepare(args.hdk.resolve(), native=native, direct=args.variant == "direct32")
if args.variant != "div3":
    generate(overlay, args.variant == "half")
print("Simulation directory", overlay)
print("Build directory", stage(overlay))
print("HBM clock recipe", "H0" if args.variant in ("half", "ref_h0", "hbm32", "direct32") else "H2")

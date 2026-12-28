"""Prepare one variant in a fresh disposable AWS HDK checkout."""
import argparse
import os
from pathlib import Path

from hardware.r1_f2.overlay import prepare
from hardware.r1_f2.reference_clock import generate
from hardware.r1_f2.shell_stage import stage

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("hdk", type=Path)
parser.add_argument("variant", choices=["div3", "ref", "half", "ref_h0", "hbm32", "direct32", "direct32_log8",
                                        "direct32_log8_v2", "direct32_log8_v2_b2", "direct32_log8_v2_b4"])
parser.add_argument("--guarded", action="store_true")
parser.add_argument("--wide-scratch", action="store_true")
parser.add_argument("--rope-cache", action="store_true")
args = parser.parse_args()
b4 = args.variant == "direct32_log8_v2_b4"
b2 = args.variant == "direct32_log8_v2_b2"
v2 = b4 or b2 or args.variant == "direct32_log8_v2"
log8 = v2 or args.variant == "direct32_log8"
direct = args.variant == "direct32" or log8
native = args.variant == "hbm32" or direct
if native:
    os.environ.update(R1_SHORT="1", R1_BUFFERED="0")
overlay = prepare(args.hdk.resolve(), native=native, direct=direct, log8=log8, log8_v2=v2,
                  guarded=args.guarded or log8, wide=args.wide_scratch or log8,
                  batch=4 if b4 else (2 if b2 else 1), rope_cache=args.rope_cache)
if args.variant != "div3":
    generate(overlay, args.variant == "half")
print("Simulation directory", overlay)
print("Build directory", stage(overlay))
print("HBM clock recipe", "H0" if native or args.variant in ("half", "ref_h0") else "H2")

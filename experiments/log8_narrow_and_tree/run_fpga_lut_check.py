"""Reproducible $0 Yosys 0.62 Xilinx UltraScale+ (-nodsp) LUT/FF/depth PE comparison.

Runs inside Docker ghcr.io/librelane/librelane:3.0.17 (--network none) on matched
16-PE tiles from experiments/log8_narrow_and_tree/tiles.sv, including BOTH plain
and Yosys `booth`-pass INT8 (with formal/SAT equivalence check on the `booth` pass
against the un-Booth'd RTL!).

Explicit caveats:
  1. Yosys synth_xilinx -family xcup is a Yosys LUT estimate (emits CARRY4 rather
     than native UltraScale+ CARRY8; no Vivado slice packing, routing, or Fmax).
  2. LUT-only (-nodsp) is a constraint we chose; an INT8 FPGA design can use DSP48
     slices, so this says nothing about Log8 vs DSP-based INT8.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SV = "experiments/log8_narrow_and_tree/tiles.sv"
OUT_JSON = ROOT / "docs/research/R2_FPGA_LUT_PE_CHECK.json"
IMAGE = "ghcr.io/librelane/librelane:3.0.17"

CASES: list[tuple[str, str, bool]] = [
    ("tile16_r2_log8_acc29", "tile16_r2_log8_acc29", False),
    ("tile16_fp8_e4m3_q14_acc29", "tile16_fp8_e4m3_q14_acc29", False),
    ("tile16_fp8_e4m3_acc31", "tile16_fp8_e4m3_acc31", False),
    ("tile16_int8_nobooth_acc29", "tile16_int8_booth_acc29", False),
    ("tile16_int8_booth_acc29", "tile16_int8_booth_acc29", True),
    ("tile16_r2_log8_acc32", "tile16_r2_log8_acc32", False),
    ("tile16_fp8_e4m3_acc32", "tile16_fp8_e4m3_acc32", False),
    ("tile16_int8_nobooth_acc32", "tile16_int8_booth_acc32", False),
    ("tile16_int8_booth_acc32", "tile16_int8_booth_acc32", True),
]


def run_docker_yosys(script: str) -> tuple[int, str]:
    cmd = [
        "docker", "run", "--rm", "--network", "none",
        "-v", f"{ROOT}:/work", "-w", "/work",
        "--entrypoint", "yosys", IMAGE, "-p", script,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return res.returncode, res.stdout + "\n" + res.stderr


def verify_booth_equivalence() -> dict[str, bool]:
    """Prove Yosys `booth` pass preserves exact bit-level equivalence on the PE (pe_int8_booth_w, AW=29 & 32)."""
    results: dict[str, bool] = {}
    for aw in (29, 32):
        # Formal SAT equivalence on the single PE (all 16 instances in tile16_int8_booth_acc{29,32} are identical)
        script = (
            f"read_verilog -sv {SV}; "
            f"chparam -set AW {aw} pe_int8_booth_w; "
            f"hierarchy -check -top pe_int8_booth_w; proc; flatten; opt; wreduce; "
            f"equiv_opt -assert booth"
        )
        rc, out = run_docker_yosys(script)
        ok = (rc == 0) and ("Equivalence successfully proven!" in out)
        results[f"pe_int8_booth_w_AW{aw}"] = ok
        if not ok:
            raise RuntimeError(f"Booth equivalence check failed for AW={aw}:\n{out[-600:]}")
    return results


def synth_one(label: str, top: str, use_booth: bool, abc9: bool) -> dict:
    extra = "-family xcup -nodsp -flatten -abc9" if abc9 else "-family xcup -nodsp -flatten"
    pre = f"hierarchy -check -top {top}; proc; flatten; opt; wreduce; booth; " if use_booth else ""
    script = f"read_verilog -sv {SV}; {pre}synth_xilinx {extra} -top {top}; stat; ltp"
    rc, out = run_docker_yosys(script)
    if rc != 0:
        raise RuntimeError(f"Yosys failed on {label} (abc9={abc9}):\n{out[-600:]}")
    st = out.split("Printing statistics.")[-1]

    def cnt(cell: str) -> int:
        m = re.findall(rf"^\s*(\d+)\s+{cell}\b", st, flags=re.M)
        return sum(int(x) for x in m)

    lut_by = {f"LUT{i}": cnt(f"LUT{i}") for i in range(1, 7)}
    luts = sum(lut_by.values())
    carry = cnt("CARRY4") + cnt("CARRY8")
    muxf = cnt("MUXF7") + cnt("MUXF8")
    ffs = sum(int(x) for x in re.findall(r"^\s*(\d+)\s+FD\w+\b", st, flags=re.M))
    dsp = sum(int(x) for x in re.findall(r"^\s*(\d+)\s+DSP\w*\b", st, flags=re.M))
    ml = re.search(r"Longest topological path.*?\(length=(\d+)\)", st)
    ltp = int(ml.group(1)) if ml else None
    return {
        "label": label,
        "top": top,
        "booth_pass": use_booth,
        "abc9": abc9,
        "luts": luts,
        "luts_per_pe": round(luts / 16.0, 2),
        "lut_breakdown": lut_by,
        "carry4": cnt("CARRY4"),
        "carry8": cnt("CARRY8"),
        "carry_total": carry,
        "muxf": muxf,
        "ffs": ffs,
        "dsps": dsp,
        "ltp": ltp,
    }


def main() -> int:
    print("Verifying formal equivalence of Yosys `booth` pass...", flush=True)
    eq = verify_booth_equivalence()
    print("Booth equivalence:", eq, flush=True)

    out_data = {
        "tool": "Yosys 0.62 (ghcr.io/librelane/librelane:3.0.17)",
        "rtl": SV,
        "caveats": [
            "Yosys synth_xilinx -family xcup is a Yosys LUT estimate (emits CARRY4 rather than native UltraScale+ CARRY8; no Vivado packing, routing, or Fmax).",
            "LUT-only (-nodsp) is a constraint we chose; an INT8 FPGA design can use DSP48 blocks, so this says nothing about Log8 vs DSP-based INT8.",
        ],
        "booth_formal_equiv_proven": eq,
        "abc9": [],
        "default": [],
    }
    for mode_key, use_abc9 in (("abc9", True), ("default", False)):
        print(f"\n=== synth_xilinx ({mode_key}) ===", flush=True)
        for label, top, use_booth in CASES:
            row = synth_one(label, top, use_booth, use_abc9)
            out_data[mode_key].append(row)
            print(
                f"{label:28s} | LUTs={row['luts']:5d} ({row['luts_per_pe']:5.1f}/PE) | "
                f"CARRY4={row['carry4']:3d} | MUXF={row['muxf']:4d} | FFs={row['ffs']:3d} | DSP={row['dsps']} | LTP={row['ltp']}",
                flush=True,
            )

    OUT_JSON.write_text(json.dumps(out_data, indent=2) + "\n")
    print(f"\nWrote {OUT_JSON}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

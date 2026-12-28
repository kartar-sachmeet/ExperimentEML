"""Capacity-normalized center8+k2 comparison against the frozen v2 schedule."""

import json
import math

from .system_energy import ARTIFACT, Config, estimate

RESULT = ARTIFACT.with_name("R2_SRAM_PHYSICAL_PNR.json")
MODE = "center8+k2"
BITS = 512 * 64
MACROS = 16
# Published standby scenarios, not active leakage characterizations for FakeRAM.
STANDBY = {
    "45nm_low_power": {
        "mW_bit": 1.2e-3 * 1.2 / 32768,  # 1.2 uA at 1.2 V
        "source": "https://doi.org/10.5897/ijps11.1044",
    },
    "40nm_backup": {
        "mW_bit": 47e-6 / 65536,  # measured 47 nW at 25 C
        "source": "https://doi.org/10.1109/ASSCC.2018.8579327",
    },
}


def compare(power, cell_area_um2, macro_area_um2):
    v2 = json.loads(ARTIFACT.read_text())["v2"]
    proxy = estimate(v2["measured"], MODE)
    assert proxy == v2["system"][MODE]
    bits = proxy["sram_bytes"] * 8
    count = bits / BITS
    ns = 10 * proxy["elapsed_cycles"]
    scalar = v2["measured"]["scalar"]
    logic = cell_area_um2 - MACROS * macro_area_um2
    area = (logic + scalar["area_um2"] + count * macro_area_um2) / 1e6
    # Remove every Macro contribution before replacing logic power. The
    # same scalar, traffic, activity weighting and idle policy apply as v2.
    phases = {}
    for key in ("issue", "overlap"):
        p = power[key]["mW"]
        phases[key] = {
            "mW": [a - b for a, b in zip(p["Total"], p["Macro"])],
            "cycles": 512,
            "area_um2": logic,
        }
    updated = estimate({"log8": phases, "scalar": scalar}, MODE)
    energy = updated["pJ"].copy()
    # Replace just the bank accesses. The physical traces cover simultaneous
    # read/write (issue) and read only (overlap). The difference is a proxy
    # for incremental write cost, including differences in read activity.
    dynamic = {k: sum(v["mW"]["Macro"][:2]) * 10 for k, v in power.items()}
    bank_pj = {
        "read": dynamic["overlap"],
        "write": dynamic["issue"] - dynamic["overlap"],
    }
    counts = {}
    for op, cost in bank_pj.items():
        key = "sram_" + op
        access = proxy[key + "_bytes"]
        counts[op] = (access["weights"] + access["kv"]) / 64
        energy[key] -= counts[op] * 512 * getattr(Config(), op + "_pj_bit")
        energy["bank_" + op] = counts[op] * cost
    assert counts["read"] == proxy["tile_cycles"]
    raw = power["issue"]["mW"]["Macro"][2] / (MACROS * BITS)
    assert math.isclose(raw * BITS, 0.823237, rel_tol=1e-6)
    variants = {}
    for name, rate in {"fakeram": {"mW_bit": raw}, **STANDBY}.items():
        mw = bits * rate["mW_bit"]
        costs = dict(energy, memory_leakage=mw * ns)
        total = sum(costs.values())
        variants[name] = {
            **rate,
            "full_sram_mW": mw,
            "pJ": costs,
            "mJ_token": total / 1e9,
            "change_pct": 100 * (total / proxy["pJ_token"] - 1),
        }
    return {
        "mode": MODE,
        "baseline_mJ_token": proxy["pJ_token"] / 1e9,
        "baseline_mm2": proxy["area_mm2"],
        "sram_bytes": proxy["sram_bytes"],
        "macro_equivalents": count,
        "elapsed_ns": ns,
        "area_mm2": area,
        "logic_um2": logic,
        "bank_accesses": counts,
        "bank_pJ_512b": bank_pj,
        "scenarios": variants,
    }


if __name__ == "__main__":
    result = json.loads(RESULT.read_text())
    print(
        json.dumps(
            compare(result["power"], result["cell_area_um2"], result["macro_area_um2"]),
            indent=2,
        )
    )

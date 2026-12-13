"""Blind numerical recovery benchmarks. Run directly to regenerate the JSON report."""
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eml.ir_mitm_decoder import Layer2GpuMitmDecoder


MATH = {
    "x_plus_one": lambda x,y,z: x+1,
    "neg_x": lambda x,y,z: -x,
    "sum_squares": lambda x,y,z: x*x+y*y,
    "difference_over_sum": lambda x,y,z: (x-y)/(x+y),
    "reciprocal_sum": lambda x,y,z: 1/(x+y),
    "product_successors": lambda x,y,z: (x+1)*(y+1),
    "euclidean_norm": lambda x,y,z: np.sqrt(x*x+y*y),
    "cubic_minus_x": lambda x,y,z: x**3-x,
    "cosh": lambda x,y,z: np.cosh(x),
    "sinh": lambda x,y,z: np.sinh(x),
    "tanh": lambda x,y,z: np.tanh(x),
    "cos": lambda x,y,z: np.cos(x),
    "sin": lambda x,y,z: np.sin(x),
    "softplus": lambda x,y,z: np.log1p(np.exp(x)),
    "log_sum_exp": lambda x,y,z: np.log(np.exp(x)+np.exp(y)),
    "normalized_exp_difference": lambda x,y,z: (np.exp(x)-np.exp(y))/(np.exp(x)+np.exp(y)),
}

PHYSICS = {
    "qm_unitary_phase": lambda x,y,z: np.exp(1j*x),
    "qm_bose_planck": lambda x,y,z: 1/np.expm1(x),
    "qm_fermi_dirac": lambda x,y,z: 1/(np.exp(x)+1),
    "qm_weyl_phase": lambda x,y,z: np.exp(1j*x*y),
    "qm_gaussian_packet": lambda x,y,z: np.exp(-x*x/(2*y)),
    "gr_lorentz_gamma": lambda x,y,z: 1/np.sqrt(1-x*x),
    "gr_schwarzschild_redshift": lambda x,y,z: np.sqrt(1-x/y),
    "gr_relativistic_doppler": lambda x,y,z: np.sqrt((1+x)/(1-x)),
    "gr_hawking_occupation": lambda x,y,z: 1/np.expm1(8*np.pi*x*y),
    "const_fine_structure_3v": lambda x,y,z: x*x/(y*z),
    "const_schwarzschild_radius_3v": lambda x,y,z: (2*x*y)/(z*z),
    "const_planck_mass_3v": lambda x,y,z: np.sqrt(x*z/y),
    "const_planck_length_3v": lambda x,y,z: np.sqrt(x*y/z**3),
    "chem_arrhenius_boltzmann": lambda x,y,z: np.exp(-x/y),
    "chem_morse_potential": lambda x,y,z: (1-np.exp(-x))**2,
    "bio_hill_switch": lambda x,y,z: x*x/(y*y+x*x),
}

CONTROLS = ("erf", "bessel_J0", "gamma", "bring_quintic_root")
SEED = 81947
OUTPUT = Path(__file__).with_name("step3_math_and_physics_decoder_summary.json")


def probes(rng, n):
    return tuple(rng.uniform(lo, hi, n) + 1j*rng.uniform(.01, .07, n)
                 for lo, hi in ((.12,.32), (.34,.59), (.61,.87)))


def graph_record(graph):
    positions = {node: i for i, node in enumerate(graph.nodes)}
    return [{"op": n.op, "value": n.value, "inputs": [positions[a] for a in n.args]}
            for n in graph.nodes]


def main():
    rng = np.random.default_rng(SEED)
    train, held = probes(rng, 5), probes(rng, 7)
    decoder = Layer2GpuMitmDecoder(*train)
    controls = []
    for name in CONTROLS:
        start = perf_counter()
        result = decoder.decode(None, None, None, None, descriptor=name)
        controls.append(dict(name=name, impossible=result.impossible, reason=result.reason,
                             candidates_checked=result.candidates_checked,
                             decode_ms=1000*(perf_counter()-start)))
    decoder.build_bank()
    print(f"{decoder.gpu_backend_used} | {decoder.device_name} | {decoder.bank_size} bank entries "
          f"| build {decoder.bank_build_ms:.1f} ms", flush=True)
    summary = dict(device=decoder.device_name, gpu_backend_used=decoder.gpu_backend_used,
                   bank_build_ms=decoder.bank_build_ms, bank_size=decoder.bank_size,
                   bank_max_cost=decoder.bank_max_cost, seed=SEED, search_probes=len(train[0]),
                   heldout_probes=len(held[0]), controls=controls)
    all_records = []
    for suite, targets in (("math", MATH), ("physics", PHYSICS)):
        records = []
        for name, fn in targets.items():
            values, verification = fn(*train), fn(*held)
            start = perf_counter()
            r = decoder.decode(values, verification, *held)
            record = {k: v for k, v in vars(r).items() if k not in ("ir","dag","dag_godel_id")}
            record.update(name=name, decode_ms=1000*(perf_counter()-start),
                          dag_godel_id=hex(r.dag_godel_id) if r.solved else None,
                          ir=graph_record(r.ir) if r.solved else None)
            records.append(record)
            print(f"{name:34} {'solved' if r.solved else 'miss':6} {record['decode_ms']:9.1f} ms",
                  flush=True)
        summary[suite] = records
        summary[suite+"_solve_pct"] = 100*sum(r["solved"] for r in records)/len(records)
        all_records.extend(records)
    summary["max_eml_dag_size"] = max(r["eml_dag_size"] for r in all_records)
    summary["max_eml_tree_internals"] = max(r["eml_tree_internals"] for r in all_records)
    summary["mean_decode_ms"] = float(np.mean([r["decode_ms"] for r in all_records]))
    OUTPUT.write_text(json.dumps(summary, indent=2, allow_nan=False)+"\n")
    print("Suite       Solved   Max tree gates   Max DAG gates   Mean decode (ms)")
    for suite in ("math","physics"):
        records = summary[suite]
        print(f"{suite:10} {summary[suite+'_solve_pct']:5.1f}% "
              f"{max(r['eml_tree_internals'] for r in records):16,d} "
              f"{max(r['eml_dag_size'] for r in records):15} "
              f"{np.mean([r['decode_ms'] for r in records]):18.1f}")


if __name__ == "__main__":
    main()

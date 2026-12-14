"""Reproduce both inverse searches and write their machine-readable evidence."""
import json
import platform
from pathlib import Path
from time import perf_counter

import numpy as np
import flint
import matter_phototherapy as m

HERE = Path(__file__).resolve().parent


def hardware(info,elapsed):
    devices = []
    for path in sorted(Path("/sys/class/drm").glob("card[0-9]*/device")):
        if (path/"mem_info_vram_total").exists():
            devices.append(dict(pci=path.resolve().name,vendor=(path/"vendor").read_text().strip(),
                                vram_bytes=int((path/"mem_info_vram_total").read_text())))
    return dict(detected=info,drm_memory=devices,host_arch=platform.machine(),
                python=platform.python_version(),numpy=np.__version__,python_flint=flint.__version__,
                measured_end_to_end_seconds=elapsed,
                kinetic_workload=dict(material_trajectories=3072,particles_per_sweep=1024,
                    material_steps=m.STEPS,material_state="two complex128 registers per point",
                    pdt_steps=16,pdt_state="oxygen and accumulated reacted-dose registers"),
                requirements=dict(reference_run="Vulkan compute, shaderFloat64, shaderInt64, "
                    "native eml-core-rs and a host CPU with FLINT for Arb enclosures.",
                    scale_out="For spatial transport PDEs, budget memory for spatial fields, "
                    "stencil halos, mesh topology and checkpoint buffers; measure bandwidth and convergence.",
                    closed_loop="A future dosimetry bench requires calibrated light and oxygen sensors, "
                    "timestamped acquisition, monitored optical power, independent shutoff and bounded latency. "
                    "No sensor or device controller was tested."),
                architecture_proposal=dict(name="Proposal F — reconfigurable CGRA / streaming wavefront array",
                    status="Unbuilt architecture hypothesis",
                    datapath="Stream DAG levels through fp64 arithmetic tiles; implement EXP2/LOG2, "
                    "base conversion, range reduction and explicit exceptional-value reporting.",
                    state="Keep ping-pong state registers and per-trajectory parameters on chip. "
                    "Fuse each time step and spill only requested checkpoints.",
                    verification="Compare latency, error, energy and sustained points/s against Radeon. "
                    "Keep directed-rounding interval certification on the host."))


def main():
    info = m.native.gpu_info()
    if not (info["vulkan_available"] and info["fp64"] and "NAVI14" in info["device_name"]):
        raise RuntimeError(f"Radeon Vulkan fp64 benchmark unavailable: {info}")
    start = perf_counter()
    alloys = [m.alloy_run(a) for a in m.ALLOYS]
    pdt = m.inverse_search()
    timing = perf_counter()-start
    report = dict(model_grade="MEAN_FIELD_RATE_THEORY_SIMULATION",
        certification=dict(grade="CERTIFIED_ARB_256B",bits=256,
            scope="Reduced-model equilibria, continuous-time Jacobian eigenvalues and response enclosures "
            "over mu_eff in [0.85,1.15] times nominal and up to 20% selectivity drop (healthy_uptake in "
            "[0.07, 0.0875]). All other phantom parameters are fixed."),
        gpu=info,alloys=alloys,pdt=pdt,circuit_sharing=m.sharing(),
        model_parameters=dict(KB_eV_K=m.KB,T_ref_K=m.T_REF,
            vacancy_threshold=m.THRESHOLD,production_per_normalized_flux=.001,
            nominal_mu_per_cm=m.MU,healthy_relative_uptake=m.HEALTHY_UPTAKE,
            oxygen_floor=m.O_FLOOR,perfusion=m.PERFUSION,buildup=m.BETA,hill_exponent=4),
        scope="Reduced experimental regimes and a dimensionless synthetic optical phantom; "
              "no calibrated clinical controls or measured alloy operating limits.")
    for name,value in (("matter_phototherapy_report.json",report),("hardware_profile.json",hardware(info,timing))):
        (HERE/name).write_text(json.dumps(value,indent=2,allow_nan=False)+"\n")
    print(f"{info['device_name']} | three 1024-point sweeps | {timing:.2f} s")
    for r in alloys:
        print(r["parameters"]["name"],sum(w["T_min_heal_K"] is not None for w in r["windows"]),
              "of 32 sampled fluxes have windows; max GPU/CPU error",r["max_gpu_cpu"])
    print("PDT robust feasible counts",[(r["depth_mm"],r["feasible_count"]) for r in pdt["depth_results"]])
    print("Continuous slab feasible count",pdt["continuous_depth_window"]["feasible_count"],
          "max GPU/CPU error",pdt["max_gpu_cpu"])


if __name__=="__main__":
    main()

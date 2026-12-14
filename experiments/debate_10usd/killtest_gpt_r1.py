"""Read-only native probes; only the sibling Round 1 report is written."""
import ctypes
import json
import math
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "experiments"
SRC = ROOT / "eml-core-rs/src"
sys.path[:0] = [str(SRC.parent), str(EXP)]
import eml_core_rs as native
from run_exp4_hardware_lns_stress import build_realistic_inputs

TARGETS = [str(p.relative_to(ROOT)) for p in [
    *(SRC / name for name in ("gpu.rs", "dagn.rs", "continuous.rs", "continuous_train.rs")),
    *(EXP / name for name in ("run_exp3_continuous_rtx_tiled.py",
                              "run_exp4_hardware_lns_stress.py", "run_exp5_gate0_positive_cone_audit.py"))]]


def plan(info):
    data = int(info["godel_hex"], 16)
    wire = data.to_bytes((data.bit_length()+7)//8, "little")
    assert wire[-1] == 1
    values = []
    v = shift = 0
    for byte in wire[:-1]:
        v |= (byte & 127) << shift
        if byte & 128:
            shift += 7
        else:
            values.append(v)
            v = shift = 0
    n, g = values[:2]
    assert (n, g) == (info["num_vars"], info["dag_gates"])
    ops = list(zip(values[2:2+2*g:2], values[3:2+2*g:2]))
    return n, ops, values[2+2*g:]


def liveness(info):
    n, ops, roots = plan(info)
    birth = [0]*(n+1)
    for a,b in ops:
        birth.append(1+max(birth[a], birth[b]))
    last = birth.copy()
    for i,(a,b) in enumerate(ops, n+1):
        last[a] = max(last[a],birth[i])
        last[b] = max(last[b],birth[i])
    for reg in roots:
        last[reg] = max(birth)+1
    starts, ends = Counter(birth), Counter(last)
    live = peak = 0
    for level in range(max(last)+1):
        live += starts[level]
        peak = max(peak,live)
        live -= ends[level]
    assert live == 0 and max(birth) == info["wavefront_depth"]
    size = len(birth)
    return dict(gates=len(ops), logical_registers=size, complex_payload_bytes_per_ray=16*size,
                allocated_four_planes_bytes_per_ray=32*(size+len(roots)), levels=max(birth),
                exact_reusable_slots=peak, reused_four_planes_bytes_per_ray=32*(peak+len(roots)),
                snapshots_extra_bytes_per_ray=16*len(roots),
                slot_model="Interval coloring with level-parallel reads/writes. Recycle only after a barrier; roots live through gather. Forward eval, no backward tape.")


def renderer():
    # The middle rays straddle a ranking tie. A nearly clear front sphere and
    # a dense rear sphere differ in both optical weight and emitted color.
    spheres = np.array([[-.12,0,0,1,-4,2,-2,-2],[.12,0,.1,1,.5,-2,-2,2]])
    def render(data,k):
        return native.continuous_rtx_tiled_render(data,width=32,height=1,fov=.06,
                   top_k=k,precision_mode="cpu_fp64")[0][0]
    one, full, reverse = render(spheres,1),render(spheres,2),render(spheres[::-1],2)
    delta = lambda x:float(np.max(abs(x[16]-x[15])))
    assert delta(one)>10*delta(full) and np.allclose(full,reverse)
    return dict(top1_boundary_RGBA_jump=delta(one),full_boundary_RGBA_jump=delta(full),
                max_transmittance_error=float(np.max(abs(one[:,3]-full[:,3]))),
                full_permutation_error=float(np.max(abs(full-reverse))),
                T_range=[float(one[:,3].min()),float(one[:,3].max())],
                interpretation="Depth order is respected for distinct depths after selection. The discontinuity is at the per-ray score cutoff, not a screen-tile seam. T remains bounded; omitted extinction biases T relative to the full scene.")


def dyadic_roots(n,ops):
    """Identify real builder subgraphs by their ordered child pairs, not by numeric proximity."""
    ids={pair:i for i,pair in enumerate(ops,n+1)}
    def gate(l,r): return ids[l,r]
    def exp(x): return gate(x,0)
    def ln(x): return gate(0,exp(gate(0,x)))
    e=exp(0)
    zero=gate(0,exp(e))
    two=gate(0,exp(gate(ln(gate(0,e)),e)))
    l2=ln(two)
    def om(x): return gate(zero,exp(x))
    def neg(x): return om(gate(l2,exp(om(x))))
    anchor=exp(neg(exp(e)))
    def subpos(x,y): return gate(ln(x),exp(y))
    def add(x,y):
        if x==zero: return y
        if y==zero: return x
        p=ln(gate(x,anchor))
        return subpos(p,subpos(subpos(p,x),y))
    replacements={}
    for target in (.18,.45,.9189385332046728):
        frac=target
        acc=step=zero
        for k in range(1,47):
            step=add(step,neg(l2))
            frac*=2
            if frac>=1:
                acc=add(acc,exp(step))
                frac-=1
            if k==24: prefix=acc
        replacements[acc]=(prefix,target)
    return replacements


def gate0(info):
    n,ops,roots=plan(info)
    inputs=build_realistic_inputs(512)["rtx"]
    golden,diag=native.continuous_hardware_eval(inputs,model="rtx",p0=3,hw_mode="fp32_sfu")
    replacements=dyadic_roots(n,ops)
    # glibc f32 exp2/log2, with all arithmetic rounded like the Rust CPU path.
    lib=ctypes.CDLL("libm.so.6")
    for f in (lib.exp2f,lib.log2f):
        f.argtypes=[ctypes.c_float]; f.restype=ctypes.c_float
    f32=lambda v:ctypes.c_float(v).value
    def replay(mode):
        row=inputs[0]
        vals=[1.,*map(f32,row)]
        wanted=set(roots)
        for i in range(len(ops)+n,n,-1):
            if i not in wanted: continue
            if i in replacements and mode!="original":
                if mode=="24bit": wanted.add(replacements[i][0])
            else: wanted.update(ops[i-n-1])
        dependent=[False]+[True]*n
        hits=Counter()
        for i,(l,r) in enumerate(ops,n+1):
            dep=dependent[l] or dependent[r]
            if i not in wanted: val=0.
            elif i in replacements and mode!="original":
                short,target=replacements[i]
                val=vals[short] if mode=="24bit" else f32(target)
            else:
                a,b=vals[l],vals[r]
                if b<=0:
                    hits[("input_dependent" if dependent[r] else "constant")+("_zero" if b==0 else "_negative")]+=1
                val=f32(lib.exp2f(f32(a*f32(math.log2(math.e))))-
                        f32(lib.log2f(max(b,1e-38))*f32(math.log(2))))
            vals.append(val);dependent.append(dep)
        return np.array([vals[r] for r in roots]),dict(hits)
    out,hits=replay("original")
    assert np.max(abs(out-golden[0]))<1e-6
    alternatives={}
    for mode in ("24bit","rounded_literal"):
        v,h=replay(mode)
        alternatives[mode]=dict(row0_hits=h,max_output_delta=float(max(abs(v-out))))
    exact,ref=native.continuous_hardware_eval(inputs,model="rtx",p0=3,hw_mode="fp64")
    return dict(exp4_native_512_rows=diag,fp64_stats=ref,max_native_output_delta=float(np.max(abs(golden-exact))),
                row0_original_hits=hits,row0_replay_max_error=float(max(abs(out-golden[0]))),
                alternatives=alternatives,rounded_literal_scope="Three correctly rounded literal anchors supplied as new leaves; changes pure-one representation. 24bit actually rewires to each original accumulator prefix and prunes dead gates.",
                exp5_scope="The separate Gate-0 experiment calls hw_mode=fp64. It does not certify fp32 behavior.")


def main():
    info=native.continuous_suite_info(2,2,5)
    stats=liveness(info["rtx"])
    lm=native.continuous_causal_lm_info(4,8,16)
    stats["lm"]={k:lm[k] for k in ("dag_gates","num_vars","num_outputs","wavefront_depth")}
    stats["lm"]["four_planes_plus_gather_bytes_per_point"]=32*(lm["dag_gates"]+lm["num_vars"]+1+lm["num_outputs"])
    cuda=native.cuda_kernel_source()
    train=(SRC/"continuous_train.rs").read_text()
    gpu=(SRC/"gpu.rs").read_text()
    assert "double re,im" in cuda and "eml_cuda_wavefront_step_f64" in cuda
    assert all(op not in cuda for op in ("__expf(","__logf(","__exp2f(","__log2f("))
    assert "thread::scope" in train and "let mut w = vec![0; 4 * plane]" in gpu
    def item(i,claim,probe,metric,fix,severity):
        return dict(id=f"CA-GPT-{i}",claim_attacked=claim,executable_witness=f"killtest_gpt_r1.py::{probe}",
                    measured_metric_before=metric,severity=severity,proposed_fix=fix)
    cas=[item(1,"Every logical gate needs a permanent physical slot.", "liveness",stats,
              "Color closed wavefront lifetimes, keep tagged complex reference and specialize certified positive-real plans. Four global u64 planes are not CUDA local-memory spills; use Nsight counters before attributing cache misses.","HIGH"),
         item(2,"Exp3/4 fp32_sfu measures native GPU SFU throughput.","main",
              dict(backend=info["gpu"],native_fp32_entrypoints=0,peak_fp32_TFLOPS=82.58,peak_fp64_TFLOPS=1.29,
                   nominal_arithmetic_ratio=64,global_bytes_per_gate_two_reads_one_write=dict(tagged=96,real_fp32=12),
                   speedup="Unmeasured. The 64:1 ratio concerns arithmetic peak; exp/log, kernel launches, memory, masking and dispatch shape determine gates/s. No evidence establishes a 30–64x speedup."),
              "Add real-f32 NVRTC and Vulkan specialization with domain flags and fp64 fallback; compare synchronized gates/s, SFU utilization, local loads/stores, DRAM bytes and end-to-end time.","CRITICAL"),
         item(3,"Top-k selection preserves full-scene attenuation at selection boundaries.","renderer",renderer(),
              "Order retained spheres by depth with deterministic tie-breaking. Rank and bound discarded optical thickness using density as well as distance; adapt k until the tail budget holds.","HIGH"),
         item(4,"The 46-term constants account for exactly 36 harmless fp32 clamps; 24 terms guarantee none.","gate0",
              gate0(native.continuous_suite_info(2,2,3)["rtx"]),
              "Record offending right-child IDs and source dependence before clamping. Use a precision-specific constant DAG and stable small-opacity primitives. Reject or replay unresolved rows; test native device parity separately.","HIGH")]
    thesis=dict(recommended_gpus=["RTX 4090","RTX 4090","H100 PCIe"],gpu_hours=6.0,estimated_cost_usd=9.34,
        safety_cap_usd=9.50,workload_split={"4090-A":"2h native f32 vs tagged f64, Nsight counters",
          "4090-B":"2h matched-seed render seams and Gate-0 replay, cuda parity",
          "H100 PCIe":"2h tagged fp64 control and real-only/slot-reuse ablation"},
        comparisons=[{"configuration":name,"hours_each":hours,"gpu_count":len(rates),"hourly_unit_prices":rates,
            "gpu_cost_usd":round(sum(rates)*hours,2)} for name,hours,rates in [
            ("3x4090",3.5,[.89]*3),("2x4090+A100 PCIe",2.4,[.89,.89,2.09]),("2x4090+H100 PCIe",2,[.89,.89,2.89]),("H100 PCIe only",3.2,[2.89])]],
        preflight="No rental authorized or made. Start clocks only after code, container and fixtures are staged. Include startup and teardown in hours. Check checkout price and storage; shorten leases if forecast total exceeds $9.50. Terminate pods and remove billable volumes. Without the f32 kernel, defer the second 4090.",
        expected_deliverables=["GPU trace proving kernel/backend identity","paired error and Gate-0 counts","gates/sec and bytes/gate by precision, plan and device","spend ledger and stop times"],
        sources=["https://www.runpod.io/articles/guides/top-cloud-gpu-providers","https://images.nvidia.com/aem-dam/Solutions/geforce/ada/nvidia-ada-gpu-architecture.pdf","https://specdb.mudol.app/en/gpu/nvidia-geforce-rtx-4090"])
    report=dict(round=1,agent="codex-1",model_family="gpt-codex",targets_audited=TARGETS,counterarguments=cas,ten_dollar_gpu_thesis=thesis)
    path=Path(__file__).with_name("round1_gpt_audit_and_thesis.json")
    path.write_text(json.dumps(report,allow_nan=False,indent=2)+"\n")
    assert json.loads(path.read_text())==report
    print(path)


if __name__=="__main__":
    main()

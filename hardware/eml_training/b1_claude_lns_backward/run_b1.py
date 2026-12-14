"""End-to-end B1 run: build the workload, drive the CXXRTL model through STEP
commands, compare every word bit-exactly with the golden model, and compare the
trajectory with fp64 PyTorch autograd / AdamW. Writes train_result.json."""
from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path

import numpy as np

import lns_oracle as O
import workload as WL

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def bench_input(P, hp, steps, path):
    comp = P["comp"]
    S, w0 = WL.init_slots(P)
    lines = ["cfg %d %d %d %d %d %d %d %x %x %d %d %d" % (
        len(comp["prog"]), P["nw"], hp["k1"], hp["k2"], hp["kwd"], hp["wd_en"], hp["llr"],
        hp["eps_w"], O.f36_from_float(1.0), steps, WL.N_LANES, WL.NCTX)]
    lines.append("prog %d" % len(comp["prog"]))
    lines += ["%x" % wd for wd in comp["prog"]]
    leaf = [s for s in range(P["nw"], comp["pool_base"])]
    lines.append("slots %d" % (S.shape[0] * len(leaf)))
    for smp in range(S.shape[0]):
        lane, ctx = divmod(smp, WL.NCTX)
        for s in leaf:
            lines.append("%d %d %d %x" % (lane, ctx, s, int(S[smp, s])))
    lines.append("w %d" % P["nw"])
    lines += ["%x" % int(v) for v in w0]
    Path(path).write_text("\n".join(lines) + "\n")


def parse_output(path):
    recs, cur = [], None
    for line in Path(path).read_text().split("\n"):
        t = line.split()
        if not t:
            continue
        if t[0] == "step":
            cur = dict(step=int(t[1]), cycles=int(t[3]), fwd=int(t[5]), bwd=int(t[7]), red=int(t[9]),
                       adam=int(t[11]), bc=int(t[13]), flags=int(t[15]), t=int(t[17]))
            recs.append(cur)
        elif t[0] in ("loss", "W", "M", "V", "G"):
            cur[t[0]] = np.array([int(x, 16) for x in t[1:]], dtype=np.int64)
        elif t[0] in ("init_cycles", "total_cycles"):
            recs.append({t[0]: int(t[1])})
    return recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=WL.HP["steps"])
    ap.add_argument("--bench", default=str(HERE / "train_bench"))
    ap.add_argument("--out", default=str(HERE / "train_result.json"))
    a = ap.parse_args()
    hp = WL.hyper()
    P = WL.make_problem()
    inp, outp = HERE / "bench_in.txt", HERE / "bench_out.txt"
    bench_input(P, hp, a.steps, inp)
    t0 = time.time()
    subprocess.run([a.bench, str(inp), str(outp)], check=True, cwd=str(ROOT))
    t_sim = time.time() - t0
    recs = parse_output(outp)
    steps = [r for r in recs if "step" in r]
    init_cycles = next(r["init_cycles"] for r in recs if "init_cycles" in r)
    t0 = time.time()
    m, hist = WL.golden_train(P, a.steps, hp)
    t_gold = time.time() - t0
    mism = dict(loss=0, G=0, W=0, M=0, V=0)
    for r, g in zip(steps, hist):
        mism["loss"] += int(np.sum(r["loss"] != g["loss_words"]))
        mism["G"] += int(np.sum(r["G"] != g["G"]))
        mism["W"] += int(np.sum(r["W"] != g["W_after"]))
        mism["M"] += int(np.sum(r["M"] != g["M"]))
        mism["V"] += int(np.sum(r["V"] != g["V"]))
    words = len(steps) * (WL.N_LANES * WL.NCTX + 4 * P["nw"])
    # fp64 checks at the hardware's own weights each step
    grad_elem, grad_elem_all, grad_norm, loss_rel, mean_loss_rel = 0.0, 0.0, 0.0, 0.0, 0.0
    hw_loss = []
    w_before = O.f36_to_float(hist[0]["W_before"])
    for r, g in zip(steps, hist):
        W = w_before
        lv, gr = WL.torch_loss_grad(P, W)
        hl = O.f36_to_float(r["loss"])
        hg = O.f36_to_float(r["G"])
        sel = np.abs(gr) > 1e-3 * np.abs(gr).max()
        grad_elem = max(grad_elem, float(np.max(np.abs(hg - gr)[sel] / np.abs(gr)[sel])))
        grad_elem_all = max(grad_elem_all, float(np.max(np.abs(hg - gr) / np.abs(gr))))
        grad_norm = max(grad_norm, float(np.linalg.norm(hg - gr) / np.linalg.norm(gr)))
        loss_rel = max(loss_rel, float(np.max(np.abs(hl - lv) / np.abs(lv))))
        mean_loss_rel = max(mean_loss_rel, float(abs(hl.mean() - lv.mean()) / lv.mean()))
        hw_loss.append(float(hl.mean()))
        w_before = O.f36_to_float(r["W"])
    hw_loss = np.array(hw_loss)
    tl, tw = WL.torch_adamw(P, a.steps)
    res = dict(
        workload=dict(model="tropical signed-LSE EML-LM head (eml-core-rs build_continuous_causal_lm_dag head) with in-DAG cross-entropy",
                      d_model=WL.D_MODEL, vocab=WL.VOCAB, gates=len(P["comp"]["gates"]), program_words=len(P["comp"]["prog"]),
                      slots=P["comp"]["nslots"], trainable_weights=P["nw"], lanes=WL.N_LANES, contexts=WL.NCTX,
                      samples=WL.N_LANES * WL.NCTX, data_seed=8, input_scale=WL.H_SCALE,
                      label_counts=np.bincount(P["y"], minlength=WL.VOCAB).tolist()),
        hyper=dict(beta1="1-2^-%d" % hp["k1"], beta2="1-2^-%d" % hp["k2"], lr=hp["lr"], lr_log2_q824=hp["llr"],
                   eps=hp["eps"], lr_times_wd="2^-%d" % hp["kwd"], steps=a.steps),
        bit_exact=dict(word_mismatches=mism, words_compared=words, steps=len(steps)),
        fp64=dict(max_grad_rel_err_significant=grad_elem, max_grad_rel_err_all_elements=grad_elem_all,
                  max_grad_normwise_rel_err=grad_norm, max_per_sample_loss_rel_err=loss_rel,
                  max_batch_loss_rel_err=mean_loss_rel,
                  significant_definition="|g_ref| > 1e-3 * max|g_ref| at that step",
                  final_weight_max_abs_diff_vs_torch_adamw=float(np.max(np.abs(O.f36_to_float(steps[-1]["W"]) - tw[-1]))),
                  torch_loss_curve=[round(float(x), 6) for x in tl]),
        training=dict(hw_loss_curve=[round(float(x), 6) for x in hw_loss],
                      loss_ratio_first_over_step25=float(hw_loss[0] / hw_loss[min(24, len(hw_loss) - 1)]),
                      loss_ratio_first_over_last=float(hw_loss[0] / hw_loss[-1]),
                      monotone_decreasing=bool(np.all(np.diff(hw_loss) < 0)),
                      flags_last=steps[-1]["flags"]),
        cycles=dict(init_broadcast=init_cycles, per_step=steps[0]["cycles"], fwd=steps[0]["fwd"], bwd=steps[0]["bwd"],
                    reduce=steps[0]["red"], adam=steps[0]["adam"], broadcast=steps[0]["bc"],
                    all_steps_equal=len({s["cycles"] for s in steps}) == 1, total_training=int(sum(s["cycles"] for s in steps))),
        wall=dict(cxxrtl_seconds=round(t_sim, 2), golden_seconds=round(t_gold, 2)),
    )
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(dict(bit_exact=res["bit_exact"], fp64={k: v for k, v in res["fp64"].items() if k != "torch_loss_curve"},
                          train={k: v for k, v in res["training"].items() if k != "hw_loss_curve"}, cycles=res["cycles"],
                          wall=res["wall"]), indent=1))


if __name__ == "__main__":
    main()

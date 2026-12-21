"""Real R1 layer-zero projection backward on CPU, existing B1 update in Verilator."""
import json
import subprocess
import sys
from pathlib import Path
from time import perf_counter
import numpy as np
import torch
from hardware.r1_training import bench
from experiments.eml_lm_scaling.optimizer import HardwareOptimizerEmulation as Optimizer


def train(binary):
    hashes = {}
    lib = bench.build()
    name, x, w, bias, target = next(row for row in bench.inputs(hashes) if row[0].endswith("k_proj"))
    cfg = dict(lr=2**-10, k1=3, k2=5, k_wd=17, eps=2**-24)
    m = np.zeros_like(w)
    v = np.zeros_like(w)
    steps = []
    # The existing step does an SGD update on a temporary copy. Discard that
    # update and independently issue the matched dW to the B1 optimizer.
    for t in (1, 2):
        tmp = w.copy()
        (y, dx, g, loss), ns = bench.step(lib, "eml", x, tmp, bias, target)
        errors = bench.check((y, dx, g, loss, tmp), bench.reference(x,w,bias,target))
        raw = np.stack([w,g,m,v],axis=-1).tobytes()
        start = perf_counter()
        data = subprocess.run([binary, str(t)], input=raw, stdout=subprocess.PIPE, check=True).stdout
        elapsed = perf_counter()-start
        result = np.frombuffer(data, np.uint32).reshape(*w.shape,4)
        wn, mn, vn = [result[:,:,i].copy().view(np.float32) for i in range(3)]
        row = dict(w=w, g=g, m=m, v=v, t=t, w_next=wn, m_next=mn, v_next=vn)
        Optimizer.verify_trace([row], cfg)
        steps.append(dict(step=t, loss=float(loss), gradient_check=errors,
                          forward_ns=ns["forward"], backward_ns=ns["backward"],
                          optimizer_cycles=int(result[:,:,3].sum()), simulation_seconds=elapsed,
                          verified_words=int(3*w.size), changed=int((wn!=w).sum())))
        w,m,v = wn,mn,vn
    final = float(bench.reference(x,w,bias,target)[3])
    if not final < steps[0]["loss"]:
        raise ArithmeticError("no loss improvement")
    return dict(name=name, shape=w.shape, input_hashes=hashes, token_ids=bench.IDS,
                optimizer=cfg, steps=steps, final_loss=final, seed=42)


if __name__ == "__main__":
    Path("docs/research/r1_local/training.json").write_text(
        json.dumps(train(sys.argv[1]), indent=2,allow_nan=False)+"\n")

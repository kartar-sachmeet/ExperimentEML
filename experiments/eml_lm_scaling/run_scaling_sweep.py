"""Run with python -m experiments.eml_lm_scaling.run_scaling_sweep --help."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import itertools
import json
import math
from pathlib import Path
import time

import torch
from torch.nn import functional as F

from .corpus import benchmark_documents, local_documents, pack
from .models import (
    StandardTransformerLM,
    StandardTransformerLM_MuP,
    PureEMLLM,
    PureEMLLM_ShiftAdamW,
    LogMuP_PureEML_LM,
    LogMuP_ExactAttention_LM,
    LogMuP_PureEML_LM_ShiftAdamW,
    Shape,
    counts,
    ladder,
)
from .optimizer import HardwareOptimizerEmulation, ROM
from .scaling_fit import fit_scaling, frontier, HardwareCostModel, compute_optimal, optimizer_exponent_comparison

DEFAULT_ARCHS = ["StandardTransformerLM", "PureEMLLM", "PureEMLLM_ShiftAdamW"]
MODELS = {
    c.__name__: c
    for c in (
        StandardTransformerLM,
        StandardTransformerLM_MuP,
        PureEMLLM,
        PureEMLLM_ShiftAdamW,
        LogMuP_PureEML_LM,
        LogMuP_ExactAttention_LM,
        LogMuP_PureEML_LM_ShiftAdamW,
    )
}
MICRO = [Shape(8,16,1,2),Shape(12,24,1,2),Shape(16,32,1,2)]


def train_run(corpus, shape, architecture, budgets, *, seed, stream_seed, batch, val_tokens, device, lr=2**-10, grad_clip=0.0, fixed_lr=None, halve_after=()):
    budgets = sorted(set(budgets))
    context = corpus.manifest["context"]
    if not budgets or any(d<=0 or d%context for d in budgets):
        raise ValueError("checkpoints must be positive whole windows")
    # All checkpoints except the final one must be at a full optimizer update.
    if any(d%(batch*context) for d in budgets[:-1]):
        raise ValueError("intermediate checkpoint would change optimizer batch size")
    if halve_after:
        if fixed_lr is None or architecture not in ("StandardTransformerLM", "LogMuP_PureEML_LM_ShiftAdamW"):
            raise ValueError("halving requires an explicit rate on the paired dense or shift arm")
        if (list(halve_after) != sorted(set(halve_after)) or
                any(d <= 0 or d >= budgets[-1] or d % (batch * context) for d in halve_after)):
            raise ValueError("halving points must be increasing full batches inside the run")
        if architecture.endswith("ShiftAdamW") and fixed_lr * 2**-len(halve_after) < 2**-31:
            raise ValueError("halving exceeds the hardware shift range")
    torch.manual_seed(seed)
    model = MODELS[architecture](shape).to(device)
    is_logmup = isinstance(model, LogMuP_PureEML_LM)
    is_shift_opt = architecture in ("PureEMLLM_ShiftAdamW", "LogMuP_PureEML_LM_ShiftAdamW")
    target_shift = 5 + max(0, int(round(0.5 * math.log2(max(1.0, shape.width / 48.0))))) if is_logmup else None
    init_lr = (2.0 ** (-target_shift)) if is_logmup else lr
    # Explicit fixed rates override both MuP parameter groups and LogMuP warmup.
    if fixed_lr is not None:
        init_lr = fixed_lr
    if architecture == "StandardTransformerLM_MuP" and fixed_lr is None:
        lr_emb = 2.0 ** -9
        lr_hid = lr_emb * min(1.0, 32.0 / float(shape.width))
        emb_params = list(model.embedding.parameters())
        emb_ids = {id(p) for p in emb_params}
        hid_params = [p for p in model.parameters() if id(p) not in emb_ids]
        optimizer = torch.optim.AdamW(
            [{"params": emb_params, "lr": lr_emb}, {"params": hid_params, "lr": lr_hid}],
            betas=(1 - 2**-3, 1 - 2**-5),
            eps=2**-24,
            weight_decay=2**-17 / lr_emb,
        )
    elif is_shift_opt:
        optimizer = HardwareOptimizerEmulation(model.parameters(), lr=init_lr)
    else:
        optimizer = torch.optim.AdamW(
            model.parameters(),
            lr=init_lr,
            betas=(1 - 2**-3, 1 - 2**-5),
            eps=2**-24,
            weight_decay=2**-17 / init_lr,
        )
    train_iter = corpus.batches("train",budgets[-1],batch,stream_seed)
    consumed,seconds,steps = 0,0.,0
    records = []
    for x,y in train_iter:
        if torch.device(device).type=="cuda":
            torch.cuda.synchronize()
        start = time.perf_counter()
        if consumed in halve_after:
            for group in optimizer.param_groups:
                group["lr"] *= 0.5
                # Keep the per-update weight decay equal to B1's fixed 2^-17.
                if architecture == "StandardTransformerLM":
                    group["weight_decay"] *= 2
        if is_logmup and fixed_lr is None:
            step_idx = steps + 1
            cur_shift = target_shift + max(0, 2 - (step_idx + 3) // 4)
            cur_lr = 2.0 ** (-cur_shift)
            for g in optimizer.param_groups:
                g["lr"] = cur_lr
        x,y = x.to(device),y.to(device)
        optimizer.zero_grad(set_to_none=True)
        loss = F.cross_entropy(model(x).flatten(0,1),y.reshape(-1))
        if not torch.isfinite(loss):
            raise ArithmeticError("nonfinite training loss")
        loss.backward()
        if architecture == "StandardTransformerLM_MuP":
            torch.nn.utils.clip_grad_norm_(model.parameters(), grad_clip if grad_clip > 0.0 else 1.0)
        elif grad_clip > 0.0 and architecture == "StandardTransformerLM":
            torch.nn.utils.clip_grad_norm_(model.parameters(), grad_clip)
        optimizer.step()
        if torch.device(device).type=="cuda":
            torch.cuda.synchronize()
        seconds += time.perf_counter()-start
        consumed += y.numel()
        steps += 1
        if consumed in budgets:
            model.eval()
            nll = 0.
            with torch.no_grad():
                for vx,vy in corpus.batches("val",val_tokens,batch,stream_seed):
                    logits = model(vx.to(device))
                    nll += F.cross_entropy(logits.flatten(0,1).double(),vy.to(device).reshape(-1),reduction="sum").item()
            nll /= val_tokens
            if not math.isfinite(nll):
                raise ArithmeticError("nonfinite validation loss")
            records.append(dict(architecture=architecture,seed=seed,stream_seed=stream_seed,shape=asdict(shape),
                                **counts(model),device=str(device),device_name=torch.cuda.get_device_name() if torch.device(device).type=="cuda" else "CPU",
                                D=consumed,steps=steps,context=context,val_tokens=val_tokens,
                                val_nll_nats=nll,BPB=nll/math.log(2),train_seconds=seconds))
            print(f"[B3] arch={architecture} N={records[-1]['N_total']} seed={seed} D={consumed} steps={steps} val_nll={nll:.4f} BPB={nll/math.log(2):.4f} sec={seconds:.2f}", flush=True)
            model.train()
    return records


def design_fits(rows, bootstrap):
    result = {}
    for arch in sorted({r["architecture"] for r in rows}):
        group = [r for r in rows if r["architecture"]==arch]
        budgets = sorted({r["D"] for r in group})
        fits = {}
        for name,values,joint in [(f"D={d}",[r for r in group if r["D"]==d],False) for d in budgets]+[("joint",group,True)]:
            try:
                fits[name] = fit_scaling(values,joint,bootstrap)
            except ValueError as e:
                fits[name] = dict(status="insufficient evidence",reason=str(e))
        result[arch] = fits
    return result


def apply_costs(rows, calibration):
    """Require explicit counters keyed by model, seed, N, D and platform. No dense-FLOP proxies."""
    models = {k:HardwareCostModel(platform=k,**v) for k,v in calibration["platforms"].items()}
    lookup = {(r["architecture"],r["seed"],r["N_total"],r["D"]):r for r in rows}
    costs = {}
    for item in calibration["runs"]:
        key = tuple(item[k] for k in ("architecture","seed","N_total","D"))
        if key not in lookup:
            continue
        r = lookup[key]
        m = models[item["platform"]]
        if "measurement" in item:
            sample = item["measurement"]
            seconds,joules,ops = (sample[k] for k in ("seconds","joules","operations"))
            if not all(math.isfinite(x) and x>0 for x in (seconds,joules,ops)) or not sample["source"]:
                raise ValueError("incomplete measured energy/time record")
            values = dict(platform=m.platform,provenance=sample["source"],seconds=seconds,joules=joules,
                          operations=ops,cloud_USD=seconds*m.usd_per_hour/3600,kind="measured")
        else:
            values = dict(**m.evaluate(**item["counters"]),kind="counter-based model")
        record = dict(**values,architecture=key[0],seed=key[1],N_total=key[2],
                      D=key[3],val_nll_nats=r["val_nll_nats"],operation_unit=item["operation_unit"])
        costs.setdefault((m.platform,key[0],item["operation_unit"]),[]).append(record)
    return [dict(platform=k[0],architecture=k[1],operation_unit=k[2],curves={metric:frontier(v,metric)
                 for metric in ("operations","joules","cloud_USD")}) for k,v in costs.items()]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",required=True,type=Path)
    ap.add_argument("--micro",action="store_true")
    ap.add_argument("--rungs",nargs="+",type=int,help="zero-based indices")
    ap.add_argument("--architectures",nargs="+",choices=MODELS,default=DEFAULT_ARCHS)
    ap.add_argument("--seeds",nargs="+",type=int,default=[7])
    ap.add_argument("--budgets",nargs="+",type=int,default=[8192,16384,32768])
    ap.add_argument("--batch",type=int,default=4)
    ap.add_argument("--context",type=int,default=32)
    ap.add_argument("--val-tokens",type=int,default=2048)
    ap.add_argument("--stream-seed",type=int,default=73)
    ap.add_argument("--device",default="cpu",choices=["cpu","cuda"])
    ap.add_argument("--dense-math",choices=["ieee","tf32"],default="ieee",help="permitted dense matmul math; measure actual Tensor Core dispatch with profiler")
    ap.add_argument("--threads",default=1,type=int)
    ap.add_argument("--lr",default=2**-10,type=float)
    ap.add_argument("--lr-eml",default=None,type=float,help="optional dyadic lr for unit-Jacobian EML architectures (defaults to --lr)")
    ap.add_argument("--grad-clip",default=0.0,type=float,help="optional max grad norm for StandardTransformerLM")
    ap.add_argument("--source",choices=["local","wikitext-2","wikitext-103","openwebtext","tinystories","tinyshakespeare"],default="local")
    ap.add_argument("--revision",help="pinned hub commit or TinyShakespeare SHA-256")
    ap.add_argument("--source-bytes",type=int,default=50_000_000)
    ap.add_argument("--math-docs",type=int,default=1024)
    ap.add_argument("--bootstrap",type=int,default=100)
    ap.add_argument("--alpha-margin",type=float,default=.05)
    ap.add_argument("--calibration",type=Path)
    ap.add_argument("--corpus-npz",type=Path,help="pre-packed deterministic Corpus .npz snapshot")
    ap.add_argument("--merge",nargs="+",type=Path,help="fit compatible completed shards without retraining")
    a = ap.parse_args(argv)
    if a.output.exists():
        ap.error("output already exists; choose a new shard name")
    if a.merge:
        shards = [json.loads(p.read_text()) for p in a.merge]
        protocol = dict(shards[0]["protocol"])
        def _proto_invariant(p):
            return {k:v for k,v in p.items() if k!="torch_version"}
        if any(_proto_invariant(s["protocol"])!=_proto_invariant(protocol) for s in shards):
            ap.error("different corpus, optimizer, software, or token-order protocols")
        protocol["shard_torch_versions"] = sorted({str(s["protocol"].get("torch_version","")) for s in shards})
        rows = [r for s in shards for r in s["observations"]]
    else:
        torch.set_num_threads(a.threads)
        torch.use_deterministic_algorithms(True, warn_only=(a.device=="cuda"))
        if a.dense_math=="tf32" and a.device!="cuda":
            ap.error("TF32 requires CUDA")
        if a.device=="cuda":
            import os
            os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG",":4096:8")
            torch.backends.cuda.matmul.allow_tf32 = a.dense_math=="tf32"
        if a.corpus_npz is not None:
            import numpy as np
            from .corpus import Corpus
            with np.load(a.corpus_npz, allow_pickle=False) as z:
                manifest = json.loads(str(z["manifest_json"].item()))
                if int(manifest["context"]) != int(a.context):
                    ap.error(f"corpus-npz context {manifest['context']} != --context {a.context}")
                corpus = Corpus({s: z[f"frames_{s}"] for s in ("test","val","train")}, manifest)
        else:
            docs = local_documents(math_docs=a.math_docs)
            if a.source!="local":
                docs = itertools.chain(docs,benchmark_documents(a.source,a.revision,a.source_bytes))
            corpus = pack(docs,a.context)
        shapes = MICRO if a.micro else ladder()
        indices = a.rungs if a.rungs is not None else range(len(shapes))
        if any(i<0 or i>=len(shapes) for i in indices):
            ap.error("rung outside ladder")
        lr_eml = a.lr if a.lr_eml is None else a.lr_eml
        protocol = dict(dense_math=a.dense_math,corpus=corpus.manifest,lr=a.lr,batch=a.batch,stream_seed=a.stream_seed,
                        validation_tokens=a.val_tokens,torch_version=str(torch.__version__),source=a.source,
                        revision=a.revision,optimizer_contract="binary32-dyadic-v1",tokenizer="raw bytes")
        if a.lr_eml is not None:
            protocol["lr_eml"] = lr_eml
        if a.grad_clip > 0.0:
            protocol["dense_grad_clip"] = a.grad_clip
        files = [Path(__file__).with_name(name) for name in ("models.py","optimizer.py","corpus.py","run_scaling_sweep.py","fast_lse_kernel.py")]
        files += [ROM/(name+".hex") for name in ("log","exp","bias1","bias2")]
        protocol["implementation_sha256"] = {p.name:sha256(p.read_bytes()).hexdigest() for p in files}
        rows = []
        for i,arch,seed in itertools.product(indices,a.architectures,a.seeds):
            arch_lr = a.lr if arch == "StandardTransformerLM" else lr_eml
            rows.extend(train_run(corpus,shapes[i],arch,a.budgets,seed=seed,stream_seed=a.stream_seed,batch=a.batch,
                                  val_tokens=a.val_tokens,device=a.device,lr=arch_lr,grad_clip=a.grad_clip))
    keys = {(r["architecture"],r["seed"],r["N_total"],r["D"]) for r in rows}
    if len(keys)!=len(rows):
        ap.error("duplicate observations")
    fits = design_fits(rows,a.bootstrap)
    cal = json.loads(a.calibration.read_text()) if a.calibration else {}
    optimal = {}
    for arch,fit in fits.items():
        if "parameters" in fit["joint"]:
            params = fit["joint"]["parameters"]
            products = sorted({r["N_total"]*r["D"] for r in rows if r["architecture"]==arch})
            optimal[arch] = dict(parameter_tokens=[dict(budget=c,**compute_optimal(params,c,1)) for c in products])
            for item in cal.get("linear_cost_laws",[]):
                if item["architecture"]==arch:
                    optimal[arch][item["unit"]] = [dict(budget=c,provenance=item["provenance"],
                        **compute_optimal(params,c,item["cost_per_parameter_token"])) for c in item["budgets"]]
    try:
        comparison = optimizer_exponent_comparison(rows,a.bootstrap,a.alpha_margin)
    except ValueError as exc:
        comparison = dict(status="insufficient evidence",reason=str(exc))
    result = dict(protocol=protocol,observations=rows,fits=fits,conditional_optima=optimal,
                  optimizer_exponent_comparison=comparison,cost_frontiers=apply_costs(rows,cal) if cal else [])
    with a.output.open("x") as handle:
        json.dump(result,handle,indent=2,allow_nan=False)
        handle.write("\n")


if __name__=="__main__":
    main()

"""Held-out 7B/8B evaluation of BF16, INT8-full and full-block Log8 modes.

Every Log8/INT8 mode is ``Block`` from experiments/eml_lm_scaling/r1_full_block_log8.py
(unchanged arithmetic). BF16 is ``r1_q14_model.evaluate`` in BF16 mode: BF16
parameters, FP32 computation. On CUDA the two C++ kernels are replaced by their
torch ports (backend.py) and the float steps of ``Block`` stay on the host, so
device logits equal the CPU reference bit for bit. ``--selftest`` checks that on
the target device before any real run.

Modes (``+`` accepted for ``-``; ``@b`` sets b residual fraction bits, default 20):
  BF16, INT8-full, center8[@b], center8-k2[@b], selective-k2:<fraction>[@b],
  qat-center8[@b] (center8 on --qat-checkpoint weights, compared to the original BF16).

Exit codes: 0 done, 2 integrity or self-test failure, 3 budget guard tripped
(progress is saved; rerun with a larger budget to resume).
"""
import argparse
import json
import os
import resource
import sys
import time
from contextlib import ExitStack, nullcontext
from pathlib import Path

import torch

from experiments.eml_lm_scaling import r1_full_block_log8 as s
from . import backend, corpus, gate, selective_k2 as sel

q = s.q
MODELS = {
    "qwen2.5-7b": ("Qwen/Qwen2.5-7B", "d149729398750b98c0af14eb82c78cfe92750796"),
    "llama3.1-8b": ("meta-llama/Llama-3.1-8B", "d04e592bb4f6aa9cfee91e2e20afa771667e1d4b"),
    "qwen2.5-7b-instruct": ("Qwen/Qwen2.5-7B-Instruct", "a09a35458c702b33eeacc393d103063234e8bc28"),
    "deepseek-r1-distill-qwen-7b": ("deepseek-ai/DeepSeek-R1-Distill-Qwen-7B",
                                    "916b56a44061fd5cd7d6a8fb632557ed4f724f60"),
}
# Hugging Face LFS SHA-256 of the pinned weights. Gated repos (Llama) mask these in
# the public API, so their hashes are recorded at download instead.
WEIGHTS = {
    "Qwen/Qwen2.5-7B": {
        "model-00001-of-00004.safetensors": "b6d4b6e881d17e9235934419b1c17a8bb0f1108579404e0a468a6afdeae6e868",
        "model-00002-of-00004.safetensors": "687e8d08dc82b5f7d69322f1d8691d49b59db9039b07e7ea71010fb6434d5274",
        "model-00003-of-00004.safetensors": "32652eb23537597cca8c7a56ec85b5d5f1c7245b16269a904d57e85aa1aff30e",
        "model-00004-of-00004.safetensors": "b5a2298dddcf228129975a9a271912a9f8dc817957deecde523e3154481ec3fb",
    },
}
DEFAULT_MODES = ("BF16", "INT8-full", "center8", "center8-k2", "center8-k2@10", "center8-k2@8",
                 "selective-k2:0.125", "selective-k2:0.25", "selective-k2:0.5")
BATCH = 4
PROTOCOL = "docs/research/LOG8_7B_HELDOUT_PROTOCOL.md"


class BudgetExceeded(RuntimeError):
    pass


class IntegrityError(RuntimeError):
    pass


def parse(mode):
    mode = mode.replace("+", "-")
    base, _, bits = mode.partition("@")
    if bits and not (bits.isdigit() and 0 <= int(bits) <= s.F):
        raise ValueError(mode)
    suffix = f"@{bits}" if bits and int(bits) != s.F else ""
    if base == "BF16" and not bits:
        return dict(name="BF16", kind="bf16")
    if base == "INT8-full" and not bits:
        return dict(name="INT8-full", kind="block", block="INT8-full")
    if base in ("center8", "center8-k2"):
        return dict(name=base + suffix, kind="block", block=base + suffix)
    if base.startswith("selective-k2:"):
        f = float(base.split(":", 1)[1])
        if not 0 <= f <= 1:
            raise ValueError(mode)
        return dict(name=f"selective-k2:{f:g}{suffix}", kind="selective", fraction=f,
                    block="center8-k2" + suffix)
    if base == "qat-center8":
        return dict(name="qat-center8" + suffix, kind="qat", block="center8" + suffix)
    raise ValueError(mode)


def checkpoint_digests(folder):
    """SHA-256 per file. Hugging Face cache blobs of LFS files are named by it."""
    out = {}
    for p in sorted(Path(folder).iterdir()):
        if p.suffix not in (".json", ".safetensors", ".txt", ".model", ".tiktoken"):
            continue
        real = Path(os.path.realpath(p))
        name = real.name
        out[p.name] = name if len(name) == 64 and all(c in "0123456789abcdef" for c in name) \
            else s.multi.digest(real)
    return out


def load_model(spec, revision=None, local=False):
    from transformers import AutoModelForCausalLM, AutoTokenizer

    repo, pinned = MODELS.get(spec, (spec, revision))
    revision = revision or pinned
    folder = Path(spec)
    if not folder.is_dir():
        from huggingface_hub import snapshot_download
        folder = Path(snapshot_download(repo, revision=revision, local_files_only=local,
                                        allow_patterns=["*.json", "*.safetensors", "*.txt",
                                                        "*.model", "tokenizer*"]))
    digests = checkpoint_digests(folder)
    for name, want in WEIGHTS.get(repo, {}).items():
        if digests.get(name) != want:
            raise IntegrityError(f"{repo} {name} sha256 {digests.get(name)} != pinned {want}")
    model = AutoModelForCausalLM.from_pretrained(folder, local_files_only=True,
                                                 dtype=torch.bfloat16, attn_implementation="eager")
    model.eval()
    if model.config.model_type not in ("qwen2", "llama"):
        raise IntegrityError(f"unsupported architecture {model.config.model_type}")
    tok = AutoTokenizer.from_pretrained(folder, local_files_only=True)
    bos = model.config.bos_token_id
    bos = tok.bos_token_id if bos is None else bos
    if isinstance(bos, list):
        bos = bos[0]
    return model, s.multi.OpeningTokenizer(tok, bos), dict(
        model=repo, revision=revision, folder=str(folder), checkpoint=digests,
        architecture=type(model).__name__, bos=bos)


def linear_layers(model):
    return [m for m in model.modules() if isinstance(m, torch.nn.Linear)]


def measure(logits, ids, gold):
    rows = []
    logits = logits.float().cpu()
    for i, (out, target) in enumerate(zip(logits, ids[:, 1:].cpu(), strict=True)):
        base = None if gold is None else torch.tensor(gold[i])
        score, pred = q.study.measure(out, target, base)
        rows.append(dict(**score, pred=pred.tolist()))
    return rows


class Runner:
    def __init__(self, model, device, backend_name="auto", compile=False, offload="resident"):
        self.model, self.device = model, torch.device(device)
        self.layers = linear_layers(model)
        if backend_name == "auto":
            backend_name = "cpp" if self.device.type == "cpu" else "torch"
        if backend_name == "cpp" and self.device.type != "cpu":
            raise ValueError("the C++ kernels are CPU-only")
        self.backend, self.compile, self.offload = backend_name, compile, offload
        self.cache = backend.HostWeightCache(self.device)
        self._cpp = None

    def dots_context(self):
        if self.backend == "cpp":
            if self._cpp is None:
                self._cpp = q.kernel()
            return nullcontext(self._cpp)
        return backend.device_backend(self.device, compile=self.compile)

    def bf16(self, ids):
        with torch.device(self.device):
            rows = q.evaluate(self.model, self.layers, ids.to(self.device), "BF16", None, None,
                              None, q.deepseek_logits)
        return rows

    def block(self, spec, ids, gold, heads=None, recorder=None):
        with ExitStack() as stack:
            dots = stack.enter_context(self.dots_context())
            if self.backend != "cpp":
                stack.enter_context(backend.host_rotary(self.model))
            if spec["kind"] == "selective" or recorder is not None:
                b = sel.SelectiveBlock(dots, spec["block"], self.cache, heads, recorder)
            else:
                b = s.Block(dots, spec["block"], self.cache)
            logits = b.forward(self.model, ids[:, :-1].to(self.device))
        if len(b.calls) != len(self.layers) or set(b.calls) != set(self.layers):
            raise IntegrityError("incomplete projection coverage")
        rows = measure(logits, ids, gold)
        bounds = None
        if b.bounds:
            bounds = [min(int(lo) for lo, _ in b.bounds), max(int(hi) for _, hi in b.bounds)]
        for r in rows:
            r["batch_bounds"] = bounds
        return rows, logits


def selftest(device, compile=False):
    """Fail closed unless the device backend reproduces the CPU C++ reference
    bit for bit on tiny Qwen2 and Llama models in every Log8/INT8 mode."""
    from . import tiny
    report = {}
    for family in ("qwen2", "llama"):
        model = tiny.model(family, seed=1)
        ids = torch.tensor([[1, 5, 9, 3, 7, 11, 2, 4, 30, 31, 32, 8]] * 2)
        ids[1, 3:] = ids[1, 3:].flip(0)
        ref = Runner(model, "cpu", "cpp")
        dev = Runner(model, device, "torch", compile=compile)
        heads = {0: [1], 1: [0]}
        for name in ("INT8-full", "center8", "center8-k2@10", "selective-k2:0.5"):
            spec = parse(name)
            _, a = ref.block(spec, ids, None, heads)
            with backend.placement(model, device):
                _, b = dev.block(spec, ids, None, heads)
            model.to("cpu")
            same = torch.equal(a.cpu(), b.cpu())
            report[f"{family}/{name}"] = same
            if not same:
                raise IntegrityError(f"device backend differs from C++ reference: {family} {name}")
    return report


def plan_for(info, docs, modes, args, manifest_sha, selection_sha, qat_meta, grade):
    import transformers
    return dict(protocol=PROTOCOL, grade=grade, model=info["model"], revision=info["revision"],
                checkpoint=info["checkpoint"], architecture=info["architecture"], bos=info["bos"],
                manifest_sha256=manifest_sha, documents=[{k: d[k] for k in ("id", "domain", "ids_sha256")}
                                                         for d in docs],
                domains=list(corpus.HELDOUT), modes=modes, batch_size=BATCH, seed=gate.SEED,
                draws=gate.DRAWS, margin=gate.MARGIN, alpha=gate.ALPHA,
                selection_sha256=selection_sha, qat=qat_meta, backend=args.backend,
                torch=str(torch.__version__), transformers=transformers.__version__,
                sources=backend.digest_sources())


def load_qat(model, path, info):
    ck = torch.load(path, map_location="cpu", weights_only=True)
    meta = ck["meta"]
    if (meta["model"], meta["revision"]) != (info["model"], info["revision"]):
        raise IntegrityError("QAT checkpoint is for a different base model")
    if meta.get("checkpoint") is not None and meta["checkpoint"] != info.get("checkpoint"):
        raise IntegrityError("QAT checkpoint was trained on different base weight files")
    if meta.get("train_split") != "calibration" or meta.get("manifest_sha256") != corpus.MANIFEST_SHA256:
        if info["model"] != "tiny":
            raise IntegrityError("QAT checkpoint was not trained on the frozen calibration split")
    with torch.no_grad():
        for name, t in ck["state"].items():
            p = model.get_parameter(name)
            if p.shape != t.shape:
                raise IntegrityError(f"QAT shape {name}")
            p.copy_(t.to(p.dtype))
    return meta, s.multi.digest(Path(path))


def report_markdown(result):
    plan, summary = result["plan"], result["summary"]
    smoke = plan["grade"] != "HELDOUT_REAL"
    lines = [f"# Log8 held-out evaluation · {plan['model']}", ""]
    if smoke:
        lines += ["> **SMOKE_SYNTHETIC.** Random tiny model and synthetic text. These numbers test "
                  "the harness only and are not evidence about any real model.", ""]
    lines += [f"Grade `{plan['grade']}` · revision `{plan['revision']}` · corpus manifest "
              f"`{plan['manifest_sha256']}` · {len(result['documents'])} documents, "
              f"{sum(d['tokens'] for d in result['documents'])} targets · backend `{plan['backend']}` · "
              f"{plan['draws']} paired draws, seed {plan['seed']}.", "",
              "| Mode | NLL | PPL | Agreement | Correct | Δ vs BF16 [95% CI] |", "|---|---:|---:|---:|---:|---:|"]
    n = sum(d["tokens"] for d in result["documents"])
    for mode, r in summary.items():
        d = r.get("minus_BF16", {}).get("nll")
        delta = "0" if d is None else f"{d['delta']:+.6f} [{d['ci95'][0]:+.6f}, {d['ci95'][1]:+.6f}]"
        lines.append(f"| {mode} | {r['nll']:.6f} | {r['ppl']:.4f} | {round(r['agreement'] * n)} | "
                     f"{round(r['accuracy'] * n)} | {delta} |")
    lines += ["", "| Mode | " + " | ".join(f"{k} Δ [95% CI]" for k in result["domains"]) + " |",
              "|---|" + "---:|" * len(result["domains"])]
    for mode in summary:
        if mode == "BF16":
            continue
        cells = []
        for dom in result["domains"].values():
            d = dom[mode]["minus_BF16"]["nll"]
            cells.append(f"{d['delta']:+.6f} [{d['ci95'][0]:+.6f}, {d['ci95'][1]:+.6f}]")
        lines.append(f"| {mode} | " + " | ".join(cells) + " |")
    h = result["holm_within_model"]
    lines += ["", f"## Gate configs for this model (Holm within model, m = {len(h)})", "",
              ("**Smoke run: harness check only, not a gate result.**" if smoke else
               "The pre-registered decision uses `gate.py` over both primary models (m = 12)."), "",
              "| Config | Run | Δ NLL | p | Holm upper | Pass |", "|---|---|---:|---:|---:|---|"]
    for name, r in h.items():
        lines.append(f"| {name.split('|')[1]} | {'yes' if r['run'] else 'no'} | {gate.fmt(r.get('delta'))} | "
                     f"{r['p']:.5f} | {gate.fmt(r.get('holm_upper'))} | {'PASS' if r['pass'] else '—'} |")
    if result.get("selection"):
        lines += ["", "## Selective k2", "",
                  f"Scored on {result['selection']['calibration_docs']} calibration documents by "
                  f"`{result['selection']['metric']}`; Spearman vs score-domain RMS "
                  f"{result['selection']['spearman_vs_score_rms']:.3f}.", ""]
        for k, v in result["selection"]["selections"].items():
            lines.append(f"- fraction {k}: {v['pairs']} of {v['total']} (layer, KV head) pairs")
    lines += ["", "## Modeled R2 energy (DeepSeek-1.5B R2 workload, fraction transferred)", "",
              sel.energy_markdown(result["energy"]),
              "## Registers", "", "| Mode | Minimum | Maximum | Signed bits |", "|---|---:|---:|---:|"]
    for mode, r in result["registers"].items():
        lines.append(f"| {mode} | {r['minimum']} | {r['maximum']} | {r['signed_bits']} |")
    lines += ["", f"Wall time {result['seconds']:.1f} s, peak host RSS {result['peak_rss_gib']:.2f} GiB."]
    return "\n".join(lines) + "\n"


def run(args):
    t0 = time.monotonic()
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.set_float32_matmul_precision("highest")
    device = torch.device(args.device)
    if args.smoke:
        from . import tiny
        model, tok = tiny.model(args.smoke_family, seed=0), tiny.Tokenizer()
        info = dict(model="tiny", revision=f"tiny-{args.smoke_family}-seed0", checkpoint={},
                    architecture=type(model).__name__, bos=tok.bos_token_id)
        held, cal = tiny.documents(2, seed=0), tiny.documents(1, seed=1)
        length, manifest_sha, grade = 24, "SMOKE", "SMOKE_SYNTHETIC"
    else:
        try:
            manifest, held, cal = corpus.verify(args.manifest_sha256)
        except (ValueError, OSError) as exc:
            raise IntegrityError(f"frozen corpus: {exc}") from exc
        model, tok, info = load_model(args.model, args.revision, args.local_files_only)
        length, manifest_sha, grade = 128, corpus.MANIFEST_SHA256, "HELDOUT_REAL"
    docs, ids = corpus.openings(tok, held, length)
    specs = [parse(m) for m in args.modes]
    if specs[0]["kind"] != "bf16":
        specs.insert(0, parse("BF16"))
    if args.qat_checkpoint and not any(x["kind"] == "qat" for x in specs):
        specs.append(parse("qat-center8"))
    if any(x["kind"] == "qat" for x in specs) and not args.qat_checkpoint:
        raise IntegrityError("qat-center8 needs --qat-checkpoint")
    # QAT weights replace the base weights, so QAT modes run last.
    specs.sort(key=lambda x: x["kind"] == "qat")
    names = [x["name"] for x in specs]
    if len(set(names)) != len(names):
        raise ValueError("duplicate modes")

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    runner = Runner(model, device, args.backend, args.compile, args.offload)
    selection, selection_sha = None, None
    with backend.placement(model, device, args.offload):
        if any(x["kind"] == "selective" for x in specs) or args.calibrate_only:
            saved_selection = out.with_name(out.stem + ".selection.json")
            if not args.selection and saved_selection.exists():
                args.selection = saved_selection  # resume: never re-select
            if args.selection:
                selection = json.loads(Path(args.selection).read_text())
                selection_sha = s.multi.digest(Path(args.selection))
            else:
                cal_docs, cal_ids = corpus.openings(tok, corpus.scoring_subset(cal) if not args.smoke
                                                    else cal, length)
                if {d["ids_sha256"] for d in cal_docs} & {d["ids_sha256"] for d in docs}:
                    raise IntegrityError("calibration openings overlap the held-out openings")
                before = time.monotonic()
                rec = sel.Recorder()
                for start in range(0, len(cal_ids), BATCH):
                    runner.block(parse("center8-k2"), cal_ids[start:start + BATCH], None, None, rec)
                stats = rec.stats()
                selection = dict(model=info["model"], revision=info["revision"],
                                 manifest_sha256=manifest_sha, metric=sel.METRIC,
                                 calibration_docs=len(cal_docs),
                                 calibration_ids=[d["ids_sha256"] for d in cal_docs],
                                 spearman_vs_score_rms=sel.rank_agreement(stats), stats=stats,
                                 selections=sel.selections(stats))
                print("calibration", f"{time.monotonic() - before:.1f}s", flush=True)
                q.study.save(saved_selection, selection)
                selection_sha = s.multi.digest(saved_selection)
            if (selection["model"], selection["revision"], selection["manifest_sha256"]) != (
                    info["model"], info["revision"], manifest_sha):
                raise IntegrityError("selection belongs to another model or corpus")
            if args.calibrate_only:
                print("selection", selection_sha)
                return 0
        qat_meta = None
        if args.qat_checkpoint:
            qat_meta = dict(path=str(args.qat_checkpoint), sha256=s.multi.digest(Path(args.qat_checkpoint)))
        args.backend = runner.backend
        plan = plan_for(info, docs, names, args, manifest_sha, selection_sha, qat_meta, grade)
        progress = out.with_name(out.name + ".progress.json")
        runs = s.resume(progress, plan)
        batches = [list(range(i, min(i + BATCH, len(docs)))) for i in range(0, len(docs), BATCH)]
        total, done, ran, spent = len(batches) * len(specs), 0, 0, 0.0
        for spec in specs:
            saved = runs.setdefault(spec["name"], [])
            if spec["kind"] == "qat":
                meta, digest = load_qat(model, args.qat_checkpoint, info)
                if digest != qat_meta["sha256"]:
                    raise IntegrityError("QAT checkpoint changed")
                runner.cache.clear()
            heads = None
            if spec["kind"] == "selective":
                heads = selection["selections"][f"{spec['fraction']:g}"]["heads"] \
                    if f"{spec['fraction']:g}" in selection["selections"] else \
                    sel.select(selection["stats"], spec["fraction"])[0]
            for idx in batches:
                if len(saved) > idx[0]:
                    done += 1
                    continue
                before = time.monotonic()
                gold = None if spec["kind"] == "bf16" else [r["pred"] for r in
                                                            runs["BF16"][idx[0]:idx[-1] + 1]]
                if spec["kind"] == "bf16":
                    rows = runner.bf16(ids[idx])
                else:
                    rows, _ = runner.block(spec, ids[idx], gold, heads)
                saved.extend(rows)
                q.study.save(progress, dict(plan=plan, runs=runs))
                seconds = time.monotonic() - before
                spent += seconds
                done += 1
                ran += 1
                print(info["model"], spec["name"], f"{done}/{total}", f"{seconds:.1f}s", flush=True)
                if args.budget_usd is not None and args.usd_per_hour:
                    # This session's spend so far plus the remaining units at the measured rate.
                    projected = (spent + spent / ran * (total - done)) / 3600 * args.usd_per_hour
                    if projected > args.budget_usd:
                        raise BudgetExceeded(f"projected ${projected:.2f} exceeds budget "
                                             f"${args.budget_usd:.2f}; progress saved to {progress}")
            # INT8 weights are never needed again after the INT8 mode.
            if spec["name"] == "INT8-full":
                runner.cache.drop("INT8")
    for name in names:
        for i, d in enumerate(docs):
            r = runs[name][i]
            if len(r["pred"]) != d["tokens"]:
                raise IntegrityError("invalid scores")
            d.setdefault("scores", {})[name] = {k: r[k] for k in ("loss", "agree", "correct")}
    domains = list(dict.fromkeys(d["domain"] for d in docs))
    summary, samples = gate.summarize(docs, names, domains)
    model_id = info["model"]
    deltas = {f"{model_id}|{m}": samples[m][:, 0] - samples["BF16"][:, 0]
              for m in names if m in gate.PRIMARY_CONFIGS}
    result = dict(plan=plan, modes=names, documents=docs, summary=summary,
                  domains={dom: gate.summarize([d for d in docs if d["domain"] == dom], names, [dom])[0]
                           for dom in domains},
                  holm_within_model=gate.holm(deltas, gate.model_family(model_id)),
                  registers={m: s.register_range(runs[m]) for m in names if m != "BF16"},
                  selection={k: v for k, v in selection.items() if k != "stats"} if selection else None,
                  energy=sel.energy_report(), seconds=time.monotonic() - t0,
                  peak_rss_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20)
    q.study.save(out, result)
    md = Path(args.report) if args.report else out.with_suffix(".md")
    md.write_text(report_markdown(result))
    print("wrote", out, md)
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", default="qwen2.5-7b", help=f"alias {sorted(MODELS)}, HF id or local folder")
    p.add_argument("--revision")
    p.add_argument("--local-files-only", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--report", type=Path)
    p.add_argument("--modes", nargs="+", default=list(DEFAULT_MODES))
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--backend", choices=("auto", "cpp", "torch"), default="auto")
    p.add_argument("--compile", action="store_true", help="torch.compile the exact Log8 dot")
    p.add_argument("--offload", choices=("resident", "stream"), default="resident")
    p.add_argument("--selection", type=Path, help="reuse a calibration selection JSON")
    p.add_argument("--calibrate-only", action="store_true")
    p.add_argument("--qat-checkpoint", type=Path)
    p.add_argument("--manifest-sha256", default=corpus.MANIFEST_SHA256)
    p.add_argument("--budget-usd", type=float)
    p.add_argument("--usd-per-hour", type=float)
    p.add_argument("--smoke", action="store_true", help="tiny synthetic model and text")
    p.add_argument("--smoke-family", choices=("qwen2", "llama"), default="qwen2")
    p.add_argument("--selftest", action="store_true", help="device vs C++ bit-exactness only")
    args = p.parse_args(argv)
    try:
        if args.selftest:
            rep = selftest(args.device, args.compile)
            print(json.dumps(rep))
            return 0
        return run(args)
    except IntegrityError as exc:
        print("INTEGRITY FAILURE:", exc, file=sys.stderr)
        return 2
    except BudgetExceeded as exc:
        print("BUDGET GUARD:", exc, file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())

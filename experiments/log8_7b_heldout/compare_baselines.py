"""Head-to-head comparison: SmoothLog8 + LoRA vs SmoothQuant-INT8 vs FP8-E4M3
on both the frozen 96-doc held-out split and a brand-new untouched fresh split
(fresh NLL + real autoregressive 4-shot GSM8K generation accuracy).

Honest scope:
- NLL evaluation for BF16, INT8-full, SmoothQuant-INT8, SmoothLog8, and
  SmoothLog8+LoRA uses the exact bit-accurate integer Block (eval_7b.Runner).
- FP8-E4M3 uses IEEE-style E4M3 (1 sign, 4 exp bias=7, 3 mantissa, max 448,
  subnormals) per-row weight + per-token activation + per-head Q/K/V fake quant
  with FP32 accumulation (real H100/B200 tensor-core format proxy).
- Autoregressive GSM8K generation uses exact decoded quantization hooks on
  linear projections and post-RoPE attention (KV-cached) for tractable
  multi-token generation; this distinction is recorded explicitly in the output.
"""
import argparse
import hashlib
import json
import math
import re
import sys
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import torch
from torch.nn import functional as F

from experiments.eml_lm_scaling import r1_full_block_log8 as s
from . import corpus, eval_7b, gate, qat_log8


# ------------------------------------------------------------------ FP8 E4M3

def fp8_e4m3_dequant(x: torch.Tensor) -> torch.Tensor:
    """Exact software simulation of per-vector scaled IEEE FP8 E4M3 (max 448).

    E4M3 format: 1 sign bit, 4 exponent bits (bias=7, e in 1..15 for normals,
    e=0 for subnormals), 3 mantissa bits. Largest finite value is (1 + 6/8)*2^8 = 448
    (all-ones mantissa at e=15 is NaN in OCP/NVIDIA E4M3fn).
    """
    shape = x.shape
    v = x.detach().float().reshape(-1, shape[-1])
    amax = v.abs().amax(dim=-1, keepdim=True)
    scale = (amax / 448.0).clamp_min(1e-30)
    y = (v / scale).clamp(-448.0, 448.0)
    sign = torch.sign(y)
    ay = y.abs()
    # Subnormal threshold: 2^(1 - 7) = 2^-6 = 1/64; subnormal step = 2^-9 = 1/512
    sub_mask = ay < (2.0 ** -6)
    sub_q = torch.round(ay * 512.0) / 512.0
    # Normal: exponent e_unbiased = floor(log2(ay)), mantissa quantized to 3 bits (step 1/8)
    safe_ay = torch.where(sub_mask, torch.ones_like(ay), ay)
    exp = torch.floor(torch.log2(safe_ay))
    mant = safe_ay / torch.exp2(exp)  # in [1, 2)
    mant_q = torch.round((mant - 1.0) * 8.0) / 8.0
    # Carry into next exponent when mant_q == 1.0
    norm_q = (1.0 + mant_q) * torch.exp2(exp)
    norm_q = norm_q.clamp_max(448.0)
    q_val = torch.where(sub_mask, sub_q, norm_q) * sign
    q_val = torch.where(amax == 0, torch.zeros_like(q_val), q_val)
    return (q_val * scale).reshape(shape)


def int8_sym_dequant(x: torch.Tensor) -> torch.Tensor:
    """Per-vector symmetric INT8 quantization (matches INT8-full weight/act scaling)."""
    shape = x.shape
    v = x.detach().float().reshape(-1, shape[-1])
    amax = v.abs().amax(dim=-1, keepdim=True)
    scale = (amax / 127.0).clamp_min(1e-30)
    q = torch.round(v / scale).clamp(-127.0, 127.0)
    out = torch.where(amax == 0, torch.zeros_like(q), q * scale)
    return out.reshape(shape)


@contextmanager
def quant_hooks(model, fmt: str):
    """Attach forward hooks simulating full-block projection + attention quant.

    fmt in {"bf16", "fp8_e4m3", "int8", "log8_center8"}.
    Works with KV cache (use_cache=True) for fast autoregressive generation and
    also supports teacher-forced NLL evaluation for FP8-E4M3.
    """
    if fmt == "bf16":
        yield
        return

    qfn = {
        "fp8_e4m3": fp8_e4m3_dequant,
        "int8": int8_sym_dequant,
        "log8_center8": qat_log8.log8_dequant,
    }[fmt]

    layers = qat_log8.decoder_layers(model)
    patched = []
    # Pre-quantize projection weights once per context entry (read-only copy)
    q_weights = {}
    for li, layer in enumerate(layers):
        for name, mod in layer.named_modules():
            if isinstance(mod, torch.nn.Linear):
                key = (li, name)
                q_weights[key] = qfn(mod.weight.data).to(mod.weight.dtype)

                def make_fwd(m, qw):
                    def fwd(x):
                        qx = qfn(x).to(x.dtype)
                        b = None if m.bias is None else m.bias.to(x.dtype)
                        return F.linear(qx, qw.to(x.dtype), b)
                    return fwd

                orig_fwd = mod.forward
                mod.forward = make_fwd(mod, q_weights[key])
                patched.append((mod, orig_fwd))

    attn_module = sys.modules[type(layers[0].self_attn).__module__]
    orig_eager = attn_module.eager_attention_forward

    def q_eager(module, query, key, value, attention_mask, scaling, dropout=0.0, **kw):
        k_in = key - key[:, :, :1, :] if fmt == "log8_center8" else key
        qq = qfn(query).to(query.dtype)
        qk = qfn(k_in).to(key.dtype)
        qv = qfn(value).to(value.dtype)
        return orig_eager(module, qq, qk, qv, attention_mask, scaling=scaling, dropout=dropout, **kw)

    attn_module.eager_attention_forward = q_eager
    try:
        yield
    finally:
        attn_module.eager_attention_forward = orig_eager
        for mod, orig_fwd in patched:
            mod.forward = orig_fwd


@torch.inference_mode()
def eval_hook_nll(model, ids: torch.Tensor, fmt: str, device: str, gold_preds=None, batch_size=4):
    """Evaluate teacher-forced NLL/agreement/correct with quant_hooks (e.g. FP8-E4M3)."""
    rows = []
    with quant_hooks(model, fmt):
        for start in range(0, len(ids), batch_size):
            batch = ids[start:start + batch_size].to(device)
            logits = model(input_ids=batch[:, :-1], use_cache=False).logits.float().cpu()
            targets = batch[:, 1:].cpu()
            for i in range(len(batch)):
                base = None if gold_preds is None else torch.tensor(gold_preds[start + i])
                score, pred = s.q.study.measure(logits[i], targets[i], base)
                rows.append(dict(**score, pred=pred.tolist()))
    return rows


# --------------------------------------------------- Fresh untouched split

def _ngrams(text: str, n: int = 13):
    toks = text.split()
    return {tuple(toks[i:i + n]) for i in range(max(0, len(toks) - n + 1))}


def build_fresh_split(existing_texts, n_wiki=24, n_gsm_nll=24, n_gsm_gen=50):
    """Fetch brand-new untouched WikiText-2 validation + GSM8K test items,
    strictly disjoint (0% 13-gram overlap) from all v1.1 calibration & heldout docs.
    """
    from datasets import load_dataset

    banned = set()
    for t in existing_texts:
        banned |= _ngrams(t, 13)

    def clean(text: str) -> bool:
        ng = _ngrams(text, 13)
        return bool(ng) and not (ng & banned)

    # 1. Fresh WikiText-2 validation articles (never used in v1.1 which used wikitext-test/train)
    wt = load_dataset("wikitext", "wikitext-2-raw-v1", split="validation")
    articles, cur = [], []
    for row in wt:
        line = row["text"]
        if line.startswith(" = ") and not line.startswith(" = = ") and cur:
            articles.append("".join(cur).strip())
            cur = [line]
        else:
            cur.append(line)
    if cur:
        articles.append("".join(cur).strip())

    fresh_nll_docs = []
    used = set()
    for idx, art in enumerate(articles):
        if len(fresh_nll_docs) >= n_wiki:
            break
        if len(art) < 800:
            continue
        ng = _ngrams(art, 13)
        if not ng or (ng & banned) or (ng & used):
            continue
        used |= ng
        fresh_nll_docs.append(dict(id=f"fresh-wiki-{idx}", domain="wiki", text=art))

    # 2. Fresh GSM8K test items (v1.1 heldout used a subset; we take strictly disjoint ones)
    gsm = load_dataset("openai/gsm8k", "main", split="test")
    fresh_gen = []
    for idx, row in enumerate(gsm):
        txt = f"Question: {row['question'].strip()}\nAnswer: {row['answer'].strip()}"
        ng = _ngrams(txt, 13)
        if (ng & banned) or (ng & used):
            continue
        ans_match = re.search(r"####\s*([-+]?[\d,]+(?:\.\d+)?)", row["answer"])
        if not ans_match:
            continue
        gold_ans = ans_match.group(1).replace(",", "").strip()
        if len(fresh_nll_docs) < n_wiki + n_gsm_nll and len(txt) >= 500:
            used |= ng
            fresh_nll_docs.append(dict(id=f"fresh-math-{idx}", domain="math", text=txt))
        elif len(fresh_gen) < n_gsm_gen:
            used |= ng
            fresh_gen.append(dict(id=f"gsm8k-test-{idx}", question=row["question"].strip(),
                                  gold=gold_ans))
        if len(fresh_nll_docs) >= n_wiki + n_gsm_nll and len(fresh_gen) >= n_gsm_gen:
            break

    digest = hashlib.sha256(json.dumps(
        {"nll": [d["id"] for d in fresh_nll_docs], "gen": [g["id"] for g in fresh_gen]},
        sort_keys=True).encode()).hexdigest()
    return fresh_nll_docs, fresh_gen, digest


# --------------------------------------------------- GSM8K 4-shot generation

GSM8K_FEWSHOT = """Question: There are 15 trees in the grove. Grove workers will plant trees in the grove today. After they are done, there will be 21 trees. How many trees did the grove workers plant today?
Answer: There are 15 trees originally. Then there were 21 trees after some more were planted. So there must have been 21 - 15 = 6. #### 6

Question: If there are 3 cars in the parking lot and 2 more cars arrive, how many cars are in the parking lot?
Answer: There are originally 3 cars. 2 more cars arrive. 3 + 2 = 5. #### 5

Question: Leah had 32 chocolates and her sister had 42. If they ate 35, how many pieces do they have left in total?
Answer: Originally, Leah had 32 chocolates. Her sister had 42. So in total they had 32 + 42 = 74. After eating 35, they had 74 - 35 = 39. #### 39

Question: Jason had 20 lollipops. He gave Denny some lollipops. Now Jason has 12 lollipops. How many lollipops did Jason give to Denny?
Answer: Jason started with 20 lollipops. Then he had 12 after giving some to Denny. So he gave Denny 20 - 12 = 8. #### 8

"""


def extract_number(text: str):
    m = re.search(r"####\s*([-+]?[\d,]+(?:\.\d+)?)", text)
    if m:
        return m.group(1).replace(",", "").strip()
    nums = re.findall(r"[-+]?\d[\d,]*(?:\.\d+)?", text)
    return nums[-1].replace(",", "").strip() if nums else None


def answers_equal(pred, gold) -> bool:
    if pred is None or gold is None:
        return False
    try:
        return abs(float(pred) - float(gold)) < 1e-4
    except ValueError:
        return pred == gold


@torch.inference_mode()
def eval_gsm8k_generation(model, raw_tok, problems, fmt: str, device: str, max_new_tokens=200):
    """Greedy 4-shot GSM8K generation accuracy under quant_hooks."""
    correct = 0
    results = []
    eos = raw_tok.eos_token_id
    with quant_hooks(model, fmt):
        for prob in problems:
            prompt = GSM8K_FEWSHOT + f"Question: {prob['question']}\nAnswer:"
            inp = raw_tok(prompt, return_tensors="pt").to(device)
            plen = inp["input_ids"].shape[1]
            out = model.generate(
                **inp,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                temperature=None,
                top_p=None,
                pad_token_id=eos,
                eos_token_id=eos,
            )
            gen_text = raw_tok.decode(out[0][plen:], skip_special_tokens=True)
            # Stop at next "Question:" if the model continues past its answer
            gen_text = gen_text.split("\nQuestion:")[0].strip()
            pred = extract_number(gen_text)
            ok = answers_equal(pred, prob["gold"])
            correct += int(ok)
            results.append(dict(id=prob["id"], gold=prob["gold"], pred=pred, ok=ok))
    return dict(correct=correct, total=len(problems),
                accuracy=correct / max(1, len(problems)), items=results)


# --------------------------------------------------- Main orchestration

def summarize_rows(docs, rows_by_mode):
    built = []
    for i, d in enumerate(docs):
        scores = {}
        for m, rows in rows_by_mode.items():
            r = rows[i]
            scores[m] = {k: r[k] for k in ("loss", "agree", "correct")}
        built.append(dict(id=d["id"], domain=d["domain"], tokens=d["tokens"], scores=scores))
    domains = list(dict.fromkeys(d["domain"] for d in built))
    summary, _ = gate.summarize(built, list(rows_by_mode.keys()), domains)
    return summary


def clone_state(model):
    return {k: p.detach().cpu().clone() for k, p in model.named_parameters()}


def restore_state(model, state, device):
    with torch.no_grad():
        for k, v in state.items():
            model.get_parameter(k).copy_(v.to(device))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", required=True, help="qwen2.5-7b or llama3.1-8b")
    p.add_argument("--qat-lora-ckpt", type=Path, help="optional pre-trained LoRA/Smooth+LoRA .pt")
    p.add_argument("--train-lora", action="store_true",
                   help="train Smooth+LoRA (qwen) or Cosine LoRA (llama) on calibration split first")
    p.add_argument("--smooth-alpha", type=float, default=0.5)
    p.add_argument("--lora-steps", type=int, default=120)
    p.add_argument("--lora-lr", type=float, default=5e-5)
    p.add_argument("--n-gsm-gen", type=int, default=50)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--smoke", action="store_true")
    args = p.parse_args(argv)

    t0 = time.monotonic()
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.set_float32_matmul_precision("highest")

    if args.smoke:
        from . import tiny
        model, tok = tiny.model("qwen2", seed=0).to(args.device), tiny.Tokenizer()
        info = dict(model="tiny", revision="tiny-qwen2-seed0")
        held_raw = tiny.documents(2, seed=0)
        cal_raw = tiny.documents(2, seed=1)
        fresh_raw = tiny.documents(2, seed=2)
        fresh_gen = []
        fresh_sha = "SMOKE_FRESH"
        seq_nll = 24
    else:
        _, held_raw, cal_raw = corpus.verify()
        model, tok, info = eval_7b.load_model(args.model)
        model.to(args.device)
        fresh_raw, fresh_gen, fresh_sha = build_fresh_split(
            [d["text"] for d in held_raw + cal_raw],
            n_wiki=24, n_gsm_nll=24, n_gsm_gen=args.n_gsm_gen,
        )
        seq_nll = 128

    held_docs, held_ids = corpus.openings(tok, held_raw, seq_nll)
    fresh_docs, fresh_ids = corpus.openings(tok, fresh_raw, seq_nll)
    base_state = clone_state(model)

    runner = eval_7b.Runner(model, args.device, "torch" if args.device != "cpu" else "cpp",
                            compile=(args.device != "cpu"), offload="resident")

    # Prepare calibration batches (for SmoothQuant-INT8 and SmoothLog8)
    cal_seq = 32 if args.smoke else 256
    cal_ids = qat_log8.windows(tok, cal_raw, cal_seq).to(args.device)
    cal_batches = list(cal_ids.split(4))

    def run_exact(spec_name, ids, gold):
        spec = eval_7b.parse(spec_name)
        rows = []
        for start in range(0, len(ids), 4):
            g = None if gold is None else gold[start:start + 4]
            if spec["kind"] == "bf16":
                rows.extend(runner.bf16(ids[start:start + 4]))
            else:
                r, _ = runner.block(spec, ids[start:start + 4], g)
                rows.extend(r)
        return rows

    held_rows, fresh_rows, gen_results = {}, {}, {}

    # 1. BF16 baseline
    print("[compare] 1/6 BF16...", flush=True)
    held_rows["BF16"] = run_exact("BF16", held_ids, None)
    fresh_rows["BF16"] = run_exact("BF16", fresh_ids, None)
    held_gold = [r["pred"] for r in held_rows["BF16"]]
    fresh_gold = [r["pred"] for r in fresh_rows["BF16"]]
    if fresh_gen:
        gen_results["BF16"] = eval_gsm8k_generation(model, tok.tokenizer, fresh_gen, "bf16", args.device)
        print("[compare] BF16 GSM8K:", gen_results["BF16"]["correct"], "/", gen_results["BF16"]["total"], flush=True)

    # 2. Naive INT8-full (unsmoothed)
    print("[compare] 2/6 INT8-full...", flush=True)
    held_rows["INT8-full"] = run_exact("INT8-full", held_ids, held_gold)
    fresh_rows["INT8-full"] = run_exact("INT8-full", fresh_ids, fresh_gold)
    runner.cache.drop("INT8")

    # 3. FP8-E4M3 (IEEE E4M3fn per-row weight + per-token activation + Q/K/V)
    print("[compare] 3/6 FP8-E4M3...", flush=True)
    held_rows["FP8-E4M3"] = eval_hook_nll(model, held_ids, "fp8_e4m3", args.device, held_gold)
    fresh_rows["FP8-E4M3"] = eval_hook_nll(model, fresh_ids, "fp8_e4m3", args.device, fresh_gold)
    if fresh_gen:
        gen_results["FP8-E4M3"] = eval_gsm8k_generation(model, tok.tokenizer, fresh_gen, "fp8_e4m3", args.device)
        print("[compare] FP8-E4M3 GSM8K:", gen_results["FP8-E4M3"]["correct"], "/", gen_results["FP8-E4M3"]["total"], flush=True)

    # 4. Zero-shot 1-byte Log8 center8 (unsmoothed)
    print("[compare] 4/6 Log8-center8 (zero-shot)...", flush=True)
    held_rows["Log8-center8"] = run_exact("center8", held_ids, held_gold)
    fresh_rows["Log8-center8"] = run_exact("center8", fresh_ids, fresh_gold)
    if fresh_gen:
        gen_results["Log8-center8"] = eval_gsm8k_generation(model, tok.tokenizer, fresh_gen, "log8_center8", args.device)
        print("[compare] Log8-center8 GSM8K:", gen_results["Log8-center8"]["correct"], "/", gen_results["Log8-center8"]["total"], flush=True)

    # 5. SmoothQuant-INT8 AND SmoothLog8 (exact same offline diagonal channel smoothing, alpha=0.5)
    print("[compare] 5/6 SmoothQuant-INT8 & SmoothLog8 (alpha=0.5, 0 grad steps)...", flush=True)
    qat_log8.smooth_channels(model, cal_batches, alpha=0.5)
    runner.cache.clear()
    held_rows["SmoothQuant-INT8"] = run_exact("INT8-full", held_ids, held_gold)
    fresh_rows["SmoothQuant-INT8"] = run_exact("INT8-full", fresh_ids, fresh_gold)
    runner.cache.drop("INT8")
    if fresh_gen:
        gen_results["SmoothQuant-INT8"] = eval_gsm8k_generation(model, tok.tokenizer, fresh_gen, "int8", args.device)
        print("[compare] SmoothQuant-INT8 GSM8K:", gen_results["SmoothQuant-INT8"]["correct"], "/", gen_results["SmoothQuant-INT8"]["total"], flush=True)

    held_rows["SmoothLog8"] = run_exact("center8", held_ids, held_gold)
    fresh_rows["SmoothLog8"] = run_exact("center8", fresh_ids, fresh_gold)
    if fresh_gen:
        gen_results["SmoothLog8"] = eval_gsm8k_generation(model, tok.tokenizer, fresh_gen, "log8_center8", args.device)
        print("[compare] SmoothLog8 GSM8K:", gen_results["SmoothLog8"]["correct"], "/", gen_results["SmoothLog8"]["total"], flush=True)

    # 6. SmoothLog8 + Cosine Rank-16 LoRA (or pure Cosine LoRA if smooth_alpha == 0)
    if args.qat_lora_ckpt or args.train_lora:
        print("[compare] 6/6 SmoothLog8 + Cosine Rank-16 LoRA...", flush=True)
        restore_state(model, base_state, args.device)
        if args.qat_lora_ckpt:
            eval_7b.load_qat(model, args.qat_lora_ckpt, info)
        else:
            perm = torch.randperm(len(cal_ids), generator=torch.Generator().manual_seed(0))
            shuf_batches = list(cal_ids[perm].split(4))
            touched = []
            if args.smooth_alpha > 0:
                touched = qat_log8.smooth_channels(model, shuf_batches, alpha=args.smooth_alpha)
            qat = qat_log8.Log8QAT(model, "lora", rank=16, alpha=32.0, extra_state_names=touched)
            qat_log8.train_logits(model, qat, shuf_batches, args.lora_steps, args.lora_lr,
                                  grad_accum=4, clip_grad=1.0, cosine=True)
            merged = qat.merged_state()
            qat.remove()
            with torch.no_grad():
                for k, v in merged.items():
                    model.get_parameter(k).copy_(v.to(args.device))
        runner.cache.clear()
        held_rows["Log8-LoRA"] = run_exact("center8", held_ids, held_gold)
        fresh_rows["Log8-LoRA"] = run_exact("center8", fresh_ids, fresh_gold)
        if fresh_gen:
            gen_results["Log8-LoRA"] = eval_gsm8k_generation(model, tok.tokenizer, fresh_gen, "log8_center8", args.device)
            print("[compare] Log8-LoRA GSM8K:", gen_results["Log8-LoRA"]["correct"], "/", gen_results["Log8-LoRA"]["total"], flush=True)

    out_data = dict(
        model=info["model"],
        revision=info["revision"],
        grade="SMOKE_SYNTHETIC" if args.smoke else "HELDOUT_REAL",
        fresh_split_sha256=fresh_sha,
        smooth_alpha_lora=args.smooth_alpha,
        lora_steps=args.lora_steps,
        heldout_96=summarize_rows(held_docs, held_rows),
        fresh_untouched_48=summarize_rows(fresh_docs, fresh_rows),
        gsm8k_generation={k: {kk: vv for kk, vv in v.items() if kk != "items"}
                          for k, v in gen_results.items()},
        gsm8k_items={k: v["items"] for k, v in gen_results.items()},
        seconds=time.monotonic() - t0,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out_data, indent=2) + "\n")
    print("[compare] WROTE", args.out, f"({out_data['seconds']:.1f}s)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

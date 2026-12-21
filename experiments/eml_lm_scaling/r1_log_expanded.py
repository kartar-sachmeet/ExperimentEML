"""Offline paired DeepSeek projection study. See docs/research/R1_LOG_EXPANDED.md."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import resource
import time

import numpy as np
import torch
from torch.nn import functional as F

from . import r1_log_quality as pilot

WORK = Path.home()/".local/share/r1-direct32/20261219-quality-large"
REV = "b08601e04326c79dfdd32d625aee71d232d685c3"
PARQUET = "5f1bea067869d04849c0f975a2b29c4ff47d867f484f5010ea5e861eab246d91"
ROWS = "8a970098c794df2d25494abf3caf6cb8499f57cc54bca35e45b70e168f7d9a74"
COMMIT = "47cd46ab7e8db6d5f5615571f039c9dd3d282cc6"
CODE = "35d30d5cca06d9868cdfc30cfbe0ca9afc86aefedaa11fde57282ad41e6947ee"
MODES = {"BF16": ["BF16"], "INT8": ["INT8", "INT8+A"],
         "Log8": ["Log8", "Log8+A"], "Sym127": ["Sym127+A"]}
NAMES = sum(MODES.values(), [])
PAIRS = [(name, "BF16") for name in NAMES[1:]] + [
    ("Log8", "INT8"), ("Log8+A", "INT8+A"), ("Log8+A", "Sym127+A")]
SEED, DRAWS = 20261219, 10000


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sources():
    raw = (WORK/"rows.json").read_bytes()
    if digest(raw) != ROWS or digest((WORK/"test.parquet").read_bytes()) != PARQUET:
        raise ValueError("WikiText test hash")
    rows = json.loads(raw)
    # Two equations within Constant k filter have the same syntax as titles.
    starts = [i for i, x in enumerate(rows) if i not in (2148, 2150)
              and re.fullmatch(r" = [^=]+ = \n", x)]
    for i, j in zip(starts[:48], starts[1:49], strict=True):
        yield "wiki", str(i), "".join(rows[i+1:j]).strip()
    files = sorted(p for p in (pilot.ROOT/"eml").glob("*.py") if p.name != "__init__.py")
    manifest = ""
    for path in files[:16]:
        name = path.relative_to(pilot.ROOT).as_posix()
        data = path.read_bytes()
        manifest += f"{digest(data)}  {name}\n"
        yield "python", name, data.decode()
    if digest(manifest.encode()) != CODE:
        raise ValueError(f"check eml files against {COMMIT}")


def corpus(tok, smoke):
    docs, sequences = [], []
    for domain, name, text in sources():
        ids = tok.encode(text)[:129]
        if len(ids) != 129 or ids[0] != tok.bos_token_id or ids in sequences:
            raise ValueError(name)
        docs.append(dict(domain=domain, source=name, tokens=128,
                         ids_sha256=digest(np.asarray(ids, dtype="<i4").tobytes())))
        sequences.append(ids)
    if len(docs) != 64:
        raise ValueError("incomplete corpus")
    if smoke:
        docs, sequences = [docs[0], docs[48]], [sequences[0], sequences[48]]
    return docs, torch.tensor(sequences)


def decode(x, mode):
    if mode == "BF16":
        return x
    if mode != "Sym127":
        return pilot.scaled(x, mode)
    scale = x.abs().amax(-1, keepdim=True)
    scale.masked_fill_(scale == 0, 1)
    return (127*(x/scale)).round_().clamp_(-127, 127).div_(127)*scale


def project(layer, x, mode):
    # W and W+A occupy separate halves of the document batch.
    if mode == "Sym127":
        x = decode(x, mode)
    elif mode != "BF16":
        w, a = x.chunk(2)
        x = torch.cat((w, decode(a, mode)))
    return linear_rows(layer, x, mode)


def linear_rows(layer, x, mode):
    out = x.new_empty(*x.shape[:-1], layer.out_features)
    for start in range(0, layer.out_features, 4096):
        s = slice(start, start+4096)
        weight = decode(layer.weight[s].float(), mode)
        bias = None if layer.bias is None else layer.bias[s].float()
        out[..., s] = F.linear(x, weight, bias)
    return out


def measure(logits, labels, gold):
    pred = logits.argmax(-1)
    loss = F.cross_entropy(logits, labels, reduction="none").double().sum().item()
    return dict(loss=loss, correct=int(pred.eq(labels).sum()),
                agree=len(labels) if gold is None else int(pred.eq(gold).sum())), pred


def evaluate(model, layers, ids, mode, gold, smoke):
    variants = MODES[mode]
    for layer in layers:
        layer.forward = lambda x, p=layer: project(p, x, mode)
    emb = model.model.embed_tokens(ids[:, :-1]).float()
    pos = torch.arange(emb.size(1))[None]
    mask = torch.full((emb.size(1),)*2, -torch.inf).triu_(1)
    states = model.model(inputs_embeds=emb.repeat(len(variants), 1, 1),
                         attention_mask=mask[None, None], position_ids=pos,
                         use_cache=False).last_hidden_state
    if smoke and mode == "BF16":
        isolated = model(inputs_embeds=emb[1:2], use_cache=False).logits[0]
        torch.testing.assert_close(model.lm_head(states[1]), isolated, rtol=1e-4, atol=5e-4)
    results = {name: [] for name in variants}
    predictions = []
    for name, h in zip(variants, states.chunk(len(variants)), strict=True):
        # Head can exceed a GiB. Decode it in bounded blocks, preserving activation mode.
        for start in range(0, len(ids), 8):
            pilot.ready()
            x = h[start:start+8]
            if name.endswith("+A"):
                x = decode(x, mode)
            logits = linear_rows(model.lm_head, x, mode)
            for i, row in enumerate(logits, start):
                score, pred = measure(row, ids[i, 1:], None if gold is None else gold[i])
                results[name].append(score)
                if gold is None:
                    predictions.append(pred.tolist())
            del row, logits
    return results, predictions


def summarize(docs):
    rng = np.random.default_rng(SEED)
    summary = {}
    for domain in ("wiki", "python", "all"):
        group = [d for d in docs if domain == "all" or d["domain"] == domain]
        sizes = np.array([d["tokens"] for d in group])
        total = int(sizes.sum())
        scores, loss = {}, {}
        for name in NAMES:
            rows = [d["scores"][name] for d in group]
            loss[name] = np.array([r["loss"] for r in rows])
            nll = float(loss[name].sum()/total)
            agree = sum(r["agree"] for r in rows)
            correct = sum(r["correct"] for r in rows)
            scores[name] = dict(nll=nll, perplexity=math.exp(nll), agree=agree,
                                correct=correct, agreement=agree/total, accuracy=correct/total)
        indices = []
        for label in sorted({d["domain"] for d in group}):
            pool = [i for i, d in enumerate(group) if d["domain"] == label]
            indices.append(rng.choice(pool, size=(DRAWS, len(pool))))
        draws = np.concatenate(indices, axis=1)
        paired = {}
        for a, b in PAIRS:
            diff = loss[a]-loss[b]
            values = diff[draws].sum(1)/sizes[draws].sum(1)
            paired[f"{a} minus {b}"] = dict(delta=float(diff.sum()/total),
                ci95=np.quantile(values, [.025, .975]).tolist(), lower=int((diff < 0).sum()))
        summary[domain] = dict(documents=len(group), tokens=total, scores=scores, paired=paired)
    return summary


def save(path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=2, allow_nan=False)+"\n")
    tmp.replace(path)


@torch.inference_mode()
def run(folder, smoke):
    pilot.ready()
    start = time.monotonic()
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    pilot.r1.check(folder)
    model, tok = pilot.r1.load(folder, torch.bfloat16)
    docs, ids = corpus(tok, smoke)
    layers = [p for p in model.modules() if isinstance(p, torch.nn.Linear)]
    if len(layers) != 197 or any(p.weight.device.type != "cpu" for p in layers):
        raise ValueError("projection layout")
    count = sum(p.weight.numel() for p in layers)
    rows = sum(p.out_features for p in layers)
    other = sum(p.numel() for p in model.parameters())-count
    plan = dict(checkpoint=pilot.r1.SHA, torch=str(torch.__version__), smoke=smoke,
                wiki_revision=REV, parquet_sha256=PARQUET, rows_sha256=ROWS,
                code_revision=COMMIT, code_sha256=CODE, seed=SEED, draws=DRAWS,
                projection_weights=count, rows=rows, other_weights=other,
                packed_bytes={n: 2*other+(2*count if n == "BF16" else count+4*rows)
                              for n in NAMES}, documents=docs)
    path = WORK/("smoke-progress.json" if smoke else "progress.json")
    key = digest(json.dumps(plan).encode()+Path(__file__).read_bytes()+Path(pilot.__file__).read_bytes())
    state = dict(key=key, chunks={}, seconds=0, peak_rss_kib=0)
    if path.exists():
        state = json.loads(path.read_text())
        if state["key"] != key:
            raise ValueError("incompatible resume file")
    else:
        save(WORK/("smoke-plan.json" if smoke else "plan.json"), plan)
    for offset in range(0, len(ids), 16):
        chunk = state["chunks"].setdefault(str(offset), {})
        for mode in MODES:
            if mode in chunk:
                continue
            pilot.ready()
            print("starting", offset, mode, flush=True)
            then = time.monotonic()
            gold = None if mode == "BF16" else torch.tensor(chunk["BF16"]["pred"])
            scores, pred = evaluate(model, layers, ids[offset:offset+16], mode, gold, smoke)
            chunk[mode] = dict(scores=scores, pred=pred, seconds=time.monotonic()-then)
            state["peak_rss_kib"] = max(state["peak_rss_kib"],
                                         resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            state["seconds"] += time.monotonic()-start
            save(path, state)
            print("completed", offset, mode, chunk[mode]["seconds"], state["peak_rss_kib"], flush=True)
            start = time.monotonic()
        for i, doc in enumerate(docs[offset:offset+16]):
            doc["scores"] = {n: data[i] for item in chunk.values() for n, data in item["scores"].items()}
    plan.update(summary=summarize(docs), seconds=state["seconds"], peak_rss_kib=state["peak_rss_kib"],
                chunk_seconds={k: {m: v["seconds"] for m, v in c.items()}
                               for k, c in state["chunks"].items()})
    save(WORK/("smoke.json" if smoke else "summary.json"), plan)
    if not smoke:
        save(pilot.ROOT/"docs/research/R1_LOG_EXPANDED.json", plan)
    print(plan["summary"]["all"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    run(args.folder, args.smoke)

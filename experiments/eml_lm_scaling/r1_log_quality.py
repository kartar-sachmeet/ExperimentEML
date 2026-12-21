"""Bounded offline CPU comparison. Decoded operands, FP32 graph, no RTL inference."""
import argparse
import json
import math
from pathlib import Path
import resource
import runpy
import time

import numpy as np
import torch
from torch.nn import functional as F

from hardware.r1_local.accuracy import encode
from . import deepseek_r1 as r1
from .qwen_integer import UNIT

ROOT = Path(__file__).resolve().parents[2]
FORMATS = {"BF16": 16, "INT8": 8, "Log8": 8, "Log10": 10, "Log12": 12, "R1": 14}
# Frozen evaluation only. No calibration or fitting on these sequences.
TEXT = [
    "The last ferry left the island before sunrise. At the pier, a mechanic checked the fuel gauge and wrote the number in a blue notebook. By noon the fog had lifted and the mainland was visible again.",
    "When water freezes, its volume increases. This explains why a sealed glass bottle can break if you leave it in the freezer overnight. Leave some space at the top of the container.",
    "A library has twelve shelves with eight books on each shelf. After six books are borrowed, the number of books remaining is twelve times eight minus six, which equals ninety.",
    "def count_words(lines):\n    counts = {}\n    for line in lines:\n        for word in line.lower().split():\n            counts[word] = counts.get(word, 0) + 1\n    return counts\n",
    "To reproduce the fault, open two windows and edit the same record in both. Save the first change, then try to save the second. The server should reject the stale version and ask the user to reload.",
    "Dear Mira, thank you for sending the revised schedule. I can meet on Thursday afternoon, but I need to leave by four to catch my train. Could we start at two instead of three?",
    "In a right triangle, the square of the length of the hypotenuse is equal to the sum of the squares of the other two sides. For example, three squared plus four squared equals five squared.",
    "The gardener marked each row with a wooden stake. Two weeks later, small green shoots appeared in the soil. She counted the seedlings every morning and recorded how much rain had fallen during the night.",
]
TASKS = [(p, a) for _, p, a in r1.PROBES] + [
    ("9-4=", "5"), ("3*3=", "9"), (">>> len('cat')\n", "3"),
    (">>> sum([1, 2, 4])\n", "7"), ("1,2,3,4,", "5"),
    ("The capital of France is", " Paris"), ("The opposite of hot is", " cold"),
    ("The first month of the year is", " January"),
]


def ready():
    while int(Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0]) < 16*1024**2:
        time.sleep(5)


def transport():
    values = torch.arange(65536).short().view(torch.bfloat16)
    valid = values.abs() < 2**31
    raw = r1.quant(values[valid])
    decoded = r1.linear(r1.compress(raw))
    if not torch.equal(raw, decoded):
        raise ArithmeticError("14-bit round trip")
    lut = torch.full((65536,), torch.nan)
    lut[valid] = decoded.float() / UNIT
    return lut.numpy()


def normalized(x, mode):
    if mode == "INT8":
        return (128*x).round_().clamp_(-128, 127) / 128
    if mode == "BF16":
        return x.bfloat16().float()
    steps = 1 << (FORMATS[mode]-5)
    a = x.abs()
    index = a.clamp_min(2**-16).log2_().mul_(-steps).add_(1).round_()
    index.clamp_(1, 16*steps-1)
    y = index.neg_().add_(1).div_(steps).exp2_().copysign_(x)
    return y.masked_fill_(a < 2**-16.75, 0)


def scaled(x, mode):
    scale = x.abs().amax(-1, keepdim=True)
    scale.masked_fill_(scale == 0, 1)
    return normalized(x / scale, mode) * scale


def sample(x, w):
    reference = runpy.run_path(str(ROOT / "tests/test_r1_tile.py"))["reference"]
    result = {}
    for mode, op, shift, mask in [("Log8", 0, 8, 255), ("INT8", 1, 0, 255),
                                  ("BF16", 2, 16, 65535)]:
        def codes(row):
            buf, scale = encode(row.numpy())
            return ((np.frombuffer(buf, np.uint32) >> shift) & mask).tolist(), scale

        exact, lane, proxy = [], [], []
        for a, b in zip(x[:32, :16], w[:32, :16].float(), strict=True):
            u, sx = codes(a)
            v, sw = codes(b)
            exact.append(float(a.double() @ b.double()))
            lane.append(reference(op, zip(u, v), 0) * sx * sw / 16384)
            proxy.append(float(scaled(a, mode) @ scaled(b, mode)))
        def error(y):
            return float(np.linalg.norm(np.subtract(y, exact))/np.linalg.norm(exact))
        result[mode] = dict(q14_rel_l2=error(lane), decoded_rel_l2=error(proxy),
                            dots=len(exact))
    return result


def inputs(tok, smoke):
    ids, pos, take, labels, tasks = [], [], [], [], []
    for text in TEXT[:1] if smoke else TEXT:
        seq = tok.encode(text)
        take.extend(range(len(ids), len(ids)+len(seq)-1))
        labels.extend(seq[1:])
        ids.extend(seq[:-1])
        pos.extend(range(len(seq)-1))
    for prompt, answer in TASKS[:1] if smoke else TASKS:
        seq = tok.encode(prompt)
        target = tok.encode(answer, add_special_tokens=False)
        if len(target) != 1:
            raise ValueError((prompt, target))
        tasks.append(target[0])
        ids.extend(seq)
        pos.extend(range(len(seq)))
        take.append(len(ids)-1)
    i = torch.arange(len(ids))
    pos = torch.tensor(pos)
    visible = (i <= i[:, None]) & (i >= (i-pos)[:, None])
    mask = torch.zeros(visible.shape).masked_fill_(~visible, -torch.inf)
    return torch.tensor(ids), pos, mask, take, torch.tensor(labels), torch.tensor(tasks)


def score(logits, gold, labels, tasks, tok):
    n = len(labels)
    pred = logits.argmax(-1)
    nll = float(F.cross_entropy(logits[:n], labels, reduction="none").double().mean())
    delta = logits[:n] - gold[:n]
    return dict(nll=nll, perplexity=math.exp(nll),
                greedy_matches=int((pred[:n] == gold[:n].argmax(-1)).sum()),
                target_hits=int((pred[:n] == labels).sum()),
                logit_rel_l2=float(delta.norm()/gold[:n].norm()),
                logit_max_abs=float(delta.abs().max()),
                task_hits=int((pred[n:] == tasks).sum()),
                task_matches=int((pred[n:] == gold[n:].argmax(-1)).sum()),
                predictions=[tok.decode([i]) for i in pred[n:].tolist()])


@torch.inference_mode()
def run(folder, smoke):
    ready()
    start = time.monotonic()
    torch.set_num_threads(2)
    r1.check(folder)
    model, tok = r1.load(folder, torch.bfloat16)
    ids, pos, mask, take, labels, tasks = inputs(tok, smoke)
    lut = transport()
    projections = [m for m in model.modules() if isinstance(m, torch.nn.Linear)]
    count = sum(m.weight.numel() for m in projections)
    rows = sum(m.out_features for m in projections)
    other = sum(p.numel() for p in model.parameters()) - count
    if len(projections) != 197 or next(model.parameters()).device.type != "cpu":
        raise ValueError("model")
    report = dict(checkpoint=r1.SHA, torch=str(torch.__version__), smoke=smoke,
                  tokens=len(labels), tasks=len(tasks), projection_weights=count,
                  rows=rows, other_weights=other, results={})
    emb = model.model.embed_tokens(ids).float()
    standalone = model(input_ids=torch.tensor([tok.encode(TASKS[0][0])]),
                       use_cache=False).logits[0, -1].float()
    gold = None
    for mode, bits in FORMATS.items():
        ready()
        paired = mode not in ("BF16", "R1")
        batch = 2 if paired else 1
        def project(p, x):
            if "tile_sample" not in report:
                report["tile_sample"] = sample(x[0], p.weight)
            if paired:
                x = torch.stack([x[0], scaled(x[1], mode)])
            out = x.new_empty(*x.shape[:-1], p.out_features)
            for i in range(0, p.out_features, 4096):
                s = slice(i, i+4096)
                w = p.weight[s]
                if mode == "R1":
                    decoded = torch.from_numpy(lut[w.view(torch.int16).numpy().view(np.uint16)])
                else:
                    decoded = scaled(w.float(), mode) if paired else w.float()
                bias = None if p.bias is None else p.bias[s].float()
                out[..., s] = F.linear(x, decoded, bias)
            return out

        for p in projections:
            p.forward = project.__get__(p)
        states = model.model(inputs_embeds=emb.expand(batch, -1, -1),
                             position_ids=pos[None], attention_mask=mask[None, None],
                             use_cache=False).last_hidden_state
        logits = model.lm_head(states[:, take])
        if gold is None:
            gold = logits[0].clone()
            first = gold[len(labels)]
            report["native_bf16_first_task"] = dict(
                token=int(standalone.argmax()), proxy_token=int(first.argmax()),
                logit_rel_l2=float((first-standalone).norm()/standalone.norm()))
            if smoke:
                # Isolate the packed mask from the change of arithmetic precision.
                seq = torch.tensor([tok.encode(TASKS[0][0])])
                isolated = model(inputs_embeds=model.model.embed_tokens(seq).float(),
                                 use_cache=False).logits[0, -1]
                report["isolated_fp32_rel_l2"] = float((first-isolated).norm()/isolated.norm())
                torch.testing.assert_close(first, isolated, rtol=1e-4, atol=5e-4)
        for j in range(batch):
            name = mode + ("+A" if j else "")
            row = score(logits[j], gold, labels, tasks, tok)
            row["packed_bytes"] = other*2 + count*bits//8 + (4*rows if paired else 0)
            report["results"][name] = row
            print(name, row, flush=True)
        del logits
        if smoke:
            break
    report["peak_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    report["seconds"] = time.monotonic()-start
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    data = run(args.folder, args.smoke)
    output = json.dumps(data, indent=2, allow_nan=False)+"\n"
    if args.smoke:
        print(output)
    else:
        (ROOT/"docs/research/R1_LOG_QUALITY.json").write_text(output)

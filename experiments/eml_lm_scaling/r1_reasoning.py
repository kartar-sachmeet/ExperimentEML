"""Frozen forced-choice probes for decoded DeepSeek projections."""
import argparse
from importlib.metadata import version
import json
from pathlib import Path
import random
import resource
import time

import numpy as np
import torch

from . import r1_log_expanded as base

WORK = Path.home()/".local/share/r1-direct32/20261219-reasoning"
ARCHIVE = base.pilot.ROOT/"docs/research/R1_REASONING.json"
SEED = 19122026
LABELS = "ABCD"
MODES = {"BF16": "BF16", "INT8+A": "INT8", "Log8+A": "Log8"}
DOMAINS = ("math", "python", "reading")
LEVELS = ("short", "extended")


def arithmetic(rng, hard, variant):
    a, b, c, d = rng.randint(3, 10), rng.randint(4, 12), rng.randint(1, 3), rng.randint(2, 5)
    if not variant:
        text = f"A shop has {a} packs of {b} pens each. It sells {c} loose pen" + ("s" if c != 1 else "")
        y = a*b-c
        check = sum([b]*a)-c
        if hard:
            text += f", then receives {d} more packs of the same size"
            y += d*b
            check = (a+d)*b-c
        text += ". How many pens remain?"
    else:
        text = f"A bus starts with {a+b} riders. At each of {d} stops, {b} board"
        y = a+b+d*b
        check = a+b+sum([b]*d)
        if hard:
            text += f" and {c} get off"
            y -= c*d
            check = a+b+sum([b-c]*d)
        text += ". How many riders are on board now?"
    if y != check:
        raise ValueError(text)
    return text, y


def python_task(rng, hard, variant):
    xs = rng.sample(range(1, 10), 6 if hard else 4)
    k = rng.randint(2, 5)
    # Render only fixed templates. Cross-check using equivalent identities.
    text = f"What does Python print?\nx = {xs}\n"
    if not variant:
        if hard:
            text += f"n = {k}\nfor v in x:\n    if v % 2 == 1:\n        n += v\nprint(n)"
            y = k+sum(v for v in xs if v % 2)
            check = k+sum(xs)-sum(v for v in xs if not v & 1)
        else:
            text += f"print(x[1] + {k})"
            y, check = xs[1]+k, xs[-3]+k
    elif hard:
        text += f"x.reverse()\nprint(sum(x[1::2]) + {k})"
        y, check = sum(xs[::-1][1::2])+k, xs[0]+xs[2]+xs[4]+k
    else:
        text += "print(x[0] * x[-1])"
        y, check = xs[0]*xs[-1], xs[0]*xs[3]
    if y != check:
        raise ValueError(text)
    return text, y


def reading(rng, hard, variant):
    n = 10 if hard else 4
    names = rng.sample("Ada Bo Cora Dan Eve Finn Gail Hugo Iris Jo Kai Luz Nora Omar Pia Raj".split(), n)
    places = rng.sample("Rome Oslo Lima York Paris Tokyo Delhi Cairo Perth Lisbon Berlin Prague".split(), n)
    colors = rng.sample("red blue green orange pink black white yellow brown purple gray silver".split(), n)
    i = rng.randrange(n)
    if hard:
        facts = [f"{names[j]} carried the {colors[j]} bag." for j in range(n)]
        routes = [f"The {colors[j]} bag went to {places[j]}." for j in range(n)]
        rng.shuffle(routes)
        facts += routes
        who = dict(zip(names, colors))
        where = dict(zip(colors, places))
        mapping = {name: where[color] for name, color in who.items()}
    else:
        facts = [f"{name} took a bag to {place}." for name, place in zip(names, places)]
        mapping = dict(zip(names, places))
    if mapping[names[i]] != places[i]:
        raise ValueError("route")
    if variant:
        question = f"Who carried the bag bound for {places[i]}?"
        options = names
    else:
        question = f"Where did the bag carried by {names[i]} go?"
        options = places
    return " ".join(facts)+"\n"+question, options[i], rng.sample(options[:i]+options[i+1:], 3)


def examples(smoke=False):
    rng = random.Random(SEED+int(smoke))
    seen, items, controls = set(), [], []
    for domain in DOMAINS:
        for level in LEVELS:
            if smoke and level == "short":
                continue
            slots = list(range(4))*4
            rng.shuffle(slots)
            rotated = set()
            for j, slot in enumerate(slots[:1] if smoke else slots):
                while True:
                    args = (rng, level == "extended", j % 2)
                    if domain == "reading":
                        text, answer, others = reading(*args)
                    else:
                        fn = arithmetic if domain == "math" else python_task
                        text, number = fn(*args)
                        answer = str(number)
                        others = [str(number+d) for d in rng.sample(
                            [v for v in (-5, -3, -2, -1, 1, 2, 3, 5) if number+v >= 0], 3)]
                    if text not in seen:
                        seen.add(text)
                        break
                others.insert(slot, answer)
                row = dict(id=len(items), domain=domain, level=level, question=text,
                           options=others, gold=slot, control=False)
                items.append(row)
                if not smoke and slot not in rotated:
                    rotated.add(slot)
                    controls.append(dict(row, options=others[-1:]+others[:-1],
                                         gold=(slot+1)%4, control=True))
    return items+controls


def prompt(row):
    options = "\n".join(f"{k}. {v}" for k, v in zip(LABELS, row["options"], strict=True))
    return f'Choose the correct answer.\n{row["question"]}\n{options}\nAnswer:'


def tokenize(tok, rows):
    choices = [tok.encode(" "+k, add_special_tokens=False) for k in LABELS]
    if any(len(c) != 1 for c in choices) or len({c[0] for c in choices}) != 4:
        raise ValueError(choices)
    sequences = []
    for row in rows:
        text = prompt(row)
        ids = tok.encode(text)
        if ids[0] != tok.bos_token_id or any(tok.encode(text+" "+k) != ids+c
                                             for k, c in zip(LABELS, choices)):
            raise ValueError("label boundary")
        row.update(tokens=len(ids), sha256=base.digest(np.asarray(ids, dtype="<i4").tobytes()))
        sequences.append(ids)
    return sequences, [c[0] for c in choices]


def ready(gib):
    while int(Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0]) < gib*1024**2:
        time.sleep(5)


def project(layer, x, mode):
    return base.linear_rows(layer, base.decode(x, mode), mode)


def evaluate(model, layers, batch, choices, mode, smoke):
    for layer in layers:
        layer.forward = lambda x, p=layer: project(p, x, mode)
    lengths = torch.tensor(list(map(len, batch)))
    width = int(lengths.max())
    ids = torch.tensor([s+[0]*(width-len(s)) for s in batch])
    emb = model.model.embed_tokens(ids).float()
    # Causal attention excludes all right padding at the scored positions.
    mask = torch.full((width, width), -torch.inf).triu_(1)
    states = model.model(inputs_embeds=emb, attention_mask=mask[None, None],
                         position_ids=torch.arange(width)[None], use_cache=False).last_hidden_state
    final = states[torch.arange(len(batch)), lengths-1]
    # Per-output-row scales allow selecting only the four head rows.
    head = model.lm_head
    logits = torch.nn.functional.linear(base.decode(final, mode),
                                        base.decode(head.weight[choices].float(), mode))
    if smoke:
        isolated = model.model(inputs_embeds=emb[:1, :lengths[0]], use_cache=False).last_hidden_state
        full = project(head, final, mode)[:, choices]
        torch.testing.assert_close(logits, full, atol=.0001, rtol=1e-5)
        solo = project(head, isolated[:, -1], mode)[:, choices]
        print(mode, "isolated minus packed", (solo-logits[:1]).tolist(), flush=True)
        if mode == "BF16":
            torch.testing.assert_close(logits[:1], solo, atol=.001, rtol=1e-4)
    return logits.tolist()


def batches(sequences):
    group = []
    for i in sorted(range(len(sequences)), key=lambda i: len(sequences[i])):
        if group and (len(group)+1)*len(sequences[i]) > 2400:
            yield group
            group = []
        group.append(i)
    yield group


@torch.inference_mode()
def run(folder, smoke):
    WORK.mkdir(parents=True, exist_ok=True)
    prefix = "check-" if smoke else ""
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    base.pilot.r1.check(folder)
    ready(15)
    model, tok = base.pilot.r1.load(folder, torch.bfloat16)
    layers = [p for p in model.modules() if isinstance(p, torch.nn.Linear)]
    if len(layers) != 197 or model.lm_head.bias is not None or any(
            p.weight.device.type != "cpu" or p.weight.dtype != torch.bfloat16 for p in layers):
        raise ValueError("projection layout")
    rows = examples(smoke)
    sequences, choices = tokenize(tok, rows)
    groups = list(batches(sequences))
    plan = dict(checkpoint=base.pilot.r1.SHA, smoke=smoke, seed=SEED+int(smoke),
                packages={k: version(k) for k in ("torch", "numpy", "transformers")},
                choices=choices, batches=groups, rows=rows,
                sources={Path(p).name: base.digest(Path(p).read_bytes()) for p in
                         (__file__, base.__file__, base.pilot.__file__, base.pilot.r1.__file__)})
    path = WORK/(prefix+"plan.json")
    if path.exists() and json.loads(path.read_text()) != plan:
        raise ValueError("incompatible plan")
    base.save(path, plan)
    key = base.digest(path.read_bytes())
    path = WORK/(prefix+"progress.json")
    state = dict(plan_sha256=key, completed={})
    if path.exists():
        state = json.loads(path.read_text())
        if state["plan_sha256"] != key:
            raise ValueError("incompatible progress")
    print("batches", list(map(len, groups)), "tokens", sum(map(len, sequences)), choices, flush=True)
    for i, group in enumerate(groups):
        for name, mode in MODES.items():
            tag = f"{i}-{name}"
            if tag in state["completed"]:
                continue
            ready(10)
            then = time.monotonic()
            logits = evaluate(model, layers, [sequences[j] for j in group], choices, mode, smoke)
            entry = dict(seconds=time.monotonic()-then, logits=logits,
                         rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            state["completed"][tag] = entry
            base.save(path, state)
            print(tag, entry["seconds"], entry["rss_kib"], flush=True)



def summarize(rows):
    result = {}
    for scope in ("all", *DOMAINS, *LEVELS):
        group = [r for r in rows if not r["control"] and scope in ("all", r["domain"], r["level"])]
        rng = np.random.default_rng(SEED)
        strata = sorted({(r["domain"], r["level"]) for r in group})
        draws = []
        for key in strata:
            pool = [i for i, r in enumerate(group) if (r["domain"], r["level"]) == key]
            draws.append(rng.choice(pool, size=(base.DRAWS, len(pool))))
        indices = np.concatenate(draws, axis=1)
        scores, metrics, paired = {}, {}, {}
        for name in MODES:
            logits = np.array([r["logits"][name] for r in group], dtype=float)
            if logits.shape != (len(group), 4) or not np.isfinite(logits).all():
                raise ValueError("invalid scores")
            pred = logits.argmax(1)
            gold = np.array([r["gold"] for r in group])
            correct = (pred == gold).astype(float)
            loss = np.logaddexp.reduce(logits, axis=1)-logits[np.arange(len(group)), gold]
            metrics[name] = dict(accuracy=correct, nll=loss)
            scores[name] = dict(correct=int(correct.sum()), accuracy=float(correct.mean()),
                                nll=float(loss.mean()), positions=np.bincount(pred, minlength=4).tolist())
            for other in list(scores)[:-1]:
                pair = {}
                for field, values in metrics[name].items():
                    diff = values-metrics[other][field]
                    ci = np.quantile(diff[indices].mean(1), [.025, .975])
                    pair[field] = dict(delta=float(diff.mean()), ci95=ci.tolist(),
                                       positive=int((diff > 0).sum()), negative=int((diff < 0).sum()))
                paired[f"{name} minus {other}"] = pair
        result[scope] = dict(n=len(group), scores=scores, paired=paired)
    primary = {r["id"]: r for r in rows if not r["control"]}
    controls = [r for r in rows if r["control"]]
    rotation = dict(n=len(controls))
    for name in MODES:
        before = np.array([np.argmax(primary[r["id"]]["logits"][name]) for r in controls])
        after = np.array([np.argmax(r["logits"][name]) for r in controls])
        gold = np.array([r["gold"] for r in controls])
        rotation[name] = dict(same_letter=int((before == after).sum()),
                              same_answer=int(((before+1)%4 == after).sum()),
                              original_correct=int(((before+1)%4 == gold).sum()),
                              rotated_correct=int((after == gold).sum()))
    return dict(primary=result, rotation=rotation)


def archive():
    plan = (WORK/"plan.json").read_bytes()
    data = json.loads(plan)
    state = json.loads((WORK/"progress.json").read_text())
    if state["plan_sha256"] != base.digest(plan) or data["smoke"]:
        raise ValueError("plan mismatch")
    timings = {}
    for i, group in enumerate(data["batches"]):
        for name in MODES:
            tag = f"{i}-{name}"
            entry = state["completed"][tag]
            timings[tag] = dict(seconds=entry["seconds"], rss_kib=entry["rss_kib"])
            for j, logits in zip(group, entry["logits"], strict=True):
                data["rows"][j].setdefault("logits", {})[name] = logits
    data.update(summary=summarize(data["rows"]), timings=timings,
                plan_sha256=state["plan_sha256"], draws=base.DRAWS)
    base.save(WORK/"summary.json", data)
    base.save(ARCHIVE, data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    run(args.folder, args.smoke)
    if not args.smoke:
        archive()

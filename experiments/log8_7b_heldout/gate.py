"""Paired document bootstrap, Holm-Bonferroni gate and the Gate T1-2 decision.

``summarize`` generalizes ``r1_full_block_log8.summarize`` from its fixed
wiki/python strata to any domain list: same seed, whole-document draws with
replacement within each domain, indices shared across modes, pooled ratio
estimator and pointwise 2.5/97.5 percentiles. With domains ("wiki", "python")
it reproduces the original numbers exactly (tested).

The pre-registered gate (docs/research/LOG8_7B_HELDOUT_PROTOCOL.md) tests, for
every (model, config) in the primary family, H0: delta NLL vs BF16 >= +0.02
nats/token against H1: delta < +0.02. One-sided alpha is 0.025, the level of
the upper endpoint of a two-sided 95% interval. Holm step-down over the whole
family: rank hypotheses by bootstrap p-value; the i-th (0-based) uses the
1 - alpha/(m - i) percentile as its adjusted upper bound and passes only if it
and every earlier hypothesis pass. Configs that were not run stay in m.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

SEED, DRAWS = 20261219, 20000
MARGIN, ALPHA = 0.02, 0.025
KEYS = ("nll", "agreement", "accuracy", "ppl")
PRIMARY_MODELS = ("Qwen/Qwen2.5-7B", "meta-llama/Llama-3.1-8B")
# Gate T1-2 as worded names "center8+k2 or Log8-QAT"; selective-k2 is reported in
# the same Holm family but excluded from this literal reading.
LITERAL_CONFIGS = ("center8-k2", "center8-k2@10", "qat-center8")
PRIMARY_CONFIGS = ("center8-k2", "center8-k2@10", "selective-k2:0.125",
                   "selective-k2:0.25", "selective-k2:0.5", "qat-center8")


def indices(docs, domains, seed=SEED, draws=DRAWS):
    rng = np.random.default_rng(seed)
    strata = []
    for domain in domains:
        pool = [i for i, d in enumerate(docs) if d["domain"] == domain]
        if pool:
            strata.append(rng.choice(pool, (draws, len(pool))))
    return np.concatenate(strata, axis=1)


def summarize(docs, modes, domains, seed=SEED, draws=DRAWS, reference="BF16"):
    """Returns (scores, samples). samples[mode] has shape (draws, 4) over KEYS."""
    idx = indices(docs, domains, seed, draws)
    counts = np.array([d["tokens"] for d in docs])
    scores, samples = {}, {}
    for mode in modes:
        values = np.array([[d["scores"][mode][k] for k in ("loss", "agree", "correct")]
                           for d in docs])
        point = values.sum(0) / counts.sum()
        boot = values[idx].sum(1) / counts[idx].sum(1)[:, None]
        point = np.append(point, np.exp(point[0]))
        boot = np.column_stack((boot, np.exp(boot[:, 0])))
        samples[mode] = boot
        row = scores[mode] = dict(zip(KEYS, point.tolist()))
        row["ci95"] = dict(zip(KEYS, np.quantile(boot, [.025, .975], axis=0).T.tolist()))
        if mode != reference and reference in samples:
            ci = np.quantile(boot - samples[reference], [.025, .975], axis=0).T
            row["minus_" + reference] = {
                k: dict(delta=row[k] - scores[reference][k], ci95=c.tolist())
                for k, c in zip(KEYS, ci)}
    return scores, samples


def holm(deltas, family, margin=MARGIN, alpha=ALPHA):
    """deltas: {hypothesis: bootstrap draws of delta NLL}. family: every
    pre-registered hypothesis name, run or not. Returns per-hypothesis rows."""
    m = len(family)
    rows = {}
    for h in family:
        d = deltas.get(h)
        if d is None:
            rows[h] = dict(run=False, p=1.0)
            continue
        rows[h] = dict(run=True, delta=float(np.mean(d)), p=float((1 + (d >= margin).sum()) / (len(d) + 1)),
                       upper95=float(np.quantile(d, 1 - alpha)),
                       bonferroni_upper=float(np.quantile(d, 1 - alpha / m)))
    order = sorted(family, key=lambda h: (rows[h]["p"], h))
    passing, adjusted = True, 0.0
    for i, h in enumerate(order):
        r = rows[h]
        adjusted = max(adjusted, min(1.0, (m - i) * r["p"]))
        r.update(rank=i, level=alpha / (m - i), holm_p=adjusted)
        if r["run"]:
            r["holm_upper"] = float(np.quantile(deltas[h], 1 - alpha / (m - i)))
            passing = passing and r["holm_upper"] < margin
        else:
            passing = False
        r["pass"] = bool(passing)
    return rows


def model_family(model):
    return [f"{model}|{c}" for c in PRIMARY_CONFIGS]


def deltas_from_result(result):
    """Recompute paired NLL draws for one model's saved per-document scores."""
    docs, domains = result["documents"], result["plan"]["domains"]
    modes = [m for m in result["modes"] if m in PRIMARY_CONFIGS or m == "BF16"]
    _, samples = summarize(docs, modes, domains, result["plan"]["seed"], result["plan"]["draws"])
    return {f"{result['plan']['model']}|{m}": samples[m][:, 0] - samples["BF16"][:, 0]
            for m in modes if m != "BF16"}


def decide(results):
    """Gate T1-2 over the primary family. results: per-model result JSON dicts.
    Synthetic smoke results never count and are rejected here."""
    family = [h for model in PRIMARY_MODELS for h in model_family(model)]
    deltas = {}
    for r in results:
        if r["plan"].get("grade") != "HELDOUT_REAL":
            raise ValueError("only real held-out runs can enter the gate")
        if r["plan"]["model"] not in PRIMARY_MODELS:
            continue
        deltas.update(deltas_from_result(r))
    rows = holm(deltas, family)
    passed = [h for h in family if rows[h]["pass"]]
    literal = [h for h in passed if h.split("|")[1] in LITERAL_CONFIGS]
    return dict(family=family, m=len(family), margin=MARGIN, alpha=ALPHA, rows=rows,
                passed=passed, literal_passed=literal,
                literal_decision="PASS" if literal else "STOP",
                decision="PASS" if passed else "STOP",
                trigger=None if passed else
                "Gate T1-2 failed: Track 4 frozen ($75,000 not committed); silicon spend stops "
                "at Track 1; re-cut the plan around quality research and Certify")


def fmt(x, digits=6):
    return "—" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:+.{digits}f}"


def markdown(decision):
    lines = [f"# Gate T1-2 decision: **{decision['decision']}**", "",
             f"Literal reading (center8+k2 and Log8-QAT rows only): "
             f"**{decision['literal_decision']}**.", "",
             f"Family m = {decision['m']} (primary models x configs), one-sided alpha "
             f"{decision['alpha']}, margin +{decision['margin']} nats/token. Holm step-down.", "",
             "| Hypothesis | Run | Δ NLL | p | Holm p | Holm upper | Pass |",
             "|---|---|---:|---:|---:|---:|---|"]
    for h in decision["family"]:
        r = decision["rows"][h]
        lines.append(f"| {h} | {'yes' if r['run'] else 'no'} | {fmt(r.get('delta'))} | "
                     f"{r['p']:.5f} | {r['holm_p']:.5f} | {fmt(r.get('holm_upper'))} | "
                     f"{'PASS' if r['pass'] else '—'} |")
    if decision["trigger"]:
        lines += ["", f"**Stop trigger.** {decision['trigger']}."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path, nargs="+", help="per-model eval_7b JSON outputs")
    parser.add_argument("--json", type=Path, required=True)
    parser.add_argument("--markdown", type=Path, required=True)
    args = parser.parse_args()
    d = decide([json.loads(p.read_text()) for p in args.results])
    args.json.write_text(json.dumps(d, indent=2) + "\n")
    args.markdown.write_text(markdown(d))
    print(d["decision"], d["passed"])

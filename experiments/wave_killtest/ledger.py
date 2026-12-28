"""Aggregate frozen runs, including the resampled paired differences."""

import hashlib
import json

import numpy as np
import torch

from experiments.fast_bilinear_gate.audit import audit

from .account import account
from .probe import ARMS as PROBES
from .run import ARMS, HERE, PIN, SEEDS, corpus

DOC = HERE.parents[1] / "docs/research/WAVE_AND_BILINEAR_KILLTEST.json"
GATE = HERE.parent / "fast_bilinear_gate"


def stats(x):
    # Independent seed clusters, shared resampled frame indices across clusters.
    rng = np.random.default_rng(5274)
    per = x.mean(axis=1, dtype=np.float64)
    boot = []
    for _ in range(32):
        rows = rng.integers(0, 3, size=(64, 3))
        frames = rng.integers(0, x.shape[1], size=(64, x.shape[1]))
        boot.extend(
            x[rows[:, :, None], frames[:, None, :]].mean((1, 2), dtype=np.float64)
        )
    return {
        "per_seed": per.tolist(),
        "mean": float(per.mean()),
        "sd": float(per.std(ddof=1)),
        "ci95": np.quantile(boot, [0.025, 0.975]).tolist(),
        "wins": int(sum(per < 0)),
    }


def collect():
    train, val, test = corpus()
    data = {}
    tuning = {}
    for a in ARMS:
        tuning[a] = []
        for s in SEEDS:
            with np.load(HERE / f"{a}-{s}.npz") as z:
                tuning[a].append({"lr": float(z["lr"]), "val": z["scores"].tolist()})
                for k in z.files:
                    if k in ("lr", "scores"):
                        continue
                    assert z[k].shape == (len(test),) and np.isfinite(z[k]).all()
                    data.setdefault(k, []).append(z[k])
    data = {k: np.stack(v) for k, v in data.items()}
    arms = {k: {"loss": stats(v), "cost": account(k)} for k, v in data.items()}
    for v in arms.values():
        v["loss"].pop("wins")
    for a in PROBES:
        rows = [json.loads((HERE / f"{a}-{s}.json").read_text()) for s in SEEDS]
        # Both members must be correct for a pair success.
        rates = {
            k: sum(r["retrieval"][k][1] for r in rows) / (3 * 128)
            for k in rows[0]["retrieval"]
        }
        arms[a].update(
            probes=rows,
            paired_rates=rates,
            paired_mean=float(np.mean(list(rates.values()))),
            scope=float(np.mean([rates["128_1"], rates["512_1"]])),
            long_nll=float(np.mean([r["long_nll"] for r in rows])),
        )
        if "int8_nll" in rows[0]:
            arms[a]["int8_delta"] = [
                r["int8_nll"] - v for r, v in zip(rows, arms[a]["loss"]["per_seed"])
            ]
    pairs = [("W2", a) for a in ["Byte", "Flop", "Small", "Small32", "B1", "B0"]]
    real = {"W3": "Real", "W4": "Real4", "Hybrid": "RealHybrid"}
    pairs.extend((a, b) for a, r in real.items() for b in ("B0", r))
    diff = {a + "-" + b: stats(data[a] - data[b]) for a, b in pairs}
    low = diff["W2-Byte"]
    stop = (
        low["wins"] < 3
        or diff["W2-B1"]["mean"] > 0.03
        or diff["W2-Flop"]["mean"] >= 0
        or diff["W2-B1"]["mean"] >= 0
    )
    gates = {
        "D2": {
            "verdict": "STOP_WAVE_DIRECTION2" if stop else "REVIEW",
            "wins": low["wins"],
            "byte_margin": low["mean"] <= -0.015 and low["ci95"][1] < 0,
            "within_int4": diff["W2-B1"]["mean"] <= 0.020,
            "matched_projection_macs": arms["W2"]["cost"]["projection_macs"]
            == arms["Flop"]["cost"]["projection_macs"],
            "carrier_overhead": arms["W2"]["cost"]["carrier_sin_cos"],
        }
    }
    checks = {}
    for a, b in real.items():
        w = arms[a]
        delta = diff[a + "-" + b]
        reduction = (
            1
            - w["cost"]["contexts"][512]["total"]
            / arms["B0"]["cost"]["contexts"][512]["total"]
        )
        real_reduction = (
            1
            - arms[b]["cost"]["contexts"][512]["total"]
            / arms["B0"]["cost"]["contexts"][512]["total"]
        )
        checks[a] = {
            "phase": delta["mean"] <= -0.01
            and delta["wins"] == 3
            or w["paired_mean"] - arms[b]["paired_mean"] >= 0.10,
            "memory_reduction": reduction,
            "competitive": diff[a + "-B0"]["mean"] <= 0.015
            and reduction >= 0.40
            and w["scope"] >= 0.9 * arms["B0"]["scope"],
            "stable": max(w["int8_delta"]) <= 0.01
            and all(p["unstable"] == 0 for p in w["probes"]),
            "dominated": any(
                diff[a + "-" + other]["mean"] >= 0
                and w["scope"] <= arms[other]["scope"]
                for other in ("B0", b)
            ),
            "scope_vs_real": w["scope"] - arms[b]["scope"],
            "beats_real_scope": w["scope"] >= arms[b]["scope"],
            "real_control_competitive": arms[b]["loss"]["mean"]
            - arms["B0"]["loss"]["mean"]
            <= 0.015
            and real_reduction >= 0.40
            and arms[b]["scope"] >= 0.9 * arms["B0"]["scope"],
            "sheet_conversions": w["cost"]["sheet_conversions"],
            "positive_only_real_control": True,
        }
    for a in ("W4", "Hybrid"):
        passed = (
            (checks["W3"]["phase"] or checks[a]["phase"])
            and checks[a]["competitive"]
            and checks[a]["stable"]
        )
        stop = (
            all(checks[k]["dominated"] for k in ("W3", a))
            or not any(checks[k]["phase"] for k in ("W3", a))
            or all(
                diff[k + "-B0"]["mean"] > 0.030 or arms[k]["scope"] == 0
                for k in ("W3", a)
            )
        )
        pass_label = (
            "CONDITIONAL_SOFTWARE_ONLY"
            if checks[a]["sheet_conversions"] == 0
            else "PASS_D3"
        )
        gates["D3_" + a] = (
            "STOP_WAVE_DIRECTION3" if stop else pass_label if passed else "UNRESOLVED"
        )
    gates["D3_checks"] = checks
    profile = json.loads((GATE / "profile.json").read_text())
    prover = profile["prover"]
    gates["bilinear"] = (
        "PARK_REFERENCE_LIBRARY" if prover["amdahl"] < 1.10 else "REVIEW"
    )
    return dict(
        spend_usd=0,
        grade="SIMULATED_FLOAT",
        seeds=SEEDS,
        torch=str(torch.__version__),
        corpus_sha256=PIN,
        frame_hash={
            k: hashlib.sha256(x.byte().numpy().tobytes()).hexdigest()
            for k, x in zip(("train", "val", "test"), (train, val, test))
        },
        train_tokens=8192 * 128,
        pilot_tokens_per_rate=1024 * 128,
        test_frames=len(test),
        tuning=tuning,
        arms=arms,
        payloads=json.loads((HERE / "payloads.json").read_text()),
        paired_delta=diff,
        gates=gates,
        kernels=audit(),
        overflow=json.loads((GATE / "overflow.json").read_text()),
        **profile,
    )


if __name__ == "__main__":
    torch.set_num_threads(1)
    DOC.write_text(json.dumps(collect(), indent=2, allow_nan=False) + "\n")

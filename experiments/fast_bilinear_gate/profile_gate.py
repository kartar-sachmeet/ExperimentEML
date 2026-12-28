import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
CAT = HERE.parents[1] / "EML-based Products/eml-fast-bilinear"


def bench():
    header = (CAT / "c99/fast_bilinear_kernels.h").read_text()
    cases = re.findall(
        r"void (\w+mult)\(const int64_t lhs\[(\d+)\], const int64_t rhs\[(\d+)\], int64_t out\[(\d+)\]",
        header,
    )
    assert len(cases) == 13
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        Path(tmp, "cases.inc").write_text(
            "".join("RUN(" + ",".join(c) + ");\n" for c in cases)
        )
        exe = Path(tmp, "bench")
        subprocess.run(
            [
                "gcc",
                "-std=c99",
                "-O3",
                "-march=native",
                "-I",
                CAT / "c99",
                "-I",
                tmp,
                HERE / "bench.c",
                "-o",
                exe,
            ],
            check=True,
            env=dict(os.environ, TMPDIR=tmp),
        )
        lines = subprocess.check_output([exe], text=True).splitlines()
    result = {}
    for line in lines:
        name, n, ref, fast = line.split()
        result.setdefault(name, {}).setdefault(n, {"pairs_ns": []})["pairs_ns"].append(
            [float(ref), float(fast)]
        )
    for data in result.values():
        for row in data.values():
            a, b = map(median, zip(*row["pairs_ns"]))
            row.update(reference=a, fast=b, speedup=a / b)
    return result


def prover():
    data = {"reference": [], "fast": []}
    for block in (HERE / "trace.log").read_text().split("ROUND ")[1:]:
        i, n = map(int, block.splitlines()[0].split())
        if i < 2:
            continue
        count, wit, check, prove, digest = map(int, block.split("DATA ")[1].split())
        times = {
            k.strip(): float(v) * {"s": 1e3, "ms": 1, "µs": 1e-3, "ns": 1e-6}[u]
            for k, v, u in re.findall(r"End: +([^\.\n]+)\.+([\d.]+)(\w+)", block)
        }
        msm = sum(v for k, v in times.items() if k.startswith("Compute "))
        qap = times["R1CS to QAP witness map"]
        data[["reference", "fast"][n]].append(
            {
                "constraints": count,
                "witness_ms": wit / 1e6,
                "check_ms": check / 1e6,
                "external_hash_ms": digest / 1e6,
                "prove_ms": prove / 1e6,
                "msm_stages_ms": msm,
                "qap_fft_ms": qap,
                "msm_share": msm * 1e6 / prove,
                "qap_share": qap * 1e6 / prove,
                "synthesis_ms": times["Constraint synthesis"],
                "inline_ms": times["Inlining LCs"],
                "check_plus_prove_ms": (wit + check + prove) / 1e6,
            }
        )
    med = {
        k: {field: median(r[field] for r in rows) for field in rows[0]}
        for k, rows in data.items()
    }
    a, b = med.values()
    f = 32 * 16 / a["constraints"]
    return {
        "trials": data,
        "medians": med,
        "constraint_fraction": f,
        "amdahl": 1 / (1 - f + f * 8 / 16),
        "prove_speedup": a["prove_ms"] / b["prove_ms"],
        "checked_speedup": a["check_plus_prove_ms"] / b["check_plus_prove_ms"],
        "threshold": 1.10,
    }


if __name__ == "__main__":
    (HERE / "profile.json").write_text(
        json.dumps(
            {
                "prover": prover(),
                "c99": bench(),
                "gcc": subprocess.check_output(
                    ["gcc", "--version"], text=True
                ).splitlines()[0],
            },
            indent=2,
        )
        + "\n"
    )

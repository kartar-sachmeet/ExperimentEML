"""Finite, matched CPU release check for trusted unary kernels. See OUTREACH_AND_SOW.md."""
import argparse
import ctypes
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import platform
import runpy
import shlex
import statistics
import subprocess
import tempfile
import time

ROLES = ("baseline", "candidate")
STATUS = {"GO": 0, "NO-GO": 1, "UNRESOLVED": 2}
FLAGS = ["-std=c99", "-O2", "-shared", "-fPIC", "-ffp-contract=off", "-fno-fast-math"]


def load_kernel(path, role, work, mode, record):
    if mode == "c99":
        library = work / (role + ".so")
        record["compiler"] = subprocess.check_output(["cc", "--version"], text=True).splitlines()[0]
        record["flags"] = FLAGS
        # Make a mismatched ABI a compiler error before calling through ctypes.
        header = work / "contract.h"
        header.write_text("extern double kernel(double);\n")
        subprocess.run(["cc", *FLAGS, "-include", str(header), str(path.resolve()),
                        "-lm", "-o", str(library)], check=True)
        fn = ctypes.CDLL(str(library)).kernel
        fn.argtypes = [ctypes.c_double]
        fn.restype = ctypes.c_double
    else:
        fn = runpy.run_path(str(path))["kernel"]
    if mode == "torch":
        import torch
        record.update(torch=str(torch.__version__), threads=torch.get_num_threads())

        @torch.inference_mode()
        def batch(x):
            out = fn(x)
            if out.shape != x.shape or out.dtype != x.dtype or out.device != x.device:
                raise ValueError("expected a CPU float64 tensor of unchanged shape")
            return out
        return batch
    return lambda xs: [float(fn(x)) for x in xs]


def compare(args, record, work):
    lo, hi = args.domain
    limit = Decimal(args.budget)
    if not limit.is_finite() or limit < 0 or not lo < hi or not math.isfinite(hi - lo):
        raise ValueError("expected a finite increasing domain and finite nonnegative budget")
    if args.points < 2 or args.rounds < 2:
        raise ValueError("need at least two points and two rounds")
    if not args.brief.read_text(encoding="utf-8").strip():
        raise ValueError("empty brief")
    xs = [lo + (hi - lo) * (i / (args.points - 1)) for i in range(args.points)]
    xs[-1] = hi
    if any(a >= b for a, b in zip(xs, xs[1:])):
        raise ValueError("grid collapsed at binary64 precision")

    calls = {}
    for role in ROLES:
        path = getattr(args, role)
        mode = getattr(args, role + "_kind") or ("c99" if path.suffix == ".c" else "python")
        record[role] = {"kind": mode}
        batch = load_kernel(path, role, work, mode, record[role])
        inputs = xs
        if mode == "torch":
            import torch
            inputs = torch.tensor(xs, dtype=torch.float64, device="cpu")
        calls[role] = (batch, inputs)

    def evaluate(role):
        fn, inputs = calls[role]
        out = fn(inputs)
        if inputs is not xs and inputs.tolist() != xs:
            raise ValueError(f"{role} modified its inputs")
        return out if isinstance(out, list) else out.tolist()

    a, b = map(evaluate, ROLES)
    for i, (left, right) in enumerate(zip(a, b, strict=True)):
        if not math.isfinite(left) or not math.isfinite(right):
            raise ValueError(f"nonfinite output at x={xs[i]}")
    # Compare the exact difference of the returned binary64 values to the decimal contract.
    errors = [abs(Fraction(u) - Fraction(v)) for u, v in zip(a, b)]
    peak = max(errors)
    i = errors.index(peak)
    record["worst"] = dict(x=xs[i], baseline=a[i], candidate=b[i],
                           absolute_error_exact=str(peak), approximate=str(Decimal(peak.numerator) / peak.denominator))
    raw = {role: [] for role in ROLES}
    for r in range(args.rounds + 2):
        for role in ROLES[::1 if r % 2 == 0 else -1]:
            fn, inputs = calls[role]
            start = time.perf_counter_ns()
            fn(inputs)
            elapsed = time.perf_counter_ns() - start
            if r >= 2:
                raw[role].append(elapsed)
    record["timing_ns"] = {k: dict(raw=v, median=statistics.median(v), minimum=min(v), maximum=max(v))
                           for k, v in raw.items()}
    if evaluate("baseline") != a or evaluate("candidate") != b:
        raise ValueError("outputs changed on replay")
    return "GO" if peak <= Fraction(limit) else "NO-GO"


def workflow(args):
    # Run against live checkout files, never interpolate brief contents or shell code.
    root = next((p for p in (Path.cwd(), *Path.cwd().parents) if (p / ".git").exists()), Path.cwd())

    def relative(path, role=None):
        try:
            return str(path.resolve().relative_to(root))
        except ValueError:
            return f"audit-inputs/{role}/{path.name}" if role else path.name

    cmd = ["python", "--", relative(Path(__file__))]
    for key in ("brief", *ROLES):
        cmd += ["--" + key, relative(getattr(args, key), key)]
    # argparse treats negative scientific notation as an option.
    endpoints = [format(Decimal(str(x)), "f") for x in args.domain]
    cmd += ["--domain", *endpoints, "--budget=" + args.budget,
            "--points", str(args.points), "--rounds", str(args.rounds), "--out", "audit-results"]
    for role in ROLES:
        kind = getattr(args, role + "_kind")
        if kind:
            cmd += ["--" + role + "-kind", kind]
    deps = "      - run: python -m pip install torch\n" if "torch" in (args.baseline_kind, args.candidate_kind) else ""
    return """name: Kernel audit
'on': [push, pull_request, workflow_dispatch]
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
""" + deps + "      - run: " + json.dumps(shlex.join(cmd)).replace("$", r"\u0024") + """
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: kernel-audit
          path: audit-results/
          if-no-files-found: error
"""


def markdown(r):
    lines = [f"# Kernel audit · {r['verdict']}", "", r["scope"], "",
             f"Domain [{', '.join(r['domain'])}] · {r['points']} grid points · absolute budget {r['budget']}", ""]
    if w := r.get("worst"):
        lines += [f"Maximum observed difference ≈ {w['approximate']} at x = {w['x']}. "
                  f"Baseline {w['baseline']}, candidate {w['candidate']}.", ""]
    if "error" in r:
        lines += [r["error"], ""]
    lines += ["| CPU batch | Median ns | Min ns | Max ns |", "|---|---:|---:|---:|"]
    for role in ROLES:
        t = r.get("timing_ns", {}).get(role)
        values = [t[k] for k in ("median", "minimum", "maximum")] if t else ["unavailable"] * 3
        kind = r.get(role, {}).get("kind", "unknown")
        lines.append("| " + " | ".join([f"{role} ({kind})", *map(str, values)]) + " |")
    if r.get("baseline", {}).get("kind") != r.get("candidate", {}).get("kind"):
        lines += ["", "Different adapters include different overhead. Compare end-to-end calls only."]
    lines += ["", "Two warmups, alternating order. Includes dispatch, output allocation and scalar "
              "wrappers. Excludes setup and transfers. Timing is advisory.",
              "", {"GO": "Advance to target-device validation.", "NO-GO": "Keep the baseline and replay the worst input.",
                   "UNRESOLVED": "Block release pending a valid rerun."}[r["verdict"]]]
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("brief", *ROLES, "out"):
        p.add_argument("--" + key, type=Path, required=True)
    for role in ROLES:
        p.add_argument("--" + role + "-kind", choices=["python", "torch", "c99"])
    p.add_argument("--domain", type=float, nargs=2, required=True)
    p.add_argument("--budget", required=True)
    p.add_argument("--points", type=int, default=4097)
    p.add_argument("--rounds", type=int, default=10)
    args = p.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    record = dict(verdict="UNRESOLVED", epistemic_grade="BOUNDED_FINITE_CHECK",
                  scope="CPU binary64 grid only, relative to the supplied baseline. No continuum or device guarantee.",
                  domain=[str(x) for x in args.domain], points=args.points, rounds=args.rounds,
                  budget=args.budget, platform=platform.platform(), python=platform.python_version(), sha256={})
    yaml = workflow(args)
    record["audit_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    try:
        for key in ("brief", *ROLES):
            record["sha256"][key] = hashlib.sha256(getattr(args, key).read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            verdict = compare(args, record, Path(tmp))
        record["verdict"] = verdict
    except Exception as exc:
        record["error"] = f"{type(exc).__name__} {exc}"
    (args.out / "certificate.json").write_text(json.dumps(record, indent=2, allow_nan=False) + "\n")
    (args.out / "report.md").write_text(markdown(record))
    (args.out / "kernel-audit.yml").write_text(yaml)
    print(record["verdict"])
    return STATUS[record["verdict"]]


if __name__ == "__main__":
    raise SystemExit(main())

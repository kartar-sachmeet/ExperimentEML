"""Public PyTorch formula checks. JSON goes to stdout, gate status to the shell."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import statistics
import time

os.environ["OMP_NUM_THREADS"] = "1"

import flint
import eml_certify as ec

SOURCE = "_refs/nn/functional/__init__.py"
SOURCE_SHA = "cb14b16ba143568e7ecc3f07d6e1beb4d29a9ec460abc2f58be8711e86519084"
FORMULAS = {
    "gelu": ("gelu(x)", [
        (-6, 6, "0.5*x*(1+tanh(sqrt(2/pi)*(x+0.044715*x**3)))"),
    ]),
    "hardsigmoid": ("sigmoid(x)", [
        (-6, -3, "0"), (-3, 3, "x/6+0.5"), (3, 6, "1"),
    ]),
}
BUDGETS = {"gelu": ["0.0005", "0.00045", "0.000475"], "hardsigmoid": ["0.05"]}


def bounds(value):
    return [ec._arb_lb(value), ec._arb_ub(value)]


def witness(target, pieces, budget):
    """Search dyadic points including knees. Only a separated ball proves failure."""
    reference = ec.compile_expr(target)
    for lo, hi, formula in pieces:
        candidate = ec.compile_expr(formula)
        for i in range(1025):
            x = lo + (hi - lo) * i / 1024
            a, b = reference(flint.arb(x)), candidate(flint.arb(x))
            error = abs(a - b)
            if error.is_finite() and flint.arb(ec._arb_lb(error)) > budget:
                return dict(x=x, target=bounds(a), candidate=bounds(b),
                            abs_error=bounds(error))
    return None


def decide(target, pieces, enclosure, limit):
    budget = flint.arb(limit)
    result = dict(budget=limit, verdict="unresolved")
    if enclosure is None:
        result["reason"] = "invalid or nonfinite enclosure"
    elif flint.arb(enclosure[1]) <= budget:
        result["verdict"] = "pass"
    else:
        point = witness(target, pieces, budget)
        if point:
            result.update(verdict="fail", counterexample=point)
        else:
            result["reason"] = "upper bound exceeds budget without a verified point violation"
    return result


def verify(name, limits):
    target, pieces = FORMULAS[name]
    records = []
    with flint.ctx.workprec(256):
        for lo, hi, formula in pieces:
            c = ec.certify_1d_interval(name, target, formula, (lo, hi), prec=256)
            lower, upper = c.certified_linf_lower_bound, c.certified_linf_upper_bound
            valid = c.all_finite_no_domain_error and 0 <= lower <= upper < math.inf
            records.append(dict(domain=[lo, hi], formula=formula, boxes=c.subintervals_checked,
                                max_abs_error=[lower, upper] if valid else None))
        intervals = [r["max_abs_error"] for r in records]
        enclosure = [max(v) for v in zip(*intervals)] if all(intervals) else None
        checks = [decide(target, pieces, enclosure, b) for b in limits]
    return dict(target=target, pieces=records, max_abs_error=enclosure, checks=checks)


def measure(torch, name, x):
    ops = torch.nn.functional
    if name == "gelu":
        pair = (ops.gelu, lambda t: ops.gelu(t, approximate="tanh"))
    else:
        pair = (torch.sigmoid, ops.hardsigmoid)
    a, b = (fn(x) for fn in pair)
    delta = (a.double() - b.double()).abs()
    i = int(delta.argmax())
    if not math.isfinite(float(delta[i])):
        raise ValueError("nonfinite runtime output")
    samples = [[], []]
    for r in range(12):
        for j in (r % 2, 1 - r % 2):
            fn = pair[j]
            start = time.perf_counter_ns()
            for _ in range(50):
                fn(x)
            elapsed = time.perf_counter_ns() - start
            if r >= 2:
                samples[j].append(elapsed / 50)
    timings = {key: dict(raw=values, median=statistics.median(values),
                         minimum=min(values), maximum=max(values))
               for key, values in zip(("baseline", "candidate"), samples)}
    return dict(x=float(x[i]), baseline=float(a[i]), candidate=float(b[i]),
                sampled_max_abs_difference=float(delta[i])), timings


def gate(verdicts):
    if "fail" in verdicts:
        return 1
    return 0 if verdicts and all(v == "pass" for v in verdicts) else 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=FORMULAS, help="default runs both substitutions")
    parser.add_argument("--budget", help="single decimal absolute limit for --case")
    parser.add_argument("--numeric-only", action="store_true", help="skip PyTorch execution")
    args = parser.parse_args(argv)
    if args.budget is not None:
        from decimal import Decimal, InvalidOperation
        try:
            value = Decimal(args.budget)
            if not args.case or not value.is_finite() or value < 0:
                raise ValueError
            args.budget = str(value)
        except (InvalidOperation, ValueError):
            parser.error("provide --case and a finite nonnegative decimal budget")

    names = [args.case] if args.case else list(FORMULAS)
    report = dict(scope="public real formulas only, no compiled guarantee or audit score",
                  source="torch 2.15.0+cpu/" + SOURCE, sha256=SOURCE_SHA,
                  python=platform.python_version(), flint=flint.__version__,
                  verifier=ec.__version__, precision_bits=256, numeric={})
    for name in names:
        report["numeric"][name] = verify(name, [args.budget] if args.budget else BUDGETS[name])
    if not args.numeric_only:
        import torch
        source = Path(torch.__file__).parent / SOURCE
        if torch.__version__ != "2.15.0+cpu" or hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA:
            parser.error("PyTorch source differs from fixture. Use --numeric-only for pinned formulas.")
        torch.set_num_threads(1)
        report.update(cpu=platform.machine(), torch=torch.__version__, build=torch.version.git_version,
                      threads=torch.get_num_threads(), grid="float32 linspace(-6,6,65537) CPU",
                      sampled={}, timing_ns_per_batch={},
                      timing_method="alternating order, 2 warmup + 10 measured rounds of 50 calls")
        with torch.inference_mode():
            x = torch.linspace(-6, 6, 65537, dtype=torch.float32, device="cpu")
            for name in names:
                report["sampled"][name], report["timing_ns_per_batch"][name] = measure(torch, name, x)
    report["exit"] = gate([check["verdict"] for item in report["numeric"].values()
                           for check in item["checks"]])
    print(json.dumps(report, indent=2, allow_nan=False))
    return report["exit"]


if __name__ == "__main__":
    raise SystemExit(main())

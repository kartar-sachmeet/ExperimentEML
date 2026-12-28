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


DTYPES = {"fp16": "float16", "bf16": "bfloat16", "fp32": "float32", "fp64": "float64"}


def rounding_error(torch, actual, reference, tolerance):
    """Count representable steps from a CPU float64 proxy cast to the target format."""
    rounded = reference.to(actual.dtype)
    integer = {2: torch.int16, 4: torch.int32, 8: torch.int64}[actual.element_size()]

    def ordered(t):
        bits = t.contiguous().view(integer).long()
        return torch.where(bits < 0, torch.iinfo(integer).min - bits, bits)

    # Convert before subtracting opposite signs to avoid signed int64 overflow.
    a, b = ordered(actual), ordered(rounded)
    distance = torch.where((a < 0) == (b < 0), (a-b).abs().double(),
                           a.double().abs() + b.double().abs())
    index = int(distance.argmax())
    peak = float(distance[index])
    return dict(max_ulp=peak, within_tolerance=peak <= tolerance,
                index=index, actual=float(actual[index]), rounded_reference=float(rounded[index]),
                max_abs_error=float((actual.double()-reference).abs().max()))


def measure(torch, name, x, args):
    ops = torch.nn.functional
    if name == "gelu":
        pair = (ops.gelu, lambda t: ops.gelu(t, approximate="tanh"))
    else:
        pair = (torch.sigmoid, ops.hardsigmoid)
    inputs = x.cpu().double()
    refs = [fn(inputs) for fn in pair]
    if args.backend == "inductor":
        pair = [torch.compile(fn, backend="inductor", fullgraph=True) for fn in pair]
    a, b = (fn(x).cpu() for fn in pair)
    if not all(torch.isfinite(t).all() for t in (a, b, *refs)):
        raise ValueError("nonfinite runtime output")
    delta = (a.double() - b.double()).abs()
    i = int(delta.argmax())
    keys = ("baseline", "candidate")
    rounding = {key: rounding_error(torch, t, ref, args.ulp_tolerance)
                for key, t, ref in zip(keys, (a, b), refs)}
    for item in rounding.values():
        item["x"] = float(inputs[item["index"]])
    error = float((b.double() - refs[0]).abs().max())
    sample = dict(x=float(inputs[i]), baseline=float(a[i]), candidate=float(b[i]),
                  sampled_max_abs_difference=float(delta[i]), rounding=rounding,
                  candidate_max_abs_vs_reference=error)
    samples = [[], []]
    for r in range(args.warmup + args.rounds):
        for j in (r % 2, 1 - r % 2):
            fn = pair[j]
            if x.is_cuda:
                torch.cuda.synchronize(x.device)
            start = time.perf_counter_ns()
            for _ in range(args.calls):
                fn(x)
            if x.is_cuda:
                torch.cuda.synchronize(x.device)
            elapsed = time.perf_counter_ns() - start
            if r >= args.warmup:
                samples[j].append(elapsed / args.calls)
    timings = {key: dict(raw=values, median=statistics.median(values),
                         minimum=min(values), maximum=max(values))
               for key, values in zip(keys, samples)}
    return sample, timings


def runtime(report, args):
    import torch
    gpu = args.device != "cpu"
    device = "cuda" if gpu else "cpu"
    backend = ("rocm" if torch.version.hip else "cuda") if gpu else "cpu"
    if gpu and (not torch.cuda.is_available() or args.device not in ("gpu", backend)):
        raise ValueError(f"{args.device} unavailable in PyTorch {torch.__version__}")
    if args.backend == "inductor":
        if not gpu:
            raise ValueError("this Inductor/Triton comparison requires a GPU")
        import triton
        report["triton"] = triton.__version__
    source = Path(torch.__file__).parent / SOURCE
    digest = hashlib.sha256(source.read_bytes()).hexdigest() if source.exists() else None
    if digest != SOURCE_SHA and not args.allow_source_mismatch:
        raise ValueError("PyTorch reference differs from fixture. Use --numeric-only or --allow-source-mismatch.")
    torch.set_num_threads(1)
    dtype = getattr(torch, DTYPES[args.dtype])
    report.update(cpu=platform.machine(), torch=torch.__version__, build=torch.version.git_version,
                  runtime_source_sha256=digest, fixture_match=digest == SOURCE_SHA,
                  threads=torch.get_num_threads(), device=backend, backend=args.backend,
                  hardware=torch.cuda.get_device_name() if gpu else platform.processor() or platform.machine(),
                  cuda=torch.version.cuda, hip=torch.version.hip, dtype=args.dtype,
                  grid=f"CPU float64 linspace(-6,6,{args.size}) cast to {args.dtype} on {backend}",
                  rounding_model=dict(mode=args.rounding_model, ulp_tolerance=args.ulp_tolerance,
                                      reference="CPU float64 operators at target inputs, cast to target dtype",
                                      scope="sampled output tolerance only, no compiler flag changes"),
                  sampled={}, timing_ns_per_batch={},
                  timing_method=f"Resident wall time including dispatch and allocation, "
                                f"{'GPU synchronized at round boundaries, ' if gpu else ''}"
                                f"alternating order, {args.warmup} warmup + "
                                f"{args.rounds} measured rounds of {args.calls} calls")
    with torch.inference_mode():
        x = torch.linspace(-6, 6, args.size, dtype=torch.float64, device="cpu").to(device, dtype)
        for name, record in report["numeric"].items():
            sample, times = measure(torch, name, x, args)
            report["sampled"][name] = sample
            report["timing_ns_per_batch"][name] = times
            for check in record["checks"]:
                check["sample_within_budget"] = sample["candidate_max_abs_vs_reference"] <= float(check["budget"])


def markdown(report):
    lines = ["# Activation substitution audit", "",
             f"Real-formula gate exit **{report['exit']}**. Only 256-bit Arb results determine this gate.",
             "Device samples do not certify compiled kernels.", ""]
    if "sampled" in report:
        model = report["rounding_model"]
        lines += [f"PyTorch {report['torch']} · {report['backend']} · {report['hardware']} · {report['grid']}",
                  f"Reference source matches pinned file — {report['fixture_match']}",
                  "", report["timing_method"], "",
                  f"Rounding comparison against {model['reference']}. "
                  f"{model['mode']} allows {model['ulp_tolerance']} ULP. {model['scope']}.", ""]
    for name, record in report["numeric"].items():
        title = "GELU → tanh GELU" if name == "gelu" else "Sigmoid → hard sigmoid"
        lines += [f"## {title} on [−6, 6]", "",
                  f"Real maximum absolute error enclosure {record['max_abs_error']}", ""]
        for c in record["checks"]:
            lines.append(f"- Budget {c['budget']} — **{c['verdict']}**")
            if "counterexample" in c:
                point = c["counterexample"]
                lines.append(f"  - Error {point['abs_error']} at x = {point['x']}")
            if "reason" in c:
                lines.append(f"  - {c['reason']}")
            if "sample_within_budget" in c:
                lines.append(f"  - Sample within budget — {c['sample_within_budget']}")
        if "sampled" in report:
            s = report["sampled"][name]
            lines += ["", f"Peak sampled candidate error against CPU float64 baseline "
                      f"{s['candidate_max_abs_vs_reference']:.9g}.", "",
                      "| Operator | Median ns/batch [range] | Max abs rounding error | Max ULP (at x) | Within tolerance |",
                      "|---|---:|---:|---:|---|"]
            for key, t in report["timing_ns_per_batch"][name].items():
                e = s["rounding"][key]
                lines.append(f"| {key} | {t['median']:.1f} [{t['minimum']:.1f}, {t['maximum']:.1f}] "
                             f"| {e['max_abs_error']:.6g} | {e['max_ulp']:g} ({e['x']:.7g}) "
                             f"| {e['within_tolerance']} |")
        lines.append("")
    return "\n".join(lines)


def gate(verdicts):
    if "fail" in verdicts:
        return 1
    return 0 if verdicts and all(v == "pass" for v in verdicts) else 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=FORMULAS, help="default runs both substitutions")
    parser.add_argument("--budget", help="single decimal absolute limit for --case")
    parser.add_argument("--numeric-only", action="store_true", help="skip PyTorch execution")
    parser.add_argument("--allow-source-mismatch", action="store_true",
                        help="compare a different torch reference build against pinned formulas")
    parser.add_argument("--device", choices=("cpu", "gpu", "cuda", "rocm"), default="cpu")
    parser.add_argument("--dtype", choices=DTYPES, default="fp32")
    parser.add_argument("--backend", choices=("eager", "inductor"), default="eager")
    parser.add_argument("--rounding-model", choices=("nearest", "fast-math"), default="nearest")
    parser.add_argument("--ulp-tolerance", type=float, help="override sampled output tolerance")
    parser.add_argument("--size", type=int, default=65537)
    parser.add_argument("--warmup", type=int, default=2)
    parser.add_argument("--rounds", type=int, default=10)
    parser.add_argument("--calls", type=int, default=50)
    parser.add_argument("--json", type=Path)
    parser.add_argument("--markdown", type=Path)
    args = parser.parse_args(argv)
    if args.json and args.markdown and args.json.resolve() == args.markdown.resolve():
        parser.error("choose distinct report files")
    if min(args.size, args.rounds) < 2 or min(args.warmup, args.calls) < 1:
        parser.error("require size and rounds >= 2, warmup and calls >= 1")
    if args.ulp_tolerance is None:
        args.ulp_tolerance = 4 if args.rounding_model == "fast-math" else 0
    if not math.isfinite(args.ulp_tolerance) or args.ulp_tolerance < 0:
        parser.error("require finite nonnegative ULP tolerance")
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
        try:
            runtime(report, args)
        except (ImportError, RuntimeError, ValueError) as exc:
            parser.error(str(exc))
    report["exit"] = gate([check["verdict"] for item in report["numeric"].values()
                           for check in item["checks"]])
    payload = json.dumps(report, indent=2, allow_nan=False)
    if args.json:
        args.json.write_text(payload + "\n")
    if args.markdown:
        args.markdown.write_text(markdown(report))
    print(payload)
    return report["exit"]


if __name__ == "__main__":
    raise SystemExit(main())

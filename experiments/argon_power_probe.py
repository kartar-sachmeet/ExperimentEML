"""Profile the Exp 23 PEFRL trajectory and test (r²)^-3 as a native EML power.

Run with python experiments/argon_power_probe.py --chip /path/to/eml-chip.
Host timings use double libm. The separate chip experiment evaluates just the
powers on a grid spanning the observed inputs, using the e11m23 software model
and one representative warp per kernel on the prebuilt Verilator testbench.
"""
import argparse
import json
import math
import platform
import re
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

if __package__:
    from .exp23_argon_fg_respa import C_SOURCE, HEADER_PATH
else:
    from exp23_argon_fg_respa import C_SOURCE, HEADER_PATH


def section(start, end):
    return C_SOURCE[C_SOURCE.index(start):C_SOURCE.index(end)]


def make_source():
    pair = section("static inline void eval_c4_lj", "static void lj_grad_v")
    grad = section("static void lj_grad_v", "/* Compute grad V")
    init = section("int main(void)", "    /* Fine geometric step ladder")
    # Keep the stock setup, equilibration, and fine-step RDF reference.
    driver = r"""
    for (int run = 0; run < 10; ++run) {
        int direct = (run % 4 == 1 || run % 4 == 2);
        run_one_method(direct ? "direct" : "stock", 0, &BASE_PEFRL,
            q0, p0, q, p, g, g2, fg, &ctx, T_sim, 700, E0,
            rdf_ref, rdf_cur, n_bins, r_max, direct ? direct_grad : lj_grad_v);
    }
    record_profile = 1;
    run_one_method("profile", 0, &BASE_PEFRL, q0, p0, q, p, g, g2, fg,
        &ctx, T_sim, 700, E0, rdf_ref, rdf_cur, n_bins, r_max, profiled_grad);
    record_profile = 1;
    run_one_method("bounds", 0, &BASE_PEFRL, q0, p0, q, p, g, g2, fg,
        &ctx, T_sim, 700, E0, rdf_ref, rdf_cur, n_bins, r_max, count_grad);
    printf("PROFILE %.9g %.17g %.17g %lld\n", force_ms, min_r2, max_r2, active);
    return 0;
}
"""
    timed = section("static void run_one_method", "int main(void)")
    timed = timed.replace("double r_max\n)", "double r_max, eml_grad_v_fn gradient\n)")
    timed = timed.replace("1.0, lj_grad_v, ctx, sc", "1.0, gradient, ctx, sc")
    # Capture statistics from the timed pass alone.
    timed = timed.replace("/* Pass 2:", "record_profile = 0;\n    /* Pass 2:")
    profile_grad = grad.replace("void lj_grad_v(", "void count_grad(").replace(
        "if (r2 >= rc2) continue;", """if (r2 >= rc2) continue;
            if (record_profile) {
                ++active;
                if (r2 < min_r2) min_r2 = r2;
                if (r2 > max_r2) max_r2 = r2;
            }""")
    direct_pair = pair.replace("eval_c4_lj", "direct_pair").replace(
        "inv_r2 * inv_r2 * inv_r2", "exp(-3.0 * log(r2))")
    direct_grad = grad.replace("void lj_grad_v(", "void direct_grad(").replace("eval_c4_lj(", "direct_pair(")
    return (C_SOURCE[:C_SOURCE.index("static void run_one_method")] + direct_pair + direct_grad
            + """
static double min_r2 = INFINITY, max_r2 = 0, force_ms = 0;
static long long active = 0;
static int record_profile = 0;
static void profiled_grad(const double *q, double *g, size_t dim, void *ctx) {
    double start = now_ms();
    lj_grad_v(q, g, dim, ctx);
    if (record_profile) force_ms += now_ms() - start;
}
""" + profile_grad + timed + init + driver)


def run_host():
    flags = ["-O3", "-march=native", "-std=c99"]
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "probe.c"
        exe = src.with_suffix("")
        src.write_text(make_source())
        subprocess.run(["gcc", *flags, "-I", str(HEADER_PATH.parent), str(src), "-lm", "-o", exe], check=True)
        output = subprocess.check_output([exe], text=True)
    rows = []
    for line in output.splitlines():
        if line.startswith("ROW"):
            row = dict(field.split("=") for field in line.split()[1:])
            rows.append({k: v if k == "scheme" else float(v) for k, v in row.items()})
        if line.startswith("PROFILE"):
            force_ms, low, high, active = map(float, line.split()[1:])
    stats = {}
    for scheme in ("stock", "direct"):
        runs = [r for r in rows if r["scheme"] == scheme]
        if len(runs) != 5:
            raise ValueError("Incomplete timing series")
        stats[scheme] = {
            "median_ms": statistics.median(r["time_ms"] for r in runs),
            "quality_pass": all(r["blown"] == 0 and r["rel_rms_dE"] <= 1e-5
                                and r["rdf_l2"] <= 0.05 for r in runs),
        }
    profile_ms = next(r["time_ms"] for r in rows if r["scheme"] == "profile")
    return {"trajectory": {"atoms": 108, "method": "PEFRL", "steps": 700, "duration": 10.0,
                           "rms_energy_limit": 1e-5, "rdf_l2_limit": 0.05},
            "runs": rows, "summary": stats, "active_pair_visits": int(active),
            "r2_bounds": [low, high], "force_callback_fraction": force_ms / profile_ms,
            "gcc": subprocess.check_output(["gcc", "-dumpfullversion"], text=True).strip(),
            "flags": flags, "platform": platform.platform()}


def rtl_replay(chip, api, kernel, samples):
    program = kernel.program
    bundles = kernel.emit_bundles()
    if program.slot_count > 32 or len(bundles) > 255:
        raise ValueError("Program exceeds the reference multiprocessor limits")
    inputs = [{1: v} for v in samples]
    expected = api.compiler.run(program, inputs)
    lines = [f"META {len(inputs)} {len(bundles)} {len(program.output_slots)}"]
    for pc, word in enumerate(bundles):
        lines.append(f"IMEM {pc} {word & 0xffffffff:x} {(word >> 32) & 0xffffffff:x} {word >> 64:x}")
    for thread, (values, outputs) in enumerate(zip(inputs, expected, strict=True)):
        regs = {program.input_slots[1]: api.model.complex_to_words(values[1]), **program.constant_slots}
        for slot, (real, imag) in regs.items():
            lines.append(f"RF {thread} {slot} {real:x} {imag:x}")
        for slot, (real, imag) in zip(program.output_slots, outputs, strict=True):
            lines.append(f"EXPECT {thread} {slot} {real:x} {imag:x}")
    with tempfile.TemporaryDirectory() as tmp:
        vectors = Path(tmp) / "warp.txt"
        vectors.write_text("\n".join(lines) + "\n")
        bench = chip / "build/lane/verilator_mp/eml_mp_tb"
        log = subprocess.check_output([bench, vectors], cwd=chip, text=True)
    match = re.search(r"checked (\d+) complex outputs in (\d+) cycles \(0 mismatches\)", log)
    if not match or int(match[1]) != len(inputs) * len(program.output_slots):
        raise RuntimeError(log)
    return {"cycles": int(match[2]), "outputs_checked": int(match[1])}


def run_chip(chip, bounds):
    from flint import arb, acb, ctx
    sys.path.insert(0, str(chip / "model"))
    import emlc

    target = emlc.TARGET_ARTY_4L
    lo, hi = bounds
    inputs = [lo + (hi - lo) * i / 1023 for i in range(1024)]
    results = {}
    for scope, powers in [("cube", [-3]), ("three_powers", [-1, -3, -6])]:
        results[scope] = {}
        for style in ("stock_power", "reciprocal_cube", "direct_neg_log"):
            ec = emlc.compiler.ExprCompiler(assume_bounded_real=True)
            x = ec.var(1)
            if style == "direct_neg_log":
                neg_log = ec.eml(-math.inf, x)
                roots = [ec.exp(ec.mul(-p, neg_log)) for p in powers]
            elif style == "reciprocal_cube":
                inv = ec.inv(x)
                cube = ec.mul(ec.mul(inv, inv), inv)
                nodes = {-1: inv, -3: cube, -6: ec.mul(cube, cube)}
                roots = [nodes[p] for p in powers]
            else:
                roots = [ec.pow_const(x, p) for p in powers]
            program = ec.compile(roots, lanes=target.lanes, latency=target.latency, batch=target.warp_threads)
            kernel = emlc.CompiledKernel(style, program, target, 1)
            errors = {p: 0.0 for p in powers}
            with ctx.workprec(256):
                for i in range(0, len(inputs), target.warp_threads):
                    batch = inputs[i:i + target.warp_threads]
                    for base, outputs in zip(batch, kernel.launch([[v] for v in batch]), strict=True):
                        for p, answer in zip(powers, outputs, strict=True):
                            ref = arb(base) ** p
                            error = float((abs(acb(answer.real, answer.imag) - ref) / ref).upper())
                            if not math.isfinite(error):
                                raise ArithmeticError(f"Nonfinite error for {style} at {base}")
                            errors[p] = max(errors[p], error)
            warp = [inputs[round(i * (len(inputs)-1) / (target.warp_threads-1))] for i in range(target.warp_threads)]
            results[scope][style] = {"gates": program.gate_count, "bundles": len(program.bundles),
                                     "rtl": rtl_replay(chip, emlc, kernel, warp),
                                     "worst_sampled_relative_error": errors}
    return {"chip_revision": subprocess.check_output(["git", "-C", chip, "rev-parse", "HEAD"], text=True).strip(),
            "grid_points": len(inputs), "kernels": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chip", type=Path, required=True)
    args = parser.parse_args()
    host = run_host()
    print(json.dumps({"host": host, "chip": run_chip(args.chip.resolve(), host["r2_bounds"])},
                     indent=2, allow_nan=False))

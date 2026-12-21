#!/usr/bin/env python3
"""Recompute displayed evidence and compare each labelled block in both manuscripts."""

import difflib
import json
import math
import re
import statistics as st
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST = HERE / "paper_claims_manifest.json"
MD = HERE / "EML_ZERO_MULTIPLIER_SILICON_AND_SCALING_PAPER.md"
TEX = HERE / "eml_zero_multiplier_silicon_scaling.tex"
EML = "LogMuP_PureEML_LM"
SHIFT = EML + "_ShiftAdamW"
DENSE = "StandardTransformerLM_MuP"


def require(condition, message):
    if not condition:
        raise ValueError(message)


@cache
def read(path):
    return json.loads((ROOT / path).read_text())


def at(value, path):
    for key in path.split("/"):
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value


def calculations(m):
    sources = m["sources"]

    def data(name):
        return read(sources[name])

    values = {}
    for key, spec in m["fields"].items():
        name, path, fmt = spec
        try:
            values[key] = format(at(data(name), path), fmt)
        except (TypeError, KeyError, ValueError) as exc:
            raise ValueError(f"{key}: {name}/{path}") from exc
    for key, (name, pattern) in m["text_fields"].items():
        hits = re.findall(pattern, (ROOT / sources[name]).read_text())
        require(len(hits) == 1, f"{key}: expected unique source match")
        values[key] = hits[0]

    old, new = [data(name)["observations"] for name in ("first", "second")]
    sizes = sorted({r["N_total"] for r in new})
    budgets = sorted({r["D"] for r in new})
    seeds = sorted({r["seed"] for r in new})
    keys = ("architecture", "N_total", "D", "seed")

    def index(rows):
        result = {tuple(r[k] for k in keys): r for r in rows}
        require(len(result) == len(rows), "duplicate observation")
        return result

    before, after = index(old), index(new)
    values.update(
        first_count=str(len(old)),
        second_count=str(len(new)),
        maxD=f"{max(budgets):,}",
        minN=f"{min(sizes):,}",
        maxN=f"{max(sizes):,}",
    )
    tables = {}

    def table(name, header):
        rows = [header.split("|")]
        tables[name] = rows
        return rows

    ladder = table(
        "ladder",
        "Parameters|Width/FF/depth/heads|EML IEEE|EML Shift|Dense scaled|Dense fixed (I)",
    )
    oldcurve = table("before", "Parameters|Signed4 IEEE|Signed4 Shift|Dense fixed")
    surface = table(
        "surface", "Parameters|" + "|".join(f"{d:,} bytes" for d in budgets)
    )
    for n in sizes:

        def losses(records, arch, d):
            return [records[arch, n, d, seed]["val_nll_nats"] for seed in seeds]

        def cell(records, arch, d):
            samples = losses(records, arch, d)
            return f"{st.mean(samples):.4f} $\\pm$ {st.pstdev(samples):.4f}"

        shape = after[EML, n, budgets[-1], seeds[0]]["shape"]
        ladder.append(
            [
                f"{n:,}",
                "/".join(str(shape[k]) for k in ("width", "hidden", "layers", "heads")),
                *[cell(after, a, budgets[-1]) for a in (EML, SHIFT, DENSE)],
                cell(before, "StandardTransformerLM", max(r["D"] for r in old)),
            ]
        )
        oldcurve.append(
            [
                f"{n:,}",
                *[
                    f"{st.mean(losses(before, a, max(r['D'] for r in old))):.4f}"
                    for a in (
                        "PureEMLLM",
                        "PureEMLLM_ShiftAdamW",
                        "StandardTransformerLM",
                    )
                ],
            ]
        )
        surface.append(
            [f"{n:,}", *[f"{st.mean(losses(after, SHIFT, d)):.4f}" for d in budgets]]
        )

    fits = table(
        "fits", "Model|Fit|$L_\\infty$|$A$|$\\alpha$|$B$|$\\beta$|$R^2$|Holdout RMSE"
    )
    intervals = table(
        "intervals",
        "Model|Fit|$L_\\infty$ interval|$\\alpha$ interval|$\\beta$ interval",
    )
    for a, label in [(EML, "IEEE"), (SHIFT, "Shift"), (DENSE, "Dense")]:
        for scope, title in [(f"D={max(budgets)}", "Final budget"), ("joint", "Joint")]:
            f = data("second")["fits"][a][scope]
            p, ci = f["parameters"], f["bootstrap_95"]
            fits.append(
                [
                    label,
                    title,
                    *[
                        f"{p[k]:.4f}" if k in p else "--"
                        for k in ("L_inf", "A", "alpha", "B", "beta")
                    ],
                    f"{f['R2']:.4f}",
                    f"{f['largest_scale']['rmse']:.4f}",
                ]
            )
            intervals.append(
                [
                    label,
                    title,
                    *[
                        f"[{ci[k][0]:.3f}, {ci[k][1]:.3f}]" if k in ci else "--"
                        for k in ("L_inf", "alpha", "beta")
                    ],
                ]
            )
            require(
                f["bootstrap_success"]
                == data("second")["optimizer_exponent_comparison"]["replications"],
                "incomplete fit bootstrap",
            )
            held = f["largest_scale"]
            rmse = math.sqrt(
                st.mean(
                    (y - yhat) ** 2
                    for y, yhat in zip(held["observed"], held["predicted"], strict=True)
                )
            )
            require(math.isclose(rmse, held["rmse"]), "holdout discrepancy")
            if scope == "joint":
                obs = [r for r in new if r["architecture"] == a]
                ys = [r["val_nll_nats"] for r in obs]
                ss = sum(
                    (
                        y
                        - p["L_inf"]
                        - p["A"] / r["N_total"] ** p["alpha"]
                        - p["B"] / r["D"] ** p["beta"]
                    )
                    ** 2
                    for y, r in zip(ys, obs)
                )
                require(
                    math.isclose(
                        1 - ss / sum((y - st.mean(ys)) ** 2 for y in ys), f["R2"]
                    ),
                    "joint fit discrepancy",
                )
                values[label + "_r2"] = f"{f['R2']:.4f}"
    paired = [(n, d, s) for n in sizes for d in budgets for s in seeds]
    values["wins"] = str(
        sum(
            after[SHIFT, *k]["val_nll_nats"] < after[EML, *k]["val_nll_nats"]
            for k in paired
        )
    )
    values["pairs"] = str(len(paired))
    values["oldD"] = f"{max(r['D'] for r in old):,}"
    old_gaps = [
        abs(
            r["val_nll_nats"]
            - before["PureEMLLM_ShiftAdamW", n, d, seed]["val_nll_nats"]
        )
        for (a, n, d, seed), r in before.items()
        if a == "PureEMLLM"
    ]
    require(len(old_gaps) == len(paired), "incomplete Campaign I optimizer pairs")
    values["oldgap"] = f"{st.median(old_gaps):.2g}"
    recipes = data("audit")["c_high_scale_advantage_and_shift_adamw"][
        "learning_rate_recipes"
    ]
    values["densebase"] = str(round(-math.log2(recipes[0]["StdMuP_lr_hidden"])))
    values["densescale"] = str(recipes[0]["width"])
    for row in recipes:
        require(
            math.isclose(
                row["StdMuP_lr_hidden"],
                2 ** -int(values["densebase"]) * recipes[0]["width"] / row["width"],
            ),
            "dense LR",
        )
    values["fixedrate"] = str(round(-math.log2(data("first")["protocol"]["lr"])))
    values["densewins"] = str(
        sum(
            after[EML, *k]["val_nll_nats"] < after[DENSE, *k]["val_nll_nats"]
            for k in paired
        )
    )
    comp = data("second")["optimizer_exponent_comparison"]
    require(
        comp["within_margin"]
        and max(map(abs, comp["paired_seed_CI95"])) < comp["absolute_margin"],
        "margin exceeded",
    )

    sealed = table(
        "sealed", "Parameters|Bytes trained|Seed|Validation|Sealed test|Difference"
    )
    for r in data("sealed")["sealed_test_verification"]:
        sealed.append(
            [f"{r[k]:,}" for k in ("N_total", "D", "seed")]
            + [f"{r[k]:.4f}" for k in ("val_nll", "sealed_test_nll", "test_minus_val")]
        )

    area = table("area", "Top|Lanes|DSP|LUT|FF|RAMB36|RAMB18|Equiv. 18K|URAM")
    route = table("route", "Top|MHz|WNS (ns)|WHS (ns)|Hold fails|Dynamic W|Total W")
    for name, r in data("vivado")["xcvu47p_postroute_builds"].items():
        h = data("blueprint")["empirical_xcvu47p_postroute_summary"][name]
        require(r["dsp48e2_count"] == h["dsp48e2"] == 0, name + " uses DSPs")
        area.append(
            [
                name,
                *[
                    str(r[k])
                    for k in (
                        "n_lanes",
                        "dsp48e2_count",
                        "lut_count",
                        "ff_count",
                        "ramb36_count",
                        "ramb18_count",
                        "equiv_ramb18_count",
                        "uram288_count",
                    )
                ],
            ]
        )
        route.append(
            [
                name,
                f"{r['vu47p_routed_fmax_mhz']:.2f}",
                f"{r['wns_ns']:+.3f}",
                f"{h['whs_ns']:+.3f}",
                str(h["hold_fails"]),
                f"{r['dynamic_power_w']:.3f}",
                f"{r['total_on_chip_power_w']:.3f}",
            ]
        )

    guard = data("formal")
    require(
        guard["gate0_pipeline_prove"]["status"] == "PASS" and guard["all_pass"],
        "guard proof failed",
    )
    widths = re.search(r"x\[(\d+):0\], y\[(\d+):0\]", guard["theorem_1"])
    values["pairbits"] = str(sum(int(w) + 1 for w in widths.groups()))
    tree = guard["tree_exhaustive_cxxrtl"]
    require(
        tree["exp_tree_mismatches"] == tree["ln_tree_mismatches"] == 0, "CSD mismatch"
    )
    values["trees"] = (
        f"{tree['exp_tree_inputs_checked'] + tree['ln_tree_inputs_checked']:,}"
    )
    kappa = data("witness")["CA-1_rtx_sign_flip"]["max_producer_cancellation_kappa"]
    values["lostbits"] = f"{math.log2(kappa):.1f}"
    micro = data("audit")["b_parameter_parity_and_lowering"][
        "zero_multiplier_lowering"
    ]["seeds"]
    require(
        all(
            set(s["node_kinds"]) == {"1", "v", "e"} and s["gate0_poles_fp64"] == 0
            for s in micro
        ),
        "invalid gate census",
    )
    values["dagerr"] = f"{max(s['abs_err_dag_fp64_vs_torch_fp64'] for s in micro):.6g}"
    require(
        74.2 < 128
        and float(values["clamp"]) + 1 < float(values["witnessz"])
        and math.exp(float(values["clamp"]) + 1) < 74.2,
        "exp range",
    )
    for key in (
        "dsp",
        "mult",
        "mul",
        "mode_dsp",
        "ring_mul",
        "fused_dsp",
        "fused_mult",
    ):
        require(int(values[key]) == 0, f"multiplier invariant: {key}")
    require(
        sum(data("lns")["bit_exact"]["word_mismatches"].values()) == 0, "LNS scoreboard"
    )
    b2 = data("stream")["verification"]
    totals = b2["totals"]
    values["beats"] = f"{totals['r_beats'] + totals['w_beats']:,}"
    runs = [
        r for r in data("stream_runs")["runs"] if r["program"] == "train_step_28_tiles"
    ]
    for key in ("viol_4k", "r_beats", "w_beats"):
        require(sum(r[key] for r in runs) == totals[key], "streamer aggregate " + key)
    require(
        all(r["word_mismatches"] == 0 for r in data("integrated_cycles")),
        "trainer mismatch",
    )
    require(
        sum(
            data("barrel_xcup")["design"]["num_cells_by_type"].get(k, 0)
            for k in ("DSP48E2", "$mul")
        )
        == 0,
        "barrel synthesis uses multiplier",
    )
    cal = data("calibration")
    cost = table("cost", "Execution and grade|Seed|NLL|Seconds|Joules|USD")
    platforms = list(cal["platforms"])
    values["meanseconds"] = (
        f"{st.mean(after[EML, max(sizes), max(budgets), s]['train_seconds'] for s in seeds):.2f}"
    )
    asic = next(k for k in platforms if "ASIC" in k)
    values["asiclanes"] = format(int(re.search(r"_(\d+)L$", asic)[1]), ",d")
    values["asicghz"] = format(cal["platforms"][asic]["clock_hz"] / 1e9, ".1f")
    fused = next(k for k in platforms if "VU47P_Fused" in k)
    values["fusedlanes"] = re.search(r"_(\d+)L$", fused)[1]
    energy, price = {}, {}
    for name, arch, platform in [
        ("CUDA dense (timed)", DENSE, platforms[0]),
        ("CUDA EML (timed)", EML, platforms[0]),
        ("F2 atomic (model)", SHIFT, next(p for p in platforms if "Atomic" in p)),
        ("F2 fused (model)", SHIFT, next(p for p in platforms if "VU47P_Fused" in p)),
        ("ASIC fused (model)", SHIFT, next(p for p in platforms if "ASIC" in p)),
    ]:
        n, d = max(sizes), max(budgets)
        best = min(
            (after[arch, n, d, s] for s in seeds), key=lambda r: r["val_nll_nats"]
        )
        (run,) = [
            r
            for r in cal["runs"]
            if (r["architecture"], r["platform"], r["seed"], r["N_total"], r["D"])
            == (arch, platform, best["seed"], n, d)
        ]
        p = cal["platforms"][platform]
        if "measurement" in run:
            seconds, joules = (run["measurement"][k] for k in ("seconds", "joules"))
            require(seconds == best["train_seconds"], "GPU timing join")
        else:
            c = run["counters"]
            seconds = c["cycles"] / p["clock_hz"]
            joules = (
                c["ops"] * p["pJ_per_op"] + c["hbm_bytes"] * p["pJ_per_hbm_byte"]
            ) * 1e-12 + seconds * p["static_W"]
        if "Atomic" in platform:
            (frontier,) = [
                f
                for f in data("second")["cost_frontiers"]
                if f["platform"] == platform and f["architecture"] == arch
            ]
            (archived,) = [
                r
                for r in frontier["curves"]["operations"]
                if (r["seed"], r["N_total"], r["D"]) == (best["seed"], n, d)
            ]
            require(math.isclose(archived["seconds"], seconds), "atomic cost frontier")
            values["atomicseconds"] = f"{seconds:,.2f}"
        if platform == asic:
            values["asicbytes"] = f"{c['hbm_bytes']:,}"
            values["asicbw"] = f"{c['hbm_bytes'] / seconds / 1e9:.1f}"
        usd = seconds * p["usd_per_hour"] / 3600
        energy[name], price[name] = joules, usd
        cost.append(
            [
                name,
                str(best["seed"]),
                f"{best['val_nll_nats']:.4f}",
                f"{seconds:,.2f}",
                f"{joules:,.0f}",
                f"{usd:.5f}",
            ]
        )
    values["eratio"] = (
        f"{energy['CUDA dense (timed)'] / energy['ASIC fused (model)']:.1f}"
    )
    values["cratio"] = (
        f"{price['CUDA dense (timed)'] / price['ASIC fused (model)']:.1f}"
    )
    require(data("ring_run")["adamw_word_mismatches"] == 0, "ring word mismatches")
    require(
        data("ring")["measured_defect_after_fix"]["after_tiles"][
            "adamw_word_mismatches"
        ]
        == 0,
        "ring multi-tile scoreboard",
    )
    require(
        guard["synthesis_cell_counts"]["zero_multipliers"]
        and all(
            counts.get(cell, 0) == 0
            for cells, cell in (
                ("pre_techmap", "$mul"),
                ("xcup", "DSP48E2"),
                ("ecp5", "MULT18X18D"),
            )
            for counts in [guard["synthesis_cell_counts"][cells]]
        ),
        "guard synthesis uses multiplier",
    )
    signoff = data("local_signoff")
    require(signoff["all_zero_multiplier_checks_passed"] is True, "pre-mapping audit failed")
    for key, top in m["pre_mapping_tops"].items():
        check = signoff["checks"][key]
        require(check["top"] == top and check["zero_mul_verified"] is True, f"{top}: pre-mapping audit")
    for alias, fragments in m["implementation_witnesses"].items():
        source = (ROOT / sources[alias]).read_text()
        for fragment in fragments:
            require(fragment in source, f"{alias}: missing implementation witness {fragment}")
    # The CPU comparison and the RTL sample have different denominators.
    q, seq, peaks = data("qwen"), data("continuations"), data("ranges")
    pairs = q["results"]
    replies = seq["results"]
    require(all(row["hf"] == row["dense"] == row["eml"] for row in pairs + replies),
            "pretrained output disagreement")
    require(all(row[k + "_eos"] for row in replies for k in ("hf", "dense", "eml")),
            "truncated greedy continuation")
    comparisons = ("hf_dense", "dense_eml", "hf_eml")
    require(all(q[k]["disagree"] == seq["scores"][k]["disagree"] == 0 for k in comparisons),
            "greedy argmax mismatch")
    decisions = [(a, b) for row in pairs for a, b in zip(row["hf"], row["target"], strict=True)]
    runs = data("matched")["runs"]
    primary = [task for run in runs for name, task in run["evaluation"].items() if name != "ranges"]
    require(all(t["disagreements"] == 0 for t in primary), "matched predictions differ")
    require(all(t["both"] == [0, 0] for t in primary if "both" in t), "paired task score changed")
    example = data("attention")["example"]
    require(example["reference"] == example["corrected"] == example["circuit"],
            "attention example changed")
    lane = q["lane"]
    require(lane["sampled"] == 65 * lane["projections"], "projection sample size")
    require(len(lane["outliers"]) == lane["direct"]["saturated"] == lane["projections_over_limit"],
            "projection peaks and saturation counts differ")
    require(lane["rescaled"]["saturated"] == 0, "rescaling still clips")
    worst = max(lane["outliers"], key=lambda k: lane["outliers"][k]["peak"])
    require(lane["outliers"][worst]["peak"] == lane["peak"], "peak projection mismatch")
    values.update(
        example_gap=f'{100 * abs(1 - example["legacy"] / example["reference"]):.1f}',
        matched_positions=f'{sum(t["count"] for t in primary):,}',
        matched_pairs=f'{sum(t["count"] // 2 for t in primary if "both" in t):,}',
        first_positions=str(len(decisions)),
        first_hits=str(sum(a == b for a, b in decisions)),
        pair_hits=str(sum(row["hf"] == row["target"] for row in pairs)),
        pair_count=str(len(pairs)),
        reply_count=str(len(replies)),
        exact_replies=str(sum(row["hf"] == row["target"] for row in replies)),
        dense_gap=f'{max(q["dense_eml"]["max_abs"], seq["scores"]["dense_eml"]["max_abs"]):.2e}',
        hf_gap=f'{max(q["hf_eml"]["max_abs"], seq["scores"]["hf_eml"]["max_abs"]):.2e}',
        peak_layer=worst.split(".")[1],
        shifts=", ".join(str(s["shift"]) for s in lane["outliers"].values()),
        term_billions=f'{q["exp_terms"] / 1e9:.2f}',
        operand_gb=f'{8 * q["operand_elements"] / 1e9:.2f}',
    )
    ranges = table("inference", "Quantity|Peak magnitude|Above range")
    for label, group in (("Projection products", lane), ("Query-key, all", peaks["qk"]),
                         ("Query-key, live", peaks["qk_live"]), ("Probability-value", peaks["pv"])):
        if group is lane:
            peak, count, total = group["peak"], group["projections_over_limit"], group["projections"]
        else:
            peak, count, total = group["max"], group["over"], group["heads"]
        ranges.append([label, f"{peak:,.2f}", f"{count}/{total}"])
    for label, name in (("RoPE products", "rope_products"), ("SwiGLU output", "swiglu"),
                        ("Raw attention sum", "qk_sum"), ("RMSNorm sum of squares", "norm_square_sum")):
        record = peaks["q8_24_if_unscaled"][name]
        require(record["over"] == (record["max_abs"] >= 128), "range flag mismatch")
        ranges.append([label, f'{record["max_abs"]:,.2f}', "yes" if record["over"] else "no"])
    return values, tables


def inline(s):
    # Protect math and citations while escaping ordinary text.
    parts = re.split(r"(`[^`]+`|\$[^$]+\$|\[@\w+\])", s)
    for i, part in enumerate(parts):
        if part.startswith("[@"):
            parts[i] = r"\cite{" + part[2:-1] + "}"
        elif part.startswith("`"):
            token = re.sub(r"([_$%&#])", r"\\\1", part[1:-1])
            parts[i] = r"\texttt{" + token.replace(r"\_", r"\_\allowbreak{}") + "}"
        elif not part.startswith("$"):
            parts[i] = re.sub(r"([_%&#])", r"\\\1", part)
    return "".join(parts).replace("ł", r"{\l}")


def scaling_coordinates(tables):
    """Final-budget seed means recomputed in calculations(), at publication precision."""
    series = {label: [] for label in ("Signed4", "LogMuP IEEE", "LogMuP Shift", "Dense MuP")}
    for old, new in zip(tables["before"][1:], tables["ladder"][1:], strict=True):
        require(old[0] == new[0], "figure rung mismatch")
        n = int(new[0].replace(",", ""))
        losses = [old[1], *(cell.split()[0] for cell in new[2:5])]
        for points, loss in zip(series.values(), losses, strict=True):
            points.append((n, loss))
    return series


def scaling_figure(tables, caption):
    series = scaling_coordinates(tables)
    plot = [r"\begin{figure*}[t]\centering\begin{tikzpicture}",
            r"\begin{semilogxaxis}[width=.88\textwidth,height=5.9cm,log basis x=10,"
            r"xlabel={Trainable parameters (log scale)},ylabel={Validation NLL (nats/byte)},"
            r"ymajorgrids,grid style={black!15},legend style={font=\small,draw=none},"
            r"legend columns=2,legend pos=north west,mark size=2.3pt,"
            r"xtick={100000,1000000,10000000,100000000},"
            r"xticklabels={100K,1M,10M,100M},ytick={2.2,2.4,2.6,2.8,3.0},"
            r"ymin=2.13,ymax=3.13,enlarge x limits=.04]"]
    styles = ("black,mark=square*", "blue!70!black,mark=o,mark size=3pt",
              "orange!80!black,densely dashed,mark=+,mark size=2pt", "teal!70!black,dotted,mark=triangle*")
    for (label, points), style in zip(series.items(), styles, strict=True):
        coords = " ".join(f"({n},{loss})" for n, loss in points)
        plot += [rf"\addplot+[thick,{style}] coordinates {{{coords}}};", rf"\addlegendentry{{{label}}}"]
    plot += [r"\end{semilogxaxis}\end{tikzpicture}", r"\caption{" + inline(caption) + r"}\label{fig:scaling}\end{figure*}"]
    chart = ["Figure 1. " + caption, "", "```text",
             "Parameters        Signed4     LogMuP IEEE     LogMuP Shift     Dense MuP"]
    for row in zip(*series.values(), strict=True):
        chart.append(f"{row[0][0]:>11,}" + "".join(f"{loss:>13}" for _, loss in row))
    chart += ["```", "", "```text", "NLL    Signed4=S   IEEE=I   Shift=H   Dense=D   overlap=*"]
    # A 0.1-nat vertical bin makes near-coincident optimizer traces visible in plain text.
    for tick in range(31, 21, -1):
        marks = []
        for points in zip(*series.values(), strict=True):
            hits = [mark for mark, (_, y) in zip("SIHD", points, strict=True) if round(float(y)*10) == tick]
            marks.append("*" if len(hits)>1 else "".join(hits) or ".")
        chart.append(f"{tick/10:.1f}   "+"".join(f"{mark:>7}" for mark in marks))
    chart += ["      " + "".join(f"{n:>7}" for n in ("25K","100K","400K","1.6M","6.4M","25M","100M")),
              "                           Parameters", "```"]
    return "\n".join(chart), "\n".join(plot)


def architecture_figure(values, caption):
    """Draw independent implementation blocks and the simulated memory tile path."""
    ctx, delay, ids = (values[k] for k in ("contextafi", "parity", "ids"))
    groups = [
        ("Atomic inference lane", [
            f"{ctx} contexts|URAM288 NO_CHANGE", "Current parity bank|operand read",
            "Dual-port shared|log / exp ROMs", f"Sibling bank writeback|odd D = {delay}"]),
        ("Fused arithmetic lane", [
            "Mode-2 input|signed term issue", "Exponential lookup|one term / enabled clock",
            "Signed reduction|wide accumulator"]),
        ("HBM2 training data movement", [
            "HBM2 AXI4", f"{ids}-ARID streamer|out-of-order reads", "Ping-pong banks|fill / compute"]),
        ("Broadcast and reduction", ["SLR0|memory anchor", "SLR1|local tile", "SLR2|local tile"]),
    ]
    tex = [r"\begin{figure*}[t]\centering\begin{tikzpicture}[x=1cm,y=1cm,"
           r"box/.style={draw=black!65,rounded corners=2pt,fill=blue!4,align=center,"
           r"minimum width=3.0cm,minimum height=.72cm,font=\footnotesize},>=stealth]"]
    md = ["Figure 2. " + caption, "", "```mermaid", "flowchart TB"]
    for i, (title, labels) in enumerate(groups):
        y = -1.55*i
        tex.append(rf"\node[anchor=west,font=\small\bfseries] at (-1.55,{y+.64}) {{{title}}};")
        md += [f'  subgraph G{i}["{title}"]', "    direction LR"]
        for j, label in enumerate(labels):
            node = f"n{i}{j}"
            tex.append(rf"\node[box] ({node}) at ({3.72*(2-j if i==3 else j)},{y}) " + "{" +
                       r"\\".join(inline(line) for line in label.split("|")) + "};")
            md.append(f'    {node}["{label.replace("|","<br/>")}"]')
            if j:
                prev = f"n{i}{j-1}"
                direction = "<->" if i == 3 else "->"
                tex.append(rf"\draw[{direction}] ({prev}) -- ({node});")
                md.append(f'    {prev} {"<-->" if i==3 else "-->"} {node}')
        md.append("  end")
    tex += [r"\draw[->] (n22.south) -- (n30.north);",
            r"\node[anchor=west,align=left,font=\footnotesize] at (9.0,-3.1) {AXI return IDs\\select the tile};",
            r"\node[anchor=west,align=left,font=\footnotesize] at (9.0,-4.65) {Laguna SLL links\\DSP48E2 = 0};",
            r"\end{tikzpicture}\caption{" + inline(caption) + r"}\label{fig:wavefront}\end{figure*}"]
    md += ['  n22 --> n30', '  n32 -.- note["Laguna SLL links; DSP48E2 = 0"]', "```"]
    return "\n".join(md), "\n".join(tex)


def render(m, values, tables):
    md, tex = [], []
    for block in m["blocks"]:
        kind, raw = block[:2]
        s = re.sub(r"\{\{(\w+)\}\}", lambda match: values[match[1]], raw)
        if kind == "title":
            md.append("# " + s + "\n\nExperimentEML Collaboration")
            tex.append(
                m["preamble"]
                + "\n"
                + r"\title{"
                + inline(s)
                + "}\n"
                + r"\author{ExperimentEML Collaboration}\date{}\begin{document}\maketitle"
            )
        elif kind == "abstract":
            md.append("## Abstract\n\n" + s)
            tex.append(r"\begin{abstract}" + inline(s) + r"\end{abstract}")
        elif kind in ("section", "subsection"):
            md.append(("#" if kind == "section" else "##") + "# " + s)
            tex.append("\\" + kind + "{" + inline(s) + "}")
        elif kind == "p":
            md.append(
                re.sub(r"\[@(\w+)\]", lambda x: "[" + x[1] + "](#ref-" + x[1] + ")", s)
            )
            tex.append(inline(s))
        elif kind == "math":
            md.append("$$\n" + s + "\n$$")
            tex.append("\\[\n" + s + "\n\\]")
        elif kind == "appendix":
            md.append("## Appendices")
            tex.append(r"\appendix")
        elif kind == "artifacts":
            items = [(label, m["sources"][name]) for name, label in block[2]]
            md.append(
                "\n\n".join(
                    "- [" + label + "](../../" + path + ")" for label, path in items
                )
            )
            tex.append(
                r"\begin{description}"
                + "\n"
                + "\n".join(
                    r"\item[" + label + r"] \path{" + path + "}"
                    for label, path in items
                )
                + "\n"
                + r"\end{description}"
            )
        elif kind == "figure":
            caption = re.sub(r"\{\{(\w+)\}\}", lambda x: values[x[1]], block[2])
            if s == "scaling":
                mdfig, texfig = scaling_figure(tables, caption)
            elif s == "architecture":
                mdfig, texfig = architecture_figure(values, caption)
            else:
                raise ValueError(s)
            md.append(mdfig)
            tex.append(texfig)
        elif kind == "table":
            rows = tables[s]
            caption = re.sub(r"\{\{(\w+)\}\}", lambda x: values[x[1]], block[2])
            mdrows = [rows[0], ["---"] * len(rows[0]), *rows[1:]]
            md.append(
                "**"
                + caption
                + "**\n\n"
                + "\n".join("| " + " | ".join(r) + " |" for r in mdrows)
            )
            wide = len(rows[0]) >= 5
            env = "table*" if wide else "table"
            col = r"\textwidth" if wide else r"\columnwidth"
            tex.append(
                "\\begin{"
                + env
                + "}[t]\n\\centering\\small\n\\caption{"
                + inline(caption)
                + "}\n"
                + r"\setlength{\tabcolsep}{3pt}\resizebox{\ifdim\width>"
                + col
                + col
                + r"\else\width\fi}{!}{%"
                + "\n\\begin{tabular}{l"
                + "r" * (len(rows[0]) - 1)
                + "}\\toprule\n"
                + "\n".join(
                    " & ".join(inline(x) for x in r)
                    + r" \\"
                    + (r" \midrule" if i == 0 else "")
                    for i, r in enumerate(rows)
                )
                + "\n\\bottomrule\\end{tabular}}\n\\end{"
                + env
                + "}"
            )
        else:
            raise ValueError(kind)
    md.append(
        "## References\n\n"
        + "\n\n".join(
            '<a id="ref-' + key + '"></a> ' + entry
            for key, entry in m["references"].items()
        )
    )
    tex.append(r"\bibliographystyle{plain}\bibliography{references}\end{document}")
    return "\n\n".join(md) + "\n", "\n\n".join(tex) + "\n"


def verify_scaling_figure(m, tex, markdown):
    """Independently join the actual plot commands and Markdown rows to checkpoint means."""
    matches = re.findall(
        r"\\addplot\+\[[^\]]*\] coordinates \{([^}]+)\};\s*\\addlegendentry\{([^}]+)\}", tex
    )
    series = {label: [(int(n), loss) for n, loss in re.findall(r"\((\d+),([\d.]+)\)", points)]
              for points, label in matches}
    dataset = [("Signed4", "first", "PureEMLLM"), ("LogMuP IEEE", "second", EML),
               ("LogMuP Shift", "second", SHIFT), ("Dense MuP", "second", DENSE)]
    require(list(series) == [label for label, _, _ in dataset], "incorrect figure series or legend")
    match = re.search(r"Figure 1\. .*?\n\n```text\n([^\n]+)\n(.*?)\n```", markdown, re.S)
    require(match is not None, "missing Markdown scaling panel")
    require(re.split(r"\s{2,}",match[1]) == ["Parameters", *series], "incorrect Markdown plot legend")
    rows = [line.split() for line in match[2].splitlines()]
    for col, (label, source, arch) in enumerate(dataset, 1):
        observations = [r for r in read(m["sources"][source])["observations"] if r["architecture"] == arch]
        budget = max(r["D"] for r in observations)
        grouped = {}
        for record in observations:
            if record["D"] == budget:
                grouped.setdefault(record["N_total"], []).append(record["val_nll_nats"])
        points = [(n, format(st.mean(losses), ".4f")) for n, losses in sorted(grouped.items())]
        require(len(points) == 7 and series[label] == points, f"{label}: incorrect LaTeX coordinates")
        require([(int(row[0].replace(",", "")), row[col]) for row in rows] == points,
                f"{label}: incorrect Markdown coordinates")
    return sum(map(len,series.values()))


def verify():
    m = json.loads(MANIFEST.read_text())
    values, tables = calculations(m)
    expected = render(m, values, tables)
    for path, reference in zip((MD, TEX), expected):
        actual = path.read_text()
        if actual != reference:
            diff = difflib.unified_diff(
                reference.splitlines(),
                actual.splitlines(),
                fromfile="source-backed",
                tofile=path.name,
            )
            raise ValueError("\n".join(list(diff)[:22]))
        # Parse literal table cells independently of document layout.
        if path == MD:
            parsed = [
                [c.strip() for c in line.strip("|").split("|")]
                for line in actual.splitlines()
                if line.startswith("| ") and not line.startswith("| ---")
            ]
            want = [
                r
                for kind, key, *_ in m["blocks"]
                if kind == "table"
                for r in tables[key]
            ]
        else:
            parsed = [
                [c.strip() for c in line.split(r"\\")[0].split(" & ")]
                for line in actual.splitlines()
                if " & " in line and r"\\" in line
            ]
            want = [
                [inline(c) for c in r]
                for kind, key, *_ in m["blocks"]
                if kind == "table"
                for r in tables[key]
            ]
        require(parsed == want, f"{path.name}: table provenance mismatch")
    require(
        m["reported_fields"] == values and m["reported_tables"] == tables,
        "manifest values differ from evidence",
    )
    require(
        set(re.findall(r"@\w+\{(\w+),", (HERE / "references.bib").read_text()))
        == set(m["references"]),
        "bibliography mismatch",
    )
    count = verify_scaling_figure(m, TEX.read_text(), MD.read_text())
    used = set(re.findall(r"\\cite\{(\w+)\}", TEX.read_text()))
    require(used == set(m["references"]), "uncited or undefined reference")
    require(len(re.findall(r"\\begin\{figure\*\}", TEX.read_text())) == 2, "missing figure")
    print(
        f"Verified {len(values)} named values and {len(tables)} tables, {count} plotted coordinates, and four pre-mapping audits in both manuscripts."
    )


if __name__ == "__main__":
    verify()

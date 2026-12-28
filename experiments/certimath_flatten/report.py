"""Collect every recorded KT-2 result into docs/research/CERTIMATH_FLATTEN_KT2.json.

Reads only files written by the Lean driver, controls, OpenROAD and Yosys. Missing results are recorded as
`null` or listed under `not_done`; nothing is filled in by hand. Gates are computed here from the numbers."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from experiments.certimath_flatten import flatcert as fc  # noqa: E402
from experiments.certimath_flatten import pnr, sim  # noqa: E402

B, P = fc.BUILD, fc.BUILD / "pnr"
OUT = HERE.parents[1] / "docs/research/CERTIMATH_FLATTEN_KT2.json"
SUBJECTS = {"exp16": ("Exp16Flat", "exp16_r3_pruned_flat"), "rsqrt16": ("Rsqrt16Flat", "rsqrt16_pruned_flat"),
            "exp24": ("Exp24Flat", "exp24_csa_flat")}
UNPRUNED = {"exp16": "Exp16Unpruned", "rsqrt16": "Rsqrt16Unpruned", "exp24": "Exp24Unpruned"}
STD = {"propext", "Classical.choice", "Quot.sound"}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(p: Path):
    return json.loads(p.read_text()) if p.exists() else None


def axiom_report_ok(lines: list[str], expected: set[str], allowed: set[str]) -> bool:
    """Require one complete Lean result per expected theorem, including axiom-free ones."""
    seen = set()
    for line in lines:
        match = re.fullmatch(r"'(.+)' (?:does not depend on any axioms|depends on axioms: \[([^]]+)\])", line)
        if not match or match[1] in seen:
            return False
        if match[2] and not set(match[2].split(", ")) <= allowed:
            return False
        seen.add(match[1])
    return seen == expected


def reimport(bench: str) -> dict:
    """Placed-and-routed Verilog -> AIGER, compared with the file that was proved."""
    _, top = SUBJECTS[bench]
    good = fc.ART / f"{top}.aag"
    res = {}
    for stage in ("gr", "routed"):
        v = P / f"{bench}_flat_proved.{stage}.v"
        if stage == "routed" and not (P / f"{bench}_flat_proved.dr.json").exists() or not v.exists():
            res[stage] = None
            continue
        out = P / f"{bench}_{stage}.reimport.aag"
        pnr.to_aag(v, top, out)
        res[stage] = dict(verilog_sha256=sha(v), aag_sha256=sha(out), byte_identical_to_proved_aag=sha(out) == sha(good),
                          same_outputs_on_all_inputs=bool(np.array_equal(sim.exhaustive(out), sim.exhaustive(good))))
    return res


def ratio(rows: dict, stage: str) -> dict | None:
    a, b = rows["flat_proved"], rows["unpruned_flat"]
    if not a or not b:
        return None
    r = {k: round(a[stage][k] / b[stage][k], 4) for k in ("area_um2", "delay_ns", "vectorless_power_mw")}
    r["meets_gate"] = all(a[stage][k] <= b[stage][k] for k in ("area_um2", "delay_ns"))
    return r


def main() -> dict:
    proofs = {b: load(B / f"{t}.result.json") for b, (t, _) in SUBJECTS.items()}
    unpruned = {b: load(B / f"{t}.result.json") for b, t in UNPRUNED.items()}
    controls = {b: load(B / f"{t}.controls.json") for b, (t, _) in SUBJECTS.items()}
    gr = {b: {a: load(P / f"{b}_{a}.gr.json") for a in ("flat_proved", "unpruned_flat")} for b in SUBJECTS}
    dr = {b: {a: load(P / f"{b}_{a}.dr.json") for a in ("flat_proved", "unpruned_flat")} for b in SUBJECTS}
    ppa_gr = {b: ratio(gr[b], "global_route") for b in SUBJECTS}
    ppa_dr = {b: ratio(dr[b], "detailed_route") for b in SUBJECTS}
    re_in = {b: reimport(b) for b in SUBJECTS}
    parser = load(B / "ParserTests.run.json")
    axioms_ok = all(p and axiom_report_ok(p["axioms"], {SUBJECTS[b][0] + ".real_error"}, STD)
                    for b, p in proofs.items())
    ctl_ok = {}
    for b, c in controls.items():
        ctl_ok[b] = bool(c) and set(c) == {"gate", "port", "out"} and all(
            axiom_report_ok(r["axioms"].splitlines(),
                            {f"{SUBJECTS[b][0]}_Bad{kind}.{thm}" for thm in
                             (["rejected"] if kind == "port" else ["rejected", "parsed", "dag_eq"])},
                            {"propext"}) for kind, r in c.items())
    parser_ok = bool(parser and parser["ok"] and axiom_report_ok(parser["out"].splitlines(), {
        "VerifiedMathHW.parseAag_canonical", "CertiFlat.ParserTests.good_comment",
        "CertiFlat.ParserTests.symbol_duplicate"}, STD))
    prereg = (HERE / "PREREG_KT2.md").read_text()
    subjects_ok = all(
        p and p["aag_sha256"] == sha(fc.ART / f"{top}.aag") == sha(B / f"{tag}.aag")
        and re.search(rf"^- `{top}` +{p['aag_sha256']},", prereg, re.M)
        for b, (tag, top) in SUBJECTS.items() for p in [proofs[b]])
    formal = dict(subject_hashes_match=subjects_ok, axioms_standard_only=axioms_ok, controls_3_of_3=ctl_ok, parser_controls_compile=parser_ok)
    formal["verdict"] = "PASS" if subjects_ok and axioms_ok and all(ctl_ok.values()) and formal["parser_controls_compile"] else "NOT MET"
    wins = sum(bool(r and r["meets_gate"]) for r in ppa_gr.values())
    soft = load(B / "Softmax8.result.json")
    not_done = [f"unpruned proof {b}" for b, v in unpruned.items() if not v]
    not_done += [f"detailed route {b} {a}" for b in dr for a in dr[b] if not dr[b][a]]
    not_done += [] if soft else ["softmax8"]
    res = dict(
        experiment="CertiMath-HW KT-2: flatten, then certify", prereg_sha256=sha(HERE / "PREREG_KT2.md"),
        formal_gate=formal,
        commercial_ppa_gate=dict(verdict="PASS" if wins >= 2 else "FAIL", benchmarks_meeting_gate=wins, of=3,
                                 blind=False, basis="global route, KT-1 script through report_power"),
        scope=["Unconstrained maximum combinational arrival with sg13g2_buf_4 and 0.05 pF load. Power is vectorless.",
               "Placement density requested at 0.60, automatically adjusted to 0.73 or 0.74.",
               "Zero final router violations excludes unsupported LEF58_ENCLOSURE rules (DRT-0349)."],
        proofs=proofs, controls=controls, unpruned_proofs=unpruned,
        artifacts={p.name: sha(p) for p in sorted(fc.ART.glob("*.aag"))},
        global_route=gr, ppa_ratio_global_route=ppa_gr, detailed_route=dr, ppa_ratio_detailed_route=ppa_dr,
        post_layout_reimport=re_in, softmax8=soft, not_done=not_done,
        deviations=["detailed route uses tracks at offset 0 (the LEF grid) instead of KT-1's 0.24/0.21, both arms; "
                    "decided after KT-1's tracks gave 3,564 violations after iteration 0 on exp16 unpruned_flat (runs aborted) and before any routed "
                    "area or delay had been seen",
                    "detailed route is reported beside the gate, which is scored on global route as in KT-1"])
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    return res


if __name__ == "__main__":
    fc.build_libs()
    fc.lean("ParserTests")
    r = main()
    print(json.dumps({k: r[k] for k in ("formal_gate", "commercial_ppa_gate", "ppa_ratio_global_route",
                                        "ppa_ratio_detailed_route", "post_layout_reimport", "not_done")}, indent=1))

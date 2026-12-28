"""Audit of CertiMath-HW KT-2 (`experiments/certimath_flatten/`).

Reads the compiled `.olean` files back through Lean: theorem statements are re-checked against text written
here, axioms are printed afresh, and the string inside each theorem is compared with the file on disk.
Missing build products FAIL; nothing is skipped. To rebuild them, see "Reproduce" in
docs/research/CERTIMATH_FLATTEN_KT2.md."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import numpy as np

from experiments.certimath_flatten import controls, pnr, report, sim
from experiments.certimath_flatten import flatcert as fc
from experiments.verified_math_hw import aig_cert as ac

ROOT = Path(__file__).resolve().parent.parent
EXP = ROOT / "experiments/certimath_flatten"
LEDGER = ROOT / "docs/research/CERTIMATH_FLATTEN_KT2.json"
STD = {"propext", "Classical.choice", "Quot.sound"}
PREREG = {
    "exp16": "37dda77c492ea39dc0898860d20c05917163ed6c1832b3ad6f2dab4b23dc6486",
    "rsqrt16": "6f1b343750225f90aea2365015de29395c7da5e96c5d3b72fce84d79118b5007",
    "exp24": "ae54a37456c7fd97b10cdffe3ca86ec3efd6262b01c9aec88745929ba3cc03de",
}
# Written out independently of flatcert.SPECS on purpose.
CLAIM = {
    "exp16": "∀ x < 2 ^ 16, |(circuit {t}.aag x : ℝ) / 2 ^ 16 - Real.exp (-(x : ℝ) / 2 ^ 12)| ≤ 49 / 2 ^ 22",
    "rsqrt16": "∀ x < 2 ^ 16, |(circuit {t}.aag x : ℝ) / 2 ^ 16 - 1 / Real.sqrt (((32768 + x % 32768) * "
               "(if x < 32768 then 1 else 2) : ℕ) / 32768 : ℝ)| ≤ 1 / 2 ^ 16",
    "exp24": "∀ x < 2 ^ 24, |(circuit {t}.aag x : ℝ) / 2 ^ 24 - Real.exp (-(x : ℝ) / 2 ^ 20)| ≤ 1 / 2 ^ 23",
}
SOFTMAX = """∀ s : Fin 8 → ℕ, (∀ i, s i < 2 ^ 16) → ∀ i,
  let e := fun j => circuit Exp16Flat.aag (Finset.univ.sup s - s j)
  let r := circuit Recip20.aag (∑ j, e j)
  |((circuit VerifiedMathHW.Mul19.aagMul19 (e i + r * 2 ^ 19) / 2 ^ 18 : ℕ) : ℝ) / 2 ^ 16
    - Real.exp (s i / 2 ^ 12) / ∑ j, Real.exp (s j / 2 ^ 12)| ≤ 33 / 2 ^ 18"""


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def lean(imports: list[str], body: str) -> str:
    """Compile a throwaway module against the recorded `.olean` files."""
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "Audit.lean"
        p.write_text("".join(f"import {i}\n" for i in imports) + "open VerifiedMathHW CertiFlat\n" + body)
        r = subprocess.run([ac.find_lean()[0], "-j1", str(p)], cwd=fc.BUILD, env=ac.lean_env(fc.BUILD),
                           capture_output=True, text=True)
    out = r.stdout + r.stderr
    if r.returncode:
        raise AssertionError(out[:3000])
    return out


def axioms(out: str) -> dict[str, set[str]]:
    d = {m[1]: set(re.split(r",\s*", m[2].strip())) for m in re.finditer(r"'([^']+)' depends on axioms: \[([^\]]*)\]", out)}
    d.update({m[1]: set() for m in re.finditer(r"'([^']+)' does not depend on any axioms", out)})
    return d


def same_text(const: str, path: Path) -> str:
    return (f'#eval show IO Unit from do\n  let s ← IO.FS.readFile "{path}"\n'
            f'  unless s == {const} do throw (IO.userError "{const} differs from the file")\n')


class Proofs(unittest.TestCase):
    def audit(self, tag: str, spec: str, art: Path) -> None:
        body = (f"theorem audit : {CLAIM[spec].format(t=tag)} := fun x hx => by\n"
                f"  have h := {tag}.real_error x hx\n"
                + ("  simpa only [rsqrtInput, rsqrtNum] using h\n" if spec == "rsqrt16" else "  exact h\n")
                + f"#print axioms audit\n#print axioms {tag}.real_error\n" + same_text(f"{tag}.aag", art))
        ax = axioms(lean([tag], body))
        self.assertEqual(ax["audit"], STD)
        self.assertEqual(ax[f"{tag}.real_error"], STD)

    def test_preregistered_netlists(self) -> None:
        for spec, (tag, top) in report.SUBJECTS.items():
            with self.subTest(spec):
                art = fc.ART / f"{top}.aag"
                self.assertEqual(sha(art), PREREG[spec])
                self.audit(tag, spec, art)

    def test_unpruned_netlists(self) -> None:
        led = json.loads(LEDGER.read_text())
        for spec, tag in report.UNPRUNED.items():
            if led["unpruned_proofs"][spec] is None:
                self.assertIn(f"unpruned proof {spec}", led["not_done"])
                continue
            with self.subTest(spec):
                self.audit(tag, spec, fc.ART / f"{spec}_unpruned_flat.aag")

    def test_softmax8(self) -> None:
        out = lean(["Softmax8"], f"open Finset in\ntheorem audit : {SOFTMAX} := fun s hs i => CertiFlat.Softmax8.softmax8_error s hs i\n"
                   "#print axioms audit\n" + same_text("Recip20.aag", fc.ART / "recip20.aag")
                   + same_text("VerifiedMathHW.Mul19.aagMul19", fc.ART / "mul19.aag"))
        self.assertEqual(axioms(out)["audit"], STD)

    def test_modules_are_current(self) -> None:
        """Every compiled module matches the hash of its source, its imports and the files it embeds."""
        n = 0
        for k in fc.BUILD.glob("*.key"):
            src = fc.BUILD / f"{k.stem}.lean"
            self.assertEqual(k.read_text(), fc._key(src.read_text()), k.stem)
            self.assertTrue((fc.BUILD / f"{k.stem}.olean").exists(), k.stem)
            n += 1
        self.assertGreater(n, 60)
        for lib in fc.LIBS + ["ParserTests"]:
            self.assertEqual((fc.BUILD / f"{lib}.lean").read_text(), (EXP / "lean" / f"{lib}.lean").read_text())

    def test_sources_have_no_escape_hatches(self) -> None:
        for p in fc.BUILD.glob("*.lean"):
            src = re.sub(r"/-.*?-/|--[^\n]*", "", p.read_text(), flags=re.S)
            self.assertIsNone(re.search(r"\b(sorry|admit|native_decide|axiom|implemented_by|extern|skipKernelTC)\b", src), p.name)


class Controls(unittest.TestCase):
    def test_nine_planted_faults(self) -> None:
        for spec, (tag, top) in report.SUBJECTS.items():
            good = (fc.ART / f"{top}.aag").read_text()
            led = json.loads((fc.BUILD / f"{tag}.controls.json").read_text())
            self.assertEqual(set(led), {"gate", "port", "out"})
            for kind, text in fc.mutate(good).items():
                with self.subTest(spec=spec, kind=kind):
                    name = f"{tag}_Bad{kind}"
                    self.assertEqual((fc.BUILD / f"{name}.aag").read_text(), text)
                    diff = [i for i, (a, b) in enumerate(zip(good.split("\n"), text.split("\n"))) if a != b]
                    self.assertEqual(len(diff), 2 if kind == "port" else 1)
                    if kind == "port":
                        body = (f"theorem audit : isNet {name}.aag {tag}.net {tag}.want = false := {name}.rejected\n"
                                "#print axioms audit\n")
                        want = {"audit"}
                    else:
                        hi = int(led[kind]["caught_by"].rsplit(" ", 1)[1])
                        body = (f"theorem audit : {spec}Chunk {name}.dag {hi} = false ∧ isNet {name}.aag {name}.net {name}.want = true\n"
                                f"    ∧ ∀ I o, {name}.dag I o = symOuts {name}.net I o :=\n  ⟨{name}.rejected, {name}.parsed, {name}.dag_eq⟩\n"
                                "#print axioms audit\n")
                        want = {"audit"}
                        self.assertGreater(led[kind]["inputs_out_of_spec"], 0)
                    ax = axioms(lean([name], body + same_text(f"{name}.aag", fc.BUILD / f"{name}.aag")))
                    self.assertEqual(set(ax), want)
                    self.assertEqual(ax["audit"], {"propext"})

    def test_parser_controls(self) -> None:
        src = (EXP / "lean/ParserTests.lean").read_text()
        bad = re.findall(r"^theorem (\w+) : .* = false", src, flags=re.M)
        self.assertGreaterEqual(len(bad), 21)
        out = lean(["ParserTests"], "".join(f"#print axioms CertiFlat.ParserTests.{b}\n" for b in bad)
                   + "#print axioms VerifiedMathHW.parseAag_canonical\n")
        ax = axioms(out)
        self.assertEqual(len(ax), len(bad) + 1)
        self.assertTrue(all(a <= STD for a in ax.values()))

    def test_independent_simulation(self) -> None:
        """NumPy evaluation of the 16-bit netlists agrees with the proved bounds (and is not vacuous)."""
        for spec, (_, top) in report.SUBJECTS.items():
            if spec == "exp24":
                continue
            y = sim.exhaustive(fc.ART / f"{top}.aag").astype(float)
            f, tol = controls.EXACT[spec]
            err = np.abs(y - f(np.arange(1 << 16, dtype=float))).max()
            self.assertLessEqual(err, tol)
            self.assertGreater(err, 0.5)


class Adversarial(unittest.TestCase):
    def test_all_compiled_theorems(self) -> None:
        """Enumerate Lean's declarations, including generated lemmas and private proofs."""
        modules = sorted(p.stem for p in fc.BUILD.glob("*.olean"))
        self.assertEqual(set(modules), {p.stem for p in fc.BUILD.glob("*.lean")})
        names = ",".join("`" + m for m in modules)
        out = lean(modules, """
open Lean Elab Command
set_option pp.fullNames true
set_option maxHeartbeats 0
run_cmd do
  let env ← getEnv
  for m in [""" + names + """] do
    let some idx := env.getModuleIdx? m | throwError "missing module"
    for c in env.header.moduleData[idx.toNat]!.constants do
      if c.isAxiom && !c.isUnsafe then throwError "axiom {c.name}"
      if c.isTheorem then
        logInfo m!"THEOREM {m} {c.name} : {c.type}"
        elabCommand (← `(#print axioms $(mkIdent c.name)))
""")
        expected = re.findall(r"^THEOREM \S+ (\S+) : ", out, re.M)
        results = [line for line in out.splitlines() if line.startswith("'")]
        self.assertGreater(len(expected), 0)
        self.assertTrue(report.axiom_report_ok(results, set(expected), STD))
        statements = {name: " ".join(stmt.split()) for name, stmt in re.findall(
            r"^THEOREM \S+ (\S+) : (.*?)\n'", out, re.M | re.S)}
        for tag, spec, depth in [("Exp24Flat", "exp24", 8), ("Exp24Unpruned", "exp24", 8),
                                 ("Recip20", "recip20", 4)]:
            for i in range(1 << depth):
                self.assertEqual(statements[f"{tag}.c0_{i}"], f"CertiFlat.{spec}Chunk {tag}.dag {i} = Bool.true")
            for d in range(depth + 1):
                for i in range(1 << (depth - d)):
                    self.assertEqual(statements[f"{tag}.j{d}_{i}"],
                                     f"VerifiedMathHW.allB (CertiFlat.{spec}Chunk {tag}.dag) {d} {i} = Bool.true")

    def test_parser_and_port_binding(self) -> None:
        good = "aag 2 2 0 1 0\n2\n4\n2\ni0 a\ni1 b\no0 y\n"
        bad = [good + "c extra\n", good + "9\n", good.replace("i1 b", "i0 b"),
               good.replace("2 2 0", "2 2 1"), good.replace("2 2 0", "3 2 0"),
               good.replace("4\n2", "4\n6"), good.replace("2\n4", "4\n2")]
        swapped = good.replace("i0 a\ni1 b", "i0 b\ni1 a")
        body = "".join(f"example : parseAag {json.dumps(s)} = none := by decide +kernel\n" for s in bad)
        body += "def ports := [[105,48,32,97],[105,49,32,98],[111,48,32,121]]\n"
        for s, ok in [(good, "true"), (swapped, "false")]:
            body += f"example : (parseAag {json.dumps(s)}).isSome = true := by decide +kernel\n"
            body += f"example : isNet {json.dumps(s)} ⟨2,2,[2],[]⟩ ports = {ok} := by decide +kernel\n"
        lean(["FlatCert"], body)

    def test_bulk_cross_lane_borrow(self) -> None:
        # A larger high lane must not mask failure in lane zero or a reserved sign bit.
        lean(["Bulk"], """
example : leP 1 1 (2 ^ 64) = false := by decide +kernel
example : leP 1 (2 ^ 63) (2 ^ 63) = false := by decide +kernel
example : leP 1 0 (2 ^ 127) = false := by decide +kernel
example : leP 1 (2 ^ 64 + 2) (2 ^ 64 + 3) = true := by decide +kernel
""")

    def test_fail_closed_axiom_reports(self) -> None:
        valid = "'T' depends on axioms: [propext]"
        self.assertTrue(report.axiom_report_ok([valid], {"T"}, STD))
        for lines in ([], [""], [valid, valid], [valid[:-1]], [valid.replace("T", "U")],
                      [valid.replace("propext", "Lean.ofReduceBool")], [valid, "sorryAx"]):
            self.assertFalse(report.axiom_report_ok(lines, {"T"}, STD))

    def test_gate_before_rounding(self) -> None:
        base = dict(area_um2=50000, delay_ns=10, vectorless_power_mw=1)
        for loss in (dict(area_um2=50001), dict(delay_ns=10.0001)):
            rows = dict(flat_proved={"gr": base | loss}, unpruned_flat={"gr": base})
            self.assertFalse(report.ratio(rows, "gr")["meets_gate"])


class Ledger(unittest.TestCase):
    def setUp(self) -> None:
        self.led = json.loads(LEDGER.read_text())

    def test_matches_raw_results(self) -> None:
        L = self.led
        self.assertEqual(L["prereg_sha256"], sha(EXP / "PREREG_KT2.md"))
        for p in fc.ART.glob("*.aag"):
            self.assertEqual(L["artifacts"][p.name], sha(p))
        for spec, (tag, _) in report.SUBJECTS.items():
            self.assertEqual(L["proofs"][spec], json.loads((fc.BUILD / f"{tag}.result.json").read_text()))
            self.assertEqual(L["proofs"][spec]["aag_sha256"], PREREG[spec])
            self.assertEqual(L["controls"][spec], json.loads((fc.BUILD / f"{tag}.controls.json").read_text()))
            for arm in ("flat_proved", "unpruned_flat"):
                r = L["global_route"][spec][arm]
                self.assertEqual(r["global_route"], pnr.report((report.P / f"{spec}_{arm}.gr.log").read_text()))
                self.assertEqual(r["mapped_sha256"], sha(fc.ART / "mapped" / f"{spec}_{arm}.mapped.v"))
                d = L["detailed_route"][spec][arm]
                if d is None:
                    self.assertIn(f"detailed route {spec} {arm}", L["not_done"])
                else:
                    log = (report.P / f"{spec}_{arm}.dr.log").read_text()
                    self.assertEqual(d["detailed_route"], pnr.report(log.split("@@EXTRACT")[1]))
                    self.assertEqual(re.findall(r"Number of violations = (\d+)", log)[-1], "0")
                    self.assertEqual((report.P / f"{spec}_{arm}.drc.rpt").read_text().strip(), "")

    def test_gates_follow_from_numbers(self) -> None:
        L, wins = self.led, 0
        for spec in report.SUBJECTS:
            a, b = (L["global_route"][spec][k]["global_route"] for k in ("flat_proved", "unpruned_flat"))
            wins += a["area_um2"] <= b["area_um2"] and a["delay_ns"] <= b["delay_ns"]
        self.assertEqual(L["commercial_ppa_gate"]["benchmarks_meeting_gate"], wins)
        self.assertEqual(L["commercial_ppa_gate"]["verdict"], "PASS" if wins >= 2 else "FAIL")
        self.assertFalse(L["commercial_ppa_gate"]["blind"])
        self.assertTrue(L["formal_gate"]["subject_hashes_match"])
        self.assertEqual(L["formal_gate"]["verdict"], "PASS")

    def test_post_layout_reimport(self) -> None:
        """The recorded post-layout AIGER files are byte-identical to the proved ones."""
        for spec, (_, top) in report.SUBJECTS.items():
            for stage, r in self.led["post_layout_reimport"][spec].items():
                if r is None:
                    self.assertIn(f"detailed route {spec} flat_proved", self.led["not_done"])
                    continue
                self.assertEqual(sha(report.P / f"{spec}_{stage}.reimport.aag"), PREREG[spec])
                self.assertEqual(sha(report.P / f"{spec}_flat_proved.{stage}.v"), r["verilog_sha256"])


if __name__ == "__main__":
    unittest.main()

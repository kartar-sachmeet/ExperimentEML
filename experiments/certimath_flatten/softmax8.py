"""Bonus: softmax over eight 16-bit scores (2^128 inputs) from three proved netlists:
exp16 (Exp16Flat), a 20-bit reciprocal (Recip20) and KT-1's 19x19 multiplier (Mul19Proof), whose netlist keeps
cone boundaries (`keep_hierarchy`). Maximum, subtraction and summation are Lean `Nat` operations, not hardware."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from experiments.certimath_flatten import flatcert as fc  # noqa: E402
from experiments.certimath_flatten import sim  # noqa: E402
from experiments.verified_math_hw import aig_cert as ac  # noqa: E402

RECIP = """import Specs

namespace CertiFlat
open VerifiedMathHW

/-- `y = floor(2^34 / x)` whenever `2^16 ≤ x ≤ 2^19`; other inputs are unconstrained. -/
noncomputable def recip20P (a _ i y : Nat) : Bool :=
  F (Nat.add a i) fun x => B (Nat.ble 65536 x) (B (Nat.ble x 524288)
    (B (Nat.ble (Nat.mul y x) 17179869184) (Nat.blt 17179869184 (Nat.mul (Nat.add y 1) x)) false) true) true

noncomputable def recip20Chunk (g : Dag) : Nat → Bool :=
  laneChunk g 19 10 (fun w => Nat.mul 64 w) (fun _ => 0) recip20P

theorem recip20_spec {text : String} {n : Net} {want} {g : Dag} (hn : isNet text n want = true)
    (hg : ∀ I o, g I o = symOuts n I o) (h : allB (recip20Chunk g) 4 0 = true) (x : Nat)
    (h1 : 2 ^ 16 ≤ x) (h2 : x ≤ 2 ^ 19) :
    circuit text x * x ≤ 2 ^ 34 ∧ 2 ^ 34 < (circuit text x + 1) * x := by
  obtain ⟨hw, he⟩ := isNet_sound hn
  have hc := allB_spec _ 4 0 h (x / 65536) (by omega)
  rw [Nat.zero_mul, Nat.zero_add] at hc
  have hp := laneChunk_sound hw hg 19 10 _ _ _ (x / 65536) hc (x % 65536) (Nat.mod_lt _ (by norm_num))
  have i0 : x / 65536 * 2 ^ (10 + 6) + x % 65536 = x := by omega
  have i1 : Nat.add (Nat.mul 64 (x / 64)) (x % 64) = x := Nat.div_add_mod x 64
  have b1 : Nat.ble 65536 x = true := by simpa using h1
  have b2 : Nat.ble x 524288 = true := by simpa using h2
  rw [i0, ← he x] at hp
  simp only [Holds, recip20P, F_eq, i1, B_eq, b1, b2, cond_true, Bool.cond_false_right, Bool.and_eq_true,
    Nat.ble_eq, Nat.blt_eq] at hp
  exact hp

end CertiFlat
"""

SOFTMAX = """import Exp16Flat
import Recip20
import Mul19Proof

/-! Softmax over eight 16-bit scores. Netlists: `exp16` (instanced per lane), `recip20`, `mul19`.
Maximum, subtraction and the eight-term sum are `Nat` operations here, not netlists. -/

namespace CertiFlat.Softmax8
open VerifiedMathHW Finset

-- keep the elaborator from evaluating a netlist when it compares atoms
attribute [local irreducible] circuit

/-- Distance of score `i` below the largest score. -/
def gap (s : Fin 8 → ℕ) (i : Fin 8) : ℕ := univ.sup s - s i
def e (s : Fin 8 → ℕ) (i : Fin 8) : ℕ := circuit Exp16Flat.aag (gap s i)
def total (s : Fin 8 → ℕ) : ℕ := ∑ i, e s i
def recip (s : Fin 8 → ℕ) : ℕ := circuit Recip20.aag (total s)
/-- Output `i`, in units of `2^-16`. -/
def out (s : Fin 8 → ℕ) (i : Fin 8) : ℕ := circuit Mul19.aagMul19 (e s i + recip s * 2 ^ 19) / 2 ^ 18

/-- Truncated product with a truncated reciprocal against the ideal quotient. -/
theorem quotient_error (o e r t : ℝ) (e0 : 0 ≤ e) (e1 : e ≤ 2 ^ 16) (t1 : 2 ^ 16 ≤ t) (c1 : r * t ≤ 2 ^ 34)
    (c2 : 2 ^ 34 < (r + 1) * t) (o1 : o * 2 ^ 18 ≤ e * r) (o2 : e * r < o * 2 ^ 18 + 2 ^ 18) :
    |o / 2 ^ 16 - e / t| ≤ 5 / 2 ^ 18 := by
  have ht : 0 < t := lt_of_lt_of_le (by positivity) t1
  have q1 : o / 2 ^ 16 ≤ e / t := by
    rw [div_le_div_iff₀ (by positivity) ht]
    nlinarith [mul_le_mul_of_nonneg_left c1 e0, mul_le_mul_of_nonneg_right o1 ht.le]
  have q2 : e / t ≤ o / 2 ^ 16 + 5 / 2 ^ 18 := by
    have k : e / t ≤ e * (r + 1) / 2 ^ 34 := by
      rw [div_le_div_iff₀ ht (by positivity), mul_assoc]
      exact mul_le_mul_of_nonneg_left c2.le e0
    refine k.trans ?_
    rw [div_le_iff₀ (by positivity)]
    linarith
  rw [abs_le]; constructor <;> linarith

/-- Relative perturbation of a normalized weight. -/
theorem ratio_error (E u T S : ℝ) (u0 : 0 ≤ u) (us : u ≤ S) (S1 : 1 ≤ S) (T1 : 1 ≤ T)
    (h : |E - u| ≤ 49 / 2 ^ 22) (D : |S - T| ≤ 8 * (49 / 2 ^ 22)) : |E / T - u / S| ≤ 9 * (49 / 2 ^ 22) := by
  have hS : 0 < S := by linarith
  have hT : 0 < T := by linarith
  have key : E / T - u / S = ((E - u) + u / S * (S - T)) / T := by field_simp; ring
  have p1 : u / S ≤ 1 := (div_le_one hS).2 us
  have p0 : 0 ≤ u / S := div_nonneg u0 hS.le
  have num : |(E - u) + u / S * (S - T)| ≤ 9 * (49 / 2 ^ 22) := by
    refine (abs_add_le _ _).trans ?_
    rw [abs_mul, abs_of_nonneg p0]
    have := mul_le_mul p1 D (abs_nonneg _) zero_le_one
    linarith
  rw [key, abs_div, abs_of_pos hT, div_le_iff₀ hT]
  nlinarith

/-- Every one of the `2^128` score vectors. Scores are U4.12: score `n` means `n / 4096`. -/
theorem softmax8_error (s : Fin 8 → ℕ) (hs : ∀ i, s i < 2 ^ 16) (i : Fin 8) :
    |(out s i : ℝ) / 2 ^ 16 - Real.exp (s i / 2 ^ 12) / ∑ j, Real.exp (s j / 2 ^ 12)| ≤ 33 / 2 ^ 18 := by
  set M := univ.sup s with hM
  obtain ⟨m, -, hm⟩ := exists_mem_eq_sup univ ⟨0, mem_univ _⟩ s
  have hle : ∀ j, s j ≤ M := fun j => le_sup (mem_univ j)
  have hg : ∀ j, gap s j < 2 ^ 16 := fun j => by
    have := hs m; have : M = s m := hm; unfold gap; omega
  set u : Fin 8 → ℝ := fun j => Real.exp (-(gap s j : ℝ) / 2 ^ 12) with hu
  have he : ∀ j, |(e s j : ℝ) / 2 ^ 16 - u j| ≤ 49 / 2 ^ 22 := fun j => Exp16Flat.real_error _ (hg j)
  have hu0 : ∀ j, 0 ≤ u j := fun j => (Real.exp_pos _).le
  have hu1 : ∀ j, u j ≤ 1 := fun j => Real.exp_le_one_iff.2 (by
    rw [neg_div]; exact neg_nonpos.2 (by positivity))
  have e1 : ∀ j, e s j ≤ 2 ^ 16 := fun j => by
    have h1 := (abs_le.1 (he j)).2
    have h2 : (e s j : ℝ) / 2 ^ 16 ≤ 1 + 49 / 2 ^ 22 := by linarith [hu1 j]
    rw [div_le_iff₀ (by positivity)] at h2
    have : (e s j : ℝ) < (2 ^ 16 + 1 : ℕ) := h2.trans_lt (by norm_num)
    have := Nat.cast_lt.1 this; omega
  have em : e s m = 2 ^ 16 := by
    have h1 := (abs_le.1 (he m)).1
    have h0 : u m = 1 := by
      have : gap s m = 0 := by unfold gap; rw [← hm]; omega
      simp [hu, this]
    rw [h0] at h1
    have h2 : (1 : ℝ) - 49 / 2 ^ 22 ≤ (e s m : ℝ) / 2 ^ 16 := by linarith
    rw [le_div_iff₀ (by positivity)] at h2
    have : ((2 ^ 16 - 1 : ℕ) : ℝ) < e s m := lt_of_lt_of_le (by norm_num) h2
    have := Nat.cast_lt.1 this
    have := e1 m; omega
  have t1 : 2 ^ 16 ≤ total s := em ▸ single_le_sum (f := e s) (fun _ _ => Nat.zero_le _) (mem_univ m)
  have t2 : total s ≤ 2 ^ 19 := by
    have := sum_le_sum (fun j (_ : j ∈ univ) => e1 j)
    simp only [sum_const, card_univ, Fintype.card_fin, smul_eq_mul] at this
    unfold total; omega
  obtain ⟨r1, r2⟩ := Recip20.spec (total s) t1 t2
  change recip s * total s ≤ 2 ^ 34 at r1
  change 2 ^ 34 < (recip s + 1) * total s at r2
  have r3 : recip s < 2 ^ 19 := by
    have := (Nat.mul_le_mul_left (recip s) t1).trans r1; omega
  have hmul := Mul19.mul19_sound (e s i) (recip s) (by have := e1 i; omega) r3
  have ho : out s i = e s i * recip s / 2 ^ 18 := by unfold out; rw [hmul]
  -- truncated quotient against the ideal quotient of unit outputs
  have ht : (0 : ℝ) < total s := by exact_mod_cast (by omega : 0 < total s)
  have ht1 : (2 : ℝ) ^ 16 ≤ total s := by exact_mod_cast t1
  have c1 : (recip s : ℝ) * total s ≤ 2 ^ 34 := by exact_mod_cast r1
  have c2 : (2 : ℝ) ^ 34 < (recip s + 1) * total s := by exact_mod_cast r2
  have o1 : (out s i : ℝ) * 2 ^ 18 ≤ e s i * recip s := by rw [ho]; exact_mod_cast Nat.div_mul_le_self _ _
  have o2 : (e s i : ℝ) * recip s < out s i * 2 ^ 18 + 2 ^ 18 := by
    rw [ho]; exact_mod_cast Nat.lt_div_mul_add (by norm_num)
  have e0 : (0 : ℝ) ≤ e s i := Nat.cast_nonneg _
  have e1' : (e s i : ℝ) ≤ 2 ^ 16 := by exact_mod_cast e1 i
  have hq : |(out s i : ℝ) / 2 ^ 16 - e s i / total s| ≤ 5 / 2 ^ 18 :=
    quotient_error _ _ _ _ e0 e1' ht1 c1 c2 o1 o2
  -- ideal quotient of unit outputs against true softmax
  have U1 : 1 ≤ ∑ j, u j := by
    have h0 : u m = 1 := by
      have : gap s m = 0 := by unfold gap; rw [← hm]; omega
      simp [hu, this]
    exact h0 ▸ single_le_sum (fun j _ => hu0 j) (mem_univ m)
  have G : (total s : ℝ) / 2 ^ 16 = ∑ j, (e s j : ℝ) / 2 ^ 16 := by
    unfold total; push_cast; rw [sum_div]
  have D : |∑ j, u j - (total s : ℝ) / 2 ^ 16| ≤ 8 * (49 / 2 ^ 22) := by
    rw [G, ← sum_sub_distrib]
    calc _ ≤ ∑ j, |u j - (e s j : ℝ) / 2 ^ 16| := abs_sum_le_sum_abs _ _
      _ ≤ ∑ _j : Fin 8, (49 / 2 ^ 22 : ℝ) := sum_le_sum fun j _ => by rw [abs_sub_comm]; exact he j
      _ = _ := by simp
  have ui : u i ≤ ∑ j, u j := single_le_sum (fun j _ => hu0 j) (mem_univ i)
  have hs' : |(e s i : ℝ) / total s - u i / ∑ j, u j| ≤ 9 * (49 / 2 ^ 22) := by
    have T1 : (1 : ℝ) ≤ (total s : ℝ) / 2 ^ 16 := by rw [le_div_iff₀ (by positivity), one_mul]; exact ht1
    have a1 : (e s i : ℝ) / total s = (e s i / 2 ^ 16) / (total s / 2 ^ 16) :=
      (div_div_div_cancel_right₀ (by positivity) _ _).symm
    rw [a1]
    exact ratio_error _ _ _ _ (hu0 i) ui U1 T1 (he i) D
  -- shift invariance
  have sh : Real.exp (s i / 2 ^ 12) / ∑ j, Real.exp (s j / 2 ^ 12) = u i / ∑ j, u j := by
    have f : ∀ j, Real.exp (s j / 2 ^ 12) = Real.exp (M / 2 ^ 12) * u j := fun j => by
      rw [hu, ← Real.exp_add]; congr 1
      have : (gap s j : ℝ) = M - s j := by unfold gap; rw [Nat.cast_sub (hle j)]
      rw [this]; ring
    simp only [f, ← mul_sum]
    exact mul_div_mul_left _ _ (Real.exp_pos _).ne'
  rw [sh]
  calc _ ≤ _ := abs_sub_le _ ((e s i : ℝ) / total s) _
    _ ≤ _ := add_le_add hq hs'
    _ ≤ _ := by norm_num

end CertiFlat.Softmax8

#print axioms CertiFlat.Softmax8.softmax8_error
"""


def main() -> None:
    fc.build_libs()
    B = fc.BUILD
    sr = ac.synthesize_to_flat_aig(HERE / "recip20.v", "recip20", B, "recip20", flatten_synth=True)
    (fc.ART / "recip20.aag").write_bytes(sr.aag_path.read_bytes())
    y = sim.exhaustive(sr.aag_path).astype(object)
    xs = np.arange(2**16, 2**19 + 1)
    assert all(int(y[x]) == 2**34 // int(x) for x in xs[::97])
    print("recip20", sr.aig_header, sr.num_cells, sr.chip_area_um2, flush=True)
    fc.lean("RecipSpec", RECIP)
    runs, na = fc.write_net("Recip20", sr.aag_path, 20, 19)
    ck = "recip20Chunk dag"
    H = "open VerifiedMathHW CertiFlat\n\nnamespace Recip20\n\n"
    files = [(f"Recip20_C{h:02d}", f"import Recip20_Dag\nimport RecipSpec\n{H}theorem c0_{h} : {ck} {h} = true := by krfl\n\nend Recip20\n")
             for h in range(16)]
    with fc.ThreadPoolExecutor(2) as ex:
        runs += list(ex.map(lambda nb: fc.lean(*nb), files))
    joins = "".join(f"theorem j0_{h} : allB ({ck}) 0 {h} = true := leaf ({ck}) {h} c0_{h}\n" for h in range(16))
    joins += "".join(f"theorem j{l}_{h} : allB ({ck}) {l} {h} = true := join ({ck}) {l-1} {h} j{l-1}_{2*h} j{l-1}_{2*h+1}\n"
                     for l in range(1, 5) for h in range(1 << (4 - l)))
    runs.append(fc.lean("Recip20", "import Recip20_Net\n" + "".join(f"import {n}\n" for n, _ in files) + H +
                "theorem leaf (f : Nat → Bool) (x : Nat) (h : f x = true) : allB f 0 x = true := h\n"
                "theorem join (f : Nat → Bool) (d x : Nat) (h1 : allB f d (2 * x) = true) (h2 : allB f d (2 * x + 1) = true) :\n"
                f"    allB f (d + 1) x = true := allB_join h1 h2\n{joins}\n"
                "theorem spec (x : Nat) (h1 : 2 ^ 16 ≤ x) (h2 : x ≤ 2 ^ 19) :\n"
                "    circuit aag x * x ≤ 2 ^ 34 ∧ 2 ^ 34 < (circuit aag x + 1) * x :=\n"
                "  recip20_spec parsed dag_eq j4_0 x h1 h2\n\nend Recip20\n\n#print axioms Recip20.spec\n"))
    # KT-1's multiplier proof, re-checked against the hardened parser
    k = fc.ART  # copied from /dev/shm/vmh_m1_mul19_4x4
    if not (B / "mul19.aag").exists():
        (B / "mul19.aag").write_bytes((k / "mul19.aag").read_bytes())
    runs.append(fc.lean("Mul19Proof", (k / "Mul19Proof.lean").read_text()))
    fin = fc.lean("Softmax8", SOFTMAX)
    runs.append(fin)
    res = dict(recip20_ands=na, recip20_cells=sr.num_cells, recip20_area_um2=sr.chip_area_um2,
               proof_cpu_s=round(sum(r["cpu_s"] for r in runs), 1), peak_rss_gb=max(r["rss_gb"] for r in runs),
               statement="|out s i / 2^16 - exp(s_i/2^12) / sum_j exp(s_j/2^12)| <= 33 / 2^18",
               axioms=[r["out"] for r in runs if "axioms" in r["out"]])
    (B / "Softmax8.result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

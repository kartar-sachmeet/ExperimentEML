import EML.Basic

/-! Rational (self-similar) EML trees: fixed points of small trees.

`fix F = F(F(F(...)))` is the infinite tree whose leaf `x` points back to the
root (`eml/rational.py`); its value is `lim F^k(1)`.  Lean has no `fix` here:
these theorems certify the algebraic half, that the target is a fixed point
of the exact tree found by the sweep (`experiments/exp8_rational_trees.py`).
That the iteration converges to it (|F'| < 1 at the point, and the seed in the
basin) is checked numerically at 300 digits, not proved.

The pattern behind all three: `eml 1 (eml (eml 1 w) 1) = log w`
(`log_template`), so `F z = log (exp z - g z)` has `F z = z` exactly where
`g z = 0`.  The fixed-point operator turns EML into a root finder.
-/
namespace EML
namespace Rational

open Complex

abbrev X : Tree := .var 0
abbrev E : Tree := .eml .one .one

/-- `F z = log (e^z - log (e^z - 1))`: fixed exactly where `e^z = 2`. -/
def lnTwoF : Tree := .eml .one (.eml (.eml .one (.eml X (.eml X E))) .one)

/-- `F z = log (e^z - log z - z)`: fixed exactly where `z + log z = 0`. -/
def omegaF : Tree :=
  .eml .one (.eml (.eml .one (.eml (.eml .one (.eml (.eml .one (.eml X X)) .one)) (.eml X .one))) .one)

/-- `F z = z * exp (e^(1-z) - e^z)`: fixed exactly where `e^(1-z) = e^z`. -/
def halfF : Tree :=
  .eml (.eml (.eml (.eml .one (.eml E .one)) (.eml X .one)) (.eml (.eml X X) .one)) .one

private lemma cexp_real (r : ℝ) : Complex.exp (r : ℂ) = (Real.exp r : ℂ) := by
  rw [Complex.ofReal_exp]

private lemma clog_pos {r : ℝ} (hr : 0 < r) : Complex.log (r : ℂ) = (Real.log r : ℂ) := by
  rw [Complex.ofReal_log hr.le]

private lemma eval_E (env : Env) : E.eval env = (Real.exp 1 : ℂ) := by
  simp [E, Tree.eval, eml, Complex.ofReal_exp]

private lemma cexp_one : Complex.exp 1 = (Real.exp 1 : ℂ) := by
  rw [← Complex.ofReal_one, ← Complex.ofReal_exp]

private lemma log_e : Complex.log (Real.exp 1 : ℂ) = 1 := by
  rw [clog_pos (Real.exp_pos 1), Real.log_exp]; simp

/-- `ln 2` is a fixed point of a 6-internal tree (the finite minimum is 12). -/
theorem lnTwo_fixed :
    lnTwoF.eval (fun _ => (Real.log 2 : ℂ)) = (Real.log 2 : ℂ) := by
  have h2 : Real.exp (Real.log 2) = 2 := Real.exp_log (by norm_num)
  have hr : (Real.exp 1 : ℂ) - (Real.log 2 : ℂ) = ((Real.exp 1 - Real.log 2 : ℝ) : ℂ) := by
    push_cast; ring
  simp only [lnTwoF, X, E, Tree.eval, eml, cexp_real, h2, Complex.log_one, sub_zero]
  rw [cexp_one, log_e, show ((2 : ℝ) : ℂ) - 1 = 1 by push_cast; norm_num, Complex.log_one,
    sub_zero, clog_pos (by norm_num : (0 : ℝ) < 2), hr, log_exp_real]
  push_cast; ring

/-- `Ω` (the real solution of `z e^z = 1`) is a fixed point of a 9-internal
tree; no finite EML tree with at most 19 internals equals `Ω`. -/
theorem omega_fixed (z : ℝ) (hz : 0 < z) (hW : z * Real.exp z = 1) :
    omegaF.eval (fun _ => (z : ℂ)) = (z : ℂ) := by
  have hlog : Real.log z = -z := by
    have : z = Real.exp (-z) := by
      rw [Real.exp_neg]; field_simp; linarith [hW]
    conv_lhs => rw [this]
    exact Real.log_exp _
  have hpos : 0 < Real.exp z - Real.log z := by rw [hlog]; linarith [Real.exp_pos z]
  -- inner `eml 1 (eml (eml 1 w) 1) = log w` with w = e^z - log z > 0
  have hS : EML.eml 1 (EML.eml (EML.eml 1 (EML.eml (z : ℂ) (z : ℂ))) 1)
      = ((Real.log (Real.exp z - Real.log z) : ℝ) : ℂ) := by
    have hw : EML.eml (z : ℂ) (z : ℂ) = ((Real.exp z - Real.log z : ℝ) : ℂ) := by
      simp only [eml, cexp_real, clog_pos hz]; push_cast; ring
    rw [hw, log_template]
    · exact clog_pos hpos
    · rw [clog_pos hpos]; simpa using Real.pi_pos
  have hB : EML.eml (EML.eml 1 (EML.eml (EML.eml 1 (EML.eml (z : ℂ) (z : ℂ))) 1))
      (EML.eml (z : ℂ) 1) = ((Real.exp z : ℝ) : ℂ) := by
    rw [hS]
    simp only [eml, Complex.log_one, sub_zero]
    rw [cexp_real (Real.log (Real.exp z - Real.log z)), Real.exp_log hpos, log_exp_real z, hlog]
    push_cast; ring
  have hT : omegaF.eval (fun _ => (z : ℂ))
      = EML.eml 1 (EML.eml (EML.eml 1 (EML.eml (EML.eml 1 (EML.eml (EML.eml 1
          (EML.eml (z : ℂ) (z : ℂ))) 1)) (EML.eml (z : ℂ) 1))) 1) := by
    simp only [omegaF, X, Tree.eval]
  rw [hT, hB, log_template]
  · rw [clog_pos (Real.exp_pos z), Real.log_exp]
  · rw [clog_pos (Real.exp_pos z), Real.log_exp]; simpa using Real.pi_pos

/-- `1/2` is a fixed point of a 9-internal tree (the finite minimum is 15). -/
theorem half_fixed :
    halfF.eval (fun _ => ((1 / 2 : ℝ) : ℂ)) = ((1 / 2 : ℝ) : ℂ) := by
  set h : ℝ := 1 / 2 with hh
  have hpos : (0 : ℝ) < h := by norm_num [hh]
  have hzero : EML.eml 1 (EML.eml (EML.eml 1 1) 1) = 0 := by
    simp [eml, log_exp_exp_one]
  have a1 : EML.eml 0 (EML.eml (h : ℂ) 1) = ((1 - h : ℝ) : ℂ) := by
    simp only [eml, Complex.exp_zero, Complex.log_one, sub_zero, log_exp_real]; push_cast; ring
  have a2 : EML.eml (EML.eml (h : ℂ) (h : ℂ)) 1 = Complex.exp ((Real.exp h - Real.log h : ℝ) : ℂ) := by
    simp only [eml, Complex.log_one, sub_zero]
    rw [cexp_real h, clog_pos hpos]; push_cast; ring_nf
  have key : Real.exp (1 - h) - (Real.exp h - Real.log h) = Real.log h := by
    rw [show (1 : ℝ) - h = h by norm_num [hh]]; ring
  have hT : halfF.eval (fun _ => (h : ℂ))
      = EML.eml (EML.eml (EML.eml (EML.eml 1 (EML.eml (EML.eml 1 1) 1)) (EML.eml (h : ℂ) 1))
          (EML.eml (EML.eml (h : ℂ) (h : ℂ)) 1)) 1 := by
    simp only [halfF, X, E, Tree.eval]
  rw [hT, hzero, a1, a2]
  simp only [eml, Complex.log_one, sub_zero]
  rw [log_exp_real, cexp_real (1 - h),
    show ((Real.exp (1 - h) : ℝ) : ℂ) - ((Real.exp h - Real.log h : ℝ) : ℂ)
      = ((Real.exp (1 - h) - (Real.exp h - Real.log h) : ℝ) : ℂ) by push_cast; ring,
    key, cexp_real, Real.exp_log hpos]

/-! ### The root-finder shape `fix L(eml(x, H))`

`fixT H = L(eml(x, H))` with `L w = log w`: `fixT H` evaluates to `z` wherever
`H` evaluates to `1` (`rootFix`).  The golden ratio and `√2` are fixed points
of 19-internal trees of this shape (`H = z² − z` and `H = z² − 1`); no finite
EML tree with at most 19 internals equals either. -/

/-- Real-valued evaluation step: `eml` of two real values with a positive
log argument is real. -/
lemma ev_eml {a b : Tree} {env : Env} {ra rb : ℝ} (ha : a.eval env = ra) (hb : b.eval env = rb)
    (hpos : 0 < rb) :
    (Tree.eml a b).eval env = ((Real.exp ra - Real.log rb : ℝ) : ℂ) := by
  simp only [Tree.eval, eml, ha, hb, cexp_real, clog_pos hpos]; push_cast; ring

lemma ev_one {env : Env} : Tree.one.eval env = ((1 : ℝ) : ℂ) := by simp [Tree.eval]

lemma ev_x (z : ℝ) : X.eval (fun _ => (z : ℂ)) = (z : ℂ) := rfl

/-- `L(eml(x, H))`: the root-finder shape. -/
def fixT (H : Tree) : Tree := .eml .one (.eml (.eml .one (.eml X H)) .one)

/-- `fixT H` is fixed exactly where `H = 1` (for real `z`). -/
theorem rootFix (H : Tree) (z : ℝ) (h : H.eval (fun _ => (z : ℂ)) = ((1 : ℝ) : ℂ)) :
    (fixT H).eval (fun _ => (z : ℂ)) = (z : ℂ) := by
  have h1 := ev_eml (ev_x z) h one_pos
  rw [Real.log_one, sub_zero] at h1
  have h2 := ev_eml ev_one h1 (Real.exp_pos z)
  have h3 := ev_eml h2 ev_one one_pos
  rw [Real.log_one, sub_zero] at h3
  have h4 := ev_eml ev_one h3 (Real.exp_pos _)
  rw [fixT, h4, Real.log_exp, Real.log_exp]; push_cast; ring

/-- `2 log z`, 7 internals. -/
def twoLogT : Tree :=
  .eml .one (.eml (.eml (.eml .one (.eml (.eml .one (.eml .one X)) .one)) X) .one)

/-- `e^z` as a log argument: `log (qPhiT) = z`. -/
def qPhiT : Tree := .eml (.eml .one X) (.eml (.eml (.eml .one X) (.eml (.eml X .one) .one)) .one)

/-- the constant `e` (as a log argument: `log (qSqrtT) = 1`). -/
def qSqrtT : Tree := .eml (.eml .one X) (.eml (.eml (.eml .one X) (.eml E .one)) .one)

def hPhiT : Tree := .eml twoLogT qPhiT
def hSqrtT : Tree := .eml twoLogT qSqrtT

section
variable (z : ℝ) (hz : 0 < z) (hc : Real.log z < Real.exp 1)
include hz hc

omit hc in
private lemma ev_eX : (Tree.eml .one X).eval (fun _ => (z : ℂ)) = ((Real.exp 1 - Real.log z : ℝ) : ℂ) :=
  ev_eml ev_one (ev_x z) hz

lemma twoLog_eval : twoLogT.eval (fun _ => (z : ℂ)) = ((2 * Real.log z : ℝ) : ℂ) := by
  have hp : 0 < Real.exp 1 - Real.log z := by linarith
  have p2 := ev_eml ev_one (ev_eX z hz) hp
  have p3 := ev_eml p2 ev_one one_pos
  rw [Real.log_one, sub_zero] at p3
  have p4 := ev_eml ev_one p3 (Real.exp_pos _)
  rw [Real.log_exp] at p4
  have p4' : _ = ((Real.log (Real.exp 1 - Real.log z) : ℝ) : ℂ) := p4.trans (by congr 1; ring)
  have p5 := ev_eml (b := X) p4' (ev_x z) hz
  rw [Real.exp_log hp] at p5
  have p6 := ev_eml p5 ev_one one_pos
  rw [Real.log_one, sub_zero] at p6
  have p7 := ev_eml ev_one p6 (Real.exp_pos _)
  rw [twoLogT, p7, Real.log_exp]; congr 1; ring

omit hc in
lemma qPhi_eval : qPhiT.eval (fun _ => (z : ℂ)) = ((Real.exp z : ℝ) : ℂ) := by
  have q2 := ev_eml (ev_x z) (ev_one (env := fun _ => (z : ℂ))) one_pos
  rw [Real.log_one, sub_zero] at q2
  have q3 := ev_eml q2 ev_one one_pos
  rw [Real.log_one, sub_zero] at q3
  have q4 := ev_eml (ev_eX z hz) q3 (Real.exp_pos _)
  rw [Real.log_exp] at q4
  have q5 := ev_eml q4 ev_one one_pos
  rw [Real.log_one, sub_zero] at q5
  have q6 := ev_eml (ev_eX z hz) q5 (Real.exp_pos _)
  rw [qPhiT, q6, Real.log_exp]; congr 1; ring

omit hc in
lemma qSqrt_eval : qSqrtT.eval (fun _ => (z : ℂ)) = ((Real.exp 1 : ℝ) : ℂ) := by
  have e1 := ev_eml (ev_one (env := fun _ => (z : ℂ))) ev_one one_pos
  rw [Real.log_one, sub_zero] at e1
  have q3 := ev_eml (a := E) e1 ev_one one_pos
  rw [Real.log_one, sub_zero] at q3
  have q4 := ev_eml (ev_eX z hz) q3 (Real.exp_pos _)
  rw [Real.log_exp] at q4
  have q5 := ev_eml q4 ev_one one_pos
  rw [Real.log_one, sub_zero] at q5
  have q6 := ev_eml (ev_eX z hz) q5 (Real.exp_pos _)
  rw [qSqrtT, q6, Real.log_exp]; congr 1; ring

omit hc in
lemma exp_two_log : Real.exp (2 * Real.log z) = z ^ 2 := by
  rw [show 2 * Real.log z = Real.log z + Real.log z by ring, Real.exp_add, Real.exp_log hz]; ring

lemma hPhi_eval : hPhiT.eval (fun _ => (z : ℂ)) = ((z ^ 2 - z : ℝ) : ℂ) := by
  rw [hPhiT, ev_eml (twoLog_eval z hz hc) (qPhi_eval z hz) (Real.exp_pos z), Real.log_exp,
    exp_two_log z hz]

lemma hSqrt_eval : hSqrtT.eval (fun _ => (z : ℂ)) = ((z ^ 2 - 1 : ℝ) : ℂ) := by
  rw [hSqrtT, ev_eml (twoLog_eval z hz hc) (qSqrt_eval z hz) (Real.exp_pos 1), Real.log_exp,
    exp_two_log z hz]
end

lemma log_lt_e_of_lt_two {z : ℝ} (hz : 0 < z) (h2 : z < 2) : Real.log z < Real.exp 1 := by
  have h1 : Real.log z ≤ z - 1 := Real.log_le_sub_one_of_pos hz
  have h3 : (1 : ℝ) < Real.exp 1 := by have := Real.add_one_lt_exp (one_ne_zero (α := ℝ)); simp at this; linarith
  linarith

/-- The golden ratio is a fixed point of a 19-internal tree (no finite tree
with at most 19 internals equals it). -/
theorem golden_fixed :
    (fixT hPhiT).eval (fun _ => (((1 + Real.sqrt 5) / 2 : ℝ) : ℂ)) = (((1 + Real.sqrt 5) / 2 : ℝ) : ℂ) := by
  have h5 : Real.sqrt 5 ^ 2 = 5 := Real.sq_sqrt (by norm_num)
  have hs : Real.sqrt 5 < 3 := by
    rw [show (3 : ℝ) = Real.sqrt 9 by rw [show (9 : ℝ) = 3 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_lt_sqrt (by norm_num) (by norm_num)
  have hpos : 0 < (1 + Real.sqrt 5) / 2 := by positivity
  apply rootFix
  rw [hPhi_eval _ hpos (log_lt_e_of_lt_two hpos (by linarith))]
  congr 1; nlinarith [h5]

/-- `√2` is a fixed point of a 19-internal tree (no finite tree with at most
19 internals equals it). -/
theorem sqrt_two_fixed :
    (fixT hSqrtT).eval (fun _ => ((Real.sqrt 2 : ℝ) : ℂ)) = ((Real.sqrt 2 : ℝ) : ℂ) := by
  have h2 : Real.sqrt 2 ^ 2 = 2 := Real.sq_sqrt (by norm_num)
  have hpos : 0 < Real.sqrt 2 := by positivity
  have hlt : Real.sqrt 2 < 2 := by nlinarith [h2]
  apply rootFix
  rw [hSqrt_eval _ hpos (log_lt_e_of_lt_two hpos hlt)]
  congr 1; linarith [h2]

end Rational
end EML

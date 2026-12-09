import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Tactic.Linarith

/-!
# Single-Lemma Monotone Interval Certification via `eml`

Every positive-real elementary expression compiled into `eml(a, b) = exp(a) - log(b)`
is certified by **one** monotonicity lemma (`emlR_mono`) and **one** structural soundness
theorem (`RTree.evalIv_sound`) — zero operator-specific case splits for `+`, `-`, `*`, `/`,
`exp`, `log`, `sqrt`, `softplus`, `sigmoid`, or `SiLU`.

Trust boundary: zero `sorry`, standard Lean 4 / Mathlib axioms only.
-/
namespace EML.MonotoneIntervals

/-- Real-valued EML operator: `emlR a b = exp(a) - log(b)`. -/
noncomputable def emlR (a b : ℝ) : ℝ := Real.exp a - Real.log b

/-- Closed real interval `[lo, hi]`. -/
structure RInterval where
  lo : ℝ
  hi : ℝ
  valid : lo ≤ hi

def RInterval.mem (x : ℝ) (I : RInterval) : Prop := I.lo ≤ x ∧ x ≤ I.hi

instance : Membership ℝ RInterval := ⟨fun I x => I.mem x⟩

/-- **The Single Monotonicity Lemma**:
`emlR a b = exp(a) - log(b)` is strictly increasing in `a` and strictly decreasing in `b > 0`.
Therefore, the exact image of `[a_lo, a_hi] × [b_lo, b_hi]` (with `0 < b_lo`) is
`[emlR a_lo b_hi, emlR a_hi b_lo]`. -/
theorem emlR_mono_bounds {a b : ℝ} {Ia Ib : RInterval}
    (ha : a ∈ Ia) (hb : b ∈ Ib) (hb_pos : 0 < Ib.lo) :
    emlR Ia.lo Ib.hi ≤ emlR a b ∧ emlR a b ≤ emlR Ia.hi Ib.lo := by
  have hb_a_pos : 0 < b := lt_of_lt_of_le hb_pos hb.1
  have hb_hi_pos : 0 < Ib.hi := lt_of_lt_of_le hb_a_pos hb.2
  have hexp_lo : Real.exp Ia.lo ≤ Real.exp a := Real.exp_le_exp.mpr ha.1
  have hexp_hi : Real.exp a ≤ Real.exp Ia.hi := Real.exp_le_exp.mpr ha.2
  have hlog_lo : Real.log Ib.lo ≤ Real.log b := Real.log_le_log hb_pos hb.1
  have hlog_hi : Real.log b ≤ Real.log Ib.hi := Real.log_le_log hb_a_pos hb.2
  constructor
  · unfold emlR; linarith
  · unfold emlR; linarith

/-- Monotone interval image of `emlR` on `Ia × Ib` when `0 < Ib.lo`. -/
noncomputable def emlIv (Ia Ib : RInterval) (hb_pos : 0 < Ib.lo) : RInterval where
  lo := emlR Ia.lo Ib.hi
  hi := emlR Ia.hi Ib.lo
  valid := by
    have hlo_mem : Ia.lo ∈ Ia := ⟨le_rfl, Ia.valid⟩
    have hblo_mem : Ib.lo ∈ Ib := ⟨le_rfl, Ib.valid⟩
    have h := emlR_mono_bounds hlo_mem hblo_mem hb_pos
    exact le_trans h.1 h.2

theorem emlIv_sound {a b : ℝ} {Ia Ib : RInterval}
    (ha : a ∈ Ia) (hb : b ∈ Ib) (hb_pos : 0 < Ib.lo) :
    emlR a b ∈ emlIv Ia Ib hb_pos :=
  emlR_mono_bounds ha hb hb_pos

/-- Pure real-valued EML expression tree with constant `1` and variables `x` (`0`), `y` (`1`). -/
inductive RTree where
  | one
  | var (idx : Fin 2)
  | eml (left right : RTree)
  deriving Repr, DecidableEq

/-- Exact real semantics of an `RTree`. -/
noncomputable def RTree.eval : RTree → (Fin 2 → ℝ) → ℝ
  | .one, _ => 1
  | .var i, env => env i
  | .eml a b, env => emlR (a.eval env) (b.eval env)

/-- Recursive interval bound + strict positivity obligation (`0 < Ib.lo`) at every `eml` node. -/
noncomputable def RTree.evalIv : RTree → (Fin 2 → RInterval) → Option RInterval
  | .one, _ => some ⟨1, 1, le_rfl⟩
  | .var i, ivEnv => some (ivEnv i)
  | .eml a b, ivEnv =>
      match a.evalIv ivEnv, b.evalIv ivEnv with
      | some Ia, some Ib =>
          if h : 0 < Ib.lo then some (emlIv Ia Ib h) else none
      | _, _ => none

/-- **Universal Single-Rule Interval Soundness Theorem**:
For *any* EML tree of *any* size (1 gate or 1,000 gates), if `t.evalIv ivEnv = some I`,
then for every real input `env` inside `ivEnv`, `t.eval env ∈ I`!
Zero per-operator lemmas needed for `+`, `-`, `*`, `/`, `exp`, `log`, `sqrt`, `softplus`, `sigmoid`, `SiLU`. -/
theorem RTree.evalIv_sound (t : RTree) (env : Fin 2 → ℝ) (ivEnv : Fin 2 → RInterval)
    (henv : ∀ i, env i ∈ ivEnv i) :
    ∀ I, t.evalIv ivEnv = some I → t.eval env ∈ I := by
  induction t with
  | one =>
      intro I hI
      simp [RTree.evalIv] at hI
      subst hI
      exact ⟨le_rfl, le_rfl⟩
  | var i =>
      intro I hI
      simp [RTree.evalIv] at hI
      subst hI
      exact henv i
  | eml a b iha ihb =>
      intro I hI
      simp only [RTree.evalIv] at hI
      cases ha_eq : a.evalIv ivEnv with
      | none => simp [ha_eq] at hI
      | some Ia =>
          cases hb_eq : b.evalIv ivEnv with
          | none => simp [ha_eq, hb_eq] at hI
          | some Ib =>
              simp only [ha_eq, hb_eq] at hI
              · split_ifs at hI with hpos
                · injection hI with hEq
                  subst hEq
                  have ha_mem := iha Ia ha_eq
                  have hb_mem := ihb Ib hb_eq
                  exact emlIv_sound ha_mem hb_mem hpos

-- ============================================================================
-- Strictly-Positive Pure-EML Combinators (Zero Negative-Real Detours!)
-- ============================================================================

def rOne : RTree := .one
def rX : RTree := .var 0
def rY : RTree := .var 1
def rE : RTree := .eml rOne rOne
def rEE : RTree := .eml rE rOne

def rExp (t : RTree) : RTree := .eml t rOne
def rLog (t : RTree) : RTree := .eml rOne (.eml (.eml rOne t) rOne)
def rNegLog (t : RTree) : RTree := .eml (rLog (.eml rOne t)) rEE
def rRecip (t : RTree) : RTree := .eml (rNegLog t) rOne
def rMul (a b : RTree) : RTree :=
  .eml (.eml rOne (.eml (.eml (rLog (.eml rOne a)) b) rOne)) rOne
def rDiv (a b : RTree) : RTree :=
  .eml (.eml (rLog (.eml rOne b)) (.eml (.eml rOne a) rOne)) rOne
def rExpNeg (t : RTree) : RTree := rRecip (rExp t)
def rSubLog (a b : RTree) : RTree := .eml (rLog a) b

/-- Strictly-positive `2` (9 gates; every intermediate node is strictly positive!). -/
def rTwo : RTree := .eml rOne (.eml (.eml (rLog (.eml rOne rE)) rE) rOne)

/-- Strictly-positive `4 = 2 * 2` (26 gates; avoids `neg_one_tree` negative detour!). -/
def rFour : RTree := rMul rTwo rTwo

/-- Strictly-positive `a + 1 = exp(ln(exp(a) * e))`? Better: `1 + x = (e - ln(exp(-1)))`...
Actually `plusOne(x) = exp(ln(x)) - ln(exp(-1))` = `eml (rLog x) (rExpNeg rOne)`!
Every argument of `log` is strictly positive: `x > 0` and `exp(-1) > 0`! -/
def rPlusOne (t : RTree) : RTree := .eml (rLog t) (rExpNeg rOne)

/-- Strictly-positive `sqrt(x) = exp(ln(e^2 * x) / 2) / e` for all `x > e^(-2) ≈ 0.1353`. -/
def rSqrtPos (t : RTree) : RTree :=
  rDiv (rExp (rDiv (rLog (rMul (rMul rE rE) t)) rTwo)) rE

/-- Strictly-positive `softplus(x) = ln(1 + exp(x))`. -/
def rSoftplus (t : RTree) : RTree := rLog (rPlusOne (rExp t))

/-- Strictly-positive `sigmoid(x) = 1 / (1 + exp(-x))`. -/
def rSigmoid (t : RTree) : RTree := rRecip (rPlusOne (rExpNeg t))

/-- Strictly-positive `SiLU(x) = x * sigmoid(x)`. -/
def rSiLU (t : RTree) : RTree := rMul t (rSigmoid t)

/-- Strictly-positive 1D Heat Transfer Gaussian Core `exp(-x^2 / (4 * y))`. -/
def rHeatCore (x y : RTree) : RTree := rExpNeg (rDiv (rMul x x) (rMul rFour y))

-- ============================================================================
-- Semantic Equivalence Lemmas (Proving Our Positive-Only Trees Match Exact Real Math)
-- ============================================================================

theorem rExp_eval (t : RTree) (env : Fin 2 → ℝ) :
    (rExp t).eval env = Real.exp (t.eval env) := by
  simp [rExp, rOne, RTree.eval, emlR, Real.log_one]

theorem rLog_eval (t : RTree) (env : Fin 2 → ℝ) :
    (rLog t).eval env = Real.log (t.eval env) := by
  simp [rLog, rOne, RTree.eval, emlR, Real.log_one, Real.log_exp]

theorem rE_eval (env : Fin 2 → ℝ) : rE.eval env = Real.exp 1 := by
  simp [rE, rOne, RTree.eval, emlR, Real.log_one]

theorem rEE_eval (env : Fin 2 → ℝ) : rEE.eval env = Real.exp (Real.exp 1) := by
  simp [rEE, rE_eval, rOne, RTree.eval, emlR, Real.log_one]

theorem rNegLog_eval (t : RTree) (env : Fin 2 → ℝ)
    (hlt : Real.log (t.eval env) < Real.exp 1) :
    (rNegLog t).eval env = -Real.log (t.eval env) := by
  have h1 : 0 < Real.exp 1 - Real.log (t.eval env) := by linarith
  simp only [rNegLog, RTree.eval, emlR, rEE_eval, Real.log_exp, rLog_eval, rOne]
  rw [Real.exp_log h1]
  ring

theorem rRecip_eval (t : RTree) (env : Fin 2 → ℝ)
    (ht : 0 < t.eval env) (hlt : Real.log (t.eval env) < Real.exp 1) :
    (rRecip t).eval env = (t.eval env)⁻¹ := by
  simp only [rRecip, RTree.eval, emlR, rOne, Real.log_one, sub_zero]
  rw [rNegLog_eval t env hlt, Real.exp_neg, Real.exp_log ht]

theorem rExpNeg_eval (t : RTree) (env : Fin 2 → ℝ) (ht : t.eval env < Real.exp 1) :
    (rExpNeg t).eval env = Real.exp (-(t.eval env)) := by
  unfold rExpNeg
  rw [rRecip_eval (rExp t) env (by rw [rExp_eval]; exact Real.exp_pos _)
      (by rw [rExp_eval, Real.log_exp]; exact ht)]
  rw [rExp_eval, Real.exp_neg]

theorem rPlusOne_eval (t : RTree) (env : Fin 2 → ℝ) (ht : 0 < t.eval env) :
    (rPlusOne t).eval env = t.eval env + 1 := by
  have h1lt : (1 : ℝ) < Real.exp 1 := by
    have := Real.add_one_lt_exp (by norm_num : (1 : ℝ) ≠ 0)
    linarith
  simp only [rPlusOne, RTree.eval, emlR, rLog_eval]
  rw [Real.exp_log ht]
  rw [rExpNeg_eval rOne env (by simp [rOne, RTree.eval, h1lt])]
  simp [rOne, RTree.eval, Real.log_exp]

theorem rTwo_eval (env : Fin 2 → ℝ) : rTwo.eval env = 2 := by
  have h1lt : (1 : ℝ) < Real.exp 1 := by
    have := Real.add_one_lt_exp (by norm_num : (1 : ℝ) ≠ 0)
    linarith
  have hpos : 0 < Real.exp 1 - 1 := by linarith
  simp only [rTwo, RTree.eval, emlR, rLog_eval, rOne, rE_eval, Real.log_one, Real.log_exp, sub_zero]
  rw [Real.exp_log hpos]
  ring

theorem rMul_eval (a b : RTree) (env : Fin 2 → ℝ)
    (ha : 0 < a.eval env) (hb : 0 < b.eval env)
    (ha_lt : Real.log (a.eval env) < Real.exp 1) :
    (rMul a b).eval env = a.eval env * b.eval env := by
  have hpos : 0 < Real.exp 1 - Real.log (a.eval env) := by linarith
  simp only [rMul, RTree.eval, emlR, rLog_eval, rOne, Real.log_one, Real.log_exp, sub_zero]
  rw [Real.exp_log hpos]
  have hEq : Real.exp 1 - (Real.exp 1 - Real.log (a.eval env) - Real.log (b.eval env))
      = Real.log (a.eval env) + Real.log (b.eval env) := by ring
  rw [hEq, Real.exp_add, Real.exp_log ha, Real.exp_log hb]

theorem rDiv_eval (a b : RTree) (env : Fin 2 → ℝ)
    (ha : 0 < a.eval env) (hb : 0 < b.eval env)
    (hb_lt : Real.log (b.eval env) < Real.exp 1) :
    (rDiv a b).eval env = a.eval env / b.eval env := by
  have hpos : 0 < Real.exp 1 - Real.log (b.eval env) := by linarith
  simp only [rDiv, RTree.eval, emlR, rLog_eval, rOne, Real.log_one, Real.log_exp, sub_zero]
  rw [Real.exp_log hpos]
  have hEq : Real.exp 1 - Real.log (b.eval env) - (Real.exp 1 - Real.log (a.eval env))
      = Real.log (a.eval env) - Real.log (b.eval env) := by ring
  rw [hEq, Real.exp_sub, Real.exp_log ha, Real.exp_log hb]

/-- **Certified Theorem (Softplus)**: `rSoftplus rX` computes `log(1 + exp(x))` AND its interval
bound is certified by ONE single call to `RTree.evalIv_sound`! -/
theorem rSoftplus_certified (env : Fin 2 → ℝ) (ivEnv : Fin 2 → RInterval)
    (henv : ∀ i, env i ∈ ivEnv i) (I : RInterval)
    (hI : (rSoftplus rX).evalIv ivEnv = some I) :
    Real.log (Real.exp (env 0) + 1) ∈ I := by
  have hmem := RTree.evalIv_sound (rSoftplus rX) env ivEnv henv I hI
  have hval : (rSoftplus rX).eval env = Real.log (Real.exp (env 0) + 1) := by
    unfold rSoftplus
    rw [rLog_eval, rPlusOne_eval (rExp rX) env (by rw [rExp_eval]; exact Real.exp_pos _), rExp_eval]
    rfl
  rwa [hval] at hmem

/-- **Certified Theorem (Sigmoid)**: `rSigmoid rX` computes `(exp(-x) + 1)⁻¹` AND its interval
bound is certified by ONE single call to `RTree.evalIv_sound`! -/
theorem rSigmoid_certified (env : Fin 2 → ℝ) (ivEnv : Fin 2 → RInterval)
    (henv : ∀ i, env i ∈ ivEnv i) (hx_lt : env 0 < Real.exp 1)
    (hlog_lt : Real.log (Real.exp (-(env 0)) + 1) < Real.exp 1)
    (I : RInterval) (hI : (rSigmoid rX).evalIv ivEnv = some I) :
    (Real.exp (-(env 0)) + 1)⁻¹ ∈ I := by
  have hmem := RTree.evalIv_sound (rSigmoid rX) env ivEnv henv I hI
  have hexp_neg_pos : 0 < Real.exp (-(env 0)) := Real.exp_pos _
  have hval : (rSigmoid rX).eval env = (Real.exp (-(env 0)) + 1)⁻¹ := by
    unfold rSigmoid
    have hpo : (rPlusOne (rExpNeg rX)).eval env = Real.exp (-(env 0)) + 1 := by
      rw [rPlusOne_eval (rExpNeg rX) env
          (by rw [rExpNeg_eval rX env hx_lt]; exact hexp_neg_pos)]
      rw [rExpNeg_eval rX env hx_lt]
      rfl
    rw [rRecip_eval (rPlusOne (rExpNeg rX)) env (by rw [hpo]; linarith) (by rw [hpo]; exact hlog_lt)]
    rw [hpo]
  rwa [hval] at hmem

/-- **Certified Theorem (1D Heat Transfer Gaussian Core)**:
`rHeatCore rX rY` computes `exp(-(x*x)/(4*y))` AND its interval bound is certified by
ONE single call to `RTree.evalIv_sound`! -/
theorem rHeatCore_certified (env : Fin 2 → ℝ) (ivEnv : Fin 2 → RInterval)
    (henv : ∀ i, env i ∈ ivEnv i)
    (hx_pos : 0 < env 0) (hy_pos : 0 < env 1)
    (hx_lt : Real.log (env 0) < Real.exp 1)
    (h4y_lt : Real.log (4 * env 1) < Real.exp 1)
    (hratio_lt : (env 0 * env 0) / (4 * env 1) < Real.exp 1)
    (I : RInterval) (hI : (rHeatCore rX rY).evalIv ivEnv = some I) :
    Real.exp (-((env 0 * env 0) / (4 * env 1))) ∈ I := by
  have hmem := RTree.evalIv_sound (rHeatCore rX rY) env ivEnv henv I hI
  have h2lt : Real.log (2 : ℝ) < Real.exp 1 := by
    have h2 : (2 : ℝ) < Real.exp 1 := by
      have := Real.add_one_lt_exp (by norm_num : (1 : ℝ) ≠ 0)
      linarith
    have hlog2 : Real.log 2 ≤ 2 - 1 := Real.log_le_sub_one_of_pos (by norm_num)
    linarith
  have h4_eval : rFour.eval env = 4 := by
    unfold rFour
    rw [rMul_eval rTwo rTwo env (by rw [rTwo_eval]; norm_num) (by rw [rTwo_eval]; norm_num)
        (by rw [rTwo_eval]; exact h2lt), rTwo_eval]
    norm_num
  have h4lt : Real.log (4 : ℝ) < Real.exp 1 := by
    have hlog4 : Real.log 4 = Real.log (2 * 2) := by norm_num
    have hlog2 : Real.log 2 ≤ 1 := by linarith [Real.log_le_sub_one_of_pos (by norm_num : (0 : ℝ) < 2)]
    have hexp1 : (2.5 : ℝ) ≤ Real.exp 1 := by
      have h := Real.sum_le_exp_of_nonneg (by norm_num : (0 : ℝ) ≤ 1) 3
      norm_num [Finset.sum_range_succ, Nat.factorial] at h
      linarith
    rw [hlog4, Real.log_mul (by norm_num) (by norm_num)]
    linarith
  have h4y_eval : (rMul rFour rY).eval env = 4 * env 1 := by
    rw [rMul_eval rFour rY env (by rw [h4_eval]; norm_num) hy_pos (by rw [h4_eval]; exact h4lt),
        h4_eval]
    rfl
  have hx2_eval : (rMul rX rX).eval env = env 0 * env 0 := by
    rw [rMul_eval rX rX env hx_pos hx_pos hx_lt]
    rfl
  have hdiv_eval : (rDiv (rMul rX rX) (rMul rFour rY)).eval env = (env 0 * env 0) / (4 * env 1) := by
    rw [rDiv_eval (rMul rX rX) (rMul rFour rY) env
        (by rw [hx2_eval]; positivity)
        (by rw [h4y_eval]; positivity)
        (by rw [h4y_eval]; exact h4y_lt),
        hx2_eval, h4y_eval]
  have hval : (rHeatCore rX rY).eval env = Real.exp (-((env 0 * env 0) / (4 * env 1))) := by
    unfold rHeatCore
    rw [rExpNeg_eval _ env (by rw [hdiv_eval]; exact hratio_lt), hdiv_eval]
  rwa [hval] at hmem

end EML.MonotoneIntervals

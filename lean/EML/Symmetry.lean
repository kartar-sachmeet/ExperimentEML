import EML.Substitution
import EML.Arithmetic

/-! Symmetries of the EML operator `eml a b = exp a - log b` (Exp 8 symmetry thread).

* periodicity of the left slot: `a ↦ a + 2πin`;
* real translation covariance of the right slot: `eml a (b * exp (-t)) = eml a b + t`;
* complex conjugation: exact off the negative real axis, a `-2πi` defect on it;
  as a statement about whole trees, conjugating every leaf conjugates the value
  computed with the *other* closed branch `logLow z = conj (log (conj z))`
  (argument in `[-π, π)`), with no hypotheses at all (`eval_conj`);
* on trees whose evaluation never takes `log` of a negative real, conjugation
  commutes with evaluation (`eval_conj_of_noCut`);
* the exp/log swap of the operator is `-eml` with its arguments swapped
  (`dml_eq_neg_eml`; the paper's "-EML" variant);
* the substitutions `x ↦ exp x` and `x ↦ L x` are mutually inverse on
  values: `L` then `exp` globally (`x ≠ 0`), `exp` then `L` on the strip.
-/
namespace EML.Symmetry

open EML Complex ComplexConjugate

/-! ## Left-slot periodicity -/

theorem eml_periodic_left (a b : ℂ) (n : ℤ) :
    eml (a + n * (2 * Real.pi * I)) b = eml a b := by
  simp only [eml, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one]

/-! ## Right-slot translation covariance (real `t`) -/

theorem eml_right_translate (a b : ℂ) (hb : b ≠ 0) (t : ℝ) :
    eml a (b * Complex.exp (-(t : ℂ))) = eml a b + t := by
  have h : Complex.exp (-(t : ℂ)) = ((Real.exp (-t) : ℝ) : ℂ) := by
    rw [Complex.ofReal_exp, Complex.ofReal_neg]
  rw [h]
  simp only [eml]
  rw [Complex.log_mul_ofReal _ (Real.exp_pos _) b hb, Real.log_exp, Complex.ofReal_neg]
  ring

/-! ## Complex conjugation of the operator -/

theorem eml_conj (a b : ℂ) (hb : b.arg ≠ Real.pi) :
    eml (conj a) (conj b) = conj (eml a b) := by
  simp only [eml, map_sub, ← Complex.exp_conj, Complex.log_conj b hb]

/-- On the cut the principal `log` does not commute with `conj`: a `-2πi` defect. -/
theorem eml_conj_cut (a b : ℂ) (hb : b.arg = Real.pi) :
    eml (conj a) (conj b) = conj (eml a b) - 2 * Real.pi * I := by
  have hl : Complex.log (conj b) = Complex.log b := by
    rw [Complex.log_conj_eq_ite, if_pos hb]
  simp only [eml, map_sub, ← Complex.exp_conj, hl]
  apply Complex.ext <;>
    (simp [Complex.log_im, hb, Complex.conj_re, Complex.conj_im]; try ring)

/-! ## The other closed branch and its tree semantics -/

/-- The logarithm with argument in `[-π, π)`: the conjugate of the principal one. -/
noncomputable def logLow (z : ℂ) : ℂ := conj (Complex.log (conj z))

noncomputable def emlLow (a b : ℂ) : ℂ := Complex.exp a - logLow b

theorem logLow_eq_log (z : ℂ) (hz : z.arg ≠ Real.pi) : logLow z = Complex.log z := by
  unfold logLow
  rw [Complex.log_conj z hz, Complex.conj_conj]

theorem logLow_cut (z : ℂ) (hz : z.arg = Real.pi) :
    logLow z = Complex.log z - 2 * Real.pi * I := by
  unfold logLow
  rw [Complex.log_conj_eq_ite, if_pos hz]
  apply Complex.ext <;> (simp [Complex.log_im, hz]; try ring)

noncomputable def Tree.evalLow : Tree → Env → ℂ
  | .one, _ => 1
  | .var i, env => env i
  | .eml a b, env => emlLow (Tree.evalLow a env) (Tree.evalLow b env)

/-- **Conjugation symmetry of every tree, with no hypotheses**: evaluating at
conjugated leaves gives the conjugate of the other-branch evaluation. -/
theorem eval_conj (t : Tree) (env : Env) :
    t.eval (fun i => conj (env i)) = conj (Tree.evalLow t env) := by
  induction t with
  | one => simp [Tree.eval, Tree.evalLow]
  | var i => rfl
  | eml a b iha ihb =>
      simp only [Tree.eval, Tree.evalLow, iha, ihb, eml, emlLow, logLow, map_sub,
        ← Complex.exp_conj, Complex.conj_conj]

/-- No `log` in the evaluation of `t` at `env` sees a negative real argument. -/
def NoCut : Tree → Env → Prop
  | .one, _ => True
  | .var _, _ => True
  | .eml a b, env => NoCut a env ∧ NoCut b env ∧ (b.eval env).arg ≠ Real.pi

theorem evalLow_eq_eval (t : Tree) (env : Env) (h : NoCut t env) :
    Tree.evalLow t env = t.eval env := by
  induction t with
  | one => rfl
  | var i => rfl
  | eml a b iha ihb =>
      obtain ⟨ha, hb, hc⟩ := h
      simp only [Tree.evalLow, Tree.eval, emlLow, eml, iha ha, ihb hb, logLow_eq_log _ hc]

/-- Off the cut, conjugation commutes with evaluation. -/
theorem eval_conj_of_noCut (t : Tree) (env : Env) (h : NoCut t env) :
    t.eval (fun i => conj (env i)) = conj (t.eval env) := by
  rw [eval_conj, evalLow_eq_eval t env h]

/-- Real leaves and no cut crossing give a real value. -/
theorem eval_real_of_noCut (t : Tree) (env : Env) (h : NoCut t env)
    (hr : ∀ i, conj (env i) = env i) : conj (t.eval env) = t.eval env := by
  rw [← eval_conj_of_noCut t env h]
  simp only [hr]

/-- A law of the principal-branch semantics at conjugated leaves is a law of
the other-branch semantics at the original leaves, and conversely. -/
theorem law_conj_iff (s t : Tree) (env : Env) :
    s.eval (fun i => conj (env i)) = t.eval (fun i => conj (env i)) ↔
      Tree.evalLow s env = Tree.evalLow t env := by
  rw [eval_conj, eval_conj]
  exact ⟨fun h => by simpa using congrArg conj h, fun h => by rw [h]⟩

/-! ## The exp/log swap -/

/-- Swapping the roles of `exp` and `log` gives `log a - exp b`. -/
noncomputable def dml (a b : ℂ) : ℂ := Complex.log a - Complex.exp b

theorem dml_eq_neg_eml (a b : ℂ) : dml a b = -eml b a := by
  simp only [dml, eml]; ring

/-! ## The substitutions `x ↦ exp x` and `x ↦ L x` -/

/-- Substitute `exp (var i)` for `var i`. -/
def sExp (i : Fin 3) : Fin 3 → Tree := fun j => if j = i then .eml (.var i) .one else .var j

/-- Substitute the log template `L (var i)` for `var i`. -/
def sLog (i : Fin 3) : Fin 3 → Tree := fun j => if j = i then logTree (.var i) else .var j

/-- `L` then `exp`: the identity on values, for every nonzero `x`. -/
theorem subst_exp_then_log (t : Tree) (i : Fin 3) (env : Env) (h : env i ≠ 0) :
    ((t.subst (sExp i)).subst (sLog i)).eval env = t.eval env := by
  rw [eval_subst_comp]
  congr 1
  funext j
  by_cases hj : j = i
  · subst hj
    have h1 : ((sExp j j).subst (sLog j)) = .eml (logTree (.var j)) .one := by
      simp [sExp, sLog, Tree.subst]
    rw [h1]
    have h2 := Arithmetic.exp_logTree_eval (.var j) env h
    simp only [Tree.eval, eml, Complex.log_one, sub_zero] at h2 ⊢
    exact h2
  · simp [sExp, sLog, hj, Tree.subst, Tree.eval]

/-- `exp` then `L`: the identity on values only on the strip `|Im x| < π`. -/
theorem subst_log_then_exp (t : Tree) (i : Fin 3) (env : Env) (h : InStrip (env i)) :
    ((t.subst (sLog i)).subst (sExp i)).eval env = t.eval env := by
  rw [eval_subst_comp]
  congr 1
  funext j
  by_cases hj : j = i
  · subst hj
    have h1 : ((sLog j j).subst (sExp j)) = logTree (.eml (.var j) .one) := by
      simp [sExp, sLog, Tree.subst, logTree]
    rw [h1]
    have h2 := log_template_exp (env j) h
    simpa [logTree, Tree.eval] using h2
  · simp [sExp, sLog, hj, Tree.subst, Tree.eval]

/-! ## The structural mirror -/

/-- Swap the two children at every node. -/
def Tree.mirror : Tree → Tree
  | .one => .one
  | .var i => .var i
  | .eml a b => .eml (Tree.mirror b) (Tree.mirror a)

theorem mirror_mirror (t : Tree) : Tree.mirror (Tree.mirror t) = t := by
  induction t with
  | one => rfl
  | var i => rfl
  | eml a b iha ihb => simp [Tree.mirror, iha, ihb]

/-- The mirror sends `L (exp t)` to `exp (L t')`, `t' = mirror t`: the strip-only
law `L (exp x) = x` to the global law `exp (L x) = x`. -/
theorem mirror_logExp (t : Tree) :
    Tree.mirror (logTree (.eml t .one)) = .eml (logTree (Tree.mirror t)) .one := by
  simp [Tree.mirror, logTree]

theorem mirror_logExp_eval (t : Tree) (env : Env) (h : (Tree.mirror t).eval env ≠ 0) :
    (Tree.mirror (logTree (.eml t .one))).eval env = (Tree.mirror t).eval env := by
  rw [mirror_logExp]
  have h2 := Arithmetic.exp_logTree_eval (Tree.mirror t) env h
  simp only [Tree.eval, eml, Complex.log_one, sub_zero] at h2 ⊢
  exact h2

end EML.Symmetry

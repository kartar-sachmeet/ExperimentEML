import EML.Compact

/-! Novel FLAT_GLOBAL pure EML tree laws discovered live by the 5-stage FSQJP hybrid ensemble.

Each theorem states one rule found by rule inference (`eml/ruler.py`) for the
exact trees the search produced, under the guards of its domain profile.
Every proof is the automated cascade of `certify_laws.py`; rules it cannot
prove are listed as conjectures in `laws/rules.json`, not here. -/

set_option maxRecDepth 10000
set_option maxHeartbeats 400000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.EnsembleFlatLaws

open EML

theorem exp_one_im' : (Complex.exp 1).im = 0 := by
  rw [← Complex.ofReal_one, ← Complex.ofReal_exp]; exact Complex.ofReal_im _

/-- The macro leaf `i` is the certified 33-node tree `iCompactTree`. -/
theorem iC_eval (env : Env) : EML.Compact.iCompactTree.eval env = Complex.I :=
  (EML.Compact.i_thirty_three env).2

theorem iC_defined (env : Env) : EML.Compact.iCompactTree.Defined env :=
  (EML.Compact.i_thirty_three env).1

/-- Side conditions of `Complex.log_exp`: linear facts about imaginary parts. -/
macro "eml_bound" : tactic => `(tactic| first
  | assumption
  | linarith [Real.pi_pos]
  | (simp only [Complex.sub_im, Complex.add_im, Complex.neg_im, exp_one_im', Complex.one_im,
      Complex.exp_im, Complex.exp_re, Real.sin_zero, Real.cos_zero, mul_zero, mul_one,
      sub_zero, zero_sub, neg_neg, neg_zero, Complex.zero_im, *]; linarith [Real.pi_pos])
  | (simp [Complex.sub_im, exp_one_im', Complex.exp_im, *]; done)
  | (simp [Complex.sub_im, exp_one_im', Complex.exp_im, *]; linarith [Real.pi_pos]))


/-- Source: `flat_diffusion` (`ens_diff_242`): `E E x E E x E E i E i x 1 1 1` = `E E i E i x 1` (egraph_derived_from_n6=False). -/
theorem ens_flat_1 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml EML.Compact.iCompactTree (Tree.eml EML.Compact.iCompactTree (Tree.var 0))) Tree.one)) Tree.one)) Tree.one)).Defined env)
    (hr : ((Tree.eml (Tree.eml EML.Compact.iCompactTree (Tree.eml EML.Compact.iCompactTree (Tree.var 0))) Tree.one)).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml EML.Compact.iCompactTree (Tree.eml EML.Compact.iCompactTree (Tree.var 0))) Tree.one)) Tree.one)) Tree.one)).eval env = ((Tree.eml (Tree.eml EML.Compact.iCompactTree (Tree.eml EML.Compact.iCompactTree (Tree.var 0))) Tree.one)).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml EML.Compact.iCompactTree (Tree.var 0))).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml EML.Compact.iCompactTree (Tree.var 0))).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml EML.Compact.iCompactTree (Tree.eml EML.Compact.iCompactTree (Tree.var 0))) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml EML.Compact.iCompactTree (Tree.eml EML.Compact.iCompactTree (Tree.var 0))) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml EML.Compact.iCompactTree (Tree.eml EML.Compact.iCompactTree (Tree.var 0))) Tree.one)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml EML.Compact.iCompactTree (Tree.eml EML.Compact.iCompactTree (Tree.var 0))) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero, iC_eval, iC_defined, true_and, and_true] at *
  have hIim : (Complex.log Complex.I).im = Real.pi / 2 := by simp [Complex.log_I]
  have hIre : (Complex.log Complex.I).re = 0 := by simp [Complex.log_I]
  try rw [Complex.log_exp (x := Complex.exp (Complex.I) - Complex.log (Complex.exp (Complex.I) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - (Complex.exp (Complex.I) - Complex.log (Complex.exp (Complex.I) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (rfl; done)
    | (ring1; done)
    | (simp [Complex.log_I, Complex.I_ne_zero, Complex.I_sq, Complex.exp_pi_div_two_mul_I, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.log_I, Complex.I_ne_zero, Complex.I_sq, Complex.exp_pi_div_two_mul_I, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.log_I, Complex.I_ne_zero, Complex.I_sq, Complex.exp_pi_div_two_mul_I, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.log_I, Complex.I_ne_zero, Complex.I_sq, Complex.exp_pi_div_two_mul_I, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)


/-- Source: `fsq_whisker_strictification` (`ens_whisker_R_eml_right`): `E E y E E y x 1 z` = `E E 1 E E 1 x 1 z` (egraph_derived_from_n6=None). -/
theorem ens_flat_2 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.var 2))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 2))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.var 2))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 2))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 2)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 2)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  all_goals first
    | (rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)


end EML.EnsembleFlatLaws

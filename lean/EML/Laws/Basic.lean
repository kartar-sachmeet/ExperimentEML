import EML.Compact

/-! Exp 8: shared helpers for the generated basis-rule files `EML.Laws.Part*`. -/

namespace EML.Laws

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

end EML.Laws

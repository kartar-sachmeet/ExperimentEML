import EML.Laws

/-! Exp 35: Machine-verified laws discovered during the overnight Radeon gfx1012 sweep (Part06).
Every theorem passed Pass-1 Lean compilation and Pass-2 standard-axiom audit with zero gaps. -/

set_option maxRecDepth 10000
set_option maxHeartbeats 150000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.OvernightLaws

open EML EML.Laws

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `1656af68e8541ef3` -/
theorem overnight_law_225 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2.2, div_eq_div_iff hl.2 hr.2.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `2396cff407e21de3` -/
theorem overnight_law_229 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

end EML.OvernightLaws

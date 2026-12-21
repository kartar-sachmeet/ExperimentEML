import EML.Laws

/-! Exp 34: Machine-verified cracked conjectures from `laws/rules_n6_xy.json` (Part03).
Every theorem was proved by `eml/proof_synthesizer.py` with zero gaps and standard axioms only. -/

set_option maxRecDepth 10000
set_option maxHeartbeats 250000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.CrackedLaws

open EML EML.Laws

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `09ed8f298bc8fab3` -/
theorem law_110 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_110_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `7049efaa51812047` -/
theorem law_112 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_112_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `4235a3486bda28ab` -/
theorem law_113 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_113_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `zero_winding_inner_log_exp` · domain: negative reals · sha256: `e5208e82ee942c68` -/
theorem law_114 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 0).re < 0)
    (g2 : (env 1).im = 0)
    (g3 : (env 1).re < 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one) Tree.one)))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one) Tree.one)))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · try rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2]
    try (rw [eml_log_exp_im_zero]; swap; eml_im_zero)
    try (rw [eml_log_exp_im_zero]; swap; eml_im_zero)
    simp only [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log,
               Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]
    first
    | (ring1; done)
    | (field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; try ring1; done)
  · trans (0 : ℝ)
    ·
      eml_im_zero
    · symm
      eml_im_zero

/-- Strategy: `zero_winding_inner_log_exp` · domain: negative reals · sha256: `28485e0e4b12f41a` -/
theorem law_115 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 0).re < 0)
    (g2 : (env 1).im = 0)
    (g3 : (env 1).re < 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one) Tree.one)))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one) Tree.one)))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · try rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2]
    try (rw [eml_log_exp_im_zero]; swap; eml_im_zero)
    try (rw [eml_log_exp_im_zero]; swap; eml_im_zero)
    simp only [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log,
               Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]
    first
    | (ring1; done)
    | (field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; try ring1; done)
  · trans (0 : ℝ)
    ·
      eml_im_zero
    · symm
      eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: all complex (off zero log arguments) · sha256: `2bcc06324b957447` -/
theorem law_17 (env : Env)
    (hl : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml Tree.one Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2.2, div_eq_div_iff hl.2 hr.2.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

end EML.CrackedLaws

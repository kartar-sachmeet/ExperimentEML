import EML.Laws

/-! Exp 34: Machine-verified cracked conjectures from `laws/rules_n6_xy.json` (Part01).
Every theorem was proved by `eml/proof_synthesizer.py` with zero gaps and standard axioms only. -/

set_option maxRecDepth 10000
set_option maxHeartbeats 250000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.CrackedLaws

open EML EML.Laws

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `4a5ac5385e6ebbc6` -/
theorem law_52 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_52_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `6d8eb33e88f5e7b9` -/
theorem law_54 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_54_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `bec9dd62ce7940be` -/
theorem law_56 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 0))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 0))) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0))) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_56_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `5750bc1f38f0c16b` -/
theorem law_57 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 1))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1))) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 1))) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_57_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `3d016677175b8173` -/
theorem law_62 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0))) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_62_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `zero_winding_inner_log_exp` · domain: real line · sha256: `c11909ef897486a8` -/
theorem law_63 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one) Tree.one)))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one) Tree.one)))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one) Tree.one)))).eval env := by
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

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `e66b95506723a4d2` -/
theorem law_64 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml Tree.one Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_64_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `7f3d61f30af6552d` -/
theorem law_65 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml Tree.one Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_65_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `0559c278454c5f1b` -/
theorem law_66 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_66_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `082cf77c73d14632` -/
theorem law_67 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_67_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `4b5b55cd6a54f61f` -/
theorem law_68 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_68_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `8e44a0b909ecefae` -/
theorem law_69 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_69_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `f295a253cb0d9772` -/
theorem law_70 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_70_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `efa8c88cc9c0eb6c` -/
theorem law_71 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_71_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `5741e67c2169fd4a` -/
theorem law_72 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_72_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `a924743f03653ea1` -/
theorem law_73 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_73_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `6c303e31011a8b8d` -/
theorem law_74 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_74_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `f0737a49458989f2` -/
theorem law_75 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_75_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `745ecd2ec71e91e8` -/
theorem law_76 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_76_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `033e8887979ec594` -/
theorem law_78 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_78_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `11b1110ce8a97265` -/
theorem law_79 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_79_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `97297864fe15f1dc` -/
theorem law_81 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_81_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `5555974a7b5ff2b1` -/
theorem law_82 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.var 1))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 1))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.var 1))) Tree.one)) Tree.one))).eval env = ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 1))) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_82_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `7ffc8c8e65a193dd` -/
theorem law_83 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_83_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `b7e4c30380d4ed69` -/
theorem law_84 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_84_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

end EML.CrackedLaws

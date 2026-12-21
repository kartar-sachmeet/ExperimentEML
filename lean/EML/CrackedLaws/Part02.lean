import EML.Laws

/-! Exp 34: Machine-verified cracked conjectures from `laws/rules_n6_xy.json` (Part02).
Every theorem was proved by `eml/proof_synthesizer.py` with zero gaps and standard axioms only. -/

set_option maxRecDepth 10000
set_option maxHeartbeats 250000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.CrackedLaws

open EML EML.Laws

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `d77551c840e86e85` -/
theorem law_85 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_85_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `0a05bee09395f093` -/
theorem law_86 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_86_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `d06431bb08174cb7` -/
theorem law_87 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_87_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `3554646f3834c555` -/
theorem law_88 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_88_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `0a3c6f4cb99587a3` -/
theorem law_89 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_89_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `922c407a32c3a36a` -/
theorem law_90 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_90_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `26e3d25356cd5e3f` -/
theorem law_91 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_91_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `16fbda96fe47ae11` -/
theorem law_92 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_92_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `3b8d828d19a8d525` -/
theorem law_93 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_93_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `8d212303b7fe2f9c` -/
theorem law_94 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_94_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `02c5ef56ecc2d8eb` -/
theorem law_95 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_95_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `3597c861b8e6a2f9` -/
theorem law_96 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_96_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `495cb37bc037454d` -/
theorem law_97 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_97_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `9ad0bff3039149f7` -/
theorem law_98 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_98_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `b04aa0b3b36db8ae` -/
theorem law_99 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_99_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `d48038d9b6eb2521` -/
theorem law_100 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_100_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `16d2cf072263a2c9` -/
theorem law_101 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_101_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `020b959310e3852f` -/
theorem law_102 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_102_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `dc0a45acb491b857` -/
theorem law_103 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_103_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `536e6736efc3d07b` -/
theorem law_104 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_104_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `b68ad414224da21e` -/
theorem law_105 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_105_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `328556d0e07b6e41` -/
theorem law_106 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_106_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `ad288f5b09b61582` -/
theorem law_107 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_107_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `d417129ee0bb0ea4` -/
theorem law_108 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_108_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: real line · sha256: `07f4ea59f99a363a` -/
theorem law_109 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  have hexp := EML.Laws.law_109_exp env hl hr
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp
  trans (0 : ℝ)
  · eml_im_zero
  · symm; eml_im_zero

end EML.CrackedLaws

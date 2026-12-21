import EML.Laws

/-! Exp 38: Machine-verified laws discovered during the 2-hour RTX 4090 push (Part01).
Every theorem passed Pass-1 Lean compilation and Pass-2 standard-axiom audit with zero gaps. -/

set_option maxRecDepth 10000
set_option maxHeartbeats 150000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.RunPod2HLaws

open EML EML.Laws

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `68693e4d76a495f2` -/
theorem runpod2h_law_55 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `7a534ec2039c56c5` -/
theorem runpod2h_law_56 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `ebc66711f6d840e1` -/
theorem runpod2h_law_57 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `e585e4fc89052e03` -/
theorem runpod2h_law_63 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0))) (Tree.var 1)) Tree.one)) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0))) (Tree.var 1)) Tree.one)) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `005275769c7df8f9` -/
theorem runpod2h_law_64 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `d9d99e19fbeaacbc` -/
theorem runpod2h_law_65 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `db5e18227ca62910` -/
theorem runpod2h_law_67 (env : Env)
    (g0 : (0 < (env 0).re ∨ (env 0).im ≠ 0))
    (g1 : (env 0).re ≠ 0)
    (g2 : (0 < (env 1).re ∨ (env 1).im ≠ 0))
    (g3 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `8f05277c3f320810` -/
theorem runpod2h_law_69 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2.2, div_eq_div_iff hl.2 hr.2.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `1d381400ed5a1b94` -/
theorem runpod2h_law_71 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `78ee4a40956c76f3` -/
theorem runpod2h_law_74 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `2c4a250753509d81` -/
theorem runpod2h_law_75 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `jumping_fast` · domain: off the imaginary axis · sha256: `52c821f0d38546b9` -/
theorem runpod2h_law_77 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  first
  | (apply eml_gadget_right_comm <;> tauto)
  | (apply eml_gadget_base_swap <;> tauto)
  | (simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_gadget_right_comm,
       eml_gadget_base_swap, EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [eml_exp_log_gadget, exp_eml_log_gadget, EML.eml, Complex.log_one,
       sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `518c9f5aa35435c2` -/
theorem runpod2h_law_78 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `ea7cb9939103e84d` -/
theorem runpod2h_law_79 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `387a504f4320e891` -/
theorem runpod2h_law_80 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `72fe8074fef126b9` -/
theorem runpod2h_law_81 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `266cae572d27a42b` -/
theorem runpod2h_law_83 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `3aeb1c5e0743d888` -/
theorem runpod2h_law_84 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `ecbb6839e7281593` -/
theorem runpod2h_law_85 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) Tree.one)) Tree.one)).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) Tree.one)) Tree.one)).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) Tree.one)) Tree.one)).eval env = ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) Tree.one)) Tree.one)).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `8ac4bc384e60aa05` -/
theorem runpod2h_law_88 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `d8f8393d4eb0545a` -/
theorem runpod2h_law_90 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.var 0) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `74f24b6b2dbf6b34` -/
theorem runpod2h_law_91 (env : Env)
    (g0 : ((env 0).re < 0 ∨ (env 0).im ≠ 0))
    (g1 : (env 0).re ≠ 0)
    (g2 : ((env 1).re < 0 ∨ (env 1).im ≠ 0))
    (g3 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `b3bc3068f195f87b` -/
theorem runpod2h_law_94 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `39ea7e5f951d2331` -/
theorem runpod2h_law_95 (env : Env)
    (g0 : ((env 0).re < 0 ∨ (env 0).im ≠ 0))
    (g1 : (env 0).re ≠ 0)
    (g2 : ((env 1).re < 0 ∨ (env 1).im ≠ 0))
    (g3 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `1861e50d900ad87a` -/
theorem runpod2h_law_97 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `0d8f827b8962da78` -/
theorem runpod2h_law_99 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `81c558845dc002c1` -/
theorem runpod2h_law_100 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `0d10ac939471afff` -/
theorem runpod2h_law_101 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `f4015d16a315870d` -/
theorem runpod2h_law_109 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `82002477b62ef11f` -/
theorem runpod2h_law_110 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

end EML.RunPod2HLaws

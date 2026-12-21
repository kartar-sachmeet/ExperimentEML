import EML.Laws

/-! Exp 38: Machine-verified laws discovered during the 2-hour RTX 4090 push (Part00).
Every theorem passed Pass-1 Lean compilation and Pass-2 standard-axiom audit with zero gaps. -/

set_option maxRecDepth 10000
set_option maxHeartbeats 150000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.RunPod2HLaws

open EML EML.Laws

/-- Strategy: `jumping_fast` · domain: off the imaginary axis · sha256: `d79930c300056652` -/
theorem runpod2h_law_0 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 1))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 1))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  first
  | (apply eml_gadget_right_comm <;> tauto)
  | (apply eml_gadget_base_swap <;> tauto)
  | (simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_gadget_right_comm,
       eml_gadget_base_swap, EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [eml_exp_log_gadget, exp_eml_log_gadget, EML.eml, Complex.log_one,
       sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `ceea740dd1acae40` -/
theorem runpod2h_law_2 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))))).eval env = ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `34977ce91910b83d` -/
theorem runpod2h_law_3 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `973f693f98deddc9` -/
theorem runpod2h_law_4 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1))))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1))))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1))))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1))))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `jumping_fast` · domain: off the imaginary axis · sha256: `284b06c5e954b2d6` -/
theorem runpod2h_law_5 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)))) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  first
  | (apply eml_gadget_right_comm <;> tauto)
  | (apply eml_gadget_base_swap <;> tauto)
  | (simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_gadget_right_comm,
       eml_gadget_base_swap, EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [eml_exp_log_gadget, exp_eml_log_gadget, EML.eml, Complex.log_one,
       sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `16fa5df28cb91e1e` -/
theorem runpod2h_law_8 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `c3880c6817094edf` -/
theorem runpod2h_law_10 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1))))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1))))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1))))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1))))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `e23c848237f08dd3` -/
theorem runpod2h_law_11 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0)))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `e22d568b56ec9c08` -/
theorem runpod2h_law_12 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))))).Defined env)
    (hr : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))))).eval env = ((Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `581b1bb4bbd21697` -/
theorem runpod2h_law_14 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `96d1e5d333aaa61c` -/
theorem runpod2h_law_15 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `e309cb78bbc8ab98` -/
theorem runpod2h_law_16 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml Tree.one Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2.2, exp_eml_eq_div _ _ hr.2.2, div_eq_div_iff hl.2.2 hr.2.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `05293369913947aa` -/
theorem runpod2h_law_17 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `e61fcc81e07a90d4` -/
theorem runpod2h_law_18 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `a226f7433a519c4a` -/
theorem runpod2h_law_19 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `5bd0c5afffb74e0f` -/
theorem runpod2h_law_21 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2.2, exp_eml_eq_div _ _ hr.2.2, div_eq_div_iff hl.2.2 hr.2.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `692977167a4c80c5` -/
theorem runpod2h_law_23 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `796d228c63b4b9df` -/
theorem runpod2h_law_24 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `8f8c2fbc2d6cce7c` -/
theorem runpod2h_law_25 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `ce8200c2530d9c4b` -/
theorem runpod2h_law_26 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `7f415d55309c4a63` -/
theorem runpod2h_law_27 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `b20b750644cffe8c` -/
theorem runpod2h_law_28 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `zero_winding_exp_lift` · domain: real line · sha256: `c361a45cd5be015a` -/
theorem runpod2h_law_29 (env : Env)
    (g0 : (env 0).im = 0)
    (g1 : (env 1).im = 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) Tree.one))).eval env = ((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  apply eml_eq_of_exp_eq_of_exp_im_eq
  · first
    | (rw [exp_eml_eq_div _ _ hl.2.2, exp_eml_eq_div _ _ hr.2, div_eq_div_iff hl.2.2 hr.2];       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];       field_simp [Complex.exp_ne_zero, *]; try ring1; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)
    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)
  · trans (0 : ℝ)
    · eml_im_zero
    · symm; eml_im_zero

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `dbbfdacc37c49bf0` -/
theorem runpod2h_law_35 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `a78264e870628b29` -/
theorem runpod2h_law_36 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `jumping_fast` · domain: off the imaginary axis · sha256: `81eccca08156f4c3` -/
theorem runpod2h_law_38 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml Tree.one Tree.one)))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml Tree.one Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml Tree.one Tree.one)))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.var 0)))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml Tree.one Tree.one)))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  first
  | (apply eml_gadget_right_comm <;> tauto)
  | (apply eml_gadget_base_swap <;> tauto)
  | (simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_gadget_right_comm,
       eml_gadget_base_swap, EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [eml_exp_log_gadget, exp_eml_log_gadget, EML.eml, Complex.log_one,
       sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `6045401d5af38764` -/
theorem runpod2h_law_44 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `f0cc09b52b3a6426` -/
theorem runpod2h_law_45 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.var 1)) Tree.one)) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.var 1)) Tree.one)) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `80aa451a2bda8414` -/
theorem runpod2h_law_46 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 0))) (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 0))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 0))) (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 0))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `fbc7a162e4f9dbc0` -/
theorem runpod2h_law_47 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

end EML.RunPod2HLaws

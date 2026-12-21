import EML.Laws

/-! Exp 38: Machine-verified laws discovered during the 2-hour RTX 4090 push (Part03).
Every theorem passed Pass-1 Lean compilation and Pass-2 standard-axiom audit with zero gaps. -/

set_option maxRecDepth 10000
set_option maxHeartbeats 150000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.RunPod2HLaws

open EML EML.Laws

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `907f71ece052a7df` -/
theorem runpod2h_law_197 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 0) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - (env 0)) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `f2c389d4fb153257` -/
theorem runpod2h_law_200 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0)))) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0)))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0)))) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0)))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `8cd69b47cc548440` -/
theorem runpod2h_law_201 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `c4b5af9ff8f3394a` -/
theorem runpod2h_law_203 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `jumping_fast` · domain: off the imaginary axis · sha256: `98b1460e2698926c` -/
theorem runpod2h_law_219 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  first
  | (apply eml_gadget_right_comm <;> tauto)
  | (apply eml_gadget_base_swap <;> tauto)
  | (simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_gadget_right_comm,
       eml_gadget_base_swap, EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [eml_exp_log_gadget, exp_eml_log_gadget, EML.eml, Complex.log_one,
       sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `b768ff0d61986dc6` -/
theorem runpod2h_law_222 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `b05e464905e8ffc3` -/
theorem runpod2h_law_223 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `7526a4a848a4bbda` -/
theorem runpod2h_law_225 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `0814ad96d34bf10a` -/
theorem runpod2h_law_227 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 0)) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `11ba46c2e0140f2c` -/
theorem runpod2h_law_229 (env : Env)
    (g0 : ((env 0).re < 0 ∨ (env 0).im ≠ 0))
    (g1 : (env 0).re ≠ 0)
    (g2 : ((env 1).re < 0 ∨ (env 1).im ≠ 0))
    (g3 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one)) Tree.one)) Tree.one)).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one)) Tree.one)) Tree.one)).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one)) Tree.one)) Tree.one)).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) Tree.one)) Tree.one)) Tree.one)).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `0a646f84977381b5` -/
theorem runpod2h_law_231 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `bcbb8365ff5076d9` -/
theorem runpod2h_law_232 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `be6abd7cfbff9034` -/
theorem runpod2h_law_233 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 1))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `0b454d53b3ac7e8a` -/
theorem runpod2h_law_234 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `9c55451cacbde6ac` -/
theorem runpod2h_law_235 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `0d87cbc844966be3` -/
theorem runpod2h_law_236 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 0))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 1))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `ad5a1bff9490e124` -/
theorem runpod2h_law_237 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 1)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `b1e3becaad32db0a` -/
theorem runpod2h_law_242 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `5a643bbb79d34779` -/
theorem runpod2h_law_249 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - (env 1)) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `7e31dba2e07d206d` -/
theorem runpod2h_law_250 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `6fd2d3157b5bf0eb` -/
theorem runpod2h_law_251 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 1)) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `e70297de2b7483d9` -/
theorem runpod2h_law_252 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `f561fb5e22a2dc0e` -/
theorem runpod2h_law_253 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (env 1) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (env 1) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `12cec0beed1c19f7` -/
theorem runpod2h_law_255 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `e73b495d7d43c1cb` -/
theorem runpod2h_law_261 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `30bd1202dccb3e0f` -/
theorem runpod2h_law_263 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 0)) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `236a7d6c6b5d77aa` -/
theorem runpod2h_law_264 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `c87c36bf5e227d86` -/
theorem runpod2h_law_267 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `2f0930726b501d41` -/
theorem runpod2h_law_268 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 1)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `4a76bd7eb678f9fc` -/
theorem runpod2h_law_276 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

end EML.RunPod2HLaws

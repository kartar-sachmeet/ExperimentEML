import EML.Laws

/-! Exp 35: Machine-verified laws discovered during the overnight Radeon gfx1012 sweep (Part04).
Every theorem passed Pass-1 Lean compilation and Pass-2 standard-axiom audit with zero gaps. -/

set_option maxRecDepth 10000
set_option maxHeartbeats 150000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.OvernightLaws

open EML EML.Laws

/-- Strategy: `lemma_guided_rw` · domain: all complex (off zero log arguments) · sha256: `ade86433355623ec` -/
theorem overnight_law_126 (env : Env)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: all complex (off zero log arguments) · sha256: `c3c479b7dd7fdf46` -/
theorem overnight_law_127 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `7691b7d57417f9d3` -/
theorem overnight_law_128 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.var 1))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.var 1))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (1) - Complex.log (env 1)) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (Complex.exp (Complex.exp (1) - Complex.log (env 1)) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `lemma_guided_rw` · domain: all complex (off zero log arguments) · sha256: `abc23b5d7f68fb85` -/
theorem overnight_law_129 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `8a994d0aa93d9227` -/
theorem overnight_law_130 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)) Tree.one)).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)) Tree.one)).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)) Tree.one)).eval env = ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)) Tree.one)).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml Tree.one Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml Tree.one Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml Tree.one Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (Complex.exp (1) - (1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (1) - Complex.log (Complex.exp (1) - (1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - Complex.log (env 1)) - Complex.log (Complex.exp (1) - (1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - (Complex.exp (Complex.exp (1) - Complex.log (env 1)) - Complex.log (Complex.exp (1) - (1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `c640d46d938a6ef7` -/
theorem overnight_law_131 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 1))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.var 1))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.var 1))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 0)) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - Complex.log (env 0)) - Complex.log (Complex.exp (1) - Complex.log (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (Complex.exp (1) - Complex.log (env 0)) - Complex.log (Complex.exp (1) - Complex.log (Complex.exp (1) - Complex.log (env 1))))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (Complex.exp (1) - Complex.log (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (env 1) - Complex.log (Complex.exp (1) - Complex.log (Complex.exp (1) - Complex.log (env 1))))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `lemma_guided_rw` · domain: all complex (off zero log arguments) · sha256: `ecc5364f416397c0` -/
theorem overnight_law_132 (env : Env)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)) Tree.one)) Tree.one)).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)) Tree.one)) Tree.one)).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)) Tree.one)) Tree.one)).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)) Tree.one)) Tree.one)).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `5589fd2c9e05ee44` -/
theorem overnight_law_133 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `lemma_guided_rw` · domain: all complex (off zero log arguments) · sha256: `5ccb1d251ffe0a77` -/
theorem overnight_law_134 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: all complex (off zero log arguments) · sha256: `3122dca3081a53a1` -/
theorem overnight_law_135 (env : Env)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) (Tree.var 1)))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) (Tree.var 1)))) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `d6597876c37ff752` -/
theorem overnight_law_136 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 1) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) Tree.one))) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 0) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - (env 1)) - Complex.log (Complex.exp (env 1) - (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (Complex.exp (env 1) - (env 1)) - Complex.log (Complex.exp (env 1) - (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (Complex.exp (env 1) - (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (env 0) - Complex.log (Complex.exp (env 1) - (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `lemma_guided_rw` · domain: all complex (off zero log arguments) · sha256: `a91761c2a9fba6a4` -/
theorem overnight_law_137 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: all complex (off zero log arguments) · sha256: `5b26feda27f3ee17` -/
theorem overnight_law_138 (env : Env)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml Tree.one (Tree.var 1))))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `jumping_fast` · domain: all complex (off zero log arguments) · sha256: `03380b9cb34b2c2b` -/
theorem overnight_law_139 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  first
  | (apply eml_gadget_right_comm <;> tauto)
  | (apply eml_gadget_base_swap <;> tauto)
  | (simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_gadget_right_comm,
       eml_gadget_base_swap, EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [eml_exp_log_gadget, exp_eml_log_gadget, EML.eml, Complex.log_one,
       sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: all complex (off zero log arguments) · sha256: `38ff62315489eae9` -/
theorem overnight_law_140 (env : Env)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.var 0))))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `375419d074692076` -/
theorem overnight_law_141 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := env 0) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - (env 0)) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `7ef2e453c3b17609` -/
theorem overnight_law_142 (env : Env)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)) Tree.one)).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one Tree.one)) Tree.one)) (Tree.eml Tree.one Tree.one))) Tree.one)).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)) Tree.one)).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one Tree.one)) Tree.one)) (Tree.eml Tree.one Tree.one))) Tree.one)).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml Tree.one Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml Tree.one Tree.one))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml Tree.one Tree.one))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0)))) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one Tree.one)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one Tree.one)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one Tree.one)) Tree.one)) (Tree.eml Tree.one Tree.one))).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one Tree.one)) Tree.one)) (Tree.eml Tree.one Tree.one))).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - Complex.log (Complex.exp (env 0) - Complex.log (Complex.exp (env 1) - Complex.log (env 0)))) - Complex.log (Complex.exp (1) - (1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (Complex.exp (1) - Complex.log (Complex.exp (env 0) - Complex.log (Complex.exp (env 1) - Complex.log (env 0)))) - Complex.log (Complex.exp (1) - (1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (1)) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `016c94981ea76110` -/
theorem overnight_law_143 (env : Env)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)) Tree.one)).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one Tree.one)) Tree.one)) (Tree.eml Tree.one Tree.one))) Tree.one)).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)) Tree.one)).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one Tree.one)) Tree.one)) (Tree.eml Tree.one Tree.one))) Tree.one)).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml Tree.one Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml Tree.one Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml Tree.one Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)) (Tree.eml Tree.one (Tree.eml Tree.one Tree.one))) Tree.one)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one Tree.one)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one Tree.one)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one Tree.one)) Tree.one)) (Tree.eml Tree.one Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one Tree.one)) Tree.one)) (Tree.eml Tree.one Tree.one))).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1))) - Complex.log (Complex.exp (1) - (1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (Complex.exp (1) - (Complex.exp (1))) - Complex.log (Complex.exp (1) - (1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (1)) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `ee488a0a84c01d23` -/
theorem overnight_law_144 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 1))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 1))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 1))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 1))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 1))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 1))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 1))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `95571890eeb3d43d` -/
theorem overnight_law_145 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 1))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 1))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 1))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 1))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - (Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (env 1))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 1))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `03b2056065c1601b` -/
theorem overnight_law_146 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 0) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - (env 0)) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `770c2b3f782f96f6` -/
theorem overnight_law_147 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - (env 1)) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `4b0e67c26c1eaf78` -/
theorem overnight_law_148 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.var 0))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.var 0))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `12a81f6a2898691a` -/
theorem overnight_law_149 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.var 1))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.var 1))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.var 1)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (1) - Complex.log (env 1)) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (1) - Complex.log (env 1)) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `f45ba712ca19f78b` -/
theorem overnight_law_150 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (1) - (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0))) - (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0))) - (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `847a99dbe969ca1c` -/
theorem overnight_law_151 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `b9b92aa645e32c56` -/
theorem overnight_law_152 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - Complex.log (Complex.exp (env 1) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `9d41c3a0ed89bf2e` -/
theorem overnight_law_153 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `077ed16e964a2c94` -/
theorem overnight_law_154 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `78e49904fb2a3a92` -/
theorem overnight_law_155 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

end EML.OvernightLaws

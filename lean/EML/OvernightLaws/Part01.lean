import EML.Laws

/-! Exp 35: Machine-verified laws discovered during the overnight Radeon gfx1012 sweep (Part01).
Every theorem passed Pass-1 Lean compilation and Pass-2 standard-axiom audit with zero gaps. -/

set_option maxRecDepth 10000
set_option maxHeartbeats 150000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.OvernightLaws

open EML EML.Laws

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `0dd7e7dac8c13c15` -/
theorem overnight_law_31 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - (Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `cf490010dedb5389` -/
theorem overnight_law_32 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) Tree.one)) Tree.one)).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) Tree.one)) Tree.one)).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) Tree.one)) Tree.one)).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) Tree.one)) Tree.one)).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - (Complex.exp (1) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `e3298df4c25489e9` -/
theorem overnight_law_33 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env := by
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
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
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

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `e987cb75c57857e4` -/
theorem overnight_law_34 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `eb9e215d54a810e8` -/
theorem overnight_law_35 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))))).eval env = ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.var 1))).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.var 1))).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1)))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1)))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.var 0))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 1))) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (Complex.exp (env 1) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (env 0) - Complex.log (Complex.exp (env 1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (Complex.exp (Complex.exp (env 0) - Complex.log (Complex.exp (env 1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `dda03f6e1ef26d44` -/
theorem overnight_law_36 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (1) - (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `1b7dc1f5e5e43d09` -/
theorem overnight_law_37 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `c5c3258531b6d3fb` -/
theorem overnight_law_38 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 0) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - (Complex.exp (1) - (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `0fc5151f45178ce9` -/
theorem overnight_law_39 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `b5e1def9ada0accd` -/
theorem overnight_law_40 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 0) (Tree.var 1)))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `b3fb163bf452524c` -/
theorem overnight_law_41 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 0) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `ff1278447df2d8bd` -/
theorem overnight_law_42 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `93844155ba546bf2` -/
theorem overnight_law_43 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 0) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `b04c38999496b8a6` -/
theorem overnight_law_44 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (1) - (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `4a2c1532ae13608a` -/
theorem overnight_law_45 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `60778adaa202e798` -/
theorem overnight_law_46 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (Complex.exp (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `7713095a8b16ce0f` -/
theorem overnight_law_47 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - (Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `a9aa57b86c252fc4` -/
theorem overnight_law_48 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))) Tree.one)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))) Tree.one)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))) Tree.one)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))) Tree.one)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (Complex.exp (env 1) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (1) - Complex.log (Complex.exp (env 1) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (env 1) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (env 1) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `7d3c2d16bddb79b8` -/
theorem overnight_law_49 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `648c8f0b31c27e14` -/
theorem overnight_law_50 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one Tree.one) Tree.one)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one) Tree.one)) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) Tree.one) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - (Complex.exp (1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `5947d7f7252962c8` -/
theorem overnight_law_52 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (1) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 0))) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 0))) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `b3491084c21e2fdd` -/
theorem overnight_law_53 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - (env 1)) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `6fff2f466da8c940` -/
theorem overnight_law_54 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (env 0)) - Complex.log (Complex.exp (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `cc86e0d7410eeb63` -/
theorem overnight_law_55 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - (Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `5968fb8b1be659bd` -/
theorem overnight_law_56 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b9 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c9 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - (Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: all complex (off zero log arguments) · sha256: `4690ff30a55aa473` -/
theorem overnight_law_57 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `jumping_fast` · domain: all complex (off zero log arguments) · sha256: `0f88fda2087542ac` -/
theorem overnight_law_58 (env : Env)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0))))) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0))))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0))))) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.var 1) (Tree.var 0))))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  first
  | (apply eml_gadget_right_comm <;> tauto)
  | (apply eml_gadget_base_swap <;> tauto)
  | (simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_gadget_right_comm,
       eml_gadget_base_swap, EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [eml_exp_log_gadget, exp_eml_log_gadget, EML.eml, Complex.log_one,
       sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `jumping_fast` · domain: all complex (off zero log arguments) · sha256: `dbaa3caf153edeb7` -/
theorem overnight_law_59 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.var 0))) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 0) (Tree.var 1))) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  first
  | (apply eml_gadget_right_comm <;> tauto)
  | (apply eml_gadget_base_swap <;> tauto)
  | (simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_gadget_right_comm,
       eml_gadget_base_swap, EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [eml_exp_log_gadget, exp_eml_log_gadget, EML.eml, Complex.log_one,
       sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: all complex (off zero log arguments) · sha256: `e370be063cef60f1` -/
theorem overnight_law_60 (env : Env)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1)) Tree.one)) Tree.one)) (Tree.var 1))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `lemma_guided_rw` · domain: all complex (off zero log arguments) · sha256: `ff640155f7613476` -/
theorem overnight_law_61 (env : Env)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0))) Tree.one)) (Tree.eml Tree.one (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 0))) Tree.one)) (Tree.eml Tree.one (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.var 0)))) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

end EML.OvernightLaws

import EML.Laws

/-! Exp 38: Machine-verified laws discovered during the 2-hour RTX 4090 push (Part04).
Every theorem passed Pass-1 Lean compilation and Pass-2 standard-axiom audit with zero gaps. -/

set_option maxRecDepth 10000
set_option maxHeartbeats 150000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.RunPod2HLaws

open EML EML.Laws

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `a4726be4422da1a6` -/
theorem runpod2h_law_277 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.var 1))).eval env := by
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
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `f91ef49a6133ef4a` -/
theorem runpod2h_law_278 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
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
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `0e9afae40600b3d5` -/
theorem runpod2h_law_279 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 1))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (env 0)) - (Complex.exp (Complex.exp (env 0)) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (Complex.exp (env 0)) - (Complex.exp (Complex.exp (env 0)) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `499a3b078a6e3c1b` -/
theorem runpod2h_law_280 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (env 1) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `0c0bea11e197e03f` -/
theorem runpod2h_law_283 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - (env 1)) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `lemma_guided_rw` · domain: off the imaginary axis · sha256: `c0ae4411349695b6` -/
theorem runpod2h_law_285 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.var 0))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1))))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1)))) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1)))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1))))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.var 0))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1))))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1)))) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1)))) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1))) (Tree.eml Tree.one (Tree.eml (Tree.var 0) (Tree.var 1))))) Tree.one)) (Tree.var 0))).eval env := by
  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢
  try simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_log_exp_im_zero, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]
  first
  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)
  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `eafe12ed34dfc32d` -/
theorem runpod2h_law_291 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `2dc8ff88907d58cb` -/
theorem runpod2h_law_294 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `6a80f305066c7eaa` -/
theorem runpod2h_law_297 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 0)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 0)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `79149d91b5f34d86` -/
theorem runpod2h_law_298 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 0) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - (env 0)) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `eb49c77920586e61` -/
theorem runpod2h_law_305 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.var 0))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `0bf8f9cb506b619f` -/
theorem runpod2h_law_310 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.var 0))).eval env := by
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
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `9f76dd30abb48fe2` -/
theorem runpod2h_law_313 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `771517923857a229` -/
theorem runpod2h_law_315 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 1)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `33aa2efd161853a7` -/
theorem runpod2h_law_319 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env := by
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
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 0)) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `a9ced42c40c021b6` -/
theorem runpod2h_law_320 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `3c5311da55179027` -/
theorem runpod2h_law_325 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `cd2846ba04ac41c5` -/
theorem runpod2h_law_327 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `67480a0af1feb554` -/
theorem runpod2h_law_328 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 0))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 0))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 0))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 0))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 1)) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (Complex.exp (env 1) - Complex.log (env 1)) - (Complex.exp (Complex.exp (env 1) - Complex.log (env 1)) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `0925d8b44b07789b` -/
theorem runpod2h_law_330 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 0)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `8696069d176497b6` -/
theorem runpod2h_law_331 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env := by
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
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `87142c7c3824b162` -/
theorem runpod2h_law_332 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env := by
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
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `e37cb04762d2c835` -/
theorem runpod2h_law_337 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `1cbd94e1ea473a2e` -/
theorem runpod2h_law_338 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `99b0f8c0c5f8c155` -/
theorem runpod2h_law_339 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env := by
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
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 0))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `fd765e433775efa7` -/
theorem runpod2h_law_340 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `df654e2e9d9a08dd` -/
theorem runpod2h_law_341 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env := by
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
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 1)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `5b14a3486ca9b055` -/
theorem runpod2h_law_342 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 0)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 1)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `1793219e96d43770` -/
theorem runpod2h_law_343 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env := by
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
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `64797cae2a126212` -/
theorem runpod2h_law_344 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

end EML.RunPod2HLaws

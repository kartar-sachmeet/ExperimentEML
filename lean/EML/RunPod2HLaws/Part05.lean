import EML.Laws

/-! Exp 38: Machine-verified laws discovered during the 2-hour RTX 4090 push (Part05).
Every theorem passed Pass-1 Lean compilation and Pass-2 standard-axiom audit with zero gaps. -/

set_option maxRecDepth 10000
set_option maxHeartbeats 150000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.RunPod2HLaws

open EML EML.Laws

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `0339c3f3c7772139` -/
theorem runpod2h_law_345 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - (env 1)) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `33dc0f70fab52605` -/
theorem runpod2h_law_346 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) Tree.one)) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - (env 1)) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `af78e2e7ee864619` -/
theorem runpod2h_law_347 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env := by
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
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `29ab48e06189fe16` -/
theorem runpod2h_law_348 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env := by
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
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `536dfd16b66374c2` -/
theorem runpod2h_law_349 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env := by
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
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 0)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `279b6dcd8e46f58c` -/
theorem runpod2h_law_350 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `295db9e687770b57` -/
theorem runpod2h_law_351 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 0)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `9ab70a9d6b8e24b0` -/
theorem runpod2h_law_352 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `6ddb4dee737c9a7a` -/
theorem runpod2h_law_354 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `182d3d435afa6634` -/
theorem runpod2h_law_355 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `28e6a2a57eb86d15` -/
theorem runpod2h_law_356 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env := by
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
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `7f9b26fc135e34f2` -/
theorem runpod2h_law_357 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `1458f84a7dfdb390` -/
theorem runpod2h_law_358 (env : Env)
    (g0 : ((env 0).re < 0 ∨ (env 0).im ≠ 0))
    (g1 : (env 0).re ≠ 0)
    (g2 : ((env 1).re < 0 ∨ (env 1).im ≠ 0))
    (g3 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (env 1)) - Complex.log (env 1)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `fca884b11fd27f2d` -/
theorem runpod2h_law_360 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `ee8f402d550771ba` -/
theorem runpod2h_law_361 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `707a54d80e9928f7` -/
theorem runpod2h_law_362 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `20b427d1c671016a` -/
theorem runpod2h_law_364 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 0)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 0))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `3028a6c8f9c01b97` -/
theorem runpod2h_law_365 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env := by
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
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.var 0))) Tree.one)).eval env)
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `5925d7a2f5ee29df` -/
theorem runpod2h_law_366 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `3abd56b217f83ef5` -/
theorem runpod2h_law_367 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 0)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `9cba893465683578` -/
theorem runpod2h_law_368 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 1) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 1) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 0)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `00fc59a784c762a8` -/
theorem runpod2h_law_370 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env := by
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
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1)))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `564be95c1ce22938` -/
theorem runpod2h_law_371 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml (Tree.var 0) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) (Tree.var 1))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `3b35fb22b0181a52` -/
theorem runpod2h_law_372 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 0) Tree.one))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.var 0) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := env 0) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `71e1a980ce24e1fc` -/
theorem runpod2h_law_373 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env = ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0)))) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `a20083730d23620b` -/
theorem runpod2h_law_374 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `b97ffeb016dfe700` -/
theorem runpod2h_law_375 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (env 0) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0) - (Complex.exp (env 0) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `72751f201af5d8c5` -/
theorem runpod2h_law_376 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)) (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) Tree.one) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)) (Tree.var 0))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 0)) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 1))) - Complex.log (env 0))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `9d8b4eaa559ec6ed` -/
theorem runpod2h_law_377 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)))).eval env := by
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
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 1)) Tree.one))).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 1)) Tree.one)) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 1)) (by eml_bound) (by eml_bound)]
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

/-- Strategy: `general_log_exp_cascade` · domain: off the imaginary axis · sha256: `9d7b3147a3f907a0` -/
theorem runpod2h_law_378 (env : Env)
    (g0 : (env 0).re ≠ 0)
    (g1 : (env 1).re ≠ 0)
    (hl : ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 1))).Defined env)
    (hr : ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 1))).Defined env) :
    ((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 1))).eval env = ((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)) (Tree.var 1))).eval env := by
  have b0 := Complex.neg_pi_lt_log_im (((Tree.var 0)).eval env)
  have c0 := Complex.log_im_le_pi (((Tree.var 0)).eval env)
  have b1 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have c1 := Complex.log_im_le_pi (((Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)).eval env)
  have b2 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have c2 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)).eval env)
  have b3 := Complex.neg_pi_lt_log_im (((Tree.var 1)).eval env)
  have c3 := Complex.log_im_le_pi (((Tree.var 1)).eval env)
  have b4 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c4 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b5 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c5 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have b6 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)).eval env)
  have c6 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)).eval env)
  have b7 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have c7 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) (Tree.var 1))).eval env)
  have b8 := Complex.neg_pi_lt_log_im (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  have c8 := Complex.log_im_le_pi (((Tree.eml (Tree.eml (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one (Tree.var 0)) Tree.one)) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.eml (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 1)) (Tree.var 0)) Tree.one)) (Tree.var 1))) Tree.one)).eval env)
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  try rw [Complex.log_exp (x := Complex.exp (1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (env 1) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (Complex.exp (Complex.exp (env 1) - (Complex.exp (env 1) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (env 1) - Complex.log (env 1)) - Complex.log (env 0)) (by eml_bound) (by eml_bound)]
  try rw [Complex.log_exp (x := Complex.exp (Complex.exp (Complex.exp (1) - (Complex.exp (1) - Complex.log (env 0))) - Complex.log (env 1)) - Complex.log (Complex.exp (Complex.exp (Complex.exp (env 1) - Complex.log (env 1)) - (Complex.exp (Complex.exp (env 1) - Complex.log (env 1)) - Complex.log (env 0))) - Complex.log (env 1))) (by eml_bound) (by eml_bound)]
  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)

end EML.RunPod2HLaws

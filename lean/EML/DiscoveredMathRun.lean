import EML.Compact

/-! Generated from numerical collision classes. Each hypothesis specifies a
domain condition for an actual intermediate wire in the two EML circuits. -/
namespace EML.DiscoveredMathRun
open EML EML.Compact EML.Arithmetic
abbrev H (a b : Tree) : Tree := .eml (logTree a) b
private theorem hEval (a b : Tree) (env : Env) (ha : a.eval env ≠ 0) :
    (H a b).eval env = a.eval env - Complex.log (b.eval env) := by
  change Complex.exp ((logTree a).eval env) - Complex.log (b.eval env) = _
  rw [exp_logTree_eval a env ha]
abbrev P (a : Tree) : Tree := .eml a .one
private theorem expLogExp (u : ℂ) :
    Complex.exp (Complex.log (Complex.exp u)) = Complex.exp u :=
  Complex.exp_log (Complex.exp_ne_zero u)
private theorem pEval (a : Tree) (env : Env) :
    (P a).eval env = Complex.exp (a.eval env) := by
  simp [P, Tree.eval, eml]
private theorem gEval (a b : Tree) (env : Env) :
    (Tree.eml a b).eval env = Complex.exp (a.eval env) - Complex.log (b.eval env) := rfl
private theorem sEval (a b : Tree) (env : Env) (ha : a.eval env ≠ 0) :
    (differenceTree a b).eval env = a.eval env - Complex.log (Complex.exp (b.eval env)) := by
  change Complex.exp ((logTree a).eval env) - Complex.log ((P b).eval env) = _
  rw [exp_logTree_eval a env ha, pEval]

theorem three_log_01 (env : Env)
    (_domain : (H (H (Tree.var 0) (Tree.var 2)) (Tree.var 1)).Defined env ∧ (H (H (Tree.var 0) (Tree.var 1)) (Tree.var 2)).Defined env)
    (h0 : ((Tree.var 2).eval env) ≠ 0)
    (h1 : ((Tree.var 0).eval env) ≠ 0)
    (h2 : ((Tree.var 1).eval env) ≠ 0)
    (h3 : ((H (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h4 : ((H (Tree.var 0) (Tree.var 1)).eval env) ≠ 0) :
    (H (H (Tree.var 0) (Tree.var 2)) (Tree.var 1)).eval env = (H (H (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 2).eval env = (env 2) := rfl
  have w2 : (H (Tree.var 0) (Tree.var 2)).eval env = ((env 0) - Complex.log (env 2)) := by
    calc
      _ = _ := hEval (Tree.var 0) (Tree.var 2) env h1
      _ = _ := by rw [w0, w1]
  have w3 : (Tree.var 1).eval env = (env 1) := rfl
  have w4 : (H (H (Tree.var 0) (Tree.var 2)) (Tree.var 1)).eval env = (((env 0) - Complex.log (env 2)) - Complex.log (env 1)) := by
    calc
      _ = _ := hEval (H (Tree.var 0) (Tree.var 2)) (Tree.var 1) env h3
      _ = _ := by rw [w2, w3]
  have w5 : (H (Tree.var 0) (Tree.var 1)).eval env = ((env 0) - Complex.log (env 1)) := by
    calc
      _ = _ := hEval (Tree.var 0) (Tree.var 1) env h1
      _ = _ := by rw [w0, w3]
  have w6 : (H (H (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env = (((env 0) - Complex.log (env 1)) - Complex.log (env 2)) := by
    calc
      _ = _ := hEval (H (Tree.var 0) (Tree.var 1)) (Tree.var 2) env h4
      _ = _ := by rw [w5, w1]
  rw [w4, w6]
  try simp only [w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_log_01

theorem three_log_02 (env : Env)
    (_domain : (addGlobalTree (H (Tree.var 0) (Tree.var 1)) (Tree.var 2)).Defined env ∧ (addGlobalTree (Tree.var 0) (H (Tree.var 2) (Tree.var 1))).Defined env)
    (h0 : ((Tree.var 1).eval env) ≠ 0)
    (h1 : ((Tree.var 0).eval env) ≠ 0)
    (h2 : (H (Tree.var 0) (Tree.var 1)).Defined env)
    (h3 : (Tree.var 2).Defined env)
    (h4 : ((H (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h5 : ((Tree.var 2).eval env) ≠ 0)
    (h6 : ((H (Tree.var 0) (Tree.var 1)).eval env) + ((Tree.var 2).eval env) ≠ 0)
    (h7 : Complex.exp 1 - Complex.log ((H (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h8 : Complex.exp 1 - Complex.log ((Tree.var 2).eval env) ≠ 0)
    (h9 : (Tree.var 0).Defined env)
    (h10 : (H (Tree.var 2) (Tree.var 1)).Defined env)
    (h11 : ((H (Tree.var 2) (Tree.var 1)).eval env) ≠ 0)
    (h12 : ((Tree.var 0).eval env) + ((H (Tree.var 2) (Tree.var 1)).eval env) ≠ 0)
    (h13 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h14 : Complex.exp 1 - Complex.log ((H (Tree.var 2) (Tree.var 1)).eval env) ≠ 0) :
    (addGlobalTree (H (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env = (addGlobalTree (Tree.var 0) (H (Tree.var 2) (Tree.var 1))).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 1).eval env = (env 1) := rfl
  have w2 : (H (Tree.var 0) (Tree.var 1)).eval env = ((env 0) - Complex.log (env 1)) := by
    calc
      _ = _ := hEval (Tree.var 0) (Tree.var 1) env h1
      _ = _ := by rw [w0, w1]
  have w3 : (Tree.var 2).eval env = (env 2) := rfl
  have w4 : (addGlobalTree (H (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env = (((env 0) - Complex.log (env 1)) + (env 2)) := by
    calc
      _ = _ := (addGlobalTree_spec (H (Tree.var 0) (Tree.var 1)) (Tree.var 2) env h2 h3 h4 h5 h6 h7 h8).2
      _ = _ := by rw [w2, w3]
  have w5 : (H (Tree.var 2) (Tree.var 1)).eval env = ((env 2) - Complex.log (env 1)) := by
    calc
      _ = _ := hEval (Tree.var 2) (Tree.var 1) env h5
      _ = _ := by rw [w3, w1]
  have w6 : (addGlobalTree (Tree.var 0) (H (Tree.var 2) (Tree.var 1))).eval env = ((env 0) + ((env 2) - Complex.log (env 1))) := by
    calc
      _ = _ := (addGlobalTree_spec (Tree.var 0) (H (Tree.var 2) (Tree.var 1)) env h9 h10 h1 h11 h12 h13 h14).2
      _ = _ := by rw [w0, w5]
  rw [w4, w6]
  try simp only [w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11 h12 h13 h14
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_log_02

theorem three_log_03 (env : Env)
    (_domain : (H (Tree.eml (Tree.var 0) (Tree.var 2)) (Tree.var 1)).Defined env ∧ (H (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 2)).Defined env)
    (h0 : ((Tree.var 2).eval env) ≠ 0)
    (h1 : ((Tree.var 1).eval env) ≠ 0)
    (h2 : ((Tree.eml (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h3 : ((Tree.eml (Tree.var 0) (Tree.var 1)).eval env) ≠ 0) :
    (H (Tree.eml (Tree.var 0) (Tree.var 2)) (Tree.var 1)).eval env = (H (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 2).eval env = (env 2) := rfl
  have w2 : (Tree.eml (Tree.var 0) (Tree.var 2)).eval env = (Complex.exp (env 0) - Complex.log (env 2)) := by
    calc
      _ = _ := gEval (Tree.var 0) (Tree.var 2) env
      _ = _ := by rw [w0, w1]
  have w3 : (Tree.var 1).eval env = (env 1) := rfl
  have w4 : (H (Tree.eml (Tree.var 0) (Tree.var 2)) (Tree.var 1)).eval env = ((Complex.exp (env 0) - Complex.log (env 2)) - Complex.log (env 1)) := by
    calc
      _ = _ := hEval (Tree.eml (Tree.var 0) (Tree.var 2)) (Tree.var 1) env h2
      _ = _ := by rw [w2, w3]
  have w5 : (Tree.eml (Tree.var 0) (Tree.var 1)).eval env = (Complex.exp (env 0) - Complex.log (env 1)) := by
    calc
      _ = _ := gEval (Tree.var 0) (Tree.var 1) env
      _ = _ := by rw [w0, w3]
  have w6 : (H (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env = ((Complex.exp (env 0) - Complex.log (env 1)) - Complex.log (env 2)) := by
    calc
      _ = _ := hEval (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 2) env h3
      _ = _ := by rw [w5, w1]
  rw [w4, w6]
  try simp only [w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_log_03

theorem three_log_04 (env : Env)
    (_domain : (addGlobalTree (Tree.var 1) (H (Tree.var 0) (Tree.var 2))).Defined env ∧ (addGlobalTree (Tree.var 0) (H (Tree.var 1) (Tree.var 2))).Defined env)
    (h0 : ((Tree.var 2).eval env) ≠ 0)
    (h1 : ((Tree.var 0).eval env) ≠ 0)
    (h2 : (Tree.var 1).Defined env)
    (h3 : (H (Tree.var 0) (Tree.var 2)).Defined env)
    (h4 : ((Tree.var 1).eval env) ≠ 0)
    (h5 : ((H (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h6 : ((Tree.var 1).eval env) + ((H (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h7 : Complex.exp 1 - Complex.log ((Tree.var 1).eval env) ≠ 0)
    (h8 : Complex.exp 1 - Complex.log ((H (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h9 : (Tree.var 0).Defined env)
    (h10 : (H (Tree.var 1) (Tree.var 2)).Defined env)
    (h11 : ((H (Tree.var 1) (Tree.var 2)).eval env) ≠ 0)
    (h12 : ((Tree.var 0).eval env) + ((H (Tree.var 1) (Tree.var 2)).eval env) ≠ 0)
    (h13 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h14 : Complex.exp 1 - Complex.log ((H (Tree.var 1) (Tree.var 2)).eval env) ≠ 0) :
    (addGlobalTree (Tree.var 1) (H (Tree.var 0) (Tree.var 2))).eval env = (addGlobalTree (Tree.var 0) (H (Tree.var 1) (Tree.var 2))).eval env := by
  have w0 : (Tree.var 1).eval env = (env 1) := rfl
  have w1 : (Tree.var 0).eval env = (env 0) := rfl
  have w2 : (Tree.var 2).eval env = (env 2) := rfl
  have w3 : (H (Tree.var 0) (Tree.var 2)).eval env = ((env 0) - Complex.log (env 2)) := by
    calc
      _ = _ := hEval (Tree.var 0) (Tree.var 2) env h1
      _ = _ := by rw [w1, w2]
  have w4 : (addGlobalTree (Tree.var 1) (H (Tree.var 0) (Tree.var 2))).eval env = ((env 1) + ((env 0) - Complex.log (env 2))) := by
    calc
      _ = _ := (addGlobalTree_spec (Tree.var 1) (H (Tree.var 0) (Tree.var 2)) env h2 h3 h4 h5 h6 h7 h8).2
      _ = _ := by rw [w0, w3]
  have w5 : (H (Tree.var 1) (Tree.var 2)).eval env = ((env 1) - Complex.log (env 2)) := by
    calc
      _ = _ := hEval (Tree.var 1) (Tree.var 2) env h4
      _ = _ := by rw [w0, w2]
  have w6 : (addGlobalTree (Tree.var 0) (H (Tree.var 1) (Tree.var 2))).eval env = ((env 0) + ((env 1) - Complex.log (env 2))) := by
    calc
      _ = _ := (addGlobalTree_spec (Tree.var 0) (H (Tree.var 1) (Tree.var 2)) env h9 h10 h1 h11 h12 h13 h14).2
      _ = _ := by rw [w1, w5]
  rw [w4, w6]
  try simp only [w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11 h12 h13 h14
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_log_04

theorem three_variable_01 (env : Env)
    (_domain : (mulTree (divTree (Tree.var 0) (Tree.var 1)) (Tree.var 2)).Defined env ∧ (divTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : ((Tree.var 1).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((Tree.var 1).eval env) ≠ 0)
    (h3 : ((divTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h4 : ((Tree.var 2).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log ((divTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h6 : Complex.exp 1 - Complex.log ((Tree.var 2).eval env) ≠ 0)
    (h7 : ((divTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0)
    (h8 : Complex.exp 1 - Complex.log ((divTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0) :
    (mulTree (divTree (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env = (divTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 1).eval env = (env 1) := rfl
  have w2 : (divTree (Tree.var 0) (Tree.var 1)).eval env = ((env 0) / (env 1)) := by
    calc
      _ = _ := divTree_eval (Tree.var 0) (Tree.var 1) env h0 h1 h2
      _ = _ := by rw [w0, w1]
  have w3 : (Tree.var 2).eval env = (env 2) := rfl
  have w4 : (mulTree (divTree (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env = (((env 0) / (env 1)) * (env 2)) := by
    calc
      _ = _ := mulTree_eval (divTree (Tree.var 0) (Tree.var 1)) (Tree.var 2) env h3 h4 h5
      _ = _ := by rw [w2, w3]
  have w5 : (divTree (Tree.var 1) (Tree.var 2)).eval env = ((env 1) / (env 2)) := by
    calc
      _ = _ := divTree_eval (Tree.var 1) (Tree.var 2) env h1 h4 h6
      _ = _ := by rw [w1, w3]
  have w6 : (divTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).eval env = ((env 0) / ((env 1) / (env 2))) := by
    calc
      _ = _ := divTree_eval (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2)) env h0 h7 h8
      _ = _ := by rw [w0, w5]
  rw [w4, w6]
  try simp only [w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7 h8
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_variable_01

theorem three_variable_02 (env : Env)
    (_domain : (mulTree (divTree (Tree.var 0) (Tree.var 2)) (Tree.var 1)).Defined env ∧ (mulTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : ((Tree.var 2).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((Tree.var 2).eval env) ≠ 0)
    (h3 : ((divTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h4 : ((Tree.var 1).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log ((divTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h6 : ((divTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0)
    (h7 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0) :
    (mulTree (divTree (Tree.var 0) (Tree.var 2)) (Tree.var 1)).eval env = (mulTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 2).eval env = (env 2) := rfl
  have w2 : (divTree (Tree.var 0) (Tree.var 2)).eval env = ((env 0) / (env 2)) := by
    calc
      _ = _ := divTree_eval (Tree.var 0) (Tree.var 2) env h0 h1 h2
      _ = _ := by rw [w0, w1]
  have w3 : (Tree.var 1).eval env = (env 1) := rfl
  have w4 : (mulTree (divTree (Tree.var 0) (Tree.var 2)) (Tree.var 1)).eval env = (((env 0) / (env 2)) * (env 1)) := by
    calc
      _ = _ := mulTree_eval (divTree (Tree.var 0) (Tree.var 2)) (Tree.var 1) env h3 h4 h5
      _ = _ := by rw [w2, w3]
  have w5 : (divTree (Tree.var 1) (Tree.var 2)).eval env = ((env 1) / (env 2)) := by
    calc
      _ = _ := divTree_eval (Tree.var 1) (Tree.var 2) env h4 h1 h2
      _ = _ := by rw [w3, w1]
  have w6 : (mulTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).eval env = ((env 0) * ((env 1) / (env 2))) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2)) env h0 h6 h7
      _ = _ := by rw [w0, w5]
  rw [w4, w6]
  try simp only [w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_variable_02

theorem three_variable_03 (env : Env)
    (_domain : (addGlobalTree (addGlobalTree (Tree.var 0) (Tree.var 2)) (Tree.var 1)).Defined env ∧ (addGlobalTree (Tree.var 0) (addGlobalTree (Tree.var 1) (Tree.var 2))).Defined env)
    (h0 : (Tree.var 0).Defined env)
    (h1 : (Tree.var 2).Defined env)
    (h2 : ((Tree.var 0).eval env) ≠ 0)
    (h3 : ((Tree.var 2).eval env) ≠ 0)
    (h4 : ((Tree.var 0).eval env) + ((Tree.var 2).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h6 : Complex.exp 1 - Complex.log ((Tree.var 2).eval env) ≠ 0)
    (h7 : (addGlobalTree (Tree.var 0) (Tree.var 2)).Defined env)
    (h8 : (Tree.var 1).Defined env)
    (h9 : ((addGlobalTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h10 : ((Tree.var 1).eval env) ≠ 0)
    (h11 : ((addGlobalTree (Tree.var 0) (Tree.var 2)).eval env) + ((Tree.var 1).eval env) ≠ 0)
    (h12 : Complex.exp 1 - Complex.log ((addGlobalTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h13 : Complex.exp 1 - Complex.log ((Tree.var 1).eval env) ≠ 0)
    (h14 : ((Tree.var 1).eval env) + ((Tree.var 2).eval env) ≠ 0)
    (h15 : (addGlobalTree (Tree.var 1) (Tree.var 2)).Defined env)
    (h16 : ((addGlobalTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0)
    (h17 : ((Tree.var 0).eval env) + ((addGlobalTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0)
    (h18 : Complex.exp 1 - Complex.log ((addGlobalTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0) :
    (addGlobalTree (addGlobalTree (Tree.var 0) (Tree.var 2)) (Tree.var 1)).eval env = (addGlobalTree (Tree.var 0) (addGlobalTree (Tree.var 1) (Tree.var 2))).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 2).eval env = (env 2) := rfl
  have w2 : (addGlobalTree (Tree.var 0) (Tree.var 2)).eval env = ((env 0) + (env 2)) := by
    calc
      _ = _ := (addGlobalTree_spec (Tree.var 0) (Tree.var 2) env h0 h1 h2 h3 h4 h5 h6).2
      _ = _ := by rw [w0, w1]
  have w3 : (Tree.var 1).eval env = (env 1) := rfl
  have w4 : (addGlobalTree (addGlobalTree (Tree.var 0) (Tree.var 2)) (Tree.var 1)).eval env = (((env 0) + (env 2)) + (env 1)) := by
    calc
      _ = _ := (addGlobalTree_spec (addGlobalTree (Tree.var 0) (Tree.var 2)) (Tree.var 1) env h7 h8 h9 h10 h11 h12 h13).2
      _ = _ := by rw [w2, w3]
  have w5 : (addGlobalTree (Tree.var 1) (Tree.var 2)).eval env = ((env 1) + (env 2)) := by
    calc
      _ = _ := (addGlobalTree_spec (Tree.var 1) (Tree.var 2) env h8 h1 h10 h3 h14 h13 h6).2
      _ = _ := by rw [w3, w1]
  have w6 : (addGlobalTree (Tree.var 0) (addGlobalTree (Tree.var 1) (Tree.var 2))).eval env = ((env 0) + ((env 1) + (env 2))) := by
    calc
      _ = _ := (addGlobalTree_spec (Tree.var 0) (addGlobalTree (Tree.var 1) (Tree.var 2)) env h0 h15 h2 h16 h17 h5 h18).2
      _ = _ := by rw [w0, w5]
  rw [w4, w6]
  try simp only [w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11 h12 h13 h14 h15 h16 h17 h18
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_variable_03

theorem three_variable_04 (env : Env)
    (_domain : (divTree (mulTree (Tree.var 0) (Tree.var 1)) (Tree.var 2)).Defined env ∧ (mulTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : ((Tree.var 1).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h3 : ((mulTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h4 : ((Tree.var 2).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log ((Tree.var 2).eval env) ≠ 0)
    (h6 : ((divTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0) :
    (divTree (mulTree (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env = (mulTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 1).eval env = (env 1) := rfl
  have w2 : (mulTree (Tree.var 0) (Tree.var 1)).eval env = ((env 0) * (env 1)) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (Tree.var 1) env h0 h1 h2
      _ = _ := by rw [w0, w1]
  have w3 : (Tree.var 2).eval env = (env 2) := rfl
  have w4 : (divTree (mulTree (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env = (((env 0) * (env 1)) / (env 2)) := by
    calc
      _ = _ := divTree_eval (mulTree (Tree.var 0) (Tree.var 1)) (Tree.var 2) env h3 h4 h5
      _ = _ := by rw [w2, w3]
  have w5 : (divTree (Tree.var 1) (Tree.var 2)).eval env = ((env 1) / (env 2)) := by
    calc
      _ = _ := divTree_eval (Tree.var 1) (Tree.var 2) env h1 h4 h5
      _ = _ := by rw [w1, w3]
  have w6 : (mulTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).eval env = ((env 0) * ((env 1) / (env 2))) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2)) env h0 h6 h2
      _ = _ := by rw [w0, w5]
  rw [w4, w6]
  try simp only [w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_variable_04

theorem three_variable_05 (env : Env)
    (_domain : (divTree (divTree (Tree.var 0) (Tree.var 1)) (Tree.var 2)).Defined env ∧ (divTree (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2))).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : ((Tree.var 1).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((Tree.var 1).eval env) ≠ 0)
    (h3 : ((divTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h4 : ((Tree.var 2).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log ((Tree.var 2).eval env) ≠ 0)
    (h6 : ((mulTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0)
    (h7 : Complex.exp 1 - Complex.log ((mulTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0) :
    (divTree (divTree (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env = (divTree (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2))).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 1).eval env = (env 1) := rfl
  have w2 : (divTree (Tree.var 0) (Tree.var 1)).eval env = ((env 0) / (env 1)) := by
    calc
      _ = _ := divTree_eval (Tree.var 0) (Tree.var 1) env h0 h1 h2
      _ = _ := by rw [w0, w1]
  have w3 : (Tree.var 2).eval env = (env 2) := rfl
  have w4 : (divTree (divTree (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env = (((env 0) / (env 1)) / (env 2)) := by
    calc
      _ = _ := divTree_eval (divTree (Tree.var 0) (Tree.var 1)) (Tree.var 2) env h3 h4 h5
      _ = _ := by rw [w2, w3]
  have w5 : (mulTree (Tree.var 1) (Tree.var 2)).eval env = ((env 1) * (env 2)) := by
    calc
      _ = _ := mulTree_eval (Tree.var 1) (Tree.var 2) env h1 h4 h2
      _ = _ := by rw [w1, w3]
  have w6 : (divTree (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2))).eval env = ((env 0) / ((env 1) * (env 2))) := by
    calc
      _ = _ := divTree_eval (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2)) env h0 h6 h7
      _ = _ := by rw [w0, w5]
  rw [w4, w6]
  try simp only [w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_variable_05

theorem three_variable_06 (env : Env)
    (_domain : (reciprocalTree (divTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2)))).Defined env ∧ (divTree (Tree.var 1) (mulTree (Tree.var 0) (Tree.var 2))).Defined env)
    (h0 : ((Tree.var 1).eval env) ≠ 0)
    (h1 : ((Tree.var 2).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((Tree.var 2).eval env) ≠ 0)
    (h3 : ((Tree.var 0).eval env) ≠ 0)
    (h4 : ((divTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log ((divTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0)
    (h6 : ((divTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).eval env) ≠ 0)
    (h7 : Complex.exp 1 - Complex.log ((divTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).eval env) ≠ 0)
    (h8 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h9 : ((mulTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h10 : Complex.exp 1 - Complex.log ((mulTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0) :
    (reciprocalTree (divTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2)))).eval env = (divTree (Tree.var 1) (mulTree (Tree.var 0) (Tree.var 2))).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 1).eval env = (env 1) := rfl
  have w2 : (Tree.var 2).eval env = (env 2) := rfl
  have w3 : (divTree (Tree.var 1) (Tree.var 2)).eval env = ((env 1) / (env 2)) := by
    calc
      _ = _ := divTree_eval (Tree.var 1) (Tree.var 2) env h0 h1 h2
      _ = _ := by rw [w1, w2]
  have w4 : (divTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).eval env = ((env 0) / ((env 1) / (env 2))) := by
    calc
      _ = _ := divTree_eval (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2)) env h3 h4 h5
      _ = _ := by rw [w0, w3]
  have w5 : (reciprocalTree (divTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2)))).eval env = (((env 0) / ((env 1) / (env 2)))⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (divTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))) env h6 h7
      _ = _ := by rw [w4]
  have w6 : (mulTree (Tree.var 0) (Tree.var 2)).eval env = ((env 0) * (env 2)) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (Tree.var 2) env h3 h1 h8
      _ = _ := by rw [w0, w2]
  have w7 : (divTree (Tree.var 1) (mulTree (Tree.var 0) (Tree.var 2))).eval env = ((env 1) / ((env 0) * (env 2))) := by
    calc
      _ = _ := divTree_eval (Tree.var 1) (mulTree (Tree.var 0) (Tree.var 2)) env h0 h9 h10
      _ = _ := by rw [w1, w6]
  rw [w5, w7]
  try simp only [w7, w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_variable_06

theorem three_variable_07 (env : Env)
    (_domain : (reciprocalTree (divTree (Tree.var 2) (mulTree (Tree.var 0) (Tree.var 1)))).Defined env ∧ (mulTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : ((Tree.var 1).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h3 : ((Tree.var 2).eval env) ≠ 0)
    (h4 : ((mulTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log ((mulTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h6 : ((divTree (Tree.var 2) (mulTree (Tree.var 0) (Tree.var 1))).eval env) ≠ 0)
    (h7 : Complex.exp 1 - Complex.log ((divTree (Tree.var 2) (mulTree (Tree.var 0) (Tree.var 1))).eval env) ≠ 0)
    (h8 : Complex.exp 1 - Complex.log ((Tree.var 2).eval env) ≠ 0)
    (h9 : ((divTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0) :
    (reciprocalTree (divTree (Tree.var 2) (mulTree (Tree.var 0) (Tree.var 1)))).eval env = (mulTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).eval env := by
  have w0 : (Tree.var 2).eval env = (env 2) := rfl
  have w1 : (Tree.var 0).eval env = (env 0) := rfl
  have w2 : (Tree.var 1).eval env = (env 1) := rfl
  have w3 : (mulTree (Tree.var 0) (Tree.var 1)).eval env = ((env 0) * (env 1)) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (Tree.var 1) env h0 h1 h2
      _ = _ := by rw [w1, w2]
  have w4 : (divTree (Tree.var 2) (mulTree (Tree.var 0) (Tree.var 1))).eval env = ((env 2) / ((env 0) * (env 1))) := by
    calc
      _ = _ := divTree_eval (Tree.var 2) (mulTree (Tree.var 0) (Tree.var 1)) env h3 h4 h5
      _ = _ := by rw [w0, w3]
  have w5 : (reciprocalTree (divTree (Tree.var 2) (mulTree (Tree.var 0) (Tree.var 1)))).eval env = (((env 2) / ((env 0) * (env 1)))⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (divTree (Tree.var 2) (mulTree (Tree.var 0) (Tree.var 1))) env h6 h7
      _ = _ := by rw [w4]
  have w6 : (divTree (Tree.var 1) (Tree.var 2)).eval env = ((env 1) / (env 2)) := by
    calc
      _ = _ := divTree_eval (Tree.var 1) (Tree.var 2) env h1 h3 h8
      _ = _ := by rw [w2, w0]
  have w7 : (mulTree (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2))).eval env = ((env 0) * ((env 1) / (env 2))) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (divTree (Tree.var 1) (Tree.var 2)) env h0 h9 h2
      _ = _ := by rw [w1, w6]
  rw [w5, w7]
  try simp only [w7, w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7 h8 h9
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_variable_07

theorem three_variable_08 (env : Env)
    (_domain : (divTree (reciprocalTree (Tree.var 1)) (mulTree (Tree.var 0) (Tree.var 2))).Defined env ∧ (reciprocalTree (mulTree (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2)))).Defined env)
    (h0 : ((Tree.var 1).eval env) ≠ 0)
    (h1 : Complex.exp 1 - Complex.log ((Tree.var 1).eval env) ≠ 0)
    (h2 : ((Tree.var 0).eval env) ≠ 0)
    (h3 : ((Tree.var 2).eval env) ≠ 0)
    (h4 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h5 : ((reciprocalTree (Tree.var 1)).eval env) ≠ 0)
    (h6 : ((mulTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h7 : Complex.exp 1 - Complex.log ((mulTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h8 : ((mulTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0)
    (h9 : ((mulTree (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2))).eval env) ≠ 0)
    (h10 : Complex.exp 1 - Complex.log ((mulTree (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2))).eval env) ≠ 0) :
    (divTree (reciprocalTree (Tree.var 1)) (mulTree (Tree.var 0) (Tree.var 2))).eval env = (reciprocalTree (mulTree (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2)))).eval env := by
  have w0 : (Tree.var 1).eval env = (env 1) := rfl
  have w1 : (reciprocalTree (Tree.var 1)).eval env = ((env 1)⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (Tree.var 1) env h0 h1
      _ = _ := by rw [w0]
  have w2 : (Tree.var 0).eval env = (env 0) := rfl
  have w3 : (Tree.var 2).eval env = (env 2) := rfl
  have w4 : (mulTree (Tree.var 0) (Tree.var 2)).eval env = ((env 0) * (env 2)) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (Tree.var 2) env h2 h3 h4
      _ = _ := by rw [w2, w3]
  have w5 : (divTree (reciprocalTree (Tree.var 1)) (mulTree (Tree.var 0) (Tree.var 2))).eval env = (((env 1)⁻¹) / ((env 0) * (env 2))) := by
    calc
      _ = _ := divTree_eval (reciprocalTree (Tree.var 1)) (mulTree (Tree.var 0) (Tree.var 2)) env h5 h6 h7
      _ = _ := by rw [w1, w4]
  have w6 : (mulTree (Tree.var 1) (Tree.var 2)).eval env = ((env 1) * (env 2)) := by
    calc
      _ = _ := mulTree_eval (Tree.var 1) (Tree.var 2) env h0 h3 h1
      _ = _ := by rw [w0, w3]
  have w7 : (mulTree (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2))).eval env = ((env 0) * ((env 1) * (env 2))) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2)) env h2 h8 h4
      _ = _ := by rw [w2, w6]
  have w8 : (reciprocalTree (mulTree (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2)))).eval env = (((env 0) * ((env 1) * (env 2)))⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (mulTree (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2))) env h9 h10
      _ = _ := by rw [w7]
  rw [w5, w8]
  try simp only [w8, w7, w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_variable_08

theorem three_variable_09 (env : Env)
    (_domain : (addGlobalTree (mulTree (Tree.var 0) (Tree.var 1)) (mulTree (Tree.var 0) (Tree.var 2))).Defined env ∧ (mulTree (Tree.var 0) (addGlobalTree (Tree.var 1) (Tree.var 2))).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : ((Tree.var 1).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h3 : ((Tree.var 2).eval env) ≠ 0)
    (h4 : (mulTree (Tree.var 0) (Tree.var 1)).Defined env)
    (h5 : (mulTree (Tree.var 0) (Tree.var 2)).Defined env)
    (h6 : ((mulTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h7 : ((mulTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h8 : ((mulTree (Tree.var 0) (Tree.var 1)).eval env) + ((mulTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h9 : Complex.exp 1 - Complex.log ((mulTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h10 : Complex.exp 1 - Complex.log ((mulTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h11 : (Tree.var 1).Defined env)
    (h12 : (Tree.var 2).Defined env)
    (h13 : ((Tree.var 1).eval env) + ((Tree.var 2).eval env) ≠ 0)
    (h14 : Complex.exp 1 - Complex.log ((Tree.var 1).eval env) ≠ 0)
    (h15 : Complex.exp 1 - Complex.log ((Tree.var 2).eval env) ≠ 0)
    (h16 : ((addGlobalTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0) :
    (addGlobalTree (mulTree (Tree.var 0) (Tree.var 1)) (mulTree (Tree.var 0) (Tree.var 2))).eval env = (mulTree (Tree.var 0) (addGlobalTree (Tree.var 1) (Tree.var 2))).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 1).eval env = (env 1) := rfl
  have w2 : (mulTree (Tree.var 0) (Tree.var 1)).eval env = ((env 0) * (env 1)) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (Tree.var 1) env h0 h1 h2
      _ = _ := by rw [w0, w1]
  have w3 : (Tree.var 2).eval env = (env 2) := rfl
  have w4 : (mulTree (Tree.var 0) (Tree.var 2)).eval env = ((env 0) * (env 2)) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (Tree.var 2) env h0 h3 h2
      _ = _ := by rw [w0, w3]
  have w5 : (addGlobalTree (mulTree (Tree.var 0) (Tree.var 1)) (mulTree (Tree.var 0) (Tree.var 2))).eval env = (((env 0) * (env 1)) + ((env 0) * (env 2))) := by
    calc
      _ = _ := (addGlobalTree_spec (mulTree (Tree.var 0) (Tree.var 1)) (mulTree (Tree.var 0) (Tree.var 2)) env h4 h5 h6 h7 h8 h9 h10).2
      _ = _ := by rw [w2, w4]
  have w6 : (addGlobalTree (Tree.var 1) (Tree.var 2)).eval env = ((env 1) + (env 2)) := by
    calc
      _ = _ := (addGlobalTree_spec (Tree.var 1) (Tree.var 2) env h11 h12 h1 h3 h13 h14 h15).2
      _ = _ := by rw [w1, w3]
  have w7 : (mulTree (Tree.var 0) (addGlobalTree (Tree.var 1) (Tree.var 2))).eval env = ((env 0) * ((env 1) + (env 2))) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (addGlobalTree (Tree.var 1) (Tree.var 2)) env h0 h16 h2
      _ = _ := by rw [w0, w6]
  rw [w5, w7]
  try simp only [w7, w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11 h12 h13 h14 h15 h16
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_variable_09

theorem three_variable_10 (env : Env)
    (_domain : (addGlobalTree (divTree (Tree.var 0) (Tree.var 1)) (divTree (Tree.var 2) (Tree.var 1))).Defined env ∧ (divTree (addGlobalTree (Tree.var 0) (Tree.var 2)) (Tree.var 1)).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : ((Tree.var 1).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((Tree.var 1).eval env) ≠ 0)
    (h3 : ((Tree.var 2).eval env) ≠ 0)
    (h4 : (divTree (Tree.var 0) (Tree.var 1)).Defined env)
    (h5 : (divTree (Tree.var 2) (Tree.var 1)).Defined env)
    (h6 : ((divTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h7 : ((divTree (Tree.var 2) (Tree.var 1)).eval env) ≠ 0)
    (h8 : ((divTree (Tree.var 0) (Tree.var 1)).eval env) + ((divTree (Tree.var 2) (Tree.var 1)).eval env) ≠ 0)
    (h9 : Complex.exp 1 - Complex.log ((divTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h10 : Complex.exp 1 - Complex.log ((divTree (Tree.var 2) (Tree.var 1)).eval env) ≠ 0)
    (h11 : (Tree.var 0).Defined env)
    (h12 : (Tree.var 2).Defined env)
    (h13 : ((Tree.var 0).eval env) + ((Tree.var 2).eval env) ≠ 0)
    (h14 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h15 : Complex.exp 1 - Complex.log ((Tree.var 2).eval env) ≠ 0)
    (h16 : ((addGlobalTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0) :
    (addGlobalTree (divTree (Tree.var 0) (Tree.var 1)) (divTree (Tree.var 2) (Tree.var 1))).eval env = (divTree (addGlobalTree (Tree.var 0) (Tree.var 2)) (Tree.var 1)).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 1).eval env = (env 1) := rfl
  have w2 : (divTree (Tree.var 0) (Tree.var 1)).eval env = ((env 0) / (env 1)) := by
    calc
      _ = _ := divTree_eval (Tree.var 0) (Tree.var 1) env h0 h1 h2
      _ = _ := by rw [w0, w1]
  have w3 : (Tree.var 2).eval env = (env 2) := rfl
  have w4 : (divTree (Tree.var 2) (Tree.var 1)).eval env = ((env 2) / (env 1)) := by
    calc
      _ = _ := divTree_eval (Tree.var 2) (Tree.var 1) env h3 h1 h2
      _ = _ := by rw [w3, w1]
  have w5 : (addGlobalTree (divTree (Tree.var 0) (Tree.var 1)) (divTree (Tree.var 2) (Tree.var 1))).eval env = (((env 0) / (env 1)) + ((env 2) / (env 1))) := by
    calc
      _ = _ := (addGlobalTree_spec (divTree (Tree.var 0) (Tree.var 1)) (divTree (Tree.var 2) (Tree.var 1)) env h4 h5 h6 h7 h8 h9 h10).2
      _ = _ := by rw [w2, w4]
  have w6 : (addGlobalTree (Tree.var 0) (Tree.var 2)).eval env = ((env 0) + (env 2)) := by
    calc
      _ = _ := (addGlobalTree_spec (Tree.var 0) (Tree.var 2) env h11 h12 h0 h3 h13 h14 h15).2
      _ = _ := by rw [w0, w3]
  have w7 : (divTree (addGlobalTree (Tree.var 0) (Tree.var 2)) (Tree.var 1)).eval env = (((env 0) + (env 2)) / (env 1)) := by
    calc
      _ = _ := divTree_eval (addGlobalTree (Tree.var 0) (Tree.var 2)) (Tree.var 1) env h16 h1 h2
      _ = _ := by rw [w6, w1]
  rw [w5, w7]
  try simp only [w7, w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11 h12 h13 h14 h15 h16
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_variable_10

theorem three_variable_11 (env : Env)
    (_domain : (mulTree (divTree (Tree.var 2) (Tree.var 0)) (Tree.var 1)).Defined env ∧ (divTree (Tree.var 1) (divTree (Tree.var 0) (Tree.var 2))).Defined env)
    (h0 : ((Tree.var 2).eval env) ≠ 0)
    (h1 : ((Tree.var 0).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h3 : ((divTree (Tree.var 2) (Tree.var 0)).eval env) ≠ 0)
    (h4 : ((Tree.var 1).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log ((divTree (Tree.var 2) (Tree.var 0)).eval env) ≠ 0)
    (h6 : Complex.exp 1 - Complex.log ((Tree.var 2).eval env) ≠ 0)
    (h7 : ((divTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0)
    (h8 : Complex.exp 1 - Complex.log ((divTree (Tree.var 0) (Tree.var 2)).eval env) ≠ 0) :
    (mulTree (divTree (Tree.var 2) (Tree.var 0)) (Tree.var 1)).eval env = (divTree (Tree.var 1) (divTree (Tree.var 0) (Tree.var 2))).eval env := by
  have w0 : (Tree.var 2).eval env = (env 2) := rfl
  have w1 : (Tree.var 0).eval env = (env 0) := rfl
  have w2 : (divTree (Tree.var 2) (Tree.var 0)).eval env = ((env 2) / (env 0)) := by
    calc
      _ = _ := divTree_eval (Tree.var 2) (Tree.var 0) env h0 h1 h2
      _ = _ := by rw [w0, w1]
  have w3 : (Tree.var 1).eval env = (env 1) := rfl
  have w4 : (mulTree (divTree (Tree.var 2) (Tree.var 0)) (Tree.var 1)).eval env = (((env 2) / (env 0)) * (env 1)) := by
    calc
      _ = _ := mulTree_eval (divTree (Tree.var 2) (Tree.var 0)) (Tree.var 1) env h3 h4 h5
      _ = _ := by rw [w2, w3]
  have w5 : (divTree (Tree.var 0) (Tree.var 2)).eval env = ((env 0) / (env 2)) := by
    calc
      _ = _ := divTree_eval (Tree.var 0) (Tree.var 2) env h1 h0 h6
      _ = _ := by rw [w1, w0]
  have w6 : (divTree (Tree.var 1) (divTree (Tree.var 0) (Tree.var 2))).eval env = ((env 1) / ((env 0) / (env 2))) := by
    calc
      _ = _ := divTree_eval (Tree.var 1) (divTree (Tree.var 0) (Tree.var 2)) env h4 h7 h8
      _ = _ := by rw [w3, w5]
  rw [w4, w6]
  try simp only [w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7 h8
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_variable_11

theorem three_variable_12 (env : Env)
    (_domain : (mulTree (mulTree (Tree.var 0) (Tree.var 1)) (Tree.var 2)).Defined env ∧ (mulTree (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2))).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : ((Tree.var 1).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h3 : ((mulTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h4 : ((Tree.var 2).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log ((mulTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h6 : Complex.exp 1 - Complex.log ((Tree.var 1).eval env) ≠ 0)
    (h7 : ((mulTree (Tree.var 1) (Tree.var 2)).eval env) ≠ 0) :
    (mulTree (mulTree (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env = (mulTree (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2))).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 1).eval env = (env 1) := rfl
  have w2 : (mulTree (Tree.var 0) (Tree.var 1)).eval env = ((env 0) * (env 1)) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (Tree.var 1) env h0 h1 h2
      _ = _ := by rw [w0, w1]
  have w3 : (Tree.var 2).eval env = (env 2) := rfl
  have w4 : (mulTree (mulTree (Tree.var 0) (Tree.var 1)) (Tree.var 2)).eval env = (((env 0) * (env 1)) * (env 2)) := by
    calc
      _ = _ := mulTree_eval (mulTree (Tree.var 0) (Tree.var 1)) (Tree.var 2) env h3 h4 h5
      _ = _ := by rw [w2, w3]
  have w5 : (mulTree (Tree.var 1) (Tree.var 2)).eval env = ((env 1) * (env 2)) := by
    calc
      _ = _ := mulTree_eval (Tree.var 1) (Tree.var 2) env h1 h4 h6
      _ = _ := by rw [w1, w3]
  have w6 : (mulTree (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2))).eval env = ((env 0) * ((env 1) * (env 2))) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (mulTree (Tree.var 1) (Tree.var 2)) env h0 h7 h2
      _ = _ := by rw [w0, w5]
  rw [w4, w6]
  try simp only [w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms three_variable_12

theorem winding_01 (env : Env)
    (_domain : (reciprocalTree (P (differenceTree Tree.one (Tree.var 0)))).Defined env ∧ (P (differenceTree (Tree.var 0) Tree.one)).Defined env)
    (h0 : (Tree.one.eval env) ≠ 0)
    (h1 : ((P (differenceTree Tree.one (Tree.var 0))).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((P (differenceTree Tree.one (Tree.var 0))).eval env) ≠ 0)
    (h3 : ((Tree.var 0).eval env) ≠ 0) :
    (reciprocalTree (P (differenceTree Tree.one (Tree.var 0)))).eval env = (P (differenceTree (Tree.var 0) Tree.one)).eval env := by
  have w0 : Tree.one.eval env = 1 := rfl
  have w1 : (Tree.var 0).eval env = (env 0) := rfl
  have w2 : (differenceTree Tree.one (Tree.var 0)).eval env = (1 - Complex.log (Complex.exp (env 0))) := by
    calc
      _ = _ := sEval Tree.one (Tree.var 0) env h0
      _ = _ := by rw [w0, w1]
  have w3 : (P (differenceTree Tree.one (Tree.var 0))).eval env = (Complex.exp (1 - Complex.log (Complex.exp (env 0)))) := by
    calc
      _ = _ := pEval (differenceTree Tree.one (Tree.var 0)) env
      _ = _ := by rw [w2]
  have w4 : (reciprocalTree (P (differenceTree Tree.one (Tree.var 0)))).eval env = ((Complex.exp (1 - Complex.log (Complex.exp (env 0))))⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (P (differenceTree Tree.one (Tree.var 0))) env h1 h2
      _ = _ := by rw [w3]
  have w5 : (differenceTree (Tree.var 0) Tree.one).eval env = ((env 0) - Complex.log (Complex.exp 1)) := by
    calc
      _ = _ := sEval (Tree.var 0) Tree.one env h3
      _ = _ := by rw [w1, w0]
  have w6 : (P (differenceTree (Tree.var 0) Tree.one)).eval env = (Complex.exp ((env 0) - Complex.log (Complex.exp 1))) := by
    calc
      _ = _ := pEval (differenceTree (Tree.var 0) Tree.one) env
      _ = _ := by rw [w5]
  rw [w4, w6]
  try simp only [w6, w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms winding_01

theorem winding_02 (env : Env)
    (_domain : (P (addGlobalTree (Tree.var 0) (differenceTree (Tree.var 2) (Tree.var 0)))).Defined env ∧ (P (Tree.var 2)).Defined env)
    (h0 : ((Tree.var 2).eval env) ≠ 0)
    (h1 : (Tree.var 0).Defined env)
    (h2 : (differenceTree (Tree.var 2) (Tree.var 0)).Defined env)
    (h3 : ((Tree.var 0).eval env) ≠ 0)
    (h4 : ((differenceTree (Tree.var 2) (Tree.var 0)).eval env) ≠ 0)
    (h5 : ((Tree.var 0).eval env) + ((differenceTree (Tree.var 2) (Tree.var 0)).eval env) ≠ 0)
    (h6 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h7 : Complex.exp 1 - Complex.log ((differenceTree (Tree.var 2) (Tree.var 0)).eval env) ≠ 0) :
    (P (addGlobalTree (Tree.var 0) (differenceTree (Tree.var 2) (Tree.var 0)))).eval env = (P (Tree.var 2)).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 2).eval env = (env 2) := rfl
  have w2 : (differenceTree (Tree.var 2) (Tree.var 0)).eval env = ((env 2) - Complex.log (Complex.exp (env 0))) := by
    calc
      _ = _ := sEval (Tree.var 2) (Tree.var 0) env h0
      _ = _ := by rw [w1, w0]
  have w3 : (addGlobalTree (Tree.var 0) (differenceTree (Tree.var 2) (Tree.var 0))).eval env = ((env 0) + ((env 2) - Complex.log (Complex.exp (env 0)))) := by
    calc
      _ = _ := (addGlobalTree_spec (Tree.var 0) (differenceTree (Tree.var 2) (Tree.var 0)) env h1 h2 h3 h4 h5 h6 h7).2
      _ = _ := by rw [w0, w2]
  have w4 : (P (addGlobalTree (Tree.var 0) (differenceTree (Tree.var 2) (Tree.var 0)))).eval env = (Complex.exp ((env 0) + ((env 2) - Complex.log (Complex.exp (env 0))))) := by
    calc
      _ = _ := pEval (addGlobalTree (Tree.var 0) (differenceTree (Tree.var 2) (Tree.var 0))) env
      _ = _ := by rw [w3]
  have w5 : (P (Tree.var 2)).eval env = (Complex.exp (env 2)) := by
    calc
      _ = _ := pEval (Tree.var 2) env
      _ = _ := by rw [w1]
  rw [w4, w5]
  try simp only [w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6 h7
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms winding_02

theorem winding_03 (env : Env)
    (_domain : (reciprocalTree (divTree (differenceTree (Tree.var 0) (Tree.var 1)) (Tree.var 1))).Defined env ∧ (divTree (Tree.var 1) (differenceTree (Tree.var 0) (Tree.var 1))).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : ((differenceTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0)
    (h2 : ((Tree.var 1).eval env) ≠ 0)
    (h3 : Complex.exp 1 - Complex.log ((Tree.var 1).eval env) ≠ 0)
    (h4 : ((divTree (differenceTree (Tree.var 0) (Tree.var 1)) (Tree.var 1)).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log ((divTree (differenceTree (Tree.var 0) (Tree.var 1)) (Tree.var 1)).eval env) ≠ 0)
    (h6 : Complex.exp 1 - Complex.log ((differenceTree (Tree.var 0) (Tree.var 1)).eval env) ≠ 0) :
    (reciprocalTree (divTree (differenceTree (Tree.var 0) (Tree.var 1)) (Tree.var 1))).eval env = (divTree (Tree.var 1) (differenceTree (Tree.var 0) (Tree.var 1))).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (Tree.var 1).eval env = (env 1) := rfl
  have w2 : (differenceTree (Tree.var 0) (Tree.var 1)).eval env = ((env 0) - Complex.log (Complex.exp (env 1))) := by
    calc
      _ = _ := sEval (Tree.var 0) (Tree.var 1) env h0
      _ = _ := by rw [w0, w1]
  have w3 : (divTree (differenceTree (Tree.var 0) (Tree.var 1)) (Tree.var 1)).eval env = (((env 0) - Complex.log (Complex.exp (env 1))) / (env 1)) := by
    calc
      _ = _ := divTree_eval (differenceTree (Tree.var 0) (Tree.var 1)) (Tree.var 1) env h1 h2 h3
      _ = _ := by rw [w2, w1]
  have w4 : (reciprocalTree (divTree (differenceTree (Tree.var 0) (Tree.var 1)) (Tree.var 1))).eval env = ((((env 0) - Complex.log (Complex.exp (env 1))) / (env 1))⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (divTree (differenceTree (Tree.var 0) (Tree.var 1)) (Tree.var 1)) env h4 h5
      _ = _ := by rw [w3]
  have w5 : (divTree (Tree.var 1) (differenceTree (Tree.var 0) (Tree.var 1))).eval env = ((env 1) / ((env 0) - Complex.log (Complex.exp (env 1)))) := by
    calc
      _ = _ := divTree_eval (Tree.var 1) (differenceTree (Tree.var 0) (Tree.var 1)) env h2 h1 h6
      _ = _ := by rw [w1, w2]
  rw [w4, w5]
  try simp only [w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms winding_03

theorem negated_01 (env : Env)
    (_domain : (reciprocalTree (negGlobalTree (reciprocalTree (Tree.var 0)))).Defined env ∧ (negGlobalTree (Tree.var 0)).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h2 : ((reciprocalTree (Tree.var 0)).eval env) ≠ 0)
    (h3 : ((negGlobalTree (reciprocalTree (Tree.var 0))).eval env) ≠ 0)
    (h4 : Complex.exp 1 - Complex.log ((negGlobalTree (reciprocalTree (Tree.var 0))).eval env) ≠ 0) :
    (reciprocalTree (negGlobalTree (reciprocalTree (Tree.var 0)))).eval env = (negGlobalTree (Tree.var 0)).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (reciprocalTree (Tree.var 0)).eval env = ((env 0)⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (Tree.var 0) env h0 h1
      _ = _ := by rw [w0]
  have w2 : (negGlobalTree (reciprocalTree (Tree.var 0))).eval env = (-((env 0)⁻¹)) := by
    calc
      _ = _ := negGlobalTree_eval (reciprocalTree (Tree.var 0)) env h2
      _ = _ := by rw [w1]
  have w3 : (reciprocalTree (negGlobalTree (reciprocalTree (Tree.var 0)))).eval env = ((-((env 0)⁻¹))⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (negGlobalTree (reciprocalTree (Tree.var 0))) env h3 h4
      _ = _ := by rw [w2]
  have w4 : (negGlobalTree (Tree.var 0)).eval env = (-(env 0)) := by
    calc
      _ = _ := negGlobalTree_eval (Tree.var 0) env h0
      _ = _ := by rw [w0]
  rw [w3, w4]
  try simp only [w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms negated_01

theorem negated_02 (env : Env)
    (_domain : (negGlobalTree (negGlobalTree (Tree.var 0))).Defined env ∧ (Tree.var 0).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : ((negGlobalTree (Tree.var 0)).eval env) ≠ 0) :
    (negGlobalTree (negGlobalTree (Tree.var 0))).eval env = (Tree.var 0).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (negGlobalTree (Tree.var 0)).eval env = (-(env 0)) := by
    calc
      _ = _ := negGlobalTree_eval (Tree.var 0) env h0
      _ = _ := by rw [w0]
  have w2 : (negGlobalTree (negGlobalTree (Tree.var 0))).eval env = (-(-(env 0))) := by
    calc
      _ = _ := negGlobalTree_eval (negGlobalTree (Tree.var 0)) env h1
      _ = _ := by rw [w1]
  rw [w2, w0]
  try simp only [w2, w1, w0] at h0 h1
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms negated_02

theorem negated_03 (env : Env)
    (_domain : (addGlobalTree (negLogTree (Tree.var 0)) (negLogTree (Tree.var 0))).Defined env ∧ (H (negLogTree (Tree.var 0)) (Tree.var 0)).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h2 : (negLogTree (Tree.var 0)).Defined env)
    (h3 : ((negLogTree (Tree.var 0)).eval env) ≠ 0)
    (h4 : ((negLogTree (Tree.var 0)).eval env) + ((negLogTree (Tree.var 0)).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log ((negLogTree (Tree.var 0)).eval env) ≠ 0) :
    (addGlobalTree (negLogTree (Tree.var 0)) (negLogTree (Tree.var 0))).eval env = (H (negLogTree (Tree.var 0)) (Tree.var 0)).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (negLogTree (Tree.var 0)).eval env = (-Complex.log (env 0)) := by
    calc
      _ = _ := negLogTree_eval (Tree.var 0) env h1
      _ = _ := by rw [w0]
  have w2 : (addGlobalTree (negLogTree (Tree.var 0)) (negLogTree (Tree.var 0))).eval env = ((-Complex.log (env 0)) + (-Complex.log (env 0))) := by
    calc
      _ = _ := (addGlobalTree_spec (negLogTree (Tree.var 0)) (negLogTree (Tree.var 0)) env h2 h2 h3 h3 h4 h5 h5).2
      _ = _ := by rw [w1]
  have w3 : (H (negLogTree (Tree.var 0)) (Tree.var 0)).eval env = ((-Complex.log (env 0)) - Complex.log (env 0)) := by
    calc
      _ = _ := hEval (negLogTree (Tree.var 0)) (Tree.var 0) env h3
      _ = _ := by rw [w1, w0]
  rw [w2, w3]
  try simp only [w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms negated_03

theorem negated_04 (env : Env)
    (_domain : (mulTree (negGlobalTree (Tree.var 0)) (negGlobalTree (Tree.var 0))).Defined env ∧ (mulTree (Tree.var 0) (Tree.var 0)).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : ((negGlobalTree (Tree.var 0)).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((negGlobalTree (Tree.var 0)).eval env) ≠ 0)
    (h3 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0) :
    (mulTree (negGlobalTree (Tree.var 0)) (negGlobalTree (Tree.var 0))).eval env = (mulTree (Tree.var 0) (Tree.var 0)).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (negGlobalTree (Tree.var 0)).eval env = (-(env 0)) := by
    calc
      _ = _ := negGlobalTree_eval (Tree.var 0) env h0
      _ = _ := by rw [w0]
  have w2 : (mulTree (negGlobalTree (Tree.var 0)) (negGlobalTree (Tree.var 0))).eval env = ((-(env 0)) * (-(env 0))) := by
    calc
      _ = _ := mulTree_eval (negGlobalTree (Tree.var 0)) (negGlobalTree (Tree.var 0)) env h1 h1 h2
      _ = _ := by rw [w1]
  have w3 : (mulTree (Tree.var 0) (Tree.var 0)).eval env = ((env 0) * (env 0)) := by
    calc
      _ = _ := mulTree_eval (Tree.var 0) (Tree.var 0) env h0 h0 h3
      _ = _ := by rw [w0]
  rw [w2, w3]
  try simp only [w3, w2, w1, w0] at h0 h1 h2 h3
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms negated_04

theorem negated_05 (env : Env)
    (_domain : (reciprocalTree (reciprocalTree (negLogTree (Tree.var 0)))).Defined env ∧ (negLogTree (Tree.var 0)).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h2 : ((negLogTree (Tree.var 0)).eval env) ≠ 0)
    (h3 : Complex.exp 1 - Complex.log ((negLogTree (Tree.var 0)).eval env) ≠ 0)
    (h4 : ((reciprocalTree (negLogTree (Tree.var 0))).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log ((reciprocalTree (negLogTree (Tree.var 0))).eval env) ≠ 0) :
    (reciprocalTree (reciprocalTree (negLogTree (Tree.var 0)))).eval env = (negLogTree (Tree.var 0)).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : (negLogTree (Tree.var 0)).eval env = (-Complex.log (env 0)) := by
    calc
      _ = _ := negLogTree_eval (Tree.var 0) env h1
      _ = _ := by rw [w0]
  have w2 : (reciprocalTree (negLogTree (Tree.var 0))).eval env = ((-Complex.log (env 0))⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (negLogTree (Tree.var 0)) env h2 h3
      _ = _ := by rw [w1]
  have w3 : (reciprocalTree (reciprocalTree (negLogTree (Tree.var 0)))).eval env = (((-Complex.log (env 0))⁻¹)⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (reciprocalTree (negLogTree (Tree.var 0))) env h4 h5
      _ = _ := by rw [w2]
  rw [w3, w1]
  try simp only [w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms negated_05

theorem phase_i_01 (env : Env)
    (_domain : (negGlobalTree (mulTree iCompactTree (Tree.var 0))).Defined env ∧ (divTree (Tree.var 0) iCompactTree).Defined env)
    (h0 : (iCompactTree.eval env) ≠ 0)
    (h1 : ((Tree.var 0).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log (iCompactTree.eval env) ≠ 0)
    (h3 : ((mulTree iCompactTree (Tree.var 0)).eval env) ≠ 0) :
    (negGlobalTree (mulTree iCompactTree (Tree.var 0))).eval env = (divTree (Tree.var 0) iCompactTree).eval env := by
  have w0 : iCompactTree.eval env = Complex.I := (i_thirty_three env).2
  have w1 : (Tree.var 0).eval env = (env 0) := rfl
  have w2 : (mulTree iCompactTree (Tree.var 0)).eval env = (Complex.I * (env 0)) := by
    calc
      _ = _ := mulTree_eval iCompactTree (Tree.var 0) env h0 h1 h2
      _ = _ := by rw [w0, w1]
  have w3 : (negGlobalTree (mulTree iCompactTree (Tree.var 0))).eval env = (-(Complex.I * (env 0))) := by
    calc
      _ = _ := negGlobalTree_eval (mulTree iCompactTree (Tree.var 0)) env h3
      _ = _ := by rw [w2]
  have w4 : (divTree (Tree.var 0) iCompactTree).eval env = ((env 0) / Complex.I) := by
    calc
      _ = _ := divTree_eval (Tree.var 0) iCompactTree env h1 h0 h2
      _ = _ := by rw [w1, w0]
  rw [w3, w4]
  try simp only [w4, w3, w2, w1, w0] at h0 h1 h2 h3
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms phase_i_01

theorem phase_i_02 (env : Env)
    (_domain : (reciprocalTree (divTree iCompactTree (Tree.var 0))).Defined env ∧ (divTree (Tree.var 0) iCompactTree).Defined env)
    (h0 : (iCompactTree.eval env) ≠ 0)
    (h1 : ((Tree.var 0).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h3 : ((divTree iCompactTree (Tree.var 0)).eval env) ≠ 0)
    (h4 : Complex.exp 1 - Complex.log ((divTree iCompactTree (Tree.var 0)).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log (iCompactTree.eval env) ≠ 0) :
    (reciprocalTree (divTree iCompactTree (Tree.var 0))).eval env = (divTree (Tree.var 0) iCompactTree).eval env := by
  have w0 : iCompactTree.eval env = Complex.I := (i_thirty_three env).2
  have w1 : (Tree.var 0).eval env = (env 0) := rfl
  have w2 : (divTree iCompactTree (Tree.var 0)).eval env = (Complex.I / (env 0)) := by
    calc
      _ = _ := divTree_eval iCompactTree (Tree.var 0) env h0 h1 h2
      _ = _ := by rw [w0, w1]
  have w3 : (reciprocalTree (divTree iCompactTree (Tree.var 0))).eval env = ((Complex.I / (env 0))⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (divTree iCompactTree (Tree.var 0)) env h3 h4
      _ = _ := by rw [w2]
  have w4 : (divTree (Tree.var 0) iCompactTree).eval env = ((env 0) / Complex.I) := by
    calc
      _ = _ := divTree_eval (Tree.var 0) iCompactTree env h1 h0 h5
      _ = _ := by rw [w1, w0]
  rw [w3, w4]
  try simp only [w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms phase_i_02

theorem phase_i_03 (env : Env)
    (_domain : (negGlobalTree (divTree iCompactTree (Tree.var 0))).Defined env ∧ (reciprocalTree (mulTree iCompactTree (Tree.var 0))).Defined env)
    (h0 : (iCompactTree.eval env) ≠ 0)
    (h1 : ((Tree.var 0).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h3 : ((divTree iCompactTree (Tree.var 0)).eval env) ≠ 0)
    (h4 : Complex.exp 1 - Complex.log (iCompactTree.eval env) ≠ 0)
    (h5 : ((mulTree iCompactTree (Tree.var 0)).eval env) ≠ 0)
    (h6 : Complex.exp 1 - Complex.log ((mulTree iCompactTree (Tree.var 0)).eval env) ≠ 0) :
    (negGlobalTree (divTree iCompactTree (Tree.var 0))).eval env = (reciprocalTree (mulTree iCompactTree (Tree.var 0))).eval env := by
  have w0 : iCompactTree.eval env = Complex.I := (i_thirty_three env).2
  have w1 : (Tree.var 0).eval env = (env 0) := rfl
  have w2 : (divTree iCompactTree (Tree.var 0)).eval env = (Complex.I / (env 0)) := by
    calc
      _ = _ := divTree_eval iCompactTree (Tree.var 0) env h0 h1 h2
      _ = _ := by rw [w0, w1]
  have w3 : (negGlobalTree (divTree iCompactTree (Tree.var 0))).eval env = (-(Complex.I / (env 0))) := by
    calc
      _ = _ := negGlobalTree_eval (divTree iCompactTree (Tree.var 0)) env h3
      _ = _ := by rw [w2]
  have w4 : (mulTree iCompactTree (Tree.var 0)).eval env = (Complex.I * (env 0)) := by
    calc
      _ = _ := mulTree_eval iCompactTree (Tree.var 0) env h0 h1 h4
      _ = _ := by rw [w0, w1]
  have w5 : (reciprocalTree (mulTree iCompactTree (Tree.var 0))).eval env = ((Complex.I * (env 0))⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (mulTree iCompactTree (Tree.var 0)) env h5 h6
      _ = _ := by rw [w4]
  rw [w3, w5]
  try simp only [w5, w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5 h6
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms phase_i_03

theorem phase_i_04 (env : Env)
    (_domain : (negGlobalTree (divTree (Tree.var 0) iCompactTree)).Defined env ∧ (mulTree iCompactTree (Tree.var 0)).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : (iCompactTree.eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log (iCompactTree.eval env) ≠ 0)
    (h3 : ((divTree (Tree.var 0) iCompactTree).eval env) ≠ 0) :
    (negGlobalTree (divTree (Tree.var 0) iCompactTree)).eval env = (mulTree iCompactTree (Tree.var 0)).eval env := by
  have w0 : (Tree.var 0).eval env = (env 0) := rfl
  have w1 : iCompactTree.eval env = Complex.I := (i_thirty_three env).2
  have w2 : (divTree (Tree.var 0) iCompactTree).eval env = ((env 0) / Complex.I) := by
    calc
      _ = _ := divTree_eval (Tree.var 0) iCompactTree env h0 h1 h2
      _ = _ := by rw [w0, w1]
  have w3 : (negGlobalTree (divTree (Tree.var 0) iCompactTree)).eval env = (-((env 0) / Complex.I)) := by
    calc
      _ = _ := negGlobalTree_eval (divTree (Tree.var 0) iCompactTree) env h3
      _ = _ := by rw [w2]
  have w4 : (mulTree iCompactTree (Tree.var 0)).eval env = (Complex.I * (env 0)) := by
    calc
      _ = _ := mulTree_eval iCompactTree (Tree.var 0) env h1 h0 h2
      _ = _ := by rw [w1, w0]
  rw [w3, w4]
  try simp only [w4, w3, w2, w1, w0] at h0 h1 h2 h3
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms phase_i_04

theorem phase_i_05 (env : Env)
    (_domain : (divTree iCompactTree (reciprocalTree (Tree.var 0))).Defined env ∧ (mulTree iCompactTree (Tree.var 0)).Defined env)
    (h0 : ((Tree.var 0).eval env) ≠ 0)
    (h1 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h2 : (iCompactTree.eval env) ≠ 0)
    (h3 : ((reciprocalTree (Tree.var 0)).eval env) ≠ 0)
    (h4 : Complex.exp 1 - Complex.log ((reciprocalTree (Tree.var 0)).eval env) ≠ 0)
    (h5 : Complex.exp 1 - Complex.log (iCompactTree.eval env) ≠ 0) :
    (divTree iCompactTree (reciprocalTree (Tree.var 0))).eval env = (mulTree iCompactTree (Tree.var 0)).eval env := by
  have w0 : iCompactTree.eval env = Complex.I := (i_thirty_three env).2
  have w1 : (Tree.var 0).eval env = (env 0) := rfl
  have w2 : (reciprocalTree (Tree.var 0)).eval env = ((env 0)⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (Tree.var 0) env h0 h1
      _ = _ := by rw [w1]
  have w3 : (divTree iCompactTree (reciprocalTree (Tree.var 0))).eval env = (Complex.I / ((env 0)⁻¹)) := by
    calc
      _ = _ := divTree_eval iCompactTree (reciprocalTree (Tree.var 0)) env h2 h3 h4
      _ = _ := by rw [w0, w2]
  have w4 : (mulTree iCompactTree (Tree.var 0)).eval env = (Complex.I * (env 0)) := by
    calc
      _ = _ := mulTree_eval iCompactTree (Tree.var 0) env h2 h0 h5
      _ = _ := by rw [w0, w1]
  rw [w3, w4]
  try simp only [w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4 h5
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms phase_i_05

theorem phase_i_06 (env : Env)
    (_domain : (divTree (divTree iCompactTree (Tree.var 0)) iCompactTree).Defined env ∧ (reciprocalTree (Tree.var 0)).Defined env)
    (h0 : (iCompactTree.eval env) ≠ 0)
    (h1 : ((Tree.var 0).eval env) ≠ 0)
    (h2 : Complex.exp 1 - Complex.log ((Tree.var 0).eval env) ≠ 0)
    (h3 : ((divTree iCompactTree (Tree.var 0)).eval env) ≠ 0)
    (h4 : Complex.exp 1 - Complex.log (iCompactTree.eval env) ≠ 0) :
    (divTree (divTree iCompactTree (Tree.var 0)) iCompactTree).eval env = (reciprocalTree (Tree.var 0)).eval env := by
  have w0 : iCompactTree.eval env = Complex.I := (i_thirty_three env).2
  have w1 : (Tree.var 0).eval env = (env 0) := rfl
  have w2 : (divTree iCompactTree (Tree.var 0)).eval env = (Complex.I / (env 0)) := by
    calc
      _ = _ := divTree_eval iCompactTree (Tree.var 0) env h0 h1 h2
      _ = _ := by rw [w0, w1]
  have w3 : (divTree (divTree iCompactTree (Tree.var 0)) iCompactTree).eval env = ((Complex.I / (env 0)) / Complex.I) := by
    calc
      _ = _ := divTree_eval (divTree iCompactTree (Tree.var 0)) iCompactTree env h3 h0 h4
      _ = _ := by rw [w2, w0]
  have w4 : (reciprocalTree (Tree.var 0)).eval env = ((env 0)⁻¹) := by
    calc
      _ = _ := reciprocalTree_eval (Tree.var 0) env h1 h2
      _ = _ := by rw [w1]
  rw [w3, w4]
  try simp only [w4, w3, w2, w1, w0] at h0 h1 h2 h3 h4
  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]
  all_goals try field_simp [Complex.exp_ne_zero, *]
  all_goals ring_nf <;> simp [Complex.I_sq]

#print axioms phase_i_06

end EML.DiscoveredMathRun

import EML.Programs
import Mathlib.NumberTheory.Harmonic.Bounds

/-! Domain regression for the compact roots-of-unity RH encoding. -/
namespace EML.RH
open EML EML.Arithmetic EML.Compact

private theorem gate_exp (t : Tree) (env : Env) : (t.eml .one).eval env = Complex.exp (t.eval env) := by
  simp [Tree.eval, EML.eml]

private theorem mul_inputs {a b : Tree} {env : Env} (h : (mulTree a b).Defined env) :
    a.Defined env ∧ b.Defined env ∧ a.eval env ≠ 0 ∧
      (mulTree a b).eval env = a.eval env * b.eval env := by
  have inner := h.1.2.1.1
  have guard := (logTree_defined_iff _ _).mp inner.1
  exact ⟨guard.1.2.1, inner.2.1, guard.1.2.2,
    mulTree_eval _ _ _ guard.1.2.2 inner.2.2 guard.2⟩

/-- The second summand is 1+exp(-3πi)=0. The compact sum takes its logarithm. -/
theorem divisorT_three_two_undefined (env : Env) : ¬ (divisorT 3 2).Defined env := by
  intro h
  change (addGlobalTree (natTree 2) (rootT 3 2)).Defined env at h
  have hp := (mul_inputs h).2.1
  have hm := ((logTree_defined_iff _ _).mp hp.1).1
  obtain ⟨hr, _, hn, _⟩ := mul_inputs hm
  have hx := ((logTree_defined_iff _ _).mp hr.1).1
  have outer := mul_inputs hx.1
  have inner := mul_inputs outer.2.1
  have hd := inner.2.1
  have guard := (logTree_defined_iff _ _).mp hd.1.1
  have quotient := divTree_eval _ _ env hd.1.2.1.1.2.2 guard.1.2.2 guard.2
  apply hn
  change (plusOneTree _).eval env = 0
  rw [plusOneTree_eval _ _ (by rw [gate_exp]; exact Complex.exp_ne_zero _),
    gate_exp, outer.2.2.2, inner.2.2.2, quotient, negPiITree_eval,
    (natTree_spec 2 env).2, (natTree_spec 3 env).2]
  rw [show -(Real.pi : ℂ) * Complex.I * (↑(2 : ℕ) * (↑(3 : ℕ) / ↑(2 : ℕ))) =
    -(Real.pi * Complex.I) + -(Real.pi * Complex.I) + -(Real.pi * Complex.I) by ring]
  simp [Complex.exp_add, Complex.exp_neg, Complex.exp_pi_mul_I]

/-- The compact gap circuit inherits the undefined divisor summand. -/
theorem gapT_three_undefined (env : Env) : ¬ (gapT 3).Defined env := by
  intro h
  have hl : (lagariasT 3).Defined env := ((logTree_defined_iff _ _).mp h.1).1
  have hs : (sigmaShiftT 3).Defined env := hl.2.1.1
  change (addGlobalTree (addGlobalTree (divisorT 3 1) (divisorT 3 2)) (divisorT 3 3)).Defined env at hs
  have hp := (mul_inputs (mul_inputs hs).1).2.1
  have hm := ((logTree_defined_iff _ _).mp hp.1).1
  exact divisorT_three_two_undefined env (mul_inputs hm).1

/-- This refutes the compact circuit assertion only. The program theorem is separate. -/
theorem compact_assertion_false : ¬ RH_EML := fun h =>
  gapT_three_undefined _ (h 3 (by decide)).1

/-- Once the harmonic number exceeds exp(2), a divisor sum at most 2n
suffices for strict positivity of the validated EML program. -/
theorem program_positive_of_sigma_le_twice (n : ℕ) (hn : 1 ≤ n)
    (hs : ArithmeticFunction.sigma 1 n ≤ 2*n)
    (hh : Real.exp 2 ≤ (harmonic n : ℝ)) :
    0 < ((EML.Programs.lagariasProgramTree n).eval (fun _ => (n : ℂ))).re := by
  rw [(EML.Programs.lagarias_program n hn _ rfl).2, Complex.ofReal_re]
  have hpos : 0 < (harmonic n : ℝ) := lt_of_lt_of_le (Real.exp_pos _) hh
  have hlog : 2 ≤ Real.log (harmonic n) := (Real.le_log_iff_exp_le hpos).mpr hh
  have hexp := Real.exp_le_exp.mpr (log_add_one_le_harmonic n)
  rw [Real.exp_log (by positivity)] at hexp
  push_cast at hexp
  have hs' : (ArithmeticFunction.sigma 1 n : ℝ) ≤ 2*(n : ℝ) := by exact_mod_cast hs
  have hm := mul_le_mul_of_nonneg_left hlog (Real.exp_pos (harmonic n)).le
  linarith

#print axioms program_positive_of_sigma_le_twice
#print axioms compact_assertion_false
#print axioms EML.Programs.rh_program_iff
end EML.RH

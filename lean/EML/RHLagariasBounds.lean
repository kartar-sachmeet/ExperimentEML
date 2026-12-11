import EML.Programs
import Mathlib.NumberTheory.Harmonic.EulerMascheroni

/-! Explicit sufficient conditions for positivity of the validated Lagarias program. -/
namespace EML.Programs

open Real

/-- Every positive index satisfies the strict lower harmonic estimate. -/
private theorem log_add_gamma_lt_harmonic (n : ℕ) (hn : 1 ≤ n) :
    log (n : ℝ) + eulerMascheroniConstant < (harmonic n : ℝ) := by
  have h := eulerMascheroniConstant_lt_eulerMascheroniSeq' n
  simp only [eulerMascheroniSeq', if_neg (by omega : n ≠ 0)] at h
  linarith

/-- A sufficient divisor-sum bound in terms of n alone. -/
theorem program_positive_of_shifted_log_bound (n : ℕ) (hn : 2 ≤ n)
    (hs : (ArithmeticFunction.sigma 1 n : ℝ) ≤
      log n + eulerMascheroniConstant +
      exp eulerMascheroniConstant * n * log (log n + eulerMascheroniConstant)) :
    0 < ((lagariasProgramTree n).eval (fun _ => (n : ℂ))).re := by
  rw [(lagarias_program n (by omega) _ rfl).2, Complex.ofReal_re]
  have hn' : (1 : ℝ) < n := by exact_mod_cast (show 1 < n by omega)
  have h := log_add_gamma_lt_harmonic n (by omega)
  have hg := one_half_lt_eulerMascheroniConstant
  have harg : 0 < log n + eulerMascheroniConstant := by linarith [log_pos hn']
  have he := exp_lt_exp.mpr h
  rw [exp_add, exp_log (by linarith : 0 < (n : ℝ)), mul_comm] at he
  have hlog := log_le_log harg h.le
  have h1 : (1 : ℝ) ≤ harmonic n := by
    have htwo := log_le_log (by norm_num : (0:ℝ) < 2) (show (2:ℝ) ≤ n by exact_mod_cast hn)
    linarith [log_two_gt_d9]
  have hprod := calc
    exp eulerMascheroniConstant * n * log (log n + eulerMascheroniConstant)
        ≤ exp eulerMascheroniConstant * n * log (harmonic n) :=
      mul_le_mul_of_nonneg_left hlog (by positivity)
    _ ≤ exp (harmonic n) * log (harmonic n) :=
      mul_le_mul_of_nonneg_right he.le (log_nonneg h1)
  linarith

/-- Any fixed upper bound on sigma(n)/n works beyond an explicit cutoff. -/
theorem program_positive_of_bounded_abundancy (n : ℕ) (hn : 2 ≤ n) (C : ℝ)
    (hcut : exp (exp (C / exp eulerMascheroniConstant) - eulerMascheroniConstant) ≤ n)
    (hs : (ArithmeticFunction.sigma 1 n : ℝ) ≤ C * n) :
    0 < ((lagariasProgramTree n).eval (fun _ => (n : ℂ))).re := by
  apply program_positive_of_shifted_log_bound n hn
  have hn' : (0 : ℝ) < n := by exact_mod_cast (show 0 < n by omega)
  have h := (le_log_iff_exp_le hn').mpr hcut
  have ha : exp (C / exp eulerMascheroniConstant) ≤ log n + eulerMascheroniConstant := by
    linarith
  have hp := (exp_pos _).trans_le ha
  have hc := (div_le_iff₀ (exp_pos eulerMascheroniConstant)).mp ((le_log_iff_exp_le hp).mpr ha)
  have hcn := mul_le_mul_of_nonneg_right hc hn'.le
  linarith only [hs, hp, show C * (n : ℝ) ≤ exp eulerMascheroniConstant * n *
    log (log n + eulerMascheroniConstant) by simpa [mul_comm, mul_assoc, mul_left_comm] using hcn]

/-- A verified ratio at m also excludes all later n with no greater ratio. -/
theorem program_positive_of_record_bound (m n : ℕ) (hm : 2 ≤ m) (hmn : m ≤ n)
    (hrecord : (ArithmeticFunction.sigma 1 m : ℝ) / m ≤
      exp eulerMascheroniConstant * log (log m + eulerMascheroniConstant))
    (hdom : (ArithmeticFunction.sigma 1 n : ℝ) / n ≤ (ArithmeticFunction.sigma 1 m : ℝ) / m) :
    0 < ((lagariasProgramTree n).eval (fun _ => (n : ℂ))).re := by
  have hm' : (1:ℝ) < m := by exact_mod_cast (show 1 < m by omega)
  have hn' : (0:ℝ) < n := by exact_mod_cast (show 0 < n by omega)
  have hp : 0 < log m + eulerMascheroniConstant := by
    linarith [log_pos hm', one_half_lt_eulerMascheroniConstant]
  apply program_positive_of_bounded_abundancy n (by omega) ((ArithmeticFunction.sigma 1 m : ℝ) / m)
  · have h : ((ArithmeticFunction.sigma 1 m : ℝ) / m) / exp eulerMascheroniConstant ≤
        log (log m + eulerMascheroniConstant) := (div_le_iff₀ (exp_pos eulerMascheroniConstant)).mpr
      (by simpa [mul_comm] using hrecord)
    have h' := (le_log_iff_exp_le hp).mp h
    have h'' := (le_log_iff_exp_le (lt_trans zero_lt_one hm')).mp
      (show exp (((ArithmeticFunction.sigma 1 m : ℝ) / m) / exp eulerMascheroniConstant) -
        eulerMascheroniConstant ≤ log m by linarith)
    exact h''.trans (by exact_mod_cast hmn)
  · exact (div_le_iff₀ hn').mp hdom

#print axioms program_positive_of_bounded_abundancy
#print axioms program_positive_of_record_bound

/-- A concrete sufficient bound that includes abundant numbers. -/
theorem program_positive_of_sigma_le_three_mul (n : ℕ) (hn : 1024 ≤ n)
    (hs : ArithmeticFunction.sigma 1 n ≤ 3*n) :
    0 < ((lagariasProgramTree n).eval (fun _ => (n : ℂ))).re := by
  apply program_positive_of_shifted_log_bound n (by omega)
  have hn' : (2:ℝ)^10 ≤ n := by
    norm_num
    exact_mod_cast hn
  have hlog := log_le_log (by positivity : 0 < (2:ℝ)^10) hn'
  rw [log_pow] at hlog
  have hg := one_half_lt_eulerMascheroniConstant
  have hexp2 : exp 2 < (2.72:ℝ)^2 := by
    rw [show (2:ℝ) = 1+1 by norm_num, exp_add, pow_two]
    exact mul_self_lt_mul_self (exp_pos _).le (lt_trans exp_one_lt_d9 (by norm_num))
  have harg : exp 2 < log n + eulerMascheroniConstant := by
    norm_num at hlog hexp2
    linarith [log_two_gt_d9]
  have hfactor := (le_log_iff_exp_le ((exp_pos _).trans harg)).mpr harg.le
  have hcoeff := add_one_le_exp eulerMascheroniConstant
  have hmul := mul_le_mul_of_nonneg_left hfactor
    (show 0 ≤ exp eulerMascheroniConstant * n by positivity)
  have hn0 : (0:ℝ) ≤ n := by positivity
  have hmul' := mul_le_mul_of_nonneg_right
    (show (3:ℝ)/2 ≤ exp eulerMascheroniConstant by linarith) hn0
  have hs' : (ArithmeticFunction.sigma 1 n : ℝ) ≤ 3*(n : ℝ) := by exact_mod_cast hs
  linarith [(exp_pos 2).trans harg]

/-- A genuinely abundant infinite family passing the strengthened test. -/
theorem program_positive_three_mul_two_pow (k : ℕ) (hk : 9 ≤ k) :
    let n := 3 * 2^k
    2*n < ArithmeticFunction.sigma 1 n ∧
      0 < ((lagariasProgramTree n).eval (fun _ => (n : ℂ))).re := by
  dsimp only
  have hp : (512:ℕ) ≤ 2^k := by
    calc (512:ℕ) = 2^9 := by norm_num
         _ ≤ 2^k := Nat.pow_le_pow_right (by decide) hk
  have hs : ArithmeticFunction.sigma 1 (2^k) + 1 = 2 * 2^k := by
    rw [ArithmeticFunction.sigma_one_apply_prime_pow Nat.prime_two]
    clear hk hp
    induction k with
    | zero => simp
    | succ k ih =>
      simp only [Finset.sum_range_succ, pow_succ] at *
      omega
  have hc : Nat.Coprime 3 (2^k) := (show Nat.Coprime 3 2 by decide).pow_right k
  have h3 : ArithmeticFunction.sigma 1 3 = 4 := by decide
  have h := (ArithmeticFunction.isMultiplicative_sigma (k := 1)).map_mul_of_coprime hc
  rw [h3] at h
  exact ⟨by omega, program_positive_of_sigma_le_three_mul _ (by omega) (by omega)⟩

#print axioms program_positive_three_mul_two_pow
#print axioms program_positive_of_sigma_le_three_mul
#print axioms program_positive_of_shifted_log_bound
end EML.Programs

import EML.RHLagariasBounds

/-! Transfer Robin's unconditional explicit estimate at 2n to a sharp
bound at n when the exponent of 2 is small. The published estimate
(Théorème 2 of Robin, 1984) is an explicit hypothesis below. -/
namespace EML.Programs
open Real

private theorem sigma_two_succ (a : ℕ) :
    ArithmeticFunction.sigma 1 (2^(a+1)) = 2 * ArithmeticFunction.sigma 1 (2^a) + 1 := by
  simp only [ArithmeticFunction.sigma_one_apply_prime_pow Nat.prime_two]
  induction a with
  | zero => norm_num [Finset.sum_range_succ]
  | succ a ih =>
    simp only [Finset.sum_range_succ, pow_succ] at *
    omega

/-- Exact multiplicative change when one more factor of two is inserted. -/
theorem double_sigma_identity (a m : ℕ) (hm : Nat.Coprime 2 m) :
    let n := 2^a * m
    let t := ArithmeticFunction.sigma 1 (2^a)
    t * ArithmeticFunction.sigma 1 (2*n) = (2*t+1) * ArithmeticFunction.sigma 1 n := by
  dsimp only
  rw [show 2*(2^a*m) = 2^(a+1)*m by ring,
    (ArithmeticFunction.isMultiplicative_sigma (k:=1)).map_mul_of_coprime (hm.pow_left (a+1)),
    (ArithmeticFunction.isMultiplicative_sigma (k:=1)).map_mul_of_coprime (hm.pow_left a),
    sigma_two_succ]
  ring

/-- A form suitable for applying the unconditional estimate at 2n. -/
theorem program_positive_of_two_adic_budget (a m : ℕ) (hm : Nat.Coprime 2 m)
    (n : ℕ) (heq : n = 2^a*m) (hn : 3 ≤ n)
    (budget : 4*(ArithmeticFunction.sigma 1 (2^a) : ℝ) ≤ (log (log n))^2)
    (robin_upper : (ArithmeticFunction.sigma 1 (2*n) : ℝ) / (2*n) ≤
      exp eulerMascheroniConstant * log (log (2*n)) + 0.6483 / log (log (2*n))) :
    0 < ((lagariasProgramTree n).eval (fun _ => (n : ℂ))).re := by
  let X := log (log (n : ℝ))
  let Y := log (log (2*(n : ℝ)))
  let E := exp eulerMascheroniConstant
  let t : ℝ := ArithmeticFunction.sigma 1 (2^a)
  have hn' : (0:ℝ) < n := by exact_mod_cast (show 0 < n by omega)
  have hln : 1 < log (n : ℝ) := by
    apply (lt_log_iff_exp_lt hn').mpr
    have hn3 : (3:ℝ) ≤ n := by exact_mod_cast hn
    exact exp_one_lt_d9.trans_le (by linarith)
  have htwo : 0 < log 2 := log_pos (by norm_num)
  have hlogn : 0 < log (n : ℝ) := by linarith
  have hx : 0 < X := log_pos hln
  have hl : log (2*(n : ℝ)) = log 2 + log n := log_mul (by norm_num) hn'.ne'
  have hxy : X ≤ Y := log_le_log (by linarith : 0 < log (n : ℝ)) (by rw [hl]; linarith [htwo])
  have hy := hx.trans_le hxy
  have hxlog : X ≤ log (n : ℝ) := by
    dsimp [X]; linarith [log_le_sub_one_of_pos (by linarith : 0 < log (n : ℝ))]
  have hstep : Y-X ≤ 1/X := by
    dsimp [Y,X] at ⊢
    rw [← log_div (by rw [hl]; linarith [htwo]) (by linarith)]
    calc
      _ ≤ log (2*(n : ℝ)) / log n - 1 := log_le_sub_one_of_pos (div_pos (by rw [hl]; linarith) hlogn)
      _ = log 2 / log n := by rw [hl]; field_simp [hlogn.ne']
      _ ≤ 1 / log n := div_le_div_of_nonneg_right (le_of_lt (by linarith [log_two_lt_d9])) (by linarith)
      _ ≤ _ := one_div_le_one_div_of_le hx hxlog
  have he : (0.6483:ℝ) ≤ E := by
    dsimp [E]; linarith [add_one_le_exp eulerMascheroniConstant, one_half_lt_eulerMascheroniConstant]
  have hepos : 0 < E := exp_pos _
  have hrem : 0.6483 / Y ≤ E / X :=
    (div_le_div_of_nonneg_right he hy.le).trans (div_le_div_of_nonneg_left hepos.le hx hxy)
  have hrough : (ArithmeticFunction.sigma 1 (2*n) : ℝ) ≤ (E*X+2*E/X)*(2*n) := by
    apply (div_le_iff₀ (by positivity : 0 < 2*(n:ℝ))).mp
    refine robin_upper.trans ?_
    change E*Y + 0.6483/Y ≤ _
    have h1 := mul_le_mul_of_nonneg_left hstep hepos.le
    linarith [show E*(1/X) = E/X by ring, show 2*E/X = 2*(E/X) by ring]
  have hid : t * (ArithmeticFunction.sigma 1 (2*n) : ℝ) =
      (2*t+1)*(ArithmeticFunction.sigma 1 n : ℝ) := by
    dsimp [t]; subst n; exact_mod_cast double_sigma_identity a m hm
  have ht : 0 ≤ t := by dsimp [t]; positivity
  have spend : 4*t ≤ X^2 := budget
  have hs : (ArithmeticFunction.sigma 1 n : ℝ) ≤ E*X*n := by
    apply le_of_mul_le_mul_left (a:=2*t+1) _ (by positivity)
    rw [← hid]
    refine (mul_le_mul_of_nonneg_left hrough ht).trans ?_
    rw [show t * ((E*X+2*E/X)*(2*n)) = (t*((E*X^2+2*E)*(2*n)))/X by field_simp [hx.ne']; ring_nf; simp]
    apply (div_le_iff₀ hx).mpr
    nlinarith only [mul_nonneg (mul_nonneg hepos.le hn'.le) (sub_nonneg.mpr spend)]
  apply program_positive_of_shifted_log_bound n (by omega)
  have hg := one_half_lt_eulerMascheroniConstant
  have hlog : X ≤ log (log n + eulerMascheroniConstant) :=
    log_le_log (by linarith) (by linarith)
  have hprod := mul_le_mul_of_nonneg_left hlog (mul_nonneg hepos.le hn'.le)
  linarith only [hs, hprod, show E*X*n = E*n*X by ring,
    show 0 < log n + eulerMascheroniConstant by linarith]

/-- Explicit tail cutoff, uniform over all odd parts and all exponents at most A. -/
theorem program_positive_of_bounded_two_exponent (A a m n : ℕ) (ha : a ≤ A)
    (hm : Nat.Coprime 2 m) (heq : n = 2^a*m) (hn : 3 ≤ n)
    (cutoff : exp (exp (2 * sqrt ((2:ℝ)^(A+1)-1))) ≤ n)
    (robin_upper : (ArithmeticFunction.sigma 1 (2*n) : ℝ) / (2*n) ≤
      exp eulerMascheroniConstant * log (log (2*n)) + 0.6483 / log (log (2*n))) :
    0 < ((lagariasProgramTree n).eval (fun _ => (n : ℂ))).re := by
  apply program_positive_of_two_adic_budget a m hm n heq hn _ robin_upper
  have geom (k : ℕ) : ArithmeticFunction.sigma 1 (2^k) + 1 = 2^(k+1) := by
    induction k with
    | zero => norm_num [(ArithmeticFunction.isMultiplicative_sigma (k:=1)).map_one]
    | succ k ih => rw [sigma_two_succ, pow_succ (2:ℕ) (k+1), ← ih]; omega
  have hg : (ArithmeticFunction.sigma 1 (2^a) : ℝ) + 1 = (2:ℝ)^(a+1) := by
    exact_mod_cast geom a
  have hp : (2:ℝ)^(a+1) ≤ 2^(A+1) := pow_le_pow_right₀ (by norm_num) (by omega)
  have hnonneg : 0 ≤ (2:ℝ)^(A+1)-1 := by linarith [show 0 ≤ (ArithmeticFunction.sigma 1 (2^a) : ℝ) by positivity]
  have h1 := log_le_log (exp_pos _) cutoff
  rw [log_exp] at h1
  have h2 := log_le_log (exp_pos _) h1
  rw [log_exp] at h2
  have hsq := sq_le_sq' (by linarith [sqrt_nonneg ((2:ℝ)^(A+1)-1)] :
    -(log (log (n:ℝ))) ≤ 2 * sqrt ((2:ℝ)^(A+1)-1)) h2
  nlinarith [sq_sqrt hnonneg]

#print axioms double_sigma_identity
#print axioms program_positive_of_two_adic_budget
#print axioms program_positive_of_bounded_two_exponent
end EML.Programs

import EML.RHLagariasBounds

/-! Transfer Robin's 1984 explicit upper estimate at k*n through a divisor block
d of n. The estimate is an explicit premise. The odd or even cofactor m can
have arbitrarily many prime factors, provided it is coprime to k*d. -/

namespace EML.Programs
open Real
local notation "σ₁" => ArithmeticFunction.sigma 1

theorem block_sigma_identity (k d m : ℕ) (hc : (k*d).Coprime m) :
    σ₁ d * σ₁ (k*(d*m)) = σ₁ (k*d) * σ₁ (d*m) := by
  have hd : d.Coprime m := hc.coprime_dvd_left (dvd_mul_left d k)
  rw [← mul_assoc, ArithmeticFunction.isMultiplicative_sigma.map_mul_of_coprime hc,
    ArithmeticFunction.isMultiplicative_sigma.map_mul_of_coprime hd]
  ring

/-- The exact gain in abundancy is σ(k*d)/(k*σ(d)). -/
theorem program_positive_of_block_upper (k d m n : ℕ) (hk : 0 < k)
    (hn : 3 ≤ n) (hnm : n = d*m) (hc : (k*d).Coprime m)
    (U : ℝ) (budget : (k:ℝ)*σ₁ d*U ≤ σ₁ (k*d)*(exp eulerMascheroniConstant*log (log (n:ℝ))))
    (upper : (σ₁ (k*n) : ℝ) / (k*(n:ℝ)) ≤ U) :
    0 < ((lagariasProgramTree n).eval (fun _ => (n : ℂ))).re := by
  have hn' : 0 < n := by omega
  have hd : d ≠ 0 := by rintro rfl; simp_all
  have hspos : 0 < σ₁ (k*d) := by
    rw [ArithmeticFunction.sigma_one_apply]
    exact Finset.sum_pos' (fun _ _ => Nat.zero_le _)
      ⟨1, Nat.one_mem_divisors.mpr (mul_ne_zero hk.ne' hd), by decide⟩
  have hident : (σ₁ d : ℝ) * σ₁ (k*n) = σ₁ (k*d) * (σ₁ n : ℝ) := by
    subst n
    exact_mod_cast block_sigma_identity k d m hc
  let E := exp eulerMascheroniConstant
  let X := log (log (n:ℝ))
  have hu : (σ₁ (k*n) : ℝ) ≤ U * (k*(n:ℝ)) := (div_le_iff₀ (by positivity)).mp upper
  have hb : (k:ℝ) * σ₁ d * U ≤ σ₁ (k*d) * (E*X) := budget
  have hs : (σ₁ n : ℝ) ≤ (E*X)*n := by
    apply (mul_le_mul_left (show (0:ℝ) < σ₁ (k*d) by exact_mod_cast hspos)).mp
    rw [← hident]
    calc
      _ ≤ (σ₁ d : ℝ) * (U * (k*n)) := mul_le_mul_of_nonneg_left hu (by positivity)
      _ = ((k:ℝ)*σ₁ d*U)*n := by ring
      _ ≤ _ := by simpa only [mul_assoc] using mul_le_mul_of_nonneg_right hb (show (0:ℝ) ≤ n by positivity)
  apply program_positive_of_shifted_log_bound n (by omega)
  have hl : 0 < log (n:ℝ) := log_pos (by exact_mod_cast (show 1 < n by omega))
  have hg := one_half_lt_eulerMascheroniConstant
  have hlog : X ≤ log (log n + eulerMascheroniConstant) := log_le_log hl (by linarith)
  have hprod := mul_le_mul_of_nonneg_left hlog (show 0 ≤ E*(n:ℝ) by dsimp [E]; positivity)
  change (σ₁ n : ℝ) ≤ log n + eulerMascheroniConstant + E*n*_
  linarith only [hs, hprod, show E*X*n = E*n*X by ring,
    show 0 < log n + eulerMascheroniConstant by linarith]

/-- The exact gain in abundancy is σ(k*d)/(k*σ(d)). -/
theorem program_positive_of_prime_block (k d m n : ℕ) (hk : 0 < k)
    (hn : 3 ≤ n) (hnm : n = d*m) (hc : (k*d).Coprime m)
    (budget : (k : ℝ) * σ₁ d * (exp eulerMascheroniConstant * log (log (k*(n:ℝ))) +
      0.6483 / log (log (k*(n:ℝ)))) ≤
      σ₁ (k*d) * (exp eulerMascheroniConstant * log (log (n:ℝ))))
    (robin_upper : (σ₁ (k*n) : ℝ) / (k*(n:ℝ)) ≤
      exp eulerMascheroniConstant * log (log (k*(n:ℝ))) + 0.6483 / log (log (k*(n:ℝ)))) :
    0 < ((lagariasProgramTree n).eval (fun _ => (n : ℂ))).re := by
  exact program_positive_of_block_upper k d m n hk hn hnm hc _ budget robin_upper

/-- Once a block of fixed gain passes at b, the same numerical test passes
at every larger input. This compares the budgets only, so b need not have
the same factorization as n. -/
theorem prime_block_budget_mono {k g b n : ℝ} (hk : 1 ≤ k) (hg : 1 ≤ g)
    (hb : 1 < log b) (hbpos : 0 < b) (hbn : b ≤ n)
    (start : exp eulerMascheroniConstant * log (log (k*b)) + 0.6483 / log (log (k*b))
      ≤ g * (exp eulerMascheroniConstant * log (log b))) :
    exp eulerMascheroniConstant * log (log (k*n)) + 0.6483 / log (log (k*n))
      ≤ g * (exp eulerMascheroniConstant * log (log n)) := by
  have hkpos : 0 < k := by linarith
  have hnpos := hbpos.trans_le hbn
  have hlogs := log_le_log hbpos hbn
  have hbL : 0 < log b := by linarith
  have hnL := hbL.trans_le hlogs
  have hX := log_le_log hbL hlogs
  have hkb : b ≤ k*b := by nlinarith
  have hkbL := log_le_log hbpos hkb
  have hkbpos := mul_pos hkpos hbpos
  have hY := log_le_log (hbL.trans_le hkbL)
    (log_le_log hkbpos (mul_le_mul_of_nonneg_left hbn hkpos.le))
  have hrem := div_le_div_of_nonneg_left (by norm_num : (0:ℝ) ≤ 0.6483)
    (log_pos (hb.trans_le hkbL)) hY
  have hdiff : log (log (k*n)) - log (log n) ≤ log (log (k*b)) - log (log b) := by
    rw [← log_div (by linarith [log_mul hkpos.ne' hnpos.ne', log_nonneg hk] : log (k*n) ≠ 0) hnL.ne',
      ← log_div (hbL.trans_le hkbL).ne' hbL.ne']
    apply log_le_log (div_pos (by rw [log_mul hkpos.ne' hnpos.ne']; linarith [log_nonneg hk]) hnL)
    simp only [log_mul hkpos.ne' hnpos.ne', log_mul hkpos.ne' hbpos.ne', add_div,
      div_self hnL.ne', div_self hbL.ne']
    linarith [div_le_div_of_nonneg_left (log_nonneg hk) hbL hlogs]
  have hdelta := mul_le_mul_of_nonneg_left hdiff (exp_pos eulerMascheroniConstant).le
  have hgrowth := mul_le_mul_of_nonneg_left hX
    (mul_nonneg (sub_nonneg.mpr hg) (exp_pos eulerMascheroniConstant).le)
  linarith only [start, hrem, hdelta, hgrowth]

/-- The two numerical premises are Robin's published estimate at 6n and
the single base budget checked by experiments/rh_prime_blocks.py. -/
theorem program_positive_of_two_and_three (m n : ℕ) (heq : n = 12*m)
    (hc : (6*12).Coprime m) (hn : 5304 ≤ n)
    (start : exp eulerMascheroniConstant * log (log (6*5304)) + 0.6483 / log (log (6*5304))
      ≤ (195/168) * (exp eulerMascheroniConstant * log (log 5304)))
    (robin_upper : (σ₁ (6*n) : ℝ) / (6*(n:ℝ)) ≤
      exp eulerMascheroniConstant * log (log (6*(n:ℝ))) + 0.6483 / log (log (6*(n:ℝ)))) :
    0 < ((lagariasProgramTree n).eval (fun _ => (n : ℂ))).re := by
  apply program_positive_of_prime_block 6 12 m n (by decide) (by omega) heq hc _ robin_upper
  have hb : 1 < log 5304 := (lt_log_iff_exp_lt (by norm_num)).mpr
    (exp_one_lt_d9.trans_le (by norm_num))
  have h := prime_block_budget_mono (k:=6) (g:=195/168) (by norm_num) (by norm_num)
    hb (by norm_num) (show (5304:ℝ) ≤ n by exact_mod_cast hn) start
  rw [show σ₁ 12 = 28 by decide, show σ₁ (6*12) = 195 by decide]
  push_cast
  linarith only [h]

#print axioms program_positive_of_two_and_three
#print axioms prime_block_budget_mono

#print axioms program_positive_of_prime_block
end EML.Programs

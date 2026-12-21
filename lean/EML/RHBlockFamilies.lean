import EML.RHPrimeBlocks

/-! Explicit uniform tails for every fixed nontrivial divisor block. -/
namespace EML.Programs
open Real
local notation "σ₁" => ArithmeticFunction.sigma 1

/-- All k-scaled divisors of d occur at kd, and 1 is an additional divisor. -/
theorem sigma_block_gain (k d : ℕ) (hk : 2 ≤ k) (hd : 0 < d) :
    k * σ₁ d + 1 ≤ σ₁ (k*d) := by
  let s := d.divisors.image (k * ·)
  have hk0 : k ≠ 0 := by omega
  have hkd := mul_ne_zero hk0 hd.ne'
  have hnot : 1 ∉ s := by
    intro h
    obtain ⟨x, _, hx⟩ := Finset.mem_image.mp h
    have := Nat.le_of_dvd (by decide : 0 < 1) (show k ∣ 1 from ⟨x, hx.symm⟩)
    omega
  have hsub : insert 1 s ⊆ (k*d).divisors := by
    intro x hx
    rcases Finset.mem_insert.mp hx with rfl | hx
    · exact Nat.one_mem_divisors.mpr hkd
    · obtain ⟨j, hj, rfl⟩ := Finset.mem_image.mp hx
      exact Nat.mem_divisors.mpr ⟨Nat.mul_dvd_mul_left k (Nat.mem_divisors.mp hj).1, hkd⟩
  have he := Finset.sum_le_sum_of_subset_of_nonneg (f := fun x : ℕ => x) hsub (by intros; omega)
  rw [Finset.sum_insert hnot] at he
  dsimp [s] at he
  rw [Finset.sum_image (fun x _ y _ h => (mul_right_injective₀ hk0) h), ← Finset.mul_sum] at he
  simpa [ArithmeticFunction.sigma_one_apply, Nat.add_comm] using he

/-- A deliberately conservative cutoff that needs no numerical base certificate. -/
theorem program_positive_of_fixed_block (k d m n : ℕ) (hk : 2 ≤ k) (hd : 0 < d)
    (hn : 3 ≤ n) (hkn : k ≤ n) (hnm : n = d*m) (hc : (k*d).Coprime m)
    (cut : max 1 (2*((k:ℝ)*σ₁ d)) ≤ log (log (n:ℝ)))
    (robin_upper : (σ₁ (k*n) : ℝ) / (k*(n:ℝ)) ≤
      exp eulerMascheroniConstant * log (log (k*(n:ℝ))) + 0.6483 / log (log (k*(n:ℝ)))) :
    0 < ((lagariasProgramTree n).eval (fun _ => (n : ℂ))).re := by
  apply program_positive_of_prime_block k d m n (by omega) hn hnm hc _ robin_upper
  let X := log (log (n:ℝ))
  let Y := log (log ((k:ℝ)*n))
  let E := exp eulerMascheroniConstant
  let T := (k:ℝ)*σ₁ d
  have hk' : (1:ℝ) ≤ k := by exact_mod_cast (show 1 ≤ k by omega)
  have hn' : (1:ℝ) < n := by exact_mod_cast (show 1 < n by omega)
  have hl := log_pos hn'
  have hlog := log_mul (by linarith : (k:ℝ) ≠ 0) (by linarith : (n:ℝ) ≠ 0)
  have hle := log_le_log (by linarith : 0 < (k:ℝ)) (show (k:ℝ) ≤ n by exact_mod_cast hkn)
  have hxy : X ≤ Y := log_le_log hl (by rw [hlog]; linarith [log_nonneg hk'])
  have hyx : Y ≤ X + 1 := by
    calc
      Y ≤ log (2*log n) := log_le_log (by rw [hlog]; linarith [log_nonneg hk']) (by rw [hlog]; linarith)
      _ ≤ _ := by rw [log_mul (by norm_num) hl.ne']; dsimp [X]; linarith [log_two_lt_d9]
  have hX : 1 ≤ X := (le_max_left _ _).trans cut
  have hT : 2*T ≤ X := (le_max_right _ _).trans cut
  have ht : 0 ≤ T := by dsimp [T]; positivity
  have he : 0 < E := exp_pos _
  have he1 : 0.6483 ≤ E := by
    dsimp [E]; linarith [add_one_le_exp eulerMascheroniConstant, one_half_lt_eulerMascheroniConstant]
  have hr : 0.6483 / Y ≤ E := (div_le_iff₀ (by linarith)).mpr (by nlinarith [mul_nonneg he.le (show 0 ≤ Y-1 by linarith)])
  have hg : T+1 ≤ (σ₁ (k*d):ℝ) := by dsimp [T]; exact_mod_cast sigma_block_gain k d hk hd
  change T*(E*Y+0.6483/Y) ≤ (σ₁ (k*d):ℝ)*(E*X)
  calc
    _ ≤ T*(E*(X+1)+E) := mul_le_mul_of_nonneg_left (add_le_add (mul_le_mul_of_nonneg_left hyx he.le) hr) ht
    _ ≤ (T+1)*(E*X) := by nlinarith [mul_le_mul_of_nonneg_left hT he.le]
    _ ≤ _ := mul_le_mul_of_nonneg_right hg (mul_nonneg he.le (by linarith))

/-- Transfer a published relative upper bound at kn using a finite lower
bound L for log n and a certificate involving only k,d,L and the factor F. -/
theorem program_positive_of_relative_block (k d m n : ℕ) (hk : 1 ≤ k) (hn : 3 ≤ n)
    (hnm : n = d*m) (hc : (k*d).Coprime m)
    (L F : ℝ) (hL : 0 < L) (hF : 0 ≤ F) (hLn : L ≤ log (n:ℝ))
    (hX : 1 ≤ log (log (n:ℝ)))
    (cert : ((k:ℝ)*σ₁ d) * (F * (1 + log k / L)) ≤ σ₁ (k*d))
    (upper : (σ₁ (k*n):ℝ) / (k*(n:ℝ)) ≤
      F * exp eulerMascheroniConstant * log (log (k*(n:ℝ)))) :
    0 < ((lagariasProgramTree n).eval (fun _ => (n : ℂ))).re := by
  apply program_positive_of_block_upper k d m n (by omega) hn hnm hc _ _ upper
  have hk' : (1:ℝ) ≤ k := by exact_mod_cast hk
  have hn' : (0:ℝ) < n := by exact_mod_cast (show 0 < n by omega)
  have hlog := log_mul (by linarith : (k:ℝ) ≠ 0) hn'.ne'
  have hl := hL.trans_le hLn
  have hkl : 0 < log ((k:ℝ)*n) := by rw [hlog]; linarith [log_nonneg hk']
  have hinc : log (log ((k:ℝ)*n)) - log (log (n:ℝ)) ≤ log k / L := by
    rw [← log_div hkl.ne' hl.ne']
    refine (log_le_sub_one_of_pos (div_pos hkl hl)).trans ?_
    rw [hlog, add_div, div_self hl.ne']
    linarith [div_le_div_of_nonneg_left (log_nonneg hk') hL hLn]
  let X := log (log (n:ℝ))
  let E := exp eulerMascheroniConstant
  let T := (k:ℝ)*σ₁ d
  have hY : log (log ((k:ℝ)*n)) ≤ (1+log k/L)*X := by
    dsimp [X]; nlinarith [mul_nonneg (div_nonneg (log_nonneg hk') hL.le) (sub_nonneg.mpr hX)]
  have ht : 0 ≤ T := by dsimp [T]; positivity
  have he : 0 ≤ E := (exp_pos _).le
  have h1 := mul_le_mul_of_nonneg_left hY (mul_nonneg ht (mul_nonneg hF he))
  have h2 := mul_le_mul_of_nonneg_right cert (mul_nonneg he (show 0 ≤ X from zero_le_one.trans hX))
  change T * (F * E * _) ≤ (σ₁ (k*d):ℝ)*(E*X)
  change T * (F*(1+log k/L)) * (E*X) ≤ _ at h2
  linarith only [h1, h2]

#print axioms program_positive_of_relative_block
#print axioms sigma_block_gain
#print axioms program_positive_of_fixed_block
end EML.Programs

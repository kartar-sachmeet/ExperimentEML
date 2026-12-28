import EML.Covering

/-! Spinor (`N = 2`) and general `N`-sheeted cyclic covering projections over the
universal covering ("spiral staircase") `EML.Covering.Lifted`.

### Mathematical scope: 2D / fixed-plane abelian covers vs. 3D+ `Spin(n)`

The universal cover of the punctured plane `ℂ^× ≃ ℝ_{>0} × SO(2)` has infinite cyclic
fundamental group `π₁(SO(2)) ≅ π₁(ℂ^×) ≅ ℤ`. Consequently, the staircase `C̃* ≅ ℂ`
(modeled by `Lifted.sheet w`) towers over a full lattice of intermediate finite
*abelian* covering spaces — one `N`-sheeted cyclic cover for every `N ≥ 1` with deck
group `ℤ / Nℤ` acting by `N`-th roots of unity `exp(2πi k / N)`:

  * `N = 1`: the flat punctured plane `ℂ^×` itself (`proj : w ↦ exp w`);
  * `N = 2`: the 2D spinor double cover `Spin(2) → SO(2)` (`spinorProj : w ↦ exp (w / 2)`),
    where a `360°` loop (`deck 1`) flips sign (`S(deck_1(w)) = -S(w)`) and a `720°` loop
    (`deck 2`) returns (`S(deck_2(w)) = S(w)`), factoring `proj` as `S(w)^2 = exp w`;
  * general `N ≥ 1`: the `N`-sheeted cyclic cover `cyclicProj N w = exp (w / N)`,
    whose deck shift `w ↦ w + 2πik` multiplies by `exp(2πik / N)`, returns after `N`
    floors, and satisfies `(cyclicProj N w)^N = exp w`.

**Crucial distinction from 3D+ spinors:** This module formalizes **2D / fixed-plane
abelian covers** (`π₁(SO(2)) = ℤ`). In dimension `n ≥ 3`, `π₁(SO(n)) = ℤ / 2ℤ` is
finite of order `2` — there is NO infinite staircase and NO `N`-sheeted cyclic tower
above `SO(n)`. Instead, the non-abelian double cover `Spin(n)` (e.g. `Spin(3) ≅ SU(2)`
of unit quaternions) is *already* the universal covering space of `SO(n)`. Non-abelian
group composition (such as `S₃` or `SO(3)`) therefore cannot be realized by abelian
diagonal phase covers alone; it requires genuinely non-abelian transitions in `SU(2)`.

This module is strictly additive: `EML.Covering` and all earlier Lean modules remain
untouched.
-/
namespace EML.SpinorCover

open EML.Covering Complex

/-! ## 2-Sheeted Spinor Covering Projection (`N = 2`) -/

/-- Spinor double-cover projection `S : Lifted → ℂ`.
On the staircase `.sheet w`, `spinorProj (.sheet w) = exp (w / 2)` resolves the `ℤ / 2ℤ`
parity of the floor index (`deck 1` flips sign, `deck 2` returns).
On a flat additive value `.flat z` (which carries no sheet label), `spinorProj` falls back
to the principal square root `exp (Complex.log z / 2)` (equal to `1` at `z = 0` under
Mathlib's `Complex.log 0 = 0` convention; for all `z ≠ 0`, its square recovers `z`). -/
noncomputable def spinorProj : Lifted → ℂ
  | .sheet w => Complex.exp (w / 2)
  | .flat z => Complex.exp (Complex.log z / 2)

@[simp] theorem spinorProj_sheet (w : ℂ) :
    spinorProj (.sheet w) = Complex.exp (w / 2) := rfl

@[simp] theorem spinorProj_flat (z : ℂ) :
    spinorProj (.flat z) = Complex.exp (Complex.log z / 2) := rfl

/-- Uniform expression of `spinorProj` via `Lifted.log`. -/
theorem spinorProj_eq_exp_log_div_two (x : Lifted) :
    spinorProj x = Complex.exp (x.log / 2) := by
  cases x <;> rfl

/-- **Exact Spinor Sign-Flip Theorem**: shifting `k` floors on the universal cover multiplies
`spinorProj` by `(-1)^k`. -/
theorem spinorProj_deck (k : ℤ) (w : ℂ) :
    spinorProj ((Lifted.sheet w).deck k) = (-1 : ℂ) ^ k * spinorProj (.sheet w) := by
  have hsplit : (w + (k : ℂ) * (2 * Real.pi * I)) / 2 =
      (k : ℂ) * (Real.pi * I) + w / 2 := by
    ring
  calc
    spinorProj ((Lifted.sheet w).deck k)
        = Complex.exp ((w + (k : ℂ) * (2 * Real.pi * I)) / 2) := rfl
    _ = Complex.exp ((k : ℂ) * (Real.pi * I) + w / 2) := by rw [hsplit]
    _ = Complex.exp ((k : ℂ) * (Real.pi * I)) * Complex.exp (w / 2) := Complex.exp_add _ _
    _ = (Complex.exp (Real.pi * I)) ^ k * Complex.exp (w / 2) := by
          rw [Complex.exp_int_mul]
    _ = (-1 : ℂ) ^ k * spinorProj (.sheet w) := by
          rw [Complex.exp_pi_mul_I]
          rfl

/-- **360° Spinor Sign Flip**: advancing by one full turn (`deck 1`) negates `spinorProj`. -/
theorem spinorProj_deck_one (w : ℂ) :
    spinorProj ((Lifted.sheet w).deck 1) = -spinorProj (.sheet w) := by
  rw [spinorProj_deck]
  simp

/-- **720° Spinor Return**: advancing by two full turns (`deck 2`) restores `spinorProj`. -/
theorem spinorProj_deck_two (w : ℂ) :
    spinorProj ((Lifted.sheet w).deck 2) = spinorProj (.sheet w) := by
  rw [spinorProj_deck]
  norm_num

/-- Any even deck shift `2k` leaves `spinorProj` invariant. -/
theorem spinorProj_deck_even (k : ℤ) (w : ℂ) :
    spinorProj ((Lifted.sheet w).deck (2 * k)) = spinorProj (.sheet w) := by
  rw [spinorProj_deck, zpow_mul]
  norm_num

/-- **Exact 2:1 Squaring Factorization**: squaring the spinor projection on any sheet
recovers the flat covering projection `π (sheet w) = exp w`. -/
theorem spinorProj_sq (w : ℂ) :
    (spinorProj (.sheet w)) ^ 2 = (Lifted.sheet w).proj := by
  have h2 : (2 : ℂ) * (w / 2) = w := by ring
  calc
    (spinorProj (.sheet w)) ^ 2
        = (Complex.exp (w / 2)) ^ 2 := rfl
    _ = Complex.exp ((2 : ℕ) * (w / 2)) := (Complex.exp_nat_mul (w / 2) 2).symm
    _ = Complex.exp w := by simp [h2]
    _ = (Lifted.sheet w).proj := rfl

/-- On `.flat z` with `z ≠ 0`, squaring the principal spinor projection also recovers `z`. -/
theorem spinorProj_flat_sq (z : ℂ) (hz : z ≠ 0) :
    (spinorProj (.flat z)) ^ 2 = (Lifted.flat z).proj := by
  have h2 : (2 : ℂ) * (Complex.log z / 2) = Complex.log z := by ring
  calc
    (spinorProj (.flat z)) ^ 2
        = (Complex.exp (Complex.log z / 2)) ^ 2 := rfl
    _ = Complex.exp ((2 : ℕ) * (Complex.log z / 2)) :=
          (Complex.exp_nat_mul (Complex.log z / 2) 2).symm
    _ = Complex.exp (Complex.log z) := by simp [h2]
    _ = z := Complex.exp_log hz
    _ = (Lifted.flat z).proj := rfl

/-! ## General `N`-Sheeted Cyclic Covering Projection (`ℤ / Nℤ`) -/

/-- `N`-sheeted cyclic covering projection `C_N(w) = exp (w / N)` for 2D / fixed-plane
abelian covers (`π₁(SO(2)) = ℤ`). Note: this models the abelian quotient cover
`C̃* / (Nℤ) → ℂ^×` with deck group `ℤ / Nℤ`; it does NOT apply to `SO(n)` for `n ≥ 3`,
where `π₁(SO(n)) = ℤ / 2ℤ` has no `N > 2` cyclic covers. -/
noncomputable def cyclicProj (N : ℕ) (w : ℂ) : ℂ :=
  Complex.exp (w / (N : ℂ))

/-- `N = 1` recovers the flat covering projection `exp w`. -/
theorem cyclicProj_one (w : ℂ) :
    cyclicProj 1 w = (Lifted.sheet w).proj := by
  simp [cyclicProj, Lifted.proj]

/-- `N = 2` coincides identically with `spinorProj` on the staircase. -/
theorem cyclicProj_two_eq_spinorProj (w : ℂ) :
    cyclicProj 2 w = spinorProj (.sheet w) := by
  simp [cyclicProj, spinorProj]

/-- **Cyclic Deck Action Theorem**: shifting `k` floors (`w ↦ w + 2πik`) rotates
`cyclicProj N` by the `N`-th root of unity `exp(2πik / N)`. -/
theorem cyclicProj_deck (N : ℕ) (_hN : N ≠ 0) (k : ℤ) (w : ℂ) :
    cyclicProj N (w + (k : ℂ) * (2 * Real.pi * I)) =
      Complex.exp (2 * Real.pi * I * (k : ℂ) / (N : ℂ)) * cyclicProj N w := by
  have hsplit :
      (w + (k : ℂ) * (2 * Real.pi * I)) / (N : ℂ) =
        2 * Real.pi * I * (k : ℂ) / (N : ℂ) + w / (N : ℂ) := by
    ring
  calc
    cyclicProj N (w + (k : ℂ) * (2 * Real.pi * I))
        = Complex.exp ((w + (k : ℂ) * (2 * Real.pi * I)) / (N : ℂ)) := rfl
    _ = Complex.exp (2 * Real.pi * I * (k : ℂ) / (N : ℂ) + w / (N : ℂ)) := by rw [hsplit]
    _ = Complex.exp (2 * Real.pi * I * (k : ℂ) / (N : ℂ)) * Complex.exp (w / (N : ℂ)) :=
          Complex.exp_add _ _
    _ = Complex.exp (2 * Real.pi * I * (k : ℂ) / (N : ℂ)) * cyclicProj N w := rfl

/-- The deck multiplier `exp(2πik / N)` is an exact `N`-th root of unity. -/
theorem cyclicProj_deck_root_pow (N : ℕ) (hN : N ≠ 0) (k : ℤ) :
    (Complex.exp (2 * Real.pi * I * (k : ℂ) / (N : ℂ))) ^ N = 1 := by
  have hNc : (N : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hN
  have hmul :
      (N : ℂ) * (2 * Real.pi * I * (k : ℂ) / (N : ℂ)) = (k : ℂ) * (2 * Real.pi * I) := by
    field_simp [hNc]
    ring
  calc
    (Complex.exp (2 * Real.pi * I * (k : ℂ) / (N : ℂ))) ^ N
        = Complex.exp ((N : ℂ) * (2 * Real.pi * I * (k : ℂ) / (N : ℂ))) :=
            (Complex.exp_nat_mul _ N).symm
    _ = Complex.exp ((k : ℂ) * (2 * Real.pi * I)) := by rw [hmul]
    _ = 1 := Complex.exp_int_mul_two_pi_mul_I k

/-- **Cyclic Deck Periodicity**: shifting by `N` floors returns identically to `cyclicProj N w`. -/
theorem cyclicProj_deck_period (N : ℕ) (hN : N ≠ 0) (w : ℂ) :
    cyclicProj N (w + ((N : ℤ) : ℂ) * (2 * Real.pi * I)) = cyclicProj N w := by
  have hNc : (N : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hN
  rw [cyclicProj_deck N hN (N : ℤ) w]
  have harg : 2 * Real.pi * I * ((N : ℤ) : ℂ) / (N : ℂ) = 2 * Real.pi * I := by
    push_cast
    field_simp [hNc]
  rw [harg, Complex.exp_two_pi_mul_I, one_mul]

/-- Shifting by any integer multiple `m * N` of `N` floors leaves `cyclicProj N w` invariant. -/
theorem cyclicProj_deck_mul_period (N : ℕ) (hN : N ≠ 0) (m : ℤ) (w : ℂ) :
    cyclicProj N (w + ((m * (N : ℤ) : ℤ) : ℂ) * (2 * Real.pi * I)) = cyclicProj N w := by
  have hNc : (N : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hN
  rw [cyclicProj_deck N hN (m * (N : ℤ)) w]
  have harg :
      2 * Real.pi * I * ((m * (N : ℤ) : ℤ) : ℂ) / (N : ℂ) = (m : ℂ) * (2 * Real.pi * I) := by
    push_cast
    field_simp [hNc]
    ring
  rw [harg, Complex.exp_int_mul_two_pi_mul_I, one_mul]

/-- **Exact `N:1` Power Factorization**: raising `cyclicProj N w` to the `N`-th power
recovers the flat covering projection `exp w`. -/
theorem cyclicProj_pow (N : ℕ) (hN : N ≠ 0) (w : ℂ) :
    (cyclicProj N w) ^ N = Complex.exp w := by
  have hNc : (N : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hN
  calc
    (cyclicProj N w) ^ N
        = (Complex.exp (w / (N : ℂ))) ^ N := rfl
    _ = Complex.exp ((N : ℂ) * (w / (N : ℂ))) := (Complex.exp_nat_mul (w / (N : ℂ)) N).symm
    _ = Complex.exp w := by rw [mul_div_cancel₀ w hNc]

end EML.SpinorCover

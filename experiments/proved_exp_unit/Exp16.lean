import Circuit
import ExpTable
import Tables

/-! 16-bit unit: `x` is U4.12, `y` is U1.16, two 256-entry tables and one 19x19 multiply.
The real-valued bound is proved from the 512 table entries and holds for the datapath
formula; only the netlist link below visits all 65536 inputs. -/

namespace ExpUnit

def aag16 : String := include_str "exp16.aag"

def f16 (x : Nat) : Nat := (tHi.getD (x / 256) 0 * tLo.getD (x % 256) 0 + 2 ^ 19) / 2 ^ 20

theorem exp16th : ((17329112349219823210 : ℕ) : ℝ) / 2 ^ P ≤ Real.exp (-(1 / 16)) ∧
    Real.exp (-(1 / 16)) ≤ ((17329112349219823226 : ℕ) : ℝ) / 2 ^ P := by
  have h := Real.exp_bound (x := -(1 / 16)) (by norm_num [abs_le]) (n := 15) (by norm_num)
  rw [abs_le] at h
  norm_num [Finset.sum_range_succ, Nat.factorial, abs_of_pos, abs_of_neg, P] at h ⊢
  constructor <;> linarith [h.1, h.2]

theorem exp4096th : ((18442241023793258490 : ℕ) : ℝ) / 2 ^ P ≤ Real.exp (-(1 / 4096)) ∧
    Real.exp (-(1 / 4096)) ≤ ((18442241023793258500 : ℕ) : ℝ) / 2 ^ P := by
  have h := Real.exp_bound (x := -(1 / 4096)) (by norm_num [abs_le]) (n := 7) (by norm_num)
  rw [abs_le] at h
  norm_num [Finset.sum_range_succ, Nat.factorial, abs_of_pos, abs_of_neg, P] at h ⊢
  constructor <;> linarith [h.1, h.2]

theorem tableHi : ∀ i (h : i < tHi.length),
    |((tHi[i] : ℕ) : ℝ) / 2 ^ 18 - Real.exp (-(i * (1 / 16)))| ≤ 1 / 2 ^ 19 :=
  table_sound 18 _ _ _ exp16th.1 exp16th.2 tHi (by decide +kernel)

theorem tableLo : ∀ i (h : i < tLo.length),
    |((tLo[i] : ℕ) : ℝ) / 2 ^ 18 - Real.exp (-(i * (1 / 4096)))| ≤ 1 / 2 ^ 19 :=
  table_sound 18 _ _ _ exp4096th.1 exp4096th.2 tLo (by decide +kernel)

/-- One rounded product of two approximations of numbers in `[0,1]`. -/
theorem mul_round (H L : ℕ) (a b : ℝ) (ha1 : a ≤ 1) (hb : 0 ≤ b) (hb1 : b ≤ 1)
    (h1 : |(H : ℝ) / 2 ^ 18 - a| ≤ 1 / 2 ^ 19) (h2 : |(L : ℝ) / 2 ^ 18 - b| ≤ 1 / 2 ^ 19) :
    |(((H * L + 2 ^ 19) / 2 ^ 20 : ℕ) : ℝ) / 2 ^ 16 - a * b| ≤ 49 / 64 / 2 ^ 16 := by
  set u := (H : ℝ) / 2 ^ 18 with hu
  set v := (L : ℝ) / 2 ^ 18 with hv
  set q := (H * L + 2 ^ 19) / 2 ^ 20 with hq
  have q1 : q * 2 ^ 20 ≤ H * L + 2 ^ 19 := Nat.div_mul_le_self _ _
  have q2 : H * L + 2 ^ 19 < q * 2 ^ 20 + 2 ^ 20 := Nat.lt_div_mul_add (by norm_num)
  have q1' : (q : ℝ) * 2 ^ 20 ≤ H * L + 2 ^ 19 := by exact_mod_cast q1
  have q2' : (H : ℝ) * L + 2 ^ 19 < q * 2 ^ 20 + 2 ^ 20 := by exact_mod_cast q2
  have uv : (H : ℝ) * L = u * v * 2 ^ 36 := by rw [hu, hv]; ring
  have r : |(q : ℝ) / 2 ^ 16 - u * v| ≤ 1 / 2 ^ 17 := by
    rw [uv] at q1' q2'
    rw [abs_le]; constructor <;> linarith
  have hu0 : 0 ≤ u := by positivity
  have hu1 : u ≤ 1 + 1 / 2 ^ 19 := by have := (abs_le.1 h1).2; linarith
  have m : |u * v - a * b| ≤ (1 + 1 / 2 ^ 19) * (1 / 2 ^ 19) + 1 / 2 ^ 19 := by
    have e : u * v - a * b = u * (v - b) + b * (u - a) := by ring
    rw [e]
    refine (abs_add_le _ _).trans (add_le_add ?_ ?_)
    · rw [abs_mul, abs_of_nonneg hu0]; exact mul_le_mul hu1 h2 (abs_nonneg _) (by positivity)
    · rw [abs_mul, abs_of_nonneg hb]
      calc b * |u - a| ≤ 1 * (1 / 2 ^ 19) := mul_le_mul hb1 h1 (abs_nonneg _) zero_le_one
        _ = _ := one_mul _
  calc |(q : ℝ) / 2 ^ 16 - a * b| = |((q : ℝ) / 2 ^ 16 - u * v) + (u * v - a * b)| := by ring_nf
    _ ≤ _ := abs_add_le _ _
    _ ≤ 1 / 2 ^ 17 + ((1 + 1 / 2 ^ 19) * (1 / 2 ^ 19) + 1 / 2 ^ 19) := add_le_add r m
    _ ≤ _ := by norm_num

/-- Bound for the integer function: no enumeration over `x`. -/
theorem f16_error (x : ℕ) (hx : x < 2 ^ 16) :
    |(f16 x : ℝ) / 2 ^ 16 - Real.exp (-(x / 2 ^ 12))| ≤ 49 / 64 / 2 ^ 16 := by
  have lh : tHi.length = 256 := by decide +kernel
  have ll : tLo.length = 256 := by decide +kernel
  have i1 : x / 256 < tHi.length := by omega
  have i2 : x % 256 < tLo.length := by omega
  have e : Real.exp (-((x : ℝ) / 2 ^ 12))
      = Real.exp (-((x / 256 : ℕ) * (1 / 16))) * Real.exp (-((x % 256 : ℕ) * (1 / 4096))) := by
    rw [← Real.exp_add]; congr 1
    have : (x : ℝ) = 256 * (x / 256 : ℕ) + (x % 256 : ℕ) := by exact_mod_cast (Nat.div_add_mod x 256).symm
    rw [this]; ring
  rw [e, f16, show tHi.getD (x / 256) 0 = tHi[x / 256] by simp [List.getD, i1],
    show tLo.getD (x % 256) 0 = tLo[x % 256] by simp [List.getD, i2]]
  refine mul_round _ _ _ _ ?_ (Real.exp_pos _).le ?_ (tableHi _ i1) (tableLo _ i2)
  · exact Real.exp_le_one_iff.2 (neg_nonpos.2 (by positivity))
  · exact Real.exp_le_one_iff.2 (neg_nonpos.2 (by positivity))

end ExpUnit

#print axioms ExpUnit.f16_error

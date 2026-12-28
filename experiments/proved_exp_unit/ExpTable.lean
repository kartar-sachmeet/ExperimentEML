import Mathlib.Data.Complex.ExponentialBounds
import Mathlib.Tactic

/-! A table of `round(2^F * exp(-i*s))` checked against `Real.exp` with integers only:
a rational enclosure of `exp(-s)` is multiplied up, rounding outward. -/

namespace ExpUnit

/-- Working precision of the enclosure. -/
def P : Nat := 64

/-- `lo/2^64 ≤ exp(-i s) ≤ hi/2^64` walks along the table; every entry must be within
`2^-(F+1)` of both ends, i.e. `|T/2^F - exp| ≤ 2^-(F+1)`. -/
def chk (F l h : Nat) : List Nat → Nat → Nat → Bool
  | [], _, _ => true
  | t :: ts, lo, hi =>
    match lo, hi with
    | 0, _ => false
    | a + 1, b =>
      Nat.ble (hi * 2 ^ (F + 1)) ((2 * t + 1) * 2 ^ P) &&
      Nat.ble (2 * t * 2 ^ P) ((a + 1) * 2 ^ (F + 1) + 2 ^ P) &&
      chk F l h ts ((a + 1) * l / 2 ^ P) (b * h / 2 ^ P + 1)

theorem chk_sound (F l h : Nat) (s : ℝ) (hl : (l : ℝ) / 2 ^ P ≤ Real.exp (-s))
    (hh : Real.exp (-s) ≤ (h : ℝ) / 2 ^ P) (T : List Nat) :
    ∀ (k lo hi : Nat), (lo : ℝ) / 2 ^ P ≤ Real.exp (-(k * s)) →
      Real.exp (-(k * s)) ≤ (hi : ℝ) / 2 ^ P → chk F l h T lo hi = true →
      ∀ i (hi : i < T.length), |((T[i] : ℕ) : ℝ) / 2 ^ F - Real.exp (-((k + i : ℕ) * s))| ≤ 1 / 2 ^ (F + 1) := by
  induction T with
  | nil => intro _ _ _ _ _ _ i hi; simp at hi
  | cons t ts ih =>
    intro k lo hi h1 h2 hc i hi'
    cases lo with
    | zero => simp [chk] at hc
    | succ a =>
      simp only [chk, Bool.and_eq_true, Nat.ble_eq] at hc
      obtain ⟨⟨c1, c2⟩, c3⟩ := hc
      have pP : (0 : ℝ) < 2 ^ P := by positivity
      have pF : (0 : ℝ) < 2 ^ (F + 1) := by positivity
      cases i with
      | zero =>
        have c1' : (hi : ℝ) * 2 ^ (F + 1) ≤ (2 * t + 1) * 2 ^ P := by exact_mod_cast c1
        have c2' : 2 * (t : ℝ) * 2 ^ P ≤ ((a + 1 : ℕ) : ℝ) * 2 ^ (F + 1) + 2 ^ P := by exact_mod_cast c2
        have e1 : (hi : ℝ) / 2 ^ P ≤ (2 * t + 1) / 2 ^ (F + 1) := by
          rw [div_le_div_iff₀ pP pF]; exact c1'
        have e2 : (2 * (t : ℝ) - 1) / 2 ^ (F + 1) ≤ ((a + 1 : ℕ) : ℝ) / 2 ^ P := by
          rw [div_le_div_iff₀ pF pP]; linarith
        have e3 : (t : ℝ) / 2 ^ F = 2 * t / 2 ^ (F + 1) := by rw [pow_succ]; field_simp; ring
        simp only [List.getElem_cons_zero, Nat.add_zero, e3]
        rw [sub_div] at e2; rw [add_div] at e1
        rw [abs_le]; constructor <;> linarith
      | succ i =>
        have key : Real.exp (-((k + 1 : ℕ) * s)) = Real.exp (-(k * s)) * Real.exp (-s) := by
          rw [← Real.exp_add]; congr 1; push_cast; ring
        have r := ih (k + 1) _ _ ?_ ?_ c3 i (by simpa using hi')
        · simpa [Nat.add_assoc, Nat.add_comm 1 i] using r
        · rw [key]
          calc (((a + 1) * l / 2 ^ P : ℕ) : ℝ) / 2 ^ P
              ≤ (((a + 1 : ℕ) : ℝ) * l / 2 ^ P) / 2 ^ P := by
                gcongr
                have := Nat.cast_div_le (α := ℝ) (m := (a + 1) * l) (n := 2 ^ P)
                push_cast at this ⊢; exact this
            _ = ((a + 1 : ℕ) : ℝ) / 2 ^ P * (l / 2 ^ P) := by ring
            _ ≤ _ := mul_le_mul h1 hl (by positivity) (Real.exp_pos _).le
        · rw [key]
          calc Real.exp (-(k * s)) * Real.exp (-s) ≤ (hi : ℝ) / 2 ^ P * (h / 2 ^ P) :=
                mul_le_mul h2 hh (Real.exp_pos _).le (by positivity)
            _ = ((hi : ℝ) * h / 2 ^ P) / 2 ^ P := by ring
            _ ≤ ((hi * h / 2 ^ P + 1 : ℕ) : ℝ) / 2 ^ P := by
                gcongr
                have := (Nat.lt_div_mul_add (a := hi * h) (b := 2 ^ P) (by positivity)).le
                rw [div_le_iff₀ pP]
                have q : (hi : ℝ) * h ≤ (hi * h / 2 ^ P : ℕ) * 2 ^ P + 2 ^ P := by exact_mod_cast this
                push_cast at q ⊢; linarith

/-- Whole-table version, starting from `exp 0 = 1`. -/
theorem table_sound (F l h : Nat) (s : ℝ) (hl : (l : ℝ) / 2 ^ P ≤ Real.exp (-s))
    (hh : Real.exp (-s) ≤ (h : ℝ) / 2 ^ P) (T : List Nat)
    (hc : chk F l h T (2 ^ P) (2 ^ P) = true) (i : Nat) (hi : i < T.length) :
    |((T[i] : ℕ) : ℝ) / 2 ^ F - Real.exp (-(i * s))| ≤ 1 / 2 ^ (F + 1) := by
  have := chk_sound F l h s hl hh T 0 (2 ^ P) (2 ^ P) (by simp) (by simp) hc i hi
  simpa using this

end ExpUnit

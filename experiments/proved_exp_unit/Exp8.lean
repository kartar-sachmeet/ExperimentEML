import Circuit
import ExpTable
import Tables

/-! 8-bit unit: `x` is U3.5, `y` is U1.8, `y ≈ 2^8 exp(-x/2^5)`. -/

namespace ExpUnit

/-- The AIGER text Yosys wrote for the technology-mapped netlist, read at compile time. -/
def aag8 : String := include_str "exp8.aag"

def f8 (x : Nat) : Nat := t8.getD x 0

/-- Link: the circuit computes the integer function, for every input. -/
theorem link8 (x : Nat) (hx : x < 2 ^ 8) : circuit aag8 x = f8 x := by
  have := agrees_sound aag8 0 8 9 (fun _ => f8) (by decide +kernel) x hx
  rwa [Nat.mod_eq_of_lt hx] at this

/-- Enclosure of `exp(-1/32)` as integers over 2^64. -/
theorem exp32 : ((17879197424118840450 : ℕ) : ℝ) / 2 ^ P ≤ Real.exp (-(1 / 32)) ∧
    Real.exp (-(1 / 32)) ≤ ((17879197424118840466 : ℕ) : ℝ) / 2 ^ P := by
  have h := Real.exp_bound (x := -(1 / 32)) (by norm_num [abs_le]) (n := 13) (by norm_num)
  rw [abs_le] at h
  norm_num [Finset.sum_range_succ, Nat.factorial, abs_of_pos, abs_of_neg, P] at h ⊢
  constructor <;> linarith [h.1, h.2]

theorem table8 : ∀ i (h : i < t8.length),
    |((t8[i] : ℕ) : ℝ) / 2 ^ 8 - Real.exp (-(i * (1 / 32)))| ≤ 1 / 2 ^ 9 :=
  table_sound 8 _ _ _ exp32.1 exp32.2 t8 (by decide +kernel)

/-- End to end: circuit output against the real exponential, all inputs, half an output ulp. -/
theorem exp8_error (x : ℕ) (hx : x < 2 ^ 8) :
    |(circuit aag8 x : ℝ) / 2 ^ 8 - Real.exp (-(x / 2 ^ 5))| ≤ 1 / 2 ^ 9 := by
  have hl : x < t8.length := by simpa [show t8.length = 256 from by decide +kernel] using hx
  have := table8 x hl
  rw [link8 x hx, f8, show t8.getD x 0 = t8[x] by simp [List.getD, hl]]
  convert this using 4
  ring

end ExpUnit

#print axioms ExpUnit.exp8_error

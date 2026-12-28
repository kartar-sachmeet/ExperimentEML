import Mathlib.Tactic
import Mathlib.Analysis.SpecialFunctions.Exp

/-! Composition: from a per-unit bound to a softmax bound, for any number of inputs. -/

namespace ExpUnit

open Finset in
/-- `e i` are the true values, `g i` the unit outputs, each within `δ`, and the unit is exact
at the largest score (`exp 0 = 1`). Ideal real division; division rounding is not included. -/
theorem softmax_error {ι : Type*} [Fintype ι] (e g : ι → ℝ) (δ : ℝ) (m : ι)
    (he : ∀ i, 0 ≤ e i) (hg : ∀ i, 0 ≤ g i) (h : ∀ i, |g i - e i| ≤ δ)
    (hm : e m = 1) (hm' : g m = 1) (i : ι) :
    |g i / (∑ j, g j) - e i / (∑ j, e j)| ≤ (Fintype.card ι + 1) * δ := by
  have S1 : 1 ≤ ∑ j, e j := hm ▸ single_le_sum (fun j _ => he j) (mem_univ m)
  have G1 : 1 ≤ ∑ j, g j := hm' ▸ single_le_sum (fun j _ => hg j) (mem_univ m)
  have ei : e i ≤ ∑ j, e j := single_le_sum (fun j _ => he j) (mem_univ i)
  have D : |∑ j, e j - ∑ j, g j| ≤ Fintype.card ι * δ := by
    rw [← sum_sub_distrib]
    calc |∑ j, (e j - g j)| ≤ ∑ j, |e j - g j| := abs_sum_le_sum_abs _ _
      _ ≤ ∑ _j : ι, δ := sum_le_sum fun j _ => by rw [abs_sub_comm]; exact h j
      _ = _ := by simp
  set S := ∑ j, e j
  set G := ∑ j, g j
  have hS : 0 < S := by linarith
  have hG : 0 < G := by linarith
  have key : g i / G - e i / S = ((g i - e i) + e i / S * (S - G)) / G := by field_simp; ring
  have p1 : e i / S ≤ 1 := (div_le_one hS).2 ei
  have p0 : 0 ≤ e i / S := div_nonneg (he i) hS.le
  have num : |(g i - e i) + e i / S * (S - G)| ≤ (Fintype.card ι + 1) * δ := by
    calc _ ≤ |g i - e i| + |e i / S * (S - G)| := abs_add_le _ _
      _ ≤ δ + 1 * (Fintype.card ι * δ) := by
          rw [abs_mul, abs_of_nonneg p0]
          exact add_le_add (h i) (mul_le_mul p1 D (abs_nonneg _) zero_le_one)
      _ = _ := by ring
  rw [key, abs_div, abs_of_pos hG, div_le_iff₀ hG]
  nlinarith [abs_nonneg ((g i - e i) + e i / S * (S - G))]

end ExpUnit

#print axioms ExpUnit.softmax_error

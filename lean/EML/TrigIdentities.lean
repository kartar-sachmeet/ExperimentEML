import EML.EulerTrig
import Mathlib.Data.Real.Pi.Bounds
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic

/-! Reusable identities and range facts for the certified EML sine and cosine
trees.  Every theorem is restricted to the real angle domain `[0,1]`. -/

namespace EML.TrigIdentities

open EML EML.EulerTrig

theorem sinTree_value_at_zero (env : Env) (hx : env 0 = (0 : ℂ)) :
    sinTree.eval env = 0 := by
  rw [sinTree_eval env 0 hx (by norm_num) (by norm_num)]
  simp

theorem cosTree_value_at_zero (env : Env) (hx : env 0 = (0 : ℂ)) :
    cosTree.eval env = 1 := by
  rw [cosTree_eval env 0 hx (by norm_num) (by norm_num)]
  simp

theorem sin_cos_pythagorean (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (sinTree.eval env) ^ 2 + (cosTree.eval env) ^ 2 = 1 := by
  rw [sinTree_eval env x hx hx0 hx1, cosTree_eval env x hx hx0 hx1]
  norm_cast
  exact Real.sin_sq_add_cos_sq x

theorem sinTree_real_bounds (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    0 ≤ (sinTree.eval env).re ∧ (sinTree.eval env).re ≤ 1 := by
  rw [sinTree_eval env x hx hx0 hx1, Complex.ofReal_re]
  constructor
  · exact Real.sin_nonneg_of_nonneg_of_le_pi hx0 (by
      have hpi : (1 : ℝ) ≤ Real.pi := by linarith [Real.pi_gt_three]
      linarith)
  · exact Real.sin_le_one x

theorem cosTree_real_bounds (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    0 < (cosTree.eval env).re ∧ (cosTree.eval env).re ≤ 1 := by
  rw [cosTree_eval env x hx hx0 hx1, Complex.ofReal_re]
  constructor
  · apply Real.cos_pos_of_mem_Ioo
    constructor
    · have hpi := Real.pi_gt_three
      nlinarith [hx0]
    · have hpi := Real.pi_gt_three
      nlinarith [hx1]
  · exact Real.cos_le_one x

#print axioms sinTree_value_at_zero
#print axioms cosTree_value_at_zero
#print axioms sin_cos_pythagorean
#print axioms sinTree_real_bounds
#print axioms cosTree_real_bounds

end EML.TrigIdentities

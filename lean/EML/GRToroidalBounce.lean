import EML.TreeN
import Mathlib.Tactic
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic

/-! Algebraic certificates for the coordinate reductions in the companion
tensor calculation. Static orthonormal frames require F > 0. -/
namespace EML.GRToroidal
noncomputable section

def pgBlock (v : ℝ) : Matrix (Fin 2) (Fin 2) ℝ := !![v^2-1,-v; -v,1]
def volumeDet (v r B : ℝ) := (pgBlock v).det * r^2 * B^2

theorem block_det (v : ℝ) : (pgBlock v).det = -1 := by
  simp [pgBlock, Matrix.det_fin_two]; ring

theorem flow_independent (v r B : ℝ) : volumeDet v r B = -(r^2*B^2) := by
  simp [volumeDet, block_det]

theorem metric_determinant (v r B : ℝ) :
    (Matrix.fromBlocks (pgBlock v) (0 : Matrix (Fin 2) (Fin 2) ℝ) 0
      (!![r^2,0;0,B^2] : Matrix (Fin 2) (Fin 2) ℝ)).det = -(r^2*B^2) := by
  rw [Matrix.det_fromBlocks_zero₂₁, block_det, Matrix.det_fin_two]
  simp

theorem zero_momentum_channel (φ radius : ℝ → ℝ) (hd : Differentiable ℝ φ)
    (hr : ∀ x, radius x ≠ 0) (hL : ∀ x, (radius x)^2 * deriv φ x = 0) (x y : ℝ) :
    φ x = φ y := by
  apply is_const_of_deriv_eq_zero hd _ x y
  intro z
  exact (mul_eq_zero.mp (hL z)).resolve_left (pow_ne_zero _ (hr z))

theorem null_factor (v q : ℝ) : -1+(q-v)^2=(q-v-1)*(q-v+1) := by ring

theorem null_speeds (v q : ℝ) : -1+(q-v)^2=0 ↔ q=v+1 ∨ q=v-1 := by
  rw [null_factor, mul_eq_zero]; constructor <;> rintro (h|h)
  · left; linarith
  · right; linarith
  · left; linarith
  · right; linarith

theorem white_horizon : (1:ℝ)-1=0 ∧ (1:ℝ)+1=2 := by norm_num

theorem white_outflow (v q : ℝ) (hv : 1<v) (hq : -1+(q-v)^2=0) : 0<q := by
  rcases (null_speeds v q).mp hq with h|h <;> linarith

theorem black_inflow (v q : ℝ) (hv : v < -1) (hq : -1+(q-v)^2=0) : q<0 := by
  rcases (null_speeds v q).mp hq with h|h <;> linarith

theorem angular_momentum_zero (B q : ℝ) (h : B ≠ 0) : B^2*q=0 ↔ q=0 := by
  simp [h]

theorem separated_channels (A B f g : ℝ) (h : A≠B) (hf : f=A) (hg : g=B) :
    f≠g := hf ▸ hg ▸ h

def gauss (c r B : ℝ) := c/(r*B)
theorem rim_positive (c r B : ℝ) (hc : 0<c) (hr : 0<r) (hb : 0<B) :
    0<gauss c r B := div_pos hc (mul_pos hr hb)

theorem hole_negative (c r B : ℝ) (hc : c<0) (hr : 0<r) (hb : 0<B) :
    gauss c r B<0 := div_neg_of_neg_of_pos hc (mul_pos hr hb)

theorem crown_flat (r B : ℝ) : gauss 0 r B=0 := by simp [gauss]

theorem curvature_density (c r B : ℝ) (hr : r≠0) (hb : B≠0) :
    gauss c r B*(r*B)=c := by unfold gauss; field_simp

-- Throat planes (A,0,0,D,D,H); 2A+D=J eliminates the mass.
def tr (A D H : ℝ) := 2*(A+2*D+H)
def ric (A D H : ℝ) := A^2+(A+2*D)^2+2*(D+H)^2
def kre (A D H : ℝ) := 4*(A^2+2*D^2+H^2)
def weyl (A D H : ℝ) := 4/3*(A-D+H)^2

theorem mass_cancel (l mass offset : ℝ) :
    2*(l/3-mass/2)+(l/3+mass-offset)=l-offset := by ring

theorem ricci_elimination (A D H J : ℝ) (hj : J=2*A+D) :
    6*ric A D H = 8*H^2-4*H*tr A D H+4*J^2-4*J*tr A D H+3*(tr A D H)^2 := by
  subst J; unfold ric tr; ring

theorem kretschmann_elimination (A D H J : ℝ) (hj : J=2*A+D) :
    3*kre A D H=24*H^2+16*H*J-12*H*tr A D H+8*J^2-8*J*tr A D H+3*(tr A D H)^2 := by
  subst J; unfold kre tr; ring

theorem weyl_elimination (A D H J : ℝ) (hj : J=2*A+D) :
    3*weyl A D H=(tr A D H-4*H-2*J)^2 := by subst J; unfold weyl tr; ring

theorem genus_shift (A D b : ℝ) (hb : b≠0) :
    kre A D (1/b^2)-kre A D 0=4/b^4 := by unfold kre; field_simp; ring

theorem null_stress_negative (b r : ℝ) (hb : 0<b) (hr : 0<r) :
    -(2*b^2/r^4)<0 := by exact neg_lt_zero.mpr (by positivity)

theorem orthonormal_stress (F b r : ℝ) (hb : 0<b) (hr : 0<r) :
    -(2*F*b^2/r^4)<0 ↔ 0<F := by
  have h : 0 < 2*b^2/r^4 := by positivity
  have eq : 2*F*b^2/r^4=F*(2*b^2/r^4) := by ring
  rw [eq, neg_lt_zero, mul_pos_iff_of_pos_right h]

-- Raising one index cancels the all-down conformal factor. The differential
-- Weyl identity furnishing that factor is checked independently in Metric4D.
theorem mixed_weyl_scale (a inv down : ℝ) (ha : a≠0) :
    (inv/a^2)*(a^2*down)=inv*down := by field_simp; ring

theorem squared_weyl_scale (a norm : ℝ) (ha : a≠0) :
    (a^2)^2/(a^2)^4*norm=norm/a^4 := by field_simp; ring

theorem conformal_trace (a F R acc : ℝ) (ha : a≠0) (hf : F≠0) :
    (R+6*acc/(a*F))/a^2=R/a^2+6*acc/(F*a^3) := by field_simp; ring

theorem port_leaf (env : Fin 4 → ℂ) : (TreeN.var (3 : Fin 4)).eval env=env 3 := rfl

theorem port_iterations (n : ℕ) (step : (Fin 4 → ℂ) → (Fin 4 → ℂ))
    (keep : ∀ e, step e 3=e 3) (e : Fin 4 → ℂ) : (step^[n] e) 3=e 3 := by
  induction n with
  | zero => rfl
  | succ n ih => rw [Function.iterate_succ_apply']; exact (keep _).trans ih

theorem compiled_observable (obs : TreeN 4) (step : Fin 4 → TreeN 7) (e : Fin 7 → ℂ) :
    (obs.subst step).eval e=obs.eval (fun i => (step i).eval e) := TreeN.eval_subst .. 

end
end EML.GRToroidal
#print axioms EML.GRToroidal.block_det
#print axioms EML.GRToroidal.flow_independent
#print axioms EML.GRToroidal.null_factor
#print axioms EML.GRToroidal.null_speeds
#print axioms EML.GRToroidal.white_horizon
#print axioms EML.GRToroidal.white_outflow
#print axioms EML.GRToroidal.black_inflow
#print axioms EML.GRToroidal.angular_momentum_zero
#print axioms EML.GRToroidal.separated_channels
#print axioms EML.GRToroidal.rim_positive
#print axioms EML.GRToroidal.hole_negative
#print axioms EML.GRToroidal.crown_flat
#print axioms EML.GRToroidal.curvature_density
#print axioms EML.GRToroidal.mass_cancel
#print axioms EML.GRToroidal.ricci_elimination
#print axioms EML.GRToroidal.kretschmann_elimination
#print axioms EML.GRToroidal.weyl_elimination
#print axioms EML.GRToroidal.genus_shift
#print axioms EML.GRToroidal.null_stress_negative
#print axioms EML.GRToroidal.orthonormal_stress
#print axioms EML.GRToroidal.mixed_weyl_scale
#print axioms EML.GRToroidal.squared_weyl_scale
#print axioms EML.GRToroidal.conformal_trace
#print axioms EML.GRToroidal.port_leaf
#print axioms EML.GRToroidal.port_iterations
#print axioms EML.GRToroidal.compiled_observable
#print axioms EML.GRToroidal.metric_determinant
#print axioms EML.GRToroidal.zero_momentum_channel

import Mathlib

/-! Normalized model laws. The operating boxes and floating point enclosures
are independently checked by the Arb compiler. -/
namespace SafetyFoundry
noncomputable section

def dose (z d₀ : ℝ) := d₀*(1-Real.exp (-z))*Real.exp (-z/4)
def bed (n d : ℝ) := n*d*(1+d/2)
def ntcp (b : ℝ) := 1/(1+Real.exp (1-b))

theorem dose_pos (z d₀ : ℝ) (hz : 0<z) (hd : 0<d₀) : 0<dose z d₀ := by
  have he : Real.exp (-z)<1 := Real.exp_lt_one_iff.mpr (by linarith)
  exact mul_pos (mul_pos hd (sub_pos.mpr he)) (Real.exp_pos _)

theorem dose_bounded (z d₀ : ℝ) (hz : 0<z) (hd : 0<d₀) : dose z d₀<d₀ := by
  have e₁ := Real.exp_pos (-z)
  have e₂ : Real.exp (-z)<1 := Real.exp_lt_one_iff.mpr (by linarith)
  have e₃ : Real.exp (-z/4)<1 := Real.exp_lt_one_iff.mpr (by linarith)
  unfold dose
  calc
    _ < d₀*(1-Real.exp (-z))*1 := mul_lt_mul_of_pos_left e₃ (mul_pos hd (sub_pos.mpr e₂))
    _ < _ := by nlinarith [mul_pos hd e₁]

theorem dose_scale_strict (z a b : ℝ) (hz : 0<z) (hab : a<b) :
    dose z a<dose z b := by
  have he := Real.exp_lt_one_iff.mpr (show -z<0 by linarith)
  unfold dose
  exact mul_lt_mul_of_pos_right (mul_lt_mul_of_pos_right hab (sub_pos.mpr he)) (Real.exp_pos _)

theorem depth_slope (z d₀ : ℝ) :
    HasDerivAt (fun x => dose x d₀)
      (d₀*Real.exp (-z/4)*(5*Real.exp (-z)-1)/4) z := by
  have hn := (hasDerivAt_id z).neg
  have hd := (((hn.exp.const_sub 1).const_mul d₀).mul ((hn.div_const 4).exp))
  convert hd using 1
  simp [dose]
  ring

theorem buildup_slope_positive (z d₀ : ℝ) (hz : z ≤ 1/4) (hd : 0<d₀) :
    0<d₀*Real.exp (-z/4)*(5*Real.exp (-z)-1)/4 := by
  have he := Real.add_one_le_exp (-z)
  have h : 0<5*Real.exp (-z)-1 := by linarith
  positivity

theorem bed_strict (n x y : ℝ) (hn : 0<n) (hx : 0≤x) (hxy : x<y) :
    bed n x < bed n y := by
  unfold bed
  have hp : 0<n*(y-x)*(1+(x+y)/2) := by
    have : 0≤y := by linarith
    exact mul_pos (mul_pos hn (sub_pos.mpr hxy)) (by positivity)
  linarith only [show n*y*(1+y/2)-n*x*(1+x/2)=n*(y-x)*(1+(x+y)/2) by ring, hp]

theorem ntcp_range (b : ℝ) : 0<ntcp b ∧ ntcp b<1 := by
  have he := Real.exp_pos (1-b)
  unfold ntcp
  constructor
  · positivity
  · exact (div_lt_one (by positivity)).mpr (by linarith)

/-- Round-2 audit: NTCP is strictly increasing in BED (no non-monotone risk inversion). -/
theorem ntcp_strict_mono (a b : ℝ) (hab : a < b) : ntcp a < ntcp b := by
  have he : Real.exp (1-b) < Real.exp (1-a) := Real.exp_lt_exp.mpr (by linarith)
  unfold ntcp
  exact one_div_lt_one_div_of_lt (by positivity) (by linarith)

def sat (x : ℝ) := x/(1+x^2)
def kick (z v : ℝ) := -(sat z+sat v)

/-- Round-2 audit: each saturated feedback term is restoring (same sign as its argument). -/
theorem sat_restoring (x : ℝ) : 0 ≤ x*sat x := by
  have h : 0 < 1+x^2 := by positivity
  unfold sat
  rw [← mul_div_assoc]
  exact div_nonneg (mul_self_nonneg x) h.le
def energy (z v : ℝ) := Real.log (1+z^2)/2+v^2/2

theorem saturation (x : ℝ) : -(1/2:ℝ) ≤ sat x ∧ sat x ≤ 1/2 := by
  have hh : 0<1+x^2 := by positivity
  unfold sat
  constructor
  · apply (le_div_iff₀ hh).mpr; nlinarith [sq_nonneg (x+1)]
  · apply (div_le_iff₀ hh).mpr; nlinarith [sq_nonneg (x-1)]

theorem kick_bounded (z v : ℝ) : -1≤kick z v ∧ kick z v≤1 := by
  obtain ⟨a,b⟩ := saturation z
  obtain ⟨c,d⟩ := saturation v
  unfold kick; constructor <;> linarith

theorem energy_nonnegative (z v : ℝ) : 0 ≤ energy z v := by
  have hl := Real.log_nonneg (show 1≤1+z^2 by linarith [sq_nonneg z])
  unfold energy; positivity

theorem energy_derivative (z v : ℝ → ℝ) (t : ℝ)
    (hz : HasDerivAt z (v t) t) (hv : HasDerivAt v (kick (z t) (v t)) t) :
    HasDerivAt (fun τ => energy (z τ) (v τ)) (-(v t)^2/(1+(v t)^2)) t := by
  have hh : 1+(z t)^2≠0 := by positivity
  have hd := ((((hz.pow 2).const_add 1).log hh).div_const 2).add ((hv.pow 2).div_const 2)
  convert hd using 1
  unfold kick sat
  field_simp
  ring

theorem dissipation_strict (v : ℝ) (hv : v≠0) : -v^2/(1+v^2)<0 := by
  exact div_neg_of_neg_of_pos (neg_lt_zero.mpr (sq_pos_of_ne_zero hv)) (by positivity)

def remaining (m : ℝ) := m-1/16
def impulse (m : ℝ) := Real.log (m/remaining m)
def velocity (v m : ℝ) := v+impulse m-1/32
def height (h v m : ℝ) := h+velocity v m/4

theorem dry_mass (m : ℝ) (hm : 1 ≤ m) : 7/8≤remaining m := by unfold remaining; linarith

theorem impulse_pos (m : ℝ) (hm : 1 ≤ m) : 0 < impulse m := by
  have hp : 0<remaining m := by unfold remaining; linarith
  apply Real.log_pos
  apply (one_lt_div hp).mpr
  unfold remaining; linarith

/-- Round-2 audit: one burn step can never add more than 1/15 normalized delta-v. -/
theorem impulse_le (m : ℝ) (hm : 1 ≤ m) : impulse m ≤ 1/15 := by
  have hp : 0 < remaining m := by unfold remaining; linarith
  have h1 := Real.log_le_sub_one_of_pos (show 0 < m / remaining m from div_pos (by linarith) hp)
  have h2 : m / remaining m - 1 ≤ 1/15 := by
    rw [div_sub_one hp.ne', div_le_iff₀ hp]
    unfold remaining
    linarith
  unfold impulse
  linarith

theorem descent_position (h v m : ℝ) : 4*(height h v m-h)=velocity v m := by
  unfold height; ring

end
end SafetyFoundry
#print axioms SafetyFoundry.dose_pos
#print axioms SafetyFoundry.dose_bounded
#print axioms SafetyFoundry.dose_scale_strict
#print axioms SafetyFoundry.bed_strict
#print axioms SafetyFoundry.ntcp_range
#print axioms SafetyFoundry.saturation
#print axioms SafetyFoundry.kick_bounded
#print axioms SafetyFoundry.energy_nonnegative
#print axioms SafetyFoundry.energy_derivative
#print axioms SafetyFoundry.dissipation_strict
#print axioms SafetyFoundry.dry_mass
#print axioms SafetyFoundry.impulse_pos
#print axioms SafetyFoundry.descent_position
#print axioms SafetyFoundry.depth_slope
#print axioms SafetyFoundry.buildup_slope_positive
#print axioms SafetyFoundry.ntcp_strict_mono
#print axioms SafetyFoundry.sat_restoring
#print axioms SafetyFoundry.impulse_le

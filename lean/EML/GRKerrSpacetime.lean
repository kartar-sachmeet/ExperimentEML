import EML.Compact
import Mathlib.Tactic

/-! Algebraic certificates for the coordinate contractions computed in Python.
Orientation in the ordered chart (t,r,χ,φ) has ε⁰¹²³ = -1/Σ. -/
namespace EML.GRKerr
noncomputable section

def even6 (r z : ℝ) := r^6-15*r^4*z^2+15*r^2*z^4-z^6
def odd6 (r z : ℝ) := 6*r^5*z-20*r^3*z^3+6*r*z^5
def sigma (r z : ℝ) := r^2+z^2
def tidal (r z s : ℝ) := 12*s^2*even6 r z/(sigma r z)^6
def pontryagin (r z s : ℝ) := 12*s^2*odd6 r z/(sigma r z)^6

theorem holomorphic_sixth (r z : ℝ) :
    ((r : ℂ)-(z : ℂ)*Complex.I)^6 =
    (even6 r z : ℂ)-(odd6 r z : ℂ)*Complex.I := by
  apply Complex.ext <;> simp [pow_succ, Complex.mul_re, Complex.mul_im, even6, odd6] <;> ring

theorem numerator_norm (r z : ℝ) : even6 r z ^2 + odd6 r z ^2 = sigma r z ^6 := by
  unfold even6 odd6 sigma; ring

theorem curvature_norm (r z s : ℝ) (h : sigma r z ≠ 0) :
    tidal r z s ^2 + pontryagin r z s ^2 = 144*s^4/(sigma r z)^6 := by
  unfold tidal pontryagin
  field_simp [h]
  linear_combination 144*s^4*(sigma r z)^6*(numerator_norm r z)

theorem even_nodes (r z : ℝ) :
    even6 r z = (r-z)*(r+z)*(r^2-4*r*z+z^2)*(r^2+4*r*z+z^2) := by
  unfold even6; ring

theorem odd_nodes (r z : ℝ) :
    odd6 r z = 2*r*z*(r^2-3*z^2)*(3*r^2-z^2) := by unfold odd6; ring

theorem parity_even (r z s : ℝ) : tidal r (-z) s = tidal r z s := by
  simp [tidal, even6, sigma]; ring

theorem parity_odd (r z s : ℝ) : pontryagin r (-z) s = -pontryagin r z s := by
  unfold pontryagin odd6 sigma; ring

theorem static_tidal (r s : ℝ) (hr : r ≠ 0) : tidal r 0 s = 12*s^2/r^6 := by
  simp [tidal, even6, sigma]; field_simp; ring

theorem static_parity (r s : ℝ) : pontryagin r 0 s = 0 := by simp [pontryagin,odd6]

def slope (d : ℝ) := d^2+2*d+3
def offset (d h : ℝ) := 2*d-4*h-2
def throatR (m d h : ℝ) := slope d*m+offset d h

def ricA (d : ℝ) := d^4+8*d^3+22*d^2+9
def ricB (d h : ℝ) := -4*d^2*h-12*d^2-8*d*h-8*d-20*h-12
def ricC (d h : ℝ) := 8*d^2-16*d*h+16*h^2+16*h+8
def kreA (d : ℝ) := d^4+50*d^2+16*d+9
def kreB (d h : ℝ) := -4*d^3+4*d^2*h+16*d^2-56*d*h-44*d-12*h-16
def kreC (d h : ℝ) := 12*d^2-16*d*h+8*d+16*h^2+16*h+12
def throatQ (m d h : ℝ) := ricA d*m^2+ricB d h*m+ricC d h
def throatK (m d h : ℝ) := kreA d*m^2+kreB d h*m+kreC d h

theorem throat_mass_unique (m d h : ℝ) :
    (throatR m d h-offset d h)/slope d = m := by
  have hs : 0 < slope d := by unfold slope; nlinarith [sq_nonneg (d+1)]
  unfold throatR; field_simp

theorem throat_ricci_elimination (m d h : ℝ) :
    slope d^2*(throatQ m d h-ricC d h) =
    ricA d*(throatR m d h-offset d h)^2+
    ricB d h*slope d*(throatR m d h-offset d h) := by unfold throatQ throatR; ring

theorem throat_kretsch_elimination (m d h : ℝ) :
    slope d^2*(throatK m d h-kreC d h) =
    kreA d*(throatR m d h-offset d h)^2+
    kreB d h*slope d*(throatR m d h-offset d h) := by unfold throatK throatR; ring

theorem spherical_ricci (m : ℝ) :
    throatQ m 0 0 - (throatR m 0 0)^2 = 4 := by
  unfold throatQ throatR slope offset ricA ricB ricC; ring

theorem spherical_kretsch (m : ℝ) :
    3*throatK m 0 0 = 3*throatR m 0 0 ^2-4*throatR m 0 0+16 := by
  unfold throatK throatR slope offset kreA kreB kreC; ring

theorem throat_regular (b a c : ℝ) (hb : 0<b) : 0 < sigma b (a*c) := by
  unfold sigma; positivity

theorem reflection_throat (p : ℝ → ℝ) (hp : ∀ w, p (-w) = -p w) : p 0 = 0 := by
  have h := hp 0
  rw [neg_zero] at h
  linarith

def delta (r a s : ℝ) := r^2-s*r+a^2

theorem ergo_gap (r c a s : ℝ) : delta r a s-(sigma r (a*c)-s*r)=a^2*(1-c^2) := by
  unfold delta sigma; ring

theorem ergo_order (r c a s : ℝ) (hc : c^2 ≤ 1) : sigma r (a*c)-s*r ≤ delta r a s := by
  have h := ergo_gap r c a s
  nlinarith [mul_nonneg (sq_nonneg a) (sub_nonneg.mpr hc)]

theorem horizon_product (r a s : ℝ) (h : delta r a s=0) : r^2+a^2=s*r := by
  unfold delta at h; linarith

theorem horizon_area (r a s : ℝ) (h : delta r a s=0) :
    4*Real.pi*(r^2+a^2)=4*Real.pi*s*r := by rw [horizon_product r a s h]; ring

theorem irreducible_mass_sq (r a s : ℝ) (h : delta r a s=0) :
    (4*Real.pi*(r^2+a^2))/(16*Real.pi) = s*r/4 := by
  rw [horizon_product r a s h]
  field_simp [Real.pi_ne_zero]; ring

theorem horizon_entropy (r a s : ℝ) (h : delta r a s=0) :
    (4*Real.pi*(r^2+a^2))/4=Real.pi*s*r := by
  rw [horizon_product r a s h]; ring

theorem horizon_velocity (r a s : ℝ) (h : delta r a s=0) :
    a/(r^2+a^2)=a/(s*r) := by rw [horizon_product r a s h]

theorem dragging_denominator (r c a s : ℝ) :
    (r^2+a^2)*sigma r (a*c)+s*r*a^2*(1-c^2) =
    (r^2+a^2)^2-a^2*(1-c^2)*delta r a s := by unfold sigma delta; ring

theorem dragging_horizon (r c a s : ℝ) (h : delta r a s=0) (hn : r^2+a^2 ≠ 0) :
    s*r*a/((r^2+a^2)^2-a^2*(1-c^2)*delta r a s)=a/(r^2+a^2) := by
  rw [h, ← horizon_product r a s h]; simp; field_simp; ring

def sixthTree (t : Tree) := Compact.squareTree (Compact.cubeTree t)
theorem sixth_tree (t : Tree) (e : Env) (ht : t.eval e ≠ 0)
    (hg : Complex.exp 1-Complex.log (t.eval e) ≠ 0)
    (hc : Complex.exp 1-Complex.log (t.eval e^3) ≠ 0) :
    (sixthTree t).eval e = t.eval e^6 := by
  have hsq := Compact.squareTree_eval t e ht hg
  have hsn : (Compact.squareTree t).eval e ≠ 0 := by rw [hsq]; exact pow_ne_zero _ ht
  have cube : (Compact.cubeTree t).eval e = t.eval e^3 := by
    rw [Compact.cubeTree, Compact.mulTree_eval _ _ e ht hsn hg, hsq]; ring
  have hn : (Compact.cubeTree t).eval e ≠ 0 := by rw [cube]; exact pow_ne_zero _ ht
  unfold sixthTree
  rw [Compact.squareTree_eval _ e hn (by rwa [cube]), cube]; ring

def horizonTree (spin mass radius : Tree) :=
  Compact.divTree spin (Compact.mulTree mass radius)

theorem horizon_tree (t m r : Tree) (e : Env)
    (ht : t.eval e ≠ 0) (hm : m.eval e ≠ 0) (hr : r.eval e ≠ 0)
    (gm : Complex.exp 1-Complex.log (m.eval e) ≠ 0)
    (gp : Complex.exp 1-Complex.log (m.eval e*r.eval e) ≠ 0) :
    (horizonTree t m r).eval e=t.eval e/(m.eval e*r.eval e) := by
  have h := Compact.mulTree_eval m r e hm hr gm
  unfold horizonTree
  rw [Compact.divTree_eval _ _ e ht (by rw [h]; exact mul_ne_zero hm hr) (by rwa [h]), h]

end
end EML.GRKerr
#print axioms EML.GRKerr.holomorphic_sixth
#print axioms EML.GRKerr.numerator_norm
#print axioms EML.GRKerr.curvature_norm
#print axioms EML.GRKerr.even_nodes
#print axioms EML.GRKerr.odd_nodes
#print axioms EML.GRKerr.parity_even
#print axioms EML.GRKerr.parity_odd
#print axioms EML.GRKerr.static_tidal
#print axioms EML.GRKerr.static_parity
#print axioms EML.GRKerr.throat_mass_unique
#print axioms EML.GRKerr.throat_ricci_elimination
#print axioms EML.GRKerr.throat_kretsch_elimination
#print axioms EML.GRKerr.spherical_ricci
#print axioms EML.GRKerr.spherical_kretsch
#print axioms EML.GRKerr.throat_regular
#print axioms EML.GRKerr.ergo_gap
#print axioms EML.GRKerr.ergo_order
#print axioms EML.GRKerr.horizon_product
#print axioms EML.GRKerr.horizon_area
#print axioms EML.GRKerr.horizon_velocity
#print axioms EML.GRKerr.dragging_denominator
#print axioms EML.GRKerr.dragging_horizon
#print axioms EML.GRKerr.sixth_tree
#print axioms EML.GRKerr.horizon_tree
#print axioms EML.GRKerr.reflection_throat
#print axioms EML.GRKerr.irreducible_mass_sq
#print axioms EML.GRKerr.horizon_entropy

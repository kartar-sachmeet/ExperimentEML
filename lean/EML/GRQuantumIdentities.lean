import EML.Compact
import Mathlib.Analysis.Calculus.Deriv.ZPow
import Mathlib.Data.Matrix.Notation
import Mathlib.Tactic

/-! Algebraic certificates for the independently tensor-derived sectional curvatures
of static spherical metrics. The differential-geometric reduction is checked in
Python. Geometrized units, mass length s = 2M, and coordinate time at infinity. -/
namespace EML.GRQuantum
noncomputable section

-- Sectional curvatures of planes tr, tθ=tφ, rθ=rφ, θφ respectively.
def scalarR (A B C D : ℝ) := 2*(A+2*B+2*C+D)
def ric2 (A B C D : ℝ) := (A+2*B)^2+(A+2*C)^2+2*(B+C+D)^2
def kretsch (A B C D : ℝ) := 4*(A^2+2*B^2+2*C^2+D^2)
def weyl2 (A B C D : ℝ) := 4/3*(A-B-C+D)^2

theorem sectional_decomposition (A B C D : ℝ) :
    kretsch A B C D = weyl2 A B C D + 2*ric2 A B C D - (scalarR A B C D)^2/3 := by
  unfold kretsch weyl2 ric2 scalarR; ring

-- x=s/r³, y=q²/r⁴, l=Λ/3.
theorem charged_scalar (x y l : ℝ) :
    scalarR (x-3*y+l) (-x/2+y+l) (-x/2+y+l) (x-y+l) = 12*l := by
  unfold scalarR; ring

theorem charged_traceless (x y l : ℝ) :
    ric2 (x-3*y+l) (-x/2+y+l) (-x/2+y+l) (x-y+l) - (12*l)^2/4 = 4*y^2 := by
  unfold ric2; ring

theorem charged_kretschmann (x y l : ℝ) :
    kretsch (x-3*y+l) (-x/2+y+l) (-x/2+y+l) (x-y+l) =
    12*(x-2*y)^2+8*y^2+24*l^2 := by unfold kretsch; ring

theorem charged_weyl (x y l : ℝ) :
    weyl2 (x-3*y+l) (-x/2+y+l) (-x/2+y+l) (x-y+l) = 12*(x-2*y)^2 := by
  unfold weyl2; ring

theorem conformal_balance (s q r : ℝ) (hr : r ≠ 0) (h : s*r=2*q^2) :
    12*(s/r^3-2*q^2/r^4)^2 = 0 := by
  have hz : s/r^3-2*q^2/r^4=0 := by field_simp; rw [← h]; ring
  rw [hz]; norm_num

-- Throat x=1/a², y=s/a³. These expressions extend through a=s.
theorem throat_scalar (x y : ℝ) : scalarR (-y/2) 0 (y-x) x = 3*y-2*x := by
  unfold scalarR; ring

theorem throat_ricci_syzygy (x y : ℝ) :
    2*ric2 (-y/2) 0 (y-x) x - (scalarR (-y/2) 0 (y-x) x)^2 = 4*x^2 := by
  unfold ric2 scalarR; ring

theorem throat_kretsch_syzygy (x y : ℝ) :
    3*kretsch (-y/2) 0 (y-x) x =
    3*(scalarR (-y/2) 0 (y-x) x)^2-4*x*(scalarR (-y/2) 0 (y-x) x)+16*x^2 := by
  unfold kretsch scalarR; ring

theorem throat_positive (a s : ℝ) (ha : 0<a) :
    0 < kretsch (-(s/a^3)/2) 0 (s/a^3-1/a^2) (1/a^2) := by
  unfold kretsch
  positivity

theorem throat_scaled_limit (a s : ℝ) (ha : a ≠ 0) :
    a^6 * kretsch (-(s/a^3)/2) 0 (s/a^3-1/a^2) (1/a^2) =
    9*s^2-16*s*a+12*a^2 := by unfold kretsch; field_simp; ring

theorem photon_impact (s : ℝ) (hs : s ≠ 0) :
    (3*s/2)^2/(1-s/(3*s/2)) = 27*s^2/4 := by
  have hr : s/(3*s/2) = 2/3 := by field_simp; ring
  rw [hr]; ring

theorem photon_lyapunov (a s : ℝ) (hs : s ≠ 0) :
    ((4/(27*s^2))*(1-4*a^2/(9*s^2)))*(27*s^2/4) + 4*a^2/(9*s^2) = 1 := by
  field_simp; ring

theorem throat_photon_instability (a s : ℝ) (ha : 0<a) (h1 : s<a) (h2 : 3*s<2*a) :
    0 < (a-s)*(2*a-3*s)/(2*a^4) := by
  exact div_pos (mul_pos (sub_pos.mpr h1) (sub_pos.mpr h2)) (by positivity)

theorem photon_stationary (s R : ℝ) (hR : R ≠ 0) :
    HasDerivAt (fun z : ℝ => z^(-2 : ℤ)-s*z^(-3 : ℤ)) ((3*s-2*R)/R^4) R := by
  convert (hasDerivAt_zpow (-2) R (Or.inl hR)).sub
    ((hasDerivAt_zpow (-3) R (Or.inl hR)).const_mul s) using 1
  norm_num [zpow_neg, zpow_ofNat]; field_simp; ring

theorem throat_singular_bound (a s : ℝ) (ha : a ≠ 0) :
    11*s^2 ≤ 3*a^6*kretsch (-(s/a^3)/2) 0 (s/a^3-1/a^2) (1/a^2) := by
  rw [mul_assoc, throat_scaled_limit a s ha]
  nlinarith [sq_nonneg (6*a-4*s)]

theorem redshift_chain (f g h : ℝ) (hf : 0 ≤ f) (hg : 0 < g) :
    Real.sqrt (f/g)*Real.sqrt (g/h)=Real.sqrt (f/h) := by
  rw [← Real.sqrt_mul (div_nonneg hf hg.le)]
  congr 1
  field_simp

def crossRatio (b : ℝ) := (1+b)/(1-b)

theorem rapidity_product (u v : ℝ) (hu : 1-u ≠ 0) (hv : 1-v ≠ 0)
    (hd : 1+u*v ≠ 0) :
    crossRatio ((u+v)/(1+u*v)) = crossRatio u * crossRatio v := by
  have h : 1+u*v-(u+v) ≠ 0 := by
    convert mul_ne_zero hu hv using 1; ring
  unfold crossRatio
  field_simp
  ring

theorem rapidity_eml (u v : ℝ) (hu : 1-u ≠ 0) (hv : 1-v ≠ 0)
    (hd : 1+u*v ≠ 0) (hp : 0<crossRatio u) (hq : 0<crossRatio v) :
    eml 1 (crossRatio ((u+v)/(1+u*v)) : ℝ) =
    eml 1 (crossRatio u : ℝ) + eml 1 (crossRatio v : ℝ) - Complex.exp 1 := by
  rw [rapidity_product u v hu hv hd]
  unfold eml
  rw [← Complex.ofReal_log (mul_pos hp hq).le, ← Complex.ofReal_log hp.le,
      ← Complex.ofReal_log hq.le, Real.log_mul hp.ne' hq.ne', Complex.ofReal_add]
  ring

theorem doppler_composition (u v : ℝ) (hu : 1-u ≠ 0) (hv : 1-v ≠ 0)
    (hd : 1+u*v ≠ 0) (hp : 0 ≤ crossRatio u) :
    Real.sqrt (crossRatio ((u+v)/(1+u*v))) =
    Real.sqrt (crossRatio u)*Real.sqrt (crossRatio v) := by
  rw [rapidity_product u v hu hv hd, Real.sqrt_mul hp]

def bose (u : ℂ) := (Complex.exp u-1)⁻¹
def fermi (u : ℂ) := (Complex.exp u+1)⁻¹

theorem horizon_doubling (u : ℂ) (hm : Complex.exp u-1 ≠ 0)
    (hp : Complex.exp u+1 ≠ 0) : bose u-fermi u=2*bose (u+u) := by
  have h : Complex.exp u * Complex.exp u-1 ≠ 0 := by
    convert mul_ne_zero hm hp using 1; ring
  unfold bose fermi
  rw [Complex.exp_add]
  field_simp
  ring

theorem pauli_partition (u : ℂ) (hm : Complex.exp u-1 ≠ 0)
    (hp : Complex.exp u+1 ≠ 0) : bose u*(1-fermi u)=Complex.exp u*bose (u+u) := by
  have h : Complex.exp u * Complex.exp u-1 ≠ 0 := by
    convert mul_ne_zero hm hp using 1; ring
  unfold bose fermi
  rw [Complex.exp_add]
  field_simp
  ring

theorem particle_hole (u : ℂ) (hp : Complex.exp u+1 ≠ 0) : fermi (-u)+fermi u=1 := by
  unfold fermi
  rw [Complex.exp_neg]
  have he := Complex.exp_ne_zero u
  have h : 1+Complex.exp u ≠ 0 := by rwa [add_comm]
  field_simp
  ring

theorem thermal_coth (u : ℂ) (hm : Complex.exp u-1 ≠ 0) :
    1+2*bose u=(Complex.exp u+1)/(Complex.exp u-1) := by unfold bose; field_simp; ring

theorem squeeze_occupation (r u : ℝ) (h : Real.tanh r = Real.exp (-u/2)) :
    Real.sinh r ^ 2 * (Real.exp u - 1) = 1 := by
  have he : Real.exp (-u/2)^2 * Real.exp u = 1 := by
    rw [sq, ← Real.exp_add, ← Real.exp_add]; convert Real.exp_zero using 1; ring
  have hc := (Real.cosh_pos r).ne'
  rw [Real.tanh_eq_sinh_div_cosh, div_eq_iff hc] at h
  have hh := Real.cosh_sq_sub_sinh_sq r
  have hsq : Real.sinh r ^ 2 * Real.exp u = Real.cosh r ^ 2 := by
    rw [h,mul_pow]; calc
      _ = Real.cosh r ^ 2 * (Real.exp (-u/2)^2 * Real.exp u) := by ring
      _ = _ := by rw [he,mul_one]
  nlinarith

def boseDen (t : Tree) : Tree := .eml t (.eml .one .one)
def boseTree (t : Tree) := Compact.reciprocalTree (boseDen t)
def fermiTree (t : Tree) := Compact.reciprocalTree (Compact.expPlusOneTree t)

theorem boseDen_eval (t : Tree) (e : Env) : (boseDen t).eval e = Complex.exp (t.eval e)-1 := by
  simp [boseDen, Tree.eval, eml]

theorem horizon_tree_doubling (t : Tree) (e : Env)
    (hn : (boseDen t).eval e ≠ 0) (hp : (Compact.expPlusOneTree t).eval e ≠ 0)
    (gn : Complex.exp 1-Complex.log ((boseDen t).eval e) ≠ 0)
    (gp : Complex.exp 1-Complex.log ((Compact.expPlusOneTree t).eval e) ≠ 0) :
    (boseTree t).eval e - (fermiTree t).eval e = 2*bose (t.eval e+t.eval e) := by
  unfold boseTree fermiTree
  rw [Compact.reciprocalTree_eval _ e hn gn, Compact.reciprocalTree_eval _ e hp gp,
      boseDen_eval, Compact.expPlusOneTree_eval]
  rw [boseDen_eval] at hn
  rw [Compact.expPlusOneTree_eval] at hp
  exact horizon_doubling _ hn hp

theorem compact_horizon_doubling (t : Tree) (e : Env) (ht : t.eval e ≠ 0)
    (h2 : Complex.exp 1-Complex.log (Compact.twoNineTree.eval e) ≠ 0)
    (hm : Complex.exp (t.eval e)-1 ≠ 0) (hp : Complex.exp (t.eval e)+1 ≠ 0)
    (hn : (Compact.expTwoMinusOneTree t).eval e ≠ 0)
    (hg : Complex.exp 1-Complex.log ((Compact.expTwoMinusOneTree t).eval e) ≠ 0) :
    (Compact.divTree Compact.twoNineTree (Compact.expTwoMinusOneTree t)).eval e =
    bose (t.eval e)-fermi (t.eval e) := by
  rw [Compact.divTree_eval _ _ e (by rw [Compact.twoNineTree_eval]; norm_num) hn hg, Compact.twoNineTree_eval]
  change 2/(boseDen (Compact.mulTree Compact.twoNineTree t)).eval e = _
  rw [boseDen_eval, Compact.mulTree_eval _ _ e (by rw [Compact.twoNineTree_eval]; norm_num) ht h2,
    Compact.twoNineTree_eval, horizon_doubling _ hm hp, two_mul]
  rfl

theorem fermi_tree_defined (t : Tree) (e : Env) (ht : t.Defined e)
    (hn : (Compact.expPlusOneTree t).eval e ≠ 0)
    (hg : Complex.exp 1-Complex.log ((Compact.expPlusOneTree t).eval e) ≠ 0) :
    (fermiTree t).Defined e :=
  Compact.reciprocalTree_defined _ e (Compact.expPlusOneTree_defined t e ht) hn hg

theorem fermi_tree_reflection (t v : Tree) (e : Env) (hv : v.eval e = -t.eval e)
    (hn : (Compact.expPlusOneTree t).eval e ≠ 0) (hn' : (Compact.expPlusOneTree v).eval e ≠ 0)
    (hg : Complex.exp 1-Complex.log ((Compact.expPlusOneTree t).eval e) ≠ 0)
    (hg' : Complex.exp 1-Complex.log ((Compact.expPlusOneTree v).eval e) ≠ 0) :
    (fermiTree v).eval e + (fermiTree t).eval e = 1 := by
  unfold fermiTree
  rw [Compact.reciprocalTree_eval _ e hn' hg', Compact.reciprocalTree_eval _ e hn hg,
      Compact.expPlusOneTree_eval, Compact.expPlusOneTree_eval, hv]
  rw [Compact.expPlusOneTree_eval] at hn
  exact particle_hole _ hn

theorem squeeze_amplification (r u : ℝ) (h : Real.tanh r = Real.exp (-u/2)) :
    Real.cosh r^2 * (Real.exp u - 1) = Real.exp u := by
  have hs := squeeze_occupation r u h
  have hc := Real.cosh_sq_sub_sinh_sq r
  linear_combination hs + (Real.exp u-1)*hc

theorem fermi_half_tanh (t : ℝ) :
    1-2/(Real.exp (t+t)+1)=Real.tanh t := by
  have he := Real.exp_pos t
  rw [Real.tanh_eq_sinh_div_cosh, Real.sinh_eq, Real.cosh_eq, Real.exp_neg, Real.exp_add]
  field_simp
  ring

theorem surface_gravity (s q l r : ℝ) (hr : r ≠ 0)
    (h : 1-s/r+q^2/r^2-l*r^2=0) :
    (s/r^2-2*q^2/r^3-2*l*r)/2 = (1-q^2/r^2-3*l*r^2)/(2*r) := by
  field_simp [hr] at h ⊢
  linear_combination (norm := ring_nf) (-2*r^4)*h

theorem weyl_translation (a x : ℝ) (ψ : ℝ → ℂ) :
    (fun y : ℝ => (y : ℂ) * ψ (y-a)) (x+a) =
      (x : ℂ)*ψ x + (a : ℂ)*ψ x := by simp [add_mul]

abbrev Spin := Matrix (Fin 2) (Fin 2) ℂ
def boost (c s : ℂ) : Spin := !![c,s;s,c]
def rotor (c s : ℂ) : Spin := !![c,-s;s,c]
def plusProjector : Spin := !![1/2,1/2;1/2,1/2]

theorem boost_composition (c s d t : ℂ) :
    boost c s * boost d t = boost (c*d+s*t) (c*t+s*d) := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [boost, Matrix.mul_apply, Fin.sum_univ_two] <;> ring

theorem rotor_projector (c s : ℂ) :
    boost c s * plusProjector = (c+s) • plusProjector := by
  ext i j; fin_cases i <;> fin_cases j <;>
    simp [boost, plusProjector, Matrix.mul_apply, Fin.sum_univ_two] <;> ring

theorem rotor_boost_commutator (c s d t : ℂ) :
    rotor c s * boost d t - boost d t * rotor c s = !![-2*s*t,0;0,2*s*t] := by
  ext i j; fin_cases i <;> fin_cases j <;>
    simp [boost, rotor, Matrix.mul_apply, Fin.sum_univ_two] <;> ring

theorem rotor_determinant (c s : ℂ) (h : c^2+s^2=1) : (rotor c s).det = 1 := by
  simp [rotor, Matrix.det_fin_two]
  linear_combination h

theorem angle_projector (c s : ℂ) :
    rotor c s * !![1,Complex.I;-Complex.I,1] =
    (c+s*Complex.I) • !![1,Complex.I;-Complex.I,1] := by
  ext i j; fin_cases i <;> fin_cases j <;>
    simp [rotor, Matrix.mul_apply, Fin.sum_univ_two, add_mul, mul_assoc]
  ring

end
end EML.GRQuantum

#print axioms EML.GRQuantum.sectional_decomposition
#print axioms EML.GRQuantum.charged_scalar
#print axioms EML.GRQuantum.charged_traceless
#print axioms EML.GRQuantum.charged_kretschmann
#print axioms EML.GRQuantum.charged_weyl
#print axioms EML.GRQuantum.conformal_balance
#print axioms EML.GRQuantum.throat_scalar
#print axioms EML.GRQuantum.throat_ricci_syzygy
#print axioms EML.GRQuantum.throat_kretsch_syzygy
#print axioms EML.GRQuantum.throat_positive
#print axioms EML.GRQuantum.throat_scaled_limit
#print axioms EML.GRQuantum.photon_impact
#print axioms EML.GRQuantum.photon_lyapunov
#print axioms EML.GRQuantum.throat_photon_instability
#print axioms EML.GRQuantum.photon_stationary
#print axioms EML.GRQuantum.throat_singular_bound
#print axioms EML.GRQuantum.redshift_chain
#print axioms EML.GRQuantum.rapidity_product
#print axioms EML.GRQuantum.rapidity_eml
#print axioms EML.GRQuantum.doppler_composition
#print axioms EML.GRQuantum.horizon_doubling
#print axioms EML.GRQuantum.pauli_partition
#print axioms EML.GRQuantum.particle_hole
#print axioms EML.GRQuantum.thermal_coth
#print axioms EML.GRQuantum.squeeze_occupation
#print axioms EML.GRQuantum.boseDen_eval
#print axioms EML.GRQuantum.horizon_tree_doubling
#print axioms EML.GRQuantum.fermi_tree_defined
#print axioms EML.GRQuantum.fermi_tree_reflection
#print axioms EML.GRQuantum.squeeze_amplification
#print axioms EML.GRQuantum.fermi_half_tanh
#print axioms EML.GRQuantum.surface_gravity
#print axioms EML.GRQuantum.weyl_translation
#print axioms EML.GRQuantum.boost_composition
#print axioms EML.GRQuantum.rotor_projector
#print axioms EML.GRQuantum.rotor_boost_commutator
#print axioms EML.GRQuantum.rotor_determinant
#print axioms EML.GRQuantum.angle_projector
#print axioms EML.GRQuantum.compact_horizon_doubling

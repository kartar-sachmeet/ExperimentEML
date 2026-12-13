import EML.Compact
import Mathlib.Tactic

/-! Algebraic certificates for the Cartesian tensor reductions independently computed
from the Levi-Civita connection. Curvature numerators use t>0; BR uses the Weyl
tensor and its left dual, without a factor 1/4. -/
namespace EML.GRWaveBKL
noncomputable section
open scoped ComplexConjugate

theorem brinkmann_determinant (h : ℝ) :
    Matrix.det !![-1+2*h,0,0,-2*h; 0,1,0,0; 0,0,1,0; -2*h,0,0,1+2*h] = -1 := by
  rw [Matrix.det_succ_row_zero, Fin.sum_univ_four]
  simp only [Matrix.det_fin_three]
  change (-1:ℝ)^0 * (-1+2*h) *
    (1*1*(1+2*h)-1*0*0-0*0*(1+2*h)+0*0*0+0*0*0-0*1*0) +
    (-1)^1 * 0 * _ + (-1)^2 * 0 * _ + (-1)^3 * (-2*h) *
    (0*0*0-0*1*0-1*0*0+1*1*(-2*h)+0*0*0-0*0*(-2*h)) = -1
  ring

/-- Contraction of (-1,0,0,1) with the inverse Cartesian metric. -/
def nullNorm (h : ℝ) := (-1-2*h) - 2*(-2*h) + (1-2*h)

theorem null_covector (h : ℝ) : nullNorm h = 0 := by unfold nullNorm; ring

theorem transverse_laplacian (a b x ρ : ℝ) :
    (a+b*x+ρ) + (-a-b*x+ρ) = 2*ρ := by ring

theorem vacuum_ricci_component (i j : ℝ) : -(2*(0:ℝ))*i*j = 0 := by ring

theorem scalar_vanishes (h ρ : ℝ) : -2*ρ*nullNorm h = 0 := by rw [null_covector]; ring

theorem ricci_square_vanishes (h ρ : ℝ) : (2*ρ)^2*(nullNorm h)^2 = 0 := by
  rw [null_covector]; ring

/-- On k∧dx and k∧dy the induced bivector metric is (k·k) times the identity. -/
theorem kretschmann_vanishes (h a b c : ℝ) :
    4*(a^2+2*b^2+c^2)*(nullNorm h)^2 = 0 := by rw [null_covector]; ring

/-- Antisymmetric transverse rotation in the left dual. -/
theorem pontryagin_vanishes (a b c : ℝ) :
    a*b+b*c-(b*a+c*b) = 0 := by ring

/-- Raised curvature operator restricted to tx, ty, xz, yz. The tz and xy
slots vanish. The same transverse Hessian occupies all four signed blocks. -/
def waveOperator (a b c : ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  !![a,b,-a,-b; b,c,-b,-c; a,b,-a,-b; b,c,-b,-c]

theorem raised_curvature_nilpotent (a b c : ℝ) :
    waveOperator a b c * waveOperator a b c = 0 := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    norm_num [waveOperator, Matrix.mul_apply, Fin.sum_univ_four,
      Matrix.cons_val_two, Matrix.cons_val_three, Matrix.vecHead, Matrix.vecTail]

/-- The ordinary dual and the identity are both choices of D. Thus both
quadratic scalar contractions vanish regardless of the transverse trace. -/
theorem dual_curvature_trace (a b c : ℝ) (D : Matrix (Fin 4) (Fin 4) ℝ) :
    Matrix.trace ((D * waveOperator a b c) * waveOperator a b c) = 0 := by
  rw [Matrix.mul_assoc, raised_curvature_nilpotent, Matrix.mul_zero, Matrix.trace_zero]

theorem tidal_tracefree (a b x : ℝ) : (a+b*x)+(-a-b*x)=0 := by ring

theorem bel_robinson_contraction (p q : ℝ) :
    (p^2+2*q^2+(-p)^2)+(q^2+2*p^2+(-q)^2) = 4*(p^2+q^2) := by ring

theorem bel_robinson_positive (p q : ℝ) (h : p ≠ 0 ∨ q ≠ 0) : 0 < 4*(p^2+q^2) := by
  rcases h with h|h
  · nlinarith [sq_pos_of_ne_zero h,sq_nonneg q]
  · nlinarith [sq_pos_of_ne_zero h,sq_nonneg p]

theorem polarization_rotation (c s p q : ℝ) (h : c^2+s^2=1) :
    (c*p-s*q)^2+(s*p+c*q)^2=p^2+q^2 := by linear_combination (p^2+q^2)*h

/-- z is transverse position, a is the spin-2 amplitude and b the spin-3 amplitude. -/
theorem helicity_covariance (r a b z : ℂ) (hr : Complex.normSq r = 1) :
    r^2*a + r^3*b*conj (r*z) = r^2*(a+b*conj z) := by
  have h : r * conj r = 1 := by rw [Complex.mul_conj,hr]; simp
  rw [map_mul]
  calc
    _ = r^2*a + r^2*b*conj z*(r*conj r) := by ring
    _ = _ := by rw [h]; ring

theorem helicity_energy_invariant (r a b z : ℂ) (hr : Complex.normSq r = 1) :
    Complex.normSq (r^2*a + r^3*b*conj (r*z)) = Complex.normSq (a+b*conj z) := by
  rw [helicity_covariance r a b z hr, map_mul, map_pow, hr]; ring

def s1 (a b c : ℝ) := a+b+c
def s2 (a b c : ℝ) := a*b+b*c+a*c
def s3 (a b c : ℝ) := a*b*c
def q2 (a b c : ℝ) := a^2+b^2+c^2
def kNum (a b c : ℝ) :=
  4*((a*(a-1))^2+(b*(b-1))^2+(c*(c-1))^2+(a*b)^2+(b*c)^2+(a*c)^2)
def symK (s d f : ℝ) := 4*s^4-8*s^3-16*s^2*d+4*s^2+24*s*d+8*s*f+12*d^2-8*d-24*f

theorem symmetric_square (a b c : ℝ) : q2 a b c = (s1 a b c)^2-2*s2 a b c := by
  unfold q2 s1 s2; ring

theorem scalar_off_shell (a b c : ℝ) :
    q2 a b c+(s1 a b c)^2-2*s1 a b c = 2*(s1 a b c)^2-2*s1 a b c-2*s2 a b c := by
  rw [symmetric_square]; ring

theorem ricci_squared_off_shell (a b c : ℝ) :
    (q2 a b c-s1 a b c)^2+q2 a b c*(s1 a b c-1)^2 =
    2*(s1 a b c)^4-4*(s1 a b c)^3-6*(s1 a b c)^2*s2 a b c+2*(s1 a b c)^2+
    8*s1 a b c*s2 a b c+4*(s2 a b c)^2-2*s2 a b c := by rw [symmetric_square]; ring

theorem kretschmann_off_shell (a b c : ℝ) :
    kNum a b c = symK (s1 a b c) (s2 a b c) (s3 a b c) := by
  unfold kNum symK s1 s2 s3; ring

theorem stiff_curvature (a b c φ : ℝ) (hs : s1 a b c = 1) (hq : q2 a b c = 1-φ^2) :
    kNum a b c = 3*φ^4-16*s3 a b c := by
  have hd : s2 a b c = φ^2/2 := by linarith [symmetric_square a b c, show (s1 a b c)^2=1 by rw [hs]; norm_num]
  rw [kretschmann_off_shell,hs,hd]; unfold symK; ring

theorem vacuum_cubic (a b c : ℝ) (hs : s1 a b c=1) (hd : s2 a b c=0) :
    kNum a b c = -16*s3 a b c := by rw [kretschmann_off_shell,hs,hd]; unfold symK; ring

theorem vacuum_ricci (a b c : ℝ) (hs : s1 a b c=1) (hd : s2 a b c=0) :
    s1 a b c-q2 a b c=0 ∧ ∀ p : ℝ, p*(s1 a b c-1)=0 := by
  rw [symmetric_square, hs,hd]; norm_num

theorem kretschmann_nonnegative (a b c : ℝ) : 0 ≤ kNum a b c := by unfold kNum; positivity

theorem cubic_nonpositive (a b c : ℝ) (hs : s1 a b c=1) (hd : s2 a b c=0) :
    s3 a b c ≤ 0 := by linarith [vacuum_cubic a b c hs hd, kretschmann_nonnegative a b c]

theorem flat_iff_product_zero (a b c : ℝ) (hs : s1 a b c=1) (hd : s2 a b c=0) :
    kNum a b c=0 ↔ a*b*c=0 := by
  rw [vacuum_cubic a b c hs hd]; unfold s3; constructor <;> intro h <;> linarith

theorem milne_axes (a b c : ℝ) (hs : s1 a b c=1) (hd : s2 a b c=0) :
    kNum a b c=0 ↔ (a=1 ∧ b=0 ∧ c=0) ∨ (a=0 ∧ b=1 ∧ c=0) ∨ (a=0 ∧ b=0 ∧ c=1) := by
  rw [flat_iff_product_zero a b c hs hd]
  unfold s1 at hs
  unfold s2 at hd
  constructor
  · intro h
    rcases mul_eq_zero.mp h with hab|hc
    · rcases mul_eq_zero.mp hab with ha|hb
      · subst a; simp at hd; rcases hd with hb|hc <;> subst_vars <;> simp_all
      · subst b; simp at hd; rcases hd with ha|hc <;> subst_vars <;> simp_all
    · subst c; simp at hd; rcases hd with ha|hb <;> subst_vars <;> simp_all
  · rintro (⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩) <;> norm_num

def den (u : ℝ) := 1+u+u^2
def p1 (u : ℝ) := -u/den u
def p2 (u : ℝ) := (1+u)/den u
def p3 (u : ℝ) := u*(1+u)/den u

theorem denominator_positive (u : ℝ) : 0 < den u := by unfold den; nlinarith [sq_nonneg (u+1/2)]

theorem bkl_sum (u : ℝ) : p1 u+p2 u+p3 u=1 := by
  unfold p1 p2 p3; field_simp [(denominator_positive u).ne']; unfold den; ring

theorem bkl_sphere (u : ℝ) : (p1 u)^2+(p2 u)^2+(p3 u)^2=1 := by
  unfold p1 p2 p3; field_simp [(denominator_positive u).ne']; unfold den; ring

theorem inversion_permutation (u : ℝ) (hu : u ≠ 0) :
    p1 u⁻¹=p1 u ∧ p2 u⁻¹=p3 u ∧ p3 u⁻¹=p2 u := by
  have h : den u⁻¹=den u/u^2 := by unfold den; field_simp; ring
  unfold p1 p2 p3
  rw [h]
  constructor
  · field_simp [hu, (denominator_positive u).ne']; ring
  constructor <;> field_simp [hu, (denominator_positive u).ne'] <;> ring

theorem epoch_decrement (u : ℝ) : s1 (p1 (u-1)) (p2 (u-1)) (p3 (u-1))=1 ∧
    q2 (p1 (u-1)) (p2 (u-1)) (p3 (u-1))=1 := ⟨bkl_sum _,bkl_sphere _⟩

theorem era_inversion (u : ℝ) : s1 (p1 (u-1)⁻¹) (p2 (u-1)⁻¹) (p3 (u-1)⁻¹)=1 ∧
    q2 (p1 (u-1)⁻¹) (p2 (u-1)⁻¹) (p3 (u-1)⁻¹)=1 := ⟨bkl_sum _,bkl_sphere _⟩

/-- The difference gadget used by both the retarded clock and the epoch update. -/
theorem retarded_clock_tree (env : Env) (ht : env 0 ≠ 0)
    (hl : -Real.pi < (env 1).im) (hh : (env 1).im ≤ Real.pi) :
    (Arithmetic.differenceTree (.var 0) (.var 1)).eval env = env 0-env 1 :=
  Arithmetic.differenceTree_eval_strip _ _ env ht hl hh

theorem epoch_decrement_tree (env : Env) (hu : env 0 ≠ 0) :
    (Arithmetic.differenceTree (.var 0) .one).eval env = env 0-1 :=
  Arithmetic.differenceTree_eval_strip _ _ env hu (by simp [Tree.eval,Real.pi_pos])
    (by simp [Tree.eval,Real.pi_pos.le])

end
end EML.GRWaveBKL

#print axioms EML.GRWaveBKL.brinkmann_determinant
#print axioms EML.GRWaveBKL.null_covector
#print axioms EML.GRWaveBKL.transverse_laplacian
#print axioms EML.GRWaveBKL.vacuum_ricci_component
#print axioms EML.GRWaveBKL.scalar_vanishes
#print axioms EML.GRWaveBKL.ricci_square_vanishes
#print axioms EML.GRWaveBKL.kretschmann_vanishes
#print axioms EML.GRWaveBKL.pontryagin_vanishes
#print axioms EML.GRWaveBKL.tidal_tracefree
#print axioms EML.GRWaveBKL.bel_robinson_contraction
#print axioms EML.GRWaveBKL.bel_robinson_positive
#print axioms EML.GRWaveBKL.polarization_rotation
#print axioms EML.GRWaveBKL.helicity_covariance
#print axioms EML.GRWaveBKL.helicity_energy_invariant
#print axioms EML.GRWaveBKL.symmetric_square
#print axioms EML.GRWaveBKL.scalar_off_shell
#print axioms EML.GRWaveBKL.ricci_squared_off_shell
#print axioms EML.GRWaveBKL.kretschmann_off_shell
#print axioms EML.GRWaveBKL.stiff_curvature
#print axioms EML.GRWaveBKL.vacuum_cubic
#print axioms EML.GRWaveBKL.vacuum_ricci
#print axioms EML.GRWaveBKL.kretschmann_nonnegative
#print axioms EML.GRWaveBKL.cubic_nonpositive
#print axioms EML.GRWaveBKL.flat_iff_product_zero
#print axioms EML.GRWaveBKL.milne_axes
#print axioms EML.GRWaveBKL.denominator_positive
#print axioms EML.GRWaveBKL.bkl_sum
#print axioms EML.GRWaveBKL.bkl_sphere
#print axioms EML.GRWaveBKL.inversion_permutation
#print axioms EML.GRWaveBKL.epoch_decrement
#print axioms EML.GRWaveBKL.era_inversion
#print axioms EML.GRWaveBKL.retarded_clock_tree
#print axioms EML.GRWaveBKL.epoch_decrement_tree
#print axioms EML.GRWaveBKL.raised_curvature_nilpotent
#print axioms EML.GRWaveBKL.dual_curvature_trace

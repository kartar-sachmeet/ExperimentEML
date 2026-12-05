import Mathlib.Tactic

namespace EML.IntegratorAlgebra

noncomputable section

set_option maxHeartbeats 2000000

inductive Letter where
  | a | b
  deriving DecidableEq, BEq

open Letter

/-- All ways to cut an associative word into two consecutive subwords. -/
def cuts : List Letter → List (List Letter × List Letter)
  | [] => [([], [])]
  | l :: ls => ([], l :: ls) :: (cuts ls).map (fun (p, q) => (l :: p, q))

def exponential (l : Letter) (t : ℝ) (w : List Letter) : ℝ :=
  if w.all (· == l) then t ^ w.length / (w.length.factorial : ℝ) else 0

/-- C = [B,[A,B]] = 2 BAB - BBA - ABB. -/
def commutatorCoefficient : List Letter → ℝ
  | [.b, .a, .b] => 2
  | [.b, .b, .a] => -1
  | [.a, .b, .b] => -1
  | _ => 0

/-- Coefficients of exp(t h B + c h³ C) through degree four. -/
def modifiedKick (t c : ℝ) (w : List Letter) : ℝ :=
  exponential .b t w + c * commutatorCoefficient w +
    (t * c / 2) * (match w with
      | l :: ls => (if l == .b then commutatorCoefficient ls else 0) +
          (if w.getLast? == some .b then commutatorCoefficient w.dropLast else 0)
      | [] => 0)

inductive Stage where
  | ordinary (letter : Letter) (weight : ℝ)
  | forceGradient (weight gradient : ℝ)

def Stage.supports : Stage → List Letter → Bool
  | .ordinary l _, w => w.all (· == l)
  | .forceGradient _ _, _ => true

def Stage.value : Stage → List Letter → ℝ
  | .ordinary l t, w => exponential l t w
  | .forceGradient t c, w => modifiedKick t c w

def extend (s : Stage) (tail : List Letter → ℝ) (p q : List Letter) : ℝ :=
  if s.supports p then s.value p * tail q else 0

/-- Coefficient of a word in the product of its stage series. -/
def coefficient : List Stage → List Letter → ℝ
  | [], w => if w = [] then 1 else 0
  | s :: ss, w => ((cuts w).map (fun (p, q) => extend s (coefficient ss) p q)).sum

def wordsThroughFour : List (List Letter) :=
  [[], [.a], [.b], [.a, .a],
    [.a, .b], [.b, .a], [.b, .b], [.a, .a, .a],
    [.a, .a, .b], [.a, .b, .a], [.a, .b, .b], [.b, .a, .a],
    [.b, .a, .b], [.b, .b, .a], [.b, .b, .b], [.a, .a, .a, .a],
    [.a, .a, .a, .b], [.a, .a, .b, .a], [.a, .a, .b, .b], [.a, .b, .a, .a],
    [.a, .b, .a, .b], [.a, .b, .b, .a], [.a, .b, .b, .b], [.b, .a, .a, .a],
    [.b, .a, .a, .b], [.b, .a, .b, .a], [.b, .a, .b, .b], [.b, .b, .a, .a],
    [.b, .b, .a, .b], [.b, .b, .b, .a], [.b, .b, .b, .b]]

def exactCoefficients : List ℝ :=
  wordsThroughFour.map (fun w => 1 / (w.length.factorial : ℝ))

def eml4s (a b : ℝ) : List Stage :=
  let e : ℝ := 19 / 110
  [.ordinary .a e, .ordinary .b b, .ordinary .a a,
    .ordinary .b (1/2-b), .ordinary .a (1-2*e-2*a),
    .ordinary .b (1/2-b), .ordinary .a a, .ordinary .b b, .ordinary .a e]

def chin4a : List Stage :=
  [.ordinary .b (1/6), .ordinary .a (1/2), .forceGradient (2/3) (1/72),
    .ordinary .a (1/2), .ordinary .b (1/6)]

/-- The Cardano cubic and its linear companion imply all 31 word equalities. -/
theorem eml4s_order_four (a b : ℝ)
    (ha : a = 1007/220 - 863/110 * b)
    (hb : 20712*b^3 - 32796*b^2 + 17262*b - 3025 = 0) :
    wordsThroughFour.map (coefficient (eml4s a b)) = exactCoefficients := by
  subst a
  have cubic : b^3 = (32796*b^2 - 17262*b + 3025) / 20712 := by
    linear_combination (1/20712 : ℝ) * hb
  simp only [wordsThroughFour, exactCoefficients, List.map_cons, List.map_nil,
    List.cons.injEq]
  repeat' apply And.intro
  all_goals simp (config := { decide := true }) only [eml4s, coefficient, cuts,
    extend, Stage.supports, Stage.value, exponential, List.map_cons, List.map_nil,
    List.sum_cons, List.sum_nil, List.all_cons, List.all_nil, List.length_cons,
    List.length_nil, if_true, if_false, mul_zero, zero_mul, add_zero, zero_add]
  all_goals norm_num
  all_goals ring_nf
  all_goals rw [cubic]
  all_goals ring

/-- Chin FG-4A agrees through degree four even before taking the RKN quotient. -/
theorem chin4a_order_four :
    wordsThroughFour.map (coefficient chin4a) = exactCoefficients := by
  simp only [wordsThroughFour, exactCoefficients, List.map_cons, List.map_nil,
    List.cons.injEq]
  repeat' apply And.intro
  all_goals simp (config := { decide := true }) only [chin4a, coefficient, cuts,
    extend, Stage.supports, Stage.value, exponential, modifiedKick,
    commutatorCoefficient, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil,
    List.all_cons, List.all_nil, List.length_cons, List.length_nil, if_true, if_false,
    mul_zero, zero_mul, add_zero, zero_add]
  all_goals norm_num

#print axioms eml4s_order_four
#print axioms chin4a_order_four

end

end EML.IntegratorAlgebra

import EML.RealArithmetic

/-! Real exponential and positive logarithm recipes for the calculator. -/
namespace EML.ElementaryReal
open EML EML.Arithmetic EML.RealArithmetic

def expRealTree (t : Tree) : Tree := expTree t
def logPositiveTree (t : Tree) : Tree := logTree t

theorem expRealTree_defined (t : Tree) (env : Env) (r : ℝ)
    (ht : t.Defined env) (_he : t.eval env = (r : ℂ)) :
    (expRealTree t).Defined env := expTree_defined t env ht

theorem expRealTree_eval (t : Tree) (env : Env) (r : ℝ)
    (_ht : t.Defined env) (he : t.eval env = (r : ℂ)) :
    (expRealTree t).eval env = (Real.exp r : ℂ) := by
  rw [expRealTree, expTree_eval, he, ← Complex.ofReal_exp]

theorem logPositiveTree_defined (t : Tree) (env : Env) (r : ℝ)
    (ht : t.Defined env) (he : t.eval env = (r : ℂ)) (hr : 0 < r) :
    (logPositiveTree t).Defined env :=
  (logTree_positiveReal_parts t env r ht he hr).1

theorem logPositiveTree_eval (t : Tree) (env : Env) (r : ℝ)
    (ht : t.Defined env) (he : t.eval env = (r : ℂ)) (hr : 0 < r) :
    (logPositiveTree t).eval env = (Real.log r : ℂ) :=
  (logTree_positiveReal_parts t env r ht he hr).2

#print axioms expRealTree_eval
#print axioms logPositiveTree_eval
end EML.ElementaryReal

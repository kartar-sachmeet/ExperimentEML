import Exp16

namespace ExpUnit

/-- `f16` with tree lookups and the high and low byte split. -/
noncomputable def g16 (h l : Nat) : Nat :=
  Nat.div (Nat.add (Nat.mul (getR 8 tHiT h) (getR 8 tLoT l)) 524288) 1048576

set_option maxHeartbeats 0 in
/-- The one large kernel evaluation: parse 70 KB, evaluate 4864 AND gates on 65536-bit truth
tables, compare with `g16` everywhere. The heartbeat limit is an elaborator budget, not trust. -/
theorem check16 : agrees aag16 8 8 17 g16 = true := by decide +kernel

/-- The circuit computes the integer function on every one of the 65536 inputs. -/
theorem link16 (x : Nat) (hx : x < 2 ^ 16) : circuit aag16 x = f16 x := by
  rw [agrees_sound aag16 8 8 17 g16 check16 x hx, g16, getR_eq, getR_eq, f16,
    sameTab_sound tHi tHiT (by decide +kernel) _ (by omega),
    sameTab_sound tLo tLoT (by decide +kernel) _ (by omega)]
  rfl

/-- End to end for the 16-bit netlist: within 49/64 of an output ulp of the real exponential. -/
theorem exp16_error (x : ℕ) (hx : x < 2 ^ 16) :
    |(circuit aag16 x : ℝ) / 2 ^ 16 - Real.exp (-(x / 2 ^ 12))| ≤ 49 / 64 / 2 ^ 16 := by
  rw [link16 x hx]; exact f16_error x hx

end ExpUnit

#print axioms ExpUnit.exp16_error

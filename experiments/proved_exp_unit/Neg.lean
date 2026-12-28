import Circuit
import Tables

/-! Negative controls. The kernel must prove the check *false* for each planted fault. -/

namespace ExpUnit.Neg

theorem control : agrees (include_str "exp8.aag") 0 8 9 (fun _ x => t8.getD x 0) = true := by
  decide +kernel
/-- One inverted AND-gate input. -/
theorem bad_gate : agrees (include_str "bad_gate.aag") 0 8 9 (fun _ x => t8.getD x 0) = false := by
  decide +kernel
/-- Input bits 0 and 1 swapped in the port names. -/
theorem bad_port : agrees (include_str "bad_port.aag") 0 8 9 (fun _ x => t8.getD x 0) = false := by
  decide +kernel
/-- RTL table entry 59 off by one, then resynthesised. -/
theorem bad_rom : agrees (include_str "bad_rom.aag") 0 8 9 (fun _ x => t8.getD x 0) = false := by
  decide +kernel

end ExpUnit.Neg

#print axioms ExpUnit.Neg.bad_rom

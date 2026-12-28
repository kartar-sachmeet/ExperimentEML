import Circuit
import Tables

/-! Compiled (not kernel) sweep over the mutants listed by `mutate.py`. A test, not a proof. -/

open ExpUnit

def flipInput (g : Nat × Nat × Nat) (s : Nat) : Nat × Nat × Nat :=
  if s = 1 then (g.1, g.2.1 ^^^ 1, g.2.2) else (g.1, g.2.1, g.2.2 ^^^ 1)

#eval show IO Unit from do
  let some (c, _) := parseAag (include_str "exp8.aag") | throw (IO.userError "parse")
  let mut rejected := 0
  let mut disagree := 0
  for line in (include_str "muts.txt").splitOn "\n" do
    let [i, s, e] := (line.splitOn " ").map String.toNat! | throw (IO.userError "row")
    let m := { c with ands := c.ands.set i (flipInput (c.ands.getD i (0, 0, 0)) s) }
    let ok := sameW (m.tts dep) 0 8 fun _ x => t8.getD x 0
    if !ok then rejected := rejected + 1
    if ok != (e == 1) then disagree := disagree + 1
  IO.println s!"rejected {rejected}, disagreements with python {disagree}"

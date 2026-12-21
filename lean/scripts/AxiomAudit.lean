import Lean

open Lean

private def allowed : List Name := [``propext, ``Classical.choice, ``Quot.sound]

private structure Counts where
  theorems : Nat := 0
  definitions : Nat := 0
  deriving Inhabited

private def Counts.addDecl (counts : Counts) (c : ConstantInfo) : Counts :=
  match c with
  | .thmInfo _ => { counts with theorems := counts.theorems + 1 }
  | .defnInfo _ => { counts with definitions := counts.definitions + 1 }
  | _ => counts

private def Counts.summary (c : Counts) : Json :=
  Json.mkObj [("theorems", toJson c.theorems), ("definitions", toJson c.definitions),
    ("total", toJson (c.theorems + c.definitions))]

/-- A private name or a user-written name such as `proof_1` is insufficient
    evidence to exempt a proof. Check the declaration's own source range to
    distinguish such names from elaborator-generated auxiliaries. Reasons are
    mutually exclusive, with the first match taking precedence. -/
private def exclusion? (env : Environment) (c : ConstantInfo) (hasRange : Bool) : Option String := Id.run do
  if c.isUnsafe then return some "unsafe"
  if isAuxRecursor env c.name then return some "auxiliary_recursor"
  if isNoConfusion env c.name then return some "no_confusion"
  if Meta.isMatcherCore env c.name then return some "matcher"
  if !hasRange && (privateToUserName c.name).isInternalDetail then return some "internal_detail"
  return none

/-- Select by defining module to include private, generated, and root-namespace names. -/
private def audit (root : Name) : CoreM (Json × Bool) := do
  let env ← getEnv
  let mut clean : CollectAxioms.State := {}
  let mut modules := #[]
  let mut theorems := 0
  let mut definitions := 0
  let mut other := 0
  let mut violations := #[]
  let mut excluded : Std.TreeMap String (Array String) := {}
  let mut userFacing : Counts := {}
  let mut byModule := []
  for mod in env.header.moduleNames, data in env.header.moduleData do
    if !root.isPrefixOf mod then continue
    modules := modules.push mod.toString
    let mut localCounts : Counts := {}
    let owner := env.getModuleIdx? mod
    for c in data.constants do
      -- Imports can share auxiliary constants. Count the kernel environment's owner once.
      if env.getModuleIdxFor? c.name != owner then continue
      match c with
      | .thmInfo _ => theorems := theorems + 1
      | .defnInfo _ => definitions := definitions + 1
      | _ => other := other + 1
      let hasRange := (← findDeclarationRangesCore? c.name).isSome
      if let some reason := exclusion? env c hasRange then
        excluded := excluded.alter reason fun names => some ((names.getD #[]).push c.name.toString)
        continue
      -- Count public theorems and definitions with their own source range.
      -- Projections are generated from structure fields.
      if hasRange && !c.name.isInternalOrNum && !env.isProjectionFn c.name then
        localCounts := localCounts.addDecl c
        userFacing := userFacing.addDecl c
      -- Share Lean's visited set across clean roots so common Mathlib dependencies
      -- are traversed once. Never cache a closure containing a forbidden axiom.
      let (_, next) := ((CollectAxioms.collect c.name).run env).run clean
      if next.axioms.all allowed.contains then
        clean := next
      else
        let forbidden := (← collectAxioms c.name).filter (!allowed.contains ·)
        violations := violations.push <| Json.mkObj [
          ("module", toJson mod.toString), ("declaration", toJson c.name.toString),
          ("unsafe", toJson c.isUnsafe), ("axioms", toJson (forbidden.map Name.toString))]
    byModule := (mod.toString, localCounts.summary) :: byModule
  let mut reasons := []
  let mut excludedTotal := 0
  for (reason, names) in excluded do
    excludedTotal := excludedTotal + names.size
    reasons := (reason, Json.mkObj [("count", toJson names.size), ("declarations", toJson names)]) :: reasons
  let total := theorems + definitions + other
  let summary := Json.mkObj [
    ("modules", toJson modules), ("total", toJson total), ("theorems", toJson theorems),
    ("definitions", toJson definitions), ("other", toJson other),
    ("gated", toJson (total - excludedTotal)),
    ("excluded", Json.mkObj [("total", toJson excludedTotal), ("by_reason", Json.mkObj reasons)]),
    ("user_facing", userFacing.summary), ("user_facing_by_module", Json.mkObj byModule),
    ("allowed_axioms", toJson (allowed.map Name.toString)), ("violations", Json.arr violations)]
  return (summary, total > 0 && violations.isEmpty)

/-- Run from lean/ with `lake env lean --run scripts/AxiomAudit.lean [module]`. -/
unsafe def main (args : List String) : IO UInt32 := do
  let root ← match args with
    | [] => pure `EML
    | [mod] => pure mod.toName
    | _ => throw <| IO.userError "expected at most one module name"
  initSearchPath (← findSysroot)
  -- Matcher metadata requires initialized imported environment extensions.
  enableInitializersExecution
  let env ← importModules (loadExts := true) #[{ module := root }] {}
  let ((summary, ok), _) ← (audit root).toIO { fileName := "<audit>", fileMap := default } { env }
  IO.println summary.compress
  return if ok then 0 else 1

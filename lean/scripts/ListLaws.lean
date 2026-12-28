import Lean

/-!
List every theorem of the compiled law modules (`EML.Laws.Part*`,
`EML.LawsI.Part*`, `EML.Laws7.Part*`) as Lean elaborated it, for
`eml/lean_laws.py` (`write_manifest` / `cross_check`), one line each:

    LAW <name> <module> <eq|exp|?> <lhs> <rhs> <ok|bad> <guards> <axioms>

* trees: `1`, `v<n>`, `I` (`EML.Compact.iCompactTree`), `(E a b)`; any
  other term prints `?`;
* `ok`: the last two binders are exactly `lhs.Defined env`, `rhs.Defined env`;
* guards: every other hypothesis after `env`, in order, `;`-separated, as a
  canonical s-expression over `eq ne lt or and neg re im pi`, numerals and
  `v<n>` (= `env n`); any other subterm prints `?`;
* axioms: transitive, as `Lean.collectAxioms`, sorted,
  `,`-separated.

Run with `lake env lean --run scripts/ListLaws.lean` from `lean/`.
-/

open Lean Meta

namespace ListLaws

def natLit? (e : Expr) : Option Nat :=
  let e := e.consumeMData
  if e.isAppOfArity ``OfNat.ofNat 3 then
    match e.appFn!.appArg!.consumeMData with
    | .lit (.natVal n) => some n
    | _ => none
  else none

partial def treeS (e : Expr) : MetaM String := do
  let e := e.consumeMData
  let args := e.getAppArgs
  match e.getAppFn.constName? with
  | some `EML.Tree.eml =>
    if args.size == 2 then return s!"(E {← treeS args[0]!} {← treeS args[1]!})" else return "?"
  | some `EML.Tree.one => return (if args.size == 0 then "1" else "?")
  | some `EML.Compact.iCompactTree => return (if args.size == 0 then "I" else "?")
  | some `EML.Tree.var =>
    if args.size != 1 then return "?"
    match natLit? args[0]! with
    | some n => return s!"v{n}"
    | none => return "?"
  | _ => return "?"

/-- Canonical s-expression of a guard (`?` for anything outside the vocabulary). -/
partial def canon (envE : Expr) (e : Expr) : MetaM String := do
  let e := e.consumeMData
  let args := e.getAppArgs
  let fn := e.getAppFn
  if fn == envE then
    if args.size == 1 then
      if let some n := natLit? args[0]! then return s!"v{n}"
    return "?"
  if let some n := natLit? e then return s!"{n}"
  let bin (tag : String) (a b : Expr) : MetaM String := do
    return s!"({tag} {← canon envE a} {← canon envE b})"
  match fn.constName?, args.size with
  | some ``Eq, 3 => bin "eq" args[1]! args[2]!
  | some ``Ne, 3 => bin "ne" args[1]! args[2]!
  | some ``LT.lt, 4 => bin "lt" args[2]! args[3]!
  | some ``Or, 2 => bin "or" args[0]! args[1]!
  | some ``And, 2 => bin "and" args[0]! args[1]!
  | some ``Neg.neg, 3 => return s!"(neg {← canon envE args[2]!})"
  | some `Complex.re, 1 => return s!"(re {← canon envE args[0]!})"
  | some `Complex.im, 1 => return s!"(im {← canon envE args[0]!})"
  | some `Real.pi, 0 => return "pi"
  | _, _ => return "?"

/-- `(kind, tree)` of one side `T.eval env` / `Complex.exp (T.eval env)`. -/
def side (e : Expr) (env : Expr) : MetaM (String × Option Expr) := do
  let e := e.consumeMData
  let (kind, t) := if e.isAppOfArity `Complex.exp 1 then ("exp", e.appArg!.consumeMData)
                   else ("eq", e)
  if t.isAppOfArity `EML.Tree.eval 2 && t.appArg! == env then
    return (kind, some t.appFn!.appArg!)
  return ("?", none)

def isDefined (ty tree env : Expr) : Bool :=
  let ty := ty.consumeMData
  ty.isAppOfArity `EML.Tree.Defined 2 && ty.appFn!.appArg! == tree && ty.appArg! == env

def lawModule? (env : Environment) (n : Name) : Option String :=
  match env.getModuleIdxFor? n with
  | some i =>
    let m := (env.header.moduleNames[i.toNat]!).toString
    if m.startsWith "EML.Laws.Part" || m.startsWith "EML.LawsI.Part"
        || m.startsWith "EML.Laws7.Part" then some m else none
  | none => none

def run : MetaM Unit := do
  let env ← getEnv
  let mut names := #[]
  for (n, c) in env.constants.toList do
    if let .thmInfo _ := c then
      if (lawModule? env n).isSome && !n.isInternal then names := names.push n
  names := names.qsort (fun a b => a.toString < b.toString)
  -- A statement mentioning Tree.eval necessarily depends on all its axioms.
  -- Reuse visited declarations only while they add no other axioms, so
  -- each result is exact even when a single proof uses a tainted helper.
  let (_, base) := ((CollectAxioms.collect `EML.Tree.eval).run env).run {}
  let mut shared := base
  for n in names do
    let ty := (env.find? n).get!.type
    let mod := (lawModule? env n).get!
    let usesEval := ty.getUsedConstants.contains `EML.Tree.eval
    let (_, result) := ((CollectAxioms.collect n).run env).run (if usesEval then shared else {})
    if usesEval && result.axioms == base.axioms then shared := result
    let axs := (result.axioms.map toString).qsort (· < ·)
    let axStr := ",".intercalate axs.toList
    let line ← forallTelescope ty fun xs body => do
      let body := body.consumeMData
      if xs.size < 3 || !body.isAppOfArity ``Eq 3 then
        return s!"LAW\t{n}\t{mod}\t?\t?\t?\tbad\t?\t{axStr}"
      let envE := xs[0]!
      let (k1, l) ← side body.appFn!.appArg! envE
      let (k2, r) ← side body.appArg! envE
      let kind := if k1 == k2 then k1 else "?"
      let ls ← match l with | some t => treeS t | none => pure "?"
      let rs ← match r with | some t => treeS t | none => pure "?"
      let hl ← inferType xs[xs.size - 2]!
      let hr ← inferType xs[xs.size - 1]!
      let ok := match l, r with
        | some lt, some rt => isDefined hl lt envE && isDefined hr rt envE
        | _, _ => false
      let mut gs := #[]
      for i in [1:xs.size - 2] do
        gs := gs.push (← canon envE (← inferType xs[i]!))
      return s!"LAW\t{n}\t{mod}\t{kind}\t{ls}\t{rs}\t{if ok then "ok" else "bad"}\t{";".intercalate gs.toList}\t{axStr}"
    IO.println line

end ListLaws

unsafe def main : IO Unit := do
  initSearchPath (← findSysroot)
  enableInitializersExecution
  let env ← importModules (loadExts := true)
    #[{module := `EML.Laws}, {module := `EML.LawsI}, {module := `EML.Laws7}] {}
  discard <| ListLaws.run.toIO { fileName := "<laws>", fileMap := default, maxHeartbeats := 0 } { env }

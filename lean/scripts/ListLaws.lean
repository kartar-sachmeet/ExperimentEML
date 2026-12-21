import EML.Laws
import EML.LawsI
import EML.Laws7

/-!
List every theorem of the compiled law modules (`EML.Laws.Part*`,
`EML.LawsI.Part*`, `EML.Laws7.Part*`) with its statement as Lean elaborated
it, for `eml/lean_laws.py` `cross_check`:

    LAW <name> <eq|exp|?> <lhs> <rhs> <number of guards> <ok|bad>

Trees are printed as `1`, `v<n>`, `I` (`EML.Compact.iCompactTree`) and
`(E a b)`; any other term prints `?`.  `ok`: the binders after the guards
are exactly `lhs.Defined env` and `rhs.Defined env`.
Run with `lake env lean scripts/ListLaws.lean` from `lean/`.
-/

open Lean Meta

namespace ListLaws

partial def treeS (e : Expr) : MetaM String := do
  let e := e.consumeMData
  let args := e.getAppArgs
  match e.getAppFn.constName? with
  | some ``EML.Tree.eml =>
    if args.size == 2 then return s!"(E {← treeS args[0]!} {← treeS args[1]!})" else return "?"
  | some ``EML.Tree.one => return (if args.size == 0 then "1" else "?")
  | some ``EML.Compact.iCompactTree => return (if args.size == 0 then "I" else "?")
  | some ``EML.Tree.var =>
    if args.size != 1 then return "?"
    let i := args[0]!.consumeMData
    if i.isAppOfArity ``OfNat.ofNat 3 then
      match i.appFn!.appArg!.consumeMData with
      | .lit (.natVal n) => return s!"v{n}"
      | _ => return "?"
    return "?"
  | _ => return "?"

/-- `(kind, tree)` of one side `T.eval env` / `Complex.exp (T.eval env)`. -/
def side (e : Expr) (env : Expr) : MetaM (String × Option Expr) := do
  let e := e.consumeMData
  let (kind, t) := if e.isAppOfArity ``Complex.exp 1 then ("exp", e.appArg!.consumeMData)
                   else ("eq", e)
  if t.isAppOfArity ``EML.Tree.eval 2 && t.appArg! == env then
    return (kind, some t.appFn!.appArg!)
  return ("?", none)

def isDefined (ty tree env : Expr) : Bool :=
  let ty := ty.consumeMData
  ty.isAppOfArity ``EML.Tree.Defined 2 && ty.appFn!.appArg! == tree && ty.appArg! == env

def lawModule (env : Environment) (n : Name) : Bool :=
  match env.getModuleIdxFor? n with
  | some i =>
    let m := (env.header.moduleNames[i.toNat]!).toString
    m.startsWith "EML.Laws.Part" || m.startsWith "EML.LawsI.Part" || m.startsWith "EML.Laws7.Part"
  | none => false

def run : MetaM Unit := do
  let env ← getEnv
  let mut names := #[]
  for (n, c) in env.constants.toList do
    if let .thmInfo _ := c then
      if lawModule env n && !n.isInternal then names := names.push n
  names := names.qsort (fun a b => a.toString < b.toString)
  for n in names do
    let ty := (env.find? n).get!.type
    let line ← forallTelescope ty fun xs body => do
      let body := body.consumeMData
      if xs.size < 3 || !body.isAppOfArity ``Eq 3 then
        return s!"LAW\t{n}\t?\t?\t?\t0\tbad"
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
      return s!"LAW\t{n}\t{kind}\t{ls}\t{rs}\t{xs.size - 3}\t{if ok then "ok" else "bad"}"
    IO.println line

end ListLaws

#eval ListLaws.run

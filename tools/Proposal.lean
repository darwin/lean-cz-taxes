import Main

/-! Prepocet navrhu v docasnem prostredi Leanu. Zmeny jsou data. Z vyhlaseneho modelu
se znovu sestavi pouze vypocetni definice zavisejici na zmenenych ciselnych pravidlech. -/

namespace Proposal

open Lean Meta Elab Term

def evaluateProfiles (data : Json) : Except String Json := do
  let (p, variants, _) ← parseVariants data
  let profiles ← variants.mapM fun v => do
    let r ← v.assess p
    return Json.mkObj [("nazev", toJson v.name), ("castky", r.amounts), ("platby", r.paymentAmounts p)]
  return toJson profiles

abbrev Replacements := Std.HashMap Name Name

/-- Jadrem zkontrolovana kopie zavisle definice. Sdilene nezmenene vypocty pouziji puvodni jmena. -/
partial def rebuild (space n : Name) : StateRefT Replacements TermElabM Name := do
  if let some previous := (← get)[n]? then return previous
  let env ← getEnv
  let mod := (env.getModuleIdxFor? n).map fun idx => env.header.moduleNames[idx.toNat]!
  unless mod.isNone || mod == some `Main || mod.any (`CzLaw).isPrefixOf do return n
  let some (.defnInfo d) := env.find? n | return n
  modify (·.insert n n)
  for dep in d.value.getUsedConstants do
    let _ ← rebuild space dep
  let mapping ← get
  let value := d.value.replace fun e => do
    let .const c u := e | none
    let dest ← mapping[c]?
    guard (c != dest)
    return .const dest u
  if value == d.value then return n
  let name := space ++ n
  addAndCompile (.defnDecl { d with name, value, all := [name] }) false
  modify (·.insert n name)
  return name

private def literal (type : Expr) (num : Int) (den : Nat) : TermElabM Expr := do
  if den == 0 then throwError "Nulovy jmenovatel"
  if type.isConstOf ``Rat then return toExpr ((num : Rat) / den)
  if den != 1 then throwError "Necelociselna hodnota celeho pravidla"
  if type.isConstOf ``Int then return toExpr num
  if type.isConstOf ``Nat && num ≥ 0 then return toExpr num.toNat
  throwError "Pravidlo nebere zadanou ciselnou hodnotu"

private def setting (var : String) : IO Json := do
  let some path ← IO.getEnv var | throw (IO.userError s!"chybi {var}")
  let result ← readJsonFile path
  IO.ofExcept result

private def replaceValue (name : Name) (year : Nat) (type : Expr) (num : Int) (den : Nat) : TermElabM Expr := do
  let .forallE _ domain _ _ := type | return ← literal type num den
  let some period ← synthInstance? (mkApp (mkConst ``CzLaw.LawPeriod) domain)
    | throwError "Ciselna funkce nema rok platnosti"
  withLocalDeclD `p domain fun p => do
    let original := mkApp (mkConst name) p
    let proposed ← literal (← inferType original) num den
    let actual := mkApp3 (mkConst ``CzLaw.LawPeriod.year) domain period p
    mkLambdaFVars #[p] (← mkAppM ``ite #[← mkEq actual (toExpr year), proposed, original])

elab "proposal_steps%" : term => do
  let config ← setting "CZLAW_PROPOSAL"
  let year ← IO.ofExcept (config.getObjValAs? Nat "rok")
  let steps ← IO.ofExcept (config.getObjValAs? (List (List Json)) "kroky")
  let mut terms := []
  for (step, index) in steps.zipIdx do
    let space := Name.num `Proposal.Policy index
    let mut mapping : Replacements := {}
    for entry in step do
      let n := (← IO.ofExcept (entry.getObjValAs? String "deklarace")).toName
      let env ← getEnv
      unless CzLaw.lawRule.hasTag env n do throwError "Nezname pravidlo {n}"
      let .defnInfo d ← getConstInfo n | throwError "Chybi definice {n}"
      let num ← IO.ofExcept (entry.getObjValAs? Int "citatel")
      let den ← IO.ofExcept (entry.getObjValAs? Nat "jmenovatel")
      let value ← replaceValue n year d.type num den
      let name := space ++ n
      addAndCompile (.defnDecl { d with name, value, all := [name] }) false
      mapping := mapping.insert n name
    let (entry, _) ← (rebuild space ``evaluateProfiles).run mapping
    terms := Lean.mkConst entry :: terms
  mkListLit (← inferType (mkConst ``evaluateProfiles)) terms.reverse

def steps : List (Json → Except String Json) := proposal_steps%

#eval show IO Unit from do
  let profiles ← setting "CZLAW_SCENARIOS"
  let results ← IO.ofExcept (steps.mapM (· profiles))
  IO.println (toJson results).compress

end Proposal

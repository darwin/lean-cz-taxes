import Main

/-! Prepocet s upravenymi ciselnymi pravidly v docasnem prostredi Leanu. Zmeny jsou data. Z vyhlaseneho
modelu se znovu sestavi pouze vypocetni definice zavisejici na zmenenych ciselnych pravidlech. Prepocitat lze
profily poplatniku (dopad navrhu) nebo vnejsi pripady vsech prikazu (ktere castky pripady hlidaji). -/

namespace Proposal

open Lean Meta Elab Term CzTax

def evaluateProfiles (data : Json) : Except String Json := do
  let (p, variants, _) ← parseVariants data
  let profiles ← variants.mapM fun v => do
    let r ← v.assess p
    return Json.mkObj [("nazev", toJson v.name), ("castky", r.amounts), ("platby", r.paymentAmounts p)]
  return toJson profiles

/-- Vystup jednoho vnejsiho pripadu: radky rocni tabulky, nebo vystup prikazu sro, terminy, dph, nemovitosti a pausalni-zaloha. -/
def evaluateCase (case : Json) : Except String Json := do
  let command ← case.getObjValAs? String "prikaz"
  let input ← case.getObjVal? "vstup"
  match command with
  | "dpfo" =>
    let (p, variants, _) ← parseVariants input
    let columns ← variants.mapM fun v => do
      let r ← v.assess p
      return r.rowsJson p
    return toJson columns
  | "propojene" => return toJson (← Linked.command input)
  | "sro" => return toJson (← companyBatch input)
  | "terminy" => return toJson (← deadlinesCommand input)
  | "dph" => return toJson (← vatCommand input)
  | "nemovitosti" => return toJson (← Property.command input)
  | "pausalni-zaloha" =>
    match ← fromJson? (α := List String) input with
    | year :: band :: rest => return toJson (← advanceCommand year band rest)
    | _ => throw "pausalni zaloha potrebuje rok a pasmo"
  | other => throw s!"neznamy prikaz {other}"

/-- Chyba jednoho pripadu nezastavi ostatni: zmenena castka muze nektery vstup znepristupnit. -/
def evaluateCases (data : Json) : Except String Json := do
  let cases ← data.getArr?
  return toJson (cases.toList.map fun case => match evaluateCase case with
    | .ok output => Json.mkObj [("vystup", output)]
    | .error e => Json.mkObj [("chyba", toJson e)])

/-- Krok, ktery se nepodarilo sestavit, vrati duvod misto vysledku. -/
def failed (reason : String) (_ : Json) : Except String Json := .error reason

abbrev Replacements := Std.HashMap Name Name

/-- Jadrem zkontrolovana kopie zavisle definice. Sdilene nezmenene vypocty pouziji puvodni jmena. -/
partial def rebuild (space n : Name) : StateRefT Replacements TermElabM Name := do
  if let some previous := (← get)[n]? then return previous
  let env ← getEnv
  let mod := (env.getModuleIdxFor? n).map fun idx => env.header.moduleNames[idx.toNat]!
  unless mod.isNone || mod == some `Main || mod.any (`CzTax).isPrefixOf
      || mod.any (`CzLaw).isPrefixOf || mod.any (`CzFixes).isPrefixOf || mod.any (`CzViews).isPrefixOf do return n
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
  -- Prekladac chybu jen zaznamena. Bez prelozene kopie by zbytek kroku nesel spustit.
  unless (Lean.IR.findEnvDecl (← getEnv) name).isSome do throwError "Kopii {n} nelze prelozit"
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
  let target := match config.getObjValAs? String "vypocet" with
    | .ok "pripady" => ``evaluateCases
    | _ => ``evaluateProfiles
  let mut terms := []
  for (step, index) in steps.zipIdx do
    let space := Name.num `Proposal.Policy index
    let build : TermElabM Expr := do
      let mut mapping : Replacements := {}
      for entry in step do
        let n := (← IO.ofExcept (entry.getObjValAs? String "deklarace")).toName
        let env ← getEnv
        unless CzLaw.lawRule.hasTag env n do throwError "Nezname pravidlo {n}"
        let .defnInfo d ← getConstInfo n | throwError "Chybi definice {n}"
        let num ← IO.ofExcept (entry.getObjValAs? Int "citatel")
        let den ← IO.ofExcept (entry.getObjValAs? Nat "jmenovatel")
        -- Krok muze menit hodnotu jineho roku nez ostatni kroky.
        let entryYear := (entry.getObjValAs? Nat "rok").toOption.getD year
        let value ← replaceValue n entryYear d.type num den
        let name := space ++ n
        addAndCompile (.defnDecl { d with name, value, all := [name] }) false
        mapping := mapping.insert n name
      let (entry, _) ← (rebuild space target).run mapping
      return Lean.mkConst entry
    -- Pri prepoctu pripadu se krok, ktery nejde sestavit, jen zaznamena. Dopad navrhu musi sestavit vsechny.
    let term ← if target == ``evaluateCases then
        (try build catch e => do pure (mkApp (mkConst ``failed) (toExpr (← e.toMessageData.toString))))
      else build
    terms := term :: terms
  mkListLit (← inferType (mkConst ``evaluateProfiles)) terms.reverse

def steps : List (Json → Except String Json) := proposal_steps%

#eval show IO Unit from do
  let profiles ← setting "CZLAW_SCENARIOS"
  let keepFailed := (← IO.getEnv "CZLAW_KEEP_FAILED").isSome
  let results ← steps.mapM fun step => match step profiles with
    | .ok result => pure result
    | .error e => if keepFailed then pure (Json.mkObj [("nesestaveno", toJson e)]) else throw (IO.userError e)
  IO.println (toJson results).compress

end Proposal

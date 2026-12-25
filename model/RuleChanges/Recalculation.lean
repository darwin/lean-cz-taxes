import CzTax

/-! Vypocty, ktere nastroje pousteji nad zmenenym modelem: castky profilu poplatniku a vystupy vnejsich pripadu. -/

namespace RuleChanges

open Lean CzTax

def evaluateProfiles (data : Json) : Except String Json := do
  let (p, variants, _) ← parseVariants data
  let profiles ← variants.mapM fun v => do
    let r ← v.assess p
    return Json.mkObj [("nazev", toJson v.name), ("castky", r.amounts), ("platby", r.paymentAmounts p)]
  return toJson profiles

/-- Vystup jednoho vnejsiho pripadu: radky rocni tabulky, nebo vystup prikazu sro, terminy, dph, nemovitosti, prehled a
pausalni-zaloha. -/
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
  | "prehled" => return toJson (← HealthReport.command input)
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

end RuleChanges

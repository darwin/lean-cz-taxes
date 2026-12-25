import CzTax.ViewInput

/-! Rucni i odvozene polozky maji stejny prevod. Cele castky dodane uzivatelem zustavaji pevne. -/

namespace CzTax.CreditInput
open Lean CzViews.Zdp.Dpfo.ForeignCredit

structure Row where
  state : String
  base : String
  income : Rat
  expenses : Rat
  tax : Rat
  fixedIncome : Option Int
  fixedTax : Option Int

def Row.facts (r : Row) : Facts :=
  ⟨r.fixedIncome.elim r.income (↑·), r.expenses, r.fixedTax.elim r.tax (↑·)⟩

private def Row.json (r : Row) (p : Policy) : Json :=
  let (net, paid) := p.amounts r.facts
  Json.mkObj [("stat", toJson r.state), ("zaklad", toJson r.base),
    ("prijemPresne", amountJson r.income), ("vydajePresne", amountJson r.expenses),
    ("danPresne", amountJson r.tax), ("pevnyPrijem", toJson r.fixedIncome), ("pevnaDan", toJson r.fixedTax),
    ("prijem", toJson net), ("dan", toJson paid),
    ("hrubyPrijem", if r.expenses > 0 then toJson (p.gross r.facts) else .null)]

def record (b : Branch) (rows : List Row) (broker : Bool) : ViewInput.Record :=
  let field := if broker then "broker.potvrzeni" else "zapocetZahranicniDane"
  let limits := ["Otázka 16 zůstává otevřená. Pro EPO potvrďte celé Kč. Směr nekombinujeme po státech ani po polích."] ++
    if rows.isEmpty then ["Tato varianta nemá žádné částky k převodu."]
    else if broker then [] else ["U ručních položek přebíráme příjmy v základu samostatně ze zadání."]
  let same := b.equivalent.map fun p => Json.mkObj (ViewInput.describe p.spec none limits)
  ⟨b.policy.spec, limits, none, [("pole", toJson field), ("staty", toJson (rows.map (·.json b.policy))),
    ("shodneVyklady", toJson same)]⟩

def exactKeys := ["prijemPresne", "vydajePresne", "danPresne"]

private def amount (a : InputObj) (key : String) : Except String (Rat × Option Int) := do
  let precise := key ++ "Presne"
  if a.fields.contains precise then
    if a.fields.contains key then throw s!"{a.path}.{precise}: nelze spojit s {key}"
    return (← centAmount a precise, none)
  let n ← requiredAmount a key
  return (n, some n)

/-- Index zustava indexem puvodni polozky i pri kombinaci celych a presnych castek. -/
def manual (j : InputObj) : Except String (List (Nat × Row)) := do
  let .arr entries := j.field "zapocetZahranicniDane" .null | return []
  let mut rows := []
  for (v, i) in entries.toList.zipIdx do
    let .obj fields := v | continue
    unless exactKeys.any fields.contains do continue
    let a : InputObj := ⟨s!"{j.path}.zapocetZahranicniDane[{i}]", fields⟩
    let state ← label a "stat"
    let base ← if fields.contains "zaklad" then label a "zaklad" else pure "obecny"
    let (income, fixedIncome) ← amount a "prijem"
    let (paid, fixedTax) ← amount a "dan"
    if fields.contains "vydajePresne" && (fixedIncome.isSome || base != "obecny") then
      throw s!"{a.path}.vydajePresne: vyžaduje prijemPresne v obecném základu"
    let expenses ← centAmount a "vydajePresne"
    if fields.contains "vydajePresne" && fields.contains "hrubyPrijem" then
      throw s!"{a.path}.vydajePresne: nelze spojit s hrubyPrijem"
    if expenses > income then throw s!"{a.path}.vydajePresne: výdaje převyšují příjem"
    rows := (i, ⟨state, base, income, expenses, paid, fixedIncome, fixedTax⟩) :: rows
  return rows.reverse

def pending (rows : List (Nat × Row)) : List Json := Id.run do
  let mut items := []
  for (i, r) in rows do
    for (field, x, fixed) in [("prijem", r.income - r.expenses, r.fixedIncome), ("dan", r.tax, r.fixedTax)] do
      if fixed.isSome then continue
      items := Json.mkObj [("pole", toJson s!"zapocetZahranicniDane[{i}].{field}Presne"),
        ("uhrn", amountJson x), ("moznosti", toJson [x.floor, x.ceil].eraseDups)] :: items
  return items.reverse

/-- Prevod jen pro vetev porovnani. Vsechny dalsi kontroly provede puvodni parser. -/
def project (j : InputObj) (mode : ViewInput.Mode) : Except String (InputObj × List Row) := do
  let rows ← manual j
  if rows.isEmpty then return (j, [])
  let key := "zapocetZahranicniDane"
  let some b := mode.credit?
    | throw s!"{j.path}.{key}: přesné úhrny porovnejte příkazem vyklady nebo potvrďte celé Kč v prijem a dan"
  let .arr items := j.field key .null | throw s!"{j.path}.{key} musí být seznam"
  let mut result := items
  for (i, row) in rows do
    let .obj fields := items[i]! | throw s!"{j.path}.{key}[{i}] musí být objekt"
    let (income, tax) := b.policy.amounts row.facts
    let obj := exactKeys.foldl (·.erase ·) fields
    let obj := (obj.insert "prijem" (toJson income)).insert "dan" (toJson tax)
    result := result.set! i (.obj (if row.expenses > 0 then obj.insert "hrubyPrijem" (toJson (b.policy.gross row.facts)) else obj))
  return ({j with fields := j.fields.insert key (.arr result)}, rows.map (·.2))

end CzTax.CreditInput

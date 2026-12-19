import CzTax.Epo
import CzTax.Linked.People
import CzTax.Linked.Trusts
import CzTax.Linked.Vat
import CzTax.Linked.International
import CzTax.Linked.Survey

/-! Propojene rocni scenare. Identita nezavisi na popisku, poradi ani roli subjektu. -/

namespace CzTax.Linked
open Lean CzLaw.Zdp.Dpfo

structure Result where
  people : Fields
  households : Fields
  companies : Fields
  funds : Fields
  mortgages : Fields
  payments : List Transfer

def Result.groups (r : Result) : List (String × Fields) :=
  [("osoby", r.people), ("domacnosti", r.households), ("firmy", r.companies),
   ("fondy", r.funds), ("hypoteky", r.mortgages)]

def evaluate (p : Plan) (params : Params) (forms : Bool) (cache : Cache) :
    Except String (Cache × Result) := do
  let adults ← p.adults
  let homes ← families p adults
  let books ← ledgers p adults
  let work ← jobs p adults
  let firms ← distributions p adults
  let cross ← international p adults
  let shares := firms.flatMap (·.payments) ++ cross
  let accrued := firms.flatMap (·.accrued) ++ cross
  let ids := shares.map fun t => (t.payer, t.event, t.recipient)
  if ids.eraseDups.length != ids.length then throw s!"{p.data.path}: opakovaný převod"
  let (funds, paid) ← trusts p adults shares accrued
  let payments := shares ++ paid
  let mut store := cache
  let mut people := []
  let mut costs := []
  let prepared ← adults.zipIdx.mapM fun (id, index) => do
    let a ← prepare p homes id (index + 1) (work.filter (·.person == id))
    return { a with data := ← vatBusiness books id (← personalForeign id a.data cross) }
  for a in prepared do
    let id := a.id
    let (next, answer) ← person params forms homes prepared a (receipts payments id) store
    store := next
    people := (id, (ledgerFields books id).foldl (fun row x => row.setObjVal! x.1 x.2) answer.row) :: people
    costs := answer.costs ++ costs
  let mut companies := []
  for firm in firms do
    let o ← p.get firm.id
    let (cost, change, months) ← payroll o (costs.filter (·.firm == firm.id))
    let incoming := receipts payments firm.id
    let impact ← vatAdjustment books firm.id
    let details ← performance p.year o (receipts accrued firm.id) (change - impact)
    let abroad := cross.filter (·.payer == firm.id)
    let extra := (abroad.map (·.gross)).sum
    if extra > firm.retained then throw s!"{o.path}: zahraniční výplata přesahuje zbývající starší zisk"
    let sent := firm.payments ++ abroad
    let recipients := (sent.map (·.recipient)).eraseDups.map fun who =>
      let list := receipts sent who
      match list with
      | [one] => (who, one.json)
      | _ => (who, Json.mkObj [("platby", toJson (list.map Transfer.json)), ("hrube", toJson (list.map (·.gross)).sum),
          ("srazka", toJson ((list.mapM Transfer.withheld).map List.sum))])
    let row := Json.mkObj (details ++ months ++ ledgerFields books firm.id ++ cash incoming ++ [("dopadEvidence", toJson impact), ("naklad", toJson cost),
      ("vyplaceno", toJson (firm.amount + extra)), ("nerozdeleno", toJson (firm.retained - extra)),
      ("kontrolyDrzby", ← holdingChecks p o firm.id),
      ("ostatnimHrube", toJson firm.others), ("platby", toJson firm.schedule), ("prijemci", Json.mkObj recipients)])
    companies := (firm.id, row) :: companies
  let mortgages := homes.flatMap (·.mortgages)
  return (store, ⟨people, homes.flatMap (familyRow · people), companies, funds, mortgages, payments⟩)

private def delta (before after : Json) (metrics : List String) : Json :=
  let changed := (before.getObjVal? "clenstvi").toOption != (after.getObjVal? "clenstvi").toOption
  let metrics := if (after.getObjVal? "tokBrokera").isOk then "tokBrokera" :: metrics else metrics
  let diff (k : String) : Option Json := do
    if changed then none else return amountJson ((← moneyField after k) - (← moneyField before k))
  Json.mkObj ((if changed then [("duvod", .str "Změnilo se složení domácnosti.")] else []) ++
    metrics.map fun k => (k, toJson (diff k)))

private def differences (before after : Result) : Json :=
  Json.mkObj (after.groups.map fun (name, rows) =>
    let keys := match name with
      | "firmy" => ["naklad", "dan", "poDani", "nerozdeleno", "vyplaceno", "ostatnimHrube", "hrubePodily", "vyplaty", "srazka"]
      | "fondy" => ["dan", "poDani", "vyplaceno", "hrubePodily", "vyplaty", "srazka", "zbyvaZisk", "zbyvaMajetek"]
      | "hypoteky" => ["poLimitu", "neuplatneno"]
      | _ => personalKeys
    let old := (before.groups.lookup name).getD []
    (name, Json.mkObj (rows.map fun (id, row) => (id, delta ((old.lookup id).getD .null) row keys))))

def Result.json (r : Result) (name : String) (data : Json) (base : Option (String × Result)) : Json :=
  let diffs := base.toList.flatMap fun (label, before) => [("zaklad", toJson label), ("rozdily", differences before r)]
  Json.mkObj ([("nazev", toJson name), ("udaje", data), ("prevody", toJson (r.payments.map Transfer.json))] ++
    diffs ++ r.groups.map fun (group, rows) => (group, Json.mkObj rows))

private def evaluateInput (params : Params) (forms : Bool) (registry : Registry) (cache : Cache)
    (path : String) (data : Json) : Except String (Cache × Result) := do
  let obj ← inputObj (path ++ ".udaje") data (registry.map Prod.fst)
  evaluate ⟨registry, obj, params.year⟩ params forms cache

def run (data : Json) (epo : Bool := false) : Except String Json := do
  let root ← inputObj "$" data ["druh", "rok", "odhad", "korekce", "subjekty", "varianty", "pruzkumy", "pruzkum"]
  unless root.field "druh" .null == .str "propojeny" do throw "$.druh: očekávám propojeny"
  let _ ← requiredAmount root "rok"
  let (params, forms) ← annualParams root
  let r ← registry root
  let .arr variants := root.field "varianty" .null | throw "$.varianty: očekávám seznam"
  if variants.isEmpty then throw "$.varianty: chybí zadání"
  let mut earlier := []
  let mut inputs := []
  let mut results := []
  let mut cache : Cache := {}
  let mut rows := #[]
  for (v, i) in variants.toList.zipIdx do
    let path := s!"$.varianty[{i}]"
    let raw ← inputObj path v ["nazev", "zaklad", "udaje"]
    let name ← label raw "nazev"
    if (results.lookup name).isSome then throw s!"{path}.nazev: opakovaný název"
    let (expanded, _) ← expandBase path v earlier
    let .ok details := expanded.getObjVal? "udaje" | throw s!"{path}.udaje: chybí vstup"
    let (next, res) ← evaluateInput params forms r cache path details
    cache := next
    let base := do
      let .str k ← raw.fields.get? "zaklad" | none
      return (k, ← results.lookup k)
    earlier := (name, expanded, i, 1) :: earlier
    inputs := (name, details) :: inputs
    results := (name, res) :: results
    rows := rows.push (res.json name details base)
  let plans ← surveys root r inputs
  let mut extra := []
  if has root "pruzkum" then
    let title ← label root "pruzkum"
    let some s := plans.find? (·.name == title) | throw "$.pruzkum: neznámý průzkum"
    let some source := inputs.lookup s.base | throw "$.pruzkum: chybí základ"
    let some original := results.lookup s.base | throw "$.pruzkum: chybí výsledek základu"
    unless (original.people ++ original.households).any (·.1 == s.subject) do
      throw "$.pruzkum: cílový subjekt nemá výpočet"
    extra := [("zakladPruzkumu", original.json s.base source none)]
    rows := #[]
    for (pairs, index) in s.combinations.zipIdx do
      let trial := choose source pairs
      let name := s!"{title} {index + 1}"
      let options := Json.mkObj pairs
      match evaluateInput params forms r cache s!"$.volby[{index}]" trial with
      | .error e => rows := rows.push (Json.mkObj [("nazev", toJson name), ("volby", options), ("chyba", toJson e)])
      | .ok (next, res) =>
        cache := next
        rows := rows.push ((res.json name trial (some (s.base, original))).setObjVal! "volby" options)
  if epo then
    let docs := cache.assessed.zipWith (fun a raw =>
      Json.mkObj [("vstup", raw), ("epo", a.epo params)]) cache.inputs
    return Json.mkObj [("varianty", .arr rows), ("doklady", .arr docs)]
  let receipts := assessmentData params cache.assessed.toList
  let .ok (.arr records) := receipts.getObjVal? "varianty" | throw "Chybí doklady osob"
  let docs := records.zipWith (fun recd raw => recd.setObjVal! "vstup" raw) cache.inputs
  return Json.mkObj ([("druh", .str "propojeny"), ("rok", toJson params.year),
    ("korekce", toJson (if forms then "formulare" else "zadne")), ("subjekty", root.field "subjekty" .null),
    ("pruzkumy", root.field "pruzkumy" (.arr #[])), ("pruzkum", root.field "pruzkum" .null),
    ("varianty", .arr rows), ("doklady", .arr docs)] ++ (estimateJson params).toList.map (("odhad", ·)) ++ extra)

def command (data : Json) : Except String String := do return (← run data).compress

def formsCommand (data : Json) : Except String String := do return (← run data true).compress

def bundle (data : Json) : Except String String := do
  return (Json.mkObj [("data", ← run data), ("quotes", toJson CzLaw.allQuotes)]).compress

end CzTax.Linked

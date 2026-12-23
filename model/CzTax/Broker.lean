import CzTax.Broker.Contracts
import CzTax.CreditInput

/-! Prevod dolozenych udalosti na bezny rocni vstup. Zvoleny kurz a smlouvu dodava uzivatel.
Soucty za stat ani volbu zaokrouhleni nezapisujeme do dedeneho vstupu. -/

namespace CzTax.Broker

open Lean CzLaw.Zdp.Dpfo

/-- Pohyby podle dat a prepoctu ve vypisu. K pouziti pro osobni tok je treba potvrzeni. -/
structure Flow where
  dividends : Rat := 0
  sales : Rat := 0
  purchases : Rat := 0
  fees : Rat := 0
  contracts : Option Rat := none

def Flow.net (f : Flow) : Rat := f.dividends + f.sales - f.purchases - f.fees + f.contracts.getD 0

def Flow.json (f : Flow) : Json :=
  Json.mkObj (f.contracts.toList.map (fun x => ("kontrakty", amountJson x)) ++ [("dividendyPoSrazce", amountJson f.dividends), ("trzby", amountJson f.sales),
    ("nakupy", amountJson f.purchases), ("poplatky", amountJson f.fees), ("celkem", amountJson f.net)])

structure Prepared where
  patch : Json
  audit : Json
  missing : List Json
  rows : List CreditInput.Row
  saleIds : Array String
  flow : Flow
  projection : Option CzViews.Zdp.Dpfo.Contracts.Projection

private structure Total where
  ids : List String := []
  gross : Rat := 0
  withheld : Rat := 0
  rate : Rat

private def dividend (a : InputObj) (id : String) (pay : Payment) (totals : Std.TreeMap String Total) :
    Except String (Json × Std.TreeMap String Total) := do
  let state ← requiredText a "statZdroje"
  unless state.toList.all Char.isUpper && state != "CZ" do
    throw s!"{a.path}.statZdroje: zadejte zahraniční stát velkými písmeny"
  unless ← requiredFlag a "prostyZapocet" do
    throw s!"{a.path}.prostyZapocet: vyžaduji potvrzený prostý zápočet"
  if pay.original == 0 then throw s!"{a.path}.castka: chybí kladná hrubá dividenda"
  let original ← statementAmount a "srazka"
  let tax ← convert a "srazka" original pay.rate
  if original > pay.original || tax > pay.czk then throw s!"{a.path}.srazka: srážka převyšuje příjem"
  let rate ← preciseAmount a "sazbaSmlouvy" 2
  if rate > 100 then throw s!"{a.path}.sazbaSmlouvy: zadejte 0 až 100 na dvě místa"
  let t := (totals.get? state).getD { rate }
  if rate != t.rate then throw s!"{a.path}.sazbaSmlouvy: různé sazby pro stejný stát"
  let entry := Json.mkObj [("castkaKc", amountJson pay.czk), ("srazkaKc", amountJson tax)]
  let updated := { t with
    ids := id :: t.ids, gross := t.gross + pay.czk, withheld := t.withheld + tax }
  return (entry, totals.insert state updated)

/-- Cele Kc potrebujeme az pro soucet za stat. Bez volby nenabizime zadny vypocet. -/
private def annual (a : InputObj) (state key : String) (amount : Rat) : Except String (Except Json Int) := do
  if a.fields.contains key && a.field key .null != .str "?" then
    let value ← requiredAmount a key
    if value != amount.floor && value != amount.ceil then
      throw s!"{a.path}.{key}: potvrďte {amount.floor} nebo {amount.ceil} Kč"
    return .ok value
  if amount.den == 1 then
    if a.fields.contains key then throw s!"{a.path}.{key}: chybí potvrzená částka"
    return .ok amount.num
  return .error (Json.mkObj [("pole", .str s!"broker.potvrzeni.{state}.{key}"),
    ("uhrn", amountJson amount), ("moznosti", toJson [amount.floor, amount.ceil])])

private def dividends (year : Nat) (j b : InputObj) (totals : Std.TreeMap String Total) (mode : ViewInput.Mode) :
    Except String (List (String × Json) × Array Json × List Json × List CreditInput.Row) := do
  if totals.isEmpty then
    for key in ["zaklad", "potvrzeni"] do
      if b.fields.contains key then throw s!"{b.path}.{key}: údaj patří k dividendám"
    return ([], #[], [], [])
  let base ← requiredText b "zaklad"
  unless ["obecny", "samostatny"].contains base do throw s!"{b.path}.zaklad: zvolte obecny nebo samostatny"
  if base == "samostatny" && year < 2021 then
    throw s!"{b.path}.zaklad: samostatný základ je dostupný od roku 2021, zvolte obecny"
  for (obj, key) in [("kapital", "ostatni"), ("samostatnyZaklad", "zahranicniDividendy")] do
    if let some raw := j.fields.get? obj then
      let .obj nested := raw | throw s!"{j.path}.{obj} musí být objekt"
      if nested.contains key then throw s!"{j.path}.{obj}.{key}: nelze spojit s dividendami od brokera"
  if base == "samostatny" then
    if let .ok (.arr items) := (j.field "kapital" .null).getObjVal? "zahranicniPlneni" then
      unless items.isEmpty do
        throw s!"{j.path}.kapital.zahranicniPlneni: ověřte společnou volbu základu podle § 8 odst. 8"
  if j.fields.contains "zapocetZahranicniDane" then
    throw s!"{j.path}.zapocetZahranicniDane: zápočty už vyplývají z dividend od brokera"
  let confirmations ← b.object "potvrzeni" (totals.toList.map Prod.fst)
  let mut missing := #[]
  let mut rows := #[]
  let mut credits := #[]
  let mut sources := #[]
  let mut income := 0
  for (state, total) in totals.toList do
    let a ← confirmations.object state ["prijem", "dan"]
    if mode.credit?.isSome then
      for key in ["prijem", "dan"] do
        if a.field key .null == .str "?" then throw s!"{a.path}.{key}: chybí částka, pro porovnání pole vynechte"
    let gross ← annual a state "prijem" total.gross
    let tax ← annual a state "dan" total.withheld
    let row : CreditInput.Row := ⟨state, base, total.gross, 0, total.withheld, gross.toOption, tax.toOption⟩
    rows := rows.push row
    if mode.credit?.isNone then
      if let .error item := gross then missing := missing.push item
      if let .error item := tax then missing := missing.push item
    let amounts := match mode.credit? with
      | some branch => some (branch.policy.amounts row.facts)
      | none => gross.toOption.bind fun g => tax.toOption.map (g, ·)
    if let some (g, t) := amounts then
      if t > g then throw s!"{a.path}.dan: potvrzená daň převyšuje příjem"
      income := income + g
      credits := credits.push (Json.mkObj [("stat", .str state), ("zaklad", .str base),
        ("prijem", toJson g), ("dan", toJson t), ("sazbaSmlouvy", amountJson total.rate)])
      sources := sources.push (Json.mkObj [("stat", .str state), ("udalosti", toJson total.ids.reverse),
        ("prijemKc", amountJson total.gross), ("danKc", amountJson total.withheld)])
  let dest := if base == "obecny" then ("kapital", "ostatni") else ("samostatnyZaklad", "zahranicniDividendy")
  return ([(dest.1, Json.mkObj [(dest.2, toJson income)]), ("zapocetZahranicniDane", .arr credits)],
    sources, missing.toList, rows.toList)

private def eventKeys := ["druh", "srazka", "srazkaKc"]
private def dividendKeys := ["statZdroje", "sazbaSmlouvy", "prostyZapocet"]
private def saleKeys := ["prodanaCast", "primeNabyti", "prirazeno", "nakup", "poplatky", "bezPoplatku", "trzniHodnota2024"]

/-- Prirazeni nakupu a poplatku dodava uzivatel. Testy osvobozeni provede parseShareSales. -/
private def sale (a : InputObj) (pay : Payment) (method : String) (initial : Rates) (flow : Flow) :
    Except String (Json × Json × Rates × Flow) := do
  let _ ← requiredText a "prodanaCast"
  unless ← requiredFlag a "primeNabyti" do
    throw s!"{a.path}.primeNabyti: očekávám přímo nabyté soukromé akcie bez přeměn a opcí"
  unless ← requiredFlag a "prirazeno" do
    throw s!"{a.path}.prirazeno: přiřaďte prodanou část k nákupu a všem souvisejícím výdajům"
  if (← statementAmount a "srazka") != 0 then throw s!"{a.path}.srazka: prodej se zahraniční srážkou nelze použít"
  if (← centAmount a "srazkaKc") != 0 then throw s!"{a.path}.srazkaKc: očekávám nulovou srážku"
  let purchase ← a.object "nakup" costKeys
  let (buy, rates) ← payment purchase method initial
  if buy.day.toEpochDay.val > pay.day.toEpochDay.val then
    throw s!"{purchase.path}.den: nákup následuje až po prodeji"
  let .obj fees := a.field "poplatky" (Json.mkObj []) | throw s!"{a.path}.poplatky: očekávám poplatky podle ID"
  checkFees a "poplatky" fees.isEmpty
  let mut rates := rates
  let mut expenses := 0
  let mut paid := 0
  let mut detail := []
  for (id, value) in fees.toList do
    let path := a.path ++ ".poplatky." ++ id
    checkId path id
    let fee ← inputObj path value costKeys
    let (cost, next) ← payment fee method rates
    if cost.day.year.toInt > pay.day.year.toInt then throw s!"{path}.den: poplatek z pozdějšího roku"
    rates := next
    expenses := expenses + cost.czk
    if cost.day.year == pay.day.year then paid := paid + cost.czk
    detail := (id, amountJson cost.czk) :: detail
  let item := Json.mkObj ([("nabyti", toJson (toString buy.day)), ("prevod", toJson (toString pay.day)),
    ("trzba", amountJson pay.czk), ("porizovaciCena", amountJson buy.czk), ("vydaje", amountJson expenses)] ++
    (a.fields.get? "trzniHodnota2024").toList.map (("trzniHodnota2024", ·)))
  let converted := Json.mkObj [("castkaKc", amountJson pay.czk), ("nakupKc", amountJson buy.czk),
    ("poplatkyKc", Json.mkObj detail)]
  let purchasePaid := if buy.day.year == pay.day.year then buy.czk else 0
  return (item, converted, rates, { flow with
    sales := flow.sales + pay.czk, purchases := flow.purchases + purchasePaid, fees := flow.fees + paid })

private def readBroker (j : InputObj) :=
  j.object "broker" ["metodaKurzu", "zaklad", "udalosti", "potvrzeni", "vsechnyProdeje", "kontrakty",
    "uplnyPocatek", "dalsiZbytkove", "konecnePozice", "zustatky", "pohyby", "overitHotovost",
    "posouzeni", "mezisoucty", "vypisDo"]

def prepare (year : Nat) (path : String) (input : Json) (mode : ViewInput.Mode := .single)
    (pending := false) : Except String Prepared := do
  let .ok fields := input.getObj? | throw s!"{path} musí být objekt"
  let j : InputObj := ⟨path, fields⟩
  let b ← readBroker j
  unless pending do requireAnnual year b
  if (Params.ofYear? year).isNone || fields.contains "spoluprace" then
    throw s!"{b.path}: očekávám roční výpočet jedné osoby za rok 2020 až 2027"
  let method ← requiredText b "metodaKurzu"
  checkMethod b.path method
  let active := b.fields.contains "kontrakty"
  if !active && (b.fields.contains "konecnePozice" || b.fields.contains "uplnyPocatek" || b.fields.contains "dalsiZbytkove") then
    throw s!"{b.path}.kontrakty: chybí plnění"
  let .obj entries := b.field "udalosti" (Json.mkObj []) | throw s!"{b.path}.udalosti: zadejte pojmenované události"
  let cash ← if pending then pure ({} : CashAudit) else auditCash year b
  cash.requireComplete
  if entries.isEmpty && !active && !b.fields.contains "zustatky" then throw s!"{b.path}.udalosti: chybí události"
  let mut totals : Std.TreeMap String Total := {}
  let mut rates : Rates := { methods := ({} : Std.TreeMap Int String).insert year method }
  let mut converted := []
  let mut flow : Flow := {}
  let mut sales := #[]
  let mut ids := #[]
  for (id, value) in entries.toList do
    let loc := b.path ++ ".udalosti." ++ id
    checkId loc id
    let isSale ← match value.getObjVal? "druh" with
      | .ok (.str "dividenda") => pure false
      | .ok (.str "prodejAkcie") => pure true
      | _ => throw s!"{loc}.druh: očekávám dividenda nebo prodejAkcie"
    let a ← inputObj loc value (paymentKeys ++ eventKeys ++ if isSale then saleKeys else dividendKeys)
    let (pay, next) ← payment a method rates
    rates := next
    if pay.day.year.toInt != (year : Int) then throw s!"{loc}.den: datum mimo zadaný rok"
    if isSale then
      let (item, detail, next, updated) ← sale a pay method rates flow
      flow := updated
      rates := next
      sales := sales.push item
      ids := ids.push id
      converted := (id, detail) :: converted
    else
      let (entry, updated) ← dividend a id pay totals
      totals := updated
      converted := (id, entry) :: converted
  let (derived, sources, missing, rows) ← dividends year j b totals mode
  let (projection, extra) ← if active && !pending then do
      let l ← ledger year b method rates
      let p ← selectContracts year j b l mode
      flow := {flow with contracts := some (l.cash year)}
      pure (some p, [("kontrakty", l.json year)])
    else pure (none, [])
  if let some p := projection then
    for lot in p.lots do
      let some sale := lot.transfer | continue
      if sale.transferred.year.toInt != (year : Int) then continue
      let some row := lot.sale | throw s!"{lot.id}: chybí doklad o prodeji akcií"
      sales := sales.push (stockSale sale)
      ids := ids.push row.id
  let mut derived := derived
  if !sales.isEmpty then
    unless ← requiredFlag b "vsechnyProdeje" do
      throw s!"{b.path}.vsechnyProdeje: zahrňte všechny prodeje včetně ostatních brokerů"
    if let some raw := fields.get? "ostatni" then
      let .obj other := raw | throw s!"{path}.ostatni musí být objekt"
      if other.contains "akcie" then throw s!"{path}.ostatni.akcie: prodeje už vyplývají z výpisu"
    derived := ("ostatni", Json.mkObj [("akcie", .arr sales)]) :: derived
  else if b.fields.contains "vsechnyProdeje" && !(pending && active) then
    throw s!"{b.path}.vsechnyProdeje: chybí spárované prodeje"
  let patch := Json.mkObj derived
  let audit := Json.mkObj (extra ++ [("hotovost", cash.json), ("podklady", .obj b.fields), ("prepocet", Json.mkObj converted),
    ("soucty", .arr sources), ("vstup", patch), ("prodeje", toJson ids)])
  let net := totals.toList.foldl (fun n t => n + t.2.gross - t.2.withheld) 0
  return ⟨patch, audit, missing, rows, ids, { flow with dividends := net }, projection⟩

/-- Chybu rocniho vstupu vratime pod ID prodeje, odkud pochazi. -/
def Prepared.sourceError (r : Prepared) (path msg : String) : String := Id.run do
  for (id, i) in r.saleIds.toList.zipIdx do
    let field := s!"{path}.ostatni.akcie[{i}]"
    if msg.startsWith field then
      let attached := r.projection.any fun p => p.lots.any fun l => l.sale.any (·.id == id)
      let group := if attached then "kontrakty" else "udalosti"
      return msg.replace field s!"{path}.broker.{group}.{id}"
  return msg

def inspectContracts (value : Json) : Except String String := do
  let root ← inputObj "$" (← InputNames.statement value) ["rok", "broker"] InputNames.annualKeys
  let year := (← requiredAmount root "rok").toNat
  let b ← readBroker root
  let through ← interimEnd year b
  let method ← requiredText b "metodaKurzu"
  checkMethod b.path method
  let audit ← if b.fields.contains "kontrakty" || b.fields.contains "konecnePozice" then
    ledger year b method { methods := ({} : Std.TreeMap Int String).insert year method } through
    else pure ({} : Ledger)
  let cash ← auditCash year b through
  let mut result := (audit.json year through).setObjVal! "hotovost" cash.json
  if b.fields.contains "vypisDo" then
    result := (result.setObjVal! "vypisDo" (b.field "vypisDo" .null)).setObjVal! "prubezny" (toJson through.isSome)
  if !cash.errors.isEmpty || !cash.pending.isEmpty then result := result.setObjVal! "celkem" .null
  return result.compress

end CzTax.Broker

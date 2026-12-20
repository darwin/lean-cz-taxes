import CzTax.Broker.Money
import CzTax.ViewInput
open CzLaw.Zdp.Dpfo

/-! Parsovani radku, kontrola ID a uplnosti, prirazeni nakladu k jednotlivym udalostem. -/

namespace CzTax.Broker
open Lean hiding Position
open CzViews.Zdp.Dpfo.Contracts

private def contractKeys := ["kontrakt", "nastroj", "role", "plneni", "obchod", "narok", "vyporadani",
  "mnozstvi", "smer", "definitivni", "pravidla", "akcie", "strategie", "puvodniZdaneni", "budouciPrevod",
  "pocetAkcii", "bezPoplatku", "nakladyKontraktu"]

private def code (a : InputObj) (key : String) (values : List String) : Except String String := do
  let value ← label a key
  unless values.contains value do throw s!"{a.path}.{key}: očekávám {String.intercalate ", " values}"
  return value

private def reference (a : InputObj) (key : String) : Except String (Option String) := do
  unless a.fields.contains key do return none
  let id ← label a key
  checkId (a.path ++ "." ++ key) id
  return some id

private def readEvent (path id method : String) (value : Json) (initial : Rates) :
    Except String (Event × Rates) := do
  checkId path id
  let a ← inputObj path value (costKeys ++ contractKeys)
  let contract ← label a "kontrakt"
  checkId (path ++ ".kontrakt") contract
  let (pay, rates) ← payment a method initial
  let .obj items := a.field "nakladyKontraktu" (Json.mkObj [])
    | throw s!"{path}.nakladyKontraktu: očekávám poplatky podle ID"
  if items.isEmpty != (← flag a "bezPoplatku") then
    throw s!"{path}.nakladyKontraktu: přiřaďte všechny poplatky nebo potvrďte bezPoplatku"
  let mut rates := rates
  let mut fees : List Fee := []
  for (key, raw) in items.toList do
    let field := path ++ ".nakladyKontraktu." ++ key
    checkId field key
    let obj ← inputObj field raw costKeys
    let (fee, next) ← payment obj method rates
    rates := next
    fees := ⟨key, fee.day, fee.czk⟩ :: fees
  let prior ← if a.fields.contains "puvodniZdaneni" then
      some <$> code a "puvodniZdaneni" ["nepodano", "zdaneno", "osvobozeno", "nezahrnuto"]
    else pure none
  let futureTransfer ← if a.fields.contains "budouciPrevod" then some <$> requiredFlag a "budouciPrevod" else pure none
  let e : Event := {
    id, contract, fees := fees.reverse, prior, futureTransfer
    instrument := ← code a "nastroj" ["call", "put", "future"]
    role := ← code a "role" ["dlouha", "kratka"]
    action := ← label a "plneni"
    trade := ← requiredDate a "obchod", claim := ← requiredDate a "narok"
    paid := pay.day, settled := ← requiredDate a "vyporadani"
    quantity := (← requiredAmount a "mnozstvi").toNat
    direction := ← code a "smer" ["prijem", "vydaj", "zadny"]
    amount := pay.czk, final := ← requiredFlag a "definitivni", terms := ← label a "pravidla"
    stock := ← reference a "akcie", strategy := ← reference a "strategie"
    shares := (← optionalAmount a "pocetAkcii").map Int.toNat }
  return (e, rates)

structure Ledger where
  positions : List Position := []
  skipped : List Json := []
  converted : List (String × Json) := []

def Ledger.cash (l : Ledger) (year : Nat) : Rat :=
  ((l.positions.flatMap (·.events)).map (·.cash year)).sum

def Ledger.json (l : Ledger) (year : Nat) : Json :=
  let position (p : Position) := Json.mkObj [("kontrakt", toJson p.opening.contract),
    ("otevreni", toJson p.opening.id), ("uzavreni", toJson p.closing.id),
    ("mnozstvi", toJson p.opening.quantity), ("akcie", toJson p.closing.stock),
    ("udalosti", toJson (p.events.map (·.id))), ("tok", amountJson (p.events.map (·.cash year)).sum)]
  Json.mkObj [("vyklady", toJson ((available l.positions).map (·.spec.id))),
    ("pozice", toJson (l.positions.map position)), ("prepocet", Json.mkObj l.converted),
    ("vynechane", toJson l.skipped), ("dilciTok", amountJson (l.cash year)),
    ("celkem", if l.skipped.isEmpty then amountJson (l.cash year) else .null)]

private def omission (id : String) (ids : List String) (reason : String) :=
  Json.mkObj [("kontrakt", toJson id), ("udalosti", toJson ids), ("duvod", toJson reason)]

def ledger (b : InputObj) (method : String) (initial : Rates) : Except String Ledger := do
  let .obj items := b.field "kontrakty" .null | throw s!"{b.path}.kontrakty: očekávám události podle ID"
  if items.isEmpty then throw s!"{b.path}.kontrakty: chybí události"
  let .obj other := b.field "udalosti" (Json.mkObj []) | throw s!"{b.path}.udalosti: očekávám objekt"
  let mut costs := other.toList.flatMap fun (_, raw) =>
    ((raw.getObjVal? "poplatky" >>= Json.getObj?).toOption.map (·.toList.map Prod.fst)).getD []
  let mut rates := initial
  let mut groups : Std.TreeMap String (List Event) := {}
  let mut incomplete : Std.TreeMap String (List String × String) := {}
  let mut converted := []
  for (id, value) in items.toList do
    let path := b.path ++ ".kontrakty." ++ id
    if other.contains id then throw s!"{path}: ID události se opakuje ve výpisu"
    match readEvent path id method value rates with
    | .error msg =>
      let key := (value.getObjValAs? String "kontrakt").toOption.getD id
      let previous := incomplete.getD key ([], msg)
      incomplete := incomplete.insert key (id :: previous.1, previous.2)
    | .ok (e, next) =>
      rates := next
      for fee in e.fees do
        if costs.contains fee.id then throw s!"{path}.nakladyKontraktu.{fee.id}: opakovaný poplatek"
        costs := fee.id :: costs
      groups := groups.insert e.contract (e :: groups.getD e.contract [])
      let row := Json.mkObj [("kontrakt", toJson e.contract), ("castkaKc", amountJson e.amount),
        ("poplatkyKc", Json.mkObj (e.fees.map fun fee => (fee.id, amountJson fee.cost)))]
      converted := (id, row) :: converted
  let complete ← flag b "uplnyPocatek"
  let mut positions := []
  let mut missing := []
  let mut batches := other.toList.filterMap fun (_, raw) => (raw.getObjValAs? String "prodanaCast").toOption
  for (key, (ids, msg)) in incomplete.toList do
    missing := omission key (ids ++ ((groups.getD key []).map (·.id))) msg :: missing
  for (key, events) in groups.toList do
    if incomplete.contains key then continue
    let ids := events.map (·.id)
    if !complete then
      missing := omission key ids s!"{b.path}.uplnyPocatek: doložte všechny počáteční pozice." :: missing
      continue
    match reconstruct events with
    | .error msg => missing := omission key ids msg :: missing
    | .ok p =>
      if let some stock := p.closing.stock then
        if batches.contains stock then throw s!"{b.path}.kontrakty.{p.closing.id}.akcie: opakovaná dávka {stock}"
        batches := stock :: batches
      positions := p :: positions
  return ⟨positions.reverse, missing.reverse, converted⟩

def selectContracts (year : Nat) (j b : InputObj) (l : Ledger) (mode : ViewInput.Mode) :
    Except String Projection := do
  let loc := b.path ++ ".kontrakty"
  if let some item := l.skipped.head? then
    let id := (item.getObjValAs? String "kontrakt").toOption.getD ""
    let reason := (item.getObjValAs? String "duvod").toOption.getD ""
    throw s!"{loc}.{id}: {reason} Dílčí přehled a vynechaná ID zobrazí příkaz kontrakty."
  if let .compare _ := mode then throw s!"{loc}: nelze spojit různé otázky v jednom porovnání"
  if let .disabled := mode then throw s!"{loc}: vyžaduje roční výpočet"
  let other := j.field "ostatni" (Json.mkObj [])
  for key in ["derivaty", "skupinyDerivatu"] do
    if (other.getObjVal? key).isOk then throw s!"{j.path}.ostatni.{key}: nelze spojit s {loc}"
  let v ← j.object "volbaVykladu" ["kontrakty"]
  let saved ← if v.fields.contains "kontrakty" then some <$> label v "kontrakty" else pure none
  let possible := available l.positions
  let known := saved.bind fun id => possible.find? (·.spec.id == id)
  if saved.isSome && known.isNone then throw s!"{v.path}.kontrakty: neznámý nebo nepoužitelný výklad"
  let some policy := mode.policy.orElse (fun _ => known)
    | throw s!"{v.path}.kontrakty: zvolte výklad nebo použijte příkaz vyklady"
  unless b.fields.contains "dalsiZbytkove" do
    throw s!"{b.path}.dalsiZbytkove: doložte další příjmy a výdaje celého zbytkového druhu, i když jsou nulové"
  let additional ← derivativeAmount (← b.object "dalsiZbytkove" ["prijmy", "vydaje"])
  project year l.positions additional policy saved

private def groupName (year : Nat) : Kind → String
  | .transfer => "§ 10 odst. 1 písm. b) bod 3"
  | .residual => if year == 2025 then "§ 10 odst. 1 písm. q)" else "§ 10 odst. 1 písm. r)"
  | .independent => "Samostatný druh derivátů"
  | .denied => "Bez přiřazeného příjmu"
  | .stock => "Dávka akcií"

private def describeGroup (p : Projection) (t : Taxpayer) (k : Kind) : Json :=
  let ids := (p.inKind k).map (·.id)
  let d := p.total k
  let c := t.other.crypto
  let exempt := c.withinLimit cryptoExemptLimit
  let crypto : DerivativeIncome := ⟨c.excludedProceeds + if exempt then 0 else c.proceeds,
    c.excludedCost + if exempt then 0 else c.cost⟩
  let combined : DerivativeIncome := if k == .transfer then
      ⟨d.proceeds + crypto.proceeds, d.cost + crypto.cost⟩ else d
  let includeCrypto := k == .transfer && (crypto.proceeds != 0 || crypto.cost != 0)
  let used : DerivativeIncome := match k with
    | .denied => {}
    | .residual => combined.afterExemption
    | _ => combined
  Json.mkObj [("druh", toJson (groupName p.year k)),
    ("vstupy", toJson (ids ++ if includeCrypto then ["zdanitelné krypto"] else [])),
    ("prijmy", amountJson combined.proceeds), ("vydaje", amountJson combined.cost),
    ("zdanitelnePrijmy", amountJson used.proceeds), ("zaklad", amountJson used.gain),
    ("osvobozeno", amountJson (combined.proceeds - used.proceeds)),
    ("neuplatneneVydaje", amountJson (combined.cost - min used.cost used.proceeds))]

def stockSale (s : ShareSale) : Json :=
  Json.mkObj [("nabyti", toJson (toString s.acquired)), ("prevod", toJson (toString s.transferred)),
    ("trzba", amountJson s.proceeds), ("porizovaciCena", amountJson s.purchase), ("vydaje", amountJson s.expenses)]

private def describeLot (lot : Lot) : Json :=
  Json.mkObj [("akcie", toJson lot.id), ("kontrakt", toJson lot.contract), ("pocetAkcii", toJson lot.quantity),
    ("premieUAkcii", toJson lot.attached), ("nabytiId", toJson lot.acquired.id),
    ("nabyti", toJson (toString lot.acquired.settled)), ("porizovaciCena", amountJson lot.basis),
    ("prodejId", toJson (lot.sale.map (·.id))), ("prodej", (lot.transfer.map stockSale).getD .null),
    ("casovyTest", toJson (lot.transfer.map ShareSale.longHeld))]

def describeProjection (p : Projection) (t : Taxpayer) : ViewInput.Record :=
  let src (e : Entry) := Json.mkObj [("id", toJson e.id), ("udalost", toJson e.event),
    ("kontrakt", toJson e.contract), ("rok", toJson e.year), ("druh", toJson (groupName e.year e.kind)),
    ("vymezeni", toJson s!"{e.contract} {e.action} · {e.year} · {groupName e.year e.kind}"),
    ("prijmy", amountJson e.amount.proceeds), ("vydaje", amountJson e.amount.cost)]
  let kinds := [Kind.transfer, .residual, .independent, .denied].filter (fun k => !(p.inKind k).isEmpty)
  let spec := p.policy.spec
  let spec := if kinds.contains .transfer then { spec with rules := ``Transfers.withTaxable :: spec.rules } else spec
  let notes := ["Pouze soukromé obchody. Právní zařazení a průkaznost výdajů ověřte před podáním.",
    "Doložte celý druh, včetně příjmů mimo brokera. Platby z výpisu odeberte z dalšího toku."]
  let prior := p.positions.filterMap fun position => position.opening.prior.map fun status =>
    Json.mkObj [("kontrakt", toJson position.opening.contract), ("rok", toJson position.opening.year),
      ("puvodniZdaneni", toJson status), ("overitPriznani", toJson (status != "nepodano" && position.spans))]
  let cash := ((p.positions.flatMap (·.events)).map (·.cash p.year)).sum
  ⟨spec, notes, p.saved, [("drivejsiPosouzeni", toJson prior), ("tokKontraktu", amountJson cash),
    ("pole", toJson "volbaVykladu.kontrakty"), ("akcie", toJson (p.lots.map describeLot)),
    ("vstupy", toJson (p.entries.map src)), ("skupiny", toJson (kinds.map (describeGroup p t)))]⟩

def inspectContracts (value : Json) : Except String String := do
  let root ← inputObj "$" value ["rok", "broker"]
  let year := (← requiredAmount root "rok").toNat
  let .obj fields := root.field "broker" .null | throw "$.broker: chybí podklady"
  let b : InputObj := ⟨"broker", fields⟩
  let method ← requiredText b "metodaKurzu"
  checkMethod b.path method
  let audit ← ledger b method { methods := ({} : Std.TreeMap Int String).insert year method }
  return (audit.json year).compress

end CzTax.Broker

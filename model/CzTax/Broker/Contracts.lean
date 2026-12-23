import CzTax.Broker.Cash
import CzTax.ViewInput
import CzTax.InputNames
open CzLaw.Zdp.Dpfo

/-! Parsovani radku, kontrola ID a uplnosti, prirazeni nakladu k jednotlivym udalostem. -/

namespace CzTax.Broker
open Lean hiding Position
open CzViews.Zdp.Dpfo.Contracts

private def contractKeys := ["kontrakt", "nastroj", "role", "plneni", "obchod", "narok", "vyporadani",
  "mnozstvi", "smer", "definitivni", "pravidla", "akcie", "strategie", "puvodniZdaneni", "budouciPrevod",
  "pocetAkcii", "rozdeleni", "bezPoplatku", "nakladyKontraktu"]

private def code (a : InputObj) (key : String) (values : List String) : Except String String := do
  let value ← label a key
  unless values.contains value do
    let options := if key == "nastroj" then values.map (InputNames.preferred "broker.kontrakty.*.nastroj") else values
    throw s!"{a.path}.{key}: očekávám {String.intercalate ", " options}"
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
  checkFees a "nakladyKontraktu" items.isEmpty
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
  if a.fields.contains "rozdeleni" then
    let _ ← code a "rozdeleni" ["pomerne"]
  let e : Event := {
    id, contract, fees := fees.reverse, prior, futureTransfer
    proportional := a.fields.contains "rozdeleni"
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
  batches : List Batch := []
  skipped : List Json := []
  converted : List (String × Json) := []

def Ledger.positions (l : Ledger) := l.batches.flatMap (·.parts)

def Ledger.cash (l : Ledger) (year : Nat) : Rat :=
  ((l.batches.flatMap (·.events)).map (·.cash year)).sum

def Ledger.json (l : Ledger) (year : Nat) (through : Option Std.Time.PlainDate := none) : Json :=
  let balanceKey := if through.isSome then "zbyvaKVypisu" else "zbyvaNaKonciRoku"
  let part (p : Position) := Json.mkObj [("uzavreni", toJson (p.closing.map (·.id))),
    ("mnozstvi", toJson p.opening.quantity), ("premieKc", amountJson p.opening.amount),
    ("poplatkyOtevreniKc", amountJson p.opening.charges)]
  let position (p : Batch) :=
    let close := if p.parts.length == 1 then p.parts.head?.bind (·.closing) else none
    let history := p.balances.map fun (id, count) => Json.mkObj [("udalost", toJson id), ("zbyva", toJson count)]
    Json.mkObj [("kontrakt", toJson p.opening.contract), ("otevreni", toJson p.opening.id),
      ("uzavreni", toJson (close.map (·.id))), ("mnozstvi", toJson p.opening.quantity),
      ("akcie", toJson (close.bind (·.stock))), (balanceKey, toJson p.remaining),
      ("prubeh", toJson history), ("casti", toJson (p.parts.map part)),
      ("udalosti", toJson (p.events.map (·.id))), ("tok", amountJson (p.events.map (·.cash year)).sum)]
  Json.mkObj [("vyklady", if through.isSome then .arr #[] else toJson ((available l.positions).map (·.spec.id))),
    ("pozice", toJson (l.batches.map position)), ("prepocet", Json.mkObj l.converted),
    ("vynechane", toJson l.skipped), ("dilciTok", amountJson (l.cash year)),
    ("celkem", if l.skipped.isEmpty && through.isNone then amountJson (l.cash year) else .null)]

private def omission (id : String) (ids : List String) (reason : String) :=
  Json.mkObj [("kontrakt", toJson id), ("udalosti", toJson ids), ("duvod", toJson reason)]

/-- Klice v tabulce identifikuji udalosti. ID celeho kontraktu nemusi byt klicem zadneho radku. -/
def omissionError (b : InputObj) (item : Json) : String := Id.run do
  let id := (item.getObjValAs? String "kontrakt").toOption.getD ""
  let reason := (((item.getObjValAs? String "duvod").toOption.getD "").dropEndWhile '.').toString
  if reason.startsWith "$." then return s!"{reason} (kontrakt {id})."
  let events := (item.getObjValAs? (List String) "udalosti").toOption.getD []
  -- Duvod zacina ID udalosti, pripadne i jejim polem.
  let split := if events.any fun event => reason.startsWith (event ++ ":") || reason.startsWith (event ++ ".")
    then "." else ": "
  return s!"{b.path}.kontrakty{split}{reason} (kontrakt {id})."

def ledger (year : Nat) (b : InputObj) (method : String) (initial : Rates)
    (through : Option Std.Time.PlainDate := none) : Except String Ledger := do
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
  let .obj states := b.field "konecnePozice" (Json.mkObj [])
    | throw s!"{b.path}.konecnePozice: očekávám doklady podle ID kontraktu"
  let mut confirmed : Std.TreeMap String Nat := {}
  for (id, raw) in states.toList do
    let path := s!"{b.path}.konecnePozice.{id}"
    if !groups.contains id && !incomplete.contains id then throw s!"{path}: chybí podklady kontraktu"
    let a ← inputObj path raw ["mnozstvi", "doklad"]
    let _ ← label a "doklad"
    confirmed := confirmed.insert id (← requiredAmount a "mnozstvi").toNat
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
    match reconstruct events year (confirmed.get? key) through with
    | .error msg =>
      -- Stav na konci obdobi ma vlastni pole mimo tabulku udalosti.
      missing := omission key ids (if msg.startsWith "konecnePozice." then s!"{b.path}.{msg}" else msg) :: missing
    | .ok p =>
      for piece in p.parts do
        let some close := piece.closing | continue
        let some stock := close.stock | continue
        if batches.contains stock then throw s!"{b.path}.kontrakty.{close.id}.akcie: opakovaná dávka {stock}"
        batches := stock :: batches
      positions := p :: positions
  return ⟨positions.reverse, missing.reverse, converted⟩

def selectContracts (year : Nat) (j b : InputObj) (l : Ledger) (mode : ViewInput.Mode) :
    Except String Projection := do
  let loc := b.path ++ ".kontrakty"
  if let some item := l.skipped.head? then
    throw s!"{omissionError b item} Dílčí přehled a vynechaná ID zobrazí příkaz kontrakty."
  if let .compare _ := mode then throw s!"{loc}: nelze spojit různé otázky v jednom porovnání"
  if let .disabled := mode then throw s!"{loc}: vyžaduje roční výpočet"
  let other := j.field "ostatni" (Json.mkObj [])
  for key in ["derivaty", "skupinyDerivatu"] do
    if (other.getObjVal? key).isOk then throw s!"{j.path}.ostatni.{key}: nelze spojit s {loc}"
  let v ← j.object "volbaVykladu" ["kontrakty", "seskupeni"]
  if v.fields.contains "seskupeni" then
    throw s!"{v.path}.seskupeni: pole patří k ostatni.skupinyDerivatu, u výpisu použijte volbaVykladu.kontrakty"
  let saved ← if v.fields.contains "kontrakty" then some <$> label v "kontrakty" else pure none
  -- Rada let opakuje jednu volbu i v roce, kde ji zadna pozice nevyuzije.
  let known := saved.bind fun id => policies.find? (·.spec.id == id)
  let names (choices : List Policy) := String.intercalate ", " <|
    choices.map fun c => InputNames.preferred "volbaVykladu.kontrakty" c.spec.id
  if saved.isSome && known.isNone then throw s!"{v.path}.kontrakty: neznámý výklad, zadejte {names policies}"
  let some policy := mode.policy.orElse (fun _ => known)
    | throw s!"{v.path}.kontrakty: zvolte {names (available l.positions)}, nebo použijte příkaz vyklady"
  unless b.fields.contains "dalsiZbytkove" do
    throw s!"{b.path}.dalsiZbytkove: doložte další příjmy a výdaje celého zbytkového druhu, i když jsou nulové"
  let additional ← derivativeAmount (← b.object "dalsiZbytkove" ["prijmy", "vydaje"])
  match project year l.positions additional policy saved with
  | .ok p => return p
  | .error msg => throw s!"{loc}.{msg}"

private def groupName (year : Nat) : Kind → String
  | .transfer => "§ 10 odst. 1 písm. b) bod 3"
  | .residual => if year ≤ 2023 then "§ 10 odst. 1 (jiný příjem)" else if year ≤ 2025 then "§ 10 odst. 1 písm. q)" else "§ 10 odst. 1 písm. r)"
  | .independent => "Samostatný druh derivátů"
  | .denied => "Bez přiřazeného příjmu"
  | .deferred => "Otevřená pozice, čeká na vypořádání"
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
    | .residual => combined.afterExemption p.year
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
  let notes := notes ++ (if p.positions.any (·.divided) then
    ["Poměrné rozdělení stejných kusů. Zbytek do haléře zůstává u dalších kusů."] else []) ++
    (if p.positions.any (·.closing.isNone) then
      ["Pozice zůstává otevřená. Výklad podle uzavření čeká na vypořádání, u koupeného práva zatím neuplatňujeme cenu."] else [])
  let review := (p.positions.filter (·.checkPrior p.year)).map (·.opening.id)
  let openings := (p.positions.map (·.opening)).eraseDupsBy (fun x y => x.id == y.id)
  let history := openings.filter fun o => o.prior.isSome || review.contains o.id
  let notes := notes ++ (if history.any (·.prior.isNone) then
    ["Původní posouzení prémie není doloženo. Výpočet je hypotetický. Ověřte dřívější přiznání."] else [])
  let prior := history.map fun o =>
    Json.mkObj [("kontrakt", toJson o.contract), ("rok", toJson o.year), ("puvodniZdaneni", toJson o.prior),
      ("overitPriznani", toJson (o.prior != some "nepodano" && review.contains o.id))]
  let cash := ((p.positions.flatMap (·.events)).map (·.cash p.year)).sum
  ⟨spec, notes, p.saved, [("drivejsiPosouzeni", toJson prior), ("tokKontraktu", amountJson cash),
    ("pole", toJson "volbaVykladu.kontrakty"), ("akcie", toJson (p.lots.map describeLot)),
    ("vstupy", toJson (p.entries.map src)), ("skupiny", toJson (kinds.map (describeGroup p t)))]⟩

end CzTax.Broker

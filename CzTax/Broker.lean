import CzTax.Input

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

def Flow.net (f : Flow) : Rat := f.dividends + f.sales - f.purchases - f.fees

def Flow.json (f : Flow) : Json :=
  Json.mkObj [("dividendyPoSrazce", amountJson f.dividends), ("trzby", amountJson f.sales),
    ("nakupy", amountJson f.purchases), ("poplatky", amountJson f.fees), ("celkem", amountJson f.net)]

structure Prepared where
  patch : Json
  audit : Json
  missing : List Json
  saleIds : Array String
  flow : Flow

private structure Payment where
  day : Std.Time.PlainDate
  rate : Rat
  original : Rat
  czk : Rat

private structure Rates where
  methods : Std.TreeMap Int String := {}
  quotes : Std.TreeMap String Rat := {}

private def checkMethod (path method : String) : Except String Unit := do
  unless ["denni", "jednotny"].contains method do throw s!"{path}.metodaKurzu: zvolte denni nebo jednotny"

private def checkId (path id : String) : Except String Unit := do
  unless id.toList.head?.any Char.isAlpha && id.toList.all (fun c => c.isAlphanum || c == '_') do
    throw s!"{path}: neplatné ID"

/-- U haleroveho zbytku musi sousedni haler dolozit uzivatel. -/
private def convert (a : InputObj) (key : String) (value rate : Rat) : Except String Rat := do
  let cents := value * rate * 100
  let field := key ++ "Kc"
  unless a.fields.contains field do
    if cents.den != 1 then throw s!"{a.path}.{field}: potvrďte částku na haléře"
    return value * rate
  let confirmed ← centAmount a field
  checkConversion (a.path ++ "." ++ field) cents (confirmed * 100).floor
  return confirmed

private def payment (a : InputObj) (method : String) (rates : Rates) : Except String (Payment × Rates) := do
  let day ← requiredDate a "den"
  let method ← if a.fields.contains "metodaKurzu" then requiredText a "metodaKurzu" else pure method
  checkMethod a.path method
  if (rates.methods.get? day.year.toInt).any (· != method) then
    throw s!"{a.path}.metodaKurzu: různé metody pro stejný rok"
  let currency ← requiredText a "mena"
  unless currency.length == 3 && currency.toList.all Char.isUpper do
    throw s!"{a.path}.mena: očekávám třípísmenný kód měny"
  let rate ← exchangeRate a currency (← requiredAmount a "jednotek")
  let key := currency ++ (if method == "denni" then toString day else toString day.year.toInt)
  if (rates.quotes.get? key).any (· != rate) then
    throw s!"{a.path}.kurz: různý kurz téže měny pro stejné období"
  let original ← preciseAmount a "castka"
  let czk ← convert a "castka" original rate
  return (⟨day, rate, original, czk⟩,
    ⟨rates.methods.insert day.year.toInt method, rates.quotes.insert key rate⟩)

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
  let original ← preciseAmount a "srazka"
  let tax ← convert a "srazka" original pay.rate
  if original > pay.original || tax > pay.czk then throw s!"{a.path}.srazka: srážka převyšuje příjem"
  let rate ← preciseAmount a "sazbaSmlouvy"
  if rate > 100 || (rate * 100).den != 1 then throw s!"{a.path}.sazbaSmlouvy: zadejte 0 až 100 na dvě místa"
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

private def dividends (j b : InputObj) (totals : Std.TreeMap String Total) :
    Except String (List (String × Json) × Array Json × List Json) := do
  if totals.isEmpty then
    for key in ["zaklad", "potvrzeni"] do
      if b.fields.contains key then throw s!"{b.path}.{key}: údaj patří k dividendám"
    return ([], #[], [])
  let base ← requiredText b "zaklad"
  unless ["obecny", "samostatny"].contains base do throw s!"{b.path}.zaklad: zvolte obecny nebo samostatny"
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
  let mut credits := #[]
  let mut sources := #[]
  let mut income := 0
  for (state, total) in totals.toList do
    let a ← confirmations.object state ["prijem", "dan"]
    let gross ← annual a state "prijem" total.gross
    let tax ← annual a state "dan" total.withheld
    if let .error item := gross then missing := missing.push item
    if let .error item := tax then missing := missing.push item
    if let (.ok g, .ok t) := (gross, tax) then
      if t > g then throw s!"{a.path}.dan: potvrzená daň převyšuje příjem"
      income := income + g
      credits := credits.push (Json.mkObj [("stat", .str state), ("zaklad", .str base),
        ("prijem", toJson g), ("dan", toJson t), ("sazbaSmlouvy", amountJson total.rate)])
      sources := sources.push (Json.mkObj [("stat", .str state), ("udalosti", toJson total.ids.reverse),
        ("prijemKc", amountJson total.gross), ("danKc", amountJson total.withheld)])
  let dest := if base == "obecny" then ("kapital", "ostatni") else ("samostatnyZaklad", "zahranicniDividendy")
  return ([(dest.1, Json.mkObj [(dest.2, toJson income)]), ("zapocetZahranicniDane", .arr credits)],
    sources, missing.toList)

private def paymentKeys := ["den", "mena", "kurz", "jednotek", "castka", "castkaKc"]
private def eventKeys := ["druh", "srazka", "srazkaKc"]
private def dividendKeys := ["statZdroje", "sazbaSmlouvy", "prostyZapocet"]
private def saleKeys := ["prodanaCast", "primeNabyti", "prirazeno", "nakup", "poplatky", "bezPoplatku", "trzniHodnota2024"]
private def costKeys := "metodaKurzu" :: paymentKeys

/-- Prirazeni nakupu a poplatku dodava uzivatel. Testy osvobozeni provede parseShareSales. -/
private def sale (a : InputObj) (pay : Payment) (method : String) (initial : Rates) (flow : Flow) :
    Except String (Json × Json × Rates × Flow) := do
  let _ ← requiredText a "prodanaCast"
  unless ← requiredFlag a "primeNabyti" do
    throw s!"{a.path}.primeNabyti: očekávám přímo nabyté soukromé akcie bez přeměn a opcí"
  unless ← requiredFlag a "prirazeno" do
    throw s!"{a.path}.prirazeno: přiřaďte prodanou část k nákupu a všem souvisejícím výdajům"
  if (← preciseAmount a "srazka") != 0 then throw s!"{a.path}.srazka: prodej se zahraniční srážkou nelze použít"
  if (← centAmount a "srazkaKc") != 0 then throw s!"{a.path}.srazkaKc: očekávám nulovou srážku"
  let purchase ← a.object "nakup" costKeys
  let (buy, rates) ← payment purchase method initial
  if buy.day.toEpochDay.val > pay.day.toEpochDay.val then
    throw s!"{purchase.path}.den: nákup následuje až po prodeji"
  let .obj fees := a.field "poplatky" (Json.mkObj []) | throw s!"{a.path}.poplatky: očekávám poplatky podle ID"
  if fees.isEmpty != (← flag a "bezPoplatku") then
    throw s!"{a.path}.poplatky: zadejte přiřazené poplatky nebo potvrďte bezPoplatku"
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

def prepare (year : Nat) (path : String) (input : Json) : Except String Prepared := do
  let .ok fields := input.getObj? | throw s!"{path} musí být objekt"
  let j : InputObj := ⟨path, fields⟩
  let b ← j.object "broker" ["metodaKurzu", "zaklad", "udalosti", "potvrzeni", "vsechnyProdeje"]
  if (Params.ofYear? year).isNone || fields.contains "spoluprace" then
    throw s!"{b.path}: očekávám roční výpočet jedné osoby za rok 2025 až 2027"
  let method ← requiredText b "metodaKurzu"
  checkMethod b.path method
  let .obj entries := b.field "udalosti" .null | throw s!"{b.path}.udalosti: zadejte pojmenované události"
  if entries.isEmpty then throw s!"{b.path}.udalosti: chybí události"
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
  let (derived, sources, missing) ← dividends j b totals
  let mut derived := derived
  if !sales.isEmpty then
    unless ← requiredFlag b "vsechnyProdeje" do
      throw s!"{b.path}.vsechnyProdeje: zahrňte všechny prodeje včetně ostatních brokerů"
    if let some raw := fields.get? "ostatni" then
      let .obj other := raw | throw s!"{path}.ostatni musí být objekt"
      if other.contains "akcie" then throw s!"{path}.ostatni.akcie: prodeje už vyplývají z výpisu"
    derived := ("ostatni", Json.mkObj [("akcie", .arr sales)]) :: derived
  else if b.fields.contains "vsechnyProdeje" then
    throw s!"{b.path}.vsechnyProdeje: chybí spárované prodeje"
  let patch := Json.mkObj derived
  let audit := Json.mkObj [("podklady", .obj b.fields), ("prepocet", Json.mkObj converted),
    ("soucty", .arr sources), ("vstup", patch), ("prodeje", toJson ids)]
  let net := totals.toList.foldl (fun n t => n + t.2.gross - t.2.withheld) 0
  return ⟨patch, audit, missing, ids, { flow with dividends := net }⟩

/-- Chybu rocniho vstupu vratime pod ID prodeje, odkud pochazi. -/
def Prepared.sourceError (r : Prepared) (path msg : String) : String := Id.run do
  for (id, i) in r.saleIds.toList.zipIdx do
    let field := s!"{path}.ostatni.akcie[{i}]"
    if msg.startsWith field then return msg.replace field s!"{path}.broker.udalosti.{id}"
  return msg

end CzTax.Broker

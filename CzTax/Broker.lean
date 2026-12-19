import CzTax.Input

/-! Prevod dolozenych udalosti na bezny rocni vstup. Zvoleny kurz a smlouvu dodava uzivatel.
Soucty za stat ani volbu zaokrouhleni nezapisujeme do dedeneho vstupu. -/

namespace CzTax.Broker

open Lean CzLaw.Zdp.Dpfo

structure Prepared where
  patch : Json
  audit : Json
  missing : List Json

private structure Payment where
  day : Std.Time.PlainDate
  currency : String
  rate : Rat
  original : Rat
  czk : Rat

private abbrev Rates := Std.TreeMap String Rat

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
  let currency ← requiredText a "mena"
  unless currency.length == 3 && currency.toList.all Char.isUpper do
    throw s!"{a.path}.mena: očekávám třípísmenný kód měny"
  let rate ← exchangeRate a currency (← requiredAmount a "jednotek")
  let key := currency ++ (if method == "denni" then toString day else toString day.year.toInt)
  if (rates.get? key).any (· != rate) then
    throw s!"{a.path}.kurz: různý kurz téže měny pro stejné období"
  let original ← preciseAmount a "castka"
  let czk ← convert a "castka" original rate
  return (⟨day, currency, rate, original, czk⟩, rates.insert key rate)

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

def prepare (year : Nat) (path : String) (input : Json) : Except String Prepared := do
  let .ok fields := input.getObj? | throw s!"{path} musí být objekt"
  let j : InputObj := ⟨path, fields⟩
  let b ← j.object "broker" ["metodaKurzu", "zaklad", "udalosti", "potvrzeni"]
  if (Params.ofYear? year).isNone || fields.contains "spoluprace" then
    throw s!"{b.path}: očekávám roční výpočet jedné osoby za rok 2025 až 2027"
  let method ← requiredText b "metodaKurzu"
  unless ["denni", "jednotny"].contains method do throw s!"{b.path}.metodaKurzu: zvolte denni nebo jednotny"
  let .obj entries := b.field "udalosti" .null | throw s!"{b.path}.udalosti: zadejte pojmenované události"
  if entries.isEmpty then throw s!"{b.path}.udalosti: chybí události"
  let mut totals : Std.TreeMap String Total := {}
  let mut rates : Rates := {}
  let mut converted := []
  for (id, value) in entries.toList do
    let loc := b.path ++ ".udalosti." ++ id
    unless id.toList.head?.any Char.isAlpha && id.toList.all (fun c => c.isAlphanum || c == '_') do
      throw s!"{loc}: neplatné ID události"
    let a ← inputObj loc value ["druh", "den", "mena", "kurz", "jednotek", "castka", "castkaKc",
      "statZdroje", "srazka", "srazkaKc", "sazbaSmlouvy", "prostyZapocet"]
    if (← requiredText a "druh") != "dividenda" then throw s!"{loc}.druh: očekávám dividenda"
    let (pay, next) ← payment a method rates
    rates := next
    if pay.day.year.toInt != (year : Int) then throw s!"{loc}.den: datum mimo zadaný rok"
    let (entry, updated) ← dividend a id pay totals
    totals := updated
    converted := (id, entry) :: converted
  let base ← requiredText b "zaklad"
  unless ["obecny", "samostatny"].contains base do throw s!"{b.path}.zaklad: zvolte obecny nebo samostatny"
  for (obj, key) in [("kapital", "ostatni"), ("samostatnyZaklad", "zahranicniDividendy")] do
    if let some raw := fields.get? obj then
      let .obj nested := raw | throw s!"{path}.{obj} musí být objekt"
      if nested.contains key then throw s!"{path}.{obj}.{key}: nelze spojit s dividendami od brokera"
  if base == "samostatny" then
    if let .ok (.arr items) := (j.field "kapital" .null).getObjVal? "zahranicniPlneni" then
      unless items.isEmpty do
        throw s!"{path}.kapital.zahranicniPlneni: ověřte společnou volbu základu podle § 8 odst. 8"
  if fields.contains "zapocetZahranicniDane" then
    throw s!"{path}.zapocetZahranicniDane: zápočty už vyplývají z dividend od brokera"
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
  let patch := Json.mkObj [(dest.1, Json.mkObj [(dest.2, toJson income)]), ("zapocetZahranicniDane", .arr credits)]
  let audit := Json.mkObj [("podklady", .obj b.fields), ("prepocet", Json.mkObj converted),
    ("soucty", .arr sources), ("vstup", patch)]
  return ⟨patch, audit, missing.toList⟩

end CzTax.Broker

import CzTax.Vat.Purchases

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph.Tuzemsko

structure Reference where
  id : String
  date : PlainDate
  rate : Int
  amount : Amount
  turn : Option Turn
  deductible : Bool
  capital : Bool
  originalPeriod : PlainDate
  supplier : Supplier

structure Adjustment where
  id : String
  original : String
  fact : PlainDate
  received : Option PlainDate
  input : Bool
  capital : Bool
  deductible : Bool
  turn : Option Turn
  delta : Amount
  entries : List Record
  details : Json
  error : Bool

def references (bills : List Bill) (purchases : List Purchase) : List Reference :=
  let out := bills.filterMap fun b => do
    guard (b.taxable && b.entries.all (·.rate == b.sale.item.rate))
    return (⟨b.sale.id, b.sale.point, b.sale.item.rate, b.amount, some b.turn, true, false, b.sale.point, .domestic⟩ : Reference)
  let inputs := purchases.filterMap fun p => do
    guard (p.supplier != .domestic || p.entitlement == 0 || (p.used == p.amount.tax && p.entries.length == 1))
    return (⟨p.id, p.date, p.rate, p.amount, none, p.used > 0, p.capital,
      (p.entries.head?.map (·.date)).getD p.date, p.supplier⟩ : Reference)
  out ++ inputs

def correctionKeys := ["id", "puvodni", "duvod", "datum", "zaklad", "vystaveno", "usili", "zjisteno",
  "doruceno", "spravnaSazba", "zaplaceno", "protistranaCtvrtletne", "puvodneCtvrtletne"]

def corrections (regime : Regime) (a : InputObj) (refs : List Reference) : Except String (List Adjustment) := do
  let rows ← a.entries "opravy" correctionKeys
  let mut result : List Adjustment := []
  for x in rows do
    let id ← requiredText x "id"
    let original ← requiredText x "puvodni"
    let some r := refs.find? (·.id == original)
      | throw s!"{x.path}.puvodni: chybí původní zdaněný doklad s jednou sazbou a jednoznačným odpočtem"
    if r.supplier != .domestic then
      throw s!"{x.path}.puvodni: opravu služby, ze které daň přiznal příjemce, výpočet nepodporuje"
    let reason ← code x "duvod" ["sleva", "vraceni", "storno", "zvyseni", "chyba"]
    let error := reason == "chyba"
    let decrease := reason != "zvyseni"
    let fact ← requiredDate x "datum"
    let issued ← requiredDate x "vystaveno"
    let effort ← requiredDate x "usili"
    let learned ← requiredDate x "zjisteno"
    let receipt ← requiredDate x "doruceno"
    if day fact < day r.date || day issued < day fact || day effort < day issued || day learned < day fact ||
        day receipt < day issued || fact.year.toInt > 2027 || r.date.year.toInt < 2020 then
      throw s!"{x.path}: nesouhlasí data opravy nebo období mimo roky 2020–2027"
    let previous := result.filter (·.original == original)
    if previous.any (day ·.fact > day fact) || (error && !previous.isEmpty) ||
        previous.any (·.error) then
      throw s!"{x.path}: opravy seřaďte podle dne, chybu opravte samostatně"
    let openAmount := sum (r.amount :: previous.map (·.delta))
    if openAmount.base ≤ 0 then throw s!"{x.path}: doklad už byl zcela stornován"
    let value ← if error || reason == "storno" then do
        if (x.fields.get? "zaklad").isSome then throw s!"{x.path}: oprava se týká celého zbývajícího základu"
        pure openAmount.base
      else requiredMoney x "zaklad"
    if value ≤ 0 || (decrease && value > openAmount.base) then throw s!"{x.path}: neplatná výše opravy"
    let (seller, buyer) := correctionDates r.date fact effort learned receipt error decrease
    let input := r.turn.isNone
    let n ← if error then rate r.date x "spravnaSazba" else pure r.rate
    if !error && (x.fields.get? "spravnaSazba").isSome then throw s!"{x.path}: zachovejte původní sazbu"
    if error && n == r.rate then throw s!"{x.path}: správná sazba se neliší"
    let revised := invoiced false (price n false value 0 0)
    -- Nakup bez dane z dokladu nema ani v oprave dan, kterou by slo odecist nebo pripocist k nakladu.
    let change := if error then revised.minus openAmount
      else if input && r.amount.tax == 0 then ⟨if decrease then -value else value, 0⟩
      else correction r.rate openAmount value decrease
    let correctedBuyer := if error then inputCorrectionDay r.originalPeriod receipt (change.tax > 0) else buyer
    let useDate := if input then correctedBuyer else seller
    let historical := r.date.year.toInt < 2025 && regime.year != r.date.year.toInt.toNat
    let other ← if input && historical then requiredFlag x "protistranaCtvrtletne"
      else flag x "protistranaCtvrtletne"
    let originalQuarter ← if input then pure other
      else if historical then requiredFlag x "puvodneCtvrtletne"
      else pure (quarterlyAt regime r.date)
    if (x.fields.get? "puvodneCtvrtletne").isSome && (input || (← flag x "puvodneCtvrtletne") != originalQuarter) then
      throw s!"{x.path}.puvodneCtvrtletne: ověřte původní režim prodeje"
    let limit := priceLimit (containing r.date originalQuarter)
    if !error && day fact > day limit then
      throw s!"{x.path}.datum: skutečnost nastala po lhůtě pro opravu základu daně ({limit})"
    let outPeriod := containing seller (if error then originalQuarter else if input then other else quarterlyAt regime seller)
    let inPeriod := containing correctedBuyer (if input then quarterlyAt regime correctedBuyer else other)
    let last := errorLimit outPeriod fact (change.tax > 0)
    if error && change.tax < 0 && day receipt > day last.last then
      throw s!"{x.path}: doklad doručen po lhůtě pro snížení daně"
    let entry (k : Int) (amount : Amount) : Record :=
      { date := useDate, rate := k, amount, id, input, original := some original, source := reason }
    let entries := if input && !r.deductible then [] else if error then
        [entry r.rate openAmount.neg, entry n revised]
      else [entry r.rate change]
    let turn := r.turn.map fun t => { t with date := fact, amount := change.base }
    let due := effortLimit fact
    let details := Json.mkObj (amounts change ++ [
      ("id", toJson id), ("puvodni", toJson original), ("duvod", toJson reason), ("sazba", toJson n),
      ("datum", toJson (toString fact)), ("vystaveno", toJson (toString issued)), ("usili", toJson (toString effort)),
      ("doruceno", toJson (toString receipt)), ("zjisteno", toJson (toString learned)),
      ("lhuta", if error then deadlineJson last ``errorLimit "§ 43 odst. 4 ZDPH, § 141 odst. 1 DŘ"
        else deadlineJson due ``effortLimit "§ 42 odst. 5 ZDPH"),
      ("vCas", if error then .null else toJson (decide (day effort ≤ day due.last))),
      ("dodatecne", toJson error), ("dodavatel", toJson (toString seller)),
      ("odberatel", toJson (toString correctedBuyer)),
      ("obdobiDodavatele", Json.mkObj (periodFields outPeriod)),
      ("obdobiOdberatele", Json.mkObj (periodFields inPeriod)),
      ("obdobi", Json.mkObj (periodFields (if input then inPeriod else outPeriod))),
      ("doObratu", money (if turn.any included then change.base else 0)),
      ("udalosti", toJson (entries.map recordJson))])
    result := ⟨id, original, fact, ← optionalDate x "zaplaceno", input, r.capital, r.deductible,
      turn, change, entries, details, error⟩ :: result
  return result.reverse

end CzTax.Vat

import CzTax.Vat.Input

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph.Tuzemsko

structure Purchase where
  id : String
  date : PlainDate
  rate : Int
  amount : Amount
  entitlement : Rat
  used : Rat
  paid : Option PlainDate
  capital : Bool
  entries : List Record
  details : Json

def purchaseKeys := ["id", "datum", "vystaveno", "doruceno", "zaklad", "dan", "sazba", "ucel",
  "uplatneni", "zaplaceno", "majetek", "puvodneCtvrtletne"]

def purchase (r : Regime) (start : Option PlainDate) (atDate : PlainDate) (a : InputObj) : Except String Purchase := do
  let id ← requiredText a "id"
  let d ← requiredDate a "datum"
  if d.year.toInt < 2020 || d.year.toInt > 2027 then throw s!"{a.path}.datum: podporujeme nároky od roku 2020 do 2027"
  let issued ← optionalDate a "vystaveno"
  let doc ← optionalDate a "doruceno"
  if issued.any (fun i => doc.any (day · < day i)) then throw s!"{a.path}: doklad doručen před vystavením"
  let n ← rate d a
  let base ← requiredMoney a "zaklad"
  let tax ← requiredMoney a "dan"
  let purpose ← code a "ucel" ["plny", "bezNaroku", "reprezentace", "smiseny"]
  if purpose == "smiseny" then throw s!"{a.path}.ucel: smíšené využití vyžaduje poměrný nebo krácený odpočet mimo model"
  let approved := entitlement start d (purpose == "plny") (cents (price n false base 0 0).tax) tax
  let earliest := doc.map (later d)
  let current := d.year.toInt == r.year
  let original ← if current then pure (quarterlyAt r d)
    else if d.year.toInt < 2025 && approved > 0 then requiredFlag a "puvodneCtvrtletne"
    else flag a "puvodneCtvrtletne"
  if current && (a.fields.get? "puvodneCtvrtletne").isSome && (← flag a "puvodneCtvrtletne") != original then
    throw s!"{a.path}.puvodneCtvrtletne: nesouhlasí s režimem evidence"
  let limit := claimLimit d original
  let quarter (x : PlainDate) := if x.year.toInt == r.year then quarterlyAt r x else original
  let claims ← a.entries "uplatneni" ["obdobi", "castka", "podano", "ctvrtletne"]
  let mut claimed : Rat := 0
  let mut records : List Record := []
  let mut seen : List String := []
  for c in claims do
    let whenApplied ← requiredDate c "obdobi"
    if whenApplied.year.toInt == d.year.toInt && d.year.toInt < 2025 && !current &&
        (c.fields.get? "ctvrtletne").isSome && (← flag c "ctvrtletne") != original then
      throw s!"{c.path}: čtvrtletí neodpovídá původnímu režimu"
    let freq ← if whenApplied.year.toInt == r.year then pure (quarter whenApplied) else requiredFlag c "ctvrtletne"
    if (c.fields.get? "ctvrtletne").isSome && (← flag c "ctvrtletne") != freq then
      throw s!"{c.path}: nesouhlasí délka zdaňovacího období"
    let p := containing whenApplied freq
    if whenApplied.year.toInt < d.year.toInt || whenApplied.year.toInt > r.year then
      throw s!"{c.path}: čerpání musí patřit do historie nebo zvoleného roku"
    if !(permitted p limit earliest (← optionalDate c "podano")) then
      throw s!"{c.path}: chybí doklad nebo období či podání leží mimo lhůtu"
    if seen.contains (toString p.start) then throw s!"{c.path}: dvojí uplatnění v témže období"
    seen := toString p.start :: seen
    let part ← requiredMoney c "castka"
    if part ≤ 0 || claimed + part > approved then throw s!"{c.path}: odpočet převyšuje zbývající nárok nebo je nulový"
    let share (used : Rat) := cents (base * used / approved)
    let amount : Amount := ⟨share (claimed + part) - share claimed, part⟩
    records := {date := p.finish, rate := n, amount, source := "odpocet", id, input := true} :: records
    claimed := claimed + part
  let paid ← optionalDate a "zaplaceno"
  let capital ← flag a "majetek"
  let cost := base + tax - approved
  let expired := earliest.any (fun t => day (containing t (quarter t)).finish ≥ day limit) ||
    day limit < day atDate
  let status := if approved == 0 then "bezNaroku" else if doc.isNone then "chybiDoklad" else
    if claimed == approved then "vycerpano" else if expired then "poLhute" else "kUplatneni"
  let last := fun q => if approved > 0 then Json.mkObj (periodFields (latestPeriod limit q)) else Json.null
  let first := if approved == 0 then none else earliest.map fun t =>
    let p := containing t (quarter t)
    Json.mkObj (periodFields { p with start := later p.start (start.getD p.start) })
  let details := Json.mkObj [("id", toJson id), ("ucel", toJson purpose), ("stav", toJson status),
    ("datum", toJson (toString d)), ("vystaveno", dateJson issued), ("doruceno", dateJson doc),
    ("zaklad", money base), ("sazba", toJson n), ("dan", money tax), ("narok", money approved),
    ("uplatneno", money claimed), ("zbyva", money (approved - claimed)), ("nejdrive", toJson first),
    ("kUplatneni", money (if status == "kUplatneni" then approved - claimed else 0)),
    ("lhuta", if approved == 0 then .null else toJson (toString limit)), ("posledniMesic", last false),
    ("posledniCtvrtleti", last true), ("porizovaciCena", money (if capital then cost else 0)),
    ("vydaj", money (if capital then 0 else cost)), ("zaplaceno", dateJson paid),
    ("uplatneni", toJson (records.reverse.map recordJson))]
  return ⟨id, d, n, ⟨base, tax⟩, approved, claimed, paid, capital, records.reverse, details⟩

end CzTax.Vat

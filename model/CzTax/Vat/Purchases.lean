import CzTax.Vat.Input
import CzLaw.Dph.PrijateSluzby.Model

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph.Tuzemsko CzLaw.Dph.PrijateSluzby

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
  supplier : Supplier
  /-- Priznani s dani, kterou prijemce priznava sam. -/
  filing : Option Period

/-- Dodavateli se plati bez dane, kterou priznava prijemce. -/
def Purchase.price (p : Purchase) : Rat := if p.supplier == .domestic then p.amount.gross else p.amount.base

/-- Dan priznana prijemcem, kterou si neodecte. Plati ji statu. -/
def Purchase.ownTax (p : Purchase) : Rat := if p.supplier == .domestic then 0 else p.amount.tax - p.entitlement

def purchaseKeys := ["id", "datum", "vystaveno", "doruceno", "zaklad", "dan", "sazba", "ucel",
  "uplatneni", "zaplaceno", "majetek", "puvodneCtvrtletne", "dodavatel", "plneni", "urcite"]

def supplier (a : InputObj) : Except String Supplier := do
  if (a.fields.get? "dodavatel").isNone then return .domestic
  match ← code a "dodavatel" ["tuzemsky", "registrovanyVEu", "ostatniNeusazeny"] with
  | "registrovanyVEu" => return .registered
  | "ostatniNeusazeny" => return .unestablished
  | _ => return .domestic

/-- Sluzba, ze ktere dan priznava prijemce. Tuzemsky nakup vrati none. -/
def received (a : InputObj) : Except String (Option Service) := do
  if (← supplier a) == .domestic then
    for k in ["plneni", "urcite"] do
      if (a.fields.get? k).isSome then throw s!"{a.path}.{k}: pole patří jen k dodavateli neusazenému v tuzemsku"
    return none
  match ← code a "plneni" ["sluzbaPodleOdberatele", "sluzbaZvlastniMisto", "osvobozenaSluzba", "zbozi"] with
  | "sluzbaZvlastniMisto" => throw s!"{a.path}.plneni: službu s místem plnění podle § 10 až 10d ZDPH výpočet neposuzuje"
  | "osvobozenaSluzba" => throw s!"{a.path}.plneni: osvobozenou službu ze zahraničí výpočet neposuzuje"
  | "zbozi" => throw s!"{a.path}.plneni: pořízení a dovoz zboží ze zahraničí výpočet neposuzuje"
  | _ => pure ()
  if (← centAmount a "dan") != 0 then
    throw s!"{a.path}.dan: daň z této služby přiznává příjemce. Pokud ji účtoval dodavatel, vyžádejte si opravený doklad"
  let supply ← requiredDate a "datum"
  let paid ← optionalDate a "zaplaceno"
  let certain ← if paid.any (day · < day supply) then requiredFlag a "urcite" else flag a "urcite"
  return some ⟨supply, paid, certain⟩

/-- Kdo v jednotlivych dnech priznava dan. Platcovstvi ma pred identifikovanou osobou prednost. -/
structure Identity where
  payer : Option PlainDate
  start : Option PlainDate
  /-- Predchozi nebo dobrovolna registrace ze vstupu, prihlaska uz byla podana. -/
  registered : Bool

def identification (a : InputObj) (payer : Option PlainDate) (services : List Service) : Except String Identity := do
  let registered ← optionalDate a "identifikovanaOd"
  if registered.any (active payer ·) then
    throw s!"{a.path}.identifikovanaOd: v tento den už jde o plátce"
  if let some d := identifiedFrom payer none services then
    if registered.any (day d < day ·) then
      throw s!"{a.path}.identifikovanaOd: podle přijatých služeb jde o identifikovanou osobu už od {d}"
  return ⟨payer, identifiedFrom payer registered services, registered.isSome⟩

def Identity.json (i : Identity) : List (String × Json) :=
  match i.start with
  | none => []
  | some d =>
    let due := if i.registered then none else some (registrationDeadline d).last
    [("identifikovanaOsoba", Json.mkObj [("od", toJson (toString d)), ("do", dateJson (i.payer.map (·.addDays (-1)))),
      ("prihlaskaDo", dateJson due)])]

def purchase (r : Regime) (who : Identity) (atDate : PlainDate) (a : InputObj) (service : Option Service) :
    Except String Purchase := do
  let start := who.payer
  let id ← requiredText a "id"
  let origin ← supplier a
  let supply ← requiredDate a "datum"
  let d := service.elim supply (taxDay who.payer who.start)
  if [supply, d].any (fun x => x.year.toInt < 2020 || x.year.toInt > 2027) then
    throw s!"{a.path}.datum: podporujeme nároky od roku 2020 do 2027"
  let issued ← optionalDate a "vystaveno"
  let doc ← optionalDate a "doruceno"
  if issued.any (fun i => doc.any (day · < day i)) then throw s!"{a.path}: doklad doručen před vystavením"
  let n ← rate d a
  let base ← requiredMoney a "zaklad"
  let computed := (cents (price n false base 0 0).tax)
  let tax ← if service.isSome then pure computed else requiredMoney a "dan"
  let purpose ← code a "ucel" ["plny", "bezNaroku", "reprezentace", "smiseny"]
  if purpose == "smiseny" then throw s!"{a.path}.ucel: smíšené využití vyžaduje poměrný nebo krácený odpočet mimo model"
  let approved := entitlement start d (purpose == "plny") computed tax
  let earliest := if service.isSome then some d else doc.map (later d)
  let current := d.year.toInt == r.year
  let original ← if current then pure (quarterlyAt r d)
    else if d.year.toInt < 2025 && approved > 0 && service.isNone then requiredFlag a "puvodneCtvrtletne"
    else flag a "puvodneCtvrtletne"
  if current && (a.fields.get? "puvodneCtvrtletne").isSome && (← flag a "puvodneCtvrtletne") != original then
    throw s!"{a.path}.puvodneCtvrtletne: nesouhlasí s režimem evidence"
  let limit := if service.isSome then none else some (claimLimit d original)
  let quarter (x : PlainDate) := if x.year.toInt == r.year then quarterlyAt r x else original
  let claims ← a.entries "uplatneni" ["obdobi", "castka", "podano", "ctvrtletne"]
  if service.isSome && !active start d && !claims.isEmpty then
    throw s!"{a.path}.uplatneni: daň přiznává identifikovaná osoba, a ta nárok na odpočet nemá"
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
    let submitted ← optionalDate c "podano"
    match limit with
    | some last =>
      if !(permitted p last earliest submitted) then
        throw s!"{c.path}: chybí doklad nebo období či podání leží mimo lhůtu"
    | none =>
      if !(claimable p d submitted) then
        throw s!"{c.path}: období končí před vznikem daně nebo podání předchází konci období"
    if seen.contains (toString p.start) then throw s!"{c.path}: dvojí uplatnění v témže období"
    seen := toString p.start :: seen
    let part ← requiredMoney c "castka"
    if part ≤ 0 || claimed + part > approved then throw s!"{c.path}: odpočet převyšuje zbývající nárok nebo je nulový"
    let share (used : Rat) := cents (base * used / approved)
    let amount : Amount := ⟨share (claimed + part) - share claimed, part⟩
    records := {date := p.finish, rate := n, amount, source := "odpocet", id, input := true, supplier := origin} :: records
    claimed := claimed + part
  let paid ← optionalDate a "zaplaceno"
  let capital ← flag a "majetek"
  let cost := base + tax - approved
  let expired := limit.any fun last =>
    earliest.any (fun t => day (containing t (quarter t)).finish ≥ day last) || day last < day atDate
  let status := if approved == 0 then "bezNaroku" else if earliest.isNone then "chybiDoklad" else
    if claimed == approved then "vycerpano" else if expired then "poLhute" else "kUplatneni"
  let usable := limit.filter fun _ => approved > 0
  let last := fun q => (usable.map fun x => Json.mkObj (periodFields (latestPeriod x q))).getD .null
  let first := if approved == 0 then none else earliest.map fun t =>
    let p := containing t (quarter t)
    Json.mkObj (periodFields { p with start := later p.start (start.getD p.start) })
  -- Dan z prijate sluzby patri do priznani osoby, ktera ji v dany den priznava.
  let filing := if active start d then
      let p := containing d (quarter d)
      some { p with start := later p.start (start.getD p.start) }
    else (identifiedPeriods d.year.toInt who.payer [d]).head?
  let own : List Record := if service.isNone then [] else
    [{date := d, rate := n, amount := ⟨base, tax⟩, source := "samovymereni", id, supplier := origin}]
  let details := Json.mkObj ([("id", toJson id), ("ucel", toJson purpose), ("stav", toJson status),
    ("datum", toJson (toString d)), ("vystaveno", dateJson issued), ("doruceno", dateJson doc),
    ("zaklad", money base), ("sazba", toJson n), ("dan", money tax), ("narok", money approved),
    ("uplatneno", money claimed), ("zbyva", money (approved - claimed)), ("nejdrive", toJson first),
    ("kUplatneni", money (if status == "kUplatneni" then approved - claimed else 0)),
    ("lhuta", dateJson usable), ("posledniMesic", last false),
    ("posledniCtvrtleti", last true), ("porizovaciCena", money (if capital then cost else 0)),
    ("vydaj", money (if capital then 0 else cost)), ("zaplaceno", dateJson paid),
    ("uplatneni", toJson (records.reverse.map recordJson))] ++
    (if service.isSome then [("dodavatel", toJson (if origin == .registered then "registrovanyVEu" else "ostatniNeusazeny")),
      ("denDane", toJson (toString d)), ("neodpoctenaDan", money (tax - approved)),
      ("priznava", toJson (if active start d then "platce" else "identifikovanaOsoba")),
      ("obdobiDane", toJson (filing.map fun p => Json.mkObj (periodFields p)))]
    else if (a.fields.get? "dodavatel").isNone && tax == 0 && base > 0 then
      [("predpoklad", toJson "Nákup bez daně počítáme jako tuzemský od neplátce. Ověřte dodavatele a doplňte pole dodavatel.")]
    else []))
  let filed := if service.isSome then filing else none
  return ⟨id, supply, n, ⟨base, tax⟩, approved, claimed, paid, capital, own ++ records.reverse, details, origin, filed⟩

end CzTax.Vat

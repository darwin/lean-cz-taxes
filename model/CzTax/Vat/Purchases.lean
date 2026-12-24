import CzTax.Vat.Sales

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph CzLaw.Dph.Tuzemsko CzLaw.Dph.MistoPlneni CzLaw.Dph.PrijateSluzby

/-- Zauctovany nakup, ze ktereho dan priznava prijemce. Sluzba z ciziny bez ceske dane nema radek priznani. -/
structure Assessed where
  scope : Option Scope
  events : List Event

structure Purchase where
  id : String
  date : PlainDate
  rate : Int
  amount : Amount
  entitlement : Rat
  used : Rat
  /-- Skutecne platby dodavateli v korunach. -/
  payments : List (PlainDate × Rat)
  capital : Bool
  entries : List Record
  details : Json
  assessed : Option Assessed := none
  /-- Dan z prijate sluzby bez odpoctu podle priznani, ve kterych ji prijemce odvadi. -/
  dues : List (Period × Rat) := []
  number : Option String := none
  /-- DIC dodavatele. -/
  partner : Option String := none
  paper : Paper := {}
  /-- Zaklad vybraneho zbozi pod hranici pro preneseni. -/
  under : Option Rat := none

def Purchase.cost (p : Purchase) : Rat := p.amount.gross - p.entitlement

def purchaseKeys := ["id", "datum", "vystaveno", "doruceno", "zaklad", "dan", "sazba", "ucel",
  "uplatneni", "zaplaceno", "majetek", "puvodneCtvrtletne", "dodavatel", "urcite", "platby", "dic", "cisloDokladu", "dodavatelPlatce"] ++ crossKeys ++ reverseKeys

/-- Nakup, u ktereho dan nepriznava dodavatel, pred tim, nez vime, kdo ji priznava za prijemce. -/
structure Incoming where
  /-- Skupina radku priznani. Sluzba s mistem plneni v cizine a osvobozena sluzba ceskou dan nemaji. -/
  scope : Option Scope
  /-- Misto plneni sluzby od osoby neusazene v tuzemsku. Tuzemske preneseni ho nema. -/
  place : Option Territory
  /-- Dodavatel nema DIC v jinem clenskem state. -/
  unidentified : Bool
  terms : Terms
  /-- DIC dodavatele. -/
  partner : Option String
  reverse : Option Reverse := none

def Incoming.taxed (x : Incoming) : Bool := x.scope.isSome

/-- § 6h: sluzba zdarma neni zdanitelnym plnenim, a identifikovanou osobu proto nezalozi. Preneseni se tyka jen platcu. -/
def Incoming.status (x : Incoming) : Option PlainDate :=
  if x.place.isSome && x.taxed && x.terms.service.value != 0 then some (statusDay x.terms.service) else none

/-- Kdo dan z nakupu uctuje nebo priznava. -/
inductive Source where
  /-- Dodavatel. Podklady pro preneseni ma jen nakup, u ktereho se o nem rozhodovalo. -/
  | supplier (reverse : Option Reverse)
  | recipient (x : Incoming)

def purchaseOffered (a : InputObj) : Except String (Option Offered) := do
  if (← supplier a) != .domestic then
    forbid a ("dodavatelPlatce" :: reverseKeys) "přenesení daňové povinnosti se týká jen tuzemského dodavatele"
    return none
  let some r ← reverse a "dodavatelPlatce" | return none
  let key := paperKey true (← czechVatId a) (← documentNumber a) (← requiredText a "id")
  return some ⟨key, r, ← requiredMoney a "zaklad"⟩

/-- § 92a odst. 1: v preneseni vznika dan prijemci jen ke dni uskutecneni. -/
private def assumed (a : InputObj) (date : PlainDate) (r : Reverse) : Except String Incoming := do
  if (← centAmount a "dan") != 0 then
    throw s!"{a.path}.dan: daň přiznává odběratel a dodavatel ji účtovat neměl. Vyžádejte si opravený doklad"
  let value ← requiredMoney a "zaklad"
  let service : Service := { date, value, rate := ← rate date a, number := ← documentNumber a }
  let paid := (← optionalDate a "zaplaceno").toList.map (·, value)
  return { scope := some .assumed, place := none, unidentified := false, partner := ← czechVatId a, reverse := some r
           terms := ⟨service, paid, (paid.map (·.2)).sum, none, none, []⟩ }

/-- `offered` jsou podklady vsech nakupu, protoze o hranici rozhoduje cely doklad. -/
def incoming (payer : Option PlainDate) (offered : List Offered) (a : InputObj) : Except String Source := do
  let origin ← supplier a
  if origin == .domestic then
    forbid a (["urcite", "platby"] ++ crossKeys) "pole patří jen k dodavateli neusazenému v tuzemsku"
    let some own ← purchaseOffered a | return .supplier none
    let date ← requiredDate a "datum"
    let r := own.reverse.settle (active payer date) offered own.key
    if r.applies date then return .recipient (← assumed a date r)
    return .supplier (some r)
  let what ← subject a
  -- Prijemcem je tuzemska osoba, obecne pravidlo proto vede do tuzemska.
  let site ← territory a what .domestic
  let (rule, exempt) := match what with
    | .service r => (r, false)
    | .exempt => (Rule.recipient, true)
  if origin != .registered then forbid a ["dic"] "pole patří jen k dodavateli registrovanému v tuzemsku nebo v jiném státě EU"
  let partner ← if given a "dic" then some <$> vatId a else pure none
  let taxed := site == .domestic && !exempt
  if (← centAmount a "dan") != 0 then
    throw (s!"{a.path}.dan: " ++ (if taxed then "daň z této služby přiznává příjemce. Pokud ji účtoval dodavatel, vyžádejte si opravený doklad"
      else "cizí daň zahrňte do základu, česká daň z tohoto nákupu není"))
  let supply := completionDay (rule == .recipient) (← requiredDate a "datum") (← optionalDate a "vystaveno")
  let paid ← optionalDate a "zaplaceno"
  if paid.isSome && given a "platby" then throw s!"{a.path}.platby: zadejte jen zaplaceno, nebo seznam plateb"
  let certain ← if taxed && paid.any (day · < day supply) then requiredFlag a "urcite" else flag a "urcite"
  let value ← requiredMoney a "zaklad"
  let terms ← terms a supply value taxed taxed (taxed && rule == .recipient) (paid.map (·, certain))
  return .recipient { scope := if taxed then some (scope origin rule) else none, place := some site
                      unidentified := origin != .registered, terms, partner }

structure Claim where
  path : String
  /-- Zadany den uvnitr obdobi. -/
  day : PlainDate
  period : Period
  submitted : Option PlainDate
  value : Rat

/-- Delka zdanovaciho obdobi. V jinych letech ji doklada vstup. -/
def periodLength (r : Regime) (original : Bool) (d : PlainDate) : Bool :=
  if d.year.toInt == r.year then quarterlyAt r d else original

/-- Uplatneni odpoctu v poradi zapisu. Lhutu a vysi naroku overi vlastni pravidlo nakupu. -/
def claimRows (r : Regime) (a : InputObj) (d : PlainDate) (original : Bool) : Except String (List Claim) := do
  let mut result : List Claim := []
  for c in ← a.entries "uplatneni" ["obdobi", "castka", "podano", "ctvrtletne"] do
    let whenApplied ← requiredDate c "obdobi"
    if whenApplied.year.toInt == d.year.toInt && d.year.toInt < 2025 && d.year.toInt != r.year &&
        given c "ctvrtletne" && (← flag c "ctvrtletne") != original then
      throw s!"{c.path}: čtvrtletí neodpovídá původnímu režimu"
    let freq ← if whenApplied.year.toInt == r.year then pure (periodLength r original whenApplied)
      else requiredFlag c "ctvrtletne"
    if given c "ctvrtletne" && (← flag c "ctvrtletne") != freq then
      throw s!"{c.path}: nesouhlasí délka zdaňovacího období"
    let p := containing whenApplied freq
    if whenApplied.year.toInt < d.year.toInt || whenApplied.year.toInt > r.year then
      throw s!"{c.path}: čerpání musí patřit do historie nebo zvoleného roku"
    if result.any (·.period.start == p.start) then throw s!"{c.path}: dvojí uplatnění v témže období"
    result := result ++ [⟨c.path, whenApplied, p, ← optionalDate c "podano", ← requiredMoney c "castka"⟩]
  return result

private def overclaimed (c : Claim) : String := s!"{c.path}: odpočet převyšuje zbývající nárok nebo je nulový"

/-- Zaklad pripadajici na dalsi cast odpoctu. Rozdil zaokrouhlenych souctu zabrani ztrate halere. -/
private def share (whole : Amount) (used part : Rat) : Amount :=
  let upTo (x : Rat) := cents (whole.base * x / whole.tax)
  ⟨upTo (used + part) - upTo used, part⟩

private def purposeOf (a : InputObj) : Except String String := do
  let purpose ← code a "ucel" ["plny", "bezNaroku", "reprezentace", "smiseny"]
  if purpose == "smiseny" then throw s!"{a.path}.ucel: smíšené využití vyžaduje poměrný nebo krácený odpočet mimo model"
  return purpose

private def purchaseJson (p : Purchase) (purpose status : String) (issued doc paid : Option PlainDate)
    (first : Option Period) : List (String × Json) :=
  let cost := p.cost
  [("id", toJson p.id), ("ucel", toJson purpose), ("stav", toJson status), ("datum", toJson (toString p.date)),
    ("vystaveno", dateJson issued), ("doruceno", dateJson doc), ("zaklad", money p.amount.base),
    ("sazba", toJson p.rate), ("dan", money p.amount.tax), ("narok", money p.entitlement), ("uplatneno", money p.used),
    ("zbyva", money (p.entitlement - p.used)), ("nejdrive", toJson (first.map fun x => Json.mkObj (periodFields x))),
    ("kUplatneni", money (if status == "kUplatneni" then p.entitlement - p.used else 0)),
    ("porizovaciCena", money (if p.capital then cost else 0)), ("vydaj", money (if p.capital then 0 else cost)),
    ("zaplaceno", dateJson paid), ("uplatneni", toJson ((p.entries.filter (·.input)).map recordJson))] ++
    identityJson p.number p.partner

/-- Kdyz se preneseni nepouzije, ma dan na dokladu platce a nema ji neplatce. -/
private def supplierTax (a : InputObj) (d : PlainDate) (amount : Amount) (purpose : String) (r : Reverse) : Except String Unit := do
  if r.partner && amount.tax == 0 && amount.base > 0 then
    throw s!"{a.path}.dan: daň měl účtovat dodavatel. {r.reason d}. Vyžádejte si opravený doklad"
  if !r.partner && amount.tax != 0 then
    throw s!"{a.path}.dodavatelPlatce: neplátce daň účtovat nemůže, ověřte dodavatele i doklad"
  if given a "ekonomickaCinnost" && !r.supply.acting && purpose == "plny" then
    throw s!"{a.path}.ucel: plný odpočet vyžaduje použití pro ekonomickou činnost"

def domesticPurchase (r : Regime) (start : Option PlainDate) (atDate : PlainDate) (a : InputObj)
    (transfer : Option Reverse := none) : Except String Purchase := do
  let id ← requiredText a "id"
  let d ← requiredDate a "datum"
  if d.year.toInt < 2020 || d.year.toInt > 2027 then throw s!"{a.path}.datum: podporujeme nároky od roku 2020 do 2027"
  let issued ← optionalDate a "vystaveno"
  let doc ← optionalDate a "doruceno"
  if issued.any (fun i => doc.any (day · < day i)) then throw s!"{a.path}: doklad doručen před vystavením"
  let partner ← czechVatId a
  let number ← documentNumber a
  let paper : Paper := { key := paperKey true partner number id, taxDay := some d, received := doc }
  let n ← rate d a
  -- Chybejici dan u nakupu s podklady pro preneseni vysvetli `supplierTax`.
  let tax ← if transfer.isSome then centAmount a "dan" else requiredMoney a "dan"
  let amount : Amount := ⟨← requiredMoney a "zaklad", tax⟩
  let computed := cents (price n false amount.base 0 0).tax
  let purpose ← purposeOf a
  transfer.forM (supplierTax a d amount purpose)
  let approved := entitlement start d (purpose == "plny") computed amount.tax
  let earliest := doc.map (later d)
  let current := d.year.toInt == r.year
  let original ← if current then pure (quarterlyAt r d)
    else if d.year.toInt < 2025 && approved > 0 then requiredFlag a "puvodneCtvrtletne"
    else flag a "puvodneCtvrtletne"
  if current && given a "puvodneCtvrtletne" && (← flag a "puvodneCtvrtletne") != original then
    throw s!"{a.path}.puvodneCtvrtletne: nesouhlasí s režimem evidence"
  let limit := claimLimit d original
  let mut claimed : Rat := 0
  let mut records : List Record := []
  for c in ← claimRows r a d original do
    if !(permitted c.period limit earliest c.submitted) then
      throw s!"{c.path}: chybí doklad nebo období či podání leží mimo lhůtu"
    if c.value ≤ 0 || claimed + c.value > approved then throw (overclaimed c)
    let part := share ⟨amount.base, approved⟩ claimed c.value
    -- Mesic hlaseni pravnicke osoby urcuje zadany den, nejdrive vsak den, kdy narok i doklad existovaly.
    let paper := { paper with claimed := earliest.map (later c.day) }
    records := records ++ [{ date := c.period.finish, rate := n, amount := part, source := "odpocet", id, input := true
                             number, partner, paper }]
    claimed := claimed + c.value
  let paid ← optionalDate a "zaplaceno"
  let quarter := periodLength r original
  let expired := earliest.any (fun t => day (containing t (quarter t)).finish ≥ day limit) || day limit < day atDate
  let status := if approved == 0 then "bezNaroku" else if earliest.isNone then "chybiDoklad" else
    if claimed == approved then "vycerpano" else if expired then "poLhute" else "kUplatneni"
  let first := if approved == 0 then none else earliest.map fun t =>
    let p := containing t (quarter t)
    { p with start := later p.start (start.getD p.start) }
  let result : Purchase := {
    id, date := d, rate := n, amount, entitlement := approved, used := claimed, capital := ← flag a "majetek"
    payments := paid.toList.map (·, amount.gross), entries := records, details := .null, number, partner, paper
    under := transfer.bind (·.under d) }
  let last (q : Bool) := if approved > 0 then Json.mkObj (periodFields (latestPeriod limit q)) else .null
  let details := purchaseJson result purpose status issued doc paid first ++ [
    ("lhuta", dateJson (if approved > 0 then some limit else none)), ("posledniMesic", last false),
    ("posledniCtvrtleti", last true)] ++ reverseJson transfer d ++
    (if !given a "dodavatel" && transfer.isNone && amount.tax == 0 && amount.base > 0 then
      [("predpoklad", toJson "Nákup bez daně počítáme jako tuzemský od neplátce. Ověřte dodavatele a doplňte pole dodavatel.")]
    else [])
  return { result with details := Json.mkObj details }

/-- Priznani, do ktereho patri dan priznana prijemcem ke dni `d`. -/
def Identity.filing (who : Identity) (quarter : PlainDate → Bool) (d : PlainDate) : Option Period :=
  if active who.payer d then
    let p := containing d (quarter d)
    some { p with start := later p.start (who.payer.getD p.start) }
  else (identifiedPeriods d.year.toInt who.payer [d]).head?

/-- Dan ke dni kazde uplaty predem, konce roku a uskutecneni. Odpocet se cerpa v poradi, v jakem dan vznikla. -/
def servicePurchase (r : Regime) (who : Identity) (a : InputObj) (x : Incoming) : Except String Purchase := do
  let id ← requiredText a "id"
  let supply := x.terms.service.date
  let events ← x.terms.events a (if x.taxed then liable who.payer who.start else fun _ => false) yearEnds
  if (supply :: events.map (·.date)).any (fun d => d.year.toInt < 2020 || d.year.toInt > 2027) then
    throw s!"{a.path}.datum: podporujeme nároky od roku 2020 do 2027"
  let issued ← optionalDate a "vystaveno"
  let doc ← optionalDate a "doruceno"
  if issued.any (fun i => doc.any (day · < day i)) then throw s!"{a.path}: doklad doručen před vystavením"
  let purpose ← purposeOf a
  let original ← flag a "puvodneCtvrtletne"
  if given a "puvodneCtvrtletne" && events.all (fun e => e.date.year.toInt == r.year && quarterlyAt r e.date != original) then
    throw s!"{a.path}.puvodneCtvrtletne: nesouhlasí s režimem evidence"
  let quarter := periodLength r original
  let lines := x.scope.getD .foreign
  let granted (e : Event) := entitlement who.payer e.date (x.taxed && purpose == "plny") e.amount.tax e.amount.tax
  let approved := (events.map granted).sum
  let claims ← claimRows r a ((events.head?.map (·.date)).getD supply) original
  if !claims.isEmpty then
    if !x.taxed then throw s!"{a.path}.uplatneni: z nákupu bez české daně není co odečíst"
    if events.all (!active who.payer ·.date) then
      throw s!"{a.path}.uplatneni: daň přiznává identifikovaná osoba, a ta nárok na odpočet nemá"
  let subject := x.reverse.map (Preneseni.code ·.supply)
  let mut pool := events.map fun e => (e, (0 : Rat))
  let mut records : List Record := []
  for c in claims do
    if !(events.any fun e => claimable c.period e.date c.submitted) then
      throw s!"{c.path}: období končí před vznikem daně nebo podání předchází konci období"
    let mut left := c.value
    let mut next : List (Event × Rat) := []
    for (e, used) in pool do
      let part := if claimable c.period e.date c.submitted then min left (granted e - used) else 0
      if part > 0 then
        records := records ++ [{ date := c.period.finish, rate := e.rate, amount := share e.amount used part
                                 source := "odpocet", id, input := true, scope := lines }]
      left := left - part
      next := next ++ [(e, used + part)]
    if c.value ≤ 0 || left > 0 then throw (overclaimed c)
    pool := next
  let claimed := (pool.map (·.2)).sum
  let status := if !x.taxed then "bezDane" else if approved == 0 then "bezNaroku" else
    if claimed == approved then "vycerpano" else "kUplatneni"
  let own : List Record := if !x.taxed then [] else events.zipIdx.map fun (e, i) =>
    { date := e.date, rate := e.rate, amount := e.amount, id, scope := lines, number := e.number, partner := x.partner
      paper := { key := paperKey true x.partner e.number (if e.cause == .completion then id else s!"{id}/{i}"), received := doc
                 unidentified := x.unidentified, subject }
      source := if e.cause == .completion then "samovymereni" else causeCode e.cause }
  let dues := events.filterMap fun e => do
    guard (x.taxed && e.amount.tax > granted e)
    return (← who.filing quarter e.date, e.amount.tax - granted e)
  let paid ← optionalDate a "zaplaceno"
  let result : Purchase := {
    id, date := supply, rate := x.terms.service.rate, amount := eventsTotal events, entitlement := approved, used := claimed
    payments := x.terms.payments, capital := ← flag a "majetek", entries := own ++ records, details := .null, dues
    assessed := some ⟨x.scope, events⟩
    number := x.terms.service.number, partner := x.partner
    paper := { key := paperKey true x.partner x.terms.service.number id, unidentified := x.unidentified, subject } }
  let first := (events.find? (0 < granted ·)).bind fun e => who.filing quarter e.date
  let taxes := own.map fun e => (recordJson e).setObjVal! "priznava" (toJson (who.role e.date)) |>.setObjVal! "obdobi"
    (toJson ((who.filing quarter e.date).map fun p => Json.mkObj (periodFields p)))
  let details := purchaseJson result purpose status issued doc paid first ++ [
    ("lhuta", .null), ("posledniMesic", .null), ("posledniCtvrtleti", .null),
    ("neodpoctenaDan", money (result.amount.tax - approved)), ("udalosti", toJson taxes),
    ("platby", toJson (x.terms.payments.map fun (d, v) => Json.mkObj [("datum", toJson (toString d)), ("castka", money v)]))] ++
    (x.place.elim [] fun site => [("dodavatel", a.field "dodavatel" .null), ("plneni", a.field "plneni" .null),
      ("mistoPlneni", toJson (territoryCode site))]) ++ reverseJson x.reverse supply ++ x.terms.currencyFields x.terms.service.value
  return { result with details := Json.mkObj details }

end CzTax.Vat

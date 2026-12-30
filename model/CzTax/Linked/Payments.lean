import CzTax.Linked.Inputs
import CzTax.Company

/-! Jediny rozpis pro platce i prijemce, bez implicitnich navazujicich vyplat. -/

namespace CzTax.Linked
open Lean Std.Time CzLaw.Zdp.Dppo

structure Transfer where
  payer : String
  event : String
  recipient : String
  gross : Int
  withheld : Option Int
  mode : String
  details : Fields := []
  unresolved : Bool := false
  foreign : Option (String × CzLaw.Zdp.Dpfo.ForeignIncome) := none
  deriving Inhabited

def Transfer.json (t : Transfer) : Json := Json.mkObj ([
    ("platce", toJson t.payer), ("id", toJson t.event), ("prijemce", toJson t.recipient),
    ("hrube", toJson t.gross), ("srazka", toJson t.withheld), ("rezim", toJson t.mode),
    ("ciste", toJson (t.withheld.map (t.gross - ·))), ("kPosouzeni", toJson t.unresolved)] ++ t.details)

def receipts (payments : List Transfer) (id : String) : List Transfer := payments.filter (·.recipient == id)

def cash (ts : List Transfer) : Fields :=
  let gross := (ts.map (·.gross)).sum
  let tax := (ts.mapM Transfer.withheld).map List.sum
  [("hrubePodily", toJson gross), ("srazka", toJson tax), ("vyplaty", toJson (tax.map (gross - ·)))]

def dateInYear (o : InputObj) (k : String) (year : Nat) : Except String (Option PlainDate) := do
  let d ← optionalDate o k
  if d.any (·.year.toInt != (year : Int)) then throw s!"{o.path}.{k} musí patřit do roku plánu"
  return d

def participationKeys := ["podilNaZisku", "podilNaKapitalu", "drzbaOd", "platnostOd", "platnostDo",
  "podminkyOsvobozeni", "uplatnitPredem", "drzbaSplnena", "dodatecneSrazeno"]

private def optionalFlag (o : InputObj) (key : String) : Except String (Option Bool) :=
  if has o key then some <$> flag o key else pure none

private def parentPayment (a : InputObj) (capital : Option Int) (day : Option PlainDate)
    (gross : Int) : Except String (String × Option Int × Fields) := do
  let start ← optionalDate a "drzbaOd"
  if day.any (fun d => start.any (·.toEpochDay.val > d.toEpochDay.val)) then
    throw s!"{a.path}.drzbaOd: účast vznikla až po rozhodném dni"
  let eligible ← optionalFlag a "podminkyOsvobozeni"
  let early ← flag a "uplatnitPredem"
  let completed ← optionalFlag a "drzbaSplnena"
  let extra ← optionalFlag a "dodatecneSrazeno"
  let status := parentRelief capital start day eligible early completed
  if completed.isSome && (!early || parentRelief capital start day eligible early none != .conditional) then
    throw s!"{a.path}.drzbaSplnena patří pouze k předčasnému uplatnění osvobození"
  if extra.isSome && status != .breached then
    throw s!"{a.path}.dodatecneSrazeno patří jen k porušení podmínky držby"
  if gross == 0 then return ("bezVyplaty", some 0, [])
  let check := [("overitDne", toJson (start.map fun d => toString (holdingAnniversary d)))]
  let original := Json.mkObj [("drzbaOd", a.field "drzbaOd" .null), ("rozhodnyDen", toJson (day.map toString)),
    ("podilNaKapitalu", a.field "podilNaKapitalu" .null), ("hrube", toJson gross)]
  return match status with
    | .exempt => ("osvobozeno", some 0, [])
    | .conditional => ("podminene", some 0, ("vstupKontroly", original) :: check)
    | .taxable => ("srazka", some (dividendWithholding gross), [])
    | .unknown => ("chybiPodklady", none, [])
    | .breached => if extra == some true then ("dodatecnaSrazka", some (dividendWithholding gross), check)
      else if extra == some false then
        let base := restoredBase gross
        ("danPlatce", some 0, [("zaklad38s", toJson base), ("danPlatce", toJson (dividendWithholding base)),
          ("postup", .str "§ 38s – daň nese plátce, čistá výplata se nemění.")] ++ check)
      else ("poruseniDrzby", none, ("vstupKontroly", original.setObjVal! "drzbaSplnena" (.bool false)) ::
        ("postup", .str "Ověřte dodatečnou srážku u plátce a postup podle § 38s.") :: check)

-- Hledame pouze cykly ucasti. Pracovni pomer ani prohlaseni u zamestnavatele nejsou ucasti.
private partial def visit (edges : List (String × String)) (trail done : List String) (id : String) :
    Except String (List String) := do
  if done.contains id then return done
  if trail.contains id then throw ("cyklus účastí " ++ String.intercalate " → " (trail ++ [id]))
  let mut seen := done
  for (payer, parent) in edges do
    if payer == id then seen ← visit edges (trail ++ [id]) seen parent
  return id :: seen

structure Distribution where
  id : String
  amount : Int := 0
  retained : Int
  others : Int := 0
  payments : List Transfer := []
  accrued : List Transfer := []
  schedule : List Json := []
  deriving Inhabited

structure Payment where
  id : String
  /-- Misto rozhodnuti ve vstupu, u jednoduche vyplaty firma. -/
  path : String
  /-- Jednoducha vyplata jednou castkou bez pojmenovaneho rozhodnuti. -/
  simple : Bool
  decision : String
  amount : Int
  vote : Option PlainDate
  pay : Option PlainDate
  approved : Option PlainDate
  day : Option PlainDate
  booked : Option PlainDate
  stakes : Fields
  stakesPath : String
  roundDown : Bool
  deriving Inhabited

private def schedule (p : Plan) (id : String) (o : InputObj) : Except String (List Payment) := do
  let dates := ["zaverkaDne", "rozhodnutoDne", "rozhodnyDen"]
  let common ← entries o "ucast"
  if !has o "rozhodnuti" then
    let vote ← dateInYear o "rozhodnutoDne" p.year
    let pay ← dateInYear o "vyplacenoDne" p.year
    let approved ← optionalDate o "zaverkaDne"
    let recordDay ← optionalDate o "rozhodnyDen"
    if vote.isSome != pay.isSome || (vote.isNone && (approved.isSome || recordDay.isSome)) then
      throw s!"{o.path}.rozhodnutoDne: zadejte rozhodnutí a výplatu společně"
    return [{ id := s!"{id}.{p.year}.podil", path := o.path, simple := true, decision := "podil"
              amount := ← requiredAmount o "vyplataZisku", vote, pay, approved, day := recordDay.orElse (fun _ => vote)
              booked := vote, stakes := common, stakesPath := o.path ++ ".ucast.", roundDown := false }]
  if ("vyplataZisku" :: "vyplacenoDne" :: dates).any (has o) then
    throw s!"{o.path}: rozhodnutí nahrazují jednoduchou výplatu"
  let mut result : List Payment := []
  for (decision, input) in ← entries o "rozhodnuti" do
    let d ← inputObj (o.path ++ ".rozhodnuti." ++ decision) input
      (dates ++ ["platby", "zaokrouhleni", "ucast", "zauctovanoDne"])
    let vote ← requiredDate d "rozhodnutoDne"
    let day := (← optionalDate d "rozhodnyDen").getD vote
    let approved ← requiredDate d "zaverkaDne"
    let booked := (← optionalDate d "zauctovanoDne").getD vote
    let (stakes, stakesPath) ← if has d "ucast" then pure (← entries d "ucast", d.path ++ ".ucast.")
      else pure (common, o.path ++ ".ucast.")
    let roundDown := has d "zaokrouhleni"
    if roundDown && d.field "zaokrouhleni" .null != .str "dolu" then throw s!"{d.path}: očekávám dolu"
    let payments ← entries d "platby"
    if payments.isEmpty then throw s!"{d.path}: chybí platby"
    for (key, value) in payments do
      let a ← inputObj (d.path ++ ".platby." ++ key) value ["den", "castka"]
      if result.any (·.id == key) then throw s!"{a.path}: ID platby se opakuje"
      let pay ← requiredDate a "den"
      if vote.year.toInt > p.year || pay.year.toInt < p.year || booked.toEpochDay.val < vote.toEpochDay.val ||
          booked.toEpochDay.val > pay.toEpochDay.val then throw s!"{a.path}: ověřte roky a datum zaúčtování"
      result := { id := key, path := d.path, simple := false, decision, amount := ← requiredAmount a "castka"
                  vote := some vote, pay := some pay, approved := some approved, day := some day, booked := some booked
                  stakes, stakesPath, roundDown } :: result
  return result.reverse

private def effective (path : String) (raw : Json) (person : Bool) (date : Option PlainDate) :
    Except String (Option InputObj) := do
  let values := match raw with | .arr items => items.toList | _ => [raw]
  let mut selected := none
  let mut ranges := []
  for v in values do
    let a ← inputObj path v (if person then participationKeys.take 5 else participationKeys)
    let start ← optionalDate a "platnostOd"
    let finish ← optionalDate a "platnostDo"
    if date.isNone && (start.isSome || finish.isSome) then throw s!"{path}: chybí rozhodný den"
    let first := (start.map (·.toEpochDay.val)).getD (-1000000000)
    let last := (finish.map (·.toEpochDay.val)).getD 1000000000
    if first > last || ranges.any (fun (lo, hi) => lo ≤ last && first ≤ hi) then
      throw s!"{path}: překryv nebo chybné pořadí platnosti podílů"
    ranges := (first, last) :: ranges
    if date.all (fun d => first ≤ d.toEpochDay.val && d.toEpochDay.val ≤ last) then selected := some a
  return selected

private def fraction (a : InputObj) (key : String) : Except String Rat := do
  let value ← match a.field key .null with
    | .obj _ => do
      let f ← a.object key ["citatel", "jmenovatel"]
      let d ← requiredAmount f "jmenovatel"
      if d == 0 then throw s!"{f.path}: nulový jmenovatel"
      pure (((← requiredAmount f "citatel") : Rat) / d)
    | _ => pure ((← percentage a key) / 100)
  if value ≤ 0 || value > 1 then throw s!"{a.path}.{key}: očekávám kladný podíl nejvýše 100 %"
  return value

/-- Pozdejsi dolozeni jiz vyplaceneho podilu. Kontrola sama nevytvari druhou platbu. -/
def holdingChecks (p : Plan) (o : InputObj) (id : String) : Except String Json := do
  let mut records := #[]
  for (payment, raw) in ← entries o "kontrolyDrzby" do
    let path := s!"{o.path}.kontrolyDrzby.{payment}"
    let byRecipient ← inputObj path raw (((p.list "firma").erase id) ++ p.list "sverenskyFond")
    for (who, item) in byRecipient.fields.toList do
      let terms := ["drzbaOd", "rozhodnyDen", "podilNaKapitalu", "hrube"]
      let base ← inputObj (path ++ "." ++ who) item (terms ++ ["drzbaSplnena", "dodatecneSrazeno"])
      let day ← requiredDate base "rozhodnyDen"
      let start ← requiredDate base "drzbaOd"
      let amount ← requiredAmount base "hrube"
      let capital := (100 * (← fraction base "podilNaKapitalu")).floor
      if day.year.toInt ≥ (p.year : Int) || amount == 0 ||
          parentRelief (some capital) (some start) (some day) (some true) true none != .conditional then
        throw s!"{base.path}: očekávám dřívější podmíněně osvobozenou platbu"
      let a := { base with fields := (base.fields.insert "podminkyOsvobozeni" (.bool true)).insert "uplatnitPredem" (.bool true) }
      let (mode, withheld, info) ← parentPayment a (some capital) (some day) amount
      records := records.push (Json.mkObj ([("id", toJson payment), ("prijemce", toJson who),
        ("puvodni", only base terms), ("rezim", toJson mode), ("srazka", toJson withheld)] ++ info))
  return .arr records

private def splitPayment (p : Plan) (adults : List String) (id : String) (x : Payment) :
    Except String (List Transfer × Int × Int) := do
  if let some d := x.vote then
    if x.pay.any (·.toEpochDay.val < d.toEpochDay.val) || x.approved.any (·.toEpochDay.val > d.toEpochDay.val) ||
        x.day.any (·.toEpochDay.val > d.toEpochDay.val) then
      throw s!"{x.path}.rozhodnutoDne: ověřte pořadí závěrky, rozhodnutí a výplaty"
  let withheldDay : Option PlainDate := do return withholdingDay (← x.approved) (← x.vote) (← x.pay)
  let mut capital : Rat := 0
  let mut shares : Rat := 0
  let mut transfers : List Transfer := []
  for (who, stake) in x.stakes do
    let ref := x.stakesPath ++ who
    let person := adults.contains who
    unless person || (p.list "firma").contains who || (p.list "sverenskyFond").contains who do
      throw s!"{ref}: příjemce musí být osoba s výpočtem, firma nebo fond"
    let some a ← effective ref stake person x.day | continue
    let share ← fraction a "podilNaZisku"
    let pct ← if has a "podilNaKapitalu" then some <$> fraction a "podilNaKapitalu" else pure none
    shares := shares + share
    capital := capital + pct.getD 0
    if shares > 1 then throw s!"{ref}.podilNaZisku: součet přesahuje 100 %"
    if capital > 1 then throw s!"{ref}.podilNaKapitalu: součet přesahuje 100 %"
    let exact := x.amount * share
    if exact.den != 1 && !x.roundDown then
      throw (if x.simple then s!"{x.path}.vyplataZisku: podíl pro {who} nevychází v celých Kč. Výplatu zadejte v rozhodnuti se zaokrouhleni = dolu"
        else s!"{x.path}.zaokrouhleni: podíl pro {who} nevychází v celých Kč, uveďte dolu")
    let gross := exact.floor
    let (mode, tax, info) ← if person then do
        let since ← optionalDate a "drzbaOd"
        if x.day.any (fun d => since.any (·.toEpochDay.val > d.toEpochDay.val)) then
          throw s!"{a.path}.drzbaOd: účast vznikla až po rozhodném dni"
        pure ("srazka", some (dividendWithholding gross), [])
      else parentPayment a (pct.map fun n => (100 * n).floor) x.day gross
    let due := if gross > 0 && ["srazka", "dodatecnaSrazka", "danPlatce", "poruseniDrzby"].contains mode
      then withheldDay else none
    let details := [("rozhodnuti", toJson x.decision), ("rozhodnyDen", toJson (x.day.map toString)),
      ("podilNaZisku", exactNumber (share*100)), ("podilNaKapitalu", (pct.map fun n => exactNumber (n*100)).getD .null),
      ("predZaokrouhlenim", exactNumber exact), ("zauctovanoDne", toJson (x.booked.map toString)),
      ("vyplacenoDne", toJson (x.pay.map toString)), ("srazkaDne", toJson (due.map toString)),
      ("odvodDo", toJson (due.map fun d => toString (remittanceDue d)))]
    transfers := { payer := id, event := x.id, recipient := who, gross, withheld := tax
                   mode, details := details ++ info, unresolved := tax.isNone } :: transfers
  let others := ((1 - shares) * x.amount).floor
  return (transfers.reverse, others, x.amount - others - (transfers.map (·.gross)).sum)

def distributions (p : Plan) (adults : List String) : Except String (List Distribution) := do
  let mut out := []
  let mut edges := []
  for id in p.list "firma" do
    let o ← p.get id
    let mut r : Distribution := { id, retained := ← requiredAmount o "starsiZisk" }
    for x in ← schedule p id o do
      let (ts, other, rest) ← splitPayment p adults id x
      edges := (ts.map fun t => (id, t.recipient)) ++ edges
      let now := x.pay.all (·.year.toInt == (p.year : Int))
      let row := Json.mkObj [("id", toJson x.id), ("rozhodnuti", toJson x.decision), ("castka", toJson x.amount),
        ("ostatnimHrube", toJson other), ("zbytek", toJson rest), ("zaplaceno", toJson now),
        ("prijemci", toJson (ts.map Transfer.json))]
      r := { r with schedule := r.schedule ++ [row] }
      if x.vote.all (·.year.toInt == (p.year : Int)) then
        if x.amount > r.retained then
          throw (if x.simple then s!"{x.path}.vyplataZisku přesahuje starsiZisk"
            else s!"{x.path}.platby.{x.id}.castka: výplaty celkem přesahují starsiZisk")
        r := { r with retained := r.retained - x.amount + rest }
      if x.booked.all (·.year.toInt == (p.year : Int)) then r := { r with accrued := r.accrued ++ ts }
      if now then
        r := { r with amount := r.amount + x.amount - rest, others := r.others + other, payments := r.payments ++ ts }
    out := r :: out
  let mut done := []
  for id in p.list "firma" do
    done ← (visit edges [] done id).mapError fun e => s!"{p.data.path}.{id}.ucast: {e}"
  return out.reverse

def foreignTotals (ts : List Transfer) : Except String (List (String × CzLaw.Zdp.Dpfo.ForeignIncome)) := do
  let mut result : List (String × CzLaw.Zdp.Dpfo.ForeignIncome) := []
  for (country, f) in ts.filterMap (·.foreign) do
    if let some prev := result.lookup country then
      if prev.treatyRatePct != f.treatyRatePct then throw s!"{country}: různé smluvní sazby pro stejný základ"
      let both := { f with income := prev.income + f.income, taxPaid := prev.taxPaid + f.taxPaid }
      result := (country, both) :: result.filter (·.1 != country)
    else result := (country, f) :: result
  return result

def performance (year : Nat) (o : InputObj) (incoming : List Transfer) (cost : Int) (fund := false) :
    Except String Fields := do
  let included ← optionalFlag o "vynosyZahrnuty"
  let direct ← optionalAmount o "primeNaklady"
  let proven ← optionalAmount o "prokazanaRezie"
  let term := Company.calendarTerm year
  let options ← o.object "dppo" ["polozky", "majetek", "ztraty", "stanovenaZtrata", "vzdani", "predchoziDan",
    "mesicuPrijmu", "podani", "dalsiPodani", "podano", "zalohy", "zapoctenaSrazka"]
  let detail ← Company.policy term options
  let profit ← if fund then do
      if has o "naklady" || has o "vynosy" || has o "dppo" then
        unless ← requiredFlag o "ceskyFond" do throw s!"{o.path}: ověřte český fond podle § 17"
        pure (some ((← requiredAmount o "vynosy") - (← requiredAmount o "naklady")))
      else pure none
    else if has o "vysledekPredMzdou" then some <$> signedAmount o "vysledekPredMzdou" else pure none
  let missing := [("dan", Json.null), ("poDani", Json.null)]
  let some gross := profit | return ("duvod", .str (if fund then "Doložte výnosy a náklady fondu."
    else "Chybí výsledek před mzdou.")) :: missing
  let nonzero := incoming.filter (·.gross != 0)
  let exempt := ((nonzero.filter fun t => ["osvobozeno", "podminene", "zahranicniOsvobozeni"].contains t.mode).map (·.gross)).sum
  let reasons := (nonzero.filter (·.unresolved)).map fun t =>
    s!"U platby {t.payer} → {t.recipient} ({t.event}) doložte režim příjmu."
  let reasons := if !nonzero.isEmpty && included.isNone then
    reasons ++ ["Uveďte, zda jsou výnosy už zaúčtované (vynosyZahrnuty)."] else reasons
  let reasons := if exempt > 0 && direct.isNone then
    reasons ++ ["U osvobozeného příjmu doložte přímé náklady držby (primeNaklady)."] else reasons
  if !reasons.isEmpty then
    return ("duvod", .str (String.intercalate " " reasons)) :: missing
  let income := (incoming.map (·.gross)).sum
  let adjustment := holdingCosts exempt (direct.getD 0) proven
  let booked := gross - cost + (if included == some true then 0 else income)
  let abroad ← foreignTotals nonzero
  let some params := CzLaw.Zdp.Dpfo.Params.ofYear? year | throw s!"nepodporované období DPPO {year}"
  let (r, credit) := linkedAssessment params.period booked detail.policy income adjustment (abroad.map Prod.snd)
  let foreignGross := (abroad.map (·.2.income)).sum
  -- Srazka z prijateho podilu je dan prijemce, i kdyz ji odvedl platce nebo cizi stat.
  let withheld := (incoming.filterMap (·.withheld)).sum
  -- Bez zadane evidence nepridavame do starsich snimku zmenu s prazdnym seznamem.
  let assets : Fields := if has options "majetek" then [("evidenceMajetku", toJson detail.assets)] else []
  return [("vysledek", toJson booked), ("osvobozeno", toJson exempt), ("souvisejici", exactNumber adjustment),
    ("zdanenoSrazkou", toJson (income - exempt - foreignGross)), ("polozky", toJson detail.entries),
    ("upravy", exactNumber (r.adjusted - booked)), ("poUpravach", exactNumber r.adjusted),
    ("evidenceZtrat", ← Company.lossesJson term options detail.policy r),
    ("vyuctovani", ← Company.settlement term options r),
    ("odecetZtrat", exactNumber r.deduction), ("ztrata", exactNumber r.loss),
    ("zaklad", exactNumber r.base), ("zaokrouhleno", toJson r.rounded), ("danObecna", toJson r.ordinary),
    ("zahranicniPodily", toJson foreignGross), ("zapocet", exactNumber credit), ("danSamostatna", toJson r.separate),
    ("dan", toJson r.tax), ("poDani", toJson (booked - r.tax - withheld))] ++ assets

end CzTax.Linked

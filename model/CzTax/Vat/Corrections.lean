import CzTax.Vat.Purchases

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph CzLaw.Dph.Tuzemsko CzLaw.Dph.PrijateSluzby CzLaw.Dph.PoskytnuteSluzby

/-- Puvodni doklad pro opravu. -/
structure Reference where
  id : String
  date : PlainDate
  rate : Int
  amount : Amount
  turn : Option Turn := none
  input : Bool
  deductible : Bool
  capital : Bool := false
  originalPeriod : PlainDate
  partner : Option String
  paper : Paper
  /-- Cela castka je na jedinem dokladu, bez samostatnych dokladu k zaloham. -/
  whole : Bool := true
  /-- Zaklad vybraneho zbozi pod hranici pro preneseni. -/
  under : Option Rat := none
  /-- Odpocet se krati podle § 76. -/
  reduced : Bool := false
  /-- Prodej nevstupuje do koeficientu. -/
  uncounted : Bool := false
  /-- Konec lhuty pro odpocet z puvodniho nakupu. -/
  claimable : Option PlainDate := none

structure Adjustment where
  id : String
  original : String
  fact : PlainDate
  received : Option PlainDate
  input : Bool
  capital : Bool
  turn : Option Turn
  delta : Amount
  entries : List Record
  details : Json
  error : Bool
  /-- Kolik se vrati nebo doplati protistrane, v korunach. -/
  cash : Rat
  /-- Zmena vynosu nebo nakladu vcetne dane bez odpoctu. -/
  cost : Rat
  /-- Zmena dane bez odpoctu, kterou prijemce sluzby vyporada v priznani. -/
  due : Option (Period × Rat) := none
  /-- Zmenena dan patri ke kracenemu odpoctu. -/
  reduced : Bool := false
  /-- Zmena casti ceny a dane ve state zakaznika v mene dokladu, `date` je den puvodniho plneni. -/
  shares : List Share := []
  /-- Zmena dane statu zakaznika v korunach. -/
  foreignTax : Rat := 0
  /-- Den, kdy se prodavajici o zmene dozvedel. -/
  learned : PlainDate := fact

/-- Zmena nakladu vcetne casti dane, kterou platce po kraceni neodecte. -/
def Adjustment.expense (c : Adjustment) (k : Reduction) : Rat :=
  c.cost + if c.reduced then cents (c.delta.tax * (100 - k.final) / 100) else 0

/-- MODEL: [vat.partial-correction] zmenu ceny kraceneho nakupu pocitame jen v roce, za ktery platce odpocet uplatnil. Tam ji
srovna rocni vyporadani. Pozdejsi opravu odpoctu podle § 74 evidence nezna. -/
def sameYearOnly (x : InputObj) (id : String) (claimed corrected : PlainDate) : Except String Unit := do
  if claimed.year.toInt != corrected.year.toInt then
    throw (s!"{x.path}.puvodni: odpočet z nákupu {id} se krátil už v roce {claimed.year.toInt}, " ++
      "jeho pozdější opravu evidence neumí")

def references (bills : List Bill) (purchases : List Purchase) : List Reference :=
  let out := bills.filterMap fun b => do
    guard (b.taxable && b.entries.all (·.rate == b.sale.item.rate))
    return { id := b.sale.id, date := b.sale.point, rate := b.sale.item.rate, amount := b.amount, turn := b.turn
             input := false, deductible := true, originalPeriod := b.sale.point
             partner := b.sale.partner, paper := b.sale.paper, whole := b.entries.all (·.source != "zaloha")
             under := b.sale.reverse.bind (·.under b.sale.point), uncounted := b.sale.uncounted }
  let inputs := purchases.filterMap fun p => do
    guard (p.assessed.isNone && p.opened.isNone && p.levelled.isEmpty && (p.entitlement == 0 || (p.used == p.amount.tax && p.entries.length == 1)))
    return { id := p.id, date := p.date, rate := p.rate, amount := p.amount, input := true, deductible := p.used > 0
             capital := p.capital, originalPeriod := (p.entries.head?.map (·.date)).getD p.date
             partner := p.partner, paper := (p.entries.head?.map (·.paper)).getD p.paper, under := p.under
             reduced := p.reduced, claimable := p.claimable }
  out ++ inputs

def correctionKeys := ["id", "puvodni", "duvod", "datum", "zaklad", "vystaveno", "usili", "zjisteno",
  "doruceno", "spravnaSazba", "zaplaceno", "protistranaCtvrtletne", "puvodneCtvrtletne", "cisloDokladu"]

/-- Den, vyse a predchozi opravy tehoz dokladu maji stejna pravidla v tuzemsku i pres hranice. -/
private def previousChanges (x : InputObj) (original : String) (fact : PlainDate) (error : Bool)
    (done : List Adjustment) : Except String (List Adjustment) := do
  let previous := done.filter (·.original == original)
  if previous.any (day ·.fact > day fact) || (error && !previous.isEmpty) || previous.any (·.error) then
    throw s!"{x.path}: opravy seřaďte podle dne, chybu opravte samostatně"
  return previous

private def afterSupply (x : InputObj) (fact supply : PlainDate) : Except String Unit := do
  if day fact < day supply then
    throw (s!"{x.path}.datum: {fact} předchází dni plnění {supply}. Zrušíte-li plnění po zaplacené záloze, " ++
      "zapište jako původní doklad jen tuto zálohu s datem její úhrady")

private def disordered (x : InputObj) : String :=
  s!"{x.path}: nesouhlasí pořadí dnů. Po datum následuje vystaveno, po něm usili a doruceno, zjisteno smí být nejdřív " ++
    "v den datum. Počítáme do konce roku 2027"

private def domesticCorrection (regime : Regime) (x : InputObj) (r : Reference) (id reason : String)
    (done : List Adjustment) : Except String Adjustment := do
  let error := reason == "chyba"
  let decrease := reason != "zvyseni"
  let fact ← requiredDate x "datum"
  let issued ← requiredDate x "vystaveno"
  let effort ← requiredDate x "usili"
  let learned ← requiredDate x "zjisteno"
  let receipt ← requiredDate x "doruceno"
  afterSupply x fact r.date
  if day issued < day fact || day effort < day issued || day learned < day fact || day receipt < day issued ||
      fact.year.toInt > 2027 then
    throw (disordered x)
  let previous ← previousChanges x r.id fact error done
  let openAmount := sum (r.amount :: previous.map (·.delta))
  if openAmount.base ≤ 0 then throw s!"{x.path}: doklad už byl zcela stornován"
  let value ← if error || reason == "storno" then do
      if given x "zaklad" then throw s!"{x.path}: oprava se týká celého zbývajícího základu"
      pure openAmount.base
    else requiredMoney x "zaklad"
  if value ≤ 0 || (decrease && value > openAmount.base) then throw s!"{x.path}: neplatná výše opravy"
  -- MODEL: [vat.reverse-increase] podle informace GFR patri do preneseni cele zvyseni, kterym vybrane zbozi hranici
  -- presahne. Puvodni doklad zustava v beznem rezimu.
  if !decrease && r.under.any fun total => Preneseni.selectedLimit < total + (previous.map (·.delta.base)).sum + value then
    throw (s!"{x.path}.zaklad: zvýšením přesáhne vybrané zboží {limitText} bez daně a daň ze zvýšení " ++
      "přiznává odběratel. Zapište ho jako samostatný doklad s polem preneseni a dosavadní základ dejte do zdanenyZaklad")
  let (seller, buyer) := correctionDates r.date fact effort learned receipt error decrease
  let input := r.input
  let n ← if error then rate r.date x "spravnaSazba" else pure r.rate
  if !error && given x "spravnaSazba" then throw s!"{x.path}: zachovejte původní sazbu"
  if error && n == r.rate then throw s!"{x.path}: správná sazba se neliší"
  let revised := invoiced false (price n false value 0 0)
  -- Nakup bez dane z dokladu nema ani v oprave dan, kterou by slo odecist nebo pripocist k nakladu.
  let change := if error then revised.minus openAmount
    else if input && r.amount.tax == 0 then ⟨if decrease then -value else value, 0⟩
    else correction r.rate openAmount value decrease
  let correctedBuyer := if error then inputCorrectionDay r.originalPeriod receipt (change.tax > 0) else buyer
  let useDate := if input then correctedBuyer else seller
  if r.reduced then sameYearOnly x r.id r.originalPeriod useDate
  let historical := r.date.year.toInt < 2025 && regime.year != r.date.year.toInt.toNat
  let other ← if input && historical then requiredFlag x "protistranaCtvrtletne"
    else flag x "protistranaCtvrtletne"
  let originalQuarter ← if input then pure other
    else if historical then requiredFlag x "puvodneCtvrtletne"
    else pure (quarterlyAt regime r.date)
  if given x "puvodneCtvrtletne" && (input || (← flag x "puvodneCtvrtletne") != originalQuarter) then
    throw s!"{x.path}.puvodneCtvrtletne: ověřte původní režim prodeje"
  let limit := priceLimit (containing r.date originalQuarter)
  if !error && day fact > day limit then
    throw s!"{x.path}.datum: skutečnost nastala po lhůtě pro opravu základu daně ({limit})"
  let outPeriod := containing seller (if error then originalQuarter else if input then other else quarterlyAt regime seller)
  let inPeriod := containing correctedBuyer (if input then quarterlyAt regime correctedBuyer else other)
  let last := errorLimit outPeriod fact (change.tax > 0)
  if error && change.tax < 0 && day receipt > day last.last then
    throw s!"{x.path}: doklad doručen po lhůtě pro snížení daně"
  -- § 74 odst. 7: vyssi dan z opraveneho dokladu jde odecist, jen dokud bezi lhuta pro puvodni odpocet.
  if error && r.deductible && change.tax > 0 then
    if let some until' := r.claimable then
      if !permitted inPeriod until' (some receipt) none then
        throw s!"{x.path}: doklad doručen po lhůtě pro odpočet z původního nákupu ({until'}), odpočet už zvýšit nejde"
  let number ← documentNumber x
  -- Chyba se vraci do puvodniho hlaseni, zvyseny odpocet az do obdobi s opravenym dokladem.
  let back := error && !(input && change.tax > 0)
  let paper : Paper := {
    key := paperKey input r.partner number id, taxDay := some (if error then r.date else fact)
    claimed := if back then r.paper.claimed else none, received := if input then some receipt else none
    interim := if input && !error then some useDate else none, found := if back then some (if input then learned else fact) else none
    replaces := if back && r.whole then some r.paper.key else none, unidentified := r.paper.unidentified }
  let entry (k : Int) (amount : Amount) : Record :=
    { date := useDate, rate := k, amount, id, input, original := some r.id, source := reason, number, partner := r.partner, paper
      reduced := r.reduced, uncounted := r.uncounted }
  let entries := if input && !r.deductible then [] else if error then
      [entry r.rate openAmount.neg, entry n revised]
    else [entry r.rate change]
  let turn := r.turn.map fun t => { t with date := fact, amount := change.base }
  let due := effortLimit fact
  let details := Json.mkObj (amounts change ++ [
    ("id", toJson id), ("puvodni", toJson r.id), ("duvod", toJson reason), ("sazba", toJson n),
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
  let cost := if input && !r.deductible then change.gross else change.base
  return { id, original := r.id, fact, received := ← optionalDate x "zaplaceno", input, capital := r.capital, turn
           delta := change, entries, details, error, cash := change.gross, cost, reduced := r.reduced }

/-- Vlastni plneni bez dane nebo nakup, ze ktereho dan priznava prijemce. -/
structure CrossReference where
  id : String
  /-- Den uskutecneni a casti ceny, jak vstoupily do evidence. -/
  date : PlainDate
  events : List Event
  amount : Amount
  scope : Option Scope
  /-- Vlastni sluzba, jinak nakup. -/
  sold : Bool := false
  partner : Option String := none
  /-- Dodavatel nema DIC v jinem clenskem state. -/
  unidentified : Bool := false
  /-- Priznany a cely uplatneny odpocet. -/
  deductible : Bool := false
  /-- Odpocet zbyva uplatnit, opravu by proto neslo rozdelit na snizeni a neuplatneny zbytek. -/
  unsettled : Bool := false
  /-- Cast dane vznikla jeste identifikovane osobe bez odpoctu, cast uz platci. -/
  mixed : Bool := false
  capital : Bool := false
  turn : Option Turn := none
  /-- Kod predmetu plneni v tuzemskem preneseni. -/
  subject : Option String := none
  /-- Obdobi uplatneni odpoctu, ktery se krati podle § 76. -/
  reduced : Option PlainDate := none
  /-- Prodej nevstupuje do koeficientu. -/
  uncounted : Bool := false
  imported : Bool := false
  /-- Zbozi, u ktereho povinnost priznat plneni vznika az po dodani. -/
  goods : Bool := false
  /-- Stat zakaznika, casti ceny v mene dokladu a dan tohoto statu v korunach. -/
  destination : Option Destination := none
  shares : List Share := []
  foreignTax : Rat := 0

def crossReferences (bills : List Bill) (purchases : List Purchase) : List CrossReference :=
  let out := bills.filterMap fun b => do
    let x ← b.sale.abroad
    let scope := b.entries.head?.map (·.scope)
    -- Oprava navazuje na den, ke kteremu platce dodani zbozi priznal.
    let date := if x.goods.isSome then x.terms.service.date else b.sale.point
    return { id := b.sale.id, date, events := b.events, amount := b.amount, scope, partner := x.vatId
             sold := true, uncounted := b.sale.uncounted, turn := b.turn, goods := x.goods.isSome
             destination := x.destination, shares := b.shares, foreignTax := b.foreignTax }
  let transferred := bills.filterMap fun b => do
    guard (!b.entries.isEmpty && b.entries.all (·.scope == .transferred))
    return { id := b.sale.id, date := b.sale.point, amount := b.amount, scope := some .transferred, partner := b.sale.partner
             events := [⟨{ date := b.sale.point, value := b.amount.base }, .completion⟩], sold := true, turn := b.turn
             subject := b.sale.reverse.map (Preneseni.code ·.supply), uncounted := b.sale.uncounted }
  let inputs := purchases.filterMap fun p => do
    let x ← p.assessed
    return { id := p.id, date := x.day, events := x.events, amount := p.amount, scope := x.scope, capital := p.capital
             partner := p.partner, unidentified := p.paper.unidentified
             deductible := p.entitlement > 0 && p.used == p.entitlement, unsettled := p.used != p.entitlement
             mixed := 0 < p.entitlement && p.entitlement < p.amount.tax, subject := p.paper.subject
             reduced := if p.reduced then ((p.entries.filter (·.input)).getLast?.map (·.date)) else none
             imported := x.imported, goods := x.scope == some .acquired }
  out ++ transferred ++ inputs

/-- § 110zd: zmena dane ve state zakaznika po castech puvodni ceny a tataz zmena v korunach. Opravy tehoz dokladu odecitaji
od toho, co z nej zbyva. `value` je zmena zakladu v mene dokladu, cele storno ji neuvadi. -/
private def foreignChange (r : CrossReference) (previous : List Adjustment) (value : Option (Rat × Rat)) (decrease : Bool) :
    List Share × Rat :=
  r.destination.elim ([], 0) fun d =>
    let left := (shares (r.shares ++ previous.flatMap (·.shares))).filter (·.base != 0)
    match value with
    | none => (left.map fun s => ⟨s.date, -s.base, -s.tax⟩, -(r.foreignTax + (previous.map (·.foreignTax)).sum))
    | some (value, exchange) =>
      let parts := change d value decrease left.reverse
      (parts, cents ((parts.map (·.tax)).sum * exchange))

/-- Zmena ceny sluzby pres hranice nebo plneni v tuzemskem preneseni. Castka je v mene puvodniho dokladu a pouzije jeho sazbu i kurz. -/
private def crossCorrection (regime : Regime) (who : Identity) (x : InputObj) (r : CrossReference) (id reason : String)
    (done : List Adjustment) : Except String Adjustment := do
  if reason == "chyba" then
    throw s!"{x.path}.duvod: chybu opravte přímo u původního dokladu {r.id}. Hlášení a přiznání pak podejte znovu"
  forbid x ["spravnaSazba", "protistranaCtvrtletne"] "pole nepatří k opravě plnění přes hranice ani v režimu přenesení"
  let received := r.scope.any (·.selfAssessed)
  let declared := r.sold && r.scope.isSome
  let decrease := reason != "zvyseni"
  let fact ← requiredDate x "datum"
  let issued ← if declared then some <$> requiredDate x "vystaveno" else optionalDate x "vystaveno"
  let effort ← if declared && decrease then some <$> requiredDate x "usili" else optionalDate x "usili"
  let learned ← if r.deductible && decrease then some <$> requiredDate x "zjisteno" else optionalDate x "zjisteno"
  let receipt ← if r.deductible && !decrease then some <$> requiredDate x "doruceno" else optionalDate x "doruceno"
  if r.imported then
    throw s!"{x.path}.puvodni: základ daně při dovozu mění celní úřad. Změnu ceny dovezeného zboží evidence neumí"
  if r.goods && day fact < day r.date then
    throw s!"{x.path}.datum: do dne povinnosti přiznat plnění {r.date} zapište změnu ceny přímo k původnímu dokladu"
  afterSupply x fact r.date
  if [issued, effort, learned, receipt].any (·.any (day · < day fact)) ||
      issued.any (fun i => [effort, receipt].any (·.any (day · < day i))) || fact.year.toInt > 2027 then
    throw (disordered x)
  if received && r.unsettled then
    throw s!"{x.path}.puvodni: před opravou doplňte u nákupu {r.id} celý uplatněný odpočet"
  if r.mixed then
    throw s!"{x.path}.puvodni: u nákupu {r.id} náležel odpočet jen z části daně, opravu evidence nerozdělí"
  let previous ← previousChanges x r.id fact false done
  let openAmount := sum (r.amount :: previous.map (·.delta))
  if openAmount.base ≤ 0 then throw s!"{x.path}: doklad už byl zcela stornován"
  let uniform := match r.events with
    | [] => none
    | e :: es => if es.all (fun o => o.rate == e.rate && o.exchange == e.exchange) then some e else none
  let value ← if reason == "storno" then pure none else some <$> requiredMoney x "zaklad"
  let (parts, foreignTax) := foreignChange r previous (value.map (·, (uniform.map (·.exchange)).getD 1)) decrease
  let changes ← if reason == "storno" then do
      if given x "zaklad" then throw s!"{x.path}: oprava se týká celého zbývajícího základu"
      match uniform with
      | some e => pure [(e.rate, openAmount.neg)]
      | none => pure (r.events.map fun e => (e.rate, e.amount.neg))
    else do
      let some e := uniform
        | throw s!"{x.path}.puvodni: části dokladu {r.id} mají různé sazby nebo kurzy, evidence umí jen celé storno"
      let value := cents ((← requiredMoney x "zaklad") * e.exchange)
      if value ≤ 0 || (decrease && value > openAmount.base) then throw s!"{x.path}: neplatná výše opravy"
      pure [(e.rate, correction e.rate openAmount value decrease)]
  let change := sum (changes.map (·.2))
  let payerThen := active (who.on r.date) r.date
  let historical := r.date.year.toInt < 2025 && regime.year != r.date.year.toInt && payerThen && r.scope.isSome
  let original ← if historical then requiredFlag x "puvodneCtvrtletne"
    else pure (payerThen && r.date.year.toInt == regime.year && quarterlyAt regime r.date)
  if given x "puvodneCtvrtletne" && (← flag x "puvodneCtvrtletne") != original then
    throw s!"{x.path}.puvodneCtvrtletne: ověřte původní režim přiznání"
  let limit := priceLimit (containing r.date original)
  -- Prodej zdaneny ve state zakaznika neni zdanitelne plneni (§ 2 odst. 2). Jeho opravu omezuje lhuta podle § 110zd odst. 3.
  if r.scope.isSome && r.destination.isNone && day fact > day limit then
    throw s!"{x.path}.datum: skutečnost nastala po lhůtě pro opravu základu daně ({limit})"
  let (output, input) := if r.sold then
      ((correctionDates r.date fact (effort.getD fact) fact fact false decrease).1, fact)
    else ownCorrection fact (learned.getD fact) (receipt.getD fact) decrease
  r.reduced.forM (sameYearOnly x r.id · input)
  let number ← documentNumber x
  let paper : Paper := { key := paperKey (!r.sold) r.partner number id, taxDay := some fact
                         unidentified := r.unidentified, subject := r.subject }
  let entry (d : PlainDate) (deduction : Bool) (scope : Scope) : List Record := changes.map fun (n, amount) =>
    { date := d, rate := n, amount, id, input := deduction, original := some r.id, source := reason, scope
      number := if deduction then none else number, partner := r.partner, paper
      reduced := deduction && r.reduced.isSome, uncounted := r.uncounted }
  let entries := r.scope.elim [] fun scope => entry output false scope ++ (if r.deductible then entry input true scope else [])
  let quarter := periodLength regime original
  let turn := r.turn.map fun t => { t with date := fact, amount := change.base }
  let details := Json.mkObj (amounts change ++ [
    ("id", toJson id), ("puvodni", toJson r.id), ("duvod", toJson reason), ("datum", toJson (toString fact)),
    ("vystaveno", dateJson issued), ("usili", dateJson effort), ("doruceno", dateJson receipt), ("zjisteno", dateJson learned),
    ("obdobi", toJson (if r.scope.isNone then none else (who.filing quarter output).map fun p => Json.mkObj (periodFields p))),
    ("obdobiOdpoctu", toJson (if r.deductible then some (Json.mkObj (periodFields (containing input (quarter input)))) else none)),
    ("doObratu", money (if turn.any included then change.base else 0)), ("udalosti", toJson (entries.map recordJson))] ++
    (if r.destination.isNone then [] else [("zahranicniDan", money foreignTax)]))
  let own := if received && !r.deductible then change.tax else 0
  return { id, original := r.id, fact, received := ← optionalDate x "zaplaceno", input := !r.sold
           capital := r.capital, turn, delta := change, entries, details, error := false
           cash := change.base + foreignTax, cost := change.base + own, reduced := r.reduced.isSome
           shares := parts, foreignTax, learned := learned.getD fact
           due := if own == 0 then none else (who.filing quarter output).map (·, own) }

/-- Proc evidence doklad opravit neumi. -/
private def unusable (original : String) (bills : List Bill) (purchases : List Purchase) : String :=
  match bills.find? (·.sale.id == original) with
  | some b => if b.sale.reversed then s!"část ceny dokladu {original} byla zdaněná už zálohou, takovou opravu evidence neumí"
      else if b.taxable then s!"u dokladu {original} má záloha jinou sazbu než zbytek ceny, takovou opravu evidence neumí"
      else s!"prodej {original} nebyl zdaněný. Změnu ceny zapište přímo do něj"
  | none => if purchases.any (fun p => p.id == original && p.opened.isSome) then
        s!"opravu odpočtu uplatněného při registraci z nákupu {original} evidence neumí"
      else if purchases.any (fun p => p.id == original && !p.levelled.isEmpty) then
        s!"opravu ceny nákupu {original}, u kterého se odpočet vyrovnal podle vyuziti, evidence neumí"
      else if purchases.any (fun p => p.id == original && p.proportional) then
        s!"opravu poměrného odpočtu z nákupu {original} evidence neumí"
      else if purchases.any (·.id == original) then
        s!"u nákupu {original} nejdřív uplatněte celý odpočet v jediném období, jinou opravu evidence neumí"
      else s!"doklad {original} mezi prodeji ani nákupy není"

def corrections (regime : Regime) (who : Identity) (a : InputObj) (bills : List Bill) (purchases : List Purchase) :
    Except String (List Adjustment) := do
  let domestic := references bills purchases
  let foreign := crossReferences bills purchases
  let mut result : List Adjustment := []
  for x in ← a.entries "opravy" correctionKeys do
    let id ← requiredText x "id"
    let original ← requiredText x "puvodni"
    let reason ← code x "duvod" ["sleva", "vraceni", "storno", "zvyseni", "chyba"]
    if let some r := foreign.find? (·.id == original) then
      result := (← crossCorrection regime who x r id reason result) :: result
    else
      let some r := domestic.find? (·.id == original)
        | throw s!"{x.path}.puvodni: {unusable original bills purchases}"
      result := (← domesticCorrection regime x r id reason result) :: result
  return result.reverse

end CzTax.Vat

import CzTax.Vat.Statement
import CzTax.Vat.OneStop

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph.Tuzemsko CzLaw.Dph.PrijateSluzby CzLaw.DanovyRad.Deadlines

/-- Prirazeni inkasa pro srovnani pravnich forem.
-- MODEL: [vat.cash] zadane platby jsou skutecna inkasa vcetne DPH. Zalohy s povinnosti
-- priznat dan nesou svou dan, u ostatnich inkas delime dan doplatku pomerne.
-- Uplata pred registraci vstupuje do prijmu cela, DPH se vylouci pri vyuctovani. -/
def receivedNet (year : Int) (start : Option PlainDate) (b : Bill) : Rat := Id.run do
  let s := b.sale
  let order := s.payments.mergeSort (fun a c => day a.date ≤ day c.date)
  if let some target := s.abroad.bind (·.destination) then
    -- MODEL: [vat.foreign-income] dan statu zakaznika neni prijmem ani vynosem stejne jako ceska dan. Kurzovy rozdil mezi
    -- jejim odvodem v eurech a castkou z dokladu neresime.
    let kept (xs : List Payment) := target.net (xs.map (·.paid)).sum
    return kept (order.filter (·.date.year.toInt ≤ year)) - kept (order.filter (·.date.year.toInt < year))
  let early := order.filter (day ·.date < day s.point)
  let oldTax := ((b.entries.filter (·.source == "zaloha")).map (·.amount.tax)).sum
  let rest := b.amount.gross - (early.map (·.paid)).sum
  let finalTax := b.amount.tax - oldTax
  let mut result := if rest ≤ 0 && s.point.year.toInt == year then -finalTax else 0
  let mut settled : Rat := 0
  for p in order do
    let mut tax : Rat := 0
    if day p.date < day s.point then
      if p.certain && active start p.date && b.taxable then tax := cents (price p.rate true p.paid 0 0).tax
    else if rest > 0 then
      let proportion (v : Rat) := cents (finalTax * min v rest / rest)
      tax := proportion (settled + p.paid) - proportion settled
      settled := settled + p.paid
    if p.date.year.toInt == year then result := result + p.paid - tax
  return result

def flow (year : Int) (k : Reduction) (start : Option PlainDate) (bills : List Bill) (purchases : List Purchase)
    (changes : List Adjustment) (payments : List Transfer) (booked : List (String × PlainDate)) (returned : Rat)
    (oneStop : List Transfer := []) : Json :=
  let during (d : PlainDate) := d.year.toInt == year
  let outgoing := changes.filter (fun c => !c.input)
  let incoming := changes.filter (·.input)
  let paid (p : Purchase) := ((p.payments.filter (during ·.1)).map (·.2)).sum
  -- MODEL: [vat.own-tax] dan, kterou prijemce priznal bez odpoctu, je v danove evidenci vydajem az dnem prvniho vyporadani
  -- jejiho priznani. V ucetnictvi je soucasti nakladu nebo porizovaci ceny. Rozdil celych korun priznani neresime.
  let settled (f : Period) :=
    ((payments.filter (f.contains ·.period)).foldl (fun acc t => firstDate acc (some t.date)) none).any during
  let own (dues : List (Period × Rat)) := ((dues.filter (settled ·.1)).map (·.2)).sum
  let cost (p : Purchase) := p.charged year k
  -- Dan, kterou prijemce po kraceni neodecte.
  let kept (p : Purchase) := p.reducible.map fun (f, x) => (f, cents (x * (100 - p.coefficient year k) / 100))
  -- MODEL: [vat.adjustment-cost] uprava odpoctu z majetku, vyrovnani u zbozi i snizeni pri zruseni registrace meni naklady nebo vydaje roku, za ktery patri. Porizovaci cenu nemeni.
  let changed := (purchases.filterMap fun p => (p.adjusted year k).map (·.tax)).sum +
    (purchases.map (·.levelling year k)).sum - returned
  let corrected (ps : List Purchase) := (ps.map (·.correction k)).sum
  -- Uhrada tuzemskeho dokladu je vydajem i s pomernou casti dane bez odpoctu. Kde dan priznava
  -- prijemce, jsou vydajem skutecne zaplacene koruny a samostatne vyporadana dan.
  let spent (p : Purchase) := if p.assessed.isSome then paid p + own (p.dues ++ kept p)
    else
      let upTo (last : Int) := if p.amount.gross == 0 then 0 else
        cents (cost p * ((p.payments.filter (·.1.year.toInt ≤ last)).map (·.2)).sum / p.amount.gross)
      upTo year - upTo (year - 1)
  let refunded (c : Adjustment) := (if c.received.any during then c.expense k - (c.due.map (·.2)).getD 0 else 0) + own c.due.toList
  let goods := purchases.filter (fun p => during ((booked.lookup p.id).getD p.date))
  let cashIn := (((bills.flatMap (·.sale.payments)).filter (during ·.date)).map (·.paid)).sum +
    ((outgoing.filter (·.received.any during)).map (·.cash)).sum
  let cashOut := (purchases.map paid).sum + ((incoming.filter (·.received.any during)).map (·.cash)).sum
  let taxPayments := payments.filter (during ·.date)
  let sent := (taxPayments.map (·.paid)).sum
  let received := (taxPayments.map (·.refund)).sum
  let abroad := oneStop.filter (during ·.date)
  let sentAbroad := (abroad.map (·.paid)).sum
  let receivedAbroad := (abroad.map (·.refund)).sum
  let netCash := cashIn - cashOut - sent + received - sentAbroad + receivedAbroad
  let billed := bills.filter (fun b => during (b.sale.invoice.getD b.sale.point))
  let supplied := bills.filter (fun b => during ((booked.lookup b.sale.id).getD b.sale.point))
  let adjusted := outgoing.filter (during ·.fact)
  let companyRevenue := (supplied.map (·.amount.base)).sum + (adjusted.map (·.delta.base)).sum
  let companyExpense := ((goods.filter (!·.capital)).map cost).sum - changed - corrected (purchases.filter (!·.capital)) +
    ((incoming.filter (fun c => !c.capital && during c.fact)).map (·.expense k)).sum
  let capital := ((goods.filter (·.capital)).map cost).sum - corrected (purchases.filter (·.capital)) +
    ((incoming.filter (fun c => c.capital && during c.fact)).map (·.expense k)).sum
  let selfIncome := (bills.map (receivedNet year start)).sum +
    ((outgoing.filter (·.received.any during)).map (·.delta.base)).sum
  let settledBy (p : Purchase) := p.payments.any (·.1.year.toInt ≤ year)
  let selfExpense := ((purchases.filter (!·.capital)).map spent).sum - changed -
    corrected (purchases.filter fun p => !p.capital && settledBy p) +
    ((incoming.filter (!·.capital)).map refunded).sum
  Json.mkObj ((if oneStop.isEmpty then [] else [("odvedenoOss", money sentAbroad), ("vracenoOss", money receivedAbroad)]) ++ [("fakturace", money ((billed.map fun b => b.amount.gross + b.foreignTax).sum + (adjusted.map fun c => c.delta.gross + c.foreignTax).sum)),
    ("inkaso", money cashIn), ("uhrazenoDodavatelum", money cashOut), ("odvedeno", money sent),
    ("vraceno", money received), ("tok", money netCash), ("prijmy", money selfIncome), ("vydaje", money selfExpense),
    ("vynosy", money companyRevenue), ("naklady", money companyExpense), ("porizovaciCena", money capital),
    -- MODEL: [vat.annual] do celokorunoveho rozhrani prevadime az rocni soucty. Presny tok zustava v halerich.
    ("proRocniModel", Json.mkObj [("prijmy", toJson (rounded selfIncome)), ("vydaje", toJson (rounded selfExpense)),
      ("vynosy", toJson (rounded companyRevenue)), ("naklady", toJson (rounded companyExpense))])])

def keys := ["rok", "keDni", "obrat2019", "obrat2020", "obrat2021", "obrat2022", "obrat2023", "platceOd", "rozhodnuti", "platceDo", "zruseniBezSnizeni", "identifikovanaOd", "porizeniZboziOd", "zdaneniVEuOd", "ossOd", "ossPrihlaska", "kurzyOss", "vyporadaniOss", "volba", "ctvrtletne", "pokracovani", "minulyObrat",
  "oznameno", "nespolehlivyOd", "vyjimka", "skupina", "pravnickaOsoba", "zalohovyKoeficient", "zauctovani", "prodeje", "nakupy", "opravy", "vyporadani"]

/-- Co po zruseni registrace nepocitame.
-- MODEL: [vat.closing-later] opravy ceny ani preshranicni plneni po zruseni registrace evidence nezna. -/
def closes (a : InputObj) (last : PlainDate) (bills : List Bill) (purchases : List Purchase) (changes : List Adjustment) :
    Except String Unit := do
  let later (ds : List PlainDate) := ds.any (day last < day ·)
  if let some c := changes.find? fun c => later (c.fact :: c.entries.map (·.date)) then
    throw s!"{a.path}.opravy.{c.id}: opravu po zrušení registrace {last} evidence neumí"
  if let some b := bills.find? fun b => b.sale.abroad.isSome && later (b.sale.point :: b.events.map (·.date)) then
    throw s!"{a.path}.prodeje.{b.sale.id}: přeshraniční plnění po zrušení registrace {last} evidence neumí"
  if let some p := purchases.find? fun p => p.assessed.any fun x => later (p.date :: x.day :: x.events.map (·.date)) then
    throw s!"{a.path}.nakupy.{p.id}: přeshraniční plnění po zrušení registrace {last} evidence neumí"

/-- Souhrn snizeni odpoctu. `neuvedeno` jsou nakupy s odpoctem, u kterych vstup nerika, ze z nich neco zbylo. -/
def closingJson (last : PlainDate) (succeeded : Bool) (purchases : List Purchase) (closings : List Closing) : Json :=
  Json.mkObj [("platceDo", toJson (toString last)), ("zMajetku", money (closings.map (·.tax)).sum),
    ("zDluhu", money (closings.map (·.debt)).sum),
    ("neuvedeno", toJson ((purchases.filter fun p => !succeeded && p.used > 0 && !p.capital && p.held.isNone && p.debt == 0).map (·.id)))]

def compute (data : Json) : Except String Json := do
  let single := (data.getObjVal? "doklad").isOk
  let a ← inputObj "$" data (if single then ["rok", "doklad"] else keys)
  let year := (← requiredAmount a "rok").toNat
  if (CzLaw.Zdp.Dpfo.Params.ofYear? year).isNone then throw s!"nepodporované období {year} pro DPH"
  if single then return ← invoice (dayOf year 1 1) (← a.object "doklad" ["polozky", "hotove"])
  let atDate := (← optionalDate a "keDni").getD (dayOf year 12 31)
  if atDate.year.toInt != (year : Int) then throw "$.keDni: očekávám datum ze zvoleného roku"
  if year ≤ 2024 && (a.fields.get? "volba").isSome then throw "$.volba: volbu lze použít až od roku 2025"
  let offers ← a.entries "prodeje" saleKeys
  let remote ← limit a year offers
  -- Hodnota prodeju pro limit zavisi na tom, od kdy jde o platce, a obrat na tom, ktere prodeje limit prekrocily. Do dne, kdy
  -- platcovstvi zacne, je hodnotou cela cena, takze jeho zacatek urci uz prvni pruchod. Druhy ho pouzije pro vsechny prodeje.
  let decided := (← optionalDate a "rozhodnuti").map (·.addDays 1)
  let draft := remote.placed (active ((← optionalDate a "platceOd").orElse fun _ => decided))
  let beyond (placed : List (Remote × Rat × Bool)) (id : String) := placed.any fun (r, _, foreign) => foreign && r.id == id
  let read (placed : List (Remote × Rat × Bool)) (xs : List InputObj) := xs.mapM fun x => do
    let e ← entry x (beyond placed (← requiredText x "id"))
    return (e.source, ← sale e)
  let opening (sales : List Sale) (extra : List PlainDate) : Except String (Nat × List Turn × List Turn × List PlainDate × Status) := do
    let untaxed := sales.filterMap (·.untaxed)
    let first := firstYear year untaxed
    let prior ← history a first year untaxed
    let outside := sales.filterMap (·.outside) ++ extra
    return (first, prior, untaxed, outside, ← register a first year (prior ++ untaxed) (outside := outside))
  let started ← if remote.sales.isEmpty then pure none else do
    let (far, near) ← offers.partitionM fun x => return beyond draft (← requiredText x "id")
    let days ← (far.mapM (requiredDate · "datum"))
    let (_, _, _, _, s) ← opening ((← read draft near).map (·.2)) days
    pure s.start
  let ended ← optionalDate a "platceDo"
  let placed := remote.placed fun d => active (standing started ended d) d
  let sales ← read placed offers
  let (first, prior, untaxed, outside, initial) ← opening (sales.map (·.2)) []
  if !remote.sales.isEmpty && initial.start != started then throw "Evidence neodpovídá doloženému vzniku plátcovství"
  let schedule ← regime a year initial.start
  let entries ← a.entries "nakupy" purchaseKeys
  let offered := (← entries.mapM purchaseOffered).filterMap id
  let acquired ← acquisitionsFrom a year entries
  let received (identified : Option PlainDate) := entries.mapM fun x => do
    return (x, ← incoming initial.start schedule.ended acquired identified offered x)
  -- Postaveni zaklada den porizeni nebo sluzby. Na nem zavisi, zda drivejsi doklad uspisi priznani zbozi.
  let who ← identification a initial.start schedule.ended
    ((← received none).filterMap (match ·.2 with | .recipient x => x.status | _ => none) ++ sales.filterMap (·.2.status))
  let bought ← received who.start
  let own := sales.filterMap (·.2.offered)
  let bills ← sales.mapM fun (x, s) =>
    let settled := s.reverse.map fun (r : Reverse) => r.settle (active (who.on s.point) s.point) own s.paper.key
    { s with reverse := settled }.bill x who
  let purchases ← bought.mapM fun (x, source) => match source with
    | .recipient service => servicePurchase schedule who x service
    | .supplier transfer => do domesticPurchase schedule (who.on (← requiredDate x "datum")) atDate x transfer
  let changes ← corrections schedule who a bills purchases
  if let some last := schedule.ended then closes a last bills purchases changes
  let unpaid := (← (sales.zip bills).mapM fun ((x, _), b) => badDebt schedule who x b changes).filterMap id
  yearlyClaims unpaid
  let named := bills.map (·.sale.id) ++ purchases.map (·.id)
  uniqueIds a.path (named ++ changes.map (·.id))
  let dates ← a.object "zauctovani" named
  let booked ← dates.fields.toList.mapM fun (id, _) => do return (id, ← requiredDate dates id)
  let turns := prior ++ bills.filterMap (·.turn) ++ changes.filterMap (·.turn)
  let ending ← register a first year turns (outside := outside)
  -- Opravit lze i dodani zbozi do ciziny, ktere neplatce nedani, ale do obratu pocita.
  if ending.start != initial.start then
    throw (s!"{a.path}.opravy: oprava ceny mění den, od kterého jde o plátce. Slevu zapište přímo do původního prodeje, " ++
      "zvýšení ceny jako samostatný prodej")
  -- MODEL: [vat.closing-return] navrat do platcovstvi v temze roce po zruseni registrace nepocitame (§ 6 odst. 1, 2 a 4).
  if schedule.ended.any fun last => ending.turnover.lowerCrossing.isSome && turns.any fun t => day last < day t.date && included t then
    throw s!"{a.path}.platceDo: obrat roku přesáhl limit a po zrušení registrace přibyla další plnění. Nové plátcovství evidence nespočítá"
  let today ← register a first year (turns.filter (day ·.date ≤ day atDate)) atDate.month.val.toNat
    (outside := outside.filter (day · ≤ day atDate))
  let mut past := []
  for y in [first:min year 2025] do
    if untaxed.any (·.date.year.toInt == (y : Int)) then
      let previous ← register a first y turns (outside := outside)
      past := (s!"registrace{y}", statusJson previous (dayOf y 12 31)) :: past
  let complete := year > first || (a.fields.get? s!"obrat{first - 1}").isSome
  let movements ← transfers a
  let records := bills.flatMap (·.entries) ++ purchases.flatMap (·.entries) ++ changes.flatMap (·.entries) ++
    unpaid.flatMap (·.records)
  let taxed := (records.filter (fun r => !r.input && r.scope.selfAssessed)).map (·.date)
  let identified := identifiedPeriods year who.payer taxed
  let regular := periods schedule ending.start
  assigned year (identified ++ regular) movements
  let k ← reduction a year who records purchases
  let aligned := (purchases.map (·.alignment k.final)).sum
  let overdue := (← purchases.mapM fun p => p.overdue schedule k (p.discounts changes)).filterMap id
  for x in overdue do
    if x.touched then
      if changes.any fun c => c.original == x.id && (c.error || c.delta.gross > 0) then
        throw s!"$.nakupy.{x.id}: opravu odpočtu z neuhrazeného nákupu s opravou chyby nebo zvýšením ceny nepočítáme"
      if purchases.any fun p => p.id == x.id && (p.aligns || !p.levelled.isEmpty || (p.revised != 0 && p.claimed.any (· < (year : Int))) ||
          (p.adjusted year k).any (·.tax != 0)) then
        throw s!"$.nakupy.{x.id}: opravu odpočtu z neuhrazeného nákupu spolu se změnou jeho použití nepočítáme"
  let records := records ++ overdue.flatMap (·.records)
  let settles := records.any (fun r => r.reduced && r.date.year.toInt == year) || purchases.any (·.aligns)
  let proper := records.filter (·.source != "chyba")
  let undone := { ← reduction a year who proper purchases with advance := k.advance }
  let final := settled regular k aligned records
  let cut (p : Period) : Cut := if !settles then {} else if regular.getLast?.all (·.start != p.start) then { advance := k.advance }
    else { advance := k.advance, settlement := some (k.final, final)
           before := settled regular undone ((purchases.map (·.alignment undone.final)).sum) proper }
  let upkeep (k : Reduction) := (purchases.filterMap (·.adjusted year k)).filter (·.tax != 0)
  for x in upkeep k do
    if purchases.any (fun p => p.id == x.id && p.asset.any (!·.complete)) then
      throw s!"$.nakupy.{x.id}.uplatneni: úpravu odpočtu spočítáme až z celého uplatněného odpočtu"
    if changes.any (·.original == x.id) then
      throw s!"$.nakupy.{x.id}: úpravu odpočtu z majetku s opravou ceny nepočítáme"
  let cut (p : Period) : Cut :=
    let inside (xs : List Adjusted) := xs.filter (p.contains ·.date)
    { cut p with adjusted := inside (upkeep k), adjustedBefore := rounded ((inside (upkeep undone)).map (·.tax)).sum }
  let closings := purchases.filterMap fun p =>
    let own := overdue.find? (·.id == p.id)
    let fresh := schedule.ended.any fun last => CzLaw.Dph.Majetek.owed (containing p.date (p.date.year.toInt == (year : Int) && quarterlyAt schedule p.date)) last
    p.closing schedule k ((own.map (·.final)).getD 0) (if fresh then (own.map (·.debt)).getD 0 else 0)
  for x in closings do
    if x.tax != 0 && purchases.any (fun p => p.id == x.id && p.asset.any (!·.complete)) then
      throw s!"$.nakupy.{x.id}.uplatneni: snížení odpočtu při zrušení registrace spočítáme až z celého uplatněného odpočtu"
    if changes.any (·.original == x.id) then
      throw s!"$.nakupy.{x.id}: snížení odpočtu při zrušení registrace u nákupu s opravou ceny nepočítáme"
  if !closings.isEmpty && undone.final != k.final then
    throw s!"{a.path}.opravy: oprava chyby mění koeficient roku, ve kterém registrace skončila, a takové přiznání nepočítáme"
  let records := records ++ closings.flatMap fun x => (schedule.ended.toList.flatMap fun last =>
    x.records last (((purchases.find? (·.id == x.id)).map (·.rate)).getD 0))
  let undated := (purchases.filter fun p => p.undated schedule (p.discounts changes)).map (·.id)
  let moved (f : Rat → Rat) := ((overdue.flatMap (·.records)).map fun e =>
    f (if e.reduced then cents (e.amount.tax * k.final / 100) else e.amount.tax)).sum
  let returns := identified.map (returnJson records movements · true) ++
    regular.map fun p => returnJson records movements p (cut := cut p)
  let summary := reports schedule who records
  let legal ← if given a "pravnickaOsoba" then some <$> flag a "pravnickaOsoba" else pure none
  let control ← statements schedule legal who bills purchases changes records
  let foreign := foreignSales bills changes
  let oss ← oneStop a year who foreign
  for (x, b) in (sales.map (·.1)).zip bills do
    if b.sale.abroad.any (fun x => x.selected && x.destination.isNone) && active oss.start b.sale.point then
      throw s!"{x.path}.stat: s registrací v OSS doplňte stat a zahranicniSazba"
  let extra (key : String) (value : Option Json) (j : Json) := value.elim j (j.setObjVal! key)
  return Json.mkObj (past ++ who.json ++ [
    ("rok", toJson year), ("registrace", statusJson today atDate complete schedule.ended),
    ("konecRoku", statusJson ending (dayOf year 12 31) (ended := schedule.ended)),
    ("pausalMoznyDleDph", toJson (year ≥ 2021 && flatAllowed ending year)),
    ("prodeje", toJson (bills.map fun b => b.json |> extra "nedobytnost" ((unpaid.find? (·.id == b.sale.id)).map (·.details)))),
    ("nakupy", toJson (purchases.map fun p =>
      p.report year k |> extra "neuhrazeno" ((overdue.find? (·.id == p.id)).map (·.details))
        |> extra "zruseni" ((closings.find? (·.id == p.id)).map (·.details)))),
    ("opravy", toJson (changes.map (·.details))), ("priznani", toJson returns),
    ("penize", flow year k ending.start bills purchases changes movements booked (closings.map fun x => x.tax + x.debt).sum oss.payments)] ++
    abroadJson year remote placed oss foreign ++ oss.json year foreign ++
    (schedule.ended.toList.map fun last => ("zruseniRegistrace", closingJson last schedule.succeeded purchases closings)) ++
    (if undated.isEmpty && overdue.all (·.records.isEmpty) then [] else [("neuhrazeneNakupy", Json.mkObj [
      ("snizeni", money (moved fun x => max 0 (-x))), ("zvyseni", money (moved (max 0))), ("bezSplatnosti", toJson undated)])]) ++
    (if !settles && k.exempt == 0 && !given a "zalohovyKoeficient" then [] else [("kraceni", Json.mkObj [
      ("zalohovyKoeficient", if settles || given a "zalohovyKoeficient" then toJson k.advance else .null),
      ("vyporadaciKoeficient", toJson k.final), ("sNarokem", money k.credit), ("bezNaroku", money k.exempt),
      ("vyporadani", if settles then toJson final else .null)])]) ++
    (if summary.isEmpty then [] else [("souhrnnaHlaseni", toJson summary)]) ++
    (if control.isEmpty then [] else [("kontrolniHlaseni", toJson control)]))

def command (data : Json) : Except String String := do return (← compute data).compress

end CzTax.Vat

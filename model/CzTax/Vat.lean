import CzTax.Vat.Statement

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
    (changes : List Adjustment) (payments : List Transfer) (booked : List (String × PlainDate)) : Json :=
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
  -- MODEL: [vat.adjustment-cost] uprava odpoctu z majetku i vyrovnani u zbozi meni naklady nebo vydaje roku, za ktery patri. Porizovaci cenu nemeni.
  let changed := (purchases.filterMap fun p => (p.adjusted year k).map (·.tax)).sum +
    (purchases.map (·.levelling year k)).sum
  let corrected (ps : List Purchase) := (ps.map (·.correction k)).sum
  -- Tuzemsky doklad se plati najednou, a jeho vydaj proto obsahuje i dan bez odpoctu. Kde dan priznava
  -- prijemce, jsou vydajem skutecne zaplacene koruny a samostatne vyporadana dan.
  let spent (p : Purchase) := if p.assessed.isSome then paid p + own (p.dues ++ kept p)
    else if p.payments.any (during ·.1) then cost p else 0
  let refunded (c : Adjustment) := (if c.received.any during then c.expense k - (c.due.map (·.2)).getD 0 else 0) + own c.due.toList
  let goods := purchases.filter (fun p => during ((booked.lookup p.id).getD p.date))
  let cashIn := (((bills.flatMap (·.sale.payments)).filter (during ·.date)).map (·.paid)).sum +
    ((outgoing.filter (·.received.any during)).map (·.cash)).sum
  let cashOut := (purchases.map paid).sum + ((incoming.filter (·.received.any during)).map (·.cash)).sum
  let taxPayments := payments.filter (during ·.date)
  let sent := (taxPayments.map (·.paid)).sum
  let received := (taxPayments.map (·.refund)).sum
  let netCash := cashIn - cashOut - sent + received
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
  Json.mkObj [("fakturace", money ((billed.map (·.amount.gross)).sum + (adjusted.map (·.delta.gross)).sum)),
    ("inkaso", money cashIn), ("uhrazenoDodavatelum", money cashOut), ("odvedeno", money sent),
    ("vraceno", money received), ("tok", money netCash), ("prijmy", money selfIncome), ("vydaje", money selfExpense),
    ("vynosy", money companyRevenue), ("naklady", money companyExpense), ("porizovaciCena", money capital),
    -- MODEL: [vat.annual] do celokorunoveho rozhrani prevadime az rocni soucty. Presny tok zustava v halerich.
    ("proRocniModel", Json.mkObj [("prijmy", toJson (rounded selfIncome)), ("vydaje", toJson (rounded selfExpense)),
      ("vynosy", toJson (rounded companyRevenue)), ("naklady", toJson (rounded companyExpense))])]

def keys := ["rok", "keDni", "obrat2019", "obrat2020", "obrat2021", "obrat2022", "obrat2023", "platceOd", "rozhodnuti", "identifikovanaOd", "volba", "ctvrtletne", "pokracovani", "minulyObrat",
  "oznameno", "nespolehlivyOd", "vyjimka", "skupina", "pravnickaOsoba", "zalohovyKoeficient", "zauctovani", "prodeje", "nakupy", "opravy", "vyporadani"]

def compute (data : Json) : Except String Json := do
  let single := (data.getObjVal? "doklad").isOk
  let a ← inputObj "$" data (if single then ["rok", "doklad"] else keys)
  let year := (← requiredAmount a "rok").toNat
  if (CzLaw.Zdp.Dpfo.Params.ofYear? year).isNone then throw s!"nepodporované období {year} pro DPH"
  if single then return ← invoice (dayOf year 1 1) (← a.object "doklad" ["polozky", "hotove"])
  let atDate := (← optionalDate a "keDni").getD (dayOf year 12 31)
  if atDate.year.toInt != (year : Int) then throw "$.keDni: očekávám datum ze zvoleného roku"
  if year ≤ 2024 && (a.fields.get? "volba").isSome then throw "$.volba: volbu lze použít až od roku 2025"
  let sales ← (← a.entries "prodeje" saleKeys).mapM fun x => do return (x, ← sale x)
  let untaxed := sales.filterMap (·.2.untaxed)
  let first := firstYear year untaxed
  let prior ← history a first year untaxed
  let outside := sales.filterMap (·.2.outside)
  let initial ← register a first year (prior ++ untaxed) (outside := outside)
  let schedule ← regime a year initial.start
  let entries ← a.entries "nakupy" purchaseKeys
  let offered := (← entries.mapM purchaseOffered).filterMap id
  let bought ← entries.mapM fun x => do return (x, ← incoming initial.start offered x)
  let who ← identification a initial.start
    (bought.filterMap (match ·.2 with | .recipient x => x.status | _ => none) ++ sales.filterMap (·.2.status))
  let own := sales.filterMap (·.2.offered)
  let bills ← sales.mapM fun (x, s) =>
    let settled := s.reverse.map fun (r : Reverse) => r.settle (active who.payer s.point) own s.paper.key
    { s with reverse := settled }.bill x who
  let purchases ← bought.mapM fun (x, source) => match source with
    | .recipient service => servicePurchase schedule who x service
    | .supplier transfer => domesticPurchase schedule who.payer atDate x transfer
  let changes ← corrections schedule who a bills purchases
  let named := bills.map (·.sale.id) ++ purchases.map (·.id)
  uniqueIds a.path (named ++ changes.map (·.id))
  let dates ← a.object "zauctovani" named
  let booked ← dates.fields.toList.mapM fun (id, _) => do return (id, ← requiredDate dates id)
  let turns := prior ++ bills.filterMap (·.turn) ++ changes.filterMap (·.turn)
  let ending ← register a first year turns (outside := outside)
  if ending.start != initial.start then throw "Evidence neodpovídá doloženému vzniku plátcovství"
  let today ← register a first year (turns.filter (day ·.date ≤ day atDate)) atDate.month.val.toNat
    (outside := outside.filter (day · ≤ day atDate))
  let mut past := []
  for y in [first:min year 2025] do
    if untaxed.any (·.date.year.toInt == (y : Int)) then
      let previous ← register a first y turns (outside := outside)
      past := (s!"registrace{y}", statusJson previous (dayOf y 12 31)) :: past
  let complete := year > first || (a.fields.get? s!"obrat{first - 1}").isSome
  let movements ← transfers a
  let records := bills.flatMap (·.entries) ++ purchases.flatMap (·.entries) ++ changes.flatMap (·.entries)
  let taxed := (records.filter (fun r => !r.input && r.scope.selfAssessed)).map (·.date)
  let identified := identifiedPeriods year who.payer taxed
  let regular := periods schedule ending.start
  assigned year (identified ++ regular) movements
  let k ← reduction a year who records purchases
  let aligned := (purchases.map (·.alignment k.final)).sum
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
  let returns := identified.map (returnJson records movements · true) ++
    regular.map fun p => returnJson records movements p (cut := cut p)
  let summary := reports schedule who records
  let legal ← if given a "pravnickaOsoba" then some <$> flag a "pravnickaOsoba" else pure none
  let control ← statements schedule legal who bills purchases changes records
  return Json.mkObj (past ++ who.json ++ [
    ("rok", toJson year), ("registrace", statusJson today atDate complete),
    ("konecRoku", statusJson ending (dayOf year 12 31)),
    ("pausalMoznyDleDph", toJson (year ≥ 2021 && flatAllowed ending year)),
    ("prodeje", toJson (bills.map Bill.json)), ("nakupy", toJson (purchases.map (·.report year k))),
    ("opravy", toJson (changes.map (·.details))), ("priznani", toJson returns),
    ("penize", flow year k ending.start bills purchases changes movements booked)] ++
    (if !settles && k.exempt == 0 && !given a "zalohovyKoeficient" then [] else [("kraceni", Json.mkObj [
      ("zalohovyKoeficient", if settles || given a "zalohovyKoeficient" then toJson k.advance else .null),
      ("vyporadaciKoeficient", toJson k.final), ("sNarokem", money k.credit), ("bezNaroku", money k.exempt),
      ("vyporadani", if settles then toJson final else .null)])]) ++
    (if summary.isEmpty then [] else [("souhrnnaHlaseni", toJson summary)]) ++
    (if control.isEmpty then [] else [("kontrolniHlaseni", toJson control)]))

def command (data : Json) : Except String String := do return (← compute data).compress

end CzTax.Vat

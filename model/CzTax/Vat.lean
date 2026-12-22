import CzTax.Vat.Returns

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

def flow (year : Int) (start : Option PlainDate) (bills : List Bill) (purchases : List Purchase)
    (changes : List Adjustment) (payments : List Transfer) (booked : List (String × PlainDate)) : Json :=
  let during (d : PlainDate) := d.year.toInt == year
  let outgoing := changes.filter (fun c => !c.input)
  let incoming := changes.filter (·.input)
  let paid := purchases.filter (fun p => p.paid.any during)
  let costs (p : Purchase) := p.amount.gross - p.entitlement
  -- MODEL: [vat.own-tax] dan z prijate sluzby bez odpoctu je v danove evidenci vydajem az dnem prvniho vyporadani
  -- jejiho priznani. V ucetnictvi je soucasti nakladu nebo porizovaci ceny. Rozdil celych korun priznani neresime.
  let settled (p : Purchase) := (p.filing.bind fun f =>
    (payments.filter (f.contains ·.period)).foldl (fun acc t => firstDate acc (some t.date)) none).any during
  let expense (c : Adjustment) := if c.deductible then c.delta.base else c.delta.gross
  let goods := purchases.filter (fun p => during ((booked.lookup p.id).getD p.date))
  let cashIn := (((bills.flatMap (·.sale.payments)).filter (during ·.date)).map (·.paid)).sum +
    ((outgoing.filter (·.received.any during)).map (·.delta.gross)).sum
  let cashOut := (paid.map (·.price)).sum + ((incoming.filter (·.received.any during)).map (·.delta.gross)).sum
  let taxPayments := payments.filter (during ·.date)
  let sent := (taxPayments.map (·.paid)).sum
  let received := (taxPayments.map (·.refund)).sum
  let netCash := cashIn - cashOut - sent + received
  let billed := bills.filter (fun b => during (b.sale.invoice.getD b.sale.point))
  let supplied := bills.filter (fun b => during ((booked.lookup b.sale.id).getD b.sale.point))
  let adjusted := outgoing.filter (during ·.fact)
  let companyRevenue := (supplied.map (·.amount.base)).sum + (adjusted.map (·.delta.base)).sum
  let companyExpense := ((goods.filter (!·.capital)).map costs).sum +
    ((incoming.filter (fun c => !c.capital && during c.fact)).map expense).sum
  let capital := ((goods.filter (·.capital)).map costs).sum +
    ((incoming.filter (fun c => c.capital && during c.fact)).map expense).sum
  let selfIncome := (bills.map (receivedNet year start)).sum +
    ((outgoing.filter (·.received.any during)).map (·.delta.base)).sum
  let selfExpense := ((paid.filter (!·.capital)).map fun p => costs p - p.ownTax).sum +
    ((purchases.filter fun p => !p.capital && settled p).map (·.ownTax)).sum +
    ((incoming.filter (fun c => !c.capital && c.received.any during)).map expense).sum
  Json.mkObj [("fakturace", money ((billed.map (·.amount.gross)).sum + (adjusted.map (·.delta.gross)).sum)),
    ("inkaso", money cashIn), ("uhrazenoDodavatelum", money cashOut), ("odvedeno", money sent),
    ("vraceno", money received), ("tok", money netCash), ("prijmy", money selfIncome), ("vydaje", money selfExpense),
    ("vynosy", money companyRevenue), ("naklady", money companyExpense), ("porizovaciCena", money capital),
    -- MODEL: [vat.annual] do celokorunoveho rozhrani prevadime az rocni soucty. Presny tok zustava v halerich.
    ("proRocniModel", Json.mkObj [("prijmy", toJson (rounded selfIncome)), ("vydaje", toJson (rounded selfExpense)),
      ("vynosy", toJson (rounded companyRevenue)), ("naklady", toJson (rounded companyExpense))])]

def keys := ["rok", "keDni", "obrat2019", "obrat2020", "obrat2021", "obrat2022", "obrat2023", "platceOd", "rozhodnuti", "identifikovanaOd", "volba", "ctvrtletne", "pokracovani", "minulyObrat",
  "oznameno", "nespolehlivyOd", "vyjimka", "skupina", "zauctovani", "prodeje", "nakupy", "opravy", "vyporadani"]

def compute (data : Json) : Except String Json := do
  let single := (data.getObjVal? "doklad").isOk
  let a ← inputObj "$" data (if single then ["rok", "doklad"] else keys)
  let year := (← requiredAmount a "rok").toNat
  if (CzLaw.Zdp.Dpfo.Params.ofYear? year).isNone then throw s!"nepodporované období {year} pro DPH"
  if single then return ← invoice (dayOf year 1 1) (← a.object "doklad" ["polozky", "hotove"])
  let atDate := (← optionalDate a "keDni").getD (dayOf year 12 31)
  if atDate.year.toInt != (year : Int) then throw "$.keDni: očekávám datum ze zvoleného roku"
  if year ≤ 2024 && (a.fields.get? "volba").isSome then throw "$.volba: volbu lze použít až od roku 2025"
  let sales ← (← a.entries "prodeje" saleKeys).mapM sale
  -- Az do dne prekroceni vcetne neni rozdil mezi uplatou neplatce a obratem.
  let untaxed := sales.map (fun s => (s.bill none).turn)
  let first := firstYear year untaxed
  let prior ← history a first year untaxed
  let initial ← register a first year (prior ++ untaxed)
  let bills := sales.map (·.bill initial.start)
  let schedule ← regime a year initial.start
  let received ← (← a.entries "nakupy" purchaseKeys).mapM fun x => do return (x, ← received x)
  let who ← identification a initial.start (received.filterMap (·.2))
  let purchases ← received.mapM fun (x, service) => purchase schedule who atDate x service
  let changes ← corrections schedule a (references bills purchases)
  uniqueIds a.path (sales.map (·.id) ++ purchases.map (·.id) ++ changes.map (·.id))
  let dates ← a.object "zauctovani" (sales.map (·.id) ++ purchases.map (·.id))
  let booked ← dates.fields.toList.mapM fun (id, _) => do return (id, ← requiredDate dates id)
  let turns := prior ++ bills.map (·.turn) ++ changes.filterMap (·.turn)
  let final ← register a first year turns
  if final.start != initial.start then throw "Evidence neodpovídá doloženému vzniku plátcovství"
  let today ← register a first year (turns.filter (day ·.date ≤ day atDate)) atDate.month.val.toNat
  let mut past := []
  for y in [first:min year 2025] do
    if untaxed.any (·.date.year.toInt == (y : Int)) then
      let previous ← register a first y turns
      past := (s!"registrace{y}", statusJson previous (dayOf y 12 31)) :: past
  let complete := year > first || (a.fields.get? s!"obrat{first - 1}").isSome
  let movements ← transfers a
  let records := bills.flatMap (·.entries) ++ purchases.flatMap (·.entries) ++ changes.flatMap (·.entries)
  let taxed := (records.filter (fun r => !r.input && r.supplier != .domestic)).map (·.date)
  let returns := (identifiedPeriods year who.payer taxed).map (returnJson records movements · true) ++
    (periods schedule final.start).map (returnJson records movements)
  return Json.mkObj (past ++ who.json ++ [
    ("rok", toJson year), ("registrace", statusJson today atDate complete),
    ("konecRoku", statusJson final (dayOf year 12 31)),
    ("pausalMoznyDleDph", toJson (year ≥ 2021 && flatAllowed final year)),
    ("prodeje", toJson (bills.map Bill.json)), ("nakupy", toJson (purchases.map (·.details))),
    ("opravy", toJson (changes.map (·.details))), ("priznani", toJson returns),
    ("penize", flow year final.start bills purchases changes movements booked)])

def command (data : Json) : Except String String := do return (← compute data).compress

end CzTax.Vat

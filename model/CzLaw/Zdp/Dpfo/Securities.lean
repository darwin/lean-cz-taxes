import Std.Time.Date
import CzLaw.Zdp.Dpfo.Model

namespace CzLaw.Zdp.Dpfo

open Std.Time

/-- § 4 odst. 1 pism. t) a u), § 10 odst. 5: soukroma akcie a prirazena nabyvaci cena a vydaje. -/
structure ShareSale where
  acquired : PlainDate
  transferred : PlainDate
  proceeds : Rat
  purchase : Rat
  expenses : Rat
  marketValue2024 : Option Rat := none
  deriving Repr

/-- § 4 odst. 1 pism. u) a § 605 odst. 2: posledni den pred splnenim delky drzby. -/
def holdingAnniversary (acquired : Std.Time.PlainDate) := acquired.addYearsClip 3

/-- § 4 odst. 1 pism. u) ZDP a § 605 odst. 2 obcanskeho zakoniku: musi uplynout vice nez tri roky. -/
-- MODEL: [shares.private] primo koupene soukrome akcie mimo obchodni majetek, bez dedictvi, premen a zamestnaneckych opci.
def ShareSale.longHeld (s : ShareSale) : Bool := (holdingAnniversary s.acquired).toEpochDay.val < s.transferred.toEpochDay.val

/-- § 4 odst. 1 pism. t) a u), § 10 odst. 5 a 9: hodnotovy test bere vsechny trzby.
U dlouhodobe drzenych akcii lze za rok 2025 zvolit oceneni podle § 10 odst. 9. -/
def shareSalesGroup (p : Params) (sales : List ShareSale) : HoldingGroup :=
  let short := sales.filter (!·.longHeld)
  let held := sales.filter (·.longHeld)
  let cost (s : ShareSale) :=
    (if p.period == .tax2025 then s.marketValue2024.getD s.purchase else s.purchase) + s.expenses
  { ordinary := { annualTotal := some (sales.map (·.proceeds)).sum, proceeds := (short.map (·.proceeds)).sum,
                  cost := (short.map fun s => s.purchase + s.expenses).sum },
    heldProceeds := (held.map (·.proceeds)).sum, heldCost := (held.map cost).sum }

/-- § 4 odst. 1 pism. t) a u): prevody akcii po osvobozeni za rok 2026. -/
def shareTransfers (sales : List ShareSale) : Transfers := (shareSalesGroup p2026 sales).ordinary

/-- § 10 odst. 1 pism. c), odst. 4 a 6: soukromy podil mimo cenne papiry, cena celeho
prevodu a cast prijata za posuzovane obdobi. -/
structure InterestSale where
  acquired : PlainDate
  transferred : PlainDate
  price : Rat
  received : Rat
  purchase : Rat
  valuation : Option Rat := none
  deriving Repr

/-- § 4 odst. 1 pism. q) a § 605 odst. 2 obcanskeho zakoniku: az po patem vyroci. -/
-- MODEL: [interests.private] prime nabyti, bez obchodniho majetku, premen, dedeni a dodatecnych vkladu.
def InterestSale.longHeld (s : InterestSale) : Bool :=
  (s.acquired.addYearsClip 5).toEpochDay.val < s.transferred.toEpochDay.val

/-- § 10 odst. 4, 5, 6 a 9: do stropu patri letosni splatka, vydaj vychazi z ceny celeho podilu. -/
-- MODEL: [interests.instalment] u dlouhodobeho prevodu podle klice KDP prisuzujeme letosni splatce
-- pomernou cast ceny. U kratkodobeho prevodu prijimame jen jednorazovou uhradu.
def interestSalesGroup (p : Params) (sales : List InterestSale) : HoldingGroup :=
  let short := sales.filter (!·.longHeld)
  let held := sales.filter (·.longHeld)
  let expense (s : InterestSale) :=
    (if p.period == .tax2025 then s.valuation.getD s.purchase else s.purchase) * s.received / s.price
  { ordinary := { annualTotal := some (sales.map (·.received)).sum, proceeds := (short.map (·.received)).sum,
                  cost := (short.map (·.purchase)).sum },
    heldProceeds := (held.map (·.received)).sum, heldCost := (held.map expense).sum }

attribute [law_rule] InterestSale.longHeld interestSalesGroup ShareSale.longHeld shareSalesGroup shareTransfers

end CzLaw.Zdp.Dpfo

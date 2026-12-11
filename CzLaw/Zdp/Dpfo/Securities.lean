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

attribute [law_rule] ShareSale.longHeld shareSalesGroup shareTransfers

end CzLaw.Zdp.Dpfo

import Std.Time.Date
import CzLaw.DanovyRad.Deadlines.Model
import CzLaw.Zdp.Dpfo.Taxpayer

namespace CzLaw.Zdp.Dpfo

open Std.Time DanovyRad.Deadlines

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
-- pomernou cast ceny (doc/otazky.md, otazka 41). U kratkodobeho prevodu prijimame jen jednorazovou uhradu.
def interestSalesGroup (p : Params) (sales : List InterestSale) : HoldingGroup :=
  let short := sales.filter (!·.longHeld)
  let held := sales.filter (·.longHeld)
  let expense (s : InterestSale) :=
    (if p.period == .tax2025 then s.valuation.getD s.purchase else s.purchase) * s.received / s.price
  { ordinary := { annualTotal := some (sales.map (·.received)).sum, proceeds := (short.map (·.received)).sum,
                  cost := (short.map (·.purchase)).sum },
    heldProceeds := (held.map (·.received)).sum, heldCost := (held.map expense).sum }

/-- § 4 odst. 1 pism. q) a u) a § 605 odst. 2 obcanskeho zakoniku: v den tretiho vyroci nabyti akcii a pateho vyroci
nabyti podilu doba jeste nepresahla, nasledujici den uz ano. -/
theorem holding_periods :
    let days := [dayOf 2026 3 10, dayOf 2026 3 11]
    days.map (fun sold => ShareSale.longHeld ⟨dayOf 2023 3 10, sold, 0, 0, 0, none⟩) = [false, true] ∧
    days.map (fun sold => InterestSale.longHeld ⟨dayOf 2021 3 10, sold, 1, 1, 0, none⟩) = [false, true] := by decide +kernel

/-- § 4 odst. 1 pism. t) a u), § 10 odst. 5 a 9: do uhrnu pro hodnotovy test patri oba prodeje. U akcie prodane po
casovem testu je za rok 2025 vydajem trzni hodnota ke konci roku 2024 misto nabyvaci ceny, u kratce drzene ne. -/
theorem share_sales_example :
    let group (year : Int) (p : Params) :=
      let g := shareSalesGroup p [⟨dayOf 2019 6 1, dayOf year 6 1, 300000, 100000, 1000, some 150000⟩,
        ⟨dayOf (year - 1) 6 1, dayOf year 6 1, 50000, 40000, 500, some 60000⟩]
      ([g.ordinary.annualTotal.getD 0, g.ordinary.proceeds, g.ordinary.cost], [g.heldProceeds, g.heldCost])
    [group 2025 p2025, group 2026 p2026] =
      [([350000, 50000, 40500], [300000, 151000]), ([350000, 50000, 40500], [300000, 101000])] := by decide +kernel

/-- § 10 odst. 6 a 9: letosni splatka 400 000 Kc z ceny 1 000 000 Kc nese dve petiny vydaju. Za rok 2025 lze vyjit z trzni
hodnoty podilu. -/
theorem interest_sales_example :
    let group (year : Int) (p : Params) :=
      let g := interestSalesGroup p [⟨dayOf 2015 6 1, dayOf year 6 1, 1000000, 400000, 500000, some 800000⟩,
        ⟨dayOf (year - 1) 6 1, dayOf year 6 1, 90000, 90000, 70000, some 80000⟩]
      ([g.ordinary.annualTotal.getD 0, g.ordinary.proceeds, g.ordinary.cost], [g.heldProceeds, g.heldCost])
    [group 2025 p2025, group 2026 p2026] =
      [([490000, 90000, 70000], [400000, 320000]), ([490000, 90000, 70000], [400000, 200000])] := by decide +kernel

attribute [law_rule] InterestSale.longHeld interestSalesGroup holdingAnniversary ShareSale.longHeld shareSalesGroup

end CzLaw.Zdp.Dpfo

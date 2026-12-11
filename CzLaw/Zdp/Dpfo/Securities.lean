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
  deriving Repr

/-- § 4 odst. 1 pism. u) ZDP a § 605 odst. 2 obcanskeho zakoniku: musi uplynout vice nez tri roky. -/
-- MODEL: primo koupene soukrome akcie mimo obchodni majetek, bez dedictvi, premen a zamestnaneckych opci.
def ShareSale.longHeld (s : ShareSale) : Bool := (s.acquired.addYearsClip 3).toEpochDay.val < s.transferred.toEpochDay.val

/-- § 4 odst. 1 pism. t) a u): hodnotovy test bere vsechny trzby, do zisku jen kratkodobe prevody. -/
def shareTransfers (sales : List ShareSale) : Transfers :=
  let short := sales.filter (!·.longHeld)
  { annualTotal := some (sales.map (·.proceeds)).sum, proceeds := (short.map (·.proceeds)).sum,
    cost := (short.map fun s => s.purchase + s.expenses).sum }

attribute [law_rule] ShareSale.longHeld shareTransfers

end CzLaw.Zdp.Dpfo

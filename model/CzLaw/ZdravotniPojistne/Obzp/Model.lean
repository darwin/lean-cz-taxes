import CzLaw.ZdravotniPojistne.Osvc.Model

namespace CzLaw.ZdravotniPojistne.Obzp

open Zdp.Dpfo

/-- § 5 pism. c) zakona c. 48/1997 Sb.: staci jediny den jineho pojistneho statusu v mesici. -/
def liable (resident employee selfEmployed state : Bool) : Bool :=
  resident && !employee && !selfEmployed && !state

/-- § 2 a § 3b zakona c. 592/1992 Sb.: mesicni pojistne z minimalni mzdy daneho roku. -/
def monthlyPremium (p : Params) (resident employee selfEmployed state : Bool) : Int :=
  if liable resident employee selfEmployed state then (percent Osvc.ratePct p.minimumWage).ceil else 0

attribute [law_rule] liable monthlyPremium

end CzLaw.ZdravotniPojistne.Obzp

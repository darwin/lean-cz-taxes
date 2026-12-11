import CzLaw.ZdravotniPojistne.Osvc.Model

namespace CzLaw.ZdravotniPojistne.Zamestnanec

/-- § 9 odst. 2 zakona c. 48/1997 Sb.: zamestnanec hradi jednu tretinu. -/
def shares : Int := 3

/-- § 2 a § 3 zakona c. 592/1992 Sb., § 9 odst. 2 zakona c. 48/1997 Sb.
-- MODEL: [salary.health] zamestnanec hradi svou tretinu zaokrouhlenou nahoru, firma zbytek celkoveho pojistneho.
Hruba mzda za plny mesic dosahuje minima. -/
def month (gross : Int) : Int × Int :=
  let all := (percent Osvc.ratePct (pos gross)).ceil
  let employee := ((all : Rat) / shares).ceil
  (all - employee, employee)

attribute [law_rule] shares month

end CzLaw.ZdravotniPojistne.Zamestnanec

import CzLaw.ZdravotniPojistne.Osvc.Rate
import CzLaw.Zdp.Dpfo.Params

namespace CzLaw.ZdravotniPojistne.Obzp

open Zdp.Dpfo

/-- § 5 pism. c) zakona c. 48/1997 Sb.: staci jediny den jineho pojistneho statusu v mesici. -/
def liable (resident employee selfEmployed state : Bool) : Bool :=
  resident && !employee && !selfEmployed && !state

/-- § 2 a § 3b zakona c. 592/1992 Sb.: mesicni pojistne z minimalni mzdy daneho roku. -/
def monthlyPremium (p : Params) (resident employee selfEmployed state : Bool) : Int :=
  if liable resident employee selfEmployed state then (percent Osvc.ratePct p.minimumWage).ceil else 0

attribute [law_rule] liable monthlyPremium

/-- Pojistne plati jen osoba s pobytem, za kterou v mesici neplati zamestnavatel ani stat a ktera nepodnika. -/
theorem liable_iff (resident employee selfEmployed state : Bool) :
    liable resident employee selfEmployed state = true ↔
      resident = true ∧ employee = false ∧ selfEmployed = false ∧ state = false := by
  cases resident <;> cases employee <;> cases selfEmployed <;> cases state <;> decide

/-- Mesicni pojistne v letech 2020 az 2026. Kdo platit nema, neplati nic. -/
theorem monthly_premiums :
    [p2020, p2021, p2022, p2023, p2024, p2025, p2026].map (monthlyPremium · true false false false) =
      [1971, 2052, 2187, 2336, 2552, 2808, 3024] ∧ monthlyPremium p2026 true false false true = 0 := by decide +kernel

end CzLaw.ZdravotniPojistne.Obzp

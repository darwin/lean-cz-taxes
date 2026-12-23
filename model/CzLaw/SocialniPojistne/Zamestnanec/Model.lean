import CzLaw.SocialniPojistne.Osvc.Model

namespace CzLaw.SocialniPojistne.Zamestnanec

/-- § 7 odst. 1 pism. a): bezne zamestnani. -/
def employerRate : Rat := 24.8
/-- § 7 odst. 1: do konce roku 2023 jen duchodove pojisteni, pote celkova sazba zamestnance. -/
def employeeRate : Zdp.Dpfo.Period → Rat
  | .tax2020 | .tax2021 | .tax2022 | .tax2023 => 6.5
  | _ => 7.1

/-- § 5a odst. 1 pism. a) a § 7 odst. 3: soucet zakladu po osobnich stropech za mesic.
-- MODEL: [salary.employer] spolecna bezna sazba pred slevami, ktere pocita modul Discounts. -/
def employerMonth (bases : List Int) : Int := (percent employerRate (bases.map pos).sum).ceil

/-- § 5, § 5a, § 7 odst. 3 a § 15a: jeden pojisteny zamestnanec u jedineho zamestnavatele.
-- MODEL: [salary.insurance] bez rizikove prace a pred slevami na pojistnem, u kazdeho platce zvlast. -/
def month (p : Zdp.Dpfo.Params) (gross remaining : Int) : Int × Int :=
  let base := min (pos gross) (pos remaining)
  (employerMonth [base], (percent (employeeRate p.period) base).ceil)

/-- § 15a odst. 1 a odst. 2 pism. a): mesicni mzdy u jedineho zamestnavatele v poradi mesicu. Maximalni
vymerovaci zaklad tvori soucet zakladu v kalendarnim roce, z castky nad nim se pojistne neplati. -/
def year (p : Zdp.Dpfo.Params) (wages : List Int) : List (Int × Int) :=
  (wages.foldl (fun (acc : Int × List (Int × Int)) gross =>
    (acc.1 + pos gross, month p gross (Osvc.maximumBase p - acc.1) :: acc.2)) (0, [])).2.reverse

attribute [law_rule] employerRate employeeRate employerMonth month year

end CzLaw.SocialniPojistne.Zamestnanec

import CzLaw.SocialniPojistne.Osvc.Model

namespace CzLaw.SocialniPojistne.Zamestnanec

/-- § 7 odst. 1 pism. a): bezne zamestnani. -/
def employerRate : Rat := 24.8
/-- § 7 odst. 1 pism. d): sazba zamestnance. -/
def employeeRate : Rat := 7.1

/-- § 5, § 5a, § 7 odst. 3 a § 15a: jeden pojisteny zamestnanec u jedineho zamestnavatele.
-- MODEL: [salary.insurance] bez rizikove prace, slev na pojistnem a soubehu u jineho zamestnavatele. -/
def month (gross remaining : Int) : Int × Int :=
  let base := min (pos gross) (pos remaining)
  ((percent employerRate base).ceil, (percent employeeRate base).ceil)

/-- § 15a odst. 1 a odst. 2 pism. a): mesicni mzdy u jedineho zamestnavatele v poradi mesicu. Maximalni
vymerovaci zaklad tvori soucet zakladu v kalendarnim roce, z castky nad nim se pojistne neplati. -/
def year (p : Zdp.Dpfo.Params) (wages : List Int) : List (Int × Int) :=
  (wages.foldl (fun (acc : Int × List (Int × Int)) gross =>
    (acc.1 + pos gross, month gross (Osvc.maximumBase p - acc.1) :: acc.2)) (0, [])).2.reverse

attribute [law_rule] employerRate employeeRate month year

end CzLaw.SocialniPojistne.Zamestnanec

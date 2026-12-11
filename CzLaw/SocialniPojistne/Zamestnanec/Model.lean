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

attribute [law_rule] employerRate employeeRate month

end CzLaw.SocialniPojistne.Zamestnanec

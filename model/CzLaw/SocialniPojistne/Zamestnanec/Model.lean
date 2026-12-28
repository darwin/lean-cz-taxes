import CzLaw.SocialniPojistne.Osvc.Maximum

namespace CzLaw.SocialniPojistne.Zamestnanec

/-- § 7 odst. 1 pism. a): bezne zamestnani. -/
def employerRate : Rat := 24.8
/-- § 7 odst. 1 pism. a): nemocenske pojisteni v sazbe zamestnavatele. -/
def employerSicknessRate : Rat := 2.1
/-- § 7 odst. 1 pism. a): duchodove pojisteni v sazbe zamestnavatele. -/
def employerPensionRate : Rat := 21.5
/-- § 7 odst. 1 pism. a): prispevek na statni politiku zamestnanosti. -/
def employmentPolicyRate : Rat := 1.2
/-- § 7 odst. 1: do konce roku 2023 jen duchodove pojisteni, pote celkova sazba zamestnance. -/
def employeeRate : Zdp.Dpfo.Period → Rat
  | .tax2020 | .tax2021 | .tax2022 | .tax2023 => 6.5
  | _ => 7.1

/-- § 5a odst. 1 pism. a) a § 7 odst. 3: soucet zakladu po osobnich stropech za mesic.
-- MODEL: [salary.employer] jen bezna sazba a pred slevami. Zvysene sazby pocita modul Activities, slevy modul Discounts. -/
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

attribute [law_rule] employerRate employerSicknessRate employerPensionRate employmentPolicyRate employeeRate employerMonth month year

/-- § 15a odst. 1, 2 a 4: nad rocni maximum 2 350 416 Kc se pojistne neplati. Zaporna oprava mzdy pojistne nevrati a maximum nezvysi. -/
theorem yearly_cap_2026 :
    year Zdp.Dpfo.p2026 [1500000, 1000000, 500000] = [(372000, 106500), (210904, 60380), (0, 0)] ∧
    year Zdp.Dpfo.p2026 [-1000, 3000000] = [(0, 0), (582904, 166880)] ∧
    month Zdp.Dpfo.p2026 (-1000) 100000 = (0, 0) ∧ month Zdp.Dpfo.p2026 50000 (-1) = (0, 0) := by decide +kernel

end CzLaw.SocialniPojistne.Zamestnanec

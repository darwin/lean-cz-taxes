import CzLaw.ZdravotniPojistne.Osvc.Model

namespace CzLaw.ZdravotniPojistne.Zamestnanec

open Zdp.Dpfo (Params)

/-- § 9 odst. 2 zakona c. 48/1997 Sb.: zamestnanec hradi jednu tretinu. -/
def shares : Int := 3

/-- § 2 a § 3 zakona c. 592/1992 Sb., § 9 odst. 2 zakona c. 48/1997 Sb.
-- MODEL: [salary.health] z pojistneho ze skutecne mzdy hradi zamestnanec tretinu zaokrouhlenou nahoru,
firma zbytek. Pripadny doplatek do minima se mezi ne nedeli. -/
def month (gross : Int) : Int × Int :=
  let all := (percent Osvc.ratePct (pos gross)).ceil
  let employee := ((all : Rat) / shares).ceil
  (all - employee, employee)

inductive TopUpPayer where
  | none | employee | employer
  deriving BEq

structure Contribution where
  base : Int
  employer : Int
  employee : Int
  /-- Jiz zahrnuty v castce prislusneho platce. -/
  topUp : Int

/-- § 3 odst. 4, 6 a 10 zakona c. 592/1992 Sb.: doplatek za cely mesic hradi zamestnanec,
pri prekazkach na strane zamestnavatele ho hradi zamestnavatel.
-- MODEL: [health-minimum.rounding] podle § 2 odst. 2 zaokrouhlujeme pojistne ze skutecne mzdy
a pojistne z rozdilu zakladu kazde zvlast nahoru. Vyjimku z minima ani pomernou cast neurcujeme. -/
def withMinimum (p : Params) (gross : Int) (payer : TopUpPayer) : Contribution :=
  let (company, worker) := month gross
  let base := pos gross
  let minimum := max base p.minimumWage
  let extra := (percent Osvc.ratePct (minimum - base : Int)).ceil
  match payer with
  | .none => ⟨base, company, worker, 0⟩
  | .employee => ⟨minimum, company, worker + extra, extra⟩
  | .employer => ⟨minimum, company + extra, worker, extra⟩

attribute [law_rule] shares month withMinimum

/-- Doplatek se do odvodu obou stran zapocte prave jednou. -/
theorem total_withMinimum (p : Params) (gross : Int) (payer : TopUpPayer) :
    let c := withMinimum p gross payer
    c.employer + c.employee = (percent Osvc.ratePct (pos gross)).ceil + c.topUp := by
  cases payer <;> simp only [withMinimum, month] <;> omega

theorem no_topUp_of_minimum (p : Params) (gross : Int) (payer : TopUpPayer)
    (h : p.minimumWage ≤ gross) :
    withMinimum p gross payer = withMinimum p gross .none := by
  have hbase : max (pos gross) p.minimumWage = pos gross := by unfold pos; omega
  have zero : (percent Osvc.ratePct 0).ceil = 0 := by decide +kernel
  cases payer <;> simp [withMinimum, hbase, zero]

end CzLaw.ZdravotniPojistne.Zamestnanec

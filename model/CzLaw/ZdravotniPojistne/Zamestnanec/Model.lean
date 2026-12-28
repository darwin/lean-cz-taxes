import CzLaw.ZdravotniPojistne.Osvc.Rate
import CzLaw.Zdp.Dpfo.Params

namespace CzLaw.ZdravotniPojistne.Zamestnanec

open Zdp.Dpfo (Params p2026)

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

/-- § 2: pojistne je 13,5 % ze mzdy zaokrouhlene nahoru. § 9 odst. 2 zakona c. 48/1997 Sb.: zamestnanec z nej nese
tretinu zaokrouhlenou nahoru, firma zbytek. Zaporna mzda da nulu. -/
theorem month_shares (gross : Int) :
    let (company, worker) := month gross
    let all := company + worker
    135 * pos gross ≤ 1000 * all ∧ 1000 * all < 135 * pos gross + 1000 ∧ all ≤ 3 * worker ∧ 3 * worker < all + 3 := by
  simp only [month, Int.sub_add_cancel]
  generalize pos gross = g
  have up := Rat.le_ceil (x := percent Osvc.ratePct g)
  have down := Rat.ceil_lt (x := percent Osvc.ratePct g)
  generalize (percent Osvc.ratePct g).ceil = all at up down
  have up' := Rat.le_ceil (x := (all : Rat) / shares)
  have down' := Rat.ceil_lt (x := (all : Rat) / shares)
  generalize ((all : Rat) / shares).ceil = worker at up' down'
  simp only [percent, Osvc.ratePct, shares] at *
  refine ⟨?_, ?_, ?_, ?_⟩
  · have : ((135 * g : Int) : Rat) ≤ ((1000 * all : Int) : Rat) := by simp only [Rat.intCast_mul]; grind
    exact Rat.intCast_le_intCast.mp this
  · have : ((1000 * all : Int) : Rat) < ((135 * g + 1000 : Int) : Rat) := by simp only [Rat.intCast_mul, Rat.intCast_add]; grind
    exact Rat.intCast_lt_intCast.mp this
  · have : ((all : Int) : Rat) ≤ ((3 * worker : Int) : Rat) := by simp only [Rat.intCast_mul]; grind
    exact Rat.intCast_le_intCast.mp this
  · have : ((3 * worker : Int) : Rat) < ((all + 3 : Int) : Rat) := by simp only [Rat.intCast_mul, Rat.intCast_add]; grind
    exact Rat.intCast_lt_intCast.mp this

/-- Mzda 10 001 Kc v roce 2026: 1 351 Kc ze mzdy (900 firma a 451 zamestnanec) a 1 674 Kc z rozdilu do minimalni mzdy
22 400 Kc podle toho, kdo ho hradi. Zaporna mzda se pocita jako nula. -/
theorem minimum_examples_2026 :
    let split (gross : Int) (payer : TopUpPayer) :=
      let c := withMinimum p2026 gross payer
      (c.base, c.employer, c.employee, c.topUp)
    split 10001 .none = (10001, 900, 451, 0) ∧ split 10001 .employee = (22400, 900, 451 + 1674, 1674) ∧
    split 10001 .employer = (22400, 900 + 1674, 451, 1674) ∧ split (-100) .none = (0, 0, 0, 0) := by decide +kernel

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

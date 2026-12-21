import CzLaw.Zdp.Dpfo.Model

namespace CzLaw.Zdp.Dpfo

/-- § 38h odst. 1: nad 100 Kc se zaklad zaokrouhli na cele stokoruny nahoru. -/
def monthlyRoundingUnit : Int := 100

/-- § 38h odst. 2: hranice vyssi mesicni sazby v nasobcich prumerne mzdy. -/
def monthlyRateMultiple : Period → Int
  | .tax2020 | .tax2021 | .tax2022 | .tax2023 => 4
  | _ => 3

/-- § 35d odst. 4: nejmensi vyplatitelny mesicni bonus. -/
def monthlyBonusMinimum : Int := 50

/-- § 35d odst. 4 pred novelou c. 285/2021 Sb., cl. IV bod 2: strop plati i pro prosinec 2021. -/
def earlierMonthlyMaximum : Int := 5025

/-- § 38h odst. 1 az 3: zaloha pred slevami z bezne mesicni mzdy v celych Kc. -/
def grossAdvance (p : Params) (wage : Int) (employerPremium : Int := 0) : Int :=
  let increased := if p.superGross then wage + employerPremium else wage
  let base := if increased ≤ monthlyRoundingUnit then increased else
    ((increased + monthlyRoundingUnit - 1) / monthlyRoundingUnit) * monthlyRoundingUnit
  let threshold := monthlyRateMultiple p.period * p.averageWage
  if p.superGross then
    DanovyRad.Rounding.roundUpFromHalere (rateBasic * base + solidarityRate * pos (wage - threshold))
  else DanovyRad.Rounding.roundUpFromHalere (rateBasic * min base threshold + rateHigh * pos (base - threshold))

structure Payslip where
  /-- Zaloha pred slevami podle § 38h odst. 1 az 3. -/
  gross : Int
  advance : Int
  bonus : Int
  deriving Repr

/-- § 35d odst. 1 az 4 a § 38h odst. 4 az 6: sleva na manzela se uplatni az za rok. -/
-- MODEL: [payroll.payer] jeden platce a bezna mzda. Udaje personal potvrzuji narok pro dany mesic.
def payslip (p : Params) (wage : Int) (signed : Bool) (personal : Personal) (employerPremium : Int := 0) : Payslip :=
  let gross := grossAdvance p wage employerPremium
  if !signed then ⟨gross, gross, 0⟩ else
    let after := pos (gross - (credits35ba personal p - spouseCredit personal - preschoolCredit p personal) / 12)
    -- Cl. IV bod 1 zakona c. 285/2021 Sb.: rocni zvyseni se nepouzije u mesicnich zaloh za rok 2021.
    let earlier := p.period.year ≤ 2021
    let benefit := childBenefit personal earlier / 12
    let raw := pos (benefit - after)
    ⟨gross, pos (after - benefit), if p.minimumWage / 2 ≤ wage ∧ monthlyBonusMinimum ≤ raw then
        (if earlier then min raw earlierMonthlyMaximum else raw) else 0⟩

attribute [law_rule] monthlyRoundingUnit monthlyRateMultiple monthlyBonusMinimum earlierMonthlyMaximum grossAdvance payslip

/-- Dvanact stejnych mezd: meze rozdilu zaloh a rocni dane pred slevami pro rok 2026. -/
theorem twelve_advances_2026 (w : Int) (h : 0 ≤ w) :
    let diff := 12 * grossAdvance p2026 w - tax16 p2026 (roundDown100 (12 * w))
    0 ≤ diff ∧ diff ≤ 312 := by
  have hm : p2026.averageWage = 48967 := by decide +kernel
  unfold grossAdvance tax16 tax16Halere roundDown100 DanovyRad.Rounding.roundUpFromHalere rateThreshold
  simp only [show p2026.superGross = false by rfl, Bool.false_eq_true, ite_false, monthlyRoundingUnit, monthlyRateMultiple, rateThresholdMultiple, show p2026.period = .tax2026 by rfl, hm, rateBasic, rateHigh, pos]
  by_cases low : w ≤ 100 <;> simp only [low, ite_true, ite_false] <;> omega

end CzLaw.Zdp.Dpfo

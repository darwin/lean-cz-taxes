import CzLaw.Zdp.Dpfo.Credits
import CzLaw.Zdp.Dpfo.IncomeTax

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
    let after := pos (gross - (personalCredits personal p - spouseCredit personal - preschoolCredit p personal) / 12)
    -- Cl. IV bod 1 zakona c. 285/2021 Sb.: rocni zvyseni se nepouzije u mesicnich zaloh za rok 2021.
    let earlier : Bool := p.period.year ≤ 2021
    let benefit := childBenefit personal earlier / 12
    let raw := benefit - after
    ⟨gross, pos (after - benefit), if p.minimumWage / 2 ≤ wage ∧ monthlyBonusMinimum ≤ raw then
        (if earlier then min raw earlierMonthlyMaximum else raw) else 0⟩

/-- § 38h odst. 1 a 2: zaklad do 100 Kc se nezaokrouhluje, vyssi se zaokrouhli na stokoruny nahoru. Nad trojnasobkem
prumerne mzdy (146 901 Kc v roce 2026) je sazba 23 %, do konce roku 2023 az nad ctyrnasobkem. -/
theorem gross_advance_examples :
    [50, 100, 101, 50000, 146901, 150000].map (grossAdvance p2026 ·) = [8, 15, 30, 7500, 22058, 22748] ∧
    [140000, 170000].map (grossAdvance p2023 ·) = [21000, 26197] := by decide +kernel

/-- § 6 odst. 12 a § 38ha v roce 2020: zaklad zahrnuje i pojistne zamestnavatele, solidarni zvyseni 7 % se pocita z hrube
mzdy nad ctyrnasobkem prumerne mzdy (139 340 Kc). Od roku 2021 pojistne do zakladu nepatri. -/
theorem gross_advance_2020 :
    [(100000, 33800), (139340, 0), (150000, 50700)].map (fun (wage, premium) => grossAdvance p2020 wage premium) =
      [20070, 20910, 30852] ∧
    grossAdvance p2021 100000 33800 = 15000 := by decide +kernel

/-- § 35d odst. 1 az 4: bez prohlaseni se slevy neuplatni. S nim klesne zaloha o dvanactinu slevy na poplatnika a na dite,
bonus nalezi od poloviny minimalni mzdy a od 50 Kc. Slevu na manzela ani skolkovne mesicni zaloha nezna. -/
theorem payslip_examples :
    let slip (wage : Int) (signed : Bool) (personal : Personal) :=
      let s := payslip p2026 wage signed personal
      (s.gross, s.advance, s.bonus)
    let child : Personal := { children := kids [false] }
    [slip 30000 false child, slip 30000 true child, slip 20000 true child] = [(4500, 4500, 0), (4500, 663, 0), (3000, 0, 837)] ∧
    [slip 11199 true child, slip 11200 true child, slip 25200 true child, slip 25300 true child] =
      [(1680, 0, 0), (1680, 0, 1267), (3780, 0, 57), (3795, 0, 0)] ∧
    slip 30000 true { claimSpouse := true } = (4500, 1930, 0) ∧
    (payslip p2023 30000 true { preschool := [{ expenses := 10000 }] }).advance = 1930 := by decide +kernel

/-- § 35d odst. 1 a 2: sleva na studenta snizi mesicni zalohu o 335 Kc, jen v letech 2024 az 2026 ne. Slevu za umisteni
ditete mesicni zaloha nezna ani v roce 2027. -/
theorem payslip_student :
    Params.all.map (fun p => (payslip p 30000 true {}).advance - (payslip p 30000 true { studentMonths := none }).advance) =
      [335, 335, 335, 335, 0, 0, 0, 335] ∧
    (payslip p2027 30000 true { preschool := [{ expenses := 10000 }] }).advance = 1930 := by decide +kernel

/-- § 35d odst. 4 a cl. IV body 1 a 2 zakona c. 285/2021 Sb.: v roce 2021 plati u mezd starsi castky na deti a strop
5 025 Kc, od roku 2022 vyssi castky bez stropu. Bonus presne 50 Kc se vyplati. -/
theorem payslip_bonus_limits :
    let bonus (p : Params) (wage : Int) (disabled : List Bool) := (payslip p wage true { children := kids disabled }).bonus
    [p2021, p2022].map (fun p => bonus p 10000 (List.replicate 5 false)) = [5025, 10087] ∧
    [74700, 74800].map (fun wage => bonus p2021 wage [false, false, false, true]) = [50, 0] := by decide +kernel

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

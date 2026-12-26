import CzLaw.Zdp.PausalniRezim.Model
import CzLaw.DanovyRad.Deadlines.Model

namespace CzLaw.Zdp.PausalniRezim

open CzLaw.Zdp.Dpfo

structure AdvanceParts where
  tax : Int
  pension : Int
  health : Int
  deriving Repr

def AdvanceParts.total (r : AdvanceParts) : Int := r.tax + r.pension + r.health

/-- § 38lk odst. 2, 7 a 8, § 2b ZDP, § 14 odst. 3 zakona c. 589/1992 Sb. a § 8a zakona c. 592/1992 Sb.
-- MODEL: [flat-registration.notice] some znamena vcasne podane a trvajici prihlaseni, castka jsou rozhodne prijmy predchoziho roku.
Poplatnik jiz splnil podminky vstupu do zvoleneho pasma. -/
def monthlyByYear (y : WageYear) (b : Band) (registration : Option Int := none) : Except String AdvanceParts := do
  if y == .y2020 then throw "paušální režim je dostupný od roku 2021"
  if LawPeriod.year y < 2023 && b != .first then throw "do roku 2022 existuje jen jediná paušální záloha (1)"
  let mut tax := taxAdvance b
  if let some previous := registration then
    if y != .y2027 then throw "přirážka je dostupná od roku 2027"
    if b != .first then throw "přirážka vyžaduje první pásmo"
    if previous < 0 || previous > surchargeIncomeLimit then throw "příjmy předchozího roku mimo rozsah § 2b"
    tax := tax + surchargeAmount
  let wage := y.averageWage
  let pension := match b with
    | .first => SocialniPojistne.Osvc.advanceFor (SocialniPojistne.Osvc.firstBandMonthlyBase
        (percent (SocialniPojistne.Osvc.mainMinimumPct y) wage).ceil)
    | .second => SocialniPojistne.Osvc.advanceFor (SocialniPojistne.Osvc.secondBandMonthlyBase y)
    | .third => SocialniPojistne.Osvc.advanceFor (SocialniPojistne.Osvc.thirdBandMonthlyBase y)
  let healthBase : Rat := match b with
    | .first => percent ZdravotniPojistne.Osvc.minimumWagePct wage
    | .second => (ZdravotniPojistne.Osvc.secondBandBase : Rat) / ZdravotniPojistne.Osvc.advanceParts
    | .third => (ZdravotniPojistne.Osvc.thirdBandBase : Rat) / ZdravotniPojistne.Osvc.advanceParts
  return ⟨tax, pension, (percent ZdravotniPojistne.Osvc.ratePct healthBase).ceil⟩

attribute [law_rule] monthlyByYear

/-- Shoda samostatne mesicni zalohy s rocnim modelem pro vsechna dostupna pasma a vyhlasena obdobi. -/
theorem monthly_matches_annual (p : Params) [p.Enacted] (b : Band)
    (valid : 2021 ≤ p.period.year ∧ (2023 ≤ p.period.year ∨ b = .first)) :
    (monthlyByYear p.wageYear b).toOption.map AdvanceParts.total = some (flatAdvance p b) := by
  revert valid
  enacted_cases p <;> cases b <;> decide +kernel

/-- Rocni model s prirazkou dava v roce 2027 stejnou mesicni zalohu jako samostatny vypocet: 11 061 Kc. -/
theorem surcharge_2027 :
    (compute p2027 .first 12 {} none true).monthlyAdvance = 11061 ∧
    (monthlyByYear .y2027 .first (some 0)).toOption.map AdvanceParts.total = some 11061 ∧
    (compute p2027 .first 12 {} none true).amounts.map (·.tax) = some (12 * (firstBandTaxAdvance + surchargeAmount)) := by
  decide +kernel

theorem monthly_2026_preserved (b : Band) :
    (monthlyByYear .y2026 b).toOption.map AdvanceParts.total = some (flatAdvance p2026 b) :=
  monthly_matches_annual p2026 b ⟨by decide, .inl (by decide)⟩

/-- § 38lk odst. 5 ZDP a § 33 odst. 4 danoveho radu: pausalni zaloha je splatna do dvacateho dne mesice. -/
-- MODEL: [calendar.flat-start] bez mesice zahajeni cinnosti, jehoz zaloha je splatna az do dvacateho dne dalsiho mesice.
def advanceDueDay (year : Int) (month : Nat) : DanovyRad.Deadlines.Deadline :=
  .of (DanovyRad.Deadlines.monthDay year month 20)

/-- § 38lc odst. 1 a § 38lda odst. 1 ZDP a § 33 odst. 4 danoveho radu: oznameni o vstupu do pausalniho rezimu
a o zmene zvoleneho pasma lze podat do desateho dne zdanovaciho obdobi. -/
-- MODEL: [calendar.notification] bez zahajeni cinnosti po desatem dni obdobi (§ 38lc odst. 2 a 3).
def notificationDeadline (year : Int) : DanovyRad.Deadlines.Deadline :=
  .of (DanovyRad.Deadlines.dayOf year 1 10)

/-- Desaty leden 2027 je nedele, oznameni pro rok 2027 lze podat do pondeli 11. ledna. Pro rok 2026 konci
lhuta v pondeli 12. ledna, protoze 10. leden je sobota. -/
theorem notification_deadline_examples :
    (DanovyRad.Deadlines.ymd (notificationDeadline 2027).last, DanovyRad.Deadlines.ymd (notificationDeadline 2026).last,
     DanovyRad.Deadlines.ymd (advanceDueDay 2027 6).last) = ((2027, 1, 11), (2026, 1, 12), (2027, 6, 21)) := by
  decide +kernel

/-- § 38ldb odst. 1: oznameni za uplynuly rok do desateho dne nasledujiciho obdobi. -/
def otherAmountDeadline (year : Int) : DanovyRad.Deadlines.Deadline :=
  notificationDeadline (year + 1)

/-- § 38lh odst. 1, § 38li a § 38lj odst. 1: vymereni a splatnost dane a obou pojistnych. -/
-- MODEL: [calendar.flat-settlement] bez skutecneho priznani pocitame zakladni trimesicni lhutu podle § 136 odst. 1 DR.
def settlementDeadline (year : Int) : DanovyRad.Deadlines.Deadline :=
  DanovyRad.Deadlines.taxDueDay year 3

attribute [law_rule] advanceDueDay notificationDeadline otherAmountDeadline settlementDeadline

/-- § 38lk odst. 7 a 8: prirazku lze pricist jen v prvnim pasmu od roku 2027 pri predchozich prijmech do 1 000 000 Kc.
Rezim zacal v roce 2021 a do konce roku 2022 mel jedinou zalohu. -/
theorem monthly_availability :
    let available (y : WageYear) (b : Band) (previous : Option Int) := (monthlyByYear y b previous).toOption.isSome
    [WageYear.y2020, .y2021, .y2022, .y2023, .y2026, .y2027].map (available · .first none) = [false, true, true, true, true, true] ∧
    [WageYear.y2020, .y2021, .y2022, .y2023, .y2026, .y2027].map (available · .second none) = [false, false, false, true, true, true] ∧
    [WageYear.y2020, .y2021, .y2022, .y2023, .y2026, .y2027].map (available · .third none) = [false, false, false, true, true, true] ∧
    [-1, 0, 1000000, 1000001].map (available .y2027 .first <| some ·) = [false, true, true, false] ∧
    [available .y2026 .first (some 0), available .y2027 .second (some 0), available .y2027 .third (some 0)] =
      [false, false, false] := by decide +kernel

/-- Terminy, ktere pripadnou na pracovni den: zaloha za leden 2026, oznameni pro rok 2025 a vyporadani let 2025 a 2026
k 1. dubnu. Oznameni o jine vysi dane za rok 2025 a 2026 konci v lednu dalsiho roku. -/
theorem flat_deadlines :
    DanovyRad.Deadlines.ymd (advanceDueDay 2026 1).last = (2026, 1, 20) ∧ DanovyRad.Deadlines.ymd (notificationDeadline 2025).last = (2025, 1, 10) ∧
    [2024, 2025, 2026].map (DanovyRad.Deadlines.ymd <| otherAmountDeadline · |>.last) = [(2025, 1, 10), (2026, 1, 12), (2027, 1, 11)] ∧
    [2025, 2026].map (DanovyRad.Deadlines.ymd <| settlementDeadline · |>.last) = [(2026, 4, 1), (2027, 4, 1)] := by decide +kernel

end CzLaw.Zdp.PausalniRezim

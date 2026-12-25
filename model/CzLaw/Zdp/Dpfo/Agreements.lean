import CzLaw.Zdp.Dpfo.Payroll

namespace CzLaw.Zdp.Dpfo

/-- Obdobi, pro ktera zakon nebo sdeleni stanovilo castku rozhodnou pro ucast z dohody o provedeni prace. -/
inductive AgreementYear where
  | y2020 | y2021 | y2022 | y2023 | y2024 | y2025 | y2026 | y2027
  deriving Repr, DecidableEq

instance : LawPeriod AgreementYear := ⟨fun | .y2020 => 2020 | .y2021 => 2021 | .y2022 => 2022 | .y2023 => 2023 | .y2024 => 2024 | .y2025 => 2025 | .y2026 => 2026 | .y2027 => 2027⟩

/-- § 7a zakona c. 187/2006 Sb. a rocni sdeleni c. 476/2024 Sb., c. 396/2025 Sb. a c. 184/2026 Sb.: mesicni hranice ucasti. -/
def AgreementYear.threshold : AgreementYear → Int
  | .y2020 | .y2021 | .y2022 | .y2023 | .y2024 => 10000
  | .y2025 => 11500
  | .y2026 => 12000
  | .y2027 => 12500

/-- Obdobi pouzite pro hranici ucasti. -/
def Period.agreementYear : Period → AgreementYear
  | .tax2020 => .y2020
  | .tax2021 => .y2021
  | .tax2022 => .y2022
  | .tax2023 => .y2023
  | .tax2024 => .y2024
  | .tax2025 => .y2025
  | .tax2026 => .y2026
  | .tax2027 => .y2027

/-- § 7a zakona c. 187/2006 Sb.: hranice ucasti v obdobi vypoctu. Predpoklad ji nahrazuje. -/
def agreementThreshold (p : Params) : Int :=
  match p.assumed with
  | some a => a.agreementThreshold
  | none => p.period.agreementYear.threshold

abbrev agreementThreshold2026 := agreementThreshold p2026

/-- § 7a odst. 1 zakona c. 187/2006 Sb. od roku 2025: podil prumerne mzdy v procentech. -/
def agreementWagePct : Rat := 25

/-- § 7a odst. 1 zakona c. 187/2006 Sb. od roku 2025: zaokrouhleni na cele petisetkoruny dolu. -/
def agreementUnit : Int := 500

/-- § 7a odst. 1 zakona c. 187/2006 Sb. od roku 2025: castka, kterou z prumerne mzdy vyhlasi MPSV. -/
def agreementFromWage (averageWage : Int) : Int :=
  (percent agreementWagePct averageWage / agreementUnit).floor * agreementUnit

/-- § 7a odst. 1 zakona c. 187/2006 Sb.: do roku 2024 prijem presahl hranici, od roku 2025 ji dosahl. -/
def agreementInsured (p : Params) (income : Rat) : Bool :=
  if p.period.year ≤ 2024 then income > agreementThreshold p else income ≥ agreementThreshold p

/-- § 36 odst. 2 pism. m): zvlastni sazba z prijmu podle § 6 odst. 4. -/
def agreementWithholdingRate : Int := 15

/-- DPP za jeden kalendarni mesic u jednoho platce, vcetne pripadnych slev tohoto mesice. -/
structure AgreementMonth where
  payer : Nat
  month : Nat
  earnings : List Int
  signed : Bool
  personal : Personal := {}
  credits : Bool := true
  employerPremium : Int := 0
  deriving Repr

/-- § 7a odst. 1 a 3 zakona c. 187/2006 Sb.: uhrn vsech DPP u tehoz zamestnavatele. -/
def AgreementMonth.insured (a : AgreementMonth) (p : Params := p2026) : Bool := agreementInsured p a.earnings.sum

/-- § 6 odst. 4 pism. a): druh dane se posuzuje pred volbou rezidenta podle § 36 odst. 6. -/
def AgreementMonth.finalWithholding (a : AgreementMonth) (p : Params := p2026) : Bool := !a.signed && !(a.insured p)

/-- § 6 odst. 2 zakona c. 187/2006 Sb.: jedna desetina soucinu. -/
def wageThresholdDivisor : Int := 10

/-- § 6 odst. 2 zakona c. 187/2006 Sb.: zaokrouhleni na celou petisetkorunu dolu. -/
def wageThresholdUnit : Int := 500

/-- § 6 odst. 2 zakona c. 187/2006 Sb.: rozhodny prijem pro mzdu mimo DPP. -/
-- MODEL: [small-wage.threshold] v podporovanych letech castka neklesa. U odhadu pouzijeme predpokladanou mzdu,
-- nejmene vsak hranici obdobi, jehoz pravidla prebirame.
def wageThreshold (p : Params) : Int :=
  let product := (p.assessmentBase * p.conversionCoefficient).floor
  max product (p.assumed.map (·.averageWage) |>.getD 0) / wageThresholdDivisor / wageThresholdUnit * wageThresholdUnit

/-- § 6 odst. 4 pism. b): rozhoduje skutecne zuctovana mzda za mesic u jednoho platce. -/
def separateWage (p : Params) (gross : Int) (signed : Bool) : Bool :=
  !signed && 0 < gross && (if p.period.year ≤ 2024 then gross ≤ wageThreshold p else gross < wageThreshold p)

/-- § 36 odst. 6 a od roku 2027 § 38h odst. 10: spolecna volba pro prijmy podle § 6 odst. 4. -/
def wageForReturn (p : Params) (gross : Int) (signed includeWithholding : Bool) : Int :=
  if includeWithholding || !separateWage p gross signed then gross else 0

/-- § 36 odst. 2 a 3 do konce roku 2026: srazka z uhrnu odmen v celem mesici, zaokrouhlena dolu.
§ 6 odst. 4 a 18 a § 38h odst. 2 od roku 2027: zaloha zakladni sazbou ze samostatneho zakladu,
zaokrouhlena na cele Kc nahoru. -/
-- MODEL: [agreements.rate] uhrn pod rozhodnou castkou nedosahne hranice vyssi mesicni sazby, zaloha se pocita zakladni sazbou.
def separateWageTax (p : Params) (gross : Int) : Int :=
  if p.period.from2027 then (percent rateBasic gross).ceil
  else gross * agreementWithholdingRate / 100

/-- § 6 odst. 4 pism. a): srazka nebo samostatna zaloha ze vsech DPP platce za mesic. -/
def AgreementMonth.withheld (a : AgreementMonth) (p : Params := p2026) : Int :=
  if a.finalWithholding p then separateWageTax p a.earnings.sum else 0

/-- § 38h a § 35d: DPP podrobena zalohove dani. -/
def AgreementMonth.slip (a : AgreementMonth) (p : Params := p2026) : Payslip :=
  if a.finalWithholding p then ⟨0, 0, 0⟩ else payslip p a.earnings.sum (a.signed && a.credits) a.personal a.employerPremium

/-- § 38h odst. 1: pri soubehu s beznou mzdou u tehoz platce se do mesicniho zakladu
prictou jen odmeny podlehajici zaloze. Naroky z prohlaseni se pouziji jednou. -/
def AgreementMonth.slipWithWage (a : AgreementMonth) (wage : Int) (personal : Personal) (p : Params := p2026) (premium : Int := 0) : Payslip :=
  let base := wage + if a.finalWithholding p then 0 else a.earnings.sum
  payslip p base (a.signed && a.credits) personal (premium + if a.finalWithholding p then 0 else a.employerPremium)

/-- § 36 odst. 6: jedina rocni volba pro vsechny podporovane prijmy podle § 6 odst. 4. -/
def agreementWages (months : List AgreementMonth) (includeWithholding : Bool) (p : Params := p2026) : Int :=
  ((months.filter fun a => includeWithholding || !(a.finalWithholding p)).map fun a => a.earnings.sum).sum

/-- § 6 odst. 4 ZDP a § 7a zakona c. 187/2006 Sb.: presna hranice v roce 2024 patri do srazky. -/
theorem agreement_limits_2024 :
    [9999, 10000, 10001].map (agreementInsured p2024) = [false, false, true] ∧
    [3999, 4000, 4001].map (fun wage => separateWage p2024 wage false) = [true, true, false] ∧
    agreementInsured p2025 11500 ∧ !separateWage p2025 4500 false := by decide +kernel

/-- § 7a odst. 1 zakona c. 187/2006 Sb.: castky vyhlasene sdelenim MPSV pro roky 2025 az 2027 se rovnaji ctvrtine prumerne mzdy
zaokrouhlene dolu. -/
theorem agreement_from_wage :
    [p2025, p2026, p2027].map agreementThreshold = [p2025, p2026, p2027].map (agreementFromWage ·.averageWage) := by
  decide +kernel

theorem wage_thresholds : [p2020, p2021, p2022, p2023, p2024, p2025, p2026, p2027].map wageThreshold = [3000, 3500, 3500, 4000, 4000, 4500, 4500, 5000] := by
  decide +kernel

/-- § 7a zakona c. 187/2006 Sb.: do roku 2024 zaklada ucast az castka nad 10 000 Kc, od roku 2025 uz rozhodna castka. -/
theorem agreement_limits_later :
    [(p2025, 11499), (p2025, 11500), (p2026, 11999), (p2026, 12000), (p2027, 12499), (p2027, 12500)].map
      (fun (p, income) => agreementInsured p income) = [false, true, false, true, false, true] := by decide +kernel

/-- § 6 odst. 4 pism. b): mzda pod rozhodnou castkou bez prohlaseni je samostatnym zakladem, uz od jedne koruny. Do rocniho
prijmu patri jen podle spolecne volby poplatnika. -/
theorem separate_wage_examples :
    [(4499, false), (4500, false), (0, false), (1, false), (4499, true)].map
      (fun (gross, signed) => separateWage p2026 gross signed) = [true, false, false, true, false] ∧
    [(4499, false, false), (4499, false, true), (4500, false, false), (4499, true, false)].map
      (fun (gross, signed, chosen) => wageForReturn p2026 gross signed chosen) = [0, 4499, 4500, 4499] := by decide +kernel

/-- § 36 odst. 2 a 3 do konce roku 2026, § 38h odst. 2 od roku 2027: 15 % z 11 999 Kc je 1 799,85 Kc. Srazka se
zaokrouhli dolu, zaloha nahoru. -/
theorem separate_wage_rounding :
    [p2026, p2027].map (fun p => separateWageTax p 11999) = [1799, 1800] := by decide +kernel

/-- § 6 odst. 4 pism. a) a § 36 odst. 6: odmeny ze vsech dohod u jednoho platce se scitaji. Pod rozhodnou castkou je dan
konecna a do rocniho prijmu patri jen s volbou, s prohlasenim nebo od 12 000 Kc jde o bezny prijem se zalohou. -/
theorem agreement_month_examples :
    let month (earnings : List Int) (signed : Bool) : AgreementMonth := { payer := 1, month := 1, earnings, signed }
    let below := month [5000, 6999] false
    let above := month [5000, 7000] false
    let signed := month [5000, 6999] true
    [below, above, signed].map (·.withheld) = [1799, 0, 0] ∧
    [below, above, signed].map (fun a => (a.slip.gross, a.slip.advance, a.slip.bonus)) =
      [(0, 0, 0), (1800, 1800, 0), (1800, 0, 0)] ∧
    [false, true].map (fun chosen => agreementWages [below, above, signed] chosen) = [23999, 35998] := by decide +kernel

/-- § 38h odst. 1: vedle bezne mzdy u tehoz platce se do mesicniho zakladu pricte jen odmena, ktera neni v samostatnem
zakladu. Prohlaseni a slevy se uplatni jednou. -/
theorem agreement_with_wage :
    let slip (signed : Bool) (earnings : List Int) :=
      let s := ({ payer := 1, month := 1, earnings, signed } : AgreementMonth).slipWithWage 30000 {}
      (s.gross, s.advance)
    [slip false [11999], slip false [12000], slip true [10000]] = [(4500, 4500), (6300, 6300), (6000, 3430)] := by decide +kernel

/-- § 6 odst. 12 v roce 2020: pojistne zamestnavatele z dohody vstupuje do zakladu jen spolu s odmenou. -/
theorem agreement_premium_2020 :
    let month (earnings : Int) : AgreementMonth :=
      { payer := 1, month := 1, earnings := [earnings], signed := false, employerPremium := 3400 }
    [10000, 10001].map (fun earnings => ((month earnings).slipWithWage 30000 {} p2020 10200).gross) = [6030, 8055] := by
  decide +kernel

attribute [law_rule] wageThresholdDivisor wageThresholdUnit wageThreshold separateWage wageForReturn separateWageTax
attribute [law_rule] agreementThreshold AgreementYear.threshold agreementThreshold2026 agreementWagePct agreementUnit agreementFromWage
  agreementWithholdingRate agreementInsured AgreementMonth.insured
  AgreementMonth.finalWithholding AgreementMonth.withheld AgreementMonth.slip
  AgreementMonth.slipWithWage agreementWages

end CzLaw.Zdp.Dpfo

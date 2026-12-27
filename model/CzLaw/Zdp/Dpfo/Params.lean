import CzLaw.Basic
import CzLaw.Quote

/-!
# CzLaw.Zdp.Dpfo.Params — parametry zdanovaciho obdobi a castky ze zakona

Dve skupiny cisel:

* **parametry roku** — prumerna a minimalni mzda; zakon na ne jen odkazuje (§ 21g)
  a jejich vysi stanovuji provadeci predpisy,
* **castky primo v zakone** — slevy, limity, procenta pausalnich vydaju. Pouzitelnost ve znenich vsech let hlida kontrola citaci.

Parametry mezd a castky podle ZDP vychazeji z prislusnych ustanoveni. Doslovny text je v `CzLaw.Zdp.Dpfo.Quotes` a overuje
ho `tools/check_quotes.py`. Tentyz skript hlida, ze hodnota kazde ciselne deklarace `law_rule`
v jeji citaci stoji. Deklarace odvozena z jinych (prumerna mzda, hranice sazby a bonusu) vlastni
cislo nenese.
-/

namespace CzLaw.Zdp.Dpfo

/-- Obdobi, pro ktera model obsahuje uplnou sadu pravidel a vyhlasenych parametru. -/
-- MODEL: [annual.period] pro jine zdanovaci obdobi neni sada pravidel zavedena.
inductive Period where
  | tax2020 | tax2021 | tax2022 | tax2023 | tax2024 | tax2025 | tax2026 | tax2027
  deriving Repr, DecidableEq

def Period.year : Period → Nat
  | .tax2020 => 2020
  | .tax2021 => 2021
  | .tax2022 => 2022
  | .tax2023 => 2023
  | .tax2024 => 2024
  | .tax2025 => 2025
  | .tax2026 => 2026
  | .tax2027 => 2027

instance : LawPeriod Period := ⟨Period.year⟩

/-- Obdobi, ve kterem uz plati zmeny ZDP ucinne od 1. 1. 2027 (zakon c. 180/2026 Sb.). -/
def Period.from2027 : Period → Bool
  | .tax2027 => true
  | .tax2020 | .tax2021 | .tax2022 | .tax2023 | .tax2024 | .tax2025 | .tax2026 => false

/-- Obdobi se slevou na studenta a se slevou za umisteni ditete. V letech 2024 az 2026 je zakon neznal. -/
def Period.studyAndPreschool : Period → Bool
  | .tax2024 | .tax2025 | .tax2026 => false
  | .tax2020 | .tax2021 | .tax2022 | .tax2023 | .tax2027 => true

/-- Predpoklad pro rok, jehoz parametry vyhlaseny nejsou. Neni pravidlem, zadna jeho hodnota proto nenese
`law_rule` ani citaci. Castky jsou nezaporne uz podle typu, takze obecne vety plati i pro vypocet s predpokladem. -/
-- MODEL: [estimate.assumption] rok bez vyhlasenych parametru se pocita podle pravidel posledniho zavedeneho obdobi a zadanych mezd.
structure Assumption where
  /-- Rok, pro ktery predpoklad plati. -/
  year : Nat
  /-- Predpokladana prumerna mzda podle § 21g odst. 2. -/
  averageWage : Nat
  /-- Predpokladana minimalni mzda k pocatku roku. -/
  minimumWage : Nat
  /-- Predpokladany rozhodny prijem dohody o provedeni prace. -/
  agreementThreshold : Nat
  deriving Repr, DecidableEq

/-- Pravidla obdobi a parametry roku: vyhlasene, nebo zadane predpokladem. -/
structure Params where
  period : Period
  assumed : Option Assumption := none
  deriving Repr, DecidableEq

def p2020 : Params := { period := .tax2020 }
def p2021 : Params := { period := .tax2021 }
def p2022 : Params := { period := .tax2022 }
def p2023 : Params := { period := .tax2023 }
def p2024 : Params := { period := .tax2024 }
def p2025 : Params := { period := .tax2025 }
def p2026 : Params := { period := .tax2026 }
def p2027 : Params := { period := .tax2027 }

/-- Rok vypoctu: rok vyhlaseneho obdobi, nebo rok predpokladu. -/
def Params.year (p : Params) : Nat := (p.assumed.map (·.year)).getD p.period.year

def Params.all : List Params := [p2020, p2021, p2022, p2023, p2024, p2025, p2026, p2027]

/-- Vypocet vyhlaseneho obdobi. Prechodne ustanoveni vazane na kalendarni rok se na rok
s predpokladem nepouzije, i kdyz prebira pravidla tohoto obdobi. -/
def Params.is (p : Params) (period : Period) : Bool := p.assumed.isNone && p.period == period

/-- Vypocet s vyhlasenymi parametry. Podminku nese jen veta, ktera zavisi na cislech konkretnich let. Ostatni vety plati
i pro vypocet s predpokladem. -/
class Params.Enacted (p : Params) : Prop where
  assumed : p.assumed = none

instance : p2020.Enacted := ⟨rfl⟩
instance : p2021.Enacted := ⟨rfl⟩
instance : p2022.Enacted := ⟨rfl⟩
instance : p2023.Enacted := ⟨rfl⟩
instance : p2024.Enacted := ⟨rfl⟩
instance : p2025.Enacted := ⟨rfl⟩
instance : p2026.Enacted := ⟨rfl⟩
instance : p2027.Enacted := ⟨rfl⟩

/-- Vypocet bez predpokladu je vypoctem nektereho vyhlaseneho obdobi. -/
theorem Params.enacted_cases (p : Params) [h : p.Enacted] : p = p2020 ∨ p = p2021 ∨ p = p2022 ∨ p = p2023 ∨ p = p2024 ∨ p = p2025 ∨ p = p2026 ∨ p = p2027 := by
  obtain ⟨period, assumed⟩ := p
  have := h.assumed
  subst this
  cases period <;> simp [p2020, p2021, p2022, p2023, p2024, p2025, p2026, p2027]

theorem Params.mem_all (p : Params) [p.Enacted] : p ∈ Params.all := by
  rcases p.enacted_cases with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> decide

/-- Rozbor vyhlasenych obdobi v dukazu vety, ktera plati po jednotlivych rocich. -/
macro "enacted_cases " p:ident : tactic =>
  `(tactic| (obtain h | h | h | h | h | h | h | h := Params.enacted_cases $p <;> subst h))

def Params.ofYear? (year : Nat) : Option Params :=
  Params.all.find? (fun p => p.year == year)

/-- Obdobi se znamou prumernou mzdou pro vypocet zaloh. -/
inductive WageYear where
  | y2020 | y2021 | y2022 | y2023 | y2024 | y2025 | y2026 | y2027
  deriving Repr, DecidableEq

instance : LawPeriod WageYear := ⟨fun | .y2020 => 2020 | .y2021 => 2021 | .y2022 => 2022 | .y2023 => 2023 | .y2024 => 2024 | .y2025 => 2025 | .y2026 => 2026 | .y2027 => 2027⟩

def Period.wageYear : Period → WageYear
  | .tax2020 => .y2020
  | .tax2021 => .y2021
  | .tax2022 => .y2022
  | .tax2023 => .y2023
  | .tax2024 => .y2024
  | .tax2025 => .y2025
  | .tax2026 => .y2026
  | .tax2027 => .y2027

def Params.wageYear (p : Params) : WageYear := p.period.wageYear

/-- § 1 odst. 1 narizeni vlady c. 260/2019 Sb., c. 381/2020 Sb., c. 356/2021 Sb., c. 290/2022 Sb., c. 286/2023 Sb., c. 282/2024 Sb., c. 365/2025 Sb. a c. 177/2026 Sb.: vseobecny vymerovaci zaklad. -/
def WageYear.assessmentBase : WageYear → Int
  | .y2020 => 32510
  | .y2021 => 34766
  | .y2022 => 36119
  | .y2023 => 38294
  | .y2024 => 40638
  | .y2025 => 43682
  | .y2026 => 46278
  | .y2027 => 48900

/-- § 1 odst. 2 prislusneho narizeni: prepocitaci koeficient pro prislusne obdobi. -/
def WageYear.conversionCoefficient : WageYear → Rat
  | .y2020 => 10715 / 10000
  | .y2021 => 10194 / 10000
  | .y2022 => 10773 / 10000
  | .y2023 => 10530 / 10000
  | .y2024 => 10819 / 10000
  | .y2025 => 10658 / 10000
  | .y2026 => 10581 / 10000
  | .y2027 => 10565 / 10000

/-- § 23b odst. 4 zakona c. 589/1992 Sb.: prumerna mzda pro zalohy daneho roku. -/
def WageYear.averageWage (y : WageYear) : Int := (y.assessmentBase * y.conversionCoefficient).ceil

/-- § 1 odst. 1 narizeni vlady pro rok pouziti: parametr rocni DPFO. -/
def Params.assessmentBase (p : Params) : Int := p.wageYear.assessmentBase

/-- § 1 odst. 2 narizeni vlady pro rok pouziti: parametr rocni DPFO. -/
def Params.conversionCoefficient (p : Params) : Rat := p.wageYear.conversionCoefficient

attribute [law_rule] WageYear.assessmentBase WageYear.conversionCoefficient WageYear.averageWage

/-- § 21g odst. 2 ZDP a § 23b odst. 4 zakona c. 589/1992 Sb.: soucin vseobecneho vymerovaciho
zakladu a prepocitaciho koeficientu, zaokrouhleny na cele Kc nahoru. Predpoklad jej nahrazuje. -/
def Params.averageWage (p : Params) : Int :=
  match p.assumed with
  | some a => a.averageWage
  | none => (p.assessmentBase * p.conversionCoefficient).ceil

/-- Soucin z narizeni vlady neni v zadnem roce zaporny. -/
theorem Params.wageProduct_nonneg (p : Params) : 0 ≤ p.assessmentBase * p.conversionCoefficient := by
  simp only [Params.assessmentBase, Params.conversionCoefficient]
  cases p.wageYear <;> decide +kernel

/-- Prumerna mzda neni zaporna, at je vyhlasena, nebo predpokladana. -/
theorem Params.averageWage_nonneg (p : Params) : 0 ≤ p.averageWage := by
  unfold Params.averageWage
  split
  · exact Int.natCast_nonneg _
  · exact ceil_nonneg p.wageProduct_nonneg

/-- § 21g odst. 1, § 2 narizeni vlady c. 567/2006 Sb. a sdeleni MPSV c. 286/2024 Sb., c. 356/2025 Sb. a c. 171/2026 Sb. k pocatku obdobi. -/
def Period.minimumWage : Period → Int
  | .tax2020 => 14600
  | .tax2021 => 15200
  | .tax2022 => 16200
  | .tax2023 => 17300
  | .tax2024 => 18900
  | .tax2025 => 20800
  | .tax2026 => 22400
  | .tax2027 => 24900

/-- Obdobi, pro ktera se minimalni mzda vyhlasuje podle vzorce ze zakoniku prace. Drive ji urcila vlada primo castkou. -/
inductive MinimumWageYear where
  | y2025 | y2026 | y2027
  deriving Repr, DecidableEq

instance : LawPeriod MinimumWageYear := ⟨fun | .y2025 => 2025 | .y2026 => 2026 | .y2027 => 2027⟩

/-- § 111 odst. 7 pism. a) zakoniku prace a sdeleni MF c. 251/2024 Sb., c. 312/2025 Sb. a c. 150/2026 Sb.: predikce prumerne hrube
mesicni mzdy na dany rok. -/
def MinimumWageYear.forecast : MinimumWageYear → Int
  | .y2025 => 49233
  | .y2026 => 51497
  | .y2027 => 55627

/-- § 111 odst. 9 zakoniku prace a narizeni vlady c. 285/2024 Sb. a c. 164/2026 Sb.: koeficient pro vypocet minimalni mzdy. -/
def MinimumWageYear.coefficient : MinimumWageYear → Rat
  | .y2025 => 0.422
  | .y2026 => 0.434
  | .y2027 => 0.446

/-- § 111 odst. 3 zakoniku prace: zaokrouhleni na cele stokoruny. -/
def minimumWageUnit : Int := 100

/-- § 111 odst. 3 zakoniku prace: zaokrouhleni minimalni mzdy nahoru. -/
def roundMinimumWage (amount : Rat) : Int := (amount / minimumWageUnit).ceil * minimumWageUnit

/-- § 111 odst. 3 a 8 zakoniku prace: predikce krat koeficient, nejmene vsak naposledy vyhlasena castka. -/
def minimumWageFrom (previous forecast : Int) (coefficient : Rat) : Int :=
  max previous (roundMinimumWage (forecast * coefficient))

attribute [law_rule] MinimumWageYear.forecast MinimumWageYear.coefficient minimumWageUnit roundMinimumWage minimumWageFrom

/-- § 111 odst. 3, 7 a 8 zakoniku prace: minimalni mzda vyhlasena sdelenim MPSV se rovna vzorci z vyhlasene predikce a
koeficientu. Pred zaokrouhlenim vychazi 20 776,33 Kc, 22 349,70 Kc a 24 809,64 Kc. -/
theorem minimumWage_from_forecast :
    Period.minimumWage .tax2025 = minimumWageFrom (Period.minimumWage .tax2024) MinimumWageYear.y2025.forecast MinimumWageYear.y2025.coefficient ∧
    Period.minimumWage .tax2026 = minimumWageFrom (Period.minimumWage .tax2025) MinimumWageYear.y2026.forecast MinimumWageYear.y2026.coefficient ∧
    Period.minimumWage .tax2027 = minimumWageFrom (Period.minimumWage .tax2026) MinimumWageYear.y2027.forecast MinimumWageYear.y2027.coefficient := by
  decide +kernel

/-- § 111 odst. 8 zakoniku prace: minimalni mzda mezi roky neklesne ani pri nizsi predikci nebo koeficientu. -/
theorem minimumWageFrom_ge (previous forecast : Int) (coefficient : Rat) :
    previous ≤ minimumWageFrom previous forecast coefficient := by unfold minimumWageFrom; omega

/-- § 21g odst. 1: minimalni mzda k pocatku obdobi. Predpoklad ji nahrazuje. -/
def Params.minimumWage (p : Params) : Int :=
  match p.assumed with
  | some a => a.minimumWage
  | none => p.period.minimumWage

/-- Prumerna mzda podle § 23b odst. 4 zakona c. 589/1992 Sb. a narizeni c. 260/2019 Sb. -/
theorem averageWage2020 : p2020.averageWage = 34835 := by decide +kernel

/-- Prumerna mzda podle § 23b odst. 4 zakona c. 589/1992 Sb. a narizeni c. 381/2020 Sb. -/
theorem averageWage2021 : p2021.averageWage = 35441 := by decide +kernel

/-- Prumerna mzda podle § 23b odst. 4 zakona c. 589/1992 Sb. a narizeni c. 356/2021 Sb. -/
theorem averageWage2022 : p2022.averageWage = 38911 := by decide +kernel

/-- Prumerna mzda podle § 23b odst. 4 zakona c. 589/1992 Sb. a narizeni c. 290/2022 Sb. -/
theorem averageWage2023 : p2023.averageWage = 40324 := by decide +kernel

/-- Prumerna mzda podle § 23b odst. 4 zakona c. 589/1992 Sb. a narizeni c. 286/2023 Sb. -/
theorem averageWage2024 : p2024.averageWage = 43967 := by decide +kernel

/-- Prumerna mzda podle § 23b odst. 4 zakona c. 589/1992 Sb. a narizeni c. 282/2024 Sb. -/
theorem averageWage2025 : p2025.averageWage = 46557 := by decide +kernel

/-- Prumerna mzda pro rok 2026 podle § 23b odst. 4 zakona c. 589/1992 Sb.: 46 278 Kc × 1,0581
= 48 966,7518 Kc, po zaokrouhleni na cele Kc nahoru 48 967 Kc. -/
theorem averageWage2026 : p2026.averageWage = 48967 := by decide +kernel

/-- Prumerna mzda pro rok 2027 podle narizeni vlady c. 177/2026 Sb.: 48 900 Kc × 1,0565 = 51 662,85 Kc,
po zaokrouhleni na cele Kc nahoru 51 663 Kc. -/
theorem averageWage2027 : p2027.averageWage = 51663 := by decide +kernel

/-! ## § 16 — sazby -/

/-- § 16 a § 16a: pro solidarni zvyseni v roce 2020 a sazbu 23 % do konce roku 2023 plati
48nasobek prumerne mzdy, pote 36nasobek. -/
def rateThresholdMultiple : Period → Int
  | .tax2020 | .tax2021 | .tax2022 | .tax2023 => 48
  | _ => 36
/-- § 16 odst. 1 pism. a): sazba dolniho pasma. -/
def rateBasic : Int := 15
/-- § 16 odst. 1 pism. b): sazba horniho pasma. -/
def rateHigh : Int := 23

/-- Hranice 23% pasma pro dane obdobi. -/
def rateThreshold (p : Params) : Int := rateThresholdMultiple p.period * p.averageWage

theorem rateThreshold2026 : rateThreshold p2026 = 1762812 := by decide +kernel

/-! ## § 7 odst. 7 a § 9 odst. 4 — pausalni vydaje -/

/-- § 7 odst. 7 pism. a): 80 %, nejvyse 1 600 000 Kc. -/
def flatCraftPct : Nat := 80
/-- § 7 odst. 7 pism. a): strop vydaju za obdobi. -/
def flatCraftCap : Int := 1600000
/-- § 7 odst. 7 pism. b): 60 %, nejvyse 1 200 000 Kc. -/
def flatTradePct : Nat := 60
/-- § 7 odst. 7 pism. b): strop vydaju za obdobi. -/
def flatTradeCap : Int := 1200000
/-- § 7 odst. 7 pism. c): 30 %, nejvyse 600 000 Kc. -/
def flatBizRentPct : Nat := 30
/-- § 7 odst. 7 pism. c): strop vydaju za obdobi. -/
def flatBizRentCap : Int := 600000
/-- § 7 odst. 7 pism. d): 40 %, nejvyse 800 000 Kc. -/
def flatOtherPct : Nat := 40
/-- § 7 odst. 7 pism. d): strop vydaju za obdobi. -/
def flatOtherCap : Int := 800000
/-- § 9 odst. 4: 30 %, nejvyse 600 000 Kc. -/
def flatRentPct : Nat := 30
/-- § 9 odst. 4: strop vydaju z najmu. -/
def flatRentCap : Int := 600000

/-! ## Osvobozeni s limitem -/

/-- § 4 odst. 1 pism. t): prijmy z prevodu cennych papiru, pokud jejich uhrn nepresahne
100 000 Kc. -/
def securitiesExemptLimit : Int := 100000
/-- § 4 odst. 1 pism. zj): prijmy z prevodu kryptoaktiv, pokud jejich uhrn nepresahne
100 000 Kc. -/
def cryptoExemptLimit : Int := 100000
/-- § 10 odst. 3 pism. a): modelovany bezny prilezitostny prijem pism. a), pokud uhrn nepresahne
50 000 Kc. -/
def otherIncomeExemptLimit : Period → Int
  | .tax2020 | .tax2021 | .tax2022 | .tax2023 => 30000
  | _ => 50000

/-! ## § 15 — nezdanitelne casti zakladu dane -/

/-- § 15 odst. 1: dary se odecitaji, pokud presahnou 2 % zakladu dane nebo cini aspon
1 000 Kc. -/
def giftMinPct : Int := 2
/-- § 15 odst. 1: minimalni uhrn bez ohledu na procentni hranici. -/
def giftMinAmount : Int := 1000
/-- § 15 odst. 1, zakon c. 39/2021 Sb. a § 1 odst. 1 zakona c. 128/2022 Sb.: zvyseny strop do roku 2026. Od roku 2027 plati
§ 15 odst. 1 ZDP: nejvyse 15 % ze zakladu dane. -/
def Period.giftMaxPct : Period → Nat
  | .tax2020 | .tax2021 | .tax2022 | .tax2023 | .tax2024 | .tax2025 | .tax2026 => 30
  | .tax2027 => 15
/-- § 15 odst. 1, zakon c. 39/2021 Sb. a § 1 odst. 1 zakona c. 128/2022 Sb.: strop podle obdobi. -/
def Params.giftMaxPct (p : Params) : Nat := p.period.giftMaxPct
theorem giftMaxPct2020 : p2020.giftMaxPct = 30 := rfl
theorem giftMaxPct2021 : p2021.giftMaxPct = 30 := rfl
theorem giftMaxPct2022 : p2022.giftMaxPct = 30 := rfl
theorem giftMaxPct2023 : p2023.giftMaxPct = 30 := rfl
theorem giftMaxPct2024 : p2024.giftMaxPct = 30 := rfl
theorem giftMaxPct2025 : p2025.giftMaxPct = 30 := rfl
theorem giftMaxPct2026 : p2026.giftMaxPct = 30 := rfl
theorem giftMaxPct2027 : p2027.giftMaxPct = 15 := rfl
/-- § 15 odst. 4: uroky z uveru na bydleni nejvyse 150 000 Kc za domacnost. -/
def mortgageInterestCap : Int := 150000
/-- § 15 odst. 4 ZDP pred rokem 2021 a cl. IV body 3 a 4 zakona c. 386/2020 Sb. -/
def legacyMortgageCap : Int := 300000
/-- § 15 odst. 6: produkty sporeni na stari a pojisteni dlouhodobe pece nejvyse 48 000 Kc. -/
def retirementCap : Int := 48000

/-- § 15 odst. 5 a 6 do konce roku 2023: samostatny strop pro kazdy ze dvou odpoctu. -/
def individualSavingsCap : Int := 24000

/-! ## § 35ba az 35be — slevy na dani -/

/-- § 35ba odst. 1 pism. a): zakladni sleva na poplatnika. -/
def creditTaxpayer : Int := 30840
/-- § 35ba odst. 1 pism. a) v roce 2021. -/
def creditTaxpayer2021 : Int := 27840

/-- § 35ba odst. 1 pism. a) v roce 2020. -/
def creditTaxpayer2020 : Int := 24840

/-- § 16a a § 38ha v roce 2020: sazba solidarniho zvyseni dane a zalohy. -/
def solidarityRate : Int := 7

/-- § 35c odst. 3 v roce 2020: maximalni rocni bonus. -/
def annualBonusMaximum : Int := 60300

/-- Rok s povinnym pojistnym v zakladu § 6 a solidarnim zvysenim dane. -/
def Params.superGross (p : Params) : Bool := p.period == .tax2020

/-- § 35ba odst. 1 pism. a): zakladni sleva podle roku. -/
def taxpayerCredit (p : Params) : Int :=
  if p.superGross then creditTaxpayer2020 else if p.period.year == 2021 then creditTaxpayer2021 else creditTaxpayer
/-- § 35bb odst. 1: sleva na manzela (dvojnasobek pri prukazu ZTP/P). -/
def creditSpouse : Int := 24840
/-- § 35bb odst. 2 pism. b): vlastni prijem manzela nejvyse 68 000 Kc. -/
def spouseIncomeLimit : Int := 68000
/-- § 35ba odst. 1 pism. c): zakladni sleva na invaliditu (1. a 2. stupen). -/
def creditInvalidity12 : Int := 2520
/-- § 35ba odst. 1 pism. d): rozsirena sleva na invaliditu (3. stupen). -/
def creditInvalidity3 : Int := 5040
/-- § 35ba odst. 1 pism. e): sleva na drzitele prukazu ZTP/P. -/
def creditZtpp : Int := 16140
/-- § 35bc odst. 1 od roku 2027, § 35ba odst. 1 pism. f) do konce roku 2023: sleva na studenta. -/
def creditStudent : Int := 4020
/-- § 35be odst. 1 pism. a): nejvyssi sleva na evidenci trzeb. -/
def creditSalesRegistration : Int := 5000
/-- § 35be odst. 1 pism. b) a c): cast dilciho zakladu § 7, ktera musi presahnout zakladni slevu na poplatnika. -/
def salesRegistrationPct : Int := 15

/-! ## § 35c — danove zvyhodneni na dite -/

/-- § 35c odst. 1: 15 204 Kc na prvni, 22 320 Kc na druhe, 27 840 Kc na treti a dalsi dite. -/
def childFirst : Int := 15204
/-- § 35c odst. 1: druhe vyzivovane dite. -/
def childSecond : Int := 22320
/-- § 35c odst. 1: treti a kazde dalsi vyzivovane dite. -/
def childThird : Int := 27840
/-- § 35c odst. 1 pred novelou c. 285/2021 Sb. a cl. IV bod 1 novely: druhe dite. -/
def earlierSecond : Int := 19404
/-- § 35c odst. 1 pred novelou c. 285/2021 Sb. a cl. IV bod 1 novely: dalsi dite. -/
def earlierThird : Int := 24204
/-- § 35c odst. 3: danovy bonus lze uplatnit, cini-li aspon 100 Kc. -/
def bonusMin : Int := 100
/-- § 35c odst. 4: bonus jen pri prijmu podle § 6 nebo 7 aspon 6nasobku minimalni mzdy. -/
def bonusIncomeMultiple : Int := 6

/-- § 35c odst. 4: sestinasobek minimalni mzdy. -/
def bonusIncomeThreshold (p : Params) : Int := bonusIncomeMultiple * p.minimumWage

theorem bonusIncomeThreshold2026 : bonusIncomeThreshold p2026 = 134400 := by decide

/-! ## § 38b — minimalni vyse dane -/

/-- § 38b: dan se nepredepise, nepresahne-li 200 Kc. -/
def unassessedTaxLimit : Int := 200
/-- § 38b: dan se nepredepise ani pri celkovych zdanitelnych prijmech nejvyse 50 000 Kc. -/
def unassessedIncomeLimit : Int := 50000

/-- § 38b a § 38g odst. 1 do roku 2022: mez pro predepsani male dane i podani priznani. -/
def earlierIncomeLimit : Int := 15000

attribute [law_rule]
  Params.assessmentBase Params.averageWage Params.conversionCoefficient Params.giftMaxPct
  Period.giftMaxPct Period.minimumWage Params.minimumWage averageWage2020 averageWage2021 averageWage2022 averageWage2023 averageWage2024 averageWage2025 averageWage2026 averageWage2027 unassessedIncomeLimit earlierIncomeLimit unassessedTaxLimit
  bonusIncomeMultiple bonusMin childFirst creditInvalidity12 creditInvalidity3 creditSpouse
  creditTaxpayer creditTaxpayer2020 creditTaxpayer2021 taxpayerCredit solidarityRate annualBonusMaximum earlierSecond earlierThird creditZtpp cryptoExemptLimit flatBizRentPct flatCraftPct flatOtherPct
  flatRentPct flatTradePct legacyMortgageCap mortgageInterestCap otherIncomeExemptLimit p2020 p2021 p2022 p2023 p2024 p2025 p2026 p2027
  rateBasic rateHigh individualSavingsCap creditStudent creditSalesRegistration salesRegistrationPct retirementCap securitiesExemptLimit spouseIncomeLimit

attribute [law_rule] rateThresholdMultiple rateThreshold flatCraftCap flatTradeCap flatBizRentCap
  flatOtherCap flatRentCap giftMinPct giftMinAmount childSecond childThird bonusIncomeThreshold

end CzLaw.Zdp.Dpfo

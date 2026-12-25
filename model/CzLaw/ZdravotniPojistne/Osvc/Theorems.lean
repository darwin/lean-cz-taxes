import CzLaw.ZdravotniPojistne.Osvc.Advances
import CzLaw.Zdp.Dpfo.Theorems

/-!
# CzLaw.ZdravotniPojistne.Osvc.Theorems — vlastnosti rocniho pojistneho OSVC

Obecne vety plati pro kazde obdobi modelu, kazdy pocet mesicu s minimem a kazdy danovy zaklad,
tedy i pro ztratu. Cast o roce 2026 overuje castky proti zverejnenym udajum a proti syntetickym
variantam z `examples/`.
-/

namespace CzLaw.ZdravotniPojistne.Osvc

open CzLaw.Zdp.Dpfo (Params Taxpayer SelfEmployed p2020 p2021 p2022 p2023 p2024 p2025 p2026 partial7 cash cashAfterPremiums
  partial7_flat_le_actual_iff)
open DanovyRad.Deadlines (dayOf ymd)

/-! ## Prumerna mzda -/

/-- § 3a odst. 2 urcuje prumernou mzdu stejnym vypoctem jako § 23b odst. 4 zakona c. 589/1992 Sb.,
na ktery odkazuje § 21g odst. 2 ZDP. Obe castky se proto v kazdem obdobi shoduji. -/
theorem averageWage_eq (p : Params) [p.Enacted] : averageWage p = p.averageWage := rfl

/-! ## Minimalni vymerovaci zaklad podle mesicu -/

private theorem annualMinimumBase_nonneg (p : Params) [p.Enacted] : 0 ≤ annualMinimumBase p := by
  enacted_cases p <;> decide +kernel

/-- § 3a odst. 4: pomerna cast odpovida 50 % prumerne mzdy za kazdy mesic s minimem. Stejne pocita
radek 9 prehledu pro zdravotni pojistovnu. -/
theorem minimumBase_monthly (p : Params) [p.Enacted] {m : Nat} (h : m ≤ 12) :
    minimumBase p m = m * percent minimumWagePct (averageWage p) := by
  simp only [minimumBase, annualMinimumBase, minimumMultiple, Nat.min_eq_left h, Rat.natCast_ofNat]
  grind

/-- § 3a odst. 2: minimum ve vsech dvanacti mesicich da cely minimalni vymerovaci zaklad. -/
theorem minimumBase_full_year (p : Params) [p.Enacted] : minimumBase p 12 = annualMinimumBase p := by
  simp only [minimumBase, Nat.min_self, Rat.natCast_ofNat]
  grind

/-- § 3a odst. 3: neplati-li minimum v zadnem mesici, je minimalni vymerovaci zaklad nulovy. -/
theorem minimumBase_zero (p : Params) [p.Enacted] : minimumBase p 0 = 0 := by
  simp only [minimumBase, Nat.zero_min, Rat.natCast_ofNat]
  grind

/-- Vic nez dvanact mesicu rozhodne obdobi nema, vyssi pocet proto minimum nezvysi. -/
theorem minimumBase_capped (p : Params) [p.Enacted] {m : Nat} (h : 12 ≤ m) : minimumBase p m = annualMinimumBase p := by
  rw [← minimumBase_full_year]
  simp only [minimumBase, Nat.min_eq_right h, Nat.min_self]

/-- Kazdy dalsi mesic s minimem minimalni vymerovaci zaklad nesnizi. -/
theorem minimumBase_mono (p : Params) [p.Enacted] {m m' : Nat} (h : m ≤ m') : minimumBase p m ≤ minimumBase p m' := by
  have months : ((min m 12 : Nat) : Rat) ≤ ((min m' 12 : Nat) : Rat) :=
    Rat.natCast_le_natCast.mpr (by omega)
  have step := Rat.mul_le_mul_of_nonneg_left months (annualMinimumBase_nonneg p)
  unfold minimumBase
  grind

/-- § 3a odst. 2: neni-li vymerovaci zaklad vyssi nez minimalni, odvadi se pojistne z minimalniho. -/
theorem premiumBase_of_le_minimum (p : Params) [p.Enacted] (m : Nat) {b : Rat} (h : assessmentBase b ≤ minimumBase p m) :
    premiumBase p m b = minimumBase p m := by
  unfold premiumBase
  grind

/-- **Pod hranici minima uz nizsi zaklad pojistne nesnizi.** Dva danove zaklady, jejichz polovina
nepresahne minimalni vymerovaci zaklad, vedou pri stejnem poctu mesicu ke stejnemu pojistnemu. -/
theorem premiumFor_const_below_minimum (p : Params) [p.Enacted] (m : Nat) {b b' : Rat}
    (h : assessmentBase b ≤ minimumBase p m) (h' : assessmentBase b' ≤ minimumBase p m) :
    premiumFor p m b = premiumFor p m b' := by
  simp only [premiumFor, premiumBase_of_le_minimum p m h, premiumBase_of_le_minimum p m h']

/-- Pojistne neklesne pod pojistne z minimalniho vymerovaciho zakladu. -/
theorem premiumFor_ge_minimum (p : Params) [p.Enacted] (m : Nat) (b : Rat) :
    (percent ratePct (minimumBase p m)).ceil ≤ premiumFor p m b := by
  apply ceil_mono
  simp only [premiumBase, percent, ratePct]
  grind

/-! ## Zavislost na danovem zakladu a na poctu mesicu -/

/-- Pojistne je neklesajici v danovem zakladu. -/
theorem premiumFor_mono (p : Params) [p.Enacted] (m : Nat) {b b' : Rat} (h : b ≤ b') :
    premiumFor p m b ≤ premiumFor p m b' := by
  apply ceil_mono
  simp only [premiumBase, assessmentBase, percent, ratePct, baseSharePct]
  grind

/-- Dalsi mesic s minimem pojistne nesnizi. -/
theorem premiumFor_mono_months (p : Params) [p.Enacted] {m m' : Nat} (h : m ≤ m') (b : Rat) :
    premiumFor p m b ≤ premiumFor p m' b := by
  apply ceil_mono
  have := minimumBase_mono p h
  simp only [premiumBase, percent, ratePct]
  grind

/-- Prirustek pojistneho neprekroci 13,5 % z poloviny prirustku danoveho zakladu, zaokrouhleno na
cele koruny nahoru. -/
theorem premiumFor_marginal (p : Params) [p.Enacted] (m : Nat) {b b' : Rat} (h : b ≤ b') :
    premiumFor p m b' - premiumFor p m b ≤ (percent ratePct (assessmentBase (b' - b))).ceil := by
  have upper := @Rat.le_ceil (percent ratePct (premiumBase p m b))
  have step := @Rat.le_ceil (percent ratePct (assessmentBase (b' - b)))
  have bound : premiumFor p m b' ≤ premiumFor p m b + (percent ratePct (assessmentBase (b' - b))).ceil := by
    apply Rat.ceil_le_iff.mpr
    rw [Rat.intCast_add]
    simp only [premiumFor, premiumBase, assessmentBase, percent, ratePct, baseSharePct] at *
    grind
  omega

/-- Kazdych dalsich 1 000 Kc dilciho zakladu § 7 zvysi pojistne nejvyse o 68 Kc (6,75 %). -/
theorem premium_per_thousand (p : Params) [p.Enacted] (m : Nat) {b b' : Rat} (h : b ≤ b') (h' : b' ≤ b + 1000) :
    premiumFor p m b' - premiumFor p m b ≤ 68 := by
  have step := premiumFor_marginal p m h
  have cap : (percent ratePct (assessmentBase (b' - b))).ceil ≤ 68 := by
    apply Rat.ceil_le_iff.mpr
    simp only [assessmentBase, percent, ratePct, baseSharePct]
    grind
  omega

/-- Bez upravy pri zmene zpusobu uplatnovani vydaju je zakladem v kazdem roce dilci zaklad § 7. -/
theorem incomeBase_eq_partial7 (p : Params) (t : Taxpayer) (unchanged : t.selfEmployed.transition = none) :
    incomeBase p t = partial7 t := by
  have none : t.selfEmployed.transitionAdjustment = 0 := by simp only [CzLaw.Zdp.Dpfo.SelfEmployed.transitionAdjustment, unchanged]
  simp only [incomeBase, partial7, none]
  split <;> grind

/-- § 3a odst. 1: od roku 2021 vstupuje do pojistneho cely dilci zaklad § 7. Za rok 2020 v nem uprava podle
§ 23 odst. 8 ZDP neni, pojistne se od pojistneho z dilciho zakladu lisi prave o ni. -/
theorem incomeBase_by_year (p : Params) (t : Taxpayer) :
    incomeBase p t = if p.year = 2020 then partial7 t - t.selfEmployed.transitionAdjustment else partial7 t := by
  simp only [incomeBase, partial7]
  split <;> grind

/-- Uprava o pohledavky 151 252 Kc zvysi za rok 2021 zaklad pro pojistne, za rok 2020 ne. -/
theorem incomeBase_example :
    let t : Taxpayer := { selfEmployed := { trade := 73795, mode := .actual, transition := some { receivables := 151252 } } }
    incomeBase p2020 t = 73795 ∧ incomeBase p2021 t = 225047 := by decide +kernel

/-- Zpusob vydaju, ktery da nizsi dilci zaklad § 7, neda vyssi pojistne. -/
theorem premium_flat_le_actual (p : Params) [p.Enacted] (m : Nat) (s : SelfEmployed)
    (h : s.actualExpenses ≤ s.flatExpenses) (unchanged : s.transition = none) :
    premium p m { selfEmployed := { s with mode := .flat } } ≤
    premium p m { selfEmployed := { s with mode := .actual } } :=
  premiumFor_mono p m <| by
    rw [incomeBase_eq_partial7 p _ unchanged, incomeBase_eq_partial7 p _ unchanged]
    exact (partial7_flat_le_actual_iff s unchanged).mpr h

/-! ## Bez minima -/

/-- § 3a odst. 3: bez minima se pojistne pocita z 50 % danoveho zakladu. -/
theorem premiumFor_without_minimum (p : Params) [p.Enacted] {b : Rat} (h : 0 ≤ b) :
    premiumFor p 0 b = (percent ratePct (assessmentBase b)).ceil := by
  have base : max (assessmentBase b) 0 = assessmentBase b := by
    simp only [assessmentBase, percent, baseSharePct]
    grind
  simp only [premiumFor, premiumBase, minimumBase_zero, base]

/-- Pri ztrate a bez minima je pojistne nulove. -/
theorem premiumFor_loss_without_minimum (p : Params) [p.Enacted] {b : Rat} (h : b ≤ 0) : premiumFor p 0 b = 0 := by
  have base : max (assessmentBase b) 0 = 0 := by
    simp only [assessmentBase, percent, baseSharePct]
    grind
  simp only [premiumFor, premiumBase, minimumBase_zero, base]
  decide +kernel

/-! ## Rok 2026 -/

/-- Minimalni vymerovaci zaklad pro rok 2026: 12 × 50 % × 48 967 Kc = 293 802 Kc. -/
theorem annualMinimumBase2026 : annualMinimumBase p2026 = 293802 := by decide +kernel

/-- V roce 2026 pripada na kazdy mesic s minimem 24 483,50 Kc. -/
theorem minimumBase2026 {m : Nat} (h : m ≤ 12) : minimumBase p2026 m = 24483.5 * m := by
  have monthly : percent minimumWagePct (averageWage p2026) = 24483.5 := by decide +kernel
  rw [minimumBase_monthly p2026 h, monthly]
  grind

/-- Kontrola proti castkam zverejnenym VZP pro rok 2026: mesicni minimalni vymerovaci zaklad
24 483,50 Kc a z nej minimalni mesicni zaloha 3 306 Kc. -/
theorem published_monthly_minimum_2026 :
    minimumBase p2026 1 = 24483.5 ∧ (percent ratePct (minimumBase p2026 1)).ceil = 3306 := by
  decide +kernel

/-- Minimalni vymerovaci zaklad se v roce 2026 uplatni prave do dilciho zakladu § 7 ve vysi
48 967 Kc za kazdy mesic s minimem, za cely rok tedy do 587 604 Kc. -/
theorem minimum_applies_iff_2026 {m : Nat} (h : m ≤ 12) (b : Rat) :
    premiumBase p2026 m b = minimumBase p2026 m ↔ b ≤ 48967 * m := by
  simp only [premiumBase, minimumBase2026 h, assessmentBase, percent, baseSharePct]
  grind

/-- Pod touto hranici plati OSVC v roce 2026 stejne pojistne jako pri nulovem zakladu. -/
theorem premium_at_minimum_2026 {m : Nat} (hm : m ≤ 12) {b : Rat} (h : b ≤ 48967 * m) :
    premiumFor p2026 m b = premiumFor p2026 m 0 := by
  have months : (0 : Rat) ≤ m := Rat.natCast_nonneg
  apply premiumFor_const_below_minimum <;>
    simp only [minimumBase2026 hm, assessmentBase, percent, baseSharePct] <;> grind

/-- Pojistne z minima v roce 2026 podle poctu mesicu s minimem, od zadneho po vsech dvanact. -/
theorem minimum_premium_by_months_2026 :
    (List.range 13).map (premiumFor p2026 · 0) =
      [0, 3306, 6611, 9916, 13222, 16527, 19832, 23137, 26443, 29748, 33053, 36358, 39664] := by
  decide +kernel

/-- Dvanact minimalnich mesicnich castek 3 306 Kc da 39 672 Kc, o 8 Kc vic nez rocni pojistne
z minima. Mesicni castka se zaokrouhluje zvlast, rocni pojistne jen jednou. -/
theorem monthly_minimum_exceeds_annual_2026 :
    12 * premiumFor p2026 1 0 - premiumFor p2026 12 0 = 8 := by decide +kernel

/-- **Pojistne z minima za cely rok 2026 cini 39 664 Kc** pro kazdy dilci zaklad § 7 do
587 604 Kc vcetne ztraty. -/
theorem premium_full_year_minimum_2026 {b : Rat} (h : b ≤ 587604) : premiumFor p2026 12 b = 39664 := by
  have zero : premiumFor p2026 12 0 = 39664 := by decide +kernel
  rw [← zero]
  exact premium_at_minimum_2026 (by decide) (by grind)

/-- Rocni pojistne OSVC s minimem po cely rok 2026 neklesne pod 39 664 Kc. -/
theorem premium_lower_bound_2026 (b : Rat) : 39664 ≤ premiumFor p2026 12 b := by
  have minimum : (percent ratePct (minimumBase p2026 12)).ceil = 39664 := by decide +kernel
  have := premiumFor_ge_minimum p2026 12 b
  omega

/-- Zaokrouhleni nahoru drzi pojistne 39 664 Kc jeste do dilciho zakladu 587 614 Kc. Prvni
vyssi pojistne vychazi pri 587 615 Kc. -/
theorem premium_first_increase_2026 :
    (∀ b : Rat, b ≤ 587614 → premiumFor p2026 12 b = 39664) ∧ premiumFor p2026 12 587615 = 39665 := by
  refine ⟨fun b h => ?_, by decide +kernel⟩
  have top : premiumFor p2026 12 587614 = 39664 := by decide +kernel
  have upper := premiumFor_mono p2026 12 h
  have lower := premium_lower_bound_2026 b
  omega

/-! ## Synteticke varianty z `examples/varianty.json` -/

/-- Zivnost s prijmy 1 500 000 Kc a vydajovym pausalem 60 %: dilci zaklad 600 000 Kc. -/
def tradeFlat : Taxpayer := { selfEmployed := { trade := 1500000 } }

/-- Tataz zivnost se skutecnymi vydaji 1 000 000 Kc: dilci zaklad 500 000 Kc. -/
def tradeActual : Taxpayer :=
  { selfEmployed := { trade := 1500000, mode := .actual, actualExpenses := 1000000 } }

/-- **S minimem po cely rok snizi vyssi skutecne vydaje pojistne jen o 836 Kc.** S pausalem se
pojistne pocita z vymerovaciho zakladu 300 000 Kc a cini 40 500 Kc. Se skutecnymi vydaji klesne
vymerovaci zaklad na 250 000 Kc, pod minimum 293 802 Kc, a pojistne cini 39 664 Kc. -/
theorem flat_vs_actual_2026 :
    (compute p2026 12 tradeFlat).premiumBase = 300000 ∧ premium p2026 12 tradeFlat = 40500 ∧
    (compute p2026 12 tradeActual).assessmentBase = 250000 ∧
    (compute p2026 12 tradeActual).premiumBase = 293802 ∧ premium p2026 12 tradeActual = 39664 := by
  decide +kernel

/-- **Bez minima se tytez vydaje projevi cele.** Plati-li vyjimka z minima po cely rok, napriklad
u statniho pojistence nebo u zamestnance, ktery ze zamestnani odvadi pojistne aspon z minimalniho
vymerovaciho zakladu, cini pojistne ze skutecnych vydaju 33 750 Kc a proti pausalu usetri 6 750 Kc. -/
theorem flat_vs_actual_without_minimum_2026 :
    premium p2026 0 tradeFlat = 40500 ∧ premium p2026 0 tradeActual = 33750 := by
  decide +kernel

/-- Cinnost zahajena v cervenci ma minimum v sesti mesicich: minimalni zaklad 146 901 Kc
a pojistne z nej 19 832 Kc. -/
theorem half_year_minimum_2026 :
    minimumBase p2026 6 = 146901 ∧ premiumFor p2026 6 0 = 19832 := by decide +kernel

/-- Varianty z `examples/` s peneznim tokem 1 500 000 Kc prijmu a 1 000 000 Kc plateb. Na dani
z prijmu usetri skutecne vydaje 15 000 Kc, po zapocteni pojistneho s minimem po cely rok
15 836 Kc. Bez minima zbude po dani a pojistnem o dalsich 5 914 Kc vic. -/
theorem flat_vs_actual_cash_2026 :
    cash p2026 tradeActual ⟨1500000, 1000000⟩ - cash p2026 tradeFlat ⟨1500000, 1000000⟩ = 15000 ∧
    cashAfterPremiums p2026 tradeFlat ⟨1500000, 1000000⟩ [premium p2026 12 tradeFlat] = 400340 ∧
    cashAfterPremiums p2026 tradeActual ⟨1500000, 1000000⟩ [premium p2026 12 tradeActual] = 416176 ∧
    cashAfterPremiums p2026 tradeActual ⟨1500000, 1000000⟩ [premium p2026 0 tradeActual] = 422090 := by
  decide +kernel

/-- § 2 a § 8: uz jediny haler nad hranici zvedne rocni pojistne i zalohu.
Vypocet nepouziva toleranci tisiciny z vyplnitelnych PDF. -/
theorem report_cent_boundary :
    let annual (x : Rat) := premiumFor CzLaw.Zdp.Dpfo.p2025 12 x
    let advance (x : Rat) := ordinaryAdvance p2026 true (some ⟨assessmentBase x, 12⟩)
    annual 800000 = 54000 ∧ advance 800000 = 4500 ∧
    annual (800000 + 1/100) = 54001 ∧ advance (800000 + 1/100) = 4501 ∧
    annual (800000 + 2/100) = 54001 ∧ advance (800000 + 15/100) = 4501 := by
  decide +kernel

/-! ## Zalohy a vyporadani -/

/-- § 7 odst. 2 a § 8 odst. 1 az 3 ve zneni do konce roku 2025. Zalohu neplati, kdo byl cely mesic neschopny prace, koho
zivi hlavne zamestnani, a zacinajici OSVC, za kterou plati i stat. Aspon z minima ji plati kazdy dalsi zacinajici
a pozdeji ten, pro koho minimum plati. -/
theorem advance_duty_until_2025 (p : Params) (h : p.period.year ≤ 2025) (minimum starting state job sick : Bool) :
    (advanceDuty p minimum starting state job sick = .exempt ↔ sick = true ∨ job = true ∨ starting = true ∧ state = true) ∧
    (advanceDuty p minimum starting state job sick = .withMinimum ↔
      sick = false ∧ job = false ∧ (starting = true ∧ state = false ∨ starting = false ∧ minimum = true)) := by
  unfold advanceDuty
  generalize p.period = q at h
  cases q <;> first | (exact absurd h (by decide)) | (cases minimum <;> cases starting <;> cases state <;> cases job <;> cases sick <;> decide)

/-- Od roku 2026 plati zalohu jen ten, pro koho plati minimum. Zacatek cinnosti ani zamestnani samy nerozhoduji. -/
theorem advance_duty_from_2026 (p : Params) (h : 2026 ≤ p.period.year) (minimum starting state job sick : Bool) :
    advanceDuty p minimum starting state job sick = if minimum = true ∧ sick = false then .withMinimum else .exempt := by
  unfold advanceDuty
  generalize p.period = q at h
  cases q <;> first | (exact absurd h (by decide)) | (cases minimum <;> cases sick <;> rfl)

/-- § 8 odst. 1 a 2: bez prehledu se plati z minima, 3 143 Kc v roce 2025 a 3 306 Kc v roce 2026. Prehled se zakladem
25 000 Kc na mesic da 3 375 Kc, prumer se pocita jen z mesicu s cinnosti. Bez minima se do roku 2025 plati z prehledu,
od roku 2026 nic. -/
theorem ordinary_advance_examples :
    let report (base : Rat) (worked : Nat) := some (PreviousReport.mk base worked)
    let advances (p : Params) (minimum : Bool) :=
      [none, report 120000 12, report 60000 6, report 300000 12, report 150000 6].map (ordinaryAdvance p minimum)
    advances p2025 true = [3143, 3143, 3143, 3375, 3375] ∧ advances p2025 false = [0, 1350, 1350, 3375, 3375] ∧
    advances p2026 true = [3306, 3306, 3306, 3375, 3375] ∧ advances p2026 false = [0, 0, 0, 0, 0] := by decide +kernel

/-- § 8 odst. 5 a 6: doplatek se zalohami da presne rocni pojistne. Zaporny doplatek je preplatek. -/
theorem advance_balance_settles (annual paid : Int) :
    paid + advanceBalance annual paid = annual ∧ (advanceBalance annual paid < 0 ↔ annual < paid) := by
  unfold advanceBalance; omega

/-- § 28c odst. 3 az 5: rozdil nad minimum slo odlozit jen za brezen az srpen 2020. -/
theorem postponed_months :
    [p2020, p2021, p2022, p2023, p2024, p2025, p2026].map (fun p => (List.range 13).filter (postponed p)) =
      [[3, 4, 5, 6, 7, 8], [], [], [], [], [], []] := by decide +kernel

/-- § 24 odst. 2: prehled za rok 2025 po papirovem priznani do 4. kvetna 2026 (1. kveten je svatek), po elektronickem
do 4. cervna, s poradcem do 3. srpna (1. srpen je sobota) a bez povinnosti podat priznani do 8. dubna.
Za rok 2020 stanovil § 28d vsem 2. srpen 2021. -/
theorem report_deadlines :
    ([(2026, 4, 1, false), (2026, 5, 4, false), (2026, 7, 1, false), (2026, 4, 1, true),
      (2021, 4, 1, false), (2021, 7, 1, false), (2021, 4, 1, true), (2022, 4, 1, true)] : List (Int × _ × _ × Bool)).map
        (fun (y, m, d, noReturn) => ymd (reportDeadline (dayOf y m d) noReturn).last) =
      [(2026, 5, 4), (2026, 6, 4), (2026, 8, 3), (2026, 4, 8), (2021, 8, 2), (2021, 8, 2), (2021, 8, 2), (2022, 4, 8)] ∧
    ymd (reportDeadline (dayOf 2021 4 1)).nominal = (2021, 8, 2) := by decide +kernel

/-- § 8 odst. 5 a § 24 odst. 2: doplatek do 8 dnu od prehledu. Po neuspesnem pausalnim rezimu se drivejsi podani pocita
k poslednimu dni lhuty. Za rok 2021 to byla lhuta pro priznani, a tak pozdejsi prehled plati ke dni podani. -/
theorem balance_due_examples :
    ymd (balanceDueDay (dayOf 2026 6 4)).last = (2026, 6, 12) ∧ ymd (balanceDueDay (dayOf 2026 3 10)).last = (2026, 3, 18) ∧
    ymd (balanceDueDay (dayOf 2026 3 10) (some (dayOf 2026 5 4))).last = (2026, 5, 12) ∧
    [dayOf 2022 3 10, dayOf 2022 4 15].map (fun d =>
      ymd (balanceDueDay d (some (failedFlatDay 2021 (dayOf 2022 4 1) (dayOf 2022 5 2)))).last) = [(2022, 4, 11), (2022, 4, 25)] ∧
    ymd (balanceDueDay (dayOf 2023 3 10) (some (failedFlatDay 2022 (dayOf 2023 4 3) (dayOf 2023 5 3)))).last = (2023, 5, 11) := by
  decide +kernel

end CzLaw.ZdravotniPojistne.Osvc

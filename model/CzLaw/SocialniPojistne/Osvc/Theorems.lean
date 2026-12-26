import CzLaw.SocialniPojistne.Osvc.Model
import CzLaw.Zdp.Dpfo.Estimate
import CzLaw.ZdravotniPojistne.Osvc.Theorems

/-!
# CzLaw.SocialniPojistne.Osvc.Theorems — vlastnosti duchodoveho pojistneho OSVC

Obecne vety plati pro kazde obdobi modelu i odhad dalsiho roku, oba druhy cinnosti, kazdy pocet
mesicu a kazdy danovy zaklad, tedy i pro ztratu. Cast o roce 2026 overuje presnou hranici ucasti
pri vedlejsi cinnosti, castky minimalniho a maximalniho pojistneho, minimalni zalohy a jejich
vyporadani podle zakona c. 90/2026 Sb. a synteticke varianty z `examples/`.
-/

namespace CzLaw.SocialniPojistne.Osvc

open CzLaw.Zdp.Dpfo (Params Taxpayer SelfEmployed p2023 p2024 p2025 p2026 p2027 partial7 cashAfterPremiums
  partial7_flat_le_actual_iff)
open CzLaw.ZdravotniPojistne.Osvc (tradeFlat tradeActual)

/-! ## Minimalni a maximalni vymerovaci zaklad -/

private theorem monthlyMinimumBase_nonneg (p : Params) (a : Activity) : 0 ≤ monthlyMinimumBase p a := by
  have wage := Rat.intCast_nonneg.mpr p.averageWage_nonneg
  cases a <;> exact ceil_nonneg (percent_nonneg Rat.natCast_nonneg wage)

private theorem maximumBase_nonneg (p : Params) : 0 ≤ maximumBase p :=
  Int.mul_nonneg (Int.natCast_nonneg _) p.averageWage_nonneg

private theorem decisiveTwelfth_nonneg (p : Params) : 0 ≤ decisiveTwelfth p := by
  have product := p.wageProduct_nonneg
  have annual : 0 ≤ annualDecisiveAmount p := by
    apply ceil_nonneg
    apply Rat.mul_nonneg (by decide +kernel)
    split
    · split
      · exact product
      · exact Rat.natCast_nonneg
    · exact product
  exact ceil_nonneg (by simp only [decisiveParts]; have := Rat.intCast_nonneg.mpr annual; grind)

theorem minimumBase_nonneg (p : Params) (a : Activity) (m : Nat) : 0 ≤ minimumBase p a m :=
  Int.mul_nonneg (Int.natCast_nonneg _) (monthlyMinimumBase_nonneg p a)

/-- § 5b odst. 2: na kazdy zapocteny mesic pripada nejnizsi mesicni vymerovaci zaklad. -/
theorem minimumBase_monthly (p : Params) (a : Activity) {m : Nat} (h : m ≤ 12) :
    minimumBase p a m = m * monthlyMinimumBase p a := by
  simp only [minimumBase, Nat.min_eq_left h]

/-- Bez zapocteneho mesice je minimalni vymerovaci zaklad nulovy. -/
theorem minimumBase_zero (p : Params) (a : Activity) : minimumBase p a 0 = 0 := by
  simp [minimumBase]

/-- Vic nez dvanact mesicu kalendarni rok nema, vyssi pocet proto minimum nezvysi. -/
theorem minimumBase_capped (p : Params) (a : Activity) {m : Nat} (h : 12 ≤ m) :
    minimumBase p a m = minimumBase p a 12 := by
  simp only [minimumBase, Nat.min_eq_right h, Nat.min_self]

/-- Kazdy dalsi mesic cinnosti minimalni vymerovaci zaklad nesnizi. -/
theorem minimumBase_mono (p : Params) (a : Activity) {m m' : Nat} (h : m ≤ m') :
    minimumBase p a m ≤ minimumBase p a m' := by
  unfold minimumBase
  exact Int.mul_le_mul_of_nonneg_right (by omega) (monthlyMinimumBase_nonneg p a)

/-! ## Ucast na pojisteni -/

/-- § 10 odst. 1 zakona c. 155/1995 Sb.: hlavni cinnost zaklada ucast pri kazdem zakladu. -/
theorem participates_main (p : Params) (m : Nat) (b : Rat) : participates p .main m b = true := rfl

/-- § 10 odst. 2 zakona c. 155/1995 Sb.: vedlejsi cinnost zaklada ucast, prave kdyz danovy zaklad
dosahne aspon rozhodne castky. -/
theorem participates_secondary_iff (p : Params) (m : Nat) (b : Rat) :
    participates p .secondary m b = true ↔ (decisiveAmount p m : Rat) ≤ b := by
  simp [participates]

/-- Vyssi danovy zaklad ucast na pojisteni nezrusi. -/
theorem participates_mono (p : Params) (a : Activity) (m : Nat) {b b' : Rat} (h : b ≤ b')
    (hp : participates p a m b = true) : participates p a m b' = true := by
  cases a with
  | main => rfl
  | secondary =>
    exact (participates_secondary_iff p m b').mpr
      (Rat.le_trans ((participates_secondary_iff p m b).mp hp) h)

/-- § 10 odst. 3 zakona c. 155/1995 Sb.: za cely rok vedlejsi cinnosti se rozhodna castka nesnizuje. -/
theorem decisiveAmount_full_year (p : Params) : decisiveAmount p 12 = annualDecisiveAmount p := by
  simp [decisiveAmount, decisiveParts]

/-- Kazdy dalsi mesic vedlejsi cinnosti rozhodnou castku nesnizi. -/
theorem decisiveAmount_mono (p : Params) {m m' : Nat} (h : m ≤ m') :
    decisiveAmount p m ≤ decisiveAmount p m' := by
  have step : ((12 - min m' 12 : Nat) : Int) * decisiveTwelfth p ≤ ((12 - min m 12 : Nat) : Int) * decisiveTwelfth p :=
    Int.mul_le_mul_of_nonneg_right (by omega) (decisiveTwelfth_nonneg p)
  simp only [decisiveAmount, decisiveParts]
  omega

/-- § 5b odst. 1 a § 10 odst. 2: pri aspon jednom zapoctenem mesici se rozdelenim neztrati
ani zlomek koruny rocniho zakladu, a to i pri ztrate. -/
theorem splitTaxBase_sum (b : Rat) {m s : Nat} (h : 0 < m + s) :
    (splitTaxBase b m s).map (fun parts => parts.1 + parts.2) = some b := by
  simp only [splitTaxBase, Nat.ne_of_gt h, ↓reduceIte, Option.map_some, Option.some.injEq]
  rw [← Rat.mul_add, ← Rat.natCast_add, Rat.div_mul_cancel (Rat.ne_of_gt (Rat.natCast_pos.mpr h))]

/-- § 5b a § 10: rok s jedinym druhem cinnosti dava stejny vysledek pro kazdy danovy zaklad
a kazdou dvojici poctu mesicu pro minimum a pro ucast. -/
theorem computeYear_single (p : Params) (a : Activity) (m : ActivityMonths) (t : Taxpayer) :
    computeYear p (.single a m) t = some (compute p a m.forBase t m.forParticipation) := rfl

/-! ## Vymerovaci zaklad a pojistne -/

theorem premiumBase_of_participates {p : Params} {a : Activity} {m : Nat} {b : Rat}
    (h : participates p a m b = true) (minimumMonths : Nat := m) :
    premiumBase p a minimumMonths b m =
      min (max ((assessmentBase p b).ceil : Rat) (minimumBase p a minimumMonths)) (maximumBase p) := by
  simp [premiumBase, h]

/-- Bez ucasti na pojisteni se pojistne neplati. -/
theorem premiumFor_of_not_participates {p : Params} {a : Activity} {m : Nat} {b : Rat}
    (h : participates p a m b = false) (minimumMonths : Nat := m) : premiumFor p a minimumMonths b m = 0 := by
  simp only [premiumFor, premiumBase, h, Bool.false_eq_true, ↓reduceIte]
  decide +kernel

theorem premiumBase_nonneg (p : Params) (a : Activity) (m : Nat) (b : Rat) (d : Nat := m) :
    0 ≤ premiumBase p a m b d := by
  have minimum : (0 : Rat) ≤ minimumBase p a m := Rat.intCast_nonneg.mpr (minimumBase_nonneg p a m)
  have maximum : (0 : Rat) ≤ maximumBase p := Rat.intCast_nonneg.mpr (maximumBase_nonneg p)
  unfold premiumBase
  split <;> grind

/-- § 15a odst. 5: vymerovaci zaklad neprekroci maximalni vymerovaci zaklad. -/
theorem premiumBase_le_maximum (p : Params) (a : Activity) (m : Nat) (b : Rat) (d : Nat := m) :
    premiumBase p a m b d ≤ maximumBase p := by
  have maximum : (0 : Rat) ≤ maximumBase p := Rat.intCast_nonneg.mpr (maximumBase_nonneg p)
  unfold premiumBase
  split <;> grind

theorem premiumFor_nonneg (p : Params) (a : Activity) (m : Nat) (b : Rat) (d : Nat := m) :
    0 ≤ premiumFor p a m b d := by
  have base := premiumBase_nonneg p a m b d
  have upper := @Rat.le_ceil (percent ratePct (premiumBase p a m b d))
  apply Rat.intCast_nonneg.mp
  simp only [premiumFor, percent, ratePct] at *
  grind

/-- Pojistne neprekroci pojistne z maximalniho vymerovaciho zakladu. -/
theorem premiumFor_le_maximum (p : Params) (a : Activity) (m : Nat) (b : Rat) (d : Nat := m) :
    premiumFor p a m b d ≤ (percent ratePct (maximumBase p)).ceil := by
  have base := premiumBase_le_maximum p a m b d
  apply ceil_mono
  simp only [percent, ratePct]
  grind

/-- Ucastnik neplati mene nez z minimalniho vymerovaciho zakladu. -/
theorem premiumFor_ge_minimum {p : Params} {a : Activity} {m d : Nat} {b : Rat}
    (hp : participates p a d b = true) (hle : minimumBase p a m ≤ maximumBase p) :
    (percent ratePct (minimumBase p a m)).ceil ≤ premiumFor p a m b d := by
  have cap : (minimumBase p a m : Rat) ≤ maximumBase p := Rat.intCast_le_intCast.mpr hle
  apply ceil_mono
  simp only [premiumBase_of_participates hp m, percent, ratePct]
  grind

/-- **Pod hranici minima uz nizsi zaklad pojistne nesnizi.** Dva ucastnici se stejnym poctem
mesicu, jejichz podil danoveho zakladu nepresahne minimalni vymerovaci zaklad, plati stejne. -/
theorem premiumFor_const_below_minimum {p : Params} {a : Activity} {m d : Nat} {b b' : Rat}
    (hp : participates p a d b = true) (hp' : participates p a d b' = true)
    (h : assessmentBase p b ≤ minimumBase p a m) (h' : assessmentBase p b' ≤ minimumBase p a m) :
    premiumFor p a m b d = premiumFor p a m b' d := by
  have base : premiumBase p a m b d = premiumBase p a m b' d := by
    rw [premiumBase_of_participates hp m, premiumBase_of_participates hp' m]
    have := Rat.intCast_le_intCast.mpr (Rat.ceil_le_iff.mpr h)
    have := Rat.intCast_le_intCast.mpr (Rat.ceil_le_iff.mpr h')
    grind
  simp only [premiumFor, base]

/-- **Pojistne je neklesajici v danovem zakladu**, a to i pres hranici ucasti pri vedlejsi cinnosti. -/
theorem premiumFor_mono (p : Params) (a : Activity) (m : Nat) {b b' : Rat} (h : b ≤ b') (d : Nat := m) :
    premiumFor p a m b d ≤ premiumFor p a m b' d := by
  cases hb : participates p a d b with
  | false =>
    rw [premiumFor_of_not_participates hb m]
    exact premiumFor_nonneg p a m b' d
  | true =>
    have hb' := participates_mono p a d h hb
    have raw : assessmentBase p b ≤ assessmentBase p b' := by
      cases hyear : p.wageYear <;> simp only [assessmentBase, hyear, percent, baseSharePct] <;> grind
    have := Rat.intCast_le_intCast.mpr (ceil_mono raw)
    apply ceil_mono
    simp only [premiumBase_of_participates hb m, premiumBase_of_participates hb' m, percent, ratePct]
    grind

/-- Pri hlavni cinnosti dalsi zapocteny mesic pojistne nesnizi. -/
theorem premiumFor_mono_months (p : Params) {m m' : Nat} (h : m ≤ m') (b : Rat) :
    premiumFor p .main m b ≤ premiumFor p .main m' b := by
  have months : (minimumBase p .main m : Rat) ≤ minimumBase p .main m' :=
    Rat.intCast_le_intCast.mpr (minimumBase_mono p .main h)
  apply ceil_mono
  simp only [premiumBase_of_participates (participates_main p _ b), percent, ratePct]
  grind

/-- U ucastnika omezuje prirustek pojistneho postupny vypocet z prirustku danoveho zakladu.
Zaokrouhluje se vymerovaci zaklad (§ 5d) i samotne pojistne (§ 7 odst. 3). -/
theorem premiumFor_marginal {p : Params} {a : Activity} {d : Nat} {b b' : Rat} (h : b ≤ b')
    (hp : participates p a d b = true) (m : Nat := d) :
    premiumFor p a m b' d - premiumFor p a m b d ≤ (percent ratePct (assessmentBase p (b' - b)).ceil).ceil := by
  have hp' := participates_mono p a d h hp
  let step := (assessmentBase p (b' - b)).ceil
  have raw : assessmentBase p b' ≤ assessmentBase p b + (step : Rat) := by
    have := @Rat.le_ceil (assessmentBase p (b' - b))
    cases hyear : p.wageYear <;> simp only [step, assessmentBase, hyear, percent, baseSharePct] at * <;> grind
  have rounded := ceil_mono raw
  rw [Rat.ceil_add_intCast] at rounded
  have delta := Rat.intCast_le_intCast.mpr rounded
  rw [Rat.intCast_add] at delta
  have nonneg : 0 ≤ (step : Rat) := by
    have := @Rat.le_ceil (assessmentBase p (b' - b))
    cases hyear : p.wageYear <;> simp only [step, assessmentBase, hyear, percent, baseSharePct] at * <;> grind
  have upper := @Rat.le_ceil (percent ratePct (premiumBase p a m b d))
  have limit := @Rat.le_ceil (percent ratePct step)
  have bound : premiumFor p a m b' d ≤ premiumFor p a m b d + (percent ratePct step).ceil := by
    apply Rat.ceil_le_iff.mpr
    rw [Rat.intCast_add]
    simp only [premiumFor, premiumBase_of_participates hp m, premiumBase_of_participates hp' m,
      percent, ratePct] at *
    grind
  change _ ≤ (percent ratePct step).ceil
  omega

/-- Kazdych dalsich 1 000 Kc dilciho zakladu § 7 zvysi ucastnikovi pojistne nejvyse o 161 Kc
(16,06 %). -/
theorem premium_per_thousand {p : Params} {a : Activity} {d : Nat} {b b' : Rat} (h : b ≤ b')
    (h' : b' ≤ b + 1000) (hp : participates p a d b = true) (m : Nat := d) :
    premiumFor p a m b' d - premiumFor p a m b d ≤ 161 := by
  have step := premiumFor_marginal h hp m
  have base : (assessmentBase p (b' - b)).ceil ≤ 550 := by
    apply Rat.ceil_le_iff.mpr
    cases hyear : p.wageYear <;> simp only [assessmentBase, hyear, percent, baseSharePct] <;> grind
  have cap : (percent ratePct (assessmentBase p (b' - b)).ceil).ceil ≤ 161 := by
    have := Rat.intCast_le_intCast.mpr base
    apply Rat.ceil_le_iff.mpr
    simp only [percent, ratePct]
    grind
  omega

/-- § 14 odst. 11: zalohy zaplacene za rok bez ucasti na pojisteni jsou cele preplatkem. -/
theorem settlement_without_participation {p : Params} {a : Activity} {m : Nat} {b : Rat}
    (h : participates p a m b = false) (paid refunded : Int) (minimumMonths : Nat := m) :
    settlement (premiumFor p a minimumMonths b m) paid refunded = -(paid - refunded) := by
  simp [settlement, premiumFor_of_not_participates h minimumMonths]

/-- Zpusob vydaju, ktery da nizsi dilci zaklad § 7, neda vyssi pojistne. -/
theorem premium_flat_le_actual (p : Params) (a : Activity) (m : Nat) (s : SelfEmployed)
    (h : s.actualExpenses ≤ s.flatExpenses) (unchanged : s.transition = none) (d : Nat := m) :
    premium p a m { selfEmployed := { s with mode := .flat } } d ≤
    premium p a m { selfEmployed := { s with mode := .actual } } d :=
  premiumFor_mono p a m ((partial7_flat_le_actual_iff s unchanged).mpr h) d

/-! ## Rok 2026: ucast pri vedlejsi cinnosti -/

/-- Rozhodna castka pro rok 2026: 2,4 × 46 278 Kc × 1,0581 = 117 520,20 Kc, po zaokrouhleni na
cele Kc nahoru 117 521 Kc. Jeji dvanactina cini po zaokrouhleni 9 794 Kc. Obe castky se shoduji
s udaji, ktere pro rok 2026 zverejnila CSSZ. -/
theorem decisiveAmount2026 : annualDecisiveAmount p2026 = 117521 ∧ decisiveTwelfth p2026 = 9794 := by
  decide +kernel

/-- Odhad se skutecnou prumernou mzdou da vyhlasenou rozhodnou castku. Odhad bez rustu mzdy ji nezmeni: za rok 2025 zustane
111 736 Kc, prestoze ze zaokrouhlene mzdy by vyslo o korunu vic. -/
theorem estimated_decisive_amount :
    annualDecisiveAmount (p2025.estimate 2026 (some 48967) (some 22400) 0 0) = annualDecisiveAmount p2026 ∧
    annualDecisiveAmount (p2026.estimate 2027 none none 0 0) = annualDecisiveAmount p2026 ∧
    annualDecisiveAmount (p2025.estimate 2026 none none 0 0) = 111736 ∧ annualDecisiveAmount p2025 = 111736 := by
  decide +kernel

/-- Rozhodna castka v roce 2026 podle poctu mesicu vedlejsi cinnosti, od zadneho po vsech dvanact.
Dvanact zaokrouhlenych dvanactin da o 7 Kc vic nez cela castka. -/
theorem decisiveAmount_by_months_2026 :
    (List.range 13).map (decisiveAmount p2026) =
      [-7, 9787, 19581, 29375, 39169, 48963, 58757, 68551, 78345, 88139, 97933, 107727, 117521] := by
  decide +kernel

/-- **Presna hranice povinne ucasti pri celorocni vedlejsi cinnosti v roce 2026.** Bez prihlasky
vznika ucast na duchodovem pojisteni prave od dilciho zakladu § 7 ve vysi 117 521 Kc. -/
theorem secondary_participation_iff_2026 (b : Rat) :
    participates p2026 .secondary 12 b = true ↔ 117521 ≤ b := by
  have amount : decisiveAmount p2026 12 = 117521 := by decide +kernel
  rw [participates_secondary_iff, amount]
  rfl

/-- Pri dilcim zakladu 117 520 Kc ucast nevznika, pri 117 521 Kc uz ano. -/
theorem secondary_participation_threshold_2026 :
    participates p2026 .secondary 12 117520 = false ∧ participates p2026 .secondary 12 117521 = true := by
  decide +kernel

/-- § 10 odst. 2 a 3: pri sesti hlavnich a sesti vedlejsich mesicich bez vylouceni zaklada
vedlejsi cinnost ucast prave od rocniho zakladu 117 514 Kc. -/
theorem mixed_half_year_threshold_2026 (b : Rat) :
    ((computeMixed p2026 { worked := 6 } { worked := 6 } b).bind (·.mixed)).map (·.secondaryInsured) =
      some (decide (117514 ≤ b)) := by
  change some (participates p2026 .secondary 6 (b / 12 * 6)) = _
  have amount : (decisiveAmount p2026 6 : Rat) = 58757 := by decide +kernel
  simp only [participates, amount]
  have scaled : b / 12 * 6 * 2 = b := by
    rw [Rat.mul_assoc, show (6 : Rat) * 2 = 12 by decide +kernel, Rat.div_mul_cancel (by decide +kernel)]
  have threshold : (58757 : Rat) ≤ b / 12 * 6 ↔ 117514 ≤ b := by grind
  simp only [threshold]

/-- § 5b odst. 1 a 2: korunu pod hranici vedlejsiho prijmu se plati jen z hlavniho minima.
Na hranici vstoupi do rocniho vymerovaciho zakladu i minimum za vedlejsi mesice. -/
theorem mixed_half_year_premiums_2026 :
    [117512, 117513, 117514].map (fun b => (computeMixed p2026 { worked := 6 } { worked := 6 } b).map
      (fun r => (r.premiumBase, r.premium))) = [some (102834, 30028), some (102834, 30028), some (135156, 39466)] := by
  decide +kernel

/-- Podil zakladu ma halere, proto se porovna zvlast. Porovnani cele struktury druhe jadro nedopocita. -/
private theorem eq_some_of_base {x : Option Result} {b : Result} (h : x.map (fun r => (r.assessmentBase, { r with assessmentBase := 0 })) =
    some (b.assessmentBase, { b with assessmentBase := 0 })) : x = some b := by
  rcases x with _ | a
  · cases h
  · cases a; cases b; simp_all

/-- § 5b odst. 1 a 2 pism. c): pet hlavnich a sedm vedlejsich mesicu. Podil kazde cinnosti se zaokrouhli zvlast nahoru.
Vedlejsi cinnost bez ucasti se do zakladu nepocita a nad rocni maximum se neplati. -/
theorem mixed_year_2026 :
    computeMixed p2026 { worked := 5 } { worked := 7 } 900001 = some {
      decisiveAmount := some 68551, participates := true, assessmentBase := 495000.55, minimumBase := 374446
      premiumBase := 495002, premium := 144541
      mixed := some ⟨900001 * 7 / 12, true, 900001 * 5 / 12, 900001 * 7 / 12⟩ } ∧
    [60000, 5000000].map (fun b => (computeMixed p2026 { worked := 5 } { worked := 7 } b).map fun r =>
      (r.assessmentBase, r.minimumBase, r.premiumBase, r.premium)) =
      [some (13750, 85695, 85695, 25023), some (2750000, 1689862, 2350416, 686322)] :=
  ⟨eq_some_of_base (by decide +kernel), by decide +kernel⟩

/-- § 5b odst. 1: zaklad se deli podle poctu mesicu. Bez zapocteneho mesice jde rozdelit jen nulovy. -/
theorem split_examples : [splitTaxBase 1200 4 8, splitTaxBase 0 0 0, splitTaxBase 1 0 0] =
    [some (400, 800), some (0, 0), none] := by decide +kernel

/-- Pri dvanacti mesicich pro minimum rozhoduje u zakladu 110 000 Kc o ucasti jediny mesic § 10 odst. 3. -/
theorem secondary_distinct_months_2026 :
    premiumFor p2026 .secondary 12 110000 12 = 0 ∧ premiumFor p2026 .secondary 12 110000 11 = 18877 := by
  decide +kernel

/-- **Skok na hranici ucasti.** Pod rozhodnou castkou se pri celorocni vedlejsi cinnosti neplati nic.
Od ni se plati aspon 18 877 Kc, tedy pojistne z minimalniho vymerovaciho zakladu 64 644 Kc. -/
theorem secondary_participation_cliff_2026 :
    (∀ b : Rat, b < 117521 → premiumFor p2026 .secondary 12 b = 0) ∧
    (∀ b : Rat, 117521 ≤ b → 18877 ≤ premiumFor p2026 .secondary 12 b) ∧
    premiumFor p2026 .secondary 12 117521 = 18877 := by
  have top : premiumFor p2026 .secondary 12 117521 = 18877 := by decide +kernel
  refine ⟨fun b h => ?_, fun b h => ?_, top⟩
  · apply premiumFor_of_not_participates
    cases hp : participates p2026 .secondary 12 b with
    | false => rfl
    | true =>
      have := (secondary_participation_iff_2026 b).mp hp
      grind
  · have := premiumFor_mono p2026 .secondary 12 h
    omega

/-- Hranice ucasti je citliva na zaokrouhleni dilciho zakladu (doc/otazky.md, otazka 9). Zivnost
s prijmy 293 801 Kc a pausalem 60 % ma presny dilci zaklad 117 520,40 Kc, ucast nevznika a neplati
se nic. S vydaji zaokrouhlenymi na cele Kc dolu by zaklad cinil 117 521 Kc a pojistne 18 877 Kc. -/
theorem fractional_base_below_threshold_2026 :
    partial7 { selfEmployed := { trade := 293801 } } = 117520.4 ∧
    premium p2026 .secondary 12 { selfEmployed := { trade := 293801 } } = 0 ∧
    premiumFor p2026 .secondary 12 117521 = 18877 := by
  decide +kernel

/-- Bez jedineho zapocteneho mesice vyjde rozhodna castka za rok 2026 zaporna, -7 Kc. Na pojistne to
vliv nema: minimalni vymerovaci zaklad je nulovy a pojistne se rovna pojistnemu pri hlavni cinnosti
bez zapocteneho mesice, tedy 29,2 % z 55 % kladneho danoveho zakladu. -/
theorem secondary_without_months_2026 (b : Rat) :
    premiumFor p2026 .secondary 0 b = premiumFor p2026 .main 0 b := by
  cases hp : participates p2026 .secondary 0 b with
  | true =>
    simp only [premiumFor, premiumBase_of_participates hp,
      premiumBase_of_participates (participates_main p2026 0 b), minimumBase_zero]
  | false =>
    have amount : decisiveAmount p2026 0 = -7 := by decide +kernel
    have maximum : maximumBase p2026 = 2350416 := by decide +kernel
    have below : ¬ ((decisiveAmount p2026 0 : Rat) ≤ b) := fun h => by
      have := (participates_secondary_iff p2026 0 b).mpr h
      simp [hp] at this
    have base : premiumBase p2026 .main 0 b = 0 := by
      rw [premiumBase_of_participates (participates_main p2026 0 b)]
      have raw : (assessmentBase p2026 b).ceil ≤ 0 := by
        apply Rat.ceil_le_iff.mpr
        simp only [amount, assessmentBase, percent, show p2026.wageYear = .y2026 by rfl, baseSharePct] at *
        grind
      have := Rat.intCast_le_intCast.mpr raw
      simp only [minimumBase_zero, maximum] at *
      grind
    rw [premiumFor_of_not_participates hp]
    simp only [premiumFor, base]
    decide +kernel

/-! ## Rok 2026: minimalni a maximalni pojistne -/

/-- Nejnizsi mesicni vymerovaci zaklad pro rocni pojistne za rok 2026: pri hlavni cinnosti 35 %
z 48 967 Kc, tedy 17 139 Kc, pri vedlejsi 11 %, tedy 5 387 Kc. Obe castky zverejnila CSSZ, prvni
jako zaklad pro zalohy od cervence 2026. -/
theorem monthlyMinimumBase2026 :
    monthlyMinimumBase p2026 .main = 17139 ∧ monthlyMinimumBase p2026 .secondary = 5387 := by
  decide +kernel

/-- Minimalni vymerovaci zaklad za cely rok 2026: 205 668 Kc pri hlavni a 64 644 Kc pri vedlejsi
cinnosti. Maximalni vymerovaci zaklad je 2 350 416 Kc, stejne ho uvadi CSSZ. -/
theorem annualBases2026 :
    minimumBase p2026 .main 12 = 205668 ∧ minimumBase p2026 .secondary 12 = 64644 ∧
    maximumBase p2026 = 2350416 := by
  decide +kernel

/-- Pojistne z minima pri hlavni cinnosti v roce 2026 podle poctu mesicu, od zadneho po vsech
dvanact. -/
theorem minimum_premium_by_months_2026 :
    (List.range 13).map (premiumFor p2026 .main · 0) =
      [0, 5005, 10010, 15014, 20019, 25023, 30028, 35033, 40037, 45042, 50046, 55051, 60056] := by
  decide +kernel

/-- **Pojistne z minima za cely rok 2026 pri hlavni cinnosti cini 60 056 Kc** pro kazdy dilci
zaklad § 7 do 373 941 Kc vcetne ztraty. -/
theorem premium_full_year_minimum_2026 {b : Rat} (h : b ≤ 373941) : premiumFor p2026 .main 12 b = 60056 := by
  have zero : premiumFor p2026 .main 12 0 = 60056 := by decide +kernel
  have minimum : minimumBase p2026 .main 12 = 205668 := by decide +kernel
  rw [← zero]
  apply premiumFor_const_below_minimum (participates_main ..) (participates_main ..) <;>
    simp only [minimum, assessmentBase, percent, show p2026.wageYear = .y2026 by rfl, baseSharePct] <;> grind

/-- Rocni pojistne pri celorocni hlavni cinnosti v roce 2026 neklesne pod 60 056 Kc. -/
theorem premium_lower_bound_2026 (b : Rat) : 60056 ≤ premiumFor p2026 .main 12 b := by
  have minimum : (percent ratePct (minimumBase p2026 .main 12)).ceil = 60056 := by decide +kernel
  have := premiumFor_ge_minimum (m := 12) (participates_main p2026 12 b) (by decide +kernel)
  omega

/-- Zaokrouhleni nahoru drzi pojistne 60 056 Kc jeste do dilciho zakladu 373 947 Kc. Prvni vyssi
pojistne vychazi pri 373 948 Kc. -/
theorem premium_first_increase_2026 :
    (∀ b : Rat, b ≤ 373947 → premiumFor p2026 .main 12 b = 60056) ∧
    premiumFor p2026 .main 12 373948 = 60057 := by
  refine ⟨fun b h => ?_, by decide +kernel⟩
  have top : premiumFor p2026 .main 12 373947 = 60056 := by decide +kernel
  have upper := premiumFor_mono p2026 .main 12 h
  have lower := premium_lower_bound_2026 b
  omega

/-- **Nejvyssi rocni pojistne v roce 2026 cini 686 322 Kc.** Zadny druh cinnosti, pocet mesicu ani
danovy zaklad ho neprekroci a hlavni cinnost ho dosahne od dilciho zakladu 4 273 484 Kc. -/
theorem premium_maximum_2026 :
    (∀ (a : Activity) (m : Nat) (b : Rat), premiumFor p2026 a m b ≤ 686322) ∧
    (∀ (m : Nat) (b : Rat), 4273484 ≤ b → premiumFor p2026 .main m b = 686322) := by
  have cap : (percent ratePct (maximumBase p2026)).ceil = 686322 := by decide +kernel
  have upper : ∀ (a : Activity) (m : Nat) (b : Rat), premiumFor p2026 a m b ≤ 686322 := fun a m b => by
    have := premiumFor_le_maximum p2026 a m b
    omega
  refine ⟨upper, fun m b h => ?_⟩
  have top : premiumFor p2026 .main m 4273484 = 686322 := by
    have maximum : maximumBase p2026 = 2350416 := by decide +kernel
    have base : premiumBase p2026 .main m 4273484 = 2350416 := by
      rw [premiumBase_of_participates (participates_main ..)]
      have rounded : (assessmentBase p2026 4273484).ceil = 2350417 := by decide +kernel
      rw [rounded, maximum]
      grind
    simp only [premiumFor, base]
    decide +kernel
  have lower := premiumFor_mono p2026 .main m h
  have := upper .main m b
  omega

/-- § 14 odst. 5: minimum hlavni cinnosti v roce 2025 plati i pred cervencem. -/
theorem main_advances_2025 (month : Nat) :
    minimumAdvance p2025 .main month = 4759 ∧ refundOnRequest p2025 month = 0 := by
  have other : p2025.is .tax2026 = false := by decide
  simp [minimumAdvance, advanceMinimumBase, refundOnRequest, other]
  decide +kernel

/-! ## Rok 2026: zalohy a vyporadani -/

/-- Minimalni zalohy v jednotlivych mesicich roku 2026: pri hlavni cinnosti 5 720 Kc do cervna
a 5 005 Kc od cervence, pri vedlejsi cinnosti 1 574 Kc. Stejne castky zverejnila CSSZ. -/
theorem minimum_advances_2026 :
    (List.range' 1 12).map (minimumAdvance p2026 .main) =
      [5720, 5720, 5720, 5720, 5720, 5720, 5005, 5005, 5005, 5005, 5005, 5005] ∧
    (List.range' 1 12).map (minimumAdvance p2026 .secondary) = List.replicate 12 1574 := by
  decide +kernel

/-- **Minimalni zalohy a rocni pojistne se v roce 2026 lisi.** OSVC s hlavni cinnosti po cely rok
zaplati na minimalnich zalohach 64 350 Kc. Rocni pojistne z minima cini 60 056 Kc, protoze se za cely
rok pocita z 35 % prumerne mzdy, takze vznikne preplatek 4 294 Kc. Na zadost podle zakona
c. 90/2026 Sb. vrati sprava uz v roce 2026 rozdil 715 Kc za kazdy mesic do cervna, celkem 4 290 Kc.
Vratka se do uhrnu zaloh nezapocte a po prehledu zbyva preplatek 4 Kc: o tolik prevysi dvanact
zaokrouhlenych zaloh 5 005 Kc rocni pojistne. Plati pro kazdy dilci zaklad § 7 do 373 941 Kc. -/
theorem minimum_advances_settlement_2026 {b : Rat} (h : b ≤ 373941) :
    ((List.range' 1 12).map (minimumAdvance p2026 .main)).sum = 64350 ∧
    ((List.range' 1 12).map (refundOnRequest p2026)).sum = 4290 ∧
    settlement (premiumFor p2026 .main 12 b) 64350 0 = -4294 ∧
    settlement (premiumFor p2026 .main 12 b) 64350 4290 = -4 ∧
    12 * advanceFor (monthlyMinimumBase p2026 .main) - premiumFor p2026 .main 12 b = 4 := by
  rw [premium_full_year_minimum_2026 h]
  decide +kernel

/-- **Novela usetri OSVC s minimem po cely rok 8 577 Kc**, stejne jako uvadi CSSZ. Podle dosavadniho
zneni by se rocni pojistne pocitalo z 40 % prumerne mzdy, tedy z 12 × 19 587 Kc, a cinilo by
68 633 Kc. Rozdil minimalnich zaloh za dvanact mesicu by cinil 8 580 Kc, rocni pojistne se ale
zaokrouhluje jen jednou. -/
theorem amendment_saving_2026 :
    (percent mainMinimumPctBeforeAmendment p2026.averageWage).ceil = 19587 ∧
    (percent ratePct (12 * (percent mainMinimumPctBeforeAmendment p2026.averageWage).ceil)).ceil = 68633 ∧
    68633 - premiumFor p2026 .main 12 0 = 8577 ∧
    12 * (minimumAdvance p2026 .main 1 - minimumAdvance p2026 .main amendmentMonth) = 8580 := by
  decide +kernel

/-- **Novela snizi rocni pojistne kazdemu, kdo ma pri celorocni hlavni cinnosti dilci zaklad nejvys 427 347 Kc.** Od
427 348 Kc nic nemeni. Podle dosavadniho zneni by vymerovaci zaklad neklesl pod dvanactinasobek 19 587 Kc. -/
theorem amendment_impact_2026 :
    let former : Rat := (12 * mainMinimumBaseBeforeAmendment p2026 : Int)
    let before (b : Rat) := (percent ratePct (max (premiumBase p2026 .main 12 b) former)).ceil
    (∀ b : Rat, b ≤ 427347 → premiumFor p2026 .main 12 b < before b) ∧
    (∀ b : Rat, 427348 ≤ b → premiumFor p2026 .main 12 b = before b) := by
  intro former before
  have mono {x y : Rat} (h : x ≤ y) : (percent ratePct x).ceil ≤ (percent ratePct y).ceil :=
    ceil_mono (by simp only [percent, ratePct]; grind)
  have least : (percent ratePct former).ceil = 68633 := by decide +kernel
  have (b : Rat) : 68633 ≤ before b := least ▸ mono (by grind)
  have below : premiumFor p2026 .main 12 427347 = 68632 := by decide +kernel
  have above : premiumFor p2026 .main 12 427348 = 68633 := by decide +kernel
  refine ⟨fun b h => ?_, fun b h => ?_⟩ <;> have := premiumFor_mono p2026 .main 12 h
  · grind
  · by_cases low : premiumBase p2026 .main 12 b ≤ former
    · have : premiumFor p2026 .main 12 b ≤ 68633 := least ▸ mono low
      have : before b = 68633 := by simp only [before, show max (premiumBase p2026 .main 12 b) former = former by grind, least]
      omega
    · simp only [before, show max (premiumBase p2026 .main 12 b) former = premiumBase p2026 .main 12 b by grind, premiumFor]

/-- Pri vedlejsi cinnosti s ucasti po cely rok 2026 da dvanact minimalnich zaloh 1 574 Kc celkem
18 888 Kc, o 11 Kc vic nez pojistne z minima 18 877 Kc. Zustane-li dilci zaklad pod rozhodnou
castkou, ucast nevznikne a vsechny zalohy jsou preplatkem. -/
theorem secondary_advances_settlement_2026 :
    ((List.range' 1 12).map (minimumAdvance p2026 .secondary)).sum = 18888 ∧
    settlement (premiumFor p2026 .secondary 12 117521) 18888 0 = -11 ∧
    settlement (premiumFor p2026 .secondary 12 117520) 18888 0 = -18888 := by
  decide +kernel

/-! ## Synteticke varianty z `examples/varianty.json` -/

/-- **Skutecne vydaje snizi duchodove pojistne zivnosti o 16 060 Kc.** S pausalem cini vymerovaci
zaklad 330 000 Kc a pojistne 96 360 Kc, se skutecnymi vydaji 275 000 Kc a 80 300 Kc. Oba zaklady
lezi nad minimem 205 668 Kc, rozdil 100 000 Kc dilciho zakladu se proto projevi cely. -/
theorem flat_vs_actual_2026 :
    (compute p2026 .main 12 tradeFlat).premiumBase = 330000 ∧ premium p2026 .main 12 tradeFlat = 96360 ∧
    (compute p2026 .main 12 tradeActual).premiumBase = 275000 ∧ premium p2026 .main 12 tradeActual = 80300 := by
  decide +kernel

/-- Varianty z `examples/` s peneznim tokem 1 500 000 Kc prijmu a 1 000 000 Kc plateb. Po dani
a po zdravotnim i duchodovem pojistnem zbude s pausalem 303 980 Kc a se skutecnymi vydaji
335 876 Kc. Skutecne vydaje tak usetri 15 000 Kc na dani, 836 Kc na zdravotnim a 16 060 Kc na
duchodovem pojistnem, celkem 31 896 Kc. -/
theorem flat_vs_actual_cash_2026 :
    cashAfterPremiums p2026 tradeFlat ⟨1500000, 1000000⟩
      [ZdravotniPojistne.Osvc.premium p2026 12 tradeFlat, premium p2026 .main 12 tradeFlat] = 303980 ∧
    cashAfterPremiums p2026 tradeActual ⟨1500000, 1000000⟩
      [ZdravotniPojistne.Osvc.premium p2026 12 tradeActual, premium p2026 .main 12 tradeActual] = 335876 := by
  decide +kernel

/-! ## Volby OSVC, zamestnani, zahajeni cinnosti a starobni duchod -/

/-- § 5b odst. 1 a § 10 odst. 4: bez prihlasky a bez urceneho zakladu se vysledek nezmeni. -/
theorem no_choices (p : Params) (a : Activity) (months decisive : Nat) (t : Taxpayer) (reduced : Bool) :
    (compute p a months t decisive reduced).withChoices p {} = some (compute p a months t decisive reduced) := by
  simp [Result.withChoices, compute, premium, premiumFor, premiumBase]

/-- § 5b odst. 1, § 10 odst. 4 a § 15a odst. 5: prijaty urceny zaklad vyzaduje ucast, neprekroci rocni maximum a pojistne se
pocita prave z nej. -/
theorem chosen_base {p : Params} {r result : Result} {c : Choices} {chosen : Int} (named : c.chosenBase = some chosen)
    (h : r.withChoices p c = some result) :
    result.premiumBase = chosen ∧ result.premium = (percent ratePct chosen).ceil ∧ result.participates = true ∧
      chosen ≤ maximumBase p := by
  simp only [Result.withChoices, named] at h
  generalize (if (r.participates || c.enrolled) = true then _ else (0 : Rat)) = required at h
  split at h
  · rename_i valid
    cases h
    exact ⟨rfl, rfl, valid.1, valid.2.2⟩
  · cases h

/-- Vedlejsi cinnost se ziskem 100 000 Kc je v roce 2026 pod rozhodnou castkou. Prihlaska zalozi ucast z minima 64 644 Kc,
urcit lze jen zaklad od povinneho do maxima. Bez ucasti ho urcit nejde. -/
theorem choices_2026 :
    let r := compute p2026 .secondary 12 { selfEmployed := { trade := 100000, mode := .actual } }
    let chosen (c : Choices) := (r.withChoices p2026 c).map fun x => (x.participates, x.premiumBase, x.premium)
    [chosen {}, chosen { enrolled := true }, chosen { enrolled := true, chosenBase := some 64644 },
     chosen { enrolled := true, chosenBase := some 64643 }, chosen { chosenBase := some 100000 }] =
      [some (false, 0, 0), some (true, 64644, 18877), some (true, 64644, 18877), none, none] ∧
    [chosen { enrolled := true, chosenBase := some 2350416 }, chosen { enrolled := true, chosenBase := some 2350417 }] =
      [some (true, 2350416, 686322), none] := by decide +kernel

/-- § 15a odst. 6: zaklad OSVC spolu se zakladem ze zamestnani neprekroci rocni maximum. -/
theorem employment_base_fits (p : Params) (r : Result) {employee : Nat} (h : (employee : Int) ≤ maximumBase p) :
    (r.withEmploymentBase p employee).premiumBase + employee ≤ maximumBase p := by
  have exact : pos (maximumBase p - employee) = maximumBase p - employee := by unfold pos; omega
  simp only [Result.withEmploymentBase, exact]
  have cast : ((maximumBase p - employee : Int) : Rat) = (maximumBase p : Rat) - employee := by push_cast; rfl
  grind

/-- Kdo rocni maximum vycerpal nebo prekrocil v zamestnani, z podnikani uz duchodove pojistne neplati. Zbyva-li do maxima
koruna, plati z ni. -/
theorem employment_base_2026 :
    let r := compute p2026 .main 12 { selfEmployed := { trade := 800000, mode := .actual } }
    [0, 1910416, 1910417, 2350415, 2350416, 3000000].map (fun employee =>
      let x := r.withEmploymentBase p2026 employee; (x.premiumBase, x.premium)) =
      [(440000, 128480), (440000, 128480), (439999, 128480), (1, 1), (0, 0), (0, 0)] := by decide +kernel

/-- § 14 odst. 5: snizene minimum plati od roku 2024 v roce zahajeni a ve dvou dalsich letech. Prekazi mu cinnost v poslednich
dvaceti letech pred rokem zahajeni. -/
theorem reduced_minimum_years :
    [p2023, p2024, p2025, p2026, p2027].map (StartHistory.reducedMinimum ⟨2024, none⟩) = [false, true, true, true, false] ∧
    [p2023, p2024, p2025].map (StartHistory.reducedMinimum ⟨2022, none⟩) = [false, true, false] ∧
    [2003, 2004].map (fun year => StartHistory.reducedMinimum ⟨2024, some year⟩ p2024) = [true, false] ∧
    [false, true].map (monthlyMinimumBase p2026 .main ·) = [17139, 12242] := by decide +kernel

/-- § 14 odst. 9: od roku 2025 neplati zalohy zacinajici OSVC v roce zahajeni a v dalsim roce. Prekazi tomu cinnost
v poslednich peti letech pred rokem zahajeni a pausalni rezim. Odhad roku 2025 podle pravidel roku 2024 zprosteni nezna. -/
theorem advance_exempt_years :
    [p2024, p2025, p2026, p2027].map (StartHistory.advanceExempt ⟨2025, none⟩ · false) = [false, true, true, false] ∧
    [p2024, p2025].map (StartHistory.advanceExempt ⟨2024, none⟩ · false) = [false, false] ∧
    [2020, 2021].map (fun year => StartHistory.advanceExempt ⟨2026, some year⟩ p2026 false) = [true, false] ∧
    [p2025, p2024.estimate 2025 none none 0 0].map (StartHistory.advanceExempt ⟨2025, none⟩ · false) = [true, false] ∧
    StartHistory.advanceExempt ⟨2025, none⟩ p2025 true = false := by decide +kernel

/-- § 14bb odst. 1: duchodce s narokem po vsechny mesice cinnosti ma slevu z celeho zakladu. -/
theorem retirementBase_full (base : Rat) {worked eligible : Nat} (h : 0 < worked) (all : worked ≤ eligible) :
    retirementBase base worked eligible = base := by
  have nonzero : (worked : Rat) ≠ 0 := by exact_mod_cast (Nat.ne_of_gt h)
  simp only [retirementBase, Nat.ne_of_gt h, ↓reduceIte, Nat.min_eq_left all]
  grind

theorem retirement_edges : [(0, 0), (0, 3), (1, 1), (3, 1)].map (fun (worked, eligible) => retirementBase 3000 worked eligible) =
    [0, 0, 3000, 1000] := by decide +kernel

/-- Cl. II bod 4 zakona c. 90/2026 Sb.: rozdil mezi dosavadni a novou zalohou prvniho pasma vznikl jen v roce 2026. -/
theorem flat_overpaid_years : [p2025, p2026, p2027].map flatAdvanceOverpaid = [0, 822, 0] := by decide +kernel

end CzLaw.SocialniPojistne.Osvc

import CzForms.ZdravotniPojistne.PrehledOsvc.Model
import CzLaw.ZdravotniPojistne.Osvc.Theorems

/-!
# CzForms.ZdravotniPojistne.PrehledOsvc.Theorems — prehled pro zdravotni pojistovnu a zakon

Tiskopis pocita po radcich z vlastnich cisel, `CzLaw` podle paragrafu. Vety rikaji, kdy oba postupy daji totez, a kde
ne, o kolik se rozejdou. Danovy zaklad je libovolny, vcetne zlomku koruny a ztraty.
-/

namespace CzForms.ZdravotniPojistne.PrehledOsvc

open CzLaw (percent ceil_mono)
open CzLaw.Zdp.Dpfo (Params p2020 p2024 p2025 p2026)
open CzLaw.ZdravotniPojistne.Osvc

/-! ## Vytistene castky -/

/-- Mesicni minimum v tiskopisu je v kazdem roce polovina prumerne mzdy podle § 3a odst. 2 zakona c. 592/1992 Sb. -/
theorem printed_minimum (p : Params) [p.Enacted] {t : Printed} (h : printed p.year = some t) :
    t.monthlyMinimum = percent minimumWagePct (averageWage p) := by
  revert h
  enacted_cases p <;> intro h <;> first | (cases h; decide +kernel) | cases h

/-- Nejnizsi nova zaloha v tiskopisu je zaloha z minima podle § 8 zakona v nasledujicim roce. -/
theorem printed_advance (p q : Params) [p.Enacted] [q.Enacted] (next : q.year = p.year + 1) {t : Printed}
    (h : printed p.year = some t) {least : Int} (known : t.nextAdvance = some least) :
    least = (percent ratePct (minimumBase q 1)).ceil := by
  revert h next
  enacted_cases p <;> intro next h <;> revert next <;> enacted_cases q <;> intro next <;>
    first | (exact absurd next (by decide)) | (cases h; cases known <;> decide +kernel) | cases h

/-! ## Rocni pojistne -/

/-- Radek 9 je minimalni vymerovaci zaklad podle § 3a odst. 4. -/
theorem row9_law (p : Params) [p.Enacted] {t : Printed} (h : printed p.year = some t) (e : Entries) (months : e.minimum ≤ 12) :
    row9 t e = minimumBase p e.minimum := by
  rw [minimumBase_monthly p months, row9, printed_minimum p h, Rat.mul_comm]

/-- Radek 14 je zaklad, ze ktereho se pojistne odvadi (§ 3a odst. 2). -/
theorem row14_law (p : Params) [p.Enacted] {t : Printed} (h : printed p.year = some t) (e : Entries) (months : e.minimum ≤ 12) :
    row14 t e = premiumBase p e.minimum e.base := by
  rw [row14, row9_law p h e months]
  simp only [premiumBase, assessmentBase, percent, baseSharePct]
  grind

private theorem share (x : Rat) {n : Nat} (h : 0 < n) : 0.135 * (x * n) / n = percent ratePct x := by
  have : (n : Rat) ≠ 0 := by exact_mod_cast Nat.ne_of_gt h
  simp only [percent, ratePct]
  grind

/-- **Prehled da stejne pojistne jako zakon.** Plati pro kazdy rok s tiskopisem, kazdy danovy zaklad i ztratu, kdyz byla
OSVC po celou dobu cinnosti u jedne pojistovny. -/
theorem row16_law (p : Params) [p.Enacted] {t : Printed} (h : printed p.year = some t) (e : Entries) (months : e.minimum ≤ 12)
    (active : 0 < e.active) (single : e.insured = e.active) :
    row16 t e = premiumFor p e.minimum e.base := by
  rw [row16, single, share _ active, row14_law p h e months, premiumFor]

/-- Radek 43 je opacne znamenko doplatku podle § 8 odst. 5. -/
theorem row43_law (p : Params) [p.Enacted] {t : Printed} (h : printed p.year = some t) (e : Entries) (months : e.minimum ≤ 12)
    (active : 0 < e.active) (single : e.insured = e.active) :
    row43 t e = -advanceBalance (premiumFor p e.minimum e.base) (e.paid + row41a t e) := by
  rw [row43, row16_law p h e months active single, advanceBalance]
  omega

/-! ## Zmena pojistovny -/

private theorem ceil_add (x y : Rat) : (x + y).ceil ≤ x.ceil + y.ceil ∧ x.ceil + y.ceil ≤ (x + y).ceil + 1 := by
  have hx := @Rat.le_ceil x
  have hy := @Rat.le_ceil y
  have hs := @Rat.le_ceil (x + y)
  have ux := @Rat.ceil_lt x
  have uy := @Rat.ceil_lt y
  constructor
  · rw [Rat.ceil_le_iff, Rat.intCast_add]
    grind
  · have : ((x.ceil + y.ceil : Int) : Rat) < (((x + y).ceil + 2 : Int) : Rat) := by
      rw [Rat.intCast_add, Rat.intCast_add]
      grind
    have := Rat.intCast_lt_intCast.mp this
    omega

/-- **Dva prehledy pri zmene pojistovny vyjdou nejvys o korunu draz.** Kazda pojistovna dostane pomernou cast podle mesicu a
zaokrouhli ji zvlast. Soucet proto neni nizsi nez rocni pojistne podle zakona a prevysi ho nejvys o 1 Kc. -/
theorem two_insurers (p : Params) [p.Enacted] {t : Printed} (h : printed p.year = some t) (e : Entries) (months : e.minimum ≤ 12)
    (active : 0 < e.active) {first second : Nat} (split : first + second = e.active) :
    let sum := row16 t { e with insured := first } + row16 t { e with insured := second }
    premiumFor p e.minimum e.base ≤ sum ∧ sum ≤ premiumFor p e.minimum e.base + 1 := by
  have whole : 0.135 * (row14 t e * first) / e.active + 0.135 * (row14 t e * second) / e.active =
      percent ratePct (row14 t e) := by
    rw [← share _ active, ← split, Rat.natCast_add]
    grind
  have parts := ceil_add (0.135 * (row14 t e * first) / e.active) (0.135 * (row14 t e * second) / e.active)
  rw [whole] at parts
  simpa only [row16, row14, row9, premiumFor, ← row14_law p h e months] using parts

/-! ## Nova zaloha -/

private theorem ceil_max (x y : Rat) : (max x y).ceil = max x.ceil y.ceil := by
  rcases Rat.le_total (a := x) (b := y) with h | h
  · have := ceil_mono h; grind
  · have := ceil_mono h; grind

private theorem minimum_grows (p q : Params) [p.Enacted] [q.Enacted] (next : q.year = p.year + 1) :
    minimumBase p 1 ≤ minimumBase q 1 := by
  revert next
  enacted_cases p <;> enacted_cases q <;> decide +kernel

private theorem row51_eq (e : Entries) : row51 e = max (percent ratePct (assessmentBase e.base / e.active)).ceil 0 := by
  have : 0.135 * 0.5 * e.base / e.active = percent ratePct (assessmentBase e.base / e.active) := by
    simp only [percent, ratePct, assessmentBase, baseSharePct]
    grind
  rw [row51, this]

/-- **Nova zaloha s minimem je zaloha podle § 8 odst. 2.** Tiskopis ji pocita z danoveho zakladu, zakon z vymerovaciho
zakladu, ktery mohl byt minimalni. Na vysledku se to neprojevi, protoze minimum dalsiho roku neni nizsi. -/
theorem newAdvance_law (p q : Params) [p.Enacted] [q.Enacted] (next : q.year = p.year + 1) {t : Printed}
    (h : printed p.year = some t) {least : Int} (known : t.nextAdvance = some least) (e : Entries)
    (active : 0 < e.active) (months : e.minimum ≤ e.active) (year : e.active ≤ 12) :
    newAdvance t e true false =
      some (ordinaryAdvance q true (some ⟨premiumBase p e.minimum e.base, e.active⟩)) := by
  have grows := minimum_grows p q next
  have positive : (0 : Rat) < e.active := by exact_mod_cast active
  have fraction : (e.minimum : Rat) ≤ e.active := by exact_mod_cast months
  have floor : 0 ≤ minimumBase p 1 := by
    have := minimumBase_mono p (Nat.zero_le 1)
    rwa [minimumBase_zero] at this
  have mean : max (minimumBase q 1) (premiumBase p e.minimum e.base / e.active) =
      max (minimumBase q 1) (assessmentBase e.base / e.active) := by
    have own : minimumBase p e.minimum / e.active ≤ minimumBase q 1 := by
      rw [← Rat.not_lt, Rat.lt_div_iff positive, Rat.not_lt]
      have part := Rat.mul_le_mul_of_nonneg_left fraction floor
      have whole := Rat.mul_le_mul_of_nonneg_right grows (Rat.le_of_lt positive)
      rw [minimumBase_monthly p (by omega : e.minimum ≤ 12)]
      rw [minimumBase_monthly p (by omega : 1 ≤ 12)] at part whole
      grind
    have split : premiumBase p e.minimum e.base / e.active =
        max (assessmentBase e.base / e.active) (minimumBase p e.minimum / e.active) := by
      unfold premiumBase
      have inverse : (0 : Rat) ≤ (e.active : Rat)⁻¹ := Rat.le_of_lt (Rat.inv_pos.mpr positive)
      simp only [Rat.div_def]
      rcases Rat.le_total (a := assessmentBase e.base) (b := minimumBase p e.minimum) with le | le
      · have := Rat.mul_le_mul_of_nonneg_right le inverse; grind
      · have := Rat.mul_le_mul_of_nonneg_right le inverse; grind
    rw [split]
    grind
  have least_law := printed_advance p q next h known
  have positive_least : 0 ≤ least := by
    rw [least_law]
    apply CzLaw.ceil_nonneg
    simp only [percent, ratePct]
    grind
  simp only [newAdvance, known, ordinaryAdvance, Option.map_some, Option.elim_some, Bool.not_true, Bool.and_false, ite_true,
    Bool.false_eq_true, ite_false, mean, row51_eq]
  have scale : percent ratePct (max (minimumBase q 1) (assessmentBase e.base / e.active)) =
      max (percent ratePct (minimumBase q 1)) (percent ratePct (assessmentBase e.base / e.active)) := by
    simp only [percent, ratePct]
    grind
  rw [scale, ceil_max, ← least_law]
  congr 1
  omega

/-- **Bez minima se tiskopis a zakon mohou rozejit.** Za roky 2020 az 2024 pocital radek 51 zalohu z danoveho zakladu, kdezto
§ 8 odst. 2 vychazi z vymerovaciho zakladu, ktery mohl byt minimalni. Tiskopis proto nikdy neda vic a stejnou castku da,
kdyz minimum nerozhodlo. -/
theorem newAdvance_without_minimum (p q : Params) [p.Enacted] [q.Enacted] (next : q.year = p.year + 1) {t : Printed}
    (h : printed p.year = some t) (early : p.year ≤ 2024) (e : Entries) (active : 0 < e.active)
    (gain : 0 ≤ e.base) :
    let law := ordinaryAdvance q false (some ⟨premiumBase p e.minimum e.base, e.active⟩)
    newAdvance t e false false = some (row51 e) ∧ row51 e ≤ law ∧
      (minimumBase p e.minimum ≤ assessmentBase e.base → row51 e = law) := by
  have keeps : t.advanceWithoutMinimum = true ∧ ¬2026 ≤ q.period.year := by
    revert h early next
    enacted_cases p <;> enacted_cases q <;> intro next h early <;>
      first | (exact absurd next (by decide)) | (exact absurd early (by decide)) | (cases h; decide)
  have inverse : (0 : Rat) ≤ (e.active : Rat)⁻¹ := Rat.le_of_lt (Rat.inv_pos.mpr (by exact_mod_cast active))
  have share : 0 ≤ assessmentBase e.base / e.active := by
    rw [Rat.div_def]
    apply Rat.mul_nonneg _ inverse
    simp only [assessmentBase, percent, baseSharePct]
    grind
  have least : assessmentBase e.base / e.active ≤ premiumBase p e.minimum e.base / e.active := by
    simp only [Rat.div_def]
    apply Rat.mul_le_mul_of_nonneg_right _ inverse
    unfold premiumBase; grind
  have none_lower : max 0 (premiumBase p e.minimum e.base / e.active) = premiumBase p e.minimum e.base / e.active := by grind
  have positive : 0 ≤ (percent ratePct (assessmentBase e.base / e.active)).ceil := by
    apply CzLaw.ceil_nonneg
    simp only [percent, ratePct]; grind
  have row : row51 e = (percent ratePct (assessmentBase e.base / e.active)).ceil := by rw [row51_eq]; omega
  simp only [ordinaryAdvance, keeps.2, decide_false, Bool.false_and, Bool.false_eq_true, ite_false, Option.elim_some, none_lower]
  refine ⟨by simp [newAdvance, keeps.1], ?_, fun decided => ?_⟩
  · rw [row]
    apply ceil_mono
    simp only [percent, ratePct]; grind
  · have : premiumBase p e.minimum e.base = assessmentBase e.base := by unfold premiumBase; grind
    rw [row, this]

/-- Rozdil u OSVC, ktera mela za rok 2024 celorocni minimum a zisk 50 000 Kc a od ledna 2025 je v duchodu. Podle tiskopisu
plati 282 Kc mesicne, podle § 8 odst. 2 z minimalniho vymerovaciho zakladu 2 968 Kc. Rocni pojistne se tim nezmeni. -/
theorem newAdvance_gap_2025 :
    let e : Entries := { base := 50000, active := 12, insured := 12, minimum := 12, paid := 0 }
    (printed 2024).bind (newAdvance · e false false) = some 282 ∧
      ordinaryAdvance p2025 false (some ⟨premiumBase p2024 12 50000, 12⟩) = 2968 := by
  decide +kernel

/-- Od zaloh na rok 2026 je bez minima nulova zaloha podle tiskopisu i podle § 8 odst. 3. -/
theorem newAdvance_without_minimum_2026 (e : Entries) (report : Option PreviousReport) :
    (printed 2025).bind (newAdvance · e false false) = some 0 ∧ ordinaryAdvance p2026 false report = 0 := by
  constructor <;> rfl

/-! ## Rok 2020 -/

/-- § 28c odst. 6 zakona: v mesici s minimem se za zaplacenou povazuje cela castka z radku 41a, at byla zaloha jakakoli. -/
theorem waived_with_minimum (report : Option PreviousReport) :
    (printed 2020).map (·.waived) = some (creditedAdvance p2020 (ordinaryAdvance p2020 true report)) := by
  have least : ordinaryAdvance p2020 true none ≤ ordinaryAdvance p2020 true report := by
    cases report with
    | none => exact Int.le_refl _
    | some r =>
      apply ceil_mono
      simp only [percent, ratePct, Option.elim_none, Option.elim_some, ite_true]
      have : 0 ≤ minimumBase p2020 1 := by decide +kernel
      grind
  have credited : creditedAdvance p2020 (ordinaryAdvance p2020 true report) = ordinaryAdvance p2020 true none := by
    show min _ _ = _
    omega
  rw [credited]
  decide +kernel

end CzForms.ZdravotniPojistne.PrehledOsvc

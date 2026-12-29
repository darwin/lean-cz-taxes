import CzFixes.Formulare.Zdp.Dpfo
import CzLaw.SocialniPojistne.Osvc.Model

namespace CzFixes.Formulare.Zdp.Dpfo

open CzLaw.Zdp.Dpfo CzLaw.SocialniPojistne.Osvc

theorem nearest_whole (x : Int) : nearest x = x := by
  unfold nearest
  rw [Rat.add_comm, Rat.floor_add_intCast]
  have h : ((1/2 : Rat)).floor = 0 := by decide +kernel
  omega

theorem nearest_bound (x : Rat) :
    x - 1/2 ≤ (nearest x : Rat) ∧ (nearest x : Rat) ≤ x + 1/2 := by
  unfold nearest
  have h := Rat.lt_floor_add_one (x + 1/2)
  rw [Rat.intCast_add, Rat.intCast_one] at h
  exact ⟨by grind, Rat.floor_le _⟩

private theorem nearest_nonneg {x : Rat} (h : 0 ≤ x) : 0 ≤ (nearest x : Rat) :=
  Rat.intCast_nonneg.mpr (Rat.le_floor_iff.mpr (by simp; grind))

/-- Zaokrouhleny strop z r. 325 zustava nezaporny, meze zapoctu za stat (`simpleCredit_bounds`) plati i s korekci. -/
theorem creditCap_nonneg (liability share : Rat) (hl : 0 ≤ liability) (hs : 0 ≤ share) : 0 ≤ creditCap liability share := by
  have ratio : 0 ≤ roundedRatio share := by
    rw [roundedRatio, Rat.div_def]
    exact Rat.mul_nonneg (nearest_nonneg (Rat.mul_nonneg hs (by decide +kernel))) (by decide +kernel)
  rw [creditCap, Rat.div_def]
  exact Rat.mul_nonneg (nearest_nonneg (Rat.mul_nonneg (Rat.mul_nonneg hl ratio) (by decide +kernel))) (by decide +kernel)

/-- Totez pro strop z prilohy 4. -/
theorem separateCap_nonneg (year : Nat) (base : Int) (liability share : Rat) (hb : 0 ≤ base) (hl : 0 ≤ liability)
    (hs : 0 ≤ share) : 0 ≤ separateCap year base liability share := by
  have cap : 0 ≤ CzLaw.percent separateRate (share * base) := by
    rw [CzLaw.percent, Rat.div_def]
    exact Rat.mul_nonneg (Rat.mul_nonneg (Rat.mul_nonneg hs (Rat.intCast_nonneg.mpr hb)) (by decide +kernel)) (by decide +kernel)
  have whole := nearest_nonneg cap
  unfold separateCap
  split <;> grind

/-- Pokud neni co zaokrouhlit, zustava shodny cely zaznam poplatnika. -/
theorem prepare_whole (t : Taxpayer)
    (h : ∀ line ∈ businessLines t.selfEmployed, line.2.flatExpenses.den = 1)
    (r : t.rent.expenses.den = 1) : prepare t = (t, []) := by
  have empty : businessChanges t.selfEmployed = [] := by
    unfold businessChanges
    split
    · rfl
    · apply List.filterMap_eq_nil_iff.mpr
      intro line mem
      simp [h line mem]
  simp [prepare, empty, rentChanges, r]

/-- Pred snizenim podle zakona c. 136/2020 Sb. spusti zaokrouhleni vydaju ucast na pojisteni. -/
theorem secondary_threshold_2020 :
    let t : Taxpayer := { selfEmployed := { trade := 209007 } }
    partial7 t = 83602.8 ∧ premium p2020 .secondary 12 t = 0 ∧
    partial7 (prepare t).1 = 83603 ∧ premium p2020 .secondary 12 (prepare t).1 = 12208 := by
  decide +kernel

/-- Za rok 2021 zvedne zaokrouhleni vydaju zaklad o ctyricet haleru na rozhodnou castku. -/
theorem secondary_threshold_2021 :
    let t : Taxpayer := { selfEmployed := { trade := 212644 } }
    partial7 t = 85057.6 ∧ premium p2021 .secondary 12 t = 0 ∧
    partial7 (prepare t).1 = 85058 ∧ premium p2021 .secondary 12 (prepare t).1 = 12422 := by
  decide +kernel

/-- Za rok 2022 zvedne zaokrouhleni vydaju zaklad o dvacet haleru na rozhodnou castku. -/
theorem secondary_threshold_2022 :
    let t : Taxpayer := { selfEmployed := { trade := 233467 } }
    partial7 t = 93386.8 ∧ premium p2022 .secondary 12 t = 0 ∧
    partial7 (prepare t).1 = 93387 ∧ premium p2022 .secondary 12 (prepare t).1 = 13638 := by
  decide +kernel

/-- Za rok 2023 zvedne zaokrouhleni vydaju zaklad o dvacet haleru na rozhodnou castku. -/
theorem secondary_threshold_2023 :
    let t : Taxpayer := { selfEmployed := { trade := 241942 } }
    partial7 t = 96776.8 ∧ premium p2023 .secondary 12 t = 0 ∧
    partial7 (prepare t).1 = 96777 ∧ premium p2023 .secondary 12 (prepare t).1 = 14132 := by
  decide +kernel

/-- Za rok 2024 je opraveny zaklad z EPO presne na hranici ucasti podle prehledu CSSZ. -/
theorem secondary_threshold_2024 :
    let t : Taxpayer := { selfEmployed := { trade := 263799 } }
    partial7 t = 105519.6 ∧ premium p2024 .secondary 12 t = 0 ∧
    partial7 (prepare t).1 = 105520 ∧ premium p2024 .secondary 12 (prepare t).1 = 16949 := by
  decide +kernel

/-- Castka ve formulari rozhodne o ucasti na pojisteni. -/
theorem secondary_threshold_2025 :
    let t : Taxpayer := { selfEmployed := { trade := 279339 } }
    partial7 t = 111735.6 ∧ premium p2025 .secondary 12 t = 0 ∧
    partial7 (prepare t).1 = 111736 ∧ premium p2025 .secondary 12 (prepare t).1 = 17948 := by
  decide +kernel

/-- EPO 2026 potvrzuje oba zaklady. Ucast a pojistne zde pocita model. -/
theorem secondary_threshold_2026 :
    let a : Taxpayer := { selfEmployed := { trade := 293801 } }
    let b : Taxpayer := { selfEmployed := { trade := 293802 } }
    partial7 (prepare a).1 = 117520 ∧ premium p2026 .secondary 12 (prepare a).1 = 0 ∧
    partial7 b = 117520.8 ∧ premium p2026 .secondary 12 b = 0 ∧
    partial7 (prepare b).1 = 117521 ∧ premium p2026 .secondary 12 (prepare b).1 = 18877 := by
  decide +kernel

end CzFixes.Formulare.Zdp.Dpfo

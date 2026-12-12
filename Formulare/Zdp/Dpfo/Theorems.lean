import Formulare.Zdp.Dpfo
import CzLaw.SocialniPojistne.Osvc.Model

namespace Formulare.Zdp.Dpfo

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

/-- Castka ve formulari rozhodne o ucasti na pojisteni. -/
theorem secondary_threshold_2025 :
    let t : Taxpayer := { selfEmployed := { trade := 279339 } }
    partial7 t = 111735.6 ∧ premium p2025 .secondary 12 t = 0 ∧
    partial7 (prepare t).1 = 111736 ∧ premium p2025 .secondary 12 (prepare t).1 = 17948 := by
  decide +kernel

end Formulare.Zdp.Dpfo

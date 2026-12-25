import CzLaw.SporeniNaStari.PovinnyPrispevek.Model

/-! Dve cteni § 3 zakona c. 324/2025 Sb., kdyz ma zamestnanec u zamestnavatele dva pracovni vztahy (doc/otazky.md, otazka 23). -/

namespace CzViews.SporeniNaStari.PovinnyPrispevek
open CzLaw CzLaw.SporeniNaStari.PovinnyPrispevek

/-- Rizikove smeny a vymerovaci zaklad z jednoho vztahu za mesic. -/
structure Employment where
  shifts : List Shift
  base : Int

/-- Prispevek z jednoho vztahu posouzeneho samostatne. -/
def Employment.alone (e : Employment) : Int := if enoughShifts e.shifts then contribution e.base else 0

/-- Smeny i zaklady dohromady. Tak pocita model. -/
def joint (a b : Employment) : Int := Employment.alone ⟨a.shifts ++ b.shifts, a.base + b.base⟩

/-- Kazdy vztah zvlast. -/
def each (a b : Employment) : Int := a.alone + b.alone

private theorem contribution_eq (x : Int) (h : 0 ≤ x) : contribution x = -((-(4 * x)) / 100) := by
  have e : pos x = x := by unfold pos; omega
  simp only [contribution, e, percent, contributionPct]
  apply Int.le_antisymm
  · rw [Rat.ceil_le_iff]
    have : 4 * x ≤ (-((-(4 * x)) / 100)) * 100 := by omega
    have : (4 : Rat) * x ≤ ((-((-(4 * x)) / 100) : Int) : Rat) * 100 := by exact_mod_cast this
    grind
  · have h := Rat.le_ceil (x := (x : Rat) * 4 / 100)
    have : (4 : Rat) * x ≤ (((x : Rat) * 4 / 100).ceil : Rat) * 100 := by grind
    have : 4 * x ≤ ((x : Rat) * 4 / 100).ceil * 100 := by exact_mod_cast this
    omega

private theorem credited_append (a b : List Shift) : credited (a ++ b) = credited a + credited b := by
  simp only [credited, List.map_append, List.sum_append, Rat.natCast_add]
  grind

private theorem credited_nonneg (a : List Shift) : 0 ≤ credited a := by
  unfold credited fullShift
  have : (0 : Rat) ≤ ((a.map Shift.eighths).sum : Nat) := by exact_mod_cast Nat.zero_le _
  grind

/-- Smeny z druheho vztahu nesplnenou podminku pomohou splnit, splnenou nezrusi. -/
theorem enough_left (a b : List Shift) (h : enoughShifts a = true) : enoughShifts (a ++ b) = true := by
  have := credited_nonneg b
  simp only [enoughShifts, decide_eq_true_eq, credited_append] at *
  grind

theorem enough_right (a b : List Shift) (h : enoughShifts b = true) : enoughShifts (a ++ b) = true := by
  have := credited_nonneg a
  simp only [enoughShifts, decide_eq_true_eq, credited_append] at *
  grind

/-- **Samostatne posouzeni nikdy neprida vic nez korunu ze zaokrouhleni.** -/
theorem each_le (a b : Employment) (ha : 0 ≤ a.base) (hb : 0 ≤ b.base) : each a b ≤ joint a b + 1 := by
  have left := enough_left a.shifts b.shifts
  have right := enough_right a.shifts b.shifts
  have e1 := contribution_eq a.base ha
  have e2 := contribution_eq b.base hb
  have e3 := contribution_eq (a.base + b.base) (by omega)
  unfold each joint Employment.alone
  split <;> split <;> split <;> simp_all <;> omega

/-- Splni-li podminku oba vztahy samy, lisi se prispevek nejvys o korunu ze zaokrouhleni. -/
theorem both_enough (a b : Employment) (ha : 0 ≤ a.base) (hb : 0 ≤ b.base)
    (left : enoughShifts a.shifts = true) (right : enoughShifts b.shifts = true) :
    joint a b ≤ each a b ∧ each a b ≤ joint a b + 1 := by
  refine ⟨?_, each_le a b ha hb⟩
  have e1 := contribution_eq a.base ha
  have e2 := contribution_eq b.base hb
  have e3 := contribution_eq (a.base + b.base) (by omega)
  simp only [each, joint, Employment.alone, left, right, enough_left _ _ left, ite_true]
  omega

/-- **Splni-li podminku jen prvni vztah, prijde zamestnanec o prispevek ze zakladu druheho.** -/
theorem one_enough (a b : Employment) (left : enoughShifts a.shifts = true) (right : enoughShifts b.shifts = false) :
    joint a b - each a b = contribution (a.base + b.base) - contribution a.base := by
  simp [each, joint, Employment.alone, left, right, enough_left _ _ left]

/-- **Splni-li podminku az oba vztahy dohromady, prijde o cely prispevek.** -/
theorem only_together (a b : Employment) (left : enoughShifts a.shifts = false) (right : enoughShifts b.shifts = false) :
    each a b = 0 := by simp [each, Employment.alone, left, right]

/-- Tri a jedna rizikova smena, zaklady 10 000 a 5 000 Kc: podle modelu 600 Kc, samostatne 400 Kc.
Po trech smenach a zakladech 10 010 Kc: 801 a 802 Kc. -/
theorem two_employments :
    (joint ⟨[⟨8, 8, 3⟩], 10000⟩ ⟨[⟨8, 8, 1⟩], 5000⟩ = 600 ∧ each ⟨[⟨8, 8, 3⟩], 10000⟩ ⟨[⟨8, 8, 1⟩], 5000⟩ = 400) ∧
    (joint ⟨[⟨8, 8, 3⟩], 10010⟩ ⟨[⟨8, 8, 3⟩], 10010⟩ = 801 ∧ each ⟨[⟨8, 8, 3⟩], 10010⟩ ⟨[⟨8, 8, 3⟩], 10010⟩ = 802) := by
  decide +kernel

end CzViews.SporeniNaStari.PovinnyPrispevek

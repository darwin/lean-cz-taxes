import CzLaw.DanovyRad.Deadlines.Model
import CzLaw.ZdravotniPojistne.Zamestnanec.Model

/-!
# CzLaw.ZdravotniPojistne.Zamestnanec.Remittance — mesicni odvod zamestnavatele (§ 5 zakona c. 592/1992 Sb.)

Pojistne se pocita a zaokrouhluje za kazdeho zamestnance. Platba jedne pojistovne je soucet za jeji pojistence.
-/

namespace CzLaw.ZdravotniPojistne.Zamestnanec

open DanovyRad.Deadlines (Deadline monthDay ymd)

/-- § 5 odst. 2: pojistne je splatne do 20. dne nasledujiciho mesice. -/
-- MODEL: [remittance.health-shift] zakon c. 592/1992 Sb. posun splatnosti neupravuje. Splatnost pripadajici na sobotu,
-- nedeli nebo svatek posouvame podle § 607 obcanskeho zakoniku, stejne jako u zaloh OSVC.
def premiumDueDay (year month : Nat) : Deadline := .of (monthDay year (month + 1) 20)

/-- Platba jedne pojistovne. -/
structure Remittance (α : Type) where
  insurer : α
  employer : Int
  employees : Int

def Remittance.amount (r : Remittance α) : Int := r.employer + r.employees

private def join [BEq α] (x : Remittance α) : List (Remittance α) → List (Remittance α)
  | [] => [x]
  | r :: rs => if r.insurer == x.insurer then ⟨r.insurer, r.employer + x.employer, r.employees + x.employees⟩ :: rs
    else r :: join x rs

/-- § 5 odst. 1 a 3: zamestnavatel odvede sva i srazena pojistna pojistovne, u ktere je zamestnanec pojisten.
-- MODEL: [remittance.insurer] pojistovnu kazdeho mesice doklada vstup. -/
def remittances [BEq α] (rows : List (α × Contribution)) : List (Remittance α) :=
  rows.foldl (fun acc r => join ⟨r.1, r.2.employer, r.2.employee⟩ acc) []

attribute [law_rule] premiumDueDay remittances

/-- § 5 odst. 2: do 20. dne dalsiho mesice, o vikendu nejblizsi pracovni den. -/
theorem premium_due_2026 :
    [1, 5, 8, 12].map (fun m => ymd (premiumDueDay 2026 m).last) =
      [(2026, 2, 20), (2026, 6, 22), (2026, 9, 21), (2027, 1, 20)] := by decide +kernel

private theorem join_total [BEq α] (x : Remittance α) (rs : List (Remittance α)) :
    ((join x rs).map (·.amount)).sum = x.amount + (rs.map (·.amount)).sum := by
  induction rs with
  | nil => simp [join]
  | cons r rs ih =>
    unfold join
    split
    · simp only [List.map_cons, List.sum_cons, Remittance.amount]; omega
    · simp only [List.map_cons, List.sum_cons, ih]; omega

/-- Rozdeleni po pojistovnach nemeni celkovou platbu ani pri jejich libovolnem poctu. -/
theorem remittances_total [BEq α] (rows : List (α × Contribution)) :
    ((remittances rows).map (·.amount)).sum = (rows.map fun r => r.2.employer + r.2.employee).sum := by
  have step (acc : List (Remittance α)) :
      ((rows.foldl (fun acc r => join ⟨r.1, r.2.employer, r.2.employee⟩ acc) acc).map (·.amount)).sum =
        (acc.map (·.amount)).sum + (rows.map fun r => r.2.employer + r.2.employee).sum := by
    induction rows generalizing acc with
    | nil => simp
    | cons r rs ih =>
      rw [List.foldl_cons, ih, join_total, List.map_cons, List.sum_cons]
      simp only [Remittance.amount]
      omega
  simpa [remittances] using step []

end CzLaw.ZdravotniPojistne.Zamestnanec

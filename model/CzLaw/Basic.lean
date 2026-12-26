import Init.Data.Rat.Lemmas

/-!
# CzLaw.Basic — penize a zaokrouhlovani (spolecne pro vsechny predpisy)

Vysledna dan je v celych korunach (`Int`). Halere a zlomky koruny pri vypoctu
vydaju, odpoctu nebo pomernych podilu jsou presne racionalni castky v Kc (`Rat`).

Deleni `/` na `Int` zaokrouhluje pro kladneho delitele smerem k minus nekonecnu
(`Int.ediv`), coz je pro nezaporne castky, ktere zakon zaokrouhluje, "dolu".
-/

namespace CzLaw

/-- Rovnost zlomku podle citatele a jmenovatele. S odvozenou instanci by druhe jadro (`tools/check_kernel.py`) u velkych
cisel nedobehlo. -/
instance : DecidableEq Rat := fun _ _ =>
  decidable_of_iff _ ⟨fun h : _ ∧ _ => Rat.ext h.1 h.2, fun h => ⟨congrArg _ h, congrArg _ h⟩⟩

/-- Zaokrouhli nezapornou castku na cela sta Kc dolu. -/
def roundDown100 (x : Int) : Int := x / 100 * 100

/-- Presny podil v korunach vcetne zlomku koruny. Sazba muze byt i necela (13,5 %). -/
def percent (p x : Rat) : Rat := x * p / 100

/-- Orizne zapornou hodnotu na nulu. -/
def pos (x : Int) : Int := max x 0

theorem roundDown100_le (x : Int) : roundDown100 x ≤ x := by
  unfold roundDown100; omega

theorem roundDown100_gt (x : Int) : x - 100 < roundDown100 x := by
  unfold roundDown100; omega

theorem roundDown100_mono {x y : Int} (h : x ≤ y) : roundDown100 x ≤ roundDown100 y := by
  unfold roundDown100; omega

theorem pos_mono {x y : Int} (h : x ≤ y) : pos x ≤ pos y := by
  unfold pos; omega

theorem pos_nonneg (x : Int) : 0 ≤ pos x := by
  unfold pos; omega

/-- Zaokrouhleni na cele Kc nahoru zachovava poradi castek. -/
theorem ceil_mono {a b : Rat} (h : a ≤ b) : a.ceil ≤ b.ceil :=
  Rat.ceil_le_iff.mpr (Rat.le_trans h Rat.le_ceil)

theorem ceil_nonneg {x : Rat} (h : 0 ≤ x) : 0 ≤ x.ceil := by
  exact_mod_cast Rat.le_trans h Rat.le_ceil

theorem ceil_pos {x : Rat} (h : 0 < x) : 0 < x.ceil :=
  Rat.intCast_lt_intCast.mp (Std.lt_of_lt_of_le h Rat.le_ceil)

theorem percent_nonneg {p x : Rat} (hp : 0 ≤ p) (hx : 0 ≤ x) : 0 ≤ percent p x := by
  unfold percent; have := Rat.mul_nonneg hx hp; grind

/-- Soucet `k` stejnych castek zaokrouhlenych nahoru neni mensi nez jejich soucet zaokrouhleny
jednou. -/
theorem ceil_nsmul_le (k : Nat) (x : Rat) : ((k : Rat) * x).ceil ≤ k * x.ceil := by
  rw [Rat.ceil_le_iff, Rat.intCast_mul, Rat.intCast_natCast]
  exact Rat.mul_le_mul_of_nonneg_left Rat.le_ceil Rat.natCast_nonneg

/-- Soucet `k` stejnych castek zaokrouhlenych nahoru prevysi jejich soucet zaokrouhleny jednou
mene nez o `k` korun. -/
theorem nsmul_ceil_lt {k : Nat} (hk : 0 < k) (x : Rat) : k * x.ceil < ((k : Rat) * x).ceil + k := by
  rw [← Rat.intCast_lt_intCast, Rat.intCast_add, Rat.intCast_mul, Rat.intCast_natCast]
  have lt : (k : Rat) * x.ceil < k * (x + 1) := Rat.mul_lt_mul_of_pos_left Rat.ceil_lt (Rat.natCast_pos.mpr hk)
  have le : (k : Rat) * x ≤ ((k : Rat) * x).ceil := Rat.le_ceil
  rw [Rat.mul_add, Rat.mul_one] at lt
  grind

/-! ## Razeni -/

private def insertSorted {α : Type} (le : α → α → Bool) (a : α) : List α → List α
  | [] => [a]
  | b :: bs => if le a b then a :: b :: bs else b :: insertSorted le a bs

/-- Razeni vkladanim, ktere zachova poradi shodnych polozek. Konkretni seznam seradi i jadro Leanu, takze se pravidlo s nim da
dokazat na prikladu. `List.mergeSort` jadro nespocita. -/
def sortBy {α : Type} (le : α → α → Bool) (xs : List α) : List α := xs.foldr (insertSorted le) []

private theorem mem_insertSorted {α : Type} (le : α → α → Bool) (a x : α) (xs : List α) :
    x ∈ insertSorted le a xs ↔ x = a ∨ x ∈ xs := by
  induction xs with
  | nil => simp [insertSorted]
  | cons b bs ih =>
    unfold insertSorted
    split
    · simp
    · simp only [List.mem_cons, ih]; grind

/-- Razeni zadnou polozku nevynecha ani neprida. -/
theorem mem_sortBy {α : Type} {le : α → α → Bool} {x : α} {xs : List α} : x ∈ sortBy le xs ↔ x ∈ xs := by
  induction xs with
  | nil => simp [sortBy]
  | cons a l ih =>
    rw [show sortBy le (a :: l) = insertSorted le a (sortBy le l) from rfl, mem_insertSorted, ih, List.mem_cons]

/-- `sortBy` da stejne poradi jako `List.mergeSort`. -/
theorem sortBy_eq_mergeSort {α : Type} {le : α → α → Bool} (trans : ∀ a b c, le a b → le b c → le a c)
    (total : ∀ a b, le a b || le b a) (xs : List α) : sortBy le xs = xs.mergeSort le := by
  unfold sortBy
  induction xs with
  | nil => simp
  | cons a l ih =>
    obtain ⟨l₁, l₂, whole, rest, before⟩ := List.mergeSort_cons trans total a l
    have sorted := List.pairwise_mergeSort trans total (a :: l)
    rw [whole] at sorted ⊢
    rw [List.foldr_cons, ih, rest]
    have after : ∀ b ∈ l₂, le a b = true :=
      (List.pairwise_cons.mp (List.pairwise_append.mp sorted).2.1).1
    clear whole rest sorted ih
    induction l₁ with
    | nil => cases l₂ with
      | nil => rfl
      | cons b bs => simp [insertSorted, after b (by simp)]
    | cons b bs ih =>
      have no : le a b = false := by simpa using before b (by simp)
      simp only [List.cons_append, insertSorted, no, Bool.false_eq_true, ↓reduceIte]
      rw [ih fun c hc => before c (by simp [hc])]

end CzLaw

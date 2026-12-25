/-!
Porovnani dvou neklesajicich castek pro kazdou korunu rozsahu.

Hledani na mrizce muze kratky usek prehlednout. U dvou neklesajicich funkci staci porovnat hodnotu prvni z nich
na hornim kraji s hodnotou druhe na dolnim kraji. Kdyz to nestaci, rozdeli se rozsah na poloviny.
-/

namespace CzLaw

/-- Je `f` v celem rozsahu od `a` do `b` mensi nez `g`? Rozsah puli nejvys `n`krat. -/
def lower (f g : Int → Int) : Nat → Int → Int → Bool
  | 0, a, b => decide (f b < g a)
  | n + 1, a, b => decide (f b < g a) || (lower f g n a ((a + b) / 2) && lower f g n ((a + b) / 2 + 1) b)

/-- Kladna odpoved plati pro kazdou korunu rozsahu. -/
theorem lower_sound {f g : Int → Int} (hf : ∀ {x y}, x ≤ y → f x ≤ f y) (hg : ∀ {x y}, x ≤ y → g x ≤ g y)
    {n : Nat} {a b : Int} (h : lower f g n a b = true) {x : Int} (lo : a ≤ x) (hi : x ≤ b) : f x < g x := by
  induction n generalizing a b with
  | zero =>
    have := of_decide_eq_true h
    have := hf hi
    have := hg lo
    omega
  | succ n ih =>
    simp only [lower, Bool.or_eq_true, Bool.and_eq_true, decide_eq_true_eq] at h
    rcases h with h | ⟨left, right⟩
    · have := hf hi
      have := hg lo
      omega
    · by_cases half : x ≤ (a + b) / 2
      · exact ih left lo half
      · exact ih right (by omega) hi

/-- Pri dostatecnem poctu puleni zadnou korunu neprehledne. Zaporna odpoved znamena, ze nektera koruna nevyhovuje. -/
theorem lower_iff {f g : Int → Int} (hf : ∀ {x y}, x ≤ y → f x ≤ f y) (hg : ∀ {x y}, x ≤ y → g x ≤ g y)
    {n : Nat} {a b : Int} (h : a ≤ b) (enough : b - a < 2 ^ n) :
    lower f g n a b = true ↔ ∀ x, a ≤ x → x ≤ b → f x < g x := by
  refine ⟨fun h x lo hi => lower_sound hf hg h lo hi, fun all => ?_⟩
  induction n generalizing a b with
  | zero =>
    have : a = b := by omega
    exact this ▸ decide_eq_true (all a (Int.le_refl a) h)
  | succ n ih =>
    simp only [lower, Bool.or_eq_true, Bool.and_eq_true, decide_eq_true_eq]
    by_cases same : a = b
    · exact .inl (same ▸ all a (Int.le_refl a) h)
    · have : (2 : Int) ^ (n + 1) = 2 * 2 ^ n := by rw [Int.pow_succ, Int.mul_comm]
      exact .inr ⟨ih (by omega) (by omega) fun x lo hi => all x lo (by omega),
        ih (by omega) (by omega) fun x lo hi => all x (by omega) hi⟩

end CzLaw

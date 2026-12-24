import CzLaw.Dnv.Vypocet.Model

/-! Vlastnosti vypoctu dane za vypoctovy list. -/

namespace CzLaw.Dnv.Vypocet

private theorem ceil_nonneg {x : Rat} (h : 0 ≤ x) : 0 ≤ x.ceil := by
  have : (x : Rat) ≤ x.ceil := Rat.le_ceil
  exact_mod_cast Rat.le_trans h this

private theorem ceil_add {x y : Rat} : (x + y).ceil ≤ x.ceil + y.ceil := by
  rw [Rat.ceil_le_iff, Rat.intCast_add]
  have hx := Rat.le_ceil (x := x)
  have hy := Rat.le_ceil (x := y)
  grind

/-- Jeden krok listu: nasobeni nezapornym cislem a zaokrouhleni na cele koruny nahoru. -/
private theorem step_nonneg {n : Int} {k : Rat} (hn : 0 ≤ n) (hk : 0 ≤ k) : 0 ≤ (n * k).ceil :=
  ceil_nonneg (Rat.mul_nonneg (by exact_mod_cast hn) hk)

private theorem step_mono {m n : Int} {k : Rat} (h : m ≤ n) (hk : 0 ≤ k) : (m * k).ceil ≤ (n * k).ceil :=
  ceil_mono (Rat.mul_le_mul_of_nonneg_right (by exact_mod_cast h) hk)

private theorem step_add {l m n : Int} {k : Rat} (h : l ≤ m + n) (hk : 0 ≤ k) :
    (l * k).ceil ≤ (m * k).ceil + (n * k).ceil := by
  refine Int.le_trans (step_mono h hk) ?_
  rw [Rat.intCast_add, Rat.add_mul]
  exact ceil_add

private theorem inflation_nonneg : (0 : Rat) ≤ inflation := by decide +kernel

private theorem net_mono {a b : Rat} (h : a ≤ b) : (max 0 a).ceil ≤ (max 0 b).ceil := ceil_mono (by grind)

/-- Dan za list neni nikdy zaporna, ani kdyz osvobozeni prevysi vypoctenou dan. -/
theorem tax_nonneg (base : Int) (rate surcharge relief : Rat) (t : Terms) (hs : 0 ≤ t.share) (hl : 0 ≤ t.localFactor) :
    0 ≤ (settle base rate surcharge relief t).tax := by
  have h : 0 ≤ (max 0 ((gross base rate : Rat) + surcharge - relief)).ceil := ceil_nonneg (by grind)
  exact step_nonneg (step_nonneg (step_nonneg h inflation_nonneg) hs) hl

/-- § 4 a § 9: cele osvobozena nemovitost bez zvyseni za podnikani ma nulovou dan. -/
theorem exempt_zero (base : Int) (rate : Rat) (t : Terms) : (settle base rate 0 (gross base rate) t).tax = 0 := by
  have h : max 0 ((gross base rate : Rat) + 0 - gross base rate) = 0 := by grind
  simp [settle, h, show (0 : Rat).ceil = 0 from rfl, Rat.zero_mul]

/-- Vyssi osvobozeni dan nikdy nezvysi. -/
theorem relief_antitone (base : Int) (rate surcharge : Rat) {less more : Rat} (t : Terms) (h : less ≤ more)
    (hs : 0 ≤ t.share) (hl : 0 ≤ t.localFactor) :
    (settle base rate surcharge more t).tax ≤ (settle base rate surcharge less t).tax :=
  step_mono (step_mono (step_mono (net_mono (by grind)) inflation_nonneg) hs) hl

/-- § 11b odst. 2: spolecny list nikdy nevyjde draz nez dva samostatne listy se stejnou sazbou, podilem a mistnim
koeficientem. Kazde zaokrouhleni nahoru se na nem uplatni jen jednou. -/
theorem merged_le (a b c : Int) (rate : Rat) (t : Terms) (h : c ≤ a + b) (ha : 0 ≤ a) (hb : 0 ≤ b) (hr : 0 ≤ rate)
    (hs : 0 ≤ t.share) (hl : 0 ≤ t.localFactor) :
    (settle c rate 0 0 t).tax ≤ (settle a rate 0 0 t).tax + (settle b rate 0 0 t).tax := by
  have net {n : Int} (hn : 0 ≤ n) : (max 0 ((gross n rate : Rat) + 0 - 0)).ceil = gross n rate := by
    have h0 : (0 : Rat) ≤ gross n rate := by exact_mod_cast step_nonneg hn hr
    have : max 0 ((gross n rate : Rat) + 0 - 0) = gross n rate := by grind
    rw [this, Rat.ceil_intCast]
  have start : (max 0 ((gross c rate : Rat) + 0 - 0)).ceil ≤
      (max 0 ((gross a rate : Rat) + 0 - 0)).ceil + (max 0 ((gross b rate : Rat) + 0 - 0)).ceil := by
    rw [net ha, net hb]
    have hc : (max 0 ((gross c rate : Rat) + 0 - 0)).ceil ≤ (max 0 ((gross (a + b) rate : Rat) + 0 - 0)).ceil :=
      net_mono (by have := step_mono h hr; have : (gross c rate : Rat) ≤ gross (a + b) rate := by exact_mod_cast this
                   grind)
    rw [net (by omega : 0 ≤ a + b)] at hc
    exact Int.le_trans hc (step_add (Int.le_refl _) hr)
  exact step_add (step_add (step_add start inflation_nonneg) hs) hl

/-- § 15 odst. 4: nejnizsi dan za podil uhrn listu nikdy nesnizi a od 90 Kc ho nemeni. -/
theorem officeTax_share (sheets : List Int) :
    sheets.sum ≤ officeTax sheets true ∧ (shareMinimum ≤ sheets.sum → officeTax sheets true = sheets.sum) := by
  simp only [officeTax, ite_true]
  omega

end CzLaw.Dnv.Vypocet

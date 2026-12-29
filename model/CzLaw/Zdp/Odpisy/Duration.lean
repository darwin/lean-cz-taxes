import CzLaw.Zdp.Odpisy.Model

/-! # CzLaw.Zdp.Odpisy.Duration — prubeh odpisu od porizeni az do odepsani cele ceny -/

namespace CzLaw.Zdp.Odpisy

/-- Stav karty po `n` letech bez preruseni a vyrazeni. -/
def after : Nat → Card → Card
  | 0, c => c
  | n + 1, c => following (after n c)

/-- Vec nebo stavba porizena v prvnim obdobi. `months` je pocet celych mesicu, ktere v nem zbyvaji po zarazeni. -/
def bought (s : Schedule) (m : Method) (building limited : Bool) (price : Int) (months : Nat) : Card :=
  { schedule := s, method := m, building, longLife := true, price, costs := 0, improvement := 0, depreciated := 0,
    years := 0, improved := false, suspended := false, limitedVehicle := limited, allowedBefore := 0, sale := false,
    opening := false, monthsBefore := 0, months, short := false }

private theorem after_following (n : Nat) (c : Card) : after n (following c) = after (n + 1) c := by
  induction n with
  | zero => rfl
  | succ n ih => rw [after, ih]; rfl

/-- Bezny rok: cely rok v uzivani, bez zhodnoceni, preruseni a vyrazeni. -/
private structure Regular (c : Card) : Prop where
  eligible : eligible c = true
  suspended : c.suspended = false
  sale : c.sale = false
  short : c.short = false
  costs : c.costs = 0
  improvement : c.improvement = 0

private theorem Regular.raised {c : Card} (h : Regular c) : raised c = c.improved := by
  simp [Odpisy.raised, h.improvement]

private theorem Regular.amount {c : Card} (h : Regular c) :
    (charge c).amount = bounded (c.price - c.depreciated) (annual c c.price (c.price - c.depreciated)) := by
  simp [charge, h.eligible, h.suspended, h.sale, h.short, h.costs, h.improvement]

private theorem Regular.price {c : Card} (h : Regular c) : (following c).price = c.price := by
  simp [following, charge, h.costs, h.improvement]

private theorem Regular.years {c : Card} (h : Regular c) :
    (following c).years = c.years + if (charge c).amount > 0 then 1 else 0 := by
  simp [following, charge, h.improvement]

private theorem Regular.improved {c : Card} (h : Regular c) : (following c).improved = c.improved := h.raised

private theorem Regular.following {c : Card} (h : Regular c) : Regular (following c) := by
  refine ⟨?_, rfl, rfl, rfl, rfl, rfl⟩
  have := h.eligible
  simp only [Odpisy.eligible, h.costs] at this
  simpa [Odpisy.eligible, Odpisy.following, charge, h.costs, h.improvement] using this

private theorem following_depreciated (c : Card) : (following c).depreciated = c.depreciated + (charge c).amount := rfl

private theorem bought_regular {s : Schedule} {m : Method} {building limited : Bool} {price : Int} {months : Nat}
    (h : building = true ∨ threshold < price) : Regular (bought s m building limited price months) :=
  ⟨by simpa [eligible, bought] using h, rfl, rfl, rfl, rfl, rfl⟩

private theorem bounded_eq {left amount : Int} (h0 : 0 ≤ left) (h : 0 ≤ amount) : bounded left amount = min left amount := by
  unfold bounded pos; omega

private theorem ceil_spec (x : Rat) : x ≤ x.ceil ∧ (x.ceil : Rat) < x + 1 := ⟨Rat.le_ceil, Rat.ceil_lt⟩

/-- Koeficienty vsech skupin umoznuji aspon tri roky odpisovani. -/
private theorem schedule_years : ∀ s ∈ schedules, 3 ≤ s.years := by decide +kernel

/-! ## Rovnomerne odpisy -/

private theorem rates_pos : ∀ s ∈ schedules, 0 < s.first ∧ 0 < s.later ∧ 0 < s.improved := by decide +kernel

private theorem share_pos {r : Rat} {price : Int} (hr : 0 < r) (hp : 0 < price) : 0 < (percent r price).ceil := by
  have hp : (0 : Rat) < price := by exact_mod_cast hp
  exact ceil_pos (by unfold percent; have := Rat.mul_pos hp hr; grind)

/-- § 31 odst. 1: rovnomerne sazby prvniho a dalsich let davaji za dobu odpisovani presne 100 %. -/
theorem rates_sum : ∀ s ∈ schedules, s.first + (s.years - 1) * s.later = 100 := by decide +kernel

/-- § 31 odst. 1: sazba pro zvysenou cenu se od rovneho rozdeleni na dobu odpisovani lisi o mene nez desetinu bodu. -/
theorem improved_rate_even : ∀ s ∈ schedules, 100 - (s.years : Rat) / 10 < s.years * s.improved ∧
    s.years * s.improved < 100 + (s.years : Rat) / 10 := by decide +kernel

/-- § 26 odst. 2 pism. a): movita vec do 80 000 Kc nebo s kratsi pouzitelnosti odpisy nema, stavba ano. -/
theorem depreciates_iff (s : Schedule) (hs : s ∈ schedules) (building longLife : Bool) (price costs : Int) (h : 0 < price + costs) :
    0 < (charge { bought s .linear building false price 0 with costs, longLife }).amount ↔
      building = true ∨ threshold < price + costs ∧ longLife = true := by
  have positive := share_pos (rates_pos s hs).1 h
  rw [Rat.intCast_add] at positive
  simp only [charge, bought, eligible, annual, raised]
  cases building <;> cases longLife <;> simp [bounded, pos] <;> omega

/-- Stala rocni castka od roku, ve kterem sazba uz nezavisi na poradi. -/
private theorem linear_rest (rate : Rat) (total : Int) (hr : 0 < (percent rate total).ceil) (n : Nat) (c : Card) (r : Regular c)
    (m : c.method = .linear) (hp : c.price = total) (hd : c.depreciated ≤ total)
    (ht : (if c.improved then c.schedule.improved else c.schedule.later) = rate) (hy : c.improved = true ∨ 0 < c.years) :
    (after n c).depreciated = min total (c.depreciated + n * (percent rate total).ceil) := by
  induction n generalizing c with
  | zero => simp only [after]; omega
  | succ n ih =>
    have a : (charge c).amount = min (total - c.depreciated) (percent rate total).ceil := by
      rw [r.amount, hp, ← bounded_eq (by omega) (by omega)]
      simp only [annual, m, r.raised, ← ht]
      rcases hy with h | h
      · simp [h]
      · simp [Nat.ne_of_gt h]
    rw [← after_following, ih _ r.following m (r.price.trans hp) (by rw [following_depreciated]; omega)
      (by rw [r.improved]; exact ht) (by rw [r.improved, r.years]; exact hy.imp_right (Nat.lt_add_right _)), following_depreciated, a]
    have : (n : Int) * (percent rate total).ceil ≥ 0 := Int.mul_nonneg (by omega) (by omega)
    push_cast
    rw [Int.add_mul]; omega

/-- § 31 odst. 7 a 9: soucet rovnomernych odpisu od porizeni po libovolnem poctu let. -/
theorem linear_total (s : Schedule) (hs : s ∈ schedules) (building limited : Bool) (price : Int) (months n : Nat)
    (h0 : 0 < price) (h : building = true ∨ threshold < price) :
    (after (n + 1) (bought s .linear building limited price months)).depreciated =
      min price ((percent s.first price).ceil + n * (percent s.later price).ceil) := by
  have regular : Regular (bought s .linear building limited price months) := bought_regular h
  have h1 := share_pos (rates_pos s hs).1 h0
  have h2 := share_pos (rates_pos s hs).2.1 h0
  have a : (charge (bought s .linear building limited price months)).amount = min price (percent s.first price).ceil := by
    rw [regular.amount]
    simp [bought, annual, raised, bounded_eq (Int.le_of_lt h0) (Int.le_of_lt h1)]
  have d : (following (bought s .linear building limited price months)).depreciated = min price (percent s.first price).ceil := by
    rw [following_depreciated, a]; simp [bought]
  rw [← after_following, linear_rest s.later price h2 n _ regular.following rfl regular.price (by omega) (by simp [regular.improved]; simp [bought, following])
    (.inr (by rw [regular.years, a, ite_eq_left (by omega)]; omega)), d]
  have : (n : Int) * (percent s.later price).ceil ≥ 0 := Int.mul_nonneg (by omega) (by omega)
  omega

/-- § 30 odst. 1, § 31 odst. 7 a 9: rovnomerne odpisy skonci presne v poslednim roce doby odpisovani. -/
theorem linear_exact (s : Schedule) (hs : s ∈ schedules) (building limited : Bool) (price : Int) (months : Nat)
    (h : threshold < price) :
    (after s.years (bought s .linear building limited price months)).depreciated = price ∧
      ∀ n < s.years, (after n (bought s .linear building limited price months)).depreciated < price := by
  have h0 : 80000 < price := h
  have total := fun n => linear_total s hs building limited price months n (by omega) (.inr h)
  have first := ceil_spec (percent s.first price)
  have later := ceil_spec (percent s.later price)
  have positive := share_pos (rates_pos s hs).2.1 (by omega : 0 < price)
  have h1 : (80000 : Rat) < price := Rat.intCast_lt_intCast.mpr h0
  have sum : 1 < s.years ∧ price ≤ (percent s.first price).ceil + (s.years - 1 : Nat) * (percent s.later price).ceil ∧
      (percent s.first price).ceil + (s.years - 2 : Nat) * (percent s.later price).ceil < price := by
    clear total positive
    generalize (percent s.first price).ceil = a at *
    generalize (percent s.later price).ceil = b at *
    simp only [schedules, List.mem_cons, List.not_mem_nil, or_false] at hs
    unfold percent at first later
    rcases hs with rfl | rfl | rfl | rfl | rfl | rfl <;> dsimp only [Nat.reduceSub] at first later ⊢ <;>
      refine ⟨by omega, Rat.intCast_le_intCast.mp ?_, Rat.intCast_lt_intCast.mp ?_⟩ <;>
      simp only [Rat.intCast_add, Rat.intCast_mul, Int.cast_ofNat_Int, Rat.intCast_ofNat] <;> grind
  obtain ⟨many, enough, less⟩ := sum
  refine ⟨?_, fun n hn => ?_⟩
  · rw [show s.years = (s.years - 1) + 1 by omega, total]; omega
  · cases n with
    | zero => simp only [after, bought]; omega
    | succ n =>
      rw [total]
      have : (n : Int) * (percent s.later price).ceil ≤ (s.years - 2 : Nat) * (percent s.later price).ceil :=
        Int.mul_le_mul_of_nonneg_right (by omega) (by omega)
      omega

/-! ## Zrychlene odpisy — zaokrouhleni a zbytek po poslednim roce -/

private theorem accelerated_amount {c : Card} (r : Regular c) (m : c.method = .accelerated) (total left : Int) (d : Nat)
    (hd : c.years + d = c.schedule.years + if c.improved then 0 else 1) (h1 : 1 ≤ d) (hy : c.improved = true ∨ 0 < c.years) :
    annual c total left = (2 * (left : Rat) / (d : Rat)).ceil := by
  have : max 1 ((c.schedule.years + if c.improved then 0 else 1) - c.years) = d := by omega
  simp only [annual, m, r.raised, r.improvement, Int.lt_irrefl, gt_iff_lt, ite_false, this]
  rcases hy with h | h
  · simp [h]
  · simp [Nat.ne_of_gt h]

/-- Podil zaokrouhleny nahoru je nejmensi cela castka, ktera vynasobena delitelem pokryje delence. -/
private theorem ceil_div {x : Rat} {n d : Int} (hd : 0 < d) (hx : x = (n : Rat) / (d : Rat)) :
    n ≤ x.ceil * d ∧ (x.ceil - 1) * d < n := by
  have hd : (0 : Rat) < d := Rat.intCast_lt_intCast.mpr hd
  have bounds := ceil_spec x
  generalize x.ceil = a at *
  constructor
  · rw [← Rat.intCast_le_intCast, Rat.intCast_mul, ← Rat.not_lt, ← Rat.lt_div_iff hd, Rat.not_lt, ← hx]; exact bounds.1
  · rw [← Rat.intCast_lt_intCast, Rat.intCast_mul, ← Rat.lt_div_iff hd, ← hx, Rat.intCast_sub]; grind

/-- Je-li podil mezi nulou a zustatkem, omezeni odpisu zachova nejmensi dostacujici celou castku. -/
private theorem bounded_quotient {left n d : Int} {x : Rat} (hd : 0 < d) (hn : 0 < n)
    (cap : n ≤ left * d) (hx : x = (n : Rat) / d) :
    n ≤ bounded left x.ceil * d ∧ (bounded left x.ceil - 1) * d < n := by
  have rounded := ceil_div hd hx
  have positive : 0 < x.ceil := by
    apply Int.not_le.mp
    intro h
    have := Int.mul_le_mul_of_nonneg_right h (Int.le_of_lt hd)
    omega
  have fits : x.ceil ≤ left := by
    apply Int.not_lt.mp
    intro h
    have := Int.mul_le_mul_of_nonneg_right (show left ≤ x.ceil - 1 by omega) (Int.le_of_lt hd)
    omega
  rw [bounded_eq (by omega) (by omega), Int.min_eq_right fits]
  exact rounded

/-- § 32 odst. 2 pism. a) a odst. 5: prvni zrychleny odpis je nejmensi cela castka, ktera staci na podil ceny a koeficientu. -/
theorem accelerated_first (s : Schedule) (hs : s ∈ schedules) (building limited : Bool) (price : Int) (months : Nat)
    (h : threshold < price) :
    let amount := (charge (bought s .accelerated building limited price months)).amount
    price ≤ amount * s.years ∧ (amount - 1) * s.years < price := by
  have many := schedule_years s hs
  have positive : 0 < price := Int.lt_trans (by decide : 0 < threshold) h
  dsimp only
  rw [(bought_regular (.inr h)).amount]
  simp only [bought, Int.sub_zero, annual, raised]
  apply bounded_quotient (by omega) positive _ (by rw [Rat.intCast_natCast])
  simpa using Int.mul_le_mul_of_nonneg_left (show (1 : Int) ≤ s.years by omega) (Int.le_of_lt positive)

/-- § 32 odst. 2 pism. b), odst. 3 pism. b) a odst. 5: dalsi zrychleny odpis je nejmensi cela castka, ktera staci
na podil dvojnasobku zustatkove ceny a koeficientu snizeneho o pocet let. -/
theorem accelerated_later (c : Card) (h : eligible c = true) (hs : c.suspended = false) (sale : c.sale = false)
    (short : c.short = false) (hc : c.costs = 0) (hi : c.improvement = 0) (m : c.method = .accelerated) (hy : 0 < c.years)
    (hd : c.depreciated < c.price) :
    let rest := c.schedule.years + (if c.improved then 0 else 1) - c.years
    2 ≤ rest → 2 * (c.price - c.depreciated) ≤ (charge c).amount * rest ∧
      ((charge c).amount - 1) * rest < 2 * (c.price - c.depreciated) := by
  intro rest many
  have r : Regular c := ⟨h, hs, sale, short, hc, hi⟩
  have full := accelerated_amount r m c.price (c.price - c.depreciated) rest (by omega) (by omega) (.inr hy)
  rw [r.amount, full]
  apply bounded_quotient (by omega) (by omega) _ (by rw [Rat.intCast_mul]; rfl)
  rw [Int.mul_comm 2]
  exact Int.mul_le_mul_of_nonneg_left (by omega) (by omega)

/-- § 32 odst. 2 pism. b): co po kratsich obdobich zbude na dobu za koncem odpisovani, odepise se naraz i v kratsim obdobi. -/
theorem accelerated_overdue (c : Card) (h : eligible c = true) (hs : c.suspended = false) (opening : c.opening = true)
    (hi : c.improvement = 0) (first : c.improved = false) (m : c.method = .accelerated) (known : c.schedule ∈ schedules)
    (hy : c.schedule.years ≤ c.years) (hd : c.depreciated ≤ c.price + c.costs) :
    c.depreciated + (charge c).amount = c.price + c.costs := by
  have years := schedule_years c.schedule known
  have rest : max 1 ((c.schedule.years + if c.improved then 0 else 1) - c.years) = 1 := by simp [first]; omega
  have r : raised c = false := by simp [raised, first, hi]
  have whole : annual c (c.price + c.costs) (c.price + c.costs - c.depreciated) = 2 * (c.price + c.costs - c.depreciated) := by
    simp only [annual, m, r, hi, Int.lt_irrefl, gt_iff_lt, ite_false]
    rw [show (c.schedule.years + if false = true then 0 else 1) - c.years = (c.schedule.years + if c.improved then 0 else 1) - c.years by simp [first], rest]
    have hy0 : (c.years == 0) = false := by simp; omega
    rw [hy0]
    simp only [Bool.and_false, Bool.false_eq_true, ite_false]
    rw [show 2 * ((c.price + c.costs - c.depreciated : Int) : Rat) / ((1 : Nat) : Rat) = ((2 * (c.price + c.costs - c.depreciated) : Int) : Rat) by
      rw [Rat.intCast_mul]; simp; grind, Rat.ceil_intCast]
  have total : c.price + c.costs + c.improvement = c.price + c.costs := by omega
  simp only [charge, h, hs, opening, total, whole, m]
  cases c.short <;> cases c.sale <;> simp <;> unfold bounded pos <;> omega

/-! ## Zrychlene odpisy — doba odpisovani -/

/-- Plne odepsany majetek uz odpis nema. -/
private theorem depreciated_stays (n : Nat) (c : Card) (r : Regular c) (h : c.depreciated = c.price) :
    (after n c).depreciated = c.price := by
  induction n generalizing c with
  | zero => exact h
  | succ n ih =>
    have a : (charge c).amount = 0 := by rw [r.amount, h]; unfold bounded pos; omega
    rw [← after_following, ih _ r.following (by rw [following_depreciated, a, r.price]; omega), r.price]

/-- Trojuhelnikova mez: kdo ma pred odpisem aspon `(j + 2) (j + 3) / 2`, ma po nem aspon `(j + 1) (j + 2) / 2`. -/
private theorem triangle_step {left j b : Int} (hj : 0 ≤ j) (hb : 2 * b = (j + 1) * (j + 2)) (h : (j + 2) * (j + 3) ≤ 2 * left) :
    2 * left ≤ (left - b) * (j + 3) := by
  have e : 2 * (b * (j + 3)) = (j + 1) * ((j + 2) * (j + 3)) := by rw [← Int.mul_assoc, hb, Int.mul_assoc]
  have := Int.mul_le_mul_of_nonneg_left h (by omega : (0 : Int) ≤ j + 1)
  rw [← e] at this
  rw [Int.sub_mul, Int.mul_add]
  rw [Int.add_mul] at this
  rw [Int.mul_left_comm j 2 left, Int.mul_comm j left] at this
  omega

private theorem triangle_even (j : Nat) : ∃ b : Int, 2 * b = ((j : Int) + 1) * (j + 2) := by
  have : ((j : Int) + 1) * (j + 2) % 2 = 0 := by
    rw [Int.mul_emod]
    rcases (by omega : (j : Int) % 2 = 0 ∨ (j : Int) % 2 = 1) with h | h
    · rw [show ((j : Int) + 2) % 2 = 0 by omega]; simp
    · rw [show ((j : Int) + 1) % 2 = 0 by omega]; simp
  exact ⟨((j : Int) + 1) * (j + 2) / 2, by omega⟩

/-- Kdyz zbyva `j + 1` let, zrychleny odpis je dvojnasobek zustatku deleny `j + 2`. Dobehne presne v poslednim z nich. -/
private theorem accelerated_rest (total : Int) (j : Nat) (c : Card) (r : Regular c) (m : c.method = .accelerated)
    (hp : c.price = total) (h0 : c.depreciated ≤ total)
    (hj : c.years + (j + 2) = c.schedule.years + if c.improved then 0 else 1) (hy : c.improved = true ∨ 0 < c.years) :
    (after (j + 1) c).depreciated = total ∧
      (((j : Int) + 1) * (j + 2) ≤ 2 * (total - c.depreciated) → ∀ i < j + 1, (after i c).depreciated < total) := by
  induction j generalizing c with
  | zero =>
    have a : (charge c).amount = total - c.depreciated := by
      rw [r.amount, hp, accelerated_amount r m _ _ _ hj (by omega) hy]
      have : (2 * ((total - c.depreciated : Int) : Rat) / ((0 + 2 : Nat) : Rat)) = ((total - c.depreciated : Int) : Rat) := by
        grind
      rw [this, Rat.ceil_intCast]; unfold bounded pos; omega
    refine ⟨by rw [after, after, following_depreciated, a]; omega, fun h i hi => ?_⟩
    obtain rfl : i = 0 := by omega
    simp only [after]; omega
  | succ j ih =>
    rcases Int.lt_or_eq_of_le h0 with pos | done
    · have full := accelerated_amount r m total (total - c.depreciated) _ hj (by omega) hy
      generalize hl : total - c.depreciated = left at *
      have hl0 : 0 < left := by omega
      have hr : (0 : Rat) < left := by exact_mod_cast hl0
      have hd : (0 : Rat) < ((j + 1 + 2 : Nat) : Rat) := by exact_mod_cast (by omega : 0 < j + 1 + 2)
      have positive : 0 < (2 * (left : Rat) / ((j + 1 + 2 : Nat) : Rat)).ceil := ceil_pos ((Rat.lt_div_iff hd).mpr (by grind))
      have a : (charge c).amount = min left (2 * (left : Rat) / ((j + 1 + 2 : Nat) : Rat)).ceil := by
        rw [r.amount, hp, hl, full, bounded_eq (by omega) (by omega)]
      have next := ih (following c) r.following m (r.price.trans hp) (by rw [following_depreciated]; omega)
        (by rw [r.years, r.improved, a, ite_eq_left (by omega)]; simp only [following]; omega)
        (.inr (by rw [r.years, a, ite_eq_left (by omega)]; omega))
      refine ⟨by rw [← after_following]; exact next.1, fun h i hi => ?_⟩
      cases i with
      | zero => simp only [after]; omega
      | succ i =>
        rw [← after_following]
        refine next.2 ?_ i (by omega)
        rw [following_depreciated]
        obtain ⟨b, hb⟩ := triangle_even j
        have ceil : (2 * (left : Rat) / ((j + 1 + 2 : Nat) : Rat)).ceil ≤ left - b := by
          rw [Rat.ceil_le_iff, ← Rat.not_lt, Rat.lt_div_iff hd, Rat.not_lt]
          push_cast at h
          rw [show (j : Int) + 1 + 1 = j + 2 by omega, show (j : Int) + 1 + 2 = j + 3 by omega] at h
          have step := Rat.intCast_le_intCast.mpr (triangle_step (by omega) hb h)
          push_cast at step ⊢
          grind
        omega
    · refine ⟨by rw [depreciated_stays _ c r (done.trans hp.symm), hp], fun h => ?_⟩
      have : (0 : Int) < ((j + 1 : Nat) + 1) * ((j + 1 : Nat) + 2) := Int.mul_pos (by omega) (by omega)
      omega

/-- § 32 odst. 2 a 5: zrychlene odpisy skonci presne v poslednim roce doby odpisovani. -/
theorem accelerated_exact (s : Schedule) (hs : s ∈ schedules) (building limited : Bool) (price : Int) (months : Nat)
    (h : threshold < price) :
    (after s.years (bought s .accelerated building limited price months)).depreciated = price ∧
      ∀ n < s.years, (after n (bought s .accelerated building limited price months)).depreciated < price := by
  have h0 : 80000 < price := h
  have h1 : (80000 : Rat) < price := Rat.intCast_lt_intCast.mpr h0
  have regular : Regular (bought s .accelerated building limited price months) := bought_regular (.inr h)
  have bounds : 3 ≤ s.years ∧ 0 < ((price : Rat) / s.years).ceil ∧
      ((s.years - 2 : Nat) + 1 : Int) * ((s.years - 2 : Nat) + 2) ≤ 2 * (price - ((price : Rat) / s.years).ceil) := by
    have ceil := ceil_spec ((price : Rat) / s.years)
    generalize ((price : Rat) / s.years).ceil = a at *
    simp only [schedules, List.mem_cons, List.not_mem_nil, or_false] at hs
    rcases hs with rfl | rfl | rfl | rfl | rfl | rfl <;> dsimp only [Nat.reduceSub] at ceil ⊢ <;>
      refine ⟨by omega, Rat.intCast_lt_intCast.mp ?_, Rat.intCast_le_intCast.mp ?_⟩ <;>
      simp only [Rat.intCast_add, Rat.intCast_sub, Rat.intCast_mul, Int.cast_ofNat_Int, Rat.intCast_ofNat] <;> grind
  obtain ⟨many, positive, enough⟩ := bounds
  have remains : ((price : Rat) / s.years).ceil < price := by
    have product : (0 : Int) < ((s.years - 2 : Nat) + 1 : Int) * ((s.years - 2 : Nat) + 2) :=
      Int.mul_pos (by omega) (by omega)
    omega
  have a : (charge (bought s .accelerated building limited price months)).amount = ((price : Rat) / s.years).ceil := by
    rw [regular.amount]
    simp [bought, annual, raised, bounded_eq (by omega : 0 ≤ price) (Int.le_of_lt positive),
      Int.min_eq_right (Int.le_of_lt remains)]
  have d : (following (bought s .accelerated building limited price months)).depreciated = ((price : Rat) / s.years).ceil := by
    rw [following_depreciated, a]; exact Int.zero_add _
  have rest := accelerated_rest price (s.years - 2) _ regular.following rfl regular.price
    (by rw [d]; omega)
    (by rw [regular.years, a, ite_eq_left (by omega), regular.improved]; simp [bought, following]; omega)
    (.inr (by rw [regular.years, a, ite_eq_left (by omega)]; omega))
  rw [d, after_following] at rest
  refine ⟨by rw [show s.years = s.years - 2 + 1 + 1 by omega]; exact rest.1, fun n hn => ?_⟩
  cases n with
  | zero => simp only [after, bought]; omega
  | succ n => rw [← after_following]; exact rest.2 enough n (by omega)

/-! ## Technicke zhodnoceni -/

/-- Karta, ve ktere je zhodnoceni soucasti ceny a doba bezi od neho. -/
private def merged (c : Card) : Card :=
  { c with price := c.price + c.costs + c.improvement, costs := 0, improvement := 0, improved := raised c,
           years := if c.improvement > 0 then 0 else c.years }

private theorem following_merged (c : Card) (h : eligible c = true) (hi : 0 ≤ c.improvement) : following (merged c) = following c := by
  have e : eligible (merged c) = true := by
    simp only [eligible, merged, Bool.or_eq_true, Bool.and_eq_true, decide_eq_true_eq] at h ⊢
    rcases h with h | ⟨over, long⟩
    · exact .inl h
    · exact .inr ⟨decide_eq_true (by omega), long⟩
  have r : raised (merged c) = raised c := by simp [raised, merged]
  have p : (merged c).price + (merged c).costs + (merged c).improvement = c.price + c.costs + c.improvement := by simp [merged]
  have a (price left : Int) : annual (merged c) price left = annual c price left := by
    unfold annual
    rw [r]
    by_cases z : c.improvement > 0 <;> cases hm : c.method <;> simp_all [merged, raised]
    split <;> simp_all
  have amount : charge (merged c) = charge c := by
    unfold charge
    rw [e, h, p]
    simp only [a]
    simp [merged, allowedRatio]
  unfold following
  rw [amount, r]
  simp [merged]

/-- § 29 odst. 1: zhodnoceni dokoncene v prvnim roce odpisovani odpovida koupi za vyssi cenu. -/
theorem first_year_improvement (c : Card) (h : eligible c = true) (hi : 0 ≤ c.improvement) (hy : c.years = 0)
    (first : c.improved = false) :
    following c = following { c with price := c.price + c.improvement, improvement := 0 } := by
  have e : eligible { c with price := c.price + c.improvement, improvement := 0 } = true := by
    simp only [eligible, Bool.or_eq_true, Bool.and_eq_true, decide_eq_true_eq] at h ⊢
    rcases h with h | ⟨over, long⟩
    · exact .inl h
    · exact .inr ⟨by omega, long⟩
  rw [← following_merged c h hi, ← following_merged _ e (by simp)]
  congr 1
  simp [merged, raised, hy, first]
  omega

private theorem merged_regular {c : Card} (h : eligible c = true) (hs : c.suspended = false) (sale : c.sale = false)
    (short : c.short = false) (hi : 0 ≤ c.improvement) : Regular (merged c) := by
  refine ⟨?_, hs, sale, short, rfl, rfl⟩
  simp only [eligible, merged, Bool.or_eq_true, Bool.and_eq_true, decide_eq_true_eq] at h ⊢
  rcases h with h | ⟨over, long⟩
  · exact .inl h
  · exact .inr ⟨decide_eq_true (by omega), long⟩

private theorem after_merged (c : Card) (h : eligible c = true) (hi : 0 ≤ c.improvement) (n : Nat) :
    (after n (merged c)).depreciated = (after n c).depreciated := by
  cases n with
  | zero => rfl
  | succ n => rw [← after_following, ← after_following, following_merged c h hi]

/-- § 29 odst. 3 a § 31 odst. 8: po zhodnoceni se kazdy rok odepise stejny dil zvysene ceny, dokud neco zbyva. -/
theorem linear_improved (c : Card) (h : eligible c = true) (hs : c.suspended = false) (sale : c.sale = false)
    (short : c.short = false) (m : c.method = .linear) (known : c.schedule ∈ schedules) (hi : 0 < c.improvement) (hy : 0 < c.years)
    (h0 : 0 < c.price) (hc : 0 ≤ c.costs) (hd : c.depreciated ≤ c.price + c.costs) (n : Nat) :
    (after n c).depreciated = min (c.price + c.costs + c.improvement)
      (c.depreciated + n * (percent c.schedule.improved (c.price + c.costs + c.improvement : Int)).ceil) := by
  have r : raised c = true := by simp [raised, hi, hy]
  rw [← after_merged c h (by omega)]
  exact linear_rest c.schedule.improved _ (share_pos (rates_pos _ known).2.2 (by omega)) n _
    (merged_regular h hs sale short (by omega)) m rfl (by simp only [merged]; omega) (by simp [merged, r]) (.inl r)

/-- § 32 odst. 3: po zhodnoceni zrychlene odpisy dobehnou o rok driv, nez je doba odpisovani. Dokud zbyva pres 80 000 Kc,
neskonci driv. -/
theorem accelerated_improved (c : Card) (h : eligible c = true) (hs : c.suspended = false) (sale : c.sale = false)
    (short : c.short = false) (m : c.method = .accelerated) (known : c.schedule ∈ schedules) (hi : 0 < c.improvement)
    (hy : 0 < c.years) (hd : c.depreciated ≤ c.price + c.costs) :
    (after (c.schedule.years - 1) c).depreciated = c.price + c.costs + c.improvement ∧
      (threshold < c.price + c.costs + c.improvement - c.depreciated →
        ∀ n < c.schedule.years - 1, (after n c).depreciated < c.price + c.costs + c.improvement) := by
  have r : raised c = true := by simp [raised, hy, hi]
  have years : 3 ≤ c.schedule.years ∧
      ((c.schedule.years - 2 : Nat) + 1 : Int) * ((c.schedule.years - 2 : Nat) + 2) ≤ 160000 := by
    revert known; generalize c.schedule = s; revert s; decide +kernel
  have rest := accelerated_rest _ (c.schedule.years - 2) _ (merged_regular h hs sale short (by omega)) m rfl
    (by simp only [merged]; omega) (by simp only [merged, r, ite_true]; rw [ite_eq_left (by omega)]; omega) (.inl r)
  simp only [after_merged c h (by omega : 0 ≤ c.improvement)] at rest
  rw [show c.schedule.years - 1 = c.schedule.years - 2 + 1 by omega]
  refine ⟨rest.1, fun much => rest.2 ?_⟩
  have much : 80000 < c.price + c.costs + c.improvement - c.depreciated := much
  simp only [merged]; omega

/-! ## Mimoradne odpisy po mesicich -/

/-- Pomernou cast ceny v prvnim roce doplnuji zbyvajici mesice do celeho roku. -/
private theorem month_shares {price : Int} {months rest : Nat} (hp : (0 : Rat) ≤ price)
    (hm : months ≤ 11) (hr : months + rest = 12) :
    (0 : Rat) ≤ price * months ∧ (price : Rat) ≤ price * rest ∧
    (price : Rat) * months + price * rest = price * 12 := by
  have sum := congrArg (Nat.cast (R := Rat)) hr
  push_cast at sum
  have one : (1 : Rat) ≤ rest := by simpa using Rat.natCast_le_natCast.mpr (show 1 ≤ rest by omega)
  refine ⟨Rat.mul_nonneg hp Rat.natCast_nonneg, ?_, by rw [← Rat.mul_add, sum]⟩
  simpa using Rat.mul_le_mul_of_nonneg_left one hp

/-- § 30a do roku 2023: skupina 1 se odepise za dvanact mesicu od mesice po zarazeni, tedy do konce druheho roku. -/
theorem extraordinary_first_exact (s : Schedule) (building limited : Bool) (price : Int) (months : Nat) (hm : months ≤ 11)
    (h : threshold < price) :
    let c := bought s .extraordinaryFirst building limited price months
    (after 1 c).depreciated = ((price : Rat) * months / 12).ceil ∧ (after 2 c).depreciated = price := by
  intro c
  have h0 : 80000 < price := h
  have regular : Regular c := bought_regular (.inr h)
  have hp : (80000 : Rat) < price := Rat.intCast_lt_intCast.mpr h0
  obtain ⟨rest, hr⟩ : ∃ rest : Nat, months + rest = 12 := ⟨12 - months, by omega⟩
  obtain ⟨product0, product, split⟩ := month_shares (price := price) (by grind) hm hr
  have first := ceil_spec ((price : Rat) * months / 12)
  have second := ceil_spec ((price : Rat) * rest / 12)
  have a1 : (charge c).amount = ((price : Rat) * months / 12).ceil := by
    rw [regular.amount]
    have : annual c c.price (c.price - c.depreciated) = ((price : Rat) * (min months (12 - 0) : Nat) / 12).ceil := rfl
    rw [this, show min months (12 - 0) = months by omega, show c.price - c.depreciated = price from Int.sub_zero _,
      bounded_eq (by omega) (ceil_nonneg (by grind))]
    have : ((price : Rat) * months / 12).ceil ≤ price := Rat.ceil_le_iff.mpr (by grind)
    omega
  have d1 : (following c).depreciated = ((price : Rat) * months / 12).ceil := by
    rw [following_depreciated, a1]; exact Int.zero_add _
  refine ⟨d1, ?_⟩
  rw [show after 2 c = following (following c) from rfl, following_depreciated, regular.following.amount, regular.price, d1]
  have : annual (following c) c.price (c.price - ((price : Rat) * months / 12).ceil) =
      ((price : Rat) * (min 12 (12 - (0 + months)) : Nat) / 12).ceil := rfl
  rw [this, show min 12 (12 - (0 + months)) = rest by omega, show c.price = price from rfl]
  have enough : price ≤ ((price : Rat) * months / 12).ceil + ((price : Rat) * rest / 12).ceil := by
    rw [← Rat.intCast_le_intCast, Rat.intCast_add]; grind
  have some_left : ((price : Rat) * months / 12).ceil ≤ price := Rat.ceil_le_iff.mpr (by grind)
  unfold bounded pos; omega

/-- Jeden rok mimoradnych odpisu muze zahrnovat mesice z obou dvanactimesicnich obdobi. -/
private theorem extraordinary_step {price : Int} (hp : (0 : Rat) ≤ price) {c : Card} (r : Regular c)
    (p : c.price = price) (paid : c.depreciated ≤ price) (first second : Nat) (m : c.method = .extraordinary)
    (hf : min c.months (12 - c.monthsBefore) = first) (hs : min c.months (24 - c.monthsBefore) - first = second) :
    (following c).depreciated =
      min price (c.depreciated + ((percent 60 price * first + percent 40 price * second) / 12).ceil) := by
  have value : annual c price (price - c.depreciated) =
      ((percent 60 price * first + percent 40 price * second) / 12).ceil := by
    simp only [annual, m, hf, hs]
    rfl
  have nonneg : 0 ≤ (percent 60 price * first + percent 40 price * second) / 12 := by
    have := Rat.mul_nonneg hp (@Rat.natCast_nonneg first)
    have := Rat.mul_nonneg hp (@Rat.natCast_nonneg second)
    unfold percent
    grind
  rw [following_depreciated, r.amount, p, value, bounded_eq (by omega) (ceil_nonneg nonneg)]
  omega

/-- § 30a odst. 1 a 2: za prvnich dvanact mesicu 60 % ceny, za dalsich dvanact zbytek, na cele mesice od mesice po zarazeni.
Zaokrouhleni prida v kazdem roce mene nez korunu. Ve tretim roce je odepsano vse. -/
theorem extraordinary_exact (s : Schedule) (building limited : Bool) (price : Int) (months : Nat) (hm : months ≤ 11)
    (h : threshold < price) :
    let c := bought s .extraordinary building limited price months
    let accrued : Rat := percent 60 price + percent 40 price * months / 12
    (after 1 c).depreciated = (percent 60 price * months / 12).ceil ∧
      accrued ≤ (after 2 c).depreciated ∧ (after 2 c).depreciated < accrued + 2 ∧
      (after 2 c).depreciated < price ∧ (after 3 c).depreciated = price := by
  intro c accrued
  have h0 : 80000 < price := h
  have regular : Regular c := bought_regular (.inr h)
  have hp : (80000 : Rat) < price := Rat.intCast_lt_intCast.mpr h0
  obtain ⟨rest, hr⟩ : ∃ rest : Nat, months + rest = 12 := ⟨12 - months, by omega⟩
  obtain ⟨product0, product, split⟩ := month_shares (price := price) (by grind) hm hr
  have nonneg : (0 : Rat) ≤ price := by grind
  have d1 := extraordinary_step nonneg regular rfl (by simp only [c, bought]; omega) months 0 rfl
    (by simp only [c, bought]; omega) (by simp only [c, bought]; omega)
  have d2 := extraordinary_step nonneg regular.following regular.price (by rw [d1]; omega) rest months rfl
    (by simp only [following, c, bought]; omega) (by simp only [following, c, bought]; omega)
  have d3 := extraordinary_step nonneg regular.following.following (regular.following.price.trans regular.price)
    (by rw [d2]; omega) 0 rest rfl
    (by simp only [following, c, bought]; omega) (by simp only [following, c, bought]; omega)
  have early : percent 60 price = price * 60 / 100 := rfl
  have late : percent 40 price = price * 40 / 100 := rfl
  have p1 : percent 60 price * months = price * months * 60 / 100 := by rw [early]; grind
  have p2 : percent 60 price * rest = price * rest * 60 / 100 := by rw [early]; grind
  have p3 : percent 40 price * months = price * months * 40 / 100 := by rw [late]; grind
  have p4 : percent 40 price * rest = price * rest * 40 / 100 := by rw [late]; grind
  have x1 := ceil_spec (percent 60 price * months / 12)
  have x2 := ceil_spec ((percent 60 price * rest + percent 40 price * months) / 12)
  have x3 := ceil_spec ((percent 60 price * (0 : Nat) + percent 40 price * rest) / 12)
  have p0 : percent 60 price * ((0 : Nat) : Rat) = 0 := by simp
  have e1 : (percent 60 price * months + percent 40 price * (0 : Nat)) / 12 = percent 60 price * months / 12 := by simp; grind
  rw [e1, show c.depreciated = 0 from rfl, Int.zero_add] at d1
  have b1 : (percent 60 price * months / 12).ceil ≤ price := Rat.ceil_le_iff.mpr (by grind)
  have b2 : (percent 60 price * months / 12).ceil + ((percent 60 price * rest + percent 40 price * months) / 12).ceil < price := by
    rw [← Rat.intCast_lt_intCast, Rat.intCast_add]; grind
  have b3 : price ≤ (percent 60 price * months / 12).ceil + ((percent 60 price * rest + percent 40 price * months) / 12).ceil +
      ((percent 60 price * (0 : Nat) + percent 40 price * rest) / 12).ceil := by
    rw [← Rat.intCast_le_intCast, Rat.intCast_add, Rat.intCast_add]
    rw [p0] at x3 ⊢
    grind
  replace d1 : (after 1 c).depreciated = (percent 60 price * months / 12).ceil := d1.trans (by omega)
  replace d2 : (after 2 c).depreciated = (percent 60 price * months / 12).ceil +
      ((percent 60 price * rest + percent 40 price * months) / 12).ceil := d2.trans (by
    rw [show (following c).depreciated = _ from d1]; omega)
  refine ⟨d1, ?_, ?_, by omega, d3.trans ?_⟩
  · rw [d2, Rat.intCast_add]; grind
  · rw [d2, Rat.intCast_add]; grind
  · rw [show (following (following c)).depreciated = _ from d2]; omega

/-- § 30a: mimoradne odpisy skonci po dvanacti, u skupiny 2 a bezemisnich vozidel po dvaceti ctyrech mesicich. -/
theorem extraordinary_ends (c : Card) (m : c.method = .extraordinaryFirst ∨ c.method = .extraordinary)
    (over : (if c.method = .extraordinary then 24 else 12) ≤ c.monthsBefore) : (charge c).amount = 0 := by
  have none : ((0 : Rat) / 12).ceil = 0 := by decide +kernel
  have nothing : ((0 + 0 : Rat) / 12).ceil = 0 := by decide +kernel
  rcases m with m | m <;> simp only [m, reduceCtorEq, ite_true, ite_false] at over
  · have : min c.months (12 - c.monthsBefore) = 0 := by omega
    simp only [charge, annual, m, this]
    simp [bounded, pos, none]; omega
  · have f : min c.months (12 - c.monthsBefore) = 0 := by omega
    have s : min c.months (24 - c.monthsBefore) - 0 = 0 := by omega
    simp only [charge, annual, m, f, s]
    simp [bounded, pos, nothing]; omega

end CzLaw.Zdp.Odpisy

import CzLaw.DanovyRad.Deadlines.Model

/-!
# CzLaw.DanovyRad.Deadlines — posunuty den lhuty je pracovni (§ 33 odst. 4 danoveho radu)

Svatky roku staci spocitat jednou a kazdy den pak overit jen podle jeho poradi. Prevod data na cislo dne a zpet proto
dokazujeme aritmeticky. Vycet pres `isWorkingDay` by svatky i Velikonoce pocital znovu pro kazdy z 3 288 dnu.
-/

namespace CzLaw.DanovyRad.Deadlines

open Std.Time

/-- Omezeni na rozsah nemeni hodnotu, ktera v nem uz lezi. -/
private theorem clip_eq {lo hi x : Int} (h : lo ≤ hi) (hx : lo ≤ x ∧ x ≤ hi) :
    Internal.Bounded.LE.clip x h = ⟨x, hx⟩ := by
  exact (dite_eq_left hx.1).trans (dite_eq_left hx.2)

private theorem month_length (leap : Bool) (m : Int) (hm : 1 ≤ m ∧ m ≤ 12) :
    (Month.Ordinal.days leap ⟨m, hm⟩).val =
      if m = 2 then (if leap then 29 else 28) else if m = 4 ∨ m = 6 ∨ m = 9 ∨ m = 11 then 30 else 31 := by
  have : m = 1 ∨ m = 2 ∨ m = 3 ∨ m = 4 ∨ m = 5 ∨ m = 6 ∨ m = 7 ∨ m = 8 ∨ m = 9 ∨ m = 10 ∨ m = 11 ∨ m = 12 := by omega
  rcases this with h | h | h | h | h | h | h | h | h | h | h | h <;> subst h <;> cases leap <;> rfl

/-- Datum ze slozek, ktere existuji, se nezkrati. -/
private theorem clip_parts (y : Year.Offset) (m d : Int) (hm : 1 ≤ m ∧ m ≤ 12) (hd : 1 ≤ d ∧ d ≤ 31)
    (fits : d ≤ (Month.Ordinal.days y.isLeap ⟨m, hm⟩).val) :
    PlainDate.ofYearMonthDayClip y (.clip m (by decide)) (.clip d (by decide)) =
      ⟨y, ⟨m, hm⟩, ⟨d, hd⟩, fits⟩ := by
  have e : Month.Ordinal.clipDay y.isLeap ⟨m, hm⟩ ⟨d, hd⟩ = ⟨d, hd⟩ := by
    unfold Month.Ordinal.clipDay
    exact ite_eq_right (by show ¬ d > _; omega)
  simp only [PlainDate.ofYearMonthDayClip, clip_eq _ hm, clip_eq _ hd, e]

private theorem leap_eq (y : Int) (h : 2000 < y ∧ y < 2100) : (Year.Offset.ofInt y).isLeap = decide (y % 4 = 0) := by
  have h4 : (y.tmod 4 = 0 ∧ (y.tmod 100 ≠ 0 ∨ y.tmod 400 = 0)) ↔ y % 4 = 0 := by
    rw [Int.tmod_eq_emod_of_nonneg (by omega), Int.tmod_eq_emod_of_nonneg (by omega), Int.tmod_eq_emod_of_nonneg (by omega)]
    omega
  exact decide_eq_decide.mpr h4

/-- Slozky data pro den s danym cislem. Rok se pocita od brezna, proto leden a unor patri k predchozimu. -/
private theorem ofEpochDay_eq (z : Int) (h : 18262 ≤ z ∧ z ≤ 21600) :
    ∃ (y m d : Int) (hm : 1 ≤ m ∧ m ≤ 12) (hd : 1 ≤ d ∧ d ≤ 31) (v : _),
      PlainDate.ofEpochDay (.ofInt z) = ⟨.ofInt y, ⟨m, hm⟩, ⟨d, hd⟩, v⟩ ∧ 2020 ≤ y ∧ y ≤ 2029 ∧
      (153 * (m + (if m > 2 then -3 else 9)) + 2) / 5 + d =
        z + 1 - (365 * ((if m > 2 then y else y - 1) - 2000) + ((if m > 2 then y else y - 1) - 2000) / 4 + 11017) := by
  obtain ⟨c, hc⟩ : ∃ c, c = z - 11017 := ⟨_, rfl⟩
  obtain ⟨q, hq⟩ : ∃ q, q = (c - c / 1460) / 365 := ⟨_, rfl⟩
  obtain ⟨w, hw⟩ : ∃ w, w = c - (365 * q + q / 4) := ⟨_, rfl⟩
  obtain ⟨p, hp⟩ : ∃ p, p = (5 * w + 2) / 153 := ⟨_, rfl⟩
  have hp' : 0 ≤ p ∧ p ≤ 11 ∧ 0 ≤ w ∧ w ≤ 365 ∧ 19 ≤ q ∧ q ≤ 29 := by omega
  -- Den 29. unora ma jen rok, ktery konci prestupnym dnem.
  have last : w = 365 → q % 4 = 3 := by
    have : q = 19 ∨ q = 20 ∨ q = 21 ∨ q = 22 ∨ q = 23 ∨ q = 24 ∨ q = 25 ∨ q = 26 ∨ q = 27 ∨ q = 28 ∨ q = 29 := by omega
    rcases this with h | h | h | h | h | h | h | h | h | h | h <;> subst h <;> omega
  have e : PlainDate.ofEpochDay (.ofInt z) = .ofYearMonthDayClip
      (.ofInt (q + 2000 + (if p + (if p < 10 then 3 else -9) ≤ 2 then 1 else 0)))
      (.clip (p + (if p < 10 then 3 else -9)) (by decide)) (.clip (w - (153 * p + 2) / 5 + 1) (by decide)) := by
    have e1 : (z + 719468).tdiv 146097 = 5 := by rw [Int.tdiv_eq_ediv_of_nonneg (by omega)]; omega
    have e2 : z + 719468 - 5 * 146097 = c := by omega
    have e3 : (c - c.tdiv 1460 + c.tdiv 36524 - c.tdiv 146096).tdiv 365 = q := by
      rw [Int.tdiv_eq_ediv_of_nonneg (a := c) (by omega), Int.tdiv_eq_ediv_of_nonneg (a := c) (by omega),
        Int.tdiv_eq_ediv_of_nonneg (a := c) (by omega), show c / 36524 = 0 by omega, show c / 146096 = 0 by omega,
        Int.tdiv_eq_ediv_of_nonneg (by omega)]; omega
    have e4 : c - (365 * q + q.tdiv 4 - q.tdiv 100) = w := by
      rw [Int.tdiv_eq_ediv_of_nonneg (by omega), Int.tdiv_eq_ediv_of_nonneg (by omega)]; omega
    have e5 : (5 * w + 2).tdiv 153 = p := by rw [Int.tdiv_eq_ediv_of_nonneg (by omega)]; omega
    have e6 : (153 * p + 2).tdiv 5 = (153 * p + 2) / 5 := Int.tdiv_eq_ediv_of_nonneg (by omega)
    unfold PlainDate.ofEpochDay
    simp only [show (Day.Offset.ofInt z).toInt = z from rfl, show z + 719468 ≥ 0 by omega, ite_true, e1, e2, e3, e4, e5, e6]
    rfl
  obtain ⟨m, hm⟩ : ∃ m, m = p + (if p < 10 then 3 else -9) := ⟨_, rfl⟩
  obtain ⟨y, hy⟩ : ∃ y, y = q + 2000 + (if m ≤ 2 then 1 else 0) := ⟨_, rfl⟩
  obtain ⟨d, hd⟩ : ∃ d, d = w - (153 * p + 2) / 5 + 1 := ⟨_, rfl⟩
  rw [← hm, ← hy, ← hd] at e
  have bm : 1 ≤ m ∧ m ≤ 12 := by omega
  have bd : 1 ≤ d ∧ d ≤ 31 := by omega
  have fits : d ≤ (Month.Ordinal.days (Year.Offset.ofInt y).isLeap ⟨m, bm⟩).val := by
    rw [month_length, leap_eq y (by omega)]
    simp only [decide_eq_true_eq]
    omega
  refine ⟨y, m, d, bm, bd, fits, e.trans (clip_parts _ _ _ bm bd fits), by omega, by omega, ?_⟩
  by_cases s : p < 10
  · simp only [s, ite_true] at hm
    simp only [show m > 2 by omega, show ¬ m ≤ 2 by omega, ite_true, ite_false] at hy ⊢
    rw [show y - 2000 = q by omega, show m + -3 = p by omega]
    omega
  · simp only [s, ite_false] at hm
    simp only [show ¬ m > 2 by omega, show m ≤ 2 by omega, ite_true, ite_false] at hy ⊢
    rw [show y - 1 - 2000 = q by omega, show m + 9 = p by omega]
    omega

/-- Cislo dne ze slozek data. -/
private theorem number_of_mk (y m d : Int) (hm : 1 ≤ m ∧ m ≤ 12) (hd v) (hy : 2020 ≤ y ∧ y ≤ 2029) :
    (PlainDate.mk (.ofInt y) ⟨m, hm⟩ ⟨d, hd⟩ v).toEpochDay.val =
      365 * ((if m > 2 then y else y - 1) - 2000) + ((if m > 2 then y else y - 1) - 2000) / 4 + 11017 +
        (153 * (m + (if m > 2 then -3 else 9)) + 2) / 5 + d - 1 := by
  obtain ⟨a, ha⟩ : ∃ a, a = if m > 2 then y else y - 1 := ⟨_, rfl⟩
  have e1 : a.tdiv 400 = 5 := by rw [Int.tdiv_eq_ediv_of_nonneg (by omega)]; omega
  have e2 : (a - 5 * 400).tdiv 4 = (a - 2000) / 4 := Int.tdiv_eq_ediv_of_nonneg (by omega)
  have e3 : (a - 5 * 400).tdiv 100 = 0 := by rw [Int.tdiv_eq_ediv_of_nonneg (by omega)]; omega
  have e4 : (153 * (m + (if m > 2 then -3 else 9)) + 2).tdiv 5 = (153 * (m + (if m > 2 then -3 else 9)) + 2) / 5 :=
    Int.tdiv_eq_ediv_of_nonneg (by omega)
  have e : (PlainDate.mk (.ofInt y) ⟨m, hm⟩ ⟨d, hd⟩ v).toEpochDay.val =
      (let a : Int := if m > 2 then y else y - 1
       let era : Int := (if a ≥ 0 then a else a - 399).tdiv 400
       era * 146097 + ((a - era * 400) * 365 + (a - era * 400).tdiv 4 - (a - era * 400).tdiv 100 +
         ((153 * (m + (if m > 2 then -3 else 9)) + 2).tdiv 5 + d - 1)) - 719468) := rfl
  rw [e]
  simp only [← ha, show a ≥ 0 by omega, ite_true, e1, e2, e3, e4]
  omega

/-- Prevod cisla dne na datum a zpet vrati totez cislo. -/
private theorem round_trip (z : Int) (h : 18262 ≤ z ∧ z ≤ 21600) :
    (PlainDate.ofEpochDay (.ofInt z)).toEpochDay.val = z ∧
    2020 ≤ (PlainDate.ofEpochDay (.ofInt z)).year.toInt ∧ (PlainDate.ofEpochDay (.ofInt z)).year.toInt ≤ 2029 := by
  obtain ⟨y, m, d, hm, hd, v, e, y1, y2, s⟩ := ofEpochDay_eq z h
  rw [e]
  exact ⟨by rw [number_of_mk y m d hm hd v ⟨y1, y2⟩]; omega, y1, y2⟩

private theorem addDays_number (z : Int) (h : 18262 ≤ z ∧ z ≤ 21600) (n : Nat) :
    (PlainDate.ofEpochDay (.ofInt z)).addDays (Day.Offset.ofNat n) = .ofEpochDay (.ofInt (z + n)) := by
  have e : (PlainDate.ofEpochDay (.ofInt z)).toEpochDay = Day.Offset.ofInt z := Internal.UnitVal.ext (round_trip z h).1
  unfold PlainDate.addDays
  rw [e]
  rfl

/-- Roky, do kterych muze posunuta lhuta spadnout. -/
private def years : List Int := [2020, 2021, 2022, 2023, 2024, 2025, 2026, 2027, 2028, 2029]

/-- Svatky let 2020 az 2029 jako bity jednoho cisla. Bit 0 patri 1. lednu 2020. -/
private def holidayBits : Nat :=
  (years.flatMap holidays).foldl (fun m d => m ||| 1 <<< (d.toEpochDay.val - 18262).toNat) 0

/-- Den s danym poradim od 1. ledna 2020, ktery byl ve stredu, neni sobota, nedele ani svatek. -/
private def ordinary (n : Nat) : Bool := n % 7 != 3 && n % 7 != 4 && !holidayBits.testBit n

private theorem bits_cover : (years.all fun y => (holidays y).all fun d =>
    holidayBits.testBit (d.toEpochDay.val - 18262).toNat) = true := by decide +kernel

/-- Nejvyse devaty den po kazdem dni let 2020 az 2028 je bezny. -/
private theorem ordinary_follows : ((List.range 3300).all fun n => (List.range 10).any fun k => ordinary (n + k)) = true := by
  decide +kernel

private theorem weekday_number (d : PlainDate) (n : Nat) (h : d.toEpochDay.val = 18262 + n) (sat : n % 7 ≠ 3) (sun : n % 7 ≠ 4) :
    d.weekday ≠ .saturday ∧ d.weekday ≠ .sunday := by
  have e : d.weekday = .ofOrdinal (Internal.Bounded.LE.ofNatWrapping ((18262 + (n : Int) + 4) % 7) (by decide)) := by
    unfold PlainDate.weekday
    rw [h]
    simp only [show (18262 + (n : Int)) ≥ -4 by omega, ite_true]
  have r : (18262 + (n : Int) + 4) % 7 = 1 ∨ (18262 + (n : Int) + 4) % 7 = 2 ∨ (18262 + (n : Int) + 4) % 7 = 3 ∨
      (18262 + (n : Int) + 4) % 7 = 4 ∨ (18262 + (n : Int) + 4) % 7 = 5 := by omega
  rw [e]
  rcases r with r | r | r | r | r <;> rw [r] <;> decide

/-- Bezny den je pracovni podle § 33 odst. 4. -/
private theorem working_of_ordinary (n : Nat) (h : n ≤ 3338) (o : ordinary n = true) :
    isWorkingDay (.ofEpochDay (.ofInt (18262 + n))) = true := by
  obtain ⟨number, y1, y2⟩ := round_trip (18262 + n) (by omega)
  generalize PlainDate.ofEpochDay (.ofInt (18262 + n)) = d at *
  simp only [ordinary, Bool.and_eq_true, bne_iff_ne, ne_eq, Bool.not_eq_true'] at o
  obtain ⟨sat, sun⟩ := weekday_number d n number o.1.1 o.1.2
  have free : (holidays d.year.toInt).any (·.toEpochDay.val == d.toEpochDay.val) = false := by
    rw [List.any_eq_false]
    intro f hf same
    have known : d.year.toInt ∈ years := by simp only [years, List.mem_cons, List.not_mem_nil, or_false]; omega
    have bit := List.all_eq_true.mp (List.all_eq_true.mp bits_cover _ known) f hf
    rw [eq_of_beq same, number, show (18262 + (n : Int) - 18262).toNat = n by omega, o.2] at bit
    exact Bool.false_ne_true bit
  simp [isWorkingDay, sat, sun, free]

private theorem last_working (n : Nat) (h : n < 3300) : isWorkingDay (lastDay (.ofEpochDay (.ofInt (18262 + n)))) = true := by
  obtain ⟨k, hk, o⟩ := List.any_eq_true.mp (List.all_eq_true.mp ordinary_follows n (List.mem_range.mpr h))
  have small := List.mem_range.mp hk
  have w := working_of_ordinary (n + k) (by omega) o
  unfold lastDay
  cases f : ((List.range 10).map fun i => (PlainDate.ofEpochDay (.ofInt (18262 + n))).addDays (Day.Offset.ofNat i)).find? isWorkingDay with
  | some d => exact List.find?_some f
  | none =>
    refine absurd w (List.find?_eq_none.mp f _ (List.mem_map.mpr ⟨k, hk, ?_⟩))
    rw [addDays_number _ (by omega)]
    congr 2
    omega

/-- Vsechny dny jednoho kalendarniho roku vcetne 29. unora v prestupnem roce. -/
private def workingAfterShift (year : Int) (days : Nat) : Bool :=
  ((List.range days).map fun n => lastDay ((dayOf year 1 1).addDays (Day.Offset.ofNat n))).all isWorkingDay

private theorem year_works (year : Int) (days first : Nat) (start : dayOf year 1 1 = .ofEpochDay (.ofInt (18262 + first)))
    (h : first + days ≤ 3300) : workingAfterShift year days = true := by
  simp only [workingAfterShift, List.all_map, List.all_eq_true, List.mem_range, Function.comp_apply]
  intro n hn
  rw [start, addDays_number _ (by omega), show (18262 + (first : Int) + n) = 18262 + ((first + n : Nat) : Int) by omega]
  exact last_working _ (by omega)

/-- § 33 odst. 4: posunuty den je pracovni pro kazdy den let 2020 az 2028. -/
theorem last_day_is_working :
    workingAfterShift 2020 366 = true ∧
    workingAfterShift 2021 365 = true ∧
    workingAfterShift 2022 365 = true ∧
    workingAfterShift 2023 365 = true ∧
    workingAfterShift 2024 366 = true ∧
    workingAfterShift 2025 365 = true ∧
    workingAfterShift 2026 365 = true ∧
    workingAfterShift 2027 365 = true ∧
    workingAfterShift 2028 366 = true :=
  ⟨year_works _ _ 0 rfl (by decide),
   year_works _ _ 366 rfl (by decide),
   year_works _ _ 731 rfl (by decide),
   year_works _ _ 1096 rfl (by decide),
   year_works _ _ 1461 rfl (by decide),
   year_works _ _ 1827 rfl (by decide),
   year_works _ _ 2192 rfl (by decide),
   year_works _ _ 2557 rfl (by decide),
   year_works _ _ 2922 rfl (by decide)⟩

end CzLaw.DanovyRad.Deadlines

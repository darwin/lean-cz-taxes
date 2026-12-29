import CzLaw.Zdp.Dpfo.Properties

/-! # CzLaw.Zdp.Dpfo.CreditTheorems — meze slev za umisteni ditete a evidenci trzeb -/

namespace CzLaw.Zdp.Dpfo

/-! ## § 35bd — sleva za umisteni ditete ve vice domacnostech -/

/-- § 35bd odst. 1 a 2 v roce 2027: jedina domacnost ma cely strop 24 900 Kc, dve polovinu a tri tretinu. Pri dohode na 70 a
30 %, kterou uvadi duvodova zprava, je to 17 430 a 7 470 Kc. Dohoda nad minimalni mzdu strop nezvysi. -/
theorem preschool_maximum_2027 :
    [1, 2, 3].map (fun n => preschoolMaximum p2027 { expenses := 0, households := n }) = [24900, 12450, 8300] ∧
    [17430, 7470, 30000].map (fun agreed => preschoolMaximum p2027 { expenses := 0, households := 2, agreedMaximum := some agreed }) =
      [17430, 7470, 24900] ∧
    [12449, 12451].map (fun paid => preschoolCredit p2027 { preschool := [{ expenses := paid, households := 2 }] }) =
      [12449, 12450] := by decide +kernel

/-- § 35bd odst. 2: nejvyssi slevy ze vsech `n` domacnosti nedaji dohromady vic nez minimalni mzdu. Zaokrouhlenim dolu se
z ni ztrati mene nez koruna na domacnost. -/
theorem preschool_maximum_split (p : Params) (from2027 : p.period.from2027 = true) {n : Nat} (one : 0 < n) :
    let share := preschoolMaximum p { expenses := 0, households := n }
    n * share ≤ p.minimumWage ∧ p.minimumWage < n * share + n := by
  simp only [preschoolMaximum, from2027, ite_true]
  exact ⟨Int.mul_ediv_self_le (by omega), Int.lt_mul_ediv_self_add (by omega)⟩

/-- § 35bb odst. 4 do konce roku 2023: strop na dite je vzdy cela minimalni mzda. Pocet domacnosti ani dohoda ho nemeni. -/
theorem preschool_maximum_before_2027 (p : Params) (earlier : p.period.from2027 = false) (x : PreschoolPlacement) :
    preschoolMaximum p x = p.minimumWage := by simp [preschoolMaximum, earlier]

/-! ## § 35be — sleva na evidenci trzeb -/

/-- § 35be odst. 1: sleva neni zaporna a nepresahne 5 000 Kc. -/
theorem sales_registration_bounds (p : Params) (t : Taxpayer) :
    0 ≤ salesRegistrationCredit p t ∧ salesRegistrationCredit p t ≤ 5000 := by
  have := pos_nonneg (percent salesRegistrationPct (partial7 t) - taxpayerCredit p).floor
  unfold salesRegistrationCredit creditSalesRegistration
  split <;> omega

/-- § 35be odst. 1 a § 146 odst. 1 a 3 danoveho radu: sleva zaokrouhlena na cele Kc dolu da tutez dan jako presna sleva a dan
zaokrouhlena az nakonec nahoru. -/
theorem sales_registration_rounding (p : Params) (t : Taxpayer) (tax : Int)
    (eligible : (p.period.from2027 && t.selfEmployed.firstRegisteredSale) = true) :
    let exact : Rat := min 5000 (max 0 (percent 15 (partial7 t) - taxpayerCredit p))
    tax - salesRegistrationCredit p t = ((tax : Rat) - exact).ceil := by
  simp only [salesRegistrationCredit, eligible, ite_true, creditSalesRegistration, salesRegistrationPct, pos]
  rw [show ((15 : Int) : Rat) = 15 by rfl]
  generalize percent 15 (partial7 t) - (taxpayerCredit p : Rat) = d
  have low := Rat.floor_le d
  have high := Rat.floor_lt_iff.mp (show d.floor < d.floor + 1 by omega)
  have near : ((min 5000 (max d.floor 0) : Int) : Rat) ≤ min 5000 (max 0 d) ∧
      min 5000 (max 0 d) < ((min 5000 (max d.floor 0) : Int) : Rat) + 1 := by
    by_cases zero : d < 0
    · have : d.floor < 0 := Rat.floor_lt_iff.mpr zero
      rw [show min 5000 (max d.floor 0) = 0 by omega]
      grind
    by_cases full : 5000 ≤ d
    · have : 5000 ≤ d.floor := Rat.le_floor_iff.mpr full
      rw [show min 5000 (max d.floor 0) = 5000 by omega]
      grind
    have : 0 ≤ d.floor := Rat.le_floor_iff.mpr (by grind)
    have : d.floor < 5000 := Rat.floor_lt_iff.mpr (by grind)
    rw [show min 5000 (max d.floor 0) = d.floor by omega]
    grind
  generalize min 5000 (max d.floor 0) = c at near
  generalize min 5000 (max 0 d) = x at near
  apply Int.le_antisymm
  · refine Int.le_of_sub_one_lt (Rat.lt_ceil_iff.mpr ?_)
    push_cast
    grind
  · refine Rat.ceil_le_iff.mpr ?_
    push_cast
    grind

/-- OSVC jen se ziskem ze skutecnych vydaju a bez dalsich slev, ktera letos poprve zaevidovala trzbu. -/
def newlyRegistered (profit : Int) : Taxpayer :=
  { selfEmployed := { trade := profit, mode := .actual, firstRegisteredSale := true } }

private theorem newlyRegistered_base (z : Int) : partial7 (newlyRegistered z) = z := by
  change (0 + (z : Rat) + 0 + 0) - (((0 : Int) : Rat) + 0) + ((0 : Int) : Rat) = _
  grind

/-- § 35be odst. 1 v roce 2027: sleva podle zisku v celych Kc. -/
theorem sales_registration_2027 (z : Int) :
    salesRegistrationCredit p2027 (newlyRegistered z) = min 5000 (pos (15 * z / 100 - 30840)) := by
  change min 5000 (pos (percent (15 : Int) (partial7 (newlyRegistered z)) - ((30840 : Int) : Rat)).floor) = _
  rw [newlyRegistered_base, percent]
  have lower := Rat.intCast_le_intCast.mpr (show 100 * (15 * z / 100) ≤ 15 * z by omega)
  have upper := Rat.intCast_lt_intCast.mpr (show 15 * z < 100 * (15 * z / 100) + 100 by omega)
  generalize 15 * z / 100 = q at *
  push_cast at lower upper
  rw [Int.le_antisymm (Int.le_of_lt_add_one (Rat.floor_lt_iff.mpr (by push_cast; grind)))
    (Rat.le_floor_iff.mpr (by push_cast; grind) : q - 30840 ≤ _)]

/-- **Rok prvni evidence trzeb je bez dane az do zisku 238 999 Kc.** Bez teto slevy konci nulova dan uz na 205 699 Kc. Plati
pro OSVC, ktera krome zakladni slevy na poplatnika nic dalsiho neuplatnuje. -/
theorem sales_registration_zero_tax {z : Int} (h0 : 0 ≤ z) (h : z < 239000) :
    (compute p2027 (newlyRegistered z)).taxComputed = 0 := by
  let t := newlyRegistered z
  have base : taxBase t p2027 = z := by
    rw [taxBase, newlyRegistered_base, show partial8 t = 0 by rfl, show partial9 t = 0 by change partial9 {} = 0; decide +kernel,
      show partial10 t p2027 = 0 from partial10_empty p2027]
    have := Rat.intCast_nonneg.mpr h0
    change (0 : Rat) + max ((z : Rat) + 0 + 0 + 0) 0 = z
    grind
  have none : deductions t p2027 = 0 := deductions_empty t p2027 rfl rfl
  have reduced : reducedBase t p2027 = 100 * (z / 100) := by
    rw [reducedBase, show baseAfterLoss t p2027 = taxBase t p2027 by rfl, none, base, show (z : Rat) - 0 = z by grind, Rat.floor_intCast]
    unfold roundDown100
    omega
  have tax : incomeTax p2027 t = 15 * (z / 100) := by
    rw [incomeTax, reduced, tax16_exact_hundreds p2027 (z / 100) (by rw [show rateThreshold p2027 = 1859868 by decide +kernel]; omega)]
    exact Int.add_zero _
  have credits : credits35ba p2027 t = 30840 + min 5000 (pos (15 * z / 100 - 30840)) := by
    rw [credits35ba, sales_registration_2027]
    rfl
  change pos (incomeTax p2027 t - credits35ba p2027 t) - min 0 (pos (incomeTax p2027 t - credits35ba p2027 t)) = 0
  rw [tax, credits]
  unfold pos
  omega

/-- § 35be odst. 1: do zisku 205 600 Kc je sleva nulova a plnych 5 000 Kc dosahne od 238 934 Kc. Mzda ji nezvysi, rozhoduje
jen dilci zaklad § 7. Pred rokem 2027 ani bez prvni evidence nenalezi. -/
theorem sales_registration_examples :
    [205600, 205607, 220000, 238933, 238934].map (fun z => salesRegistrationCredit p2027 (newlyRegistered z)) =
      [0, 1, 2160, 4999, 5000] ∧
    [205700, 238999, 239000].map (fun z => (compute p2027 (newlyRegistered z)).taxComputed) = [0, 0, 10] ∧
    (compute p2027 { selfEmployed := { trade := 205700, mode := .actual } }).taxComputed = 15 ∧
    salesRegistrationCredit p2027 { newlyRegistered 100000 with employment := 600000 } = 0 ∧
    salesRegistrationCredit p2026 (newlyRegistered 300000) = 0 ∧
    salesRegistrationCredit p2027 { selfEmployed := { trade := 300000, mode := .actual } } = 0 := by decide +kernel

end CzLaw.Zdp.Dpfo

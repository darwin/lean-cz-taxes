import CzLaw.Zdp.Odpisy.Annual
import CzLaw.Zdp.Odpisy.Duration

/-! # CzLaw.Zdp.Odpisy.Vehicle — limit uznanych odpisu vozidla M1 -/

namespace CzLaw.Zdp.Odpisy

/-- § 30e odst. 3: pomer spocteny znovu ze zbyvajiciho limitu a zustatkove ceny vyjde stejne jako na zacatku. -/
theorem ratio_constant (limit price depreciated : Rat) (h0 : 0 < price) (h1 : depreciated < price) :
    (limit - depreciated * (limit / price)) / (price - depreciated) = limit / price := by
  have h2 : price ≠ 0 := by grind
  have h3 : price - depreciated ≠ 0 := by grind
  grind

private theorem remaining_ratio {c : Card} {price : Int} (limited : c.limitedVehicle = true)
    (own : c.improvedVehicle = none) (h0 : 0 < price) (some_left : c.depreciated < price)
    (ha : c.allowedBefore = c.depreciated * priceRatio price) :
    allowedRatio c (price - c.depreciated) = priceRatio price := by
  have hp : (0 : Rat) < price := Rat.intCast_lt_intCast.mpr h0
  have hl : (c.depreciated : Rat) < price := Rat.intCast_lt_intCast.mpr some_left
  have keep := ratio_constant vehicleLimit price c.depreciated hp hl
  rw [allowedRatio, limited, own]
  simp only [Bool.not_true, Bool.false_eq_true, ite_false]
  rw [ha, Rat.intCast_sub]
  unfold priceRatio at *
  have pos : (0 : Rat) < (vehicleLimit : Rat) / price := (Rat.lt_div_iff hp).mpr (by simp [vehicleLimit]; decide)
  rcases (Rat.le_total : (vehicleLimit : Rat) / price ≤ 1 ∨ _) with small | large
  · rw [show min 1 ((vehicleLimit : Rat) / price) = (vehicleLimit : Rat) / price by grind, keep]
    grind
  · rw [show min 1 ((vehicleLimit : Rat) / price) = 1 by grind]
    have : (price : Rat) ≤ vehicleLimit :=
      Rat.not_lt.mp fun less => Rat.not_lt.mpr large ((Rat.div_lt_iff hp).mpr (by grind))
    have : 1 ≤ ((vehicleLimit : Rat) - c.depreciated * 1) / (price - c.depreciated) := by
      rw [← Rat.not_lt, Rat.div_lt_iff (by grind)]; grind
    grind

/-- U vozidla bez dalsiho zhodnoceni se sleduje vstupni cena a pomer uznanych vydaju. -/
private structure VehicleState (price : Int) (c : Card) : Prop where
  limited : c.limitedVehicle = true
  own : c.improvedVehicle = none
  total : c.price + c.costs + c.improvement = price
  paid : c.depreciated ≤ price
  allowed : c.allowedBefore = c.depreciated * priceRatio price

private theorem VehicleState.step {price : Int} {c : Card} (v : VehicleState price c) (h0 : 0 < price) :
    VehicleState price (following c) := by
  have bounds := charge_splits c (by rw [v.total]; exact v.paid)
  rw [v.total] at bounds
  have next : (following c).depreciated = c.depreciated + (charge c).amount := rfl
  refine ⟨v.limited, v.own, ?_, by rw [next]; omega, ?_⟩
  · have total : (following c).price = price := v.total
    simp [total, show (following c).costs = 0 by rfl, show (following c).improvement = 0 by rfl]
  · rw [next, show (following c).allowedBefore = c.allowedBefore + (charge c).amount *
      allowedRatio c (c.price + c.costs + c.improvement - c.depreciated) from rfl, v.total, v.allowed]
    rcases Int.lt_or_eq_of_le v.paid with some_left | done
    · rw [remaining_ratio v.limited v.own h0 some_left v.allowed, Rat.intCast_add]
      grind
    · rw [show (charge c).amount = 0 by omega]
      simp
      grind

/-- § 30e odst. 2: z vozidla M1 se za celou dobu odpisovani uzna nejvyse 2 000 000 Kc. -/
theorem vehicle_limit (s : Schedule) (hs : s ∈ schedules) (accelerated building : Bool) (price : Int) (months : Nat)
    (h : threshold < price) :
    (after s.years (bought s (if accelerated then .accelerated else .linear) building true price months)).allowedBefore =
      (min price vehicleLimit : Int) := by
  have positive : 0 < price := Int.lt_trans (by decide : 0 < threshold) h
  have hp : (0 : Rat) < price := Rat.intCast_lt_intCast.mpr positive
  let c := bought s (if accelerated then .accelerated else .linear) building true price months
  have state (n : Nat) : VehicleState price (after n c) := by
    induction n with
    | zero => exact ⟨rfl, rfl, by simp [after, c, bought], Int.le_of_lt positive, by simp [after, c, bought]⟩
    | succ n ih => exact ih.step positive
  have done : (after s.years c).depreciated = price := by
    cases accelerated
    · exact (linear_exact s hs building true price months h).1
    · exact (accelerated_exact s hs building true price months h).1
  rw [(state s.years).allowed, done, priceRatio]
  have product : (price : Rat) * ((vehicleLimit : Rat) / price) = vehicleLimit := by grind
  rcases Int.le_total price vehicleLimit with small | large
  · have : ¬ ((vehicleLimit : Rat) / price < 1) := by
      rw [Rat.div_lt_iff hp, Rat.not_lt]; have := Rat.intCast_le_intCast.mpr small; grind
    rw [show min price vehicleLimit = price by omega]; grind
  · have : ¬ (1 < (vehicleLimit : Rat) / price) := by
      rw [Rat.lt_div_iff hp, Rat.not_lt]; have := Rat.intCast_le_intCast.mpr large; grind
    rw [show min price vehicleLimit = vehicleLimit by omega]; grind

/-- § 30e odst. 5: odpis zhodnoceni prebira pomer vozidla, na kterem bylo provedeno. -/
theorem improvement_ratio (c : Card) (price : Int) (limited : c.limitedVehicle = true) (own : c.improvedVehicle = some price) :
    (charge c).allowed = (charge c).amount * min 1 ((vehicleLimit : Rat) / price) := by
  rw [show (charge c).allowed = (charge c).amount * allowedRatio c (c.price + c.costs + c.improvement - c.depreciated) from rfl]
  simp [allowedRatio, limited, own, priceRatio]

/-- Bez limitu je danovym vydajem cely odpis. -/
theorem unlimited_allowed (c : Card) (h : c.limitedVehicle = false) : (charge c).allowed = (charge c).amount := by
  rw [show (charge c).allowed = (charge c).amount * allowedRatio c (c.price + c.costs + c.improvement - c.depreciated) from rfl]
  simp [allowedRatio, h]

end CzLaw.Zdp.Odpisy

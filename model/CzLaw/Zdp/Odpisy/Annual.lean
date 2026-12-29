import CzLaw.Zdp.Odpisy.Model

/-! # CzLaw.Zdp.Odpisy.Annual — odpis, zustatek a vyrazeni v jednom obdobi -/

namespace CzLaw.Zdp.Odpisy

private theorem residual_eq (c : Card) :
    (charge c).residual = c.price + c.costs + c.improvement - c.depreciated - (charge c).amount := rfl

/-- § 30 odst. 3 a § 29 odst. 2: cena se rozdeli na odepsanou cast a zustatek, zadna neni zaporna. -/
theorem charge_splits (c : Card) (h : c.depreciated ≤ c.price + c.costs + c.improvement) :
    0 ≤ (charge c).amount ∧ 0 ≤ (charge c).residual ∧
      c.depreciated + (charge c).amount + (charge c).residual = c.price + c.costs + c.improvement := by
  rw [residual_eq]
  simp only [charge]
  unfold bounded pos
  omega

/-- § 24 odst. 2 pism. b): v roce vyrazeni se do vydaju dostane cely zbytek ceny. -/
theorem sale_deducts_rest (c : Card) (sale : c.sale = true) (h : eligible c = true) :
    c.depreciated + (charge c).amount + (charge c).deductibleResidual = c.price + c.costs + c.improvement := by
  have rest : (charge c).deductibleResidual = (charge c).residual := by simp [charge, sale, h]
  rw [rest, residual_eq]
  omega

/-- Zustatkova cena je vydajem jen pri vyrazeni. -/
theorem kept_residual (c : Card) (kept : c.sale = false) : (charge c).deductibleResidual = 0 := by simp [charge, kept]

private theorem not_extraordinary {c : Card} (m : c.method = .linear ∨ c.method = .accelerated) :
    [Method.extraordinaryFirst, .extraordinary].contains c.method = false := by
  rcases m with m | m <;> rw [m] <;> rfl

/-- § 26 odst. 7: v roce vyrazeni a za kratsi obdobi jen polovina rocniho odpisu. -/
theorem half_year (c : Card) (h : eligible c = true) (hs : c.suspended = false) (opening : c.opening = true)
    (m : c.method = .linear ∨ c.method = .accelerated) (part : c.short = true ∨ c.sale = true) :
    let whole := (charge { c with short := false, sale := false }).amount
    whole ≤ 2 * (charge c).amount ∧
      (c.depreciated + whole < c.price + c.costs + c.improvement → 2 * (charge c).amount ≤ whole + 1) := by
  have p : (c.short || c.sale) = true := by simpa using part
  let total := c.price + c.costs + c.improvement
  let left := total - c.depreciated
  have whole : (charge { c with short := false, sale := false }).amount = bounded left (annual c total left) := by
    have eligibleFull : eligible { c with short := false, sale := false } = true := h
    simp only [charge, eligibleFull]
    simp [hs]
    rfl
  have half : (charge c).amount = bounded left ((annual c total left + 1) / 2) := by
    simp only [charge, h, hs, p, not_extraordinary m, opening, total, left]; simp
  rw [whole, half]
  unfold bounded pos left total
  omega

/-- § 26 odst. 6: z majetku porizeneho a vyrazeneho v temze obdobi se bezny odpis neuplatni. -/
theorem no_charge_without_opening (c : Card) (opening : c.opening = false) (m : c.method = .linear ∨ c.method = .accelerated)
    (part : c.short = true ∨ c.sale = true) : (charge c).amount = 0 := by
  have p : (c.short || c.sale) = true := by simpa using part
  simp only [charge, p, not_extraordinary m, opening]
  simp [bounded, pos]; omega

/-- § 26 odst. 8: v roce preruseni se neodepise nic a doba odpisovani nebezi. -/
theorem pause (c : Card) (hs : c.suspended = true) (hi : c.improvement = 0) :
    (following c).depreciated = c.depreciated ∧ (following c).years = c.years ∧
      (following c).improved = c.improved ∧ (following c).allowedBefore = c.allowedBefore := by
  have zero : bounded (c.price + c.costs - c.depreciated) 0 = 0 := by unfold bounded pos; omega
  simp [following, charge, raised, hs, hi, zero, Rat.add_zero]

/-- § 26 odst. 2: u nezpusobile veci nevznikne odpis ani danova zustatkova cena. -/
theorem ineligible (c : Card) (h : eligible c = false) :
    (charge c).amount = 0 ∧ (charge c).deductibleResidual = 0 := by
  simp [charge, h]; unfold bounded pos; omega

end CzLaw.Zdp.Odpisy

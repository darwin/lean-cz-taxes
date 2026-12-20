import CzViews.Zdp.Dpfo.Derivatives

namespace CzViews.Zdp.Dpfo.Derivatives
open CzLaw.Zdp.Dpfo

theorem allocation (f : Facts) (g : Grouping) :
    (resolve f g).flatMap (·.ids) = [f.a.id, f.b.id] ∧ ((resolve f g).flatMap (·.ids)).Nodup := by
  cases g <;> simp [resolve, f.distinct]

theorem conserved (f : Facts) (g : Grouping) :
    ((amounts f g).map (·.proceeds)).sum = f.a.amount.proceeds + f.b.amount.proceeds ∧
    ((amounts f g).map (·.cost)).sum = f.a.amount.cost + f.b.amount.cost := by
  cases g <;> simp [amounts, resolve, Rat.add_zero]

theorem gross_equal (t : Taxpayer) (f : Facts) :
    otherTaxableIncome (applyTo t f .joint) = otherTaxableIncome (applyTo t f .separate) := by
  unfold applyTo
  rw [derivative_proceeds t (amounts f .joint), derivative_proceeds t (amounts f .separate),
    (conserved f .joint).1, (conserved f .separate).1]

def net (a : Group) := a.amount.proceeds - a.amount.cost

private theorem joint_base (t : Taxpayer) (f : Facts) :
    partial10 (applyTo t f .joint) =
      partial10 { t with other.derivatives := [] } + max (net f.a + net f.b) 0 := by
  simp only [applyTo, amounts, resolve, List.map_cons, List.map_nil, derivative_single, DerivativeIncome.gain, net]
  grind

private theorem separate_base (t : Taxpayer) (f : Facts) :
    partial10 (applyTo t f .separate) =
      partial10 { t with other.derivatives := [] } + (max (net f.a) 0 + max (net f.b) 0) := by
  have h := derivative_contribution t (amounts f .separate)
  change partial10 (applyTo t f .separate) - _ = _ at h
  simp only [amounts, resolve, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, Rat.add_zero,
    DerivativeIncome.gain] at h
  unfold net
  grind

def Facts.swap (f : Facts) : Facts := { f with a := f.b, b := f.a, distinct := Ne.symm f.distinct }

theorem symmetric (t : Taxpayer) (f : Facts) (g : Grouping) :
    partial10 (applyTo t f.swap g) = partial10 (applyTo t f g) := by
  cases g <;> simp [joint_base, separate_base, Facts.swap, Rat.add_comm]

theorem joint_le_separate (t : Taxpayer) (f : Facts) :
    partial10 (applyTo t f .joint) ≤ partial10 (applyTo t f .separate) := by
  rw [joint_base, separate_base]
  grind

theorem equal_iff (t : Taxpayer) (f : Facts) :
    partial10 (applyTo t f .joint) = partial10 (applyTo t f .separate) ↔
      (0 ≤ net f.a ∧ 0 ≤ net f.b) ∨ (net f.a ≤ 0 ∧ net f.b ≤ 0) := by
  rw [joint_base, separate_base]
  grind

theorem opposite_signs (t : Taxpayer) (f : Facts)
    (h : (0 < net f.a ∧ net f.b < 0) ∨ (net f.a < 0 ∧ 0 < net f.b)) :
    partial10 (applyTo t f .separate) - partial10 (applyTo t f .joint) =
      min (max (net f.a) (-net f.a)) (max (net f.b) (-net f.b)) := by
  rw [joint_base, separate_base]
  grind

end CzViews.Zdp.Dpfo.Derivatives

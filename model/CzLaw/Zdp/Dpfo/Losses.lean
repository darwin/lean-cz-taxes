import CzLaw.Zdp.Dpfo.Params

namespace CzLaw.Zdp.Dpfo

/-- § 34 odst. 1: pravomocne stanovena ztrata, jeji dostupny zustatek a volba poplatnika. -/
structure PriorLoss where
  year : Nat
  available : Nat
  requested : Nat
  waived : Bool := false
  deriving Repr

structure LossUse where
  year : Nat
  used : Rat
  nextYear : Rat
  deriving Repr

/-- § 34 odst. 1: nejvyse pet nasledujicich obdobi a nejvyse uhrn § 7 az 10.
V poradi predanem poplatnikem se pro dalsi polozku ponecha jen dosud volny zaklad. -/
def applyLosses (year : Nat) (capacity : Rat) : List PriorLoss → List LossUse
  | [] => []
  | loss :: rest =>
    let eligible := !loss.waived && loss.year < year && year ≤ loss.year + 5
    let used := if eligible then min (max capacity 0) ((min loss.available loss.requested : Nat) : Rat) else 0
    let nextYear := if eligible && year < loss.year + 5 then (loss.available : Rat) - used else 0
    ⟨loss.year, used, nextYear⟩ :: applyLosses year (capacity - used) rest

theorem loss_total_bounds (year : Nat) (losses : List PriorLoss) (c : Rat) (h : 0 ≤ c) :
    let total := ((applyLosses year c losses).map (·.used)).sum
    0 ≤ total ∧ total ≤ c := by
  induction losses generalizing c with
  | nil => simpa [applyLosses] using h
  | cons l rest ih =>
    let used : Rat := if !l.waived && l.year < year && year ≤ l.year + 5 then
      min (max c 0) ((min l.available l.requested : Nat) : Rat) else 0
    have hu : 0 ≤ used ∧ used ≤ c := by
      have hn : (0 : Rat) ≤ ((min l.available l.requested : Nat) : Rat) := Rat.natCast_nonneg
      unfold used
      split <;> grind
    have ht := ih (c - used) (by grind)
    let tail := ((applyLosses year (c - used) rest).map (·.used)).sum
    change 0 ≤ tail ∧ tail ≤ c - used at ht
    change 0 ≤ used + tail ∧ used + tail ≤ c
    grind

attribute [law_rule] applyLosses

end CzLaw.Zdp.Dpfo

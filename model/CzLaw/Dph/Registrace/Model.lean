import Std.Time.Date
import CzLaw.Quote

namespace CzLaw.Dph.Registrace

open Std.Time

/-- § 6 odst. 1: nizsi hranice obratu v tuzemsku za kalendarni rok. -/
def turnoverLimit : Int := 2000000
/-- § 6 odst. 2 pism. b): vyssi hranice pro vznik platcovstvi behem roku. -/
def immediateLimit : Int := 2536500

/-- § 4a odst. 1 pism. a): uplata bez dane za uskutecnene tuzemske zdanitelne plneni. -/
structure Supply where
  date : PlainDate
  amount : Rat
  deriving Repr

structure Registration where
  turnover : Rat := 0
  lowerCrossing : Option PlainDate := none
  upperCrossing : Option PlainDate := none
  deriving Repr

/-- § 4a a § 6: scitani plneni podle dne uskutecneni v zadanem kalendarnim roce. -/
-- MODEL: [vat.services] dosavadni neplatce se sidlem v tuzemsku poskytuje bezne zdanitelne sluzby.
-- Vstupem jsou uplaty bez dane podle § 4a, bez zapornych oprav a jinych duvodu registrace.
def crossings (year : Nat) (supplies : List Supply) : Registration :=
  let ordered := (supplies.filter (·.date.year.toInt == (year : Int))).mergeSort fun a b =>
    a.date.toEpochDay.val ≤ b.date.toEpochDay.val
  ordered.foldl (fun r s =>
    let turnover := r.turnover + s.amount
    let first (old : Option PlainDate) (limit : Int) :=
      old.orElse fun _ => if (limit : Rat) < turnover then some s.date else none
    { turnover, lowerCrossing := first r.lowerCrossing turnoverLimit,
      upperCrossing := first r.upperCrossing immediateLimit }) {}

/-- § 6 odst. 1 a 2: den vzniku platcovstvi pri vcasne volbe nebo pri prekroceni vyssi hranice. -/
def Registration.starts (r : Registration) (early : Bool) : Option PlainDate := do
  let lower ← r.lowerCrossing
  if early then return lower.addDays 1
  if let some upper := r.upperCrossing then return upper.addDays 1
  return PlainDate.ofYearMonthDayClip (lower.year + 1) 1 1

attribute [law_rule] turnoverLimit immediateLimit crossings Registration.starts

end CzLaw.Dph.Registrace

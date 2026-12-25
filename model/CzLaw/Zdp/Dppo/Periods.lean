import CzLaw.Zdp.Dpfo.Advances
import CzLaw.Zdp.Dpfo.Losses

namespace CzLaw.Zdp.Dppo

open Std.Time DanovyRad.Deadlines

structure Term where
  start : PlainDate
  finish : PlainDate

def monthIndex (d : PlainDate) : Int := d.year.toInt * 12 + d.month.val

def Term.months (t : Term) : Nat := (monthIndex t.finish - monthIndex t.start + 1).toNat

/-- § 21a a § 38ma odst. 1 pism. c) ZDP. -/
inductive TermKind where
  | calendar | fiscal | transition
  deriving BEq

/-- § 21a pism. a) a b). Kratsi usek pri zmene roku je obdobim za ktere se podava priznani. -/
def termKind (t : Term) : TermKind :=
  if t.months < 12 then .transition else if t.start.month.val == 1 then .calendar else .fiscal

inductive Filing where
  | ordinary | electronic | advisor | audit
  deriving BEq

/-- § 38m a § 38ma odst. 2 ZDP, § 136 odst. 1 a 2 danoveho radu.
-- MODEL: [corporate.period] bezne rezidentni s.r.o. mimo vyjimky § 38mb, cele mesice.
-- Elektronicke podani a poradce prodluzuji lhutu jen pri podani po zakladni lhute. -/
def filing (t : Term) (mode : Filing) (submitted : Option PlainDate) : Deadline :=
  let basic := Deadline.of (monthsAfter t.finish 3)
  let early := submitted.any (·.toEpochDay.val ≤ basic.last.toEpochDay.val)
  if termKind t == .transition || (early && mode != .audit) then basic else
    .of (monthsAfter t.finish (match mode with | .ordinary => 3 | .electronic => 4 | _ => 6))

/-- § 38a odst. 6 ZDP. Mesice, kterych se dan tykala: kratsi obdobi, nebo cast roku od vzniku firmy. -/
def knownTax (tax : Int) (months : Nat) : Rat := (tax : Rat) * 12 / months

/-- § 38a odst. 1, 3, 4 a 7 ZDP. Zmena nabude ucinnosti az po lhute, pri prodleni
az po podani. Uvadime i dosavadni zalohy splatne pred zmenou v novem roce. -/
def installments (t : Term) (change next : PlainDate) (old current : Rat) : List (Deadline × Int × Bool) :=
  let start := t.finish.addDays 1
  ([0, 12] : List Nat).flatMap fun offset =>
    [3, 6, 9, 12].filterMap fun m => do
      let d := start.addMonthsClip (Month.Offset.ofNat (offset + m - 1))
      let due := Dpfo.advanceDueDay d.year.toInt d.month.val.toNat
      guard (due.last.toEpochDay.val ≤ next.toEpochDay.val)
      let active : Bool := change.toEpochDay.val < due.last.toEpochDay.val
      let row ← (Dpfo.incomeTaxAdvancesExact (if active then current else old) 1).find? (·.month == m)
      return (due, row.amount, active)

structure Payment where
  due : PlainDate
  paid : PlainDate
  amount : Int

/-- § 38a odst. 1 ZDP. Pocitaji se zalohy splatne v obdobi a zaplacene do lhuty. -/
def credited (t : Term) (due : PlainDate) (payments : List Payment) : Int :=
  ((payments.filter fun a => t.start.toEpochDay.val ≤ a.due.toEpochDay.val &&
    a.due.toEpochDay.val ≤ t.finish.toEpochDay.val && a.paid.toEpochDay.val ≤ due.toEpochDay.val).map (·.amount)).sum

inductive Reason where
  | taxable | outside | exempt | separate | finalTax | allowable | related | hospitality
  | fine | penalty | insurance | withheld | depreciation
  deriving DecidableEq

structure Entry where
  id : String
  reason : Reason
  amount : Rat
  origin : PlainDate
  paid : Option PlainDate := none
  linked : Option String := none
  deductible : Rat := 0

/-- § 23 odst. 3 pism. a) bod 5 a § 24 odst. 2 pism. f) ZDP: pojistne se plati do konce mesice po skonceni obdobi.
Smluvni pokuta je podle § 24 odst. 2 pism. zi) nakladem, jen kdyz je zaplacena, tedy do konce obdobi. -/
def paymentLimit (e : Entry) : PlainDate :=
  if e.reason = .penalty then e.origin else ((e.origin.addDays 1).addMonthsClip 1).addDays (-1)

/-- § 23 odst. 1, 3 a 4, § 24 odst. 2 pism. f), zi) a § 25 odst. 1 pism. f), i) a t).
Ucetni vysledek jiz obsahuje puvodni polozku. V dalsim obdobi se odecte jen drive
prictena docasna polozka uhrazena v tomto obdobi. -/
def adjustment (t : Term) (e : Entry) : Rat :=
  match e.reason with
  | .taxable | .allowable => 0
  | .outside | .exempt | .separate | .finalTax => -e.amount
  | .related | .hospitality | .fine => e.amount
  | .depreciation => e.amount - e.deductible
  | .penalty | .insurance | .withheld =>
    if e.paid.any (·.toEpochDay.val ≤ (paymentLimit e).toEpochDay.val) then 0
    else if e.origin.toEpochDay.val == t.finish.toEpochDay.val then e.amount
    else if e.paid.any (fun d => t.start.toEpochDay.val ≤ d.toEpochDay.val && d.toEpochDay.val ≤ t.finish.toEpochDay.val)
      then -e.amount else 0

def adjustments (t : Term) (es : List Entry) := (es.map (adjustment t)).sum

theorem independent (t : Term) (a b : Entry) (es : List Entry) :
    adjustments t (a :: b :: es) = adjustments t (b :: a :: es) := by
  simp only [adjustments, List.map_cons, List.sum_cons]
  grind

/-- § 34 odst. 1 ZDP. -/
def backwardLimit : Int := 30000000
/-- § 38na odst. 1 ZDP. -/
def ownershipLimit : Int := 25
/-- § 38na odst. 3 ZDP. -/
def activityLimit : Int := 80

structure Change where
  capital : Rat
  votes : Rat
  control : Bool
  same : Option Rat

/-- § 38na odst. 1 a 3. U zmeny se predava nejmensi dolozeny podil stejnych trzeb
za vsechna dotcena obdobi. Bez dolozeni se vyjimka neuplatni. -/
def continuity (c : Change) : Bool :=
  (!c.control && max c.capital c.votes ≤ (ownershipLimit : Rat)) || c.same.any (· ≥ (activityLimit : Rat))

structure Loss where
  term : Term
  distance : Nat
  assessed : Int
  spent : Int
  request : Int
  waived : Bool
  allowed : Bool

/-- § 34 odst. 1. Poradi se pocita ve zdanovacich obdobich, vcetne hospodarskych roku.
Sdilena funkce pro DPFO pracuje s poradovymi cisly obdobi. -/
def forward (capacity : Rat) (losses : List Loss) : List Dpfo.LossUse :=
  let index := (losses.map (·.distance)).foldl max 0
  Dpfo.applyLosses index capacity (losses.map fun l =>
    ⟨index - l.distance, (l.assessed - l.spent).toNat, if l.allowed then l.request.toNat else 0, l.waived⟩)

theorem forward_bound (c : Rat) (h : 0 ≤ c) (ls : List Loss) :
    ((forward c ls).map (·.used)).sum ≤ c :=
  (Dpfo.loss_total_bounds _ _ c h).2

structure Previous where
  term : Term
  distance : Nat
  capacity : Int
  request : Int
  allowed : Bool

/-- § 34 odst. 1 ZDP. Obe predchozi obdobi sdileji limit jedne vznikle ztraty. -/
def backward (available : Int) : List Previous → List Int
  | [] => []
  | x :: xs =>
    let used := if x.allowed && 1 ≤ x.distance && x.distance ≤ 2 then
      min (pos available) (pos (min x.capacity x.request)) else 0
    used :: backward (available - used) xs

theorem backward_bound (available : Int) (h : 0 ≤ available) (xs : List Previous) :
    0 ≤ (backward available xs).sum ∧ (backward available xs).sum ≤ available := by
  induction xs generalizing available with
  | nil => simp [backward, h]
  | cons x xs ih =>
    rw [backward]
    simp only [List.sum_cons]
    split
    · let u := min (pos available) (pos (min x.capacity x.request))
      have hu : 0 ≤ u ∧ u ≤ available := by unfold u pos; omega
      specialize ih (available - u) (by omega)
      unfold u at *
      omega
    · simp [ih available h]

attribute [law_rule] termKind filing knownTax installments credited paymentLimit adjustment backwardLimit
  ownershipLimit activityLimit continuity forward backward

end CzLaw.Zdp.Dppo

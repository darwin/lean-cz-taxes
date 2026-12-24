import CzLaw.DanovyRad.Deadlines.Model
import CzLaw.Dnv.Vypocet.Model

/-! Dan z nemovitych veci: kdy podat priznani nebo oznameni a kdy zaplatit (§ 13a a § 15). -/

namespace CzLaw.Dnv.Priznani

open CzLaw.DanovyRad.Deadlines
open Std.Time

/-! ### Priznani a oznameni (§ 13a) -/

/-- Co se u jednoho spravce dane zmenilo proti poslednimu priznani nebo stanovene dani. Zmena sazby, ceny pudy nebo
koeficientu sem nepatri (§ 13a odst. 2). -/
structure Changes where
  /-- Nove nabyta nemovitost, ze ktere se plati dan. -/
  acquired : Bool := false
  /-- Zmena vymery, druhu, uzivani, podilu nebo naroku na osvobozeni. -/
  altered : Bool := false
  /-- Nemovitost, kterou poplatnik uz nevlastni nebo ktera zanikla. -/
  lost : Bool := false
  /-- Nemovitost, ze ktere poplatnik platil dan i loni a plati ji dal. -/
  kept : Bool := false
  deriving DecidableEq, Repr

/-- Co poplatnik u spravce dane udela. -/
inductive Filing where
  /-- Prvni priznani. -/
  | first
  /-- Priznani nebo dilci priznani se zmenami. -/
  | change
  /-- Jen oznameni, ze prestal byt poplatnikem. -/
  | notice
  | nothing
  deriving DecidableEq, Repr

/-- § 13a odst. 1 a 9: priznani se podava jen pri zmene rozhodnych okolnosti nebo poplatnika. Kdo u spravce dane ztratil
vsechny nemovitosti, zmenu pouze oznami. -/
def filing (c : Changes) : Filing :=
  if c.acquired || c.altered then
    if c.altered || c.lost || c.kept then .change else .first
  else if c.lost then (if c.kept then .change else .notice)
  else .nothing

/-- § 13a odst. 1 a odst. 2 pism. d) a e): narok na casove omezene osvobozeni se priznava v prvnim roce, kdy plati. Konec
uplynutim lhuty ani osvobozeni z rozhodnuti obce se nepriznava. -/
def claimsRelief (year event : Nat) (claimed : Bool) : Bool := claimed && year == event + 1

/-- § 13a odst. 1 a 9: priznani i oznameni do 31. ledna. -/
def filingDay (year : Int) : Deadline := .of (dayOf year 1 31)

/-- § 13a odst. 11 a 12: vklad, o kterem katastr do konce roku nerozhodl, a drazba, po ktere vlastnictvi do konce roku
nepreslo. Lhuta konci s tretim mesicem po mesici zapisu nebo splneni podminek. -/
def lateFilingDay (registered : PlainDate) : Deadline :=
  .of (((dayOf registered.year.toInt registered.month 1).addMonthsClip 4).addDays (-1))

/-! ### Placeni (§ 15) -/

/-- § 15 odst. 3: nizsi dan se nepredepise. -/
def collectedFrom : Int := 50

/-- § 15 odst. 2: nejvyssi dan splatna najednou. -/
def singleLimit : Int := 5000

/-- § 15 odst. 5: splatnost, ktera nastala pred koncem prodlouzene lhuty pro priznani, se posune na jeji posledni den. -/
def dueAfter (filed due : Deadline) : Deadline :=
  if due.last.toEpochDay.val < filed.last.toEpochDay.val then filed else due

/-- § 15 odst. 1 az 3 a 5: platby u jednoho spravce dane.
-- MODEL: [property.instalments] lichou dan delime na cele koruny a o korunu vyssi je prvni splatka. Zakon uvadi jen dve
-- stejne splatky. -/
def payments (year tax : Int) (farming : Bool) (filed : Deadline) : List (Deadline × Int) :=
  let due (month : Month.Ordinal) (day : Day.Ordinal) := dueAfter filed (.of (dayOf year month day))
  if tax < collectedFrom then []
  else if tax ≤ singleLimit then [(due 5 31, tax)]
  else
    let first := if farming then due 8 31 else due 5 31
    let second := due 11 30
    if first.last.toEpochDay.val == second.last.toEpochDay.val then [(second, tax)]
    else [(first, (tax + 1) / 2), (second, tax / 2)]

attribute [law_rule] filing claimsRelief filingDay lateFilingDay collectedFrom singleLimit dueAfter payments

end CzLaw.Dnv.Priznani

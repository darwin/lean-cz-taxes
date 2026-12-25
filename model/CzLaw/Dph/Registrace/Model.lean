import CzLaw.Basic
import CzLaw.DanovyRad.Deadlines.Model
import CzLaw.Quote

namespace CzLaw.Dph.Registrace

open Std.Time DanovyRad.Deadlines

/-- § 6 odst. 1 do roku 2022: hranice pro vznik platcovstvi. -/
def formerLimit : Int := 1000000

/-- § 6 odst. 1: hranice za dvanact mesicu, od roku 2025 za kalendarni rok. -/
def turnoverLimit : Int := 2000000
/-- § 6 odst. 1 a cl. II body 2 a 4 zakona c. 366/2022 Sb.
-- MODEL: [vat.transition] bez dobrovolneho potvrzeni registrace za listopad nebo prosinec 2022.
Jiz vznikle platcovstvi se navysenim limitu nerusi. -/
def rollingLimit (year month : Nat) : Int :=
  if year < 2022 || (year == 2022 && month < 11) then formerLimit else turnoverLimit

/-- § 6 odst. 2 pism. b): vyssi hranice pro vznik platcovstvi behem roku. -/
def immediateLimit : Int := 2536500

/-- § 4a odst. 1 pism. a): uplata bez dane za uskutecnene tuzemske zdanitelne plneni. -/
structure Supply where
  date : PlainDate
  amount : Rat
  credit : Bool := true
  deriving Repr

structure Registration where
  turnover : Rat := 0
  rolling : Rat := 0
  rollingLiability : Option PlainDate := none
  lowerCrossing : Option PlainDate := none
  upperCrossing : Option PlainDate := none
  deriving Repr

/-- § 4a a § 6 odst. 1: do roku 2024 se k lednu az danemu mesici pripoctou jen mesice
predchoziho roku s vyssim poradovym cislem. Od roku 2025 zacina obrat vzdy v lednu. -/
-- MODEL: [vat.services] pred zacatkem evidence je znam stav platcovstvi. Za unor az prosinec
-- predchoziho roku jsou vstupem mesicni obraty bez dane, u osvobozenych plneni i druh naroku.
def crossings (year : Nat) (supplies : List Supply) (month : Nat := 12) : Registration := Id.run do
  let ordered := sortBy (fun a b => a.date.toEpochDay.val ≤ b.date.toEpochDay.val)
    (supplies.filter (·.date.year.toInt == (year : Int)))
  let prior := if year ≤ 2024 then supplies.filter (·.date.year.toInt + 1 == (year : Int)) else []
  let history (m : Nat) := prior.filter (·.date.month.val.toNat > m)
  let carried (m : Nat) := ((history m).map (·.amount)).sum
  let mut r : Registration := {}
  let mut credit := false
  for s in ordered do
    let m := s.date.month.val.toNat
    let turnover := r.turnover + s.amount
    let over : Bool := (rollingLimit year m : Rat) < turnover + carried m
    credit := credit || s.credit
    let liable := year ≤ 2024 && over && (credit || (history m).any (·.credit))
    let first (old : Option PlainDate) (test : Bool) :=
      old.orElse fun _ => if test then some s.date else none
    r := {
      turnover, lowerCrossing := first r.lowerCrossing over, rollingLiability := first r.rollingLiability liable,
      upperCrossing := first r.upperCrossing (year > 2024 && (immediateLimit : Rat) < turnover) }
  return { r with rolling := r.turnover + carried month }

/-- § 6 odst. 1 a 2 a cl. II bod 4 zakona c. 461/2024 Sb.: do konce roku 2024 prvni den
druheho nasledujiciho mesice. Od roku 2025 se uplatni vcasna volba nebo vyssi hranice. -/
def Registration.starts (r : Registration) (early : Bool) : Option PlainDate := do
  let lower ← r.lowerCrossing
  if lower.year.toInt < 2025 then
    let d ← r.rollingLiability
    return (dayOf d.year.toInt d.month 1).addMonthsClip 2
  if early then return lower.addDays 1
  if let some upper := r.upperCrossing then return upper.addDays 1
  return PlainDate.ofYearMonthDayClip (lower.year + 1) 1 1

theorem rolling_examples :
    let prior : Supply := ⟨dayOf 2023 2 1, 2000000, true⟩
    let sale (m : Month.Ordinal) : Supply := ⟨dayOf 2024 m 1, 1, true⟩
    ((crossings 2024 [sale 1, prior]).starts false).map ymd = some (2024, 3, 1) ∧
    (crossings 2024 [prior, sale 2]).starts false = none := by decide +kernel

/-- Cl. II body 2 a 4 zakona c. 366/2022 Sb.: hranice 1 000 000 Kc rozhoduje naposledy pro obrat ke konci rijna 2022.
Kdo ji prekrocil v listopadu nebo prosinci, platcem se nestal. -/
theorem rolling_limit_examples :
    [(2021, 12), (2022, 1), (2022, 10), (2022, 11), (2022, 12), (2023, 1), (2024, 12)].map
      (fun (year, month) => rollingLimit year month) =
      [1000000, 1000000, 1000000, 2000000, 2000000, 2000000, 2000000] := by decide +kernel

/-- § 6 odst. 1 do konce roku 2024: k unoru 2024 se pocita i obrat od brezna 2023, unor 2023 uz ne. Presne 2 000 000 Kc
hranici neprekroci. Osvobozena plneni bez naroku sama registraci nezalozi, prodej s narokem za poslednich dvanact
mesicu staci. -/
theorem crossings_2024 :
    let sale (year : Int) (month : Month.Ordinal) (amount : Rat) (credit := true) : Supply := ⟨dayOf year month 10, amount, credit⟩
    let days (r : Registration) := [r.rollingLiability, r.lowerCrossing, r.upperCrossing].map (·.map ymd)
    let old := [sale 2023 2 700000, sale 2023 11 1500000]
    let whole := crossings 2024 (sale 2024 12 1000 :: sale 2024 2 500001 :: old) (month := 2)
    (whole.turnover, whole.rolling) = (501001, 2001001) ∧
    days whole = [some (2024, 2, 10), some (2024, 2, 10), none] ∧
    days (crossings 2024 (sale 2024 2 500000 :: old)) = [none, none, none] ∧
    [[sale 2024 5 3000000 false], [sale 2024 5 3000000 false, sale 2024 7 1], [sale 2024 5 3000000 false, sale 2023 6 1]].map
      (fun supplies => days (crossings 2024 supplies)) =
      [[none, some (2024, 5, 10), none], [some (2024, 7, 10), some (2024, 5, 10), none],
       [some (2024, 5, 10), some (2024, 5, 10), none]] := by decide +kernel

/-- § 6 odst. 1 a 2 pism. b) od roku 2025: pocita se jen obrat kalendarniho roku a vyssi hranici prekroci az castka nad
2 536 500 Kc. -/
theorem crossings_2025 :
    let sale (year : Int) (month : Month.Ordinal) (amount : Rat) : Supply := ⟨dayOf year month 10, amount, true⟩
    let days (year : Nat) (supplies : List Supply) :=
      let r := crossings year supplies
      [r.rollingLiability, r.lowerCrossing, r.upperCrossing].map (·.map ymd)
    let autumn := [sale 2025 9 436500, sale 2025 6 1500000, sale 2025 2 600000, sale 2024 11 1500000]
    days 2025 autumn = [none, some (2025, 6, 10), none] ∧
    days 2025 (sale 2025 10 1 :: autumn) = [none, some (2025, 6, 10), some (2025, 10, 10)] ∧
    days 2026 [sale 2026 3 2000000] = [none, none, none] := by decide +kernel

/-- § 6 odst. 1 a 2 a cl. II bod 4 zakona c. 461/2024 Sb.: prekroceni v prosinci 2024 zalozi platcovstvi od unora 2025.
Pozdeji rozhoduje den po prekroceni vyssi hranice, vcasna volba, nebo zacatek dalsiho roku. -/
theorem starts_examples :
    let r (lower : PlainDate) (upper : Option PlainDate) : Registration :=
      { rollingLiability := some lower, lowerCrossing := some lower, upperCrossing := upper }
    let start (lower : PlainDate) (upper : Option PlainDate := none) := [false, true].map fun early =>
      ((r lower upper).starts early).map ymd
    start (dayOf 2024 12 10) = [some (2025, 2, 1), some (2025, 2, 1)] ∧
    start (dayOf 2025 6 10) = [some (2026, 1, 1), some (2025, 6, 11)] ∧
    start (dayOf 2026 6 10) (some (dayOf 2026 9 10)) = [some (2026, 9, 11), some (2026, 6, 11)] ∧
    ({} : Registration).starts true = none := by decide +kernel

attribute [law_rule] formerLimit rollingLimit turnoverLimit immediateLimit crossings Registration.starts

end CzLaw.Dph.Registrace

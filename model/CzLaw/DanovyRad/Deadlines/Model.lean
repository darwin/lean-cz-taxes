import Std.Time.Date
import CzLaw.Quote

/-!
# CzLaw.DanovyRad.Deadlines — konec lhuty a svatky (§ 33 odst. 4 danoveho radu, zakon c. 245/2000 Sb.)

Posledni den lhuty, ktery pripadne na sobotu, nedeli nebo svatek, se posouva na nejblize nasledujici
pracovni den. Stejne pravidlo pouzivaji predpisy o pojistnem, ktere cituji jejich moduly.
-/

namespace CzLaw.DanovyRad.Deadlines

open Std.Time

/-- Den v roce podle mesice a dne. Neexistujici den se zkrati na posledni den mesice. -/
def dayOf (year : Int) (month : Month.Ordinal) (day : Day.Ordinal) : PlainDate :=
  PlainDate.ofYearMonthDayClip year month day

/-- Velikonocni nedele gregorianskeho kalendare jako pocet dni po 22. breznu. -/
-- MODEL: [deadline.easter] zakon c. 245/2000 Sb. Velky patek a Velikonocni pondeli jen jmenuje. Jejich den pocitame
-- gregorianskym vypoctem Velikonoc, ktery pro roky modelu souhlasi s obcanskym kalendarem.
def easterOffset (year : Int) : Int :=
  let a := year % 19
  let b := year / 100
  let c := year % 100
  let h := (19 * a + b - b / 4 - (b - (b + 8) / 25 + 1) / 3 + 15) % 30
  let l := (32 + 2 * (b % 4) + 2 * (c / 4) - h - c % 4) % 7
  h + l - 7 * ((a + 11 * h + 22 * l) / 451)

/-- Velikonocni nedele daneho roku. -/
def easterSunday (year : Int) : PlainDate := (dayOf year 3 22).addDays (Day.Offset.ofInt (easterOffset year))

/-- § 1 a § 2 zakona c. 245/2000 Sb.: statni svatky a ostatni svatky daneho roku. -/
def holidays (year : Int) : List PlainDate :=
  let easter := easterSunday year
  [dayOf year 1 1, easter.addDays (Day.Offset.ofInt (-2)), easter.addDays 1, dayOf year 5 1, dayOf year 5 8,
   dayOf year 7 5, dayOf year 7 6, dayOf year 9 28, dayOf year 10 28, dayOf year 11 17,
   dayOf year 12 24, dayOf year 12 25, dayOf year 12 26]

/-- § 33 odst. 4: sobota, nedele a svatek nejsou pracovnim dnem. -/
def isWorkingDay (d : PlainDate) : Bool :=
  d.weekday != .saturday && d.weekday != .sunday &&
  !(holidays d.year.toInt).any (·.toEpochDay.val == d.toEpochDay.val)

/-- § 33 odst. 4: posledni den lhuty po posunu na nejblize nasledujici pracovni den. Hledani ma pevnou
mez, delsi rada nepracovnich dnu nez deset v kalendari nenastava. -/
def lastDay (d : PlainDate) : PlainDate :=
  ((List.range 10).map fun n => d.addDays (Day.Offset.ofNat n)).find? isWorkingDay |>.getD d

/-- Lhuta pred posunem a jeji posledni den po posunu podle § 33 odst. 4. -/
structure Deadline where
  nominal : PlainDate
  last : PlainDate
  deriving Repr

/-- § 33 odst. 4: lhuta s poslednim dnem posunutym na pracovni den. -/
def Deadline.of (nominal : PlainDate) : Deadline := ⟨nominal, lastDay nominal⟩

/-- Den v mesici zadanem poradim v roce. Den, ktery mesic nema, se zkrati na jeho posledni den. -/
def monthDay (year : Int) (month : Nat) (day : Day.Ordinal) : PlainDate :=
  (dayOf year 1 day).addMonthsClip (Month.Offset.ofNat (month - 1))

/-- § 33 odst. 1: lhuta podle mesicu pocina dnem po rozhodne skutecnosti a konci dnem, ktery se cislem shoduje
se dnem pocatku jejiho behu. -/
def monthsAfter (event : PlainDate) (months : Nat) : PlainDate :=
  (event.addDays 1).addMonthsClip (Month.Offset.ofNat months)

/-- § 136 odst. 1 a 2 a § 33 odst. 4: posledni den lhuty pro podani priznani za kalendarni rok. Lhuta cini 3 mesice,
pri pozdejsim elektronickem podani 4 mesice a pri podani poradcem 6 mesicu po uplynuti zdanovaciho obdobi. -/
def filingDeadline (year : Int) (months : Nat) : Deadline := .of (monthsAfter (dayOf year 12 31) months)

/-- § 135 odst. 3: dan je splatna v posledni den lhuty pro podani radneho danoveho tvrzeni. -/
def taxDueDay (year : Int) (months : Nat) : Deadline := filingDeadline year months

def ymd (d : PlainDate) : Int × Int × Int := (d.year.toInt, d.month.val, d.day.val)

/-- § 136 odst. 1 a 2: priznani za rok 2026 se podava do 1. dubna 2027, elektronicky do pondeli 3. kvetna 2027,
protoze 1. kveten je sobota, a poradcem do 1. cervence 2027. -/
theorem filing_deadline_2026 :
    [3, 4, 6].map (fun m => ymd (filingDeadline 2026 m).last) = [(2027, 4, 1), (2027, 5, 3), (2027, 7, 1)] := by
  decide +kernel

/-- Velikonoce let 2020 az 2028 podle obcanskeho kalendare: 12. 4. 2020, 4. 4. 2021, 17. 4. 2022, 9. 4. 2023, 31. 3. 2024, 20. 4. 2025, 5. 4. 2026, 28. 3. 2027 a 16. 4. 2028. -/
theorem easter_examples :
    [2020, 2021, 2022, 2023, 2024, 2025, 2026, 2027, 2028].map (fun y => ymd (easterSunday y)) =
      [(2020, 4, 12), (2021, 4, 4), (2022, 4, 17), (2023, 4, 9), (2024, 3, 31), (2025, 4, 20), (2026, 4, 5), (2027, 3, 28), (2028, 4, 16)] := by decide +kernel

/-- § 33 odst. 4: 10. leden 2027 je nedele, lhuta konci v pondeli 11. ledna. Sobota 1. kvetna 2027 je navic
svatek, lhuta konci v pondeli 3. kvetna. Velikonocni pondeli 6. dubna 2026 posouva lhutu z 4. dubna na 7. dubna. -/
theorem last_day_examples :
    (ymd (lastDay (dayOf 2027 1 10)), ymd (lastDay (dayOf 2027 5 1)), ymd (lastDay (dayOf 2026 4 4)),
     ymd (lastDay (dayOf 2027 6 15))) = ((2027, 1, 11), (2027, 5, 3), (2026, 4, 7), (2027, 6, 15)) := by
  decide +kernel

/-- Vsechny dny jednoho kalendarniho roku vcetne 29. unora v prestupnem roce. -/
private def workingAfterShift (year : Int) (days : Nat) : Bool :=
  ((List.range days).map fun n => lastDay ((dayOf year 1 1).addDays (Day.Offset.ofNat n))).all isWorkingDay

private theorem shift2020 : workingAfterShift 2020 366 = true := by decide +kernel
private theorem shift2021 : workingAfterShift 2021 365 = true := by decide +kernel
private theorem shift2022 : workingAfterShift 2022 365 = true := by decide +kernel
private theorem shift2023 : workingAfterShift 2023 365 = true := by decide +kernel
private theorem shift2024 : workingAfterShift 2024 366 = true := by decide +kernel
private theorem shift2025 : workingAfterShift 2025 365 = true := by decide +kernel
private theorem shift2026 : workingAfterShift 2026 365 = true := by decide +kernel
private theorem shift2027 : workingAfterShift 2027 365 = true := by decide +kernel
private theorem shift2028 : workingAfterShift 2028 366 = true := by decide +kernel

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
  ⟨shift2020, shift2021, shift2022, shift2023, shift2024, shift2025, shift2026, shift2027, shift2028⟩

attribute [law_rule] holidays isWorkingDay lastDay Deadline.of monthsAfter filingDeadline taxDueDay

end CzLaw.DanovyRad.Deadlines

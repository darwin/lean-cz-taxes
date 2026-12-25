import CzLaw.DanovyRad.Deadlines.Model
import CzLaw.SocialniPojistne.Zamestnanec.Model

/-!
# CzLaw.SocialniPojistne.Zamestnanec.Discounts — slevy na pojistnem (§ 7a az § 7g zakona c. 589/1992 Sb.)

Slevu 5 % za zamestnance na kratsi uvazek ma zamestnavatel. Slevu 6,5 % pracujiciho starobniho duchodce a slevu 7,1 %
u sezonni dohody v ovocnarstvi a zelenine ma zamestnanec. Kazdy mesic se posuzuje samostatne.
-/

namespace CzLaw.SocialniPojistne.Zamestnanec

open Zdp.Dpfo (Params p2023 p2024 p2025 p2026)
open Std.Time (PlainDate)
open DanovyRad.Deadlines (Deadline dayOf monthDay ymd)

/-- § 7a odst. 1 pism. a) az g): proc zamestnavateli sleva za zamestnance nalezi. -/
inductive Ground where
  | over55 | child | dependent | student | retraining | disability | under21
  deriving Repr, DecidableEq

inductive Discount where
  | employer (ground : Ground) | pensioner | seasonal
  deriving Repr, DecidableEq

def Discount.isEmployer : Discount → Bool
  | .employer _ => true
  | _ => false

/-- § 7a, § 7d a § 7f: prvni den, od ktereho druh slevy existuje. -/
def Discount.effective : Discount → PlainDate
  | .employer _ => dayOf 2023 2 1
  | .pensioner => dayOf 2025 1 1
  | .seasonal => dayOf 2026 1 1

/-- Jeden narok u jednoho platce. Sleva starobniho duchodce se tyka vsech jeho prijmu u platce, ostatni jednoho vztahu.
-- MODEL: [discount.conditions] skutecnosti podle § 7a odst. 1, odst. 3 pism. d) a e), § 7d odst. 1 a § 7f odst. 1 vcetne jejich
dolozeni potvrzuje uzivatel obdobim naroku. Zamestnavatel uplatnil slevu vcas (§ 7c odst. 2). -/
structure DiscountClaim where
  kind : Discount
  payer : Nat
  contract : Option Nat := none
  /-- Prvni a posledni den, kdy jsou podminky splnene. -/
  first : PlainDate
  last : Option PlainDate := none
  /-- § 7a odst. 5: doruceni oznameni zameru CSSZ. § 7e odst. 2: dolozena zadost u zamestnavatele. -/
  notice : Option PlainDate := none

inductive DiscountObstacle where
  | notEffective | conditions | lateNotice | earlyNotice | weeklyHours | wage | hourlyWage | workedHours
  | otherEmployer | income | used | noBase
  deriving Repr, DecidableEq

private def before (a b : PlainDate) : Bool := a.toEpochDay.val < b.toEpochDay.val

private def firstDay (year month : Nat) : PlainDate := monthDay year month 1
private def finalDay (year month : Nat) : PlainDate := monthDay year month 31

/-- § 7b odst. 4, § 7d odst. 1 a § 7f odst. 1: podminky trvaji po vsechny uvedene dny mesice. -/
def DiscountClaim.covers (c : DiscountClaim) (year month : Nat) (days : List Nat) : Bool :=
  days.all fun d =>
    let day := (firstDay year month).addDays (Std.Time.Day.Offset.ofNat (d - 1))
    !before day c.first && !c.last.any (before · day)

/-- Narok zasahuje aspon do casti mesice, takze se v nem posuzuje. -/
def DiscountClaim.touches (c : DiscountClaim) (year month : Nat) : Bool :=
  !before (finalDay year month) c.first && !c.last.any (before · (firstDay year month))

/-- § 7d odst. 1: podminky trvaji po cely kalendarni mesic. -/
def DiscountClaim.coversMonth (c : DiscountClaim) (year month : Nat) : Bool :=
  !before (firstDay year month) c.first && !c.last.any (before · (finalDay year month))

def DiscountClaim.effective (c : DiscountClaim) (year month : Nat) : Bool :=
  !before (firstDay year month) c.kind.effective

/-! ## Sleva zamestnavatele za zamestnance -/

/-- § 7b odst. 1. -/
def employerDiscountPct : Rat := 5
/-- § 7a odst. 2: nejkratsi sjednana tydenni doba v hodinach. -/
def weeklyMinimum : Rat := 8
/-- § 7a odst. 2: nejdelsi sjednana tydenni doba v hodinach. -/
def weeklyMaximum : Rat := 30
/-- § 7a odst. 3 pism. a): nasobek prumerne mzdy. -/
def wageMultiple : Rat := 1.5
/-- § 7a odst. 3 pism. b): vydelek na hodinu v procentech prumerne mzdy. -/
def hourlyWagePct : Rat := 1.15
/-- § 7a odst. 3 pism. c): odpracovana doba za cely mesic. -/
def monthlyHours : Rat := 138

/-- § 7a odst. 3 pism. a) a b): od roku 2024 se castky zaokrouhluji na cele Kc nahoru. -/
def limitAmount (p : Params) (x : Rat) : Rat := if p.period.year ≤ 2023 then x else x.ceil

/-- § 7a odst. 3 pism. a): nejvyssi mesicni uhrn vymerovacich zakladu. -/
def wageLimit (p : Params) : Rat := limitAmount p (wageMultiple * p.averageWage)

/-- § 7a odst. 3 pism. b): nejvyssi vydelek na hodinu. -/
def hourlyWageLimit (p : Params) : Rat := limitAmount p (percent hourlyWagePct p.averageWage)

structure Hours where
  /-- § 7a odst. 2: sjednana tydenni doba. -/
  weekly : Rat := 0
  /-- § 7a odst. 3 pism. b): odpracovane hodiny vcetne hodin s nahradou mzdy. -/
  paid : Rat := 0
  /-- § 7a odst. 3 pism. c): odpracovana doba vcetne dob povazovanych za vykon prace. -/
  worked : Rat := 0

/-- Pracovni pomer v jednom mesici. Po skonceni nema dny ani hodiny, jen dodatecne zuctovany zaklad. -/
structure Position where
  contract : Nat
  days : List Nat
  base : Rat
  hours : Hours

/-- § 7a odst. 3 pism. c): pomerny limit hodin, kdyz zadny pomer netrval cely mesic. -/
-- MODEL: [discount.partial-month] pri vice pomerech rozhoduje podle vykladu CSSZ ten, ktery trval nejvic dnu. V roce 2023 krati
-- limit jen nastup v prubehu mesice, od roku 2024 i skonceni.
def hoursLimit (p : Params) (days : Nat) (ps : List Position) : Int :=
  let share (q : Position) : Rat :=
    if p.period.year ≤ 2023 && q.days.contains 1 then 1 else (q.days.length : Rat) / days
  (monthlyHours * (ps.map share).foldl max 0).ceil

/-- § 7c odst. 2, § 9 odst. 1 a § 23 odst. 3: slevu lze uplatnit do 20. dne nasledujiciho mesice, kdy je pojistne splatne. -/
def premiumDueDay (year month : Nat) : Deadline := .of (monthDay year (month + 1) 20)

/-- § 7a odst. 2, 3 a 5: vsechny prekazky slevy za zamestnance v pomeru `q`. Uhrny zahrnuji i ostatni pomery u platce. -/
-- MODEL: [discount.under21] uvazek ani odpracovana doba se u zamestnance mladsiho 21 let nesleduji. Od roku 2024 to plyne primo
-- z § 7a odst. 3 pism. c), pro rok 2023 z vykladu CSSZ.
-- MODEL: [discount.no-hours] bez jedine odpracovane hodiny nelze vydelek na hodinu vyhodnotit a podminka je podle CSSZ splnena.
def employerObstacles (p : Params) (month days : Nat) (c : DiscountClaim) (ground : Ground) (ps : List Position)
    (q : Position) : List DiscountObstacle :=
  let sum (f : Position → Rat) := (ps.map f).sum
  let weekly (d : Nat) := ((ps.filter (·.days.contains d)).map (·.hours.weekly)).sum
  let base := sum (·.base)
  let paid := sum (·.hours.paid)
  let limited := ground != .under21
  let notice := c.notice.getD c.first
  (if c.effective p.year month then [] else [.notEffective]) ++
  (if c.covers p.year month q.days then [] else [.conditions]) ++
  (if before (premiumDueDay p.year month).last notice then [.lateNotice] else []) ++
  (if before (notice.addMonthsClip 1) c.first then [.earlyNotice] else []) ++
  (if limited && !q.days.all (fun d => weeklyMinimum ≤ weekly d && weekly d ≤ weeklyMaximum) then [.weeklyHours] else []) ++
  (if base > wageLimit p then [.wage] else []) ++
  (if paid > 0 && limitAmount p (base / paid) > hourlyWageLimit p then [.hourlyWage] else []) ++
  (if limited && sum (·.hours.worked) > hoursLimit p days ps then [.workedHours] else [])

/-- § 7b odst. 1: jedna sleva z uhrnu zakladu vsech zamestnancu, za ktere ji zamestnavatel uplatnuje. -/
def employerDiscount (bases : List Int) : Int := (percent employerDiscountPct (bases.map pos).sum).ceil

/-! ## Slevy zamestnance -/

/-- § 7e odst. 1. -/
def pensionerDiscountPct : Rat := 6.5
/-- § 7g odst. 1. -/
def seasonalDiscountPct : Rat := 7.1
/-- § 7g odst. 3: prumerna mzda dolu na celou petisetkorunu. -/
def seasonalRounding : Int := 500

/-- § 7g odst. 3: nejvyssi mesicni prijem ze vsech sezonnich dohod u jednoho zamestnavatele. -/
def seasonalLimit (p : Params) : Int := p.averageWage / seasonalRounding * seasonalRounding

/-- § 7e odst. 1. -/
def pensionerDiscount (base : Int) : Int := (percent pensionerDiscountPct (pos base)).ceil
/-- § 7g odst. 1. -/
def seasonalDiscount (base : Int) : Int := (percent seasonalDiscountPct (pos base)).ceil

/-- § 7d a § 7e odst. 2: podminky trvaji cely mesic `earned` a zadost prisla nejpozdeji v mesici zuctovani `month`.
U prijmu po skonceni zamestnani je `earned` mesic jeho skonceni (§ 7d odst. 2). -/
def pensionerObstacles (p : Params) (month earned : Nat) (c : DiscountClaim) : List DiscountObstacle :=
  (if c.effective p.year month then [] else [.notEffective]) ++
  (if c.coversMonth p.year earned then [] else [.conditions]) ++
  (if before (finalDay p.year month) (c.notice.getD c.first) then [.lateNotice] else [])

/-- § 7f a § 7g odst. 3: podminky trvaji po celou dobu dohody v mesici a uhrn prijmu ze sezonnich dohod neprekrocil limit. -/
def seasonalObstacles (p : Params) (month earned : Nat) (days : List Nat) (income : Rat) (c : DiscountClaim) :
    List DiscountObstacle :=
  (if c.effective p.year month then [] else [.notEffective]) ++
  (if c.covers p.year earned days then [] else [.conditions]) ++
  (if income > seasonalLimit p then [.income] else [])

attribute [law_rule] Discount.effective DiscountClaim.covers DiscountClaim.coversMonth employerDiscountPct weeklyMinimum weeklyMaximum wageMultiple
  hourlyWagePct monthlyHours limitAmount wageLimit hourlyWageLimit hoursLimit premiumDueDay employerObstacles employerDiscount
  pensionerDiscountPct seasonalDiscountPct seasonalRounding seasonalLimit pensionerDiscount seasonalDiscount pensionerObstacles
  seasonalObstacles

/-! ## Vlastnosti -/

private theorem percent_le {a b x y : Rat} (hx : 0 ≤ x) (hxy : x ≤ y) (ha : 0 ≤ a) (hab : a ≤ b) :
    percent a x ≤ percent b y := by
  have h1 : x * a ≤ y * a := Rat.mul_le_mul_of_nonneg_right hxy ha
  have h2 : y * a ≤ y * b := Rat.mul_le_mul_of_nonneg_left hab (Rat.le_trans hx hxy)
  unfold percent
  grind

/-- Sleva z nejvyse stejneho zakladu neprevysi pojistne zamestnavatele. -/
theorem employer_discount_le (discounted base : Int) (h : pos discounted ≤ pos base) :
    employerDiscount [discounted] ≤ employerMonth [base] := by
  unfold employerDiscount employerMonth
  apply ceil_mono
  simp only [List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, Int.add_zero]
  exact percent_le (by exact_mod_cast pos_nonneg discounted) (by exact_mod_cast h) (by decide +kernel) (by decide +kernel)

/-- Od roku 2024 sleva starobniho duchodce neprevysi pojistne zamestnance. -/
theorem pensioner_discount_le (p : Params) (h : employeeRate p.period = 7.1) (base : Int) :
    pensionerDiscount base ≤ (percent (employeeRate p.period) (pos base)).ceil := by
  rw [h]
  unfold pensionerDiscount
  apply ceil_mono
  exact percent_le (by exact_mod_cast pos_nonneg base) (Rat.le_refl) (by decide +kernel) (by decide +kernel)

/-- Sleva u sezonni dohody pokryje cele pojistne zamestnance. -/
theorem seasonal_discount_full (p : Params) (h : employeeRate p.period = 7.1) (base : Int) :
    seasonalDiscount base = (percent (employeeRate p.period) (pos base)).ceil := by
  rw [h]; rfl

/-- Limity roku 2023 bez zaokrouhleni a od roku 2024 na cele Kc nahoru, limit sezonnich dohod za rok 2026. -/
theorem discount_limits :
    wageLimit p2023 = 60486 ∧ hourlyWageLimit p2023 = 463.726 ∧ wageLimit p2024 = 65951 ∧ hourlyWageLimit p2024 = 506 ∧
    wageLimit p2026 = 73451 ∧ hourlyWageLimit p2026 = 564 ∧
    seasonalLimit p2026 = 48500 := by decide +kernel

/-- Pomer od 13. do 24. unora 2023 a druhy od 20. unora maji spolecny limit 60 hodin. -/
theorem partial_month_hours :
    hoursLimit p2023 28 [⟨1, List.range' 13 12, 0, {}⟩, ⟨2, List.range' 20 9, 0, {}⟩] = 60 := by decide +kernel

private def claim (kind : Discount) (first : PlainDate) (last notice : Option PlainDate := none) : DiscountClaim :=
  { kind, payer := 1, first, last, notice }

/-- § 7a, § 7d a § 7f: sleva za zamestnance existuje od unora 2023, sleva starobniho duchodce od ledna 2025 a sleva u sezonni
dohody od ledna 2026. -/
theorem discount_start :
    let from2020 (kind : Discount) := claim kind (dayOf 2020 1 1)
    [(2022, 2), (2023, 1), (2023, 2)].map (fun (y, m) => (from2020 (.employer .student)).effective y m) = [false, false, true] ∧
    [(2024, 1), (2024, 12), (2025, 1)].map (fun (y, m) => (from2020 .pensioner).effective y m) = [false, false, true] ∧
    [(2025, 1), (2025, 12), (2026, 1)].map (fun (y, m) => (from2020 .seasonal).effective y m) = [false, false, true] := by
  decide +kernel

/-- § 7b odst. 4 a § 7d odst. 1: sleva starobniho duchodce vyzaduje cely kalendarni mesic, sleva za zamestnance jen dny
trvani pomeru. -/
theorem covered_days :
    let between (first last : Std.Time.Day.Ordinal) := claim .pensioner (dayOf 2026 3 first) (some (dayOf 2026 3 last))
    [between 1 31, between 2 31, between 1 30, claim .pensioner (dayOf 2026 3 1)].map (·.coversMonth 2026 3) = [true, false, false, true] ∧
    [between 10 31, between 11 31, between 10 30, claim .pensioner (dayOf 2026 3 10)].map (·.covers 2026 3 (List.range' 10 22)) =
      [true, false, false, true] := by decide +kernel

/-- § 7a odst. 3 pism. c): pomer od 1. do 14. unora ma v roce 2023 plny limit 138 hodin, od roku 2024 jen pomernou
cast. Nastup v prubehu mesice limit krati vzdy. -/
theorem partial_month_by_year :
    let limit (p : Params) (first count : Nat) := hoursLimit p 28 [⟨1, List.range' first count, 0, {}⟩]
    [limit p2023 1 14, limit p2023 2 27, limit p2023 1 28] = [138, 134, 138] ∧
    [limit p2024 1 14, limit p2024 2 27, limit p2024 1 28] = [69, 134, 138] := by decide +kernel

/-- § 7a odst. 2, 3 a 5: na hranici kazde podminky sleva jeste nalezi, o jednotku dal uz ne. Zamestnanci mladsimu 21 let se
uvazek ani odpracovana doba nesleduji. -/
theorem employer_obstacle_limits :
    let c := claim (.employer .student) (dayOf 2026 3 1)
    let whole := List.range' 1 31
    let check (c : DiscountClaim) (ground : Ground) (base weekly paid worked : Rat) (days : List Nat := whole) :=
      let q : Position := ⟨1, days, base, { weekly, paid, worked }⟩
      employerObstacles p2026 3 31 c ground [q] q
    [check c .student 20000 8 80 80, check c .student 20000 7.5 80 80, check c .student 20000 30 80 138,
     check c .student 20000 30.5 80 139, check c .under21 20000 40 160 160] =
      [[], [.weeklyHours], [], [.weeklyHours, .workedHours], []] ∧
    [check c .student 73451 20 160 80, check c .student 73452 20 160 80] = [[], [.wage]] ∧
    [check c .student 5640 20 10 10, check c .student 5641 20 10 10, check c .student 5641 20 0 0,
     check c .student 300 20 0.5 0.5] = [[], [.hourlyWage], [], [.hourlyWage]] ∧
    check (claim (.employer .student) (dayOf 2026 3 2)) .student 20000 20 80 80 = [.conditions] ∧
    check (claim (.employer .student) (dayOf 2026 3 2)) .student 20000 20 80 80 (List.range' 2 30) = [] := by decide +kernel

/-- § 7a odst. 5 a § 7c odst. 2: zamer lze oznamit nejdriv mesic pred prvnim dnem slevy a nejpozdeji v den splatnosti pojistneho.
Pred unorem 2023 sleva neexistovala. -/
theorem employer_notice :
    let check (p : Params) (month : Nat) (first notice : PlainDate) :=
      let q : Position := ⟨1, List.range' 1 28, 20000, { weekly := 20, paid := 80, worked := 80 }⟩
      employerObstacles p month 31 (claim (.employer .student) first none (some notice)) .student [q] q
    [check p2026 3 (dayOf 2026 3 1) (dayOf 2026 2 1), check p2026 3 (dayOf 2026 3 1) (dayOf 2026 1 31),
     check p2026 3 (dayOf 2026 3 1) (dayOf 2026 4 20), check p2026 3 (dayOf 2026 3 1) (dayOf 2026 4 21)] =
      [[], [.earlyNotice], [], [.lateNotice]] ∧
    check p2023 1 (dayOf 2023 1 1) (dayOf 2023 1 1) = [.notEffective] := by decide +kernel

/-- § 7c odst. 2 a § 9 odst. 1: pojistne je splatne do 20. dne dalsiho mesice, o vikendu v pondeli. -/
theorem premium_due_2026 :
    let day (month : Nat) := let d := premiumDueDay 2026 month; (ymd d.nominal, ymd d.last)
    [day 1, day 5, day 12] = [((2026, 2, 20), (2026, 2, 20)), ((2026, 6, 20), (2026, 6, 22)), ((2027, 1, 20), (2027, 1, 20))] := by
  decide +kernel

/-- § 7b, § 7e a § 7g: slevy se zaokrouhluji nahoru a zaporny zaklad z opravy slevu neda. Zamestnavatel zaokrouhli jednou, z uhrnu. -/
theorem discount_rounding :
    [employerDiscount [10001], employerDiscount [10001, 10001], employerDiscount [10001, -5000]] = [501, 1001, 501] ∧
    [pensionerDiscount 10001, pensionerDiscount (-100)] = [651, 0] ∧
    [seasonalDiscount 10001, seasonalDiscount (-100)] = [711, 0] := by decide +kernel

/-- § 7d a § 7e odst. 2: zadost stihne mesic, za ktery se pojistne pocita. U prijmu po skonceni zamestnani rozhoduji podminky
v mesici, kdy skoncilo. -/
theorem pensioner_obstacles :
    let check (p : Params) (month earned : Nat) (first : PlainDate) (last notice : Option PlainDate) :=
      pensionerObstacles p month earned (claim .pensioner first last notice)
    [check p2026 3 3 (dayOf 2026 3 1) none none, check p2026 3 3 (dayOf 2026 3 2) none none,
     check p2026 3 3 (dayOf 2026 1 1) none (some (dayOf 2026 3 31)), check p2026 3 3 (dayOf 2026 1 1) none (some (dayOf 2026 4 1)),
     check p2026 5 3 (dayOf 2026 1 1) (some (dayOf 2026 3 31)) none, check p2024 12 12 (dayOf 2024 1 1) none none] =
      [[], [.conditions], [], [.lateNotice], [], [.notEffective]] := by decide +kernel

/-- § 7f a § 7g odst. 3: sleva u sezonni dohody nalezi az do prijmu 48 500 Kc vcetne, od ledna 2026 a jen za dny, kdy trvaji podminky. -/
theorem seasonal_obstacles :
    let check (p : Params) (month : Nat) (income : Rat) (first : PlainDate) :=
      seasonalObstacles p month month (List.range' 10 5) income (claim .seasonal first)
    [check p2026 6 48500 (dayOf 2026 6 10), check p2026 6 48501 (dayOf 2026 6 10), check p2026 6 1000 (dayOf 2026 6 11),
     check p2025 12 1000 (dayOf 2025 6 1)] = [[], [.income], [.conditions], [.notEffective]] := by decide +kernel

end CzLaw.SocialniPojistne.Zamestnanec

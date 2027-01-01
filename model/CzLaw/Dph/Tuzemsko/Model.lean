import CzLaw.Dph.Registrace.Model
import CzLaw.DanovyRad.Deadlines.Model
import CzLaw.Basic

namespace CzLaw.Dph.Tuzemsko

open Std.Time DanovyRad.Deadlines Registrace

def day (d : PlainDate) := d.toEpochDay.val
def earlier (a b : PlainDate) := if day a ≤ day b then a else b
def later (a b : PlainDate) := if day a > day b then a else b
def firstDate (a b : Option PlainDate) : Option PlainDate :=
  match a, b with
  | some x, some y => some (earlier x y)
  | _, _ => a.orElse fun _ => b
def active (start : Option PlainDate) (d : PlainDate) := start.any (day · ≤ day d)

/-- § 106 odst. 8 a § 107b odst. 3, do konce roku 2024 § 106 odst. 6 a § 106d odst. 3: zacatek platcovstvi, ktere trva jeste
v den `d`. `ended` je posledni den, kdy osoba byla platcem.
-- MODEL: [vat.closing-day] zruseni registrace i jeho den doklada vstup. Podminky pro zruseni neposuzujeme. -/
def standing (start ended : Option PlainDate) (d : PlainDate) : Option PlainDate :=
  if ended.any (day · < day d) then none else start

/-- Po poslednim dni uz osoba platcem neni, do nej vcetne se nic nemeni. -/
theorem standing_active (start : Option PlainDate) (ended d : PlainDate) :
    active (standing start (some ended) d) d = (active start d && decide (day d ≤ day ended)) := by
  by_cases h : day ended < day d
  · have : ¬day d ≤ day ended := by omega
    simp [standing, active, h, this]
  · have : day d ≤ day ended := by omega
    simp [standing, active, h, this]

/-- § 47 odst. 1 pism. a). -/
def standardRate : Int := 21
/-- § 47 odst. 1 pism. b). -/
def reducedRate : Int := 12

/-- § 47 odst. 1 pism. b) do konce roku 2023: prvni snizena sazba. -/
def firstReducedRate : Int := 15

/-- § 47 odst. 1 pism. c) do konce roku 2023: druha snizena sazba. -/
def secondReducedRate : Int := 10

/-- § 47 odst. 1: rozhoduje den vzniku povinnosti priznat dan. -/
def rates (date : PlainDate) : List Int :=
  if date.year.toInt ≤ 2023 then [standardRate, firstReducedRate, secondReducedRate]
  else [standardRate, reducedRate]

structure Amount where
  base : Rat
  tax : Rat
  deriving Repr

def Amount.gross (x : Amount) := x.base + x.tax
def Amount.neg (x : Amount) : Amount := ⟨-x.base, -x.tax⟩
def Amount.minus (x y : Amount) : Amount := ⟨x.base - y.base, x.tax - y.tax⟩
def sum (xs : List Amount) : Amount := ⟨(xs.map (·.base)).sum, (xs.map (·.tax)).sum⟩

/-- § 36 odst. 1 az 5 a § 37. Vedlejsi vydaje a sleva ve stejnem rezimu jako cena. -/
def price (rate : Int) (gross : Bool) (value costs discount : Rat) : Amount :=
  let amount := value + costs - discount
  let base := if gross then amount * 100 / (100 + (rate : Rat)) else amount
  ⟨base, if gross then amount - base else base * rate / 100⟩

theorem gross_price (rate : Int) (x c s : Rat) :
    (price rate true x c s).gross = x + c - s := by
  simp only [Amount.gross, price, ite_true]
  grind

/-- § 36 odst. 5, § 37 pism. b) a § 146 odst. 3 danoveho radu.
-- MODEL: [vat.round] matematicke zaokrouhleni dane na halere po polozce, hotovosti az za doklad. -/
def rounded (x : Rat) : Int := if x < 0 then -(-x + 1/2).floor else (x + 1/2).floor

def cents (x : Rat) : Rat := (rounded (100 * x) : Rat) / 100

def invoiced (gross : Bool) (x : Amount) : Amount :=
  let tax := cents x.tax
  ⟨if gross then x.gross - tax else x.base, tax⟩

inductive Kind where
  | taxable | exemptCredit | exemptIncluded | exemptOther | occasional
  deriving BEq

structure Turn where
  date : PlainDate
  amount : Rat
  kind : Kind
  unusualAsset : Bool

/-- § 4a odst. 1 a 3. Misto plneni je v tuzemsku, druh a obvyklost doklada vstup. -/
def included (x : Turn) : Bool :=
  !x.unusualAsset && [Kind.taxable, .exemptCredit, .exemptIncluded].contains x.kind

/-- § 94 odst. 1 a 2: do konce roku 2024 patnact dnu po konci mesice, pote deset pracovnich dnu. -/
def application (event : PlainDate) : PlainDate :=
  if event.year.toInt < 2025 then lastDay (((dayOf event.year.toInt event.month 1).addMonthsClip 1).addDays 14)
  else (List.range 10).foldl (fun d _ => lastDay (d.addDays 1)) event

structure Status where
  turnover : Registration
  first : Option PlainDate
  second : Option PlainDate
  start : Option PlainDate
  early : Bool
  exempt : Bool

/-- § 6 odst. 1 az 3, § 6f odst. 1 a § 94. Predchozi rok muze zalozit platcovstvi
i pri prvnim pozdejsim plneni s narokem. U samotnych osvobozenych plneni bez naroku
se ceka na rozhodne plneni. `outside` jsou dny plneni s narokem na odpocet mimo obrat, hlavne sluzeb do ciziny.
-- MODEL: [vat.status] tuzemska osoba bez zruseni registrace, stav pred prvnim rokem doklada vstup.
-- MODEL: [vat.mixed] od roku 2025 vyluci plneni mimo obrat § 6 odst. 3, jen kdyz nastalo nejpozdeji v den
-- prekroceni. Pozdejsi plneni musi podle pismen a) a b) do obratu patrit.
-- MODEL: [vat.mixed-application] kdyz plneni s narokem predchazi prekroceni obratu, pocitame lhutu prihlasky az od prekroceni
-- (doc/otazky.md, otazka 48). -/
def status (year : Nat) (turns : List Turn) (known decision election : Option PlainDate)
    (deferred : Bool) (month : Nat := 12) (earlyChoice := false) (outside : List PlainDate := []) : Status :=
  let events := turns.filter fun x => x.date.year.toInt == (year : Int) && included x
  let supplies := (if year ≤ 2024 then turns.filter included else events).map fun x =>
    (⟨x.date, x.amount, x.kind != .exemptIncluded⟩ : Supply)
  let r := crossings year (supplies ++ if year ≤ 2024 then outside.map (⟨·, 0, true⟩) else []) month
  let taxable := events.foldl (fun acc x =>
    if x.kind == .exemptIncluded then acc else firstDate acc (some x.date)) none
  let mixed (d : PlainDate) := outside.any fun x => x.year.toInt == (year : Int) && day x ≤ day d
  let trigger (d : Option PlainDate) := do
    let d ← d
    if mixed d then return d
    return later d (← taxable)
  let upper := trigger r.upperCrossing
  let crossed := if year ≤ 2024 then r.rollingLiability else (trigger r.lowerCrossing).orElse fun _ => upper
  -- § 6 odst. 3 pism. b) bod 3: obrat prekrocil uz predchozi rok, ceka se jen na plneni s narokem.
  let awaited := if deferred then taxable else none
  let duty := firstDate awaited crossed
  let existing := firstDate known (decision.map (·.addDays 1))
  let first := duty.filter fun d => !active existing d
  let early := year > 2024 && first.any fun d =>
    earlyChoice || election.any fun e => day d ≤ day e && day e ≤ day (application d)
  let obligated := if early then duty.map (·.addDays 1)
    else (upper.map (·.addDays 1)).orElse fun _ => if crossed.isSome then r.starts false else none
  let start := firstDate existing (firstDate (awaited.map (·.addDays 1)) obligated)
  let second := upper.filter fun d => first != some d && !active start d
  ⟨r, first, second, start, early, crossed.isNone && r.lowerCrossing.isSome⟩

/-- Pronajimatel s osvobozenym najmem za 3 miliony v breznu. Jedina sluzba do ciziny z nej udela platce, kdyz ji do roku
2024 poskytl za poslednich dvanact mesicu a pozdeji v temze roce pred prekrocenim limitu. -/
theorem mixed_examples :
    [(2024, []), (2024, [dayOf 2023 11 5]), (2026, [dayOf 2026 1 5]), (2026, [dayOf 2026 5 5])].map
      (fun ((year : Nat), services) =>
        (status year [⟨dayOf year 3 5, 3000000, .exemptIncluded, false⟩] none none none false
          (outside := services)).start.map ymd) =
    [none, some (2024, 5, 1), some (2026, 3, 6), none] := by decide +kernel

inductive Delivery where
  | service | goods | part | work
  deriving BEq

/-- § 21 odst. 1, 3, 4 a 7. U dilciho dila zadame den prevzeti i smluvni den. -/
def taxPoint (kind : Delivery) (delivery : PlainDate) (invoice contract : Option PlainDate) : PlainDate :=
  match kind with
  | .service => earlier delivery (invoice.getD delivery)
  | .goods | .part => delivery
  | .work => earlier delivery (contract.getD delivery)

structure Payment where
  date : PlainDate
  paid : Rat
  certain : Bool
  rate : Int
  /-- Evidencni cislo danoveho dokladu k uplate. -/
  number : Option String := none

structure Posting where
  date : PlainDate
  rate : Int
  amount : Amount
  source : String
  /-- Evidencni cislo danoveho dokladu, bez nej ho hlaseni oznaci jako chybejici. -/
  number : Option String := none
  deriving Repr

/-- § 20a odst. 1 az 3 a § 36 odst. 2. Urcitost znamena znamy predmet, misto a sazbu. -/
def advances (start : Option PlainDate) (supply : PlainDate) (payments : List Payment) : List Posting :=
  let ordered := sortBy (fun a b => day a.date ≤ day b.date) payments
  ordered.filterMap fun p => do
    guard (p.certain && active start p.date && day p.date < day supply)
    return ⟨p.date, p.rate, invoiced true (price p.rate true p.paid 0 0), "zaloha", p.number⟩

/-- § 37a odst. 1. -/
def remaining (target : Rat) (already : List Rat) := target - already.sum

theorem once (target : Rat) (already : List Rat) :
    already.sum + remaining target already = target := by unfold remaining; grind

/-- § 37a odst. 2 a 3. Preplatek odcerpame od posledni zalohy, vcetne
puvodniho zaokrouhleni u cele vracene zalohy. -/
def refund (d : PlainDate) (gross : Bool) (excess : Rat) : List Posting → List Posting
  | [] => []
  | a :: xs =>
    if excess ≤ 0 then [] else
    let size := if gross then a.amount.gross else a.amount.base
    let x := if excess ≥ size then a.amount else invoiced gross (price a.rate gross excess 0 0)
    ⟨d, a.rate, x.neg, "preplatek", none⟩ :: refund d gross (excess - size) xs

/-- § 37a odst. 1 az 3. Pevnou konecnou cenu pri ruznych sazbach rozdelime
mezi jiz zdanene uplaty a doplatek, jehoz zaklad vypocteme shora. -/
def settle (d : PlainDate) (rate : Int) (gross : Bool) (value : Rat) (paid : List Posting) : List Posting :=
  let rest := remaining value (paid.map fun p => if gross then p.amount.gross else p.amount.base)
  if rest < 0 then refund d gross (-rest) paid.reverse
  else [⟨d, rate, invoiced gross (price rate gross rest 0 0), "vyuctovani", none⟩]

/-- Pri stejne sazbe se nezdaneny zbytek a drive priznane zaklady rovnaji cili,
vcetne zaporneho doplatku. Dan pred zaokrouhlenim tak roste jen o skutecny rozdil. -/
theorem tax_once (target : Rat) (already : List Rat) (rate : Int) :
    already.sum * (rate : Rat) / 100 + (price rate false (remaining target already) 0 0).tax =
      (price rate false target 0 0).tax := by
  simp only [price, Bool.false_eq_true, ite_false, Rat.sub_eq_add_neg, Rat.neg_zero, Rat.add_zero]
  simp only [Rat.div_def]
  rw [← Rat.add_mul, ← Rat.add_mul, once]

/-- Pri doplatku v cene bez dane je zakladem konecneho dokladu prave rozdil.
Dukaz pracuje primo s polozkami, z nichz se sestavuje priznani. -/
theorem settled_base (d : PlainDate) (rate : Int) (target : Rat) (paid : List Posting)
    (h : (paid.map (·.amount.base)).sum ≤ target) :
    ((paid ++ settle d rate false target paid).map (·.amount.base)).sum = target := by
  have hn : ¬remaining target (paid.map (·.amount.base)) < 0 := by unfold remaining; grind
  simp only [settle, Bool.false_eq_true, ite_false, hn, List.map_append, List.sum_append,
    List.map_singleton, List.sum_singleton, invoiced, price, Rat.sub_eq_add_neg, Rat.neg_zero, Rat.add_zero]
  exact once _ _

attribute [law_rule] standardRate reducedRate firstReducedRate secondReducedRate rates price rounded included application standing status taxPoint
  advances remaining refund settle

end CzLaw.Dph.Tuzemsko

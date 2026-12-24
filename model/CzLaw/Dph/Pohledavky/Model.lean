import CzLaw.Dph.Tuzemsko.Periods

/-!
# CzLaw.Dph.Pohledavky — odpocet z neuhrazeneho nakupu

Dluznik, ktery nezaplati do konce tretiho (do roku 2026 sesteho) mesice po mesici splatnosti, uplatneny odpocet snizi
podle nezaplacene casti ceny. Kdyz pozdeji zaplati, odpocet zase zvysi podle toho, co zaplatil.
-/

namespace CzLaw.Dph.Pohledavky

open Std.Time DanovyRad.Deadlines Tuzemsko

/-- § 74b odst. 3 ve zneni do konce roku 2026: pocet mesicu po mesici splatnosti. -/
def longGrace : Int := 6

/-- § 74b odst. 3 ve zneni od roku 2027. -/
def shortGrace : Int := 3

/-- § 74b odst. 3, cl. II bod 17 zakona c. 461/2024 Sb. a § 33 bod 1 zakona c. 180/2026 Sb. `arisen` je den, kdy vznikl
narok na odpocet. Narok z doby pred rokem 2025 se kvuli dluhu nesnizuje.
-- MODEL: [vat.overdue-2027] tri mesice pouzijeme az na narok vznikly od roku 2027. Zakon c. 180/2026 Sb. k § 74b vlastni
-- prechodne ustanoveni nema a obecne ponechava prava a povinnosti souvisejici se starsimi danovymi povinnostmi. -/
def grace (arisen : PlainDate) : Option Int :=
  if arisen.year.toInt < 2025 then none else if arisen.year.toInt < 2027 then some longGrace else some shortGrace

/-- § 74b odst. 3: posledni den, do ktereho staci zaplatit cast ceny splatnou v den `due`. -/
def lapse (arisen due : PlainDate) : Option PlainDate :=
  (grace arisen).map fun n => (containing ((containing due false).start.addMonthsClip (.ofInt n)) false).finish

/-- Cast ceny s vlastni splatnosti. `before` je soucet casti splatnych driv.
-- MODEL: [vat.overdue-order] platba kryje nejdriv cast s nejstarsi splatnosti. Castky jsou vcetne dane. -/
structure Part where
  due : PlainDate
  before : Rat
  amount : Rat

/-- Kolik z casti zbyva zaplatit, kdyz odberatel na cely doklad zaplatil `paid`. -/
def Part.unpaid (x : Part) (paid : Rat) : Rat := max 0 (min x.amount (x.before + x.amount - paid))

/-- Cast ceny vcetne dane, ze ktere odpocet ode dne `date` zanika (kladna), nebo se obnovuje (zaporna). -/
structure Change where
  date : PlainDate
  price : Rat
  deriving Repr

/-- § 74b odst. 4: kazda dalsi platba obnovi odpocet z toho, co uhradila. -/
def restored (x : Part) : Rat → List (PlainDate × Rat) → List Change
  | _, [] => []
  | paid, (date, value) :: rest => ⟨date, x.unpaid (paid + value) - x.unpaid paid⟩ :: restored x (paid + value) rest

/-- § 74b odst. 3 a 4. `last` je posledni den lhuty a `finish` konec zdanovaciho obdobi, do ktereho patri. Ctvrtletni
platce, ktery doplati cely dluh do konce ctvrtleti, odpocet nesnizuje. -/
def changes (x : Part) (last finish : PlainDate) (payments : List (PlainDate × Rat)) : List Change :=
  let upTo (d : PlainDate) := ((payments.filter (day ·.1 ≤ day d)).map (·.2)).sum
  if x.unpaid (upTo finish) == 0 then []
  else ⟨last, x.unpaid (upTo last)⟩ :: restored x (upTo last) (payments.filter (day last < day ·.1))

/-- § 74b odst. 3 a 4: odpocet pripadajici na cast ceny. -/
def share (deduction price part : Rat) : Rat := deduction * part / price

/-- § 74b odst. 9: do kdy lze odpocet po zaplaceni zvysit. `p` je obdobi platby. -/
def restoreLimit (p : Period) : PlainDate := dayOf (p.finish.year.toInt + 2) 12 31

theorem unpaid_range (x : Part) (paid : Rat) (h : 0 ≤ x.amount) : 0 ≤ x.unpaid paid ∧ x.unpaid paid ≤ x.amount := by
  unfold Part.unpaid
  grind

/-- Platby po lhute obnovi prave tolik, o kolik klesl dluh. -/
theorem restored_total (x : Part) (payments : List (PlainDate × Rat)) (paid : Rat) :
    ((restored x paid payments).map (·.price)).sum = x.unpaid (paid + (payments.map (·.2)).sum) - x.unpaid paid := by
  induction payments generalizing paid with
  | nil => simp [restored, Rat.add_zero, Rat.sub_self]
  | cons p rest ih =>
    simp only [restored, List.map_cons, List.sum_cons, ih, Rat.add_assoc]
    grind

/-- Kdo nakonec zaplati vsechno, dostane odpocet zpet cely bez ohledu na pocet a dny plateb. -/
theorem paid_whole (x : Part) (last finish : PlainDate) (payments : List (PlainDate × Rat)) (positive : 0 ≤ x.amount)
    (h : x.before + x.amount ≤ ((payments.filter (day ·.1 ≤ day last)).map (·.2)).sum +
      ((payments.filter (day last < day ·.1)).map (·.2)).sum) :
    ((changes x last finish payments).map (·.price)).sum = 0 := by
  simp only [changes]
  split
  · rfl
  · simp only [List.map_cons, List.sum_cons, restored_total]
    unfold Part.unpaid
    grind

/-- Lhuta podle dne naroku a splatnosti. Nakup z prosince 2026 splatny v lednu 2027 ma jeste sest mesicu, nakup
z ledna 2027 uz jen tri. -/
theorem lapse_examples :
    [(dayOf 2025 1 2, dayOf 2025 1 16), (dayOf 2025 3 15, dayOf 2025 4 15), (dayOf 2025 8 1, dayOf 2025 8 30),
      (dayOf 2026 12 20, dayOf 2027 1 26), (dayOf 2027 1 10, dayOf 2027 1 26), (dayOf 2024 12 20, dayOf 2025 1 20)].map
      (fun (arisen, due) => (lapse arisen due).map ymd) =
    [some (2025, 7, 31), some (2025, 10, 31), some (2026, 2, 28), some (2027, 7, 31), some (2027, 4, 30), none] := by
  decide +kernel

/-- Priklad GFR: splatnost 15. 4. 2025, uhrada 15. 11. 2025. Mesicni platce odpocet v rijnu snizi a v listopadu zvysi,
ctvrtletni ho necha byt. -/
theorem changes_examples :
    let x : Part := ⟨dayOf 2025 4 15, 0, 121000⟩
    let paid := [(dayOf 2025 11 15, (121000 : Rat))]
    [dayOf 2025 10 31, dayOf 2025 12 31].map (fun finish =>
      (changes x (dayOf 2025 10 31) finish paid).map fun c => (ymd c.date, c.price)) =
        [[((2025, 10, 31), 121000), ((2025, 11, 15), -121000)], []] ∧
      ymd (restoreLimit (containing (dayOf 2025 11 15) false)) = (2027, 12, 31) := by decide +kernel

attribute [law_rule] longGrace shortGrace grace lapse Part.unpaid restored changes share restoreLimit

end CzLaw.Dph.Pohledavky

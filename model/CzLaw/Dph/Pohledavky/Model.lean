import CzLaw.Dph.Tuzemsko.Periods

/-!
# CzLaw.Dph.Pohledavky — odpocet z neuhrazeneho nakupu

Dluznik, ktery nezaplati do konce tretiho (do roku 2026 sesteho) mesice po mesici splatnosti, uplatneny odpocet snizi
podle nezaplacene casti ceny. Kdyz pozdeji zaplati, odpocet zase zvysi podle toho, co zaplatil. Odpocet snizi i tehdy,
kdyz si veritel smi opravit dan z nedobytne pohledavky. Oba duvody se prekryvaji a stejna cast ceny odpocet snizi jednou.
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

/-- § 74b odst. 1 a 2, do konce roku 2024 § 74a odst. 1 a 3: den, ke kteremu patri oprava navazujici na veritele. Snizeni patri
ke dni, kdy se dluznik o rozhodne skutecnosti dozvedel nebo dozvedet mel, zvyseni nejdriv ke dni doruceni opravneho dokladu.
Bez povinnosti doklad vystavit staci den skutecnosti. -/
def applied (fact known : PlainDate) (delivered : Option PlainDate) (increase : Bool) : PlainDate :=
  if increase then delivered.getD fact else known

/-- § 74b odst. 2 pism. b): zvyseni bez opravneho dokladu zna az zneni od roku 2025. `arisen` je den vzniku naroku.
-- MODEL: [vat.debtor-2025] na narok z doby pred rokem 2025 pouzivame dal § 74a, protoze § 74b se na nej nepouzije. -/
def documentless (arisen : PlainDate) : Bool := decide (2025 ≤ arisen.year.toInt)

/-- § 74a odst. 5 ve zneni do konce roku 2024: roky pro zvyseni odpoctu. -/
def increaseYears : Nat := 3

/-- § 74b odst. 8, do konce roku 2024 § 74a odst. 5: do kdy lze odpocet zvysit. `fact` je den, ke kteremu veritel dan zvysil.
Zakon c. 355/2021 Sb. posunul zacatek trilete lhuty ze dne opravy na konec obdobi. Naroky z doby pred 1. cervencem 2021 se ridi
starsim znenim (cl. II bod 1). Poslednim dnem trilete lhuty je podle § 33 odst. 4 danoveho radu pracovni den, konec druheho
roku neposouvame.
-- MODEL: [vat.debtor-limit] zdanovaci obdobi veritele nezname. Trilete lhute proto davame za zacatek konec mesice.
-- MODEL: [vat.debtor-2021] o zneni rozhoduje puvodni nakup, ne den opravy. Stejnou vetu tak u novely z roku 2025 vyklada GFR
-- (doc/otazky.md, otazka 46). -/
def increaseLimit (arisen fact : PlainDate) : PlainDate :=
  if documentless arisen then dayOf (fact.year.toInt + 2) 12 31
  else lastDay (monthsAfter (if day arisen < day (dayOf 2021 7 1) then fact else (containing fact false).finish) (12 * increaseYears))

/-- § 74b odst. 5, do konce roku 2024 § 74a odst. 4: u postoupene pohledavky odpocet zvysi jen to, co dluznik zaplatil
postupnikovi. `before` a `after` je cast ceny, kterou veritel nedostane pred postoupenim a po nem. -/
def assigned (before after paid : Rat) : Rat := max after (before - paid)

/-- Za jakou cast ceny vcetne dane ma dluznik odpocet snizeny. -/
structure Withheld where
  /-- Podle opravy veritele, § 74b odst. 1. -/
  written : Rat := 0
  /-- Po lhute k zaplaceni, § 74b odst. 3. -/
  lapsed : Rat := 0
  /-- Nezaplacena cast, u ktere lhuta uplynula. -/
  overdue : Rat := 0
  /-- Cast, kterou veritel podle posledni opravy nedostane. -/
  lost : Rat := 0
  deriving DecidableEq, Repr

def Withheld.total (x : Withheld) : Rat := x.written + x.lapsed

/-- Proc se odpocet meni. -/
inductive Cause where
  /-- § 74b odst. 3 a 4: dluh po lhute vzroste (kladne), nebo ho dluznik zaplati (zaporne). -/
  | debt (change : Rat)
  /-- § 74b odst. 1 a 2: veritel podle sve opravy nedostane `price`. -/
  | loss (price : Rat)
  deriving Repr

/-- § 74b odst. 6: k drivejsim opravam se prihlizi. Lhuta snizi odpocet jen o to, co jeste nesnizila oprava veritele, a naopak.
Platba obnovi odpocet snizeny po lhute hned, odpocet snizeny podle veritele az s jeho dalsi opravou.
-- MODEL: [vat.debtor-order] kdyz odpocet snizily oba duvody, platba obnovi nejdriv cast snizenou po lhute. -/
def Withheld.after (x : Withheld) : Cause → Withheld
  | .debt change =>
    let overdue := x.overdue + change
    { x with overdue, lapsed := if 0 ≤ change then x.lapsed + max 0 (overdue - x.total) else max 0 (x.lapsed + change) }
  | .loss price =>
    let total := max price x.overdue
    let lapsed := max x.lapsed (total - price)
    { x with lost := price, lapsed, written := total - lapsed }

/-- Zmeny po sobe jdoucich pricin. Kladna odpocet snizuje. -/
def course : Withheld → List (PlainDate × Cause) → List Change
  | _, [] => []
  | x, (date, c) :: rest => ⟨date, (x.after c).total - x.total⟩ :: course (x.after c) rest

/-- Snizena cast ceny pokryva dluh po lhute a neprevysi vetsi z obou duvodu. -/
def Withheld.Sound (x : Withheld) : Prop :=
  0 ≤ x.written ∧ 0 ≤ x.lapsed ∧ x.lapsed ≤ x.overdue ∧ x.written ≤ x.lost ∧ x.overdue ≤ x.total ∧ x.total ≤ max x.lost x.overdue

/-- Dluh ani ztrata veritele nejsou nikdy zaporne. -/
def Cause.valid (x : Withheld) : Cause → Prop
  | .debt change => 0 ≤ x.overdue + change
  | .loss price => 0 ≤ price

/-- Oba duvody se nescitaji: odpocet chybi nejmene za dluh po lhute a nejvys za vetsi z obou castek. -/
theorem after_sound (x : Withheld) (c : Cause) (h : x.Sound) (valid : c.valid x) : (x.after c).Sound := by
  unfold Withheld.Sound Withheld.total at *
  cases c <;> simp only [Withheld.after, Withheld.total, Cause.valid] at * <;> grind

/-- § 74b odst. 6 veta druha: kdo uz snizil cely odpocet, dalsim duvodem ho nesnizi. -/
theorem reduced_once (x : Withheld) (c : Cause) (price : Rat) (h : x.Sound) (valid : c.valid x)
    (bound : max (x.after c).lost (x.after c).overdue ≤ price) : (x.after c).total ≤ price := by
  have := (after_sound x c h valid).2.2.2.2.2
  grind

/-- Bez opravy veritele rozhoduje jen dluh po lhute. -/
theorem overdue_only (x : Withheld) (h : x.Sound) (lost : x.lost = 0) : x.total = x.overdue := by
  unfold Withheld.Sound Withheld.total at *
  grind

/-- Kdo zaplatil vsechno a veritel svou opravu vratil, ma odpocet zpet cely. -/
theorem nothing_left (x : Withheld) (h : x.Sound) (lost : x.lost = 0) (paid : x.overdue = 0) : x.total = 0 := by
  rw [overdue_only x h lost, paid]

/-- Soucet zmen je rozdil mezi konecnym a puvodnim stavem. -/
theorem course_total (x : Withheld) (causes : List (PlainDate × Cause)) :
    ((course x causes).map (·.price)).sum = (causes.foldl (fun x c => x.after c.2) x).total - x.total := by
  induction causes generalizing x with
  | nil => simp [course, Rat.sub_self]
  | cons c rest ih =>
    simp only [course, List.map_cons, List.sum_cons, ih, List.foldl_cons]
    grind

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

/-- Priklady GFR: pohledavka 302 500 Kc, oddluzeni slibuje 96 800 Kc a dluznik nakonec zaplati 133 100 Kc. Snizeni patri
do srpna, zvyseni do ledna, kdy prisel doklad. U naroku pred rokem 2025 bezi tri roky, pozdeji do konce druheho roku. -/
theorem creditor_examples :
    (course {} [(dayOf 2020 8 30, .loss 205700), (dayOf 2023 1 13, .loss 169400)]).map (fun c => (ymd c.date, share 52500 302500 c.price)) =
        [((2020, 8, 30), 35700), ((2023, 1, 13), -6300)] ∧
      ymd (applied (dayOf 2022 12 8) (dayOf 2022 12 8) (some (dayOf 2023 1 13)) true) = (2023, 1, 13) ∧
      [(dayOf 2020 2 1, dayOf 2021 9 30), (dayOf 2020 2 1, dayOf 2022 12 8), (dayOf 2025 2 1, dayOf 2026 12 8)].map
        (fun (arisen, fact) => ymd (increaseLimit arisen fact)) = [(2024, 10, 1), (2025, 12, 9), (2028, 12, 31)] := by
  decide +kernel

/-- Soubeh u ceny 121 000 Kc. Po uplynule lhute uz konkurs nic nesnizi a platby odpocet hned vraceji. Kdyz konkurs prijde driv,
lhuta nic neprida a platba ceka na doklad veritele. Castecny odhad lhuta doplni do celeho dluhu. -/
theorem overlap_examples :
    let prices (causes : List Cause) := (course {} (causes.map fun c => (dayOf 2026 1 1, c))).map (·.price)
    [prices [.debt 121000, .loss 121000, .debt (-21000), .loss 100000],
      prices [.loss 121000, .debt 121000, .debt (-21000), .loss 100000],
      prices [.loss 100000, .debt 121000, .debt (-30000), .loss 91000],
      prices [.loss 50000, .debt 60000, .loss 20000, .debt (-30000)]] =
    [[121000, 0, -21000, 0], [121000, 0, 0, -21000], [100000, 21000, -21000, -9000], [50000, 10000, 0, -30000]] := by decide +kernel

/-- § 74b odst. 3 a 4: uplata v posledni den lhuty snizeni zmensi a uz se znovu nezapocita. Ctvrtletni platce staci zaplatit
posledni den ctvrtleti. -/
theorem last_day_examples :
    let x : Part := ⟨dayOf 2025 4 15, 0, 121000⟩
    let last := dayOf 2025 10 31
    let show' (finish : PlainDate) (payments : List (PlainDate × Rat)) := (changes x last finish payments).map fun c => (ymd c.date, c.price)
    show' last [(last, 121000)] = [] ∧ show' (dayOf 2025 12 31) [(dayOf 2025 12 31, 121000)] = [] ∧
      show' last [(last, 21000), (dayOf 2025 11 15, 100000)] = [((2025, 10, 31), 100000), ((2025, 11, 15), -100000)] := by
  decide +kernel

/-- § 74b odst. 1 a 2: snizeni patri ke dni, kdy se dluznik o oprave dozvedel, i kdyz doklad dostal pozdeji. Zvyseni bez dokladu ke
dni skutecnosti pripousti az zneni od roku 2025. -/
theorem applied_examples :
    let fact := dayOf 2026 1 5
    [(true, some (dayOf 2026 3 5)), (true, none), (false, some (dayOf 2026 3 5))].map
      (fun (increase, delivered) => ymd (applied fact (dayOf 2026 2 5) delivered increase)) =
      [(2026, 3, 5), (2026, 1, 5), (2026, 2, 5)] ∧
    [dayOf 2024 12 31, dayOf 2025 1 1].map documentless = [false, true] := by decide +kernel

/-- § 74a odst. 5: u naroku z cervna 2021 bezi trileta lhuta ode dne opravy veritele, u naroku z cervence od konce obdobi. -/
theorem increase_limit_examples :
    [dayOf 2021 6 30, dayOf 2021 7 1].map (fun arisen => ymd (increaseLimit arisen (dayOf 2022 3 10))) =
      [(2025, 3, 11), (2025, 4, 1)] := by decide +kernel

/-- § 74b odst. 5: veritel postoupil pohledavku 121 000 Kc za 60 500 Kc. Dluznik zvysi odpocet jen z toho, co zaplatil
postupnikovi, a nejvys z toho, co dostal veritel. -/
theorem assigned_examples : [0, 30000, 100000].map (assigned 121000 60500) = [121000, 91000, 60500] := by decide +kernel

attribute [law_rule] longGrace shortGrace grace lapse Part.unpaid restored changes share restoreLimit
  applied documentless increaseYears increaseLimit assigned Withheld.after course

end CzLaw.Dph.Pohledavky
